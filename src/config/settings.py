"""Configuración de la aplicación."""

from pydantic import ConfigDict, Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Configuración de la aplicación.
    Variables de entorno:
    - HOST: Host del router
    - USER: Usuario del router
    - PASSWORD: Clave del router
    - SCHEME: https contra el router real; http para el mock local (serve_mock.py)
    """
    host: str = Field("HOST")
    user: str = Field("USER")
    password: str = Field("PASSWORD")
    scheme: str = Field("SCHEME")

    model_config = ConfigDict(env_file=".env")


settings = Settings() 