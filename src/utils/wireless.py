"""
Parsea el HTML de control de acceso WiFi y dispositivos LAN del router Hitron CGNV2.
"""

import re

from src.driver.model import MacsConnected, RegisteredMac
from src.enums.status_list import WifiAccess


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


def get_actual_wifi_access(html: str) -> WifiAccess:
    """
    Extrae el modo de acceso WiFi de la opción selected del selector access_type.
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        WifiAccess: ALL (0), ALLOW (1) o DENY (2).
    """
    select = re.search(
        r'<select[^>]*\bname=["\']?access_type["\']?[^>]*>(.*?)</select>',
        html,
        re.IGNORECASE | re.DOTALL,
    )
    if not select:
        raise ValueError("No se encontró el selector access_type en el HTML")
    # selected puede ir antes o después de value, con o sin comillas.
    option = re.search(
        r'<option\b(?=[^>]*\bselected)[^>]*\bvalue=["\']?([0-2])["\']?',
        select.group(1),
        re.IGNORECASE,
    )
    if not option:
        raise ValueError("No se encontró la opción selected de access_type")
    return WifiAccess(int(option.group(1)))


def parse_lan_devices(html: str) -> list[MacsConnected]:
    """
    Extrae los dispositivos LAN desde CpeInfoBase (el HTML de la tabla llega vacío).
    Args:
        html: HTML de /admin/feat-lan-ip.asp.
    Returns:
        list[MacsConnected]: ip, hostname, MAC, tipo e interfaz. Omite leases inactive.
    """
    match = re.search(r"(?:var\s+)?CpeInfoBase\s*=\s*\"([^\"]*)\"", html)
    if not match:
        return []
    devices: list[MacsConnected] = []
    # Cada entrada: ip,hostname,mac,tipo,interfaz,estado,flag separados por |.
    for entry in match.group(1).split("|"):
        if not entry.strip():
            continue
        parts = entry.split(",")
        if len(parts) < 6:
            continue
        ip, hostname, mac, type_ip, interface, status = parts[:6]
        if status.strip().lower() == "inactive":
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
