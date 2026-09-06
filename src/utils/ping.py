"""
Parsea el HTML del diagnóstico de ping del router Hitron CGNV2.
"""

import re

from src.constants.firmware import MIN_PING_PACKETS


def has_ping_packets(html: str, min_packets: int = MIN_PING_PACKETS) -> bool:
    """
    Indica si el ping recibió al menos `min_packets` ecos.
    Args:
        html: HTML de popup-admin-diag.asp.
        min_packets: Cantidad mínima de paquetes recibidos.
    Returns:
        True si hay al menos `min_packets` respuestas ICMP.
    """
    match = re.search(r'result\s*=\s*"([^"]*)"', html)
    if not match:
        return False
    return match.group(1).count("64 bytes from") >= min_packets
