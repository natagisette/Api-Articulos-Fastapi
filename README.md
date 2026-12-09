# API REST de Artículos — FastAPI + MongoDB

API REST para administrar artículos con un CRUD completo.
El borrado es **lógico**: el DELETE no elimina el documento, solo cambia `activo` de `True` a `False`.

## Tecnologías

- Python 3.10 o superior
- FastAPI
- Pydantic v2 (validación de datos)
- MongoDB + PyMongo
- Uvicorn (servidor)

## Estructura

```
app/
├── __init__.py      # marca la carpeta como paquete de Python
├── main.py          # instancia FastAPI y los 5 endpoints
├── database.py      # conexión a MongoDB
└── schemas.py       # modelos Pydantic de entrada y salida
requirements.txt
.env.example
README.md
```

## 1. Instalación

```bash
python -m venv venv

# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

## 2. Configurar la variable de entorno de MongoDB

La URI de conexión se lee de la variable de entorno `MONGODB_URI`. No hay credenciales en el código.

**Opción A: archivo `.env`.** Copiar `.env.example` con el nombre `.env` y completar:

```
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=examen_articulos
```

**Opción B: variable en la terminal.**

```bash
# Windows (PowerShell)
$env:MONGODB_URI="mongodb://localhost:27017"
# Linux / macOS
export MONGODB_URI="mongodb://localhost:27017"
```

`MONGODB_DB` es opcional (por defecto vale `examen_articulos`). La colección se llama `articulos`.
Si se usa MongoDB Atlas, se pega la URI que da Atlas en `MONGODB_URI`.

## 3. Levantar la API

Desde la carpeta raíz del proyecto:

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Documentación automática (Swagger): http://127.0.0.1:8000/docs

## Endpoints

| Método | Ruta              | Descripción                                        | Códigos       |
|--------|-------------------|----------------------------------------------------|---------------|
| POST   | `/articulos`      | Crea un artículo activo con fechas del servidor    | 201, 422      |
| GET    | `/articulos`      | Lista los artículos activos                        | 200           |
| GET    | `/articulos/{id}` | Devuelve un artículo activo por su id              | 200, 404, 422 |
| PUT    | `/articulos/{id}` | Reemplaza nombre, descripción y precio             | 200, 404, 422 |
| DELETE | `/articulos/{id}` | Baja lógica (`activo = False`)                     | 200, 404, 422 |

## Reglas

- `nombre`: obligatorio, de 3 a 100 caracteres.
- `descripcion`: obligatoria, hasta 500 caracteres.
- `precio`: obligatorio, mayor a 0.
- Las fechas las genera el servidor en UTC. Si el cliente manda fechas o `activo`, se ignoran.
- `fecha_creacion` no se modifica nunca. `fecha_modificacion` se actualiza en cada PUT y DELETE.
- Un id con formato inválido responde 422.
- Un artículo inactivo no aparece en el listado. GET, PUT y DELETE sobre él responden 404.
- El `_id` de MongoDB se devuelve como `id` (string).

## Ejemplo (Postman o curl)

`POST http://127.0.0.1:8000/articulos` con body JSON:

```json
{
  "nombre": "Teclado mecánico",
  "descripcion": "Switches rojos",
  "precio": 45999.99
}
```

Respuesta `201 Created`:

```json
{
  "id": "6750a1f2c3b4d5e6f7a8b9c0",
  "nombre": "Teclado mecánico",
  "descripcion": "Switches rojos",
  "precio": 45999.99,
  "fecha_creacion": "2026-12-07T04:00:00.123000Z",
  "fecha_modificacion": "2026-12-07T04:00:00.123000Z",
  "activo": true
}
```
