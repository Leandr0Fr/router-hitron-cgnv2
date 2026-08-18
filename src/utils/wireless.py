"""
Parsea el HTML de control de acceso WiFi del router Hitron CGNV2.
"""

import re

from src.driver.model import PermittedUser


def parse_connected_macs(html: str) -> list[str]:
    """
    Extrae los MAC de la tabla de dispositivos aprendidos automáticamente.
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        list[str]: MAC en formato AA:BB:CC:DD:EE:FF.
    """
    match = re.search(r'"WlsDeviceInfoData"\s*:\s*"([^"]*)"', html)
    if not match:
        return []
    macs = re.findall(r"\|([0-9A-Fa-f]{2}(?:[:.][0-9A-Fa-f]{2}){5})", match.group(1))
    return list[str](dict.fromkeys(m.replace(".", ":").upper() for m in macs))


def parse_permitted_users(html: str) -> list[PermittedUser]:
    """
    Extrae la lista de control WiFi (nombre, índice y MAC).
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        list[PermittedUser]: Dispositivos de la Wireless Control List.
    """
    match = re.search(r'"PcData"\s*:\s*"([^"]*)"', html)
    if not match:
        return []
    users: list[PermittedUser] = []
    # El panel muestra el índice desde 1 (Índice / Wireless Control List).
    index = 1
    for name, mac in re.findall(
        r"([^,|]+),([0-9A-Fa-f]{2}(?:[:.][0-9A-Fa-f]{2}){5})", match.group(1)
    ):
        users.append(
            PermittedUser(index=index, name=name, mac=mac.replace(".", ":").upper())
        )
        index += 1
    return users
