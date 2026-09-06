"""Driver HTTP asíncrono para el router Hitron CGNV2."""

import asyncio
import httpx

from src.config.settings import settings
from src.constants.firmware import MAX_TRUST_HOST_DEFAULT
from src.constants.urls import BASE_URL, ROUTES
from src.driver.model import (
    InternetFilterLan,
    InternetFilterWifi,
    LinkStatus,
    LoginResponse,
    MacsConnected,
    RegisteredMac,
    StatusResponse,
    SystemInfo,
    WifiClientSignal,
    WifiConfig,
)
from src.driver.ssl import get_ssl_router
from src.enums.status_list import WifiAccess
from src.exceptions.exceptions import HitronAuthError, HitronRequestError
from src.utils.cable import parse_link_status
from src.utils.cookie import get_clean_cookie
from src.utils.firewall import parse_internet_filter_lan
from src.utils.lan import parse_lan_devices
from src.utils.mac import normalize_mac
from src.utils.ping import has_ping_packets
from src.utils.system import parse_system_info
from src.utils.wireless import (
    get_actual_wifi_access,
    get_max_trust_host,
    parse_connected_macs,
    parse_registered_macs,
    parse_wifi_clients_signal,
    parse_wifi_config,
)


class Hitron:
    """
    Clase para interactuar con el router Hitron CGNV2.
    Args:
        host: Host del router Hitron CGNV2.
        user: Usuario del router Hitron CGNV2.
        password: Clave del router Hitron CGNV2.
    """

    def __init__(self) -> None:
        self.http = httpx.AsyncClient(
            base_url=BASE_URL, verify=get_ssl_router(), timeout=30.0
        )
        self.is_authenticated = False

    # -------------------------------------------- GET ---------------------------------------------

    async def logout(self) -> bool:
        """
        Cierra la sesión en el router Hitron CGNV2.
        Args:
            None
        Returns:
            bool: True si la sesión se cerró correctamente, False en caso contrario.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["logout"])
            if "/login.asp" in str(response.text):
                self.is_authenticated = False
                return True
            return False
        except httpx.HTTPError as e:
            raise HitronRequestError("Error de red al cerrar sesión") from e

    async def get_users_connected(self) -> list[str]:
        """
        Obtiene la lista de usuarios conectados al router.
        Args:
            None
        Returns:
            list[str]: Lista de usuarios conectados al router.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["list_macs"], follow_redirects=True)
            return parse_connected_macs(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la lista de los macs conectados"
            ) from e

    async def get_registered_macs(self) -> list[RegisteredMac]:
        """
        Obtiene las MACs registradas en la Wireless Control List.
        Args:
            None
        Returns:
            list[RegisteredMac]: Dispositivos registrados (nombre, índice y MAC).
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["list_macs"], follow_redirects=True)
            return parse_registered_macs(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la lista de MACs registradas"
            ) from e

    async def is_user_connected(self, mac: str) -> bool:
        """
        Indica si la MAC está entre los clientes WiFi conectados.
        Args:
            mac: Dirección MAC del cliente WiFi.
        Returns:
            bool: True si el dispositivo figura como conectado.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        mac_norm = normalize_mac(mac)
        users_connected = await self.get_users_connected()
        return mac_norm in users_connected

    async def is_mac_registered(self, mac: str) -> bool:
        """
        Indica si la MAC ya está en la lista de registradas.
        Args:
            mac: Dirección MAC del cliente WiFi.
        Returns:
            bool: True si el dispositivo ya figura como registrado.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        mac_norm = normalize_mac(mac)
        registered = await self.get_registered_macs()
        return mac_norm in [entry["mac"] for entry in registered]

    async def is_registered_list_full(self) -> bool:
        """
        Indica si la lista de MACs registradas está llena.
        Args:
            None
        Returns:
            bool: True si la lista de MACs registradas está llena.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        registered = await self.get_registered_macs()
        return len(registered) == MAX_TRUST_HOST_DEFAULT

    async def actual_access_is(self, access: WifiAccess) -> bool:
        """
        Verifica si el actual acceso es igual al propuesto.
        Args:
            access: Accesso a consultar
        Returns:
            bool: True si el accesso consultado es el que está actualmente.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["list_macs"], follow_redirects=True)
            return access == get_actual_wifi_access(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la lista de MACs registradas"
            ) from e

    async def get_lan_devices(self) -> list[MacsConnected]:
        """
        Vista completa de la LAN (WiFi + Ethernet) con nombre e IP.
        Args:
            None
        Returns:
            list[MacsConnected]: Dispositivos parseados de CpeInfoBase.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["lan_ip"], follow_redirects=True)
            return parse_lan_devices(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener los dispositivos de la LAN"
            ) from e

    async def get_wifi_clients_signal(self) -> list[WifiClientSignal]:
        """
        Señal de cada cliente WiFi asociado (RSSI, modo físico, tasa y TX).
        Args:
            None
        Returns:
            list[WifiClientSignal]: Foto del momento parseada de AllRecievedSignal.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["wifi_signal"], follow_redirects=True)
            return parse_wifi_clients_signal(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la señal de los clientes WiFi"
            ) from e

    async def get_internet_filter_lan(self) -> InternetFilterLan:
        """
        Filtro MAC del firewall: modo y tablas Allow / Deny.
        Deja al dispositivo asociado y con IP, solo le corta internet (WiFi y Ethernet).
        Args:
            None
        Returns:
            InternetFilterLan: Modo (LanAccess), tablas y tope por tabla.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(
                ROUTES["firewall_macfilter"], follow_redirects=True
            )
            return parse_internet_filter_lan(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener el filtro MAC del firewall"
            ) from e

    async def get_internet_filter_wifi(self) -> InternetFilterWifi:
        """
        Filtro de asociación WiFi: modo y Wireless Control List.
        En DENY el dispositivo queda fuera del WiFi por completo.
        Args:
            None
        Returns:
            InternetFilterWifi: Modo (WifiAccess), MACs registradas y tope de la lista.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["list_macs"], follow_redirects=True)
            return InternetFilterWifi(
                mode=get_actual_wifi_access(response.text),
                registered=parse_registered_macs(response.text),
                max_entries=get_max_trust_host(response.text),
            )
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener el filtro de acceso WiFi"
            ) from e

    async def get_link_status(self) -> LinkStatus:
        """
        Estado del enlace DOCSIS con el ISP, sin esperar el ping.
        Operativo no garantiza internet (DNS, caída aguas arriba): status() lo confirma.
        Args:
            None
        Returns:
            LinkStatus: Etapa, operativo, acceso a red y rechazo del CMTS.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(
                ROUTES["cable_initialization"], follow_redirects=True
            )
            return parse_link_status(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener el estado del enlace"
            ) from e

    async def get_system_info(self) -> SystemInfo:
        """
        Datos del equipo: modelo, serie, firmware, MACs, hora y uptime.
        Si uptime_seconds baja entre lecturas, el módem se reinició.
        Args:
            None
        Returns:
            SystemInfo: Parseado de c_systeminfo en cable-Systeminfo.asp.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["system_info"], follow_redirects=True)
            return parse_system_info(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la información del equipo"
            ) from e

    async def get_wifi_config(self) -> WifiConfig:
        """
        Configuración WiFi: radio, modo, canal, ancho, SSIDs, WPS y seguridad.
        Hace dos GET (wireless.asp y wireless_e.asp). Nunca devuelve la clave WiFi.
        Args:
            None
        Returns:
            WifiConfig: Estado completo de la radio 2,4 GHz.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            basic = await self.http.get(ROUTES["wifi_basic"], follow_redirects=True)
            security = await self.http.get(
                ROUTES["wifi_security"], follow_redirects=True
            )
            return parse_wifi_config(basic.text, security.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la configuración WiFi"
            ) from e

    # ------------------------------------------- POST ---------------------------------------------

    async def login(self) -> LoginResponse:
        """
        Inicia sesión en el router Hitron CGNV2.
        Args:
            None
        Returns:
            bool: True si la sesión se inició correctamente, False en caso contrario.
        """
        if self.is_authenticated:
            return True
        response = await self.http.post(
            ROUTES["login_action"],
            data={"user": settings.user, "pws": settings.password},
            follow_redirects=True,
        )
        user_id = await get_clean_cookie(str(response.cookies))
        self.is_authenticated = ROUTES["login"] not in str(response.url)
        return LoginResponse(token=user_id, success=self.is_authenticated)

    async def status(self, host: str = "google.com") -> StatusResponse:
        """
        Estado actual del router.
        Args:
            host: str -> url al que se le hace un ping para saber si el router tiene
            conexión a internet
        Returns
            StatusResponse: Diccionario con el estado del router (incluye el enlace DOCSIS).
        """
        if not self.is_authenticated:
            return StatusResponse(False, False)
        try:
            # Enlace con el ISP como dato adicional; el ping sigue siendo la confirmación.
            link = await self.get_link_status()
            await self.http.post(
                ROUTES["lan_ping"],
                data={"file": "feat-lan-debug", "dir": "admin/", "ping": host},
                follow_redirects=True,
            )
            # Máximo de reintentos mientras el router acumula ecos del ping.
            connect = False
            for _ in range(15):
                response = await self.http.get(
                    ROUTES["lan_diag"], follow_redirects=True
                )
                if has_ping_packets(response.text):
                    connect = True
                    break
                await asyncio.sleep(1)
            return StatusResponse(connect, True, link)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener el estado del router"
            ) from e

    async def add_registered_mac(self, name: str, mac: str) -> bool:
        """
        Agrega un dispositivo a la lista de MACs registradas.
        Args:
            name: Nombre del dispositivo.
            mac: Dirección MAC del cliente WiFi.
        Returns:
            bool: True si la MAC quedó registrada.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        mac_norm = normalize_mac(mac)
        if await self.is_mac_registered(mac_norm):
            return True
        if await self.is_registered_list_full():
            return False
        if not await self.is_user_connected(mac_norm):
            return False
        try:
            response = await self.http.post(
                ROUTES["wls_action"],
                data={
                    "file": "wireless_ac",
                    "dir": "admin/",
                    "mac": "AddFilterMac",
                    "mac0": f"{name},{mac_norm}",
                    "mac16": "",
                },
                headers={"Connection": "close"},
                follow_redirects=False,
                timeout=60.0,
            )
        except httpx.ReadTimeout:
            response = None
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error al agregar MAC a la lista de registradas."
            ) from e
        if response is not None and response.status_code not in (302, 303):
            return False
        return await self.is_mac_registered(mac_norm)

    async def remove_registered_mac(self, name: str, mac: str) -> bool:
        """
        Elimina una MAC de la lista de registradas.
        Args:
            name: Nombre del dispositivo.
            mac: Dirección MAC del cliente WiFi.
        Returns:
            bool: True si la MAC quedó eliminada.

        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        mac_norm = normalize_mac(mac)
        if not await self.is_mac_registered(mac_norm):
            return True
        try:
            response = await self.http.post(
                ROUTES["wls_action"],
                data={
                    "file": "wireless_ac",
                    "dir": "admin/",
                    "mac": "DelFilterMac",
                    "mac0": f"{name},{mac_norm}",
                    "mac16": "",
                },
                headers={"Connection": "close"},
                follow_redirects=False,
                timeout=60.0,
            )
        except httpx.ReadTimeout:
            response = None
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error al eliminar MAC de la lista de registradas."
            ) from e
        if response is not None and response.status_code not in (302, 303):
            return False
        return not await self.is_mac_registered(mac_norm)

    async def only_macs_register(self) -> bool:
        """
        Solo las MACs registradas pueden acceder al Wi-Fi.
        Args:
            None
        Returns:
            bool: True si el permiso quedó en ALLOW.
        """
        return await self._set_wifi_access(WifiAccess.ALLOW)

    async def deny_macs_register(self) -> bool:
        """
        Las MACs registradas no pueden acceder al Wi-Fi.
        Args:
            None
        Returns:
            bool: True si el permiso quedó en DENY.
        """
        return await self._set_wifi_access(WifiAccess.DENY)

    async def allow_all_macs(self) -> bool:
        """
        Todas las MACs pueden acceder al Wi-Fi.
        Args:
            None
        Returns:
            bool: True si el permiso quedó en ALL.
        """
        return await self._set_wifi_access(WifiAccess.ALL)

    async def _set_wifi_access(self, access: WifiAccess) -> bool:
        """
        Cambia el modo de acceso WiFi con POST a /goform/Wls.
        Args:
            access: Modo a aplicar (ALL, ALLOW o DENY).
        Returns:
            bool: True si el panel quedó en ese modo.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.post(
                ROUTES["wls_action"],
                data={
                    "file": "wireless_ac",
                    "dir": "admin/",
                    "mac": "",
                    "ssid_list": 0,
                    "access_type": access.value,
                },
                headers={"Connection": "close"},
                follow_redirects=False,
                timeout=60.0,
            )
        except httpx.ReadTimeout:
            response = None
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error al cambiar el acceso de las MACs registradas."
            ) from e
        if response is not None and response.status_code not in (302, 303):
            return False
        return await self.actual_access_is(access)
