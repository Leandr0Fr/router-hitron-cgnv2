"""
Módulo de errores.
"""
class HitronError(Exception):
    """Error base."""


class HitronAuthError(HitronError):
    """Problemas de login / sesión."""


class HitronRequestError(HitronError):
    """Fallo de red o respuesta inesperada."""
