"""API REST de artículos con FastAPI y MongoDB.

CRUD completo con borrado lógico: el DELETE no borra el documento,
solo cambia activo a False.
"""
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import FastAPI, HTTPException
from pymongo import ReturnDocument

from app.database import articulos_collection
from app.schemas import ArticuloIn, ArticuloOut

app = FastAPI(
    title="API de Artículos",
    description="CRUD de artículos con FastAPI y MongoDB. El borrado es lógico (activo = False).",
    version="1.0.0",
)


# ----------------------------- Funciones auxiliares -----------------------------

def validar_id(id: str) -> ObjectId:
    """Si el id no es un ObjectId válido, responde 422. Si es válido, lo convierte."""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=422, detail="El id no es un ObjectId válido")
    return ObjectId(id)


def ahora() -> datetime:
    """Fecha y hora actual en UTC, generada por el servidor.

    Se recorta a milisegundos porque MongoDB guarda las fechas con esa precisión.
    """
    fecha = datetime.now(timezone.utc)
    return fecha.replace(microsecond=fecha.microsecond // 1000 * 1000)


def documento_a_articulo(doc: dict) -> ArticuloOut:
    """Convierte un documento de MongoDB en el modelo de salida (_id pasa a id string)."""
    return ArticuloOut(
        id=str(doc["_id"]),
        nombre=doc["nombre"],
        descripcion=doc["descripcion"],
        precio=doc["precio"],
        fecha_creacion=doc["fecha_creacion"],
        fecha_modificacion=doc["fecha_modificacion"],
        activo=doc["activo"],
    )


# ----------------------------------- Endpoints ----------------------------------

@app.post("/articulos", response_model=ArticuloOut, status_code=201,
          tags=["Artículos"], summary="Crear artículo")
def crear_articulo(articulo: ArticuloIn):
    """Crea un artículo activo. Las fechas las pone el servidor."""
    fecha = ahora()
    nuevo = articulo.model_dump()
    nuevo["fecha_creacion"] = fecha
    nuevo["fecha_modificacion"] = fecha
    nuevo["activo"] = True

    resultado = articulos_collection.insert_one(nuevo)
    nuevo["_id"] = resultado.inserted_id
    return documento_a_articulo(nuevo)


@app.get("/articulos", response_model=list[ArticuloOut],
         tags=["Artículos"], summary="Listar artículos activos")
def listar_articulos():
    """Devuelve solo los artículos activos."""
    documentos = articulos_collection.find({"activo": True})
    return [documento_a_articulo(doc) for doc in documentos]


@app.get("/articulos/{id}", response_model=ArticuloOut,
         tags=["Artículos"], summary="Obtener artículo por id")
def obtener_articulo(id: str):
    """Devuelve un artículo activo por su id. Si no existe o está inactivo: 404."""
    object_id = validar_id(id)
    doc = articulos_collection.find_one({"_id": object_id, "activo": True})
    if doc is None:
        raise HTTPException(status_code=404, detail="Artículo no encontrado")
    return documento_a_articulo(doc)


@app.put("/articulos/{id}", response_model=ArticuloOut,
         tags=["Artículos"], summary="Modificar artículo")
def actualizar_articulo(id: str, articulo: ArticuloIn):
    """Reemplaza nombre, descripción y precio, y actualiza fecha_modificacion.

    fecha_creacion no se modifica. Si el artículo no existe o está inactivo: 404.
    """
    object_id = validar_id(id)
    cambios = articulo.model_dump()
    cambios["fecha_modificacion"] = ahora()

    # Busca el artículo activo, aplica los cambios con $set
    # y devuelve el documento ya actualizado (ReturnDocument.AFTER)
    doc = articulos_collection.find_one_and_update(
        {"_id": object_id, "activo": True},
        {"$set": cambios},
        return_document=ReturnDocument.AFTER,
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Artículo no encontrado")
    return documento_a_articulo(doc)


@app.delete("/articulos/{id}", response_model=ArticuloOut,
            tags=["Artículos"], summary="Dar de baja artículo (borrado lógico)")
def eliminar_articulo(id: str):
    """Borrado lógico: pone activo en False y actualiza fecha_modificacion.

    El documento queda guardado en la base. Si ya estaba inactivo: 404.
    """
    object_id = validar_id(id)
    doc = articulos_collection.find_one_and_update(
        {"_id": object_id, "activo": True},
        {"$set": {"activo": False, "fecha_modificacion": ahora()}},
        return_document=ReturnDocument.AFTER,
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Artículo no encontrado")
    return documento_a_articulo(doc)
