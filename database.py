"""Conexión a MongoDB."""
import os

from dotenv import load_dotenv
from pymongo import MongoClient

# Lee las variables del archivo .env (si existe)
load_dotenv()

# La URI se toma de una variable de entorno, no se escribe en el código
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB", "examen_articulos")

if not MONGODB_URI:
    raise RuntimeError("Falta la variable de entorno MONGODB_URI")

# tz_aware=True hace que las fechas vuelvan de MongoDB con zona horaria UTC
client = MongoClient(MONGODB_URI, tz_aware=True)
db = client[MONGODB_DB]
articulos_collection = db["articulos"]
