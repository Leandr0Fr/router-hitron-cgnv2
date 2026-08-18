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
