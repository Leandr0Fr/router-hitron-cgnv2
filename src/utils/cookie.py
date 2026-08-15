"""
Obtiene el ID de usuario de la cookie de sesión del router Hitron CGNV2.
"""

import re

async def get_clean_cookie(cookie: str) -> str:
    """
    Limpia la cookie de sesión
    Args:
    - Cookie: Cookie de sesión del router Hitron CGNV2.
    Returns:
    - str: ID de usuario de la cookie de sesión.
    """
    match = re.search(r"userid=(\d+)", cookie)
    return match.group(1) if match else ""
