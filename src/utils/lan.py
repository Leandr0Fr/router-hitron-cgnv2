"""
Parsea el HTML de dispositivos de la LAN (feat-lan-ip.asp) del router Hitron CGNV2.
"""

import re

from src.driver.model import MacsConnected
from src.utils.mac import normalize_mac


def parse_lan_devices(html: str) -> list[MacsConnected]:
    """
    Extrae los dispositivos LAN desde CpeInfoBase (el HTML de la tabla llega vacío).
    Args:
        html: HTML de /admin/feat-lan-ip.asp.
    Returns:
        list[MacsConnected]: ip, hostname, MAC, tipo e interfaz. Omite leases inactive.
    """
    match = re.search(r'var CpeInfoBase\s*=\s*"([^"]*)"', html)
    if not match:
        return []
    # Cada entrada: ip,hostname,mac,tipo,interfaz,estado,flag separados por |.
    devices: list[MacsConnected] = []
    for entry in match.group(1).split("|"):
        parts = entry.split(",")
        if len(parts) < 6:
            continue
        ip, hostname, mac, type_ip, interface, status = parts[:6]
        if status == "inactive":
            continue
        devices.append(
            MacsConnected(
                device=hostname,
                ip=ip,
                mac=normalize_mac(mac),
                type_ip=type_ip,
                interface=interface,
            )
        )
    return devices
