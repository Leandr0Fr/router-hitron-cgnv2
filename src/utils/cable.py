"""
Parsea el HTML de inicialización DOCSIS (cable-initial.asp) del router Hitron CGNV2.
"""

from src.constants.firmware import (
    CABLE_STATUS_MASK,
    STAGE_NETWORK_ACCESS_MIN,
    STAGE_OPERATIONAL,
    STAGE_REFUSED_BY_CMTS,
    STAGES_WITHOUT_ACCESS,
)
from src.driver.model import LinkStatus
from src.utils.js import js_string


def parse_link_status(html: str) -> LinkStatus:
    """
    Extrae el estado del enlace con el ISP desde el objeto c_initial.
    Args:
        html: HTML de /admin/cable-initial.asp.
    Returns:
        LinkStatus: etapa cruda, operativo, acceso a red y rechazo del CMTS.
    """
    stage_raw = js_string(html, "cable_status")
    if not stage_raw:
        raise ValueError("No se encontró cable_status en el HTML")
    stage = int(stage_raw) & CABLE_STATUS_MASK

    network_access: bool | None = None
    if stage >= STAGE_NETWORK_ACCESS_MIN and stage not in STAGES_WITHOUT_ACCESS:
        value = js_string(html, "networkaccess")
        network_access = True if value == "1" else False if value == "0" else None

    return LinkStatus(
        stage=stage,
        operational=stage == STAGE_OPERATIONAL,
        network_access=network_access,
        refused_by_cmts=stage == STAGE_REFUSED_BY_CMTS,
    )
