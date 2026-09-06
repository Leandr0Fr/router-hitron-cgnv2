"""
Constantes del firmware / panel del router Hitron CGNV2 (3.1.2.126-SIP-AG).
Valores que usan los parsers de src/utils/ y el driver; salen del JS de cada página.
"""

# ---------------------------------------- WiFi -----------------------------------------------

# wireless_signal.asp: mapeo del panel del modo físico crudo al nombre 802.11.
PHY_MODES: dict[str, str] = {"HTMIX": "11N", "OFDM": "11G", "CCK": "11B"}

# wireless_ac.asp (MAX_TRUST_HOST) y feat-firewall-macfilter.asp (maxTrustHost):
# tope de entradas por lista si la página no lo informa.
MAX_TRUST_HOST_DEFAULT = 16

# wireless.asp: <select name="ModeAssign"> (WlsMode).
WIFI_MODES: dict[str, str] = {
    "0": "11B/G Mixed",
    "1": "11B Only",
    "4": "11G Only",
    "6": "11N Only",
    "7": "11G/N Mixed",
    "9": "11B/G/N Mixed",
}

# wireless.asp: <select name="ChannelBW"> (WlsHtBW).
WIFI_BANDWIDTHS: dict[str, str] = {"0": "20MHz", "1": "20/40MHz", "2": "40MHz"}

# wireless.asp: Channel = 0 significa selección automática.
WIFI_CHANNEL_AUTO = 0

# wireless_e.asp: <select name="Encrypt_type"> (encrypyType).
WIFI_ENCRYPTIONS: dict[str, str] = {"0": "None", "1": "WEP", "2": "WPA-Personal"}

# wireless_e.asp: <select name="WPAMode"> (wpaMode).
WIFI_WPA_MODES: dict[str, str] = {
    "4": "WPA-PSK",
    "5": "WPA2-PSK",
    "6": "Auto (WPA-PSK or WPA2-PSK)",
}

# wireless_e.asp: <select name="Ciphertype"> (cipherType).
WIFI_CIPHERS: dict[str, str] = {"2": "TKIP", "3": "AES", "4": "TKIP and AES"}

# ---------------------------------------- DOCSIS ---------------------------------------------

# cable-initial.asp: el panel enmascara cable_status con 0xffff antes de usarlo.
CABLE_STATUS_MASK = 0xFFFF

# Etapa en la que el módem queda operativo (Traffic Enable) y rechazo del CMTS.
STAGE_OPERATIONAL = 12
STAGE_REFUSED_BY_CMTS = 13

# Desde esta etapa el panel muestra Network Access (Permitted / Denied).
STAGE_NETWORK_ACCESS_MIN = 10

# Etapas intermedias/de error en las que el panel todavía no muestra Network Access.
STAGES_WITHOUT_ACCESS: frozenset[int] = frozenset({14, 15, 16, 17, 22, 23})

# ---------------------------------------- Ping -----------------------------------------------

# popup-admin-diag.asp: ecos ICMP mínimos para dar el ping por bueno.
MIN_PING_PACKETS = 2
