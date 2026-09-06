"""Constantes de URLs del router Hitron CGNV2."""

from src.config.settings import settings

BASE_URL = f"{settings.scheme}://{settings.host}"

ROUTES: dict[str, str] = {
    # Sesión
    "login": f"{BASE_URL}/login.asp",
    "login_action": f"{BASE_URL}/goform/login",
    "logout": f"{BASE_URL}/goform/logout",
    # Equipo
    "system_info": f"{BASE_URL}/admin/cable-Systeminfo.asp",
    # WiFi: control de acceso (lista + modo), señal de clientes y configuración
    "list_macs": f"{BASE_URL}/admin/wireless_ac.asp",
    "wls_action": f"{BASE_URL}/goform/Wls",
    "wifi_signal": f"{BASE_URL}/admin/wireless_signal.asp",
    "wifi_basic": f"{BASE_URL}/admin/wireless.asp",
    "wifi_security": f"{BASE_URL}/admin/wireless_e.asp",
    # LAN: dispositivos y filtro MAC del firewall
    "lan_ip": f"{BASE_URL}/admin/feat-lan-ip.asp",
    "firewall_macfilter": f"{BASE_URL}/admin/feat-firewall-macfilter.asp",
    # Diagnóstico: enlace DOCSIS y ping
    "cable_initialization": f"{BASE_URL}/admin/cable-initial.asp",
    "lan_diag": f"{BASE_URL}/admin/popup-admin-diag.asp",
    "lan_ping": f"{BASE_URL}/goform/Ping",
}
