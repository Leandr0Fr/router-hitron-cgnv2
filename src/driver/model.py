"""
Modelos de la API del router Hitron CGNV2.
"""

from dataclasses import dataclass
from typing import TypedDict

from src.enums.status_list import LanAccess, WifiAccess

@dataclass
class LoginResponse:
    """
    Response de la API de login del router Hitron CGNV2.
    Args:
        token: Token de la sesión del router.
        success: True si la login fue exitosa, False en caso contrario.
    """
    token: str
    success: bool

@dataclass
class LinkStatus(TypedDict):
    """
    Estado del enlace DOCSIS con el ISP tomado de cable-initial.asp (c_initial).
    Args:
        stage: Valor crudo de cable_status. 12 = operativo, 13 = rechazado por el CMTS.
        operational: True si stage == 12 (Traffic Enable).
        network_access: True permitido, False denegado por el ISP (servicio cortado,
            no falla técnica). None si el módem todavía no llegó a esa etapa.
        refused_by_cmts: True si stage == 13.
    """
    stage: int
    operational: bool
    network_access: bool | None
    refused_by_cmts: bool

@dataclass
class StatusResponse:
    """
    Response del estado actual del router.
    Args:
        connect: True si hay conexión a internet.
        authenticated: True si está logueado.
        link: Estado del enlace DOCSIS (None si no está logueado).
    """
    connect: bool
    authenticated: bool
    link: LinkStatus | None = None

@dataclass
class RegisteredMac(TypedDict):
    """
    Entrada de la lista de MACs registradas (Wireless Control List).
    No implica acceso exclusivo: el filtro se aplica solo al activar ese modo.
    Args:
        index: Índice mostrado en el panel (empieza en 1).
        name: Nombre del dispositivo.
        mac: Dirección MAC en formato AA:BB:CC:DD:EE:FF.
    """
    index: int
    name: str
    mac: str

@dataclass
class MacsConnected(TypedDict):
    """
    Dispositivo de la LAN (WiFi + Ethernet) tomado de CpeInfoBase.
    Args:
        device: Hostname DHCP (varios celulares salen unknown).
        ip: IP del dispositivo en formato 192.168.0.X.
        mac: Dirección MAC en formato AA:BB:CC:DD:EE:FF.
        type_ip: Tipo de IP (DHCP-IP o autoasignada).
        interface: wlan (WiFi) o cpmac (Ethernet).
    """
    device: str
    ip: str
    mac: str
    type_ip: str
    interface: str

@dataclass
class WifiClientSignal(TypedDict):
    """
    Señal de un cliente WiFi asociado, tomada de AllRecievedSignal (wireless_signal.asp).
    Es una foto del momento; para tendencia hay que muestrear.
    Args:
        mac: Dirección MAC en formato AA:BB:CC:DD:EE:FF.
        rssi0: RSSI de la antena 0 en dBm (-44 excelente, -60 bien, -72 flojo).
        rssi1: RSSI de la antena 1 en dBm.
        phy_mode: 11N, 11G o 11B (mapeo del panel para HTMIX, OFDM y CCK).
        bandwidth: Ancho de canal tal como lo informa el chip (20M / 40M).
        rate_mbps: Tasa WiFi negociada. Es techo de radio, no velocidad de internet.
        tx_packets: Paquetes transmitidos al cliente. None si el firmware cortó la línea.
        tx_error_rate: Porcentaje de paquetes con error (0-100). None si la línea vino cortada.
    """
    mac: str
    rssi0: int
    rssi1: int
    phy_mode: str
    bandwidth: str
    rate_mbps: int | None
    tx_packets: int | None
    tx_error_rate: int | None

@dataclass
class InternetFilterLan(TypedDict):
    """
    Filtro MAC del firewall (feat-firewall-macfilter.asp). Corta internet sin desasociar.
    Args:
        mode: Modo actual (ALL, ALLOW o DENY).
        allow: Tabla Allow (nombre, índice y MAC).
        deny: Tabla Deny (nombre, índice y MAC).
        max_entries: Tope de entradas por tabla (maxTrustHost).
    """
    mode: LanAccess
    allow: list[RegisteredMac]
    deny: list[RegisteredMac]
    max_entries: int

