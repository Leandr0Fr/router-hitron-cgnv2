"""
Parsea el HTML del filtro MAC del firewall (feat-firewall-macfilter.asp) del router
Hitron CGNV2.
"""

from src.constants.firmware import MAX_TRUST_HOST_DEFAULT
from src.driver.model import InternetFilterLan, RegisteredMac
from src.enums.status_list import LanAccess
from src.utils.js import js_string
from src.utils.mac import normalize_mac


def parse_internet_filter_lan(html: str) -> InternetFilterLan:
    """
    Extrae el modo del filtro MAC del firewall y las tablas Allow / Deny.
    Args:
        html: HTML de /admin/feat-firewall-macfilter.asp.
    Returns:
        InternetFilterLan: modo, tabla allow, tabla deny y tope por tabla.
    """
    mode_raw = js_string(html, "accessType")
    if mode_raw not in ("0", "1", "2"):
        raise ValueError("No se encontró accessType en el HTML")
    max_raw = js_string(html, "maxTrustHost")

    # pcBase: "tipo,nombre,mac|tipo,nombre,mac|" con tipo 1 = Allow y 2 = Deny.
    allow: list[RegisteredMac] = []
    deny: list[RegisteredMac] = []
    for entry in js_string(html, "pcBase").split("|"):
        parts = entry.split(",")
        if len(parts) < 3:
            continue
        kind, name, mac = parts[0], parts[1], parts[2]
        table = allow if kind == "1" else deny if kind == "2" else None
        if table is not None:
            table.append(
                RegisteredMac(index=len(table) + 1, name=name, mac=normalize_mac(mac))
            )

    return InternetFilterLan(
        mode=LanAccess(int(mode_raw)),
        allow=allow,
        deny=deny,
        max_entries=int(max_raw) if max_raw else MAX_TRUST_HOST_DEFAULT,
    )
