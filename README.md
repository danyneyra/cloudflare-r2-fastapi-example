# Cloudflare R2 + FastAPI - Ejemplo de uso

API de ejemplo construida con FastAPI que demuestra cómo integrar y utilizar Cloudflare R2 para el almacenamiento de archivos. Este proyecto implementa operaciones CRUD completas para gestión de archivos.

## 🚀 Características

- ✅ **Subida de archivos individuales** - Sube un archivo a la vez con validaciones
- ✅ **Subida de múltiples archivos** - Sube varios archivos simultáneamente
- ✅ **Descarga de archivos** - Descarga archivos almacenados en R2
- ✅ **Eliminación de archivos** - Elimina archivos de R2
- ✅ **Validación de tipos de archivo** - Solo permite tipos de archivos específicos
- ✅ **Validación de tamaño** - Limita el tamaño máximo de los archivos (50 MB)
- ✅ **Nombres únicos** - Genera automáticamente nombres únicos para evitar colisiones
- ✅ **Metadatos personalizados** - Almacena información adicional con cada archivo
- ✅ **Organización por carpetas** - Estructura los archivos en carpetas dentro del bucket

## 📁 Estructura del Proyecto

```
r2-fastapi-example/
├── core/
│   ├── config.py          # Configuración y variables de entorno
│   └── r2.py             # Cliente de R2 y funciones de utilidad
├── routes/
│   └── r2.py             # Endpoints de la API
├── main.py               # Punto de entrada de la aplicación
├── requirements.txt      # Dependencias del proyecto
├── example.env          # Plantilla de variables de entorno
└── README.md            # Este archivo
```

## 📋 Requisitos previos

- Python 3.8 o superior
- Una cuenta de Cloudflare con acceso a R2
- Credenciales de R2 (Access Key ID y Secret Access Key)
- Un bucket de R2 creado

## 🛠️ Instalación

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/danyneyra/cloudflare-r2-fastapi-example.git
   cd cloudflare-r2-fastapi-example
   ```

2. **Crear un entorno virtual**
   ```bash
   python -m venv venv
   ```

3. **Activar el entorno virtual**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuración

1. **Crear el archivo `.env`** a partir del archivo de ejemplo:
   ```bash
   cp example.env .env
   ```

2. **Configurar las variables de entorno** en el archivo `.env`:
   ```env
   R2_ACCESS_KEY_ID="tu_access_key_id"
   R2_SECRET_ACCESS_KEY="tu_secret_access_key"
   R2_BUCKET_NAME="nombre_de_tu_bucket"
   R2_ACCOUNT_ID="tu_account_id"
   R2_ENDPOINT_URL="https://{tu_account_id}.r2.cloudflarestorage.com"
   ```

### ¿Cómo obtener las credenciales de R2?

1. Inicia sesión en tu [Dashboard de Cloudflare](https://dash.cloudflare.com/)
2. Ve a **R2** en el menú lateral
3. Crea un bucket si aún no tienes uno
4. Ve a **Manage R2 API Tokens**
5. Crea un nuevo token de API con permisos de lectura y escritura
6. Copia el **Access Key ID** y **Secret Access Key**
7. Tu **Account ID** lo encuentras en la URL del dashboard o en la sección de R2

## 🚀 Uso

### Iniciar el servidor

```bash
uvicorn main:app --reload
```

El servidor se iniciará en `http://127.0.0.1:8000`

### Documentación interactiva

FastAPI genera automáticamente documentación interactiva:

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## 📡 Endpoints de la API

### 1. Endpoint raíz

**GET** `/`

Mensaje de bienvenida.

**Respuesta:**
```json
{
  "message": "Welcome to the R2 FastAPI Example!"
}
```

### 2. Subir un archivo

**POST** `/r2/upload`

Sube un archivo individual a R2.

**Parámetros:**
- `file` (required): El archivo a subir
- `folder` (optional): Carpeta de destino (por defecto: "documents")

**Ejemplo con cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/r2/upload?folder=images" \
  -F "file=@/ruta/a/tu/imagen.jpg"
```

**Respuesta exitosa:**
```json
{
  "success": true,
  "message": "File uploaded successfully",
  "file": {
    "url": "https://{account_id}.r2.cloudflarestorage.com/images/20260221123045_a1b2c3d4.jpg",
    "key": "images/20260221123045_a1b2c3d4.jpg",
    "size": 245678,
    "content_type": "image/jpeg",
    "original_filename": "imagen.jpg",
    "folder": "images"
  }
}
```

### 3. Subir múltiples archivos

**POST** `/r2/upload-multiple`

Sube varios archivos a R2 en una sola petición.

**Parámetros:**
- `files` (required): Lista de archivos a subir
- `folder` (optional): Carpeta de destino (por defecto: "documents")

**Ejemplo con cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/r2/upload-multiple?folder=documents" \
  -F "files=@/ruta/archivo1.pdf" \
  -F "files=@/ruta/archivo2.pdf"
```

