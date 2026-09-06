"""
Parsea el HTML de información del equipo (cable-Systeminfo.asp) del router Hitron CGNV2.
"""

import re

from src.driver.model import SystemInfo
from src.utils.js import js_string
from src.utils.mac import normalize_mac


def parse_uptime_seconds(uptime: str) -> int:
    """
    Convierte el uptime del panel a segundos.
    Args:
        uptime: Texto tipo "000 days 05h:20m:37s".
    Returns:
        int: Segundos totales; 0 si el formato no coincide.
    """
    match = re.search(r"(\d+)\s*days?\s+(\d+)h:(\d+)m:(\d+)s", uptime)
    if not match:
        return 0
    days, hours, minutes, seconds = (int(g) for g in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def parse_system_info(html: str) -> SystemInfo:
    """
    Extrae los datos del equipo desde el objeto c_systeminfo.
    Args:
        html: HTML de /admin/cable-Systeminfo.asp.
    Returns:
        SystemInfo: modelo, serie, versiones, MACs, hora y uptime.
    """
    model = js_string(html, "CmModelName")
    if not model:
        raise ValueError("No se encontró c_systeminfo en el HTML")
    uptime = js_string(html, "SystemUpTime")
    return SystemInfo(
        vendor=js_string(html, "vendor_name"),
        model=model,
        serial=js_string(html, "CmSerialNum"),
        docsis_mode=js_string(html, "CmDocsisMode"),
        hardware_version=js_string(html, "CmHarewareVersion"),
        software_version=js_string(html, "CmSoftwareVersion"),
        boot_version=js_string(html, "CmBootVersion"),
        cm_mac=normalize_mac(js_string(html, "CmMacAddress")),
        lan_mac=normalize_mac(js_string(html, "CmLanAddress")),
        wifi_mac=normalize_mac(js_string(html, "wlsmacaddress")),
        mta_mac=normalize_mac(js_string(html, "MtaMAC")),
        system_time=js_string(html, "SystemTime"),
        uptime=uptime,
        uptime_seconds=parse_uptime_seconds(uptime),
    )
