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
    """
    host: str = Field("HOST")
    user: str = Field("USER")
    password: str = Field("PASSWORD")

    model_config = ConfigDict(env_file=".env")


settings = Settings() 