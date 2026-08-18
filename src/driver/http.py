"""Driver HTTP asíncrono para el router Hitron CGNV2."""

import asyncio
import httpx

from src.config.settings import settings
from src.constants.urls import BASE_URL, ROUTES
from src.driver.model import LoginResponse, PermittedUser, StatusResponse
from src.driver.ssl import get_ssl_router
from src.exceptions.exceptions import HitronAuthError, HitronRequestError
from src.utils.cookie import get_clean_cookie
from src.utils.ping import has_ping_packets
from src.utils.wireless import parse_connected_macs, parse_permitted_users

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
        return LoginResponse(
            token=user_id,
            success=self.is_authenticated
        )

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

    async def status(self, host: str = "google.com") -> StatusResponse:
        """
        Estado actual del router.
        Args:
            host: str -> url al que se le hace un ping para saber si el router tiene 
            conexión a internet
        Returns
            StatusResponse: Diccionario con el estado del router.
        """
        if not self.is_authenticated:
            return StatusResponse(False, False)
        try:
            await self.http.post(
                ROUTES["lan_ping"],
                data={"file": "feat-lan-debug", "dir": "admin/", "ping": host},
                follow_redirects=True,
            )
            # Máximo de reintentos mientras el router acumula ecos del ping.
            connect = False
            for _ in range(15):
                response = await self.http.get(ROUTES["lan_diag"], follow_redirects=True)
                if has_ping_packets(response.text):
                    connect = True
                    break
                await asyncio.sleep(1)
            return StatusResponse(connect, True)
        except httpx.HTTPError as e:
            raise HitronRequestError("Error de red al obtener el estado del router") from e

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

    async def get_users_permitted(self) -> list[PermittedUser]:
        """
        Obtiene la lista de control WiFi (nombre, índice y MAC).
        Args:
            None
        Returns:
            list[PermittedUser]: Dispositivos de la Wireless Control List.
        """
        if not self.is_authenticated:
            raise HitronAuthError("Es necesario loguearse previamente")
        try:
            response = await self.http.get(ROUTES["list_macs"], follow_redirects=True)
            return parse_permitted_users(response.text)
        except httpx.HTTPError as e:
            raise HitronRequestError(
                "Error de red al obtener la lista de macs permitidos"
            ) from e