@dataclass
class InternetFilterWifi(TypedDict):
    """
    Filtro de asociación WiFi (wireless_ac.asp). En DENY el dispositivo no se asocia al WiFi.
    Args:
        mode: Modo actual (ALL, ALLOW o DENY).
        registered: Wireless Control List (nombre, índice y MAC).
        max_entries: Tope de la lista (MAX_TRUST_HOST).
    """
    mode: WifiAccess
    registered: list[RegisteredMac]
    max_entries: int

@dataclass
class SystemInfo(TypedDict):
    """
    Datos del equipo tomados de cable-Systeminfo.asp (c_systeminfo).
    Args:
        vendor: Fabricante.
        model: Modelo (CGNV2).
        serial: Número de serie.
        docsis_mode: Versión DOCSIS (DOCSIS 3.0).
        hardware_version: Revisión de hardware.
        software_version: Firmware. Si cambia respecto del mock, el dump quedó viejo.
        boot_version: Versión del bootloader.
        cm_mac: MAC del cable modem (RF).
        lan_mac: MAC del lado Ethernet.
        wifi_mac: MAC de la radio WiFi.
        mta_mac: MAC del EMTA (telefonía, sin uso acá).
        system_time: Hora del módem tal como la muestra el panel. 01/01/70 = sin ToD.
        uptime: Uptime crudo ("000 days 05h:20m:37s").
        uptime_seconds: Uptime en segundos; si baja entre lecturas, hubo reinicio.
    """
    vendor: str
    model: str
    serial: str
    docsis_mode: str
    hardware_version: str
    software_version: str
    boot_version: str
    cm_mac: str
    lan_mac: str
    wifi_mac: str
    mta_mac: str
    system_time: str
    uptime: str
    uptime_seconds: int

@dataclass
class WifiSsid(TypedDict):
    """
    Un slot SSID de wireless.asp (el panel siempre trae 8).
    Args:
        index: Slot 1..8 (el 1 es el principal).
        name: Nombre de red.
        enabled: True si el SSID está en servicio.
        hidden: True si no se anuncia (Hidden SSID).
        wmm: True si WMM está activo.
    """
    index: int
    name: str
    enabled: bool
    hidden: bool
    wmm: bool

@dataclass
class WifiSecurity(TypedDict):
    """
    Seguridad del SSID principal tomada de wireless_e.asp.
    La clave viaja en claro en el HTML; acá solo se informa si existe.
    Args:
        encryption: None, WEP o WPA-Personal.
        wpa_mode: WPA-PSK, WPA2-PSK o Auto. None si encryption no es WPA.
        cipher: TKIP, AES o TKIP and AES. None si encryption no es WPA.
        has_password: True si hay clave configurada.
    """
    encryption: str
    wpa_mode: str | None
    cipher: str | None
    has_password: bool

@dataclass
class WifiConfig(TypedDict):
    """
    Configuración WiFi (wireless.asp + wireless_e.asp). El equipo es solo 2,4 GHz.
    Args:
        enabled: True si la radio WiFi está encendida.
        mode: Modo 802.11 (11B/G/N Mixed, 11N Only, ...).
        channel: Canal configurado. 0 = automático.
        current_channel: Canal en uso ahora.
        bandwidth: 20MHz, 20/40MHz o 40MHz.
        ssids: Los 8 slots SSID con su estado.
        wps_enabled: True si WPS está prendido (conviene que esté apagado).
        wps_status: Texto de estado WPS del panel.
        security: Seguridad del SSID principal.
    """
    enabled: bool
    mode: str
    channel: int
    current_channel: int
    bandwidth: str
    ssids: list[WifiSsid]
    wps_enabled: bool
    wps_status: str
    security: WifiSecurity
