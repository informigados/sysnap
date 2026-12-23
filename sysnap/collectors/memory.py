import logging

import psutil

from sysnap.utils import format_bytes

logger = logging.getLogger(__name__)


def collect_memory_info() -> dict:
    """Collect RAM and swap statistics independently."""
    data = {}
    try:
        ram = psutil.virtual_memory()
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read RAM statistics: %s", error)
    else:
        data["virtual_memory"] = {
            "total": ram.total,
            "available": ram.available,
            "used": ram.used,
            "free": ram.free,
            "percent": ram.percent,
            "total_human": format_bytes(ram.total),
            "available_human": format_bytes(ram.available),
            "used_human": format_bytes(ram.used),
            "free_human": format_bytes(ram.free),
        }
    try:
        swap = psutil.swap_memory()
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read swap statistics: %s", error)
    else:
        data["swap_memory"] = {
            "total": swap.total,
            "used": swap.used,
            "free": swap.free,
            "percent": swap.percent,
            "total_human": format_bytes(swap.total),
        }
    return data
