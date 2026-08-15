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
