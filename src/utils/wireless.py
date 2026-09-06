"""
Parsea el HTML de control de acceso WiFi (wireless_ac.asp), señal de clientes
(wireless_signal.asp) y configuración (wireless.asp + wireless_e.asp) del router
Hitron CGNV2.
"""

import re

from src.constants.firmware import (
    MAX_TRUST_HOST_DEFAULT,
    PHY_MODES,
    WIFI_BANDWIDTHS,
    WIFI_CIPHERS,
    WIFI_ENCRYPTIONS,
    WIFI_MODES,
    WIFI_WPA_MODES,
)
from src.driver.model import (
    RegisteredMac,
    WifiClientSignal,
    WifiConfig,
    WifiSecurity,
    WifiSsid,
)
from src.enums.status_list import WifiAccess
from src.utils.js import js_flags, js_string, js_string_list
from src.utils.mac import normalize_mac


def parse_connected_macs(html: str) -> list[str]:
    """
    Extrae los MAC de la tabla de dispositivos aprendidos automáticamente.
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        list[str]: MAC en formato AA:BB:CC:DD:EE:FF.
    """
    # WlsDeviceInfoData: "STA-3DCA|7E:FB:43:82:3D:CA,STA-3500|EC:9C:32:BD:35:00,"
    macs: list[str] = []
    for entry in js_string(html, "WlsDeviceInfoData").split(","):
        if "|" in entry:
            macs.append(normalize_mac(entry.split("|")[1]))
    return list(dict.fromkeys(macs))


def parse_registered_macs(html: str) -> list[RegisteredMac]:
    """
    Extrae las MACs registradas en la Wireless Control List (nombre, índice y MAC).
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        list[RegisteredMac]: Dispositivos registrados en el panel.
    """
    macs: list[RegisteredMac] = []
    for entry in js_string(html, "PcData").split("|"):
        if "," not in entry:
            continue
        name, mac = entry.split(",", 1)
        # El panel numera desde 1 (Índice / Wireless Control List).
        macs.append(
            RegisteredMac(index=len(macs) + 1, name=name, mac=normalize_mac(mac))
        )
    return macs


def get_actual_wifi_access(html: str) -> WifiAccess:
    """
    Extrae el modo de acceso WiFi desde wls.access_type.
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        WifiAccess: ALL (0), ALLOW (1) o DENY (2).
    """
    # El panel carga el <select> con cf.access_type.value = wls.access_type.
    value = js_string(html, "access_type")
    if value not in ("0", "1", "2"):
        raise ValueError("No se encontró access_type en el HTML")
    return WifiAccess(int(value))


def get_max_trust_host(html: str) -> int:
    """
    Extrae el tope de la Wireless Control List (wls.MAX_TRUST_HOST).
    Args:
        html: HTML de /admin/wireless_ac.asp.
    Returns:
        int: Cantidad máxima de MACs registrables.
    """
    value = js_string(html, "MAX_TRUST_HOST")
    return int(value) if value else MAX_TRUST_HOST_DEFAULT


def parse_wifi_clients_signal(html: str) -> list[WifiClientSignal]:
    """
    Extrae la señal de cada cliente WiFi asociado desde AllRecievedSignal.
    Args:
        html: HTML de /admin/wireless_signal.asp.
    Returns:
        list[WifiClientSignal]: MAC, RSSI por antena, modo físico, ancho, tasa y TX.
    """
    match = re.search(r'var AllRecievedSignal\s*=\s*"([^"]*)"', html)
    if not match:
        return []
    mac_re = re.compile(r"^[0-9A-Fa-f]{1,2}(?::[0-9A-Fa-f]{1,2}){5}$")
    clients: list[WifiClientSignal] = []
    # Cada cliente va separado por ^ y sus columnas por espacios: [0] MAC, [6] RSSI0,
    # [7] RSSI1, [9] modo físico, [10] ancho, [15] tasa Mbps y al final
    # "txOk , txTotal, error%".
    for entry in match.group(1).split("^"):
        tokens = entry.split()
        if len(tokens) < 11 or not mac_re.match(tokens[0]):
            continue
        # Algunas líneas llegan cortadas por el firmware: tasa y bloque TX opcionales.
        rate = int(tokens[15]) if len(tokens) > 15 else None
        tx = re.search(r"(\d+)\s*,\s*(\d+)\s*,\s*(\d+)%\s*$", entry)
        clients.append(
            WifiClientSignal(
                mac=normalize_mac(tokens[0]),
                rssi0=int(tokens[6]),
                rssi1=int(tokens[7]),
                phy_mode=PHY_MODES.get(tokens[9], tokens[9]),
                bandwidth=tokens[10],
                rate_mbps=rate,
                tx_packets=int(tx.group(2)) if tx else None,
                tx_error_rate=int(tx.group(3)) if tx else None,
            )
        )
    return clients


def parse_wifi_security(html: str) -> WifiSecurity:
    """
    Extrae la seguridad del SSID principal. Nunca devuelve la clave, solo si existe.
    Args:
        html: HTML de /admin/wireless_e.asp.
    Returns:
        WifiSecurity: cifrado, modo WPA, cipher y has_password.
    """
    encryption_raw = js_string(html, "encrypyType")
    if not encryption_raw:
        raise ValueError("No se encontró encrypyType en el HTML")
    is_wpa = encryption_raw == "2"
    return WifiSecurity(
        encryption=WIFI_ENCRYPTIONS.get(encryption_raw, encryption_raw),
        wpa_mode=WIFI_WPA_MODES.get(js_string(html, "wpaMode")) if is_wpa else None,
        cipher=WIFI_CIPHERS.get(js_string(html, "cipherType")) if is_wpa else None,
        has_password=encryption_raw != "0" and bool(js_string(html, "wpaPhrase")),
    )


def parse_wifi_config(basic_html: str, security_html: str) -> WifiConfig:
    """
    Extrae la configuración WiFi combinando wireless.asp y wireless_e.asp.
    Args:
        basic_html: HTML de /admin/wireless.asp (radio, modo, canal, SSIDs, WPS).
        security_html: HTML de /admin/wireless_e.asp (seguridad del SSID principal).
    Returns:
        WifiConfig: Estado completo de la radio 2,4 GHz.
    """
    mode_raw = js_string(basic_html, "WlsMode")
    if not mode_raw:
        raise ValueError("No se encontró el objeto wls en el HTML")

    # El panel trae 8 SSIDs: nombres en ssid[] y un flag "1|0|..." por slot.
    ssids = [
        WifiSsid(index=i, name=name, enabled=enabled, hidden=hidden, wmm=wmm)
        for i, (name, enabled, hidden, wmm) in enumerate(
            zip(
                js_string_list(basic_html, "ssid"),
                js_flags(basic_html, "SSIDServiceInfoData"),
                js_flags(basic_html, "SSIDHiddenInfoData"),
                js_flags(basic_html, "SSIDWMMModeInfoData"),
            ),
            start=1,
        )
    ]

    bandwidth_raw = js_string(basic_html, "WlsHtBW")
    return WifiConfig(
        enabled=js_string(basic_html, "WlsCapability") == "1",
        mode=WIFI_MODES.get(mode_raw, mode_raw),
        channel=int(js_string(basic_html, "Channel") or 0),
        current_channel=int(js_string(basic_html, "CurrentChannel") or 0),
        bandwidth=WIFI_BANDWIDTHS.get(bandwidth_raw, bandwidth_raw),
        ssids=ssids,
        wps_enabled=js_string(basic_html, "wpsOnOffValue") == "1",
        wps_status=js_string(basic_html, "wps_staus"),
        security=parse_wifi_security(security_html),
    )
