"""Constantes de URLs del router Hitron CGNV2."""

from src.config.settings import settings

BASE_URL = f"https://{settings.host}"

ROUTES: dict[str, str] = {
    "login": f"{BASE_URL}/login.asp",
    "login_action": f"{BASE_URL}/goform/login",
    "logout": f"{BASE_URL}/goform/logout",
    "main_menu": f"{BASE_URL}/admin/cable-Systeminfo.asp",
    "cable_initialization": f"{BASE_URL}/admin/cable-initial.asp",
    "cable_status": f"{BASE_URL}/admin/cable-status.asp",
    "list_macs": f"{BASE_URL}/admin/wireless_ac.asp",
    # CGI GoAhead que aplica altas/bajas de la Wireless Control List.
    "wls_action": f"{BASE_URL}/goform/Wls",
    "cable_password": f"{BASE_URL}/admin/cable-password.asp",
    "cable_spectrum": f"{BASE_URL}/admin/cable-spectrum.asp",
    "cable_events": f"{BASE_URL}/admin/cable-eventlog.asp",
    "basic": f"{BASE_URL}/admin/setup-capability.asp",
    "lan_ip": f"{BASE_URL}/admin/feat-lan-ip.asp",
    "lan_debug": f"{BASE_URL}/admin/feat-lan-debug.asp",
    "lan_diag": f"{BASE_URL}/admin/popup-admin-diag.asp",
    "lan_ping": f"{BASE_URL}/goform/Ping",
    "firewall": f"{BASE_URL}/admin/feat-firewall.asp",
    "parental_control": f"{BASE_URL}/admin/parent-website.asp",
    "wifi": f"{BASE_URL}/admin/wireless.asp",
    "emta": f"{BASE_URL}/admin/mta-status.asp",
    "vpn": f"{BASE_URL}/admin/feat-vpn-passthrough.asp",
    "help": f"{BASE_URL}/admin/help.asp",
}