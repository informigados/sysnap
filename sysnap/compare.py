from sysnap.utils import format_bytes

MIB = 1024**2


def _object(data: dict, key: str, location: str) -> dict:
    value = data.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{location} must be an object")
    return value


def _validate_sizes(data: dict, location: str) -> None:
    for field in ("total", "free"):
        if field in data and (type(data[field]) is not int or data[field] < 0):
            raise ValueError(f"{location}.{field} must be a non-negative integer")


def validate_snapshot(data: object) -> None:
    """Validate the fields used by compare while accepting partial and older snapshots."""
    sections = ("system", "cpu", "memory", "disk", "network")
    if not isinstance(data, dict) or not any(section in data for section in sections):
        raise ValueError("expected a snapshot object with at least one system section")
    for section in (*sections, "meta"):
        _object(data, section, section)

    memory = _object(data.get("memory", {}), "virtual_memory", "memory.virtual_memory")
    _validate_sizes(memory, "memory.virtual_memory")
    partitions = data.get("disk", {}).get("partitions", [])
    if not isinstance(partitions, list):
        raise ValueError("disk.partitions must be an array")
    for index, partition in enumerate(partitions):
        location = f"disk.partitions[{index}]"
        if not isinstance(partition, dict) or not isinstance(partition.get("mountpoint"), str):
            raise ValueError(f"{location} must be an object with a mountpoint string")
        _validate_sizes(partition, location)

    interfaces = _object(data.get("network", {}), "interfaces", "network.interfaces")
    for name in interfaces:
        location = f"network.interfaces[{name!r}]"
        interface = _object(interfaces, name, location)
        addresses = interface.get("addresses", [])
        if not isinstance(addresses, list) or any(
            not isinstance(address, dict) or not isinstance(address.get("address"), str)
            for address in addresses
        ):
            raise ValueError(f"{location}.addresses must be an array of objects with address strings")


def _compare_fields(
    diffs: list[str], old: dict, new: dict, fields: dict[str, str]
) -> None:
    for key, label in fields.items():
        before, after = old.get(key), new.get(key)
        if before is not None and after is not None and before != after:
            diffs.append(f"{label}: {before} -> {after}")


def _compare_size(
    diffs: list[str], old: dict, new: dict, field: str, label: str,
    threshold: int = 0,
) -> None:
    before, after = old.get(field), new.get(field)
    if before is None or after is None or abs(after - before) <= threshold:
        return
    change = f"{format_bytes(before)} -> {format_bytes(after)}"
    if threshold:
        delta = after - before
        sign = "+" if delta > 0 else ""
        change = f"{sign}{format_bytes(delta)} ({change})"
    diffs.append(f"{label}: {change}")


def compare_snapshots(old: dict, new: dict) -> list[str]:
    """Compare configuration and significant changes in free space."""
    diffs: list[str] = []
    _compare_fields(diffs, old.get("system", {}), new.get("system", {}), {
        "hostname": "Hostname",
        "os": "OS",
        "release": "OS Release",
        "version": "OS Version",
        "architecture": "System Architecture",
    })
    _compare_fields(diffs, old.get("cpu", {}), new.get("cpu", {}), {
        "model": "CPU Model",
        "physical_cores": "CPU Physical Cores",
        "logical_cores": "CPU Logical Cores",
    })

    old_memory = old.get("memory", {}).get("virtual_memory", {})
    new_memory = new.get("memory", {}).get("virtual_memory", {})
    _compare_size(diffs, old_memory, new_memory, "total", "RAM Total")
    _compare_size(diffs, old_memory, new_memory, "free", "RAM Free", 10 * MIB)
    _compare_size(
        diffs, old.get("memory", {}).get("swap_memory", {}),
        new.get("memory", {}).get("swap_memory", {}), "total", "Swap Total",
    )

    old_disk_data = old.get("disk", {})
    new_disk_data = new.get("disk", {})
    if "partitions" in old_disk_data and "partitions" in new_disk_data:
        _compare_disks(diffs, old_disk_data["partitions"], new_disk_data["partitions"])
    old_network = old.get("network", {})
    new_network = new.get("network", {})
    if "interfaces" in old_network and "interfaces" in new_network:
        _compare_network(diffs, old_network["interfaces"], new_network["interfaces"])
    return diffs


def _compare_disks(diffs: list[str], old: list[dict], new: list[dict]) -> None:
    old_disks = {partition["mountpoint"]: partition for partition in old}
    new_disks = {partition["mountpoint"]: partition for partition in new}
    for mount in sorted(old_disks.keys() - new_disks.keys()):
        diffs.append(f"Disk Removed Partition: {mount}")
    for mount in sorted(new_disks.keys() - old_disks.keys()):
        total = new_disks[mount].get("total")
        size = f" ({format_bytes(total)})" if total is not None else ""
        diffs.append(f"Disk New Partition: {mount}{size}")
    for mount in sorted(old_disks.keys() & new_disks.keys()):
        old_disk, new_disk = old_disks[mount], new_disks[mount]
        _compare_fields(diffs, old_disk, new_disk, {
            "device": f"Disk Device ({mount})",
            "fstype": f"Disk Filesystem ({mount})",
        })
        _compare_size(diffs, old_disk, new_disk, "total", f"Disk Total ({mount})")
        _compare_size(diffs, old_disk, new_disk, "free", f"Disk Free ({mount})", 100 * MIB)


def _compare_network(diffs: list[str], old_net: dict, new_net: dict) -> None:
    for name in sorted(old_net.keys() - new_net.keys()):
        diffs.append(f"Network Removed Interface: {name}")
    for name in sorted(new_net.keys() - old_net.keys()):
        diffs.append(f"Network New Interface: {name}")
    for name in sorted(old_net.keys() & new_net.keys()):
        old_interface, new_interface = old_net[name], new_net[name]
        _compare_fields(diffs, old_interface, new_interface, {
            "is_up": f"Network {name} Link Up",
            "mac_address": f"Network {name} MAC",
        })
        if "addresses" not in old_interface or "addresses" not in new_interface:
            continue
        old_ips = {entry["address"] for entry in old_interface["addresses"]}
        new_ips = {entry["address"] for entry in new_interface["addresses"]}
        if new_ips - old_ips:
            diffs.append(f"Network {name} Added IPs: {', '.join(sorted(new_ips - old_ips))}")
        if old_ips - new_ips:
            diffs.append(f"Network {name} Removed IPs: {', '.join(sorted(old_ips - new_ips))}")
