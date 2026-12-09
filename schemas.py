"""Modelos Pydantic: definen qué datos entran y qué datos salen de la API."""
from datetime import datetime

from pydantic import BaseModel, Field


class ArticuloIn(BaseModel):
    """Datos que manda el cliente en POST y PUT.

    Solo tiene los tres campos del artículo. Si el cliente manda otros
    campos (por ejemplo fechas o activo), Pydantic los ignora.
    """

    nombre: str = Field(..., min_length=3, max_length=100)
    descripcion: str = Field(..., max_length=500)
    precio: float = Field(..., gt=0)  # gt = mayor que 0


class ArticuloOut(BaseModel):
    """Datos que devuelve la API en cada respuesta."""

    id: str
    nombre: str
    descripcion: str
    precio: float
    fecha_creacion: datetime
    fecha_modificacion: datetime
    activo: bool
