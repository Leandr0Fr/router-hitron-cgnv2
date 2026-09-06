"""
Helpers de direcciones MAC compartidos por los parsers del router Hitron CGNV2.
"""


def normalize_mac(mac: str) -> str:
    """Normaliza una MAC a AA:BB:CC:DD:EE:FF en mayúsculas."""
    return mac.replace(".", ":").replace("-", ":").upper()
