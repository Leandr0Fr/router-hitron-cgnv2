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


class LanAccess(Enum):
    """
    Modo del filtro MAC del firewall (feat-firewall-macfilter.asp, "accessType").
    A diferencia de WifiAccess, el dispositivo sigue asociado y con IP: solo pierde internet.
        0 -> Allow-All: las tablas no filtran.
        1 -> Allow: solo la tabla Allow tiene internet.
        2 -> Deny: la tabla Deny queda sin internet.
    """
    ALL = 0
    ALLOW = 1
    DENY = 2