**Respuesta exitosa:**
```json
{
  "success": true,
  "message": "Files uploaded successfully",
  "results": [
    {
      "url": "https://{account_id}.r2.cloudflarestorage.com/documents/20260221123045_a1b2c3d4.pdf",
      "key": "documents/20260221123045_a1b2c3d4.pdf",
      "size": 123456,
      "content_type": "application/pdf",
      "original_filename": "archivo1.pdf",
      "folder": "documents"
    },
    {
      "url": "https://{account_id}.r2.cloudflarestorage.com/documents/20260221123046_e5f6g7h8.pdf",
      "key": "documents/20260221123046_e5f6g7h8.pdf",
      "size": 234567,
      "content_type": "application/pdf",
      "original_filename": "archivo2.pdf",
      "folder": "documents"
    }
  ]
}
```

### 4. Descargar un archivo

**GET** `/r2/download/{key:path}`

Descarga un archivo desde R2 utilizando su key.

**Parámetros:**
- `key` (path): La ruta completa del archivo en R2 (ejemplo: "documents/archivo.pdf")

**Ejemplo con cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/r2/download/documents/20260221123045_a1b2c3d4.pdf" \
  -o archivo_descargado.pdf
```

**Ejemplo en el navegador:**
```
http://127.0.0.1:8000/r2/download/documents/20260221123045_a1b2c3d4.pdf
```

### 5. Eliminar un archivo

**DELETE** `/r2/delete/{key:path}`

Elimina un archivo de R2.

**Parámetros:**
- `key` (path): La ruta completa del archivo en R2

**Ejemplo con cURL:**
```bash
curl -X DELETE "http://127.0.0.1:8000/r2/delete/documents/20260221123045_a1b2c3d4.pdf"
```

**Respuesta exitosa:**
```json
{
  "success": true,
  "message": "File deleted successfully"
}
```

## 📝 Tipos de archivos permitidos

El sistema actualmente acepta los siguientes tipos de archivos:

- **Imágenes**: JPEG (.jpg), PNG (.png)
- **Documentos**: PDF (.pdf), DOCX (.docx), TXT (.txt)

Para agregar más tipos de archivos, modifica el diccionario `ALLOWED_FILE_TYPES` en [core/r2.py](core/r2.py):

```python
ALLOWED_FILE_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "application/pdf": "pdf",
    # Agrega más tipos aquí
}
```

## ⚡ Límites y validaciones

- **Tamaño máximo de archivo**: 50 MB
- **Tipos de archivo**: Solo los especificados en `ALLOWED_FILE_TYPES`
- **Nombres de archivo**: Se generan automáticamente nombres únicos para evitar sobrescrituras

Para modificar el tamaño máximo permitido, edita la constante `MAX_FILE_SIZE` en [core/r2.py](core/r2.py):

```python
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
```

## 🔐 Seguridad

- Las credenciales se almacenan en variables de entorno (`.env`)
- Nunca subas tu archivo `.env` al repositorio
- El archivo `.env` debe estar incluido en `.gitignore`
- Las claves de API de R2 tienen permisos configurables - usa el mínimo necesario

## 🧪 Pruebas con Python

También puedes probar los endpoints usando Python y `requests`:

```python
import requests

# Subir un archivo
with open('imagen.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://127.0.0.1:8000/r2/upload?folder=images', files=files)
    print(response.json())

# Subir múltiples archivos
files = [
    ('files', open('archivo1.pdf', 'rb')),
    ('files', open('archivo2.pdf', 'rb'))
]
response = requests.post('http://127.0.0.1:8000/r2/upload-multiple?folder=documents', files=files)
print(response.json())

# Descargar un archivo
response = requests.get('http://127.0.0.1:8000/r2/download/documents/20260221123045_a1b2c3d4.pdf')
with open('descargado.pdf', 'wb') as f:
    f.write(response.content)

# Eliminar un archivo
response = requests.delete('http://127.0.0.1:8000/r2/delete/documents/20260221123045_a1b2c3d4.pdf')
print(response.json())
```

## 🛠️ Tecnologías utilizadas

- **[FastAPI](https://fastapi.tiangolo.com/)** - Framework web moderno y rápido
- **[Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)** - SDK de AWS para Python (compatible con R2)
- **[Cloudflare R2](https://www.cloudflare.com/products/r2/)** - Almacenamiento de objetos compatible con S3
- **[Pydantic](https://docs.pydantic.dev/)** - Validación de datos
- **[Uvicorn](https://www.uvicorn.org/)** - Servidor ASGI de alto rendimiento

## 📚 Recursos adicionales

- [Documentación oficial de Cloudflare R2](https://developers.cloudflare.com/r2/)
- [Documentación de FastAPI](https://fastapi.tiangolo.com/)
- [Compatibilidad de R2 con S3 API](https://developers.cloudflare.com/r2/api/s3/api/)


## 👤 Autor

**Dany Neyra**
- GitHub: [@danyneyra](https://github.com/danyneyra)

---

⭐ Si este proyecto te fue útil, considera darle una estrella en GitHub!
