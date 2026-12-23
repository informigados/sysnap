import logging
import platform

import cpuinfo
import psutil

logger = logging.getLogger(__name__)

def collect_cpu_info() -> dict:
    """Collects CPU information."""
    info = {}
    try:
        info = cpuinfo.get_cpu_info()
    except Exception as error:
        logger.debug("Could not read CPU identification: %s", error)

    freq = None
    try:
        freq = psutil.cpu_freq()
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.debug("Could not read CPU frequency: %s", error)

    usage = None
    try:
        usage = psutil.cpu_percent(interval=0.1)
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read CPU usage: %s", error)
    return {
        "model": info.get("brand_raw") or platform.processor() or "Unknown",
        "architecture": info.get("arch") or platform.machine() or "Unknown",
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "min_frequency_mhz": freq.min if freq else 0,
        "max_frequency_mhz": freq.max if freq else 0,
        "current_frequency_mhz": freq.current if freq else 0,
        "usage_percent": usage,
    }
