import logging
import sys

def setup_logging(verbose: bool = False):
    """Configures the logging for the application."""
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s", stream=sys.stderr)

def format_bytes(size: float) -> str:
    """Format a byte quantity using binary units."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB", "ZiB"):
        if abs(size) < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} YiB"


def _frequency(value: float | None) -> str:
    return f"{value:.2f} MHz" if value else "N/A"

def _size_label(metrics: dict, field: str) -> str:
    size = metrics.get(field)
    return format_bytes(size) if size is not None else metrics.get(f"{field}_human", "N/A")


def generate_text_report(data: dict) -> str:
    """Generates a human-readable text report from the snapshot data."""
    lines = []
    lines.append("=" * 60)
    lines.append("SYSNAP SYSTEM SNAPSHOT REPORT")
    lines.append("=" * 60)
    
    meta = data.get("meta", {})
    lines.append(f"Generated at: {meta.get('timestamp', 'N/A')}")
    lines.append(f"Schema:       {meta.get('version', 'N/A')}")
    lines.append("")

    # System
    system = data.get("system", {})
    lines.append("[SYSTEM]")
    lines.append(f"Hostname:     {system.get('hostname', 'N/A')}")
    os = " ".join(str(system[key]) for key in ("os", "release", "version") if system.get(key))
    lines.append(f"OS:           {os or 'N/A'}")
    lines.append(f"Architecture: {system.get('architecture', 'N/A')}")
    lines.append(f"Boot Time:    {system.get('boot_time') or 'N/A'}")
    uptime = system.get("uptime_seconds")
    duration = f"{uptime // 3600} h {uptime % 3600 // 60} min" if uptime is not None else "N/A"
    lines.append(f"Uptime:       {duration}")
    lines.append("")

    # CPU
    cpu = data.get("cpu", {})
    lines.append("[CPU]")
    lines.append(f"Model:        {cpu.get('model', 'N/A')}")
    physical = cpu.get("physical_cores") or "N/A"
    logical = cpu.get("logical_cores") or "N/A"
    lines.append(f"Cores:        {physical} Physical / {logical} Logical")
    current = _frequency(cpu.get("current_frequency_mhz"))
    maximum = _frequency(cpu.get("max_frequency_mhz"))
    lines.append(f"Frequency:    {current} (Max: {maximum})")
    usage = cpu.get("usage_percent")
    usage_label = f"{usage}%" if usage is not None else "N/A"
    lines.append(f"Usage:        {usage_label}")
    lines.append("")

    # Memory
    mem = data.get("memory", {}).get("virtual_memory", {})
    lines.append("[MEMORY]")
    lines.append(f"Total:        {_size_label(mem, 'total')}")
    percent = mem.get("percent")
    used = _size_label(mem, "used")
    if percent is not None:
        used += f" ({percent}%)"
    lines.append(f"Used:         {used}")
    lines.append(f"Free:         {_size_label(mem, 'free')}")
    lines.append(f"Available:    {_size_label(mem, 'available')}")
    swap = data.get("memory", {}).get("swap_memory", {})
    lines.append(f"Swap Total:   {_size_label(swap, 'total')}")
    lines.append("")

    # Disk
    lines.append("[DISK]")
    partitions = data.get("disk", {}).get("partitions")
    if partitions is None:
        lines.append("Partition information unavailable.")
    elif not partitions:
        lines.append("No partitions detected.")
    else:
        for partition in partitions:
            lines.append(f"Mount: {partition.get('mountpoint')} ({partition.get('fstype')})")
            if partition.get("percent") is not None:
                total = _size_label(partition, "total")
                free = _size_label(partition, "free")
                lines.append(f"  Total: {total} | Free: {free} | Used: {partition['percent']}%")
            else:
                lines.append("  Usage information unavailable.")
    lines.append("")

    # Network
    lines.append("[NETWORK]")
    interfaces = data.get("network", {}).get("interfaces")
    if interfaces is None:
        lines.append("Interface information unavailable.")
    elif not interfaces:
        lines.append("No interfaces detected.")
    else:
        for name, info in interfaces.items():
            status = {True: "UP", False: "DOWN"}.get(info.get("is_up"), "UNKNOWN")
            lines.append(f"Interface: {name} [{status}]")
            for addr in info.get("addresses", []):
                lines.append(f"  {addr.get('family')}: {addr.get('address')}")
    
    lines.append("")
    lines.append("=" * 60)
    lines.append("End of Report")
    
    return "\n".join(lines)
