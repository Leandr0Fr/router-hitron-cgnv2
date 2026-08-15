"""
Parsea el HTML del diagnóstico de ping del router Hitron CGNV2.
"""

import re

# Recorta startClock() hasta el primer return, para no mezclar otros "end" del HTML.
_START_CLOCK_RE = re.compile(
    r"function\s+startClock\s*\(\s*\)\s*\{(.*?)return",
    re.DOTALL,
)
# Solo la asignación real: result = "..."; el comentario de prueba usa comillas simples.
_RESULT_RE = re.compile(r'result\s*=\s*"([^"]*)"')
_PACKET_RE = re.compile(r"64 bytes from")

MIN_PING_PACKETS = 2


def has_ping_packets(html: str, min_packets: int = MIN_PING_PACKETS) -> bool:
    """
    Indica si el ping recibió al menos `min_packets` ecos.
    Args:
        html: HTML de popup-admin-diag.asp.
        min_packets: Cantidad mínima de paquetes recibidos.
    Returns:
        True si hay al menos `min_packets` respuestas ICMP.
    """
    clock_match = _START_CLOCK_RE.search(html)
    if not clock_match:
        return False

    result_match = _RESULT_RE.search(clock_match.group(1))
    if not result_match:
        return False

    packets = _PACKET_RE.findall(result_match.group(1))
    return len(packets) >= min_packets
