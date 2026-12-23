import datetime
import logging
import platform
import socket

import psutil

logger = logging.getLogger(__name__)

def collect_system_info() -> dict:
    """Collects general system information."""
    boot_time = None
    uptime_seconds = None
    try:
        timestamp = psutil.boot_time()
        boot_time = datetime.datetime.fromtimestamp(timestamp).astimezone().isoformat()
        uptime_seconds = max(0, int(datetime.datetime.now().timestamp() - timestamp))
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read boot time: %s", error)

    return {
        "os": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "architecture": platform.machine(),
        "hostname": socket.gethostname(),
        "boot_time": boot_time,
        "uptime_seconds": uptime_seconds,
        "platform_details": platform.platform()
    }
