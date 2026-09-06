"""
Modelos de la API del router Hitron CGNV2.
"""

from dataclasses import dataclass
from typing import TypedDict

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
class StatusResponse:
    """
    Response del estado actual del router.
    Args:
        connect: True si hay conexión a internet.
        authenticated: True si está logueado.
    """
    connect: bool
    authenticated: bool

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
