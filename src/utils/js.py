"""
Helpers para leer los objetos JS ("clave":"valor") que el panel Hitron CGNV2 incrusta
en el HTML.
"""

import re


def js_string(html: str, key: str, default: str = "") -> str:
    """
    Extrae el valor de "key":"valor" (o "key":valor sin comillas) del HTML.
    Args:
        html: HTML de la página.
        key: Nombre de la clave dentro del objeto JS.
        default: Valor si la clave no está.
    Returns:
        str: Valor crudo sin comillas.
    """
    match = re.search(rf'"{re.escape(key)}"\s*:\s*"([^"]*)"', html)
    if match:
        return match.group(1)
    match = re.search(rf'"{re.escape(key)}"\s*:\s*([^,\s}}]+)', html)
    return match.group(1) if match else default


def js_string_list(html: str, key: str) -> list[str]:
    """
    Extrae los strings de un array "key":[ "a", "b", ... ] del HTML.
    Args:
        html: HTML de la página.
        key: Nombre de la clave dentro del objeto JS.
    Returns:
        list[str]: Elementos del array; vacío si la clave no está.
    """
    match = re.search(rf'"{re.escape(key)}"\s*:\s*\[(.*?)\]', html, re.DOTALL)
    if not match:
        return []
    return re.findall(r'"([^"]*)"', match.group(1))


def js_flags(html: str, key: str) -> list[bool]:
    """
    Extrae una cadena de flags "1|0|0|..." como lista de booleanos.
    Args:
        html: HTML de la página.
        key: Nombre de la clave (por ejemplo SSIDHiddenInfoData).
    Returns:
        list[bool]: Un booleano por posición; vacío si la clave no está.
    """
    # La cadena termina en "|", por eso se descarta el último elemento vacío.
    return [part == "1" for part in js_string(html, key).split("|") if part]
