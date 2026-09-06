"""
Enum del estado actual de accesso de la lista de MAC'S
"""
from enum import Enum

class WifiAccess(Enum):
    """
    <select name="access_type">
        <option value="0" selected="">Permitir Todos</option>
        <option value="1">Permitir</option>
        <option value="2">Denegar</option>
    </select>
    """
    ALL = 0
    ALLOW = 1
    DENY = 2
