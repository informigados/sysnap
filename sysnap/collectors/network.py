import logging
import socket

import psutil

logger = logging.getLogger(__name__)


def collect_network_info() -> dict:
    """Collect addresses and link statistics independently."""
    addresses = stats = None
    try:
        addresses = psutil.net_if_addrs()
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read network addresses: %s", error)
    try:
        stats = psutil.net_if_stats()
    except (OSError, psutil.Error, NotImplementedError) as error:
        logger.warning("Could not read network link statistics: %s", error)
    if addresses is None and stats is None:
        return {}

    interfaces = {}
    for name in sorted((addresses or {}).keys() | (stats or {}).keys()):
        link = (stats or {}).get(name)
        info = {
            "is_up": link.isup if link else None,
            "speed_mbps": link.speed if link else None,
        }
        if addresses is not None:
            info["addresses"] = []
            for address in addresses.get(name, []):
                if address.family in (socket.AF_INET, socket.AF_INET6):
                    ipv4 = address.family == socket.AF_INET
                    info["addresses"].append({
                        "family": "IPv4" if ipv4 else "IPv6",
                        "address": address.address.split("%", 1)[0],
                        "netmask": address.netmask,
                        "broadcast": address.broadcast,
                    })
                elif address.family == psutil.AF_LINK:
                    info["mac_address"] = address.address
        interfaces[name] = info
    return {"interfaces": interfaces}
