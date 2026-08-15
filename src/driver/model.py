"""
Modelos de la API de login del router Hitron CGNV2.
"""

from dataclasses import dataclass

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
