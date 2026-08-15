"""Driver HTTP asíncrono para el router Hitron CGNV2."""

import httpx

from src.config.settings import settings
from src.driver.ssl import get_ssl_router
from src.utils.cookie import get_clean_cookie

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
            base_url=f"https://{settings.host}", verify=get_ssl_router(), timeout=30.0
        )
        self.is_authenticated = False

    async def login(self) -> bool:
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
            "/goform/login",
            data={"user": settings.user, "pws": settings.password},
            follow_redirects=True,
        )
        user_id = await get_clean_cookie(str(response.cookies))
        self.is_authenticated = "/login.asp" not in str(response.url)
        return self.is_authenticated

    async def logout(self) -> bool:
        """
        Cierra la sesión en el router Hitron CGNV2.
        Args:
            None
        Returns:
            bool: True si la sesión se cerró correctamente, False en caso contrario.
        """
        if not self.is_authenticated:
            return self.is_authenticated
        try:
            response = await self.http.get(
                "/goform/logout"
            )
            self.is_authenticated = False
        except Exception as e:
            raise e
        return self.is_authenticated
