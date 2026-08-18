"""
Parsea el HTML de control de acceso WiFi del router Hitron CGNV2.
"""

import re

from src.driver.model import RegisteredMac


def normalize_mac(mac: str) -> str:
    """Normaliza una MAC a AA:BB:CC:DD:EE:FF en mayúsculas."""
    return mac.replace(".", ":").replace("-", ":").upper()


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
    return list[str](dict.fromkeys(normalize_mac(m) for m in macs))


def parse_registered_macs(html: str) -> list[RegisteredMac]:
    """
    Extrae las MACs registradas en la Wireless Control List (nombre, índice y MAC).
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        list[RegisteredMac]: Dispositivos registrados en el panel.
    """
    match = re.search(r'"PcData"\s*:\s*"([^"]*)"', html)
    if not match:
        return []
    macs: list[RegisteredMac] = []
    # El panel muestra el índice desde 1 (Índice / Wireless Control List).
    index = 1
    for name, mac in re.findall(
        r"([^,|]+),([0-9A-Fa-f]{2}(?:[:.][0-9A-Fa-f]{2}){5})", match.group(1)
    ):
        macs.append(
            RegisteredMac(index=index, name=name, mac=normalize_mac(mac))
        )
        index += 1
    return macs
