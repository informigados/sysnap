import logging

import psutil

from sysnap.utils import format_bytes

logger = logging.getLogger(__name__)


def collect_disk_info() -> dict:
    """Collect mounted partitions and any available usage statistics."""
    try:
        partitions = psutil.disk_partitions(all=False)
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not list disk partitions: %s", error)
        return {}

    disks = []
    for partition in sorted(partitions, key=lambda entry: entry.mountpoint):
        data = {
            "device": partition.device,
            "mountpoint": partition.mountpoint,
            "fstype": partition.fstype,
            "opts": partition.opts,
        }
        try:
            usage = psutil.disk_usage(partition.mountpoint)
        except (OSError, psutil.Error, NotImplementedError) as error:
            logger.debug("Could not read disk usage for %s: %s", partition.mountpoint, error)
        else:
            data.update(
                total=usage.total,
                used=usage.used,
                free=usage.free,
                percent=usage.percent,
                total_human=format_bytes(usage.total),
                free_human=format_bytes(usage.free),
            )
        disks.append(data)
    return {"partitions": disks}
