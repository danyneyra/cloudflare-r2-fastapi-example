import boto3
from botocore.exceptions import ClientError
from .config import settings
from fastapi import UploadFile, HTTPException
from typing import Optional
from datetime import datetime

# Tipos de documentos permitidos para subir a R2
ALLOWED_FILE_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "text/plain": "txt",
    # Agrega más tipos de archivos según sea necesario
}


# Tamaño máximo permitido para los archivos (en bytes)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


class R2Client:
    def __init__(self):
        """Inicializa el cliente de R2 utilizando las credenciales y configuraciones proporcionadas en el archivo .env.
        Verifica que todas las configuraciones necesarias estén presentes antes de crear el cliente."""
        if not all(
            [
                settings.R2_ACCESS_KEY_ID,
                settings.R2_SECRET_ACCESS_KEY,
                settings.R2_BUCKET_NAME,
                settings.R2_ACCOUNT_ID,
                settings.R2_ENDPOINT_URL,
            ]
        ):
            raise ValueError(
                "R2 configuration is incomplete. Please check your .env file."
            )

        self.bucket_name = settings.R2_BUCKET_NAME
        self.account_id = settings.R2_ACCOUNT_ID
        self.endpoint_url = f"https://{self.account_id}.r2.cloudflarestorage.com"

        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            endpoint_url=self.endpoint_url,
            region_name="auto",  # R2 no requiere una región específica
        )

    def _validate_file(self, file: UploadFile) -> None:
        """Valida el tipo y tamaño del archivo antes de subirlo a R2.
        Lanza una excepción si el archivo no cumple con los requisitos."""
        if file.content_type not in ALLOWED_FILE_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"File type '{file.content_type}' is not allowed. Allowed types: {', '.join(ALLOWED_FILE_TYPES.keys())}.",
            )

        file_size = len(file.file.read())
        file.file.seek(0)  # Reinicia el puntero del archivo después de leerlo

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds the maximum limit of {MAX_FILE_SIZE / (1024 * 1024)} MB.",
            )

    def generate_unique_filename(self, original_filename: str, folder: str) -> str:
        """Genera un nombre de archivo único utilizando el nombre original y una marca de tiempo.
        Esto ayuda a evitar colisiones de nombres en R2."""
        import os
        import uuid

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_id = str(uuid.uuid4())[:8]  # Genera un ID único corto

        extension = os.path.splitext(original_filename)[1]

        filename = f"{timestamp}_{unique_id}{extension}"

        if folder:
            filename = f"{folder}/{filename}"

        return filename

    def get_document_metadata(self, key: str) -> dict:
        """Obtiene los metadatos de un documento almacenado en R2 utilizando su clave (key).
        Lanza una excepción si el documento no se encuentra o si ocurre un error inesperado."""
        try:
            response = self.s3_client.head_object(Bucket=self.bucket_name, Key=key)
            return {
                "key": key,
                "size": response.get("ContentLength"),
                "content_type": response.get("ContentType", "application/octet-stream"),
                "last_modified": response.get("LastModified"),
                "metadata": response.get("Metadata", {}),
            }
        except ClientError as e:
            print(f"ERROR: [R2_CLIENT]: {e}")
            raise HTTPException(status_code=404, detail=f"File not found: {e}")
        except Exception as e:
            print(f"ERROR: [R2_UNEXPECTED]: {e}")
            raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")

    async def upload_file(
        self,
        file: UploadFile,
        folder: str = "documents",
        metadata: Optional[dict] = None,
    ) -> dict:

        # Valida el archivo antes de subirlo
        self._validate_file(file)

        try:
            # Leer el contenido del archivo para obtener su tamaño y luego reiniciar el puntero
            file_content = await file.read()

            # Genera un nombre de archivo único utilizando el nombre original y una marca de tiempo
            unique_filename = self.generate_unique_filename(
                file.filename or "document", folder
            )

            # Prepara los metadatos para la subida
            upload_metadata = metadata or {}
            upload_metadata.update(
                {
                    "original_filename": file.filename or "unknown",
                    "content_type": file.content_type,
                    "uploaded_at": datetime.now().isoformat(),
                }
            )

            # Sube el archivo a R2
            self.s3_client.put_object(
                Body=file_content,
                Bucket=self.bucket_name,
                Key=unique_filename,
                Metadata=upload_metadata,
                ContentType=file.content_type,
            )

            # Construye la URL del archivo subido
            file_url = f"{self.endpoint_url}/{unique_filename}"

            return {
                "url": file_url,
                "key": unique_filename,
                "size": len(file_content),
                "content_type": file.content_type,
                "original_filename": file.filename or "unknown",
                "folder": folder,
            }
        except ClientError as e:
            print(f"R2 Client error: {e.response['Error']['Message']}")
            raise HTTPException(
                status_code=500,
                detail=f"R2 Client error: {e.response['Error']['Message']}",
            )
        except Exception as e:
            print(f"Error uploading file: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error uploading file: {str(e)}"
            )

    async def upload_multiple_files(
        self,
        files: list[UploadFile],
        folder: str = "documents",
        metadata: Optional[dict] = None,
    ) -> list[dict]:
        """Permite subir múltiples archivos a R2 en una sola operación.
        Valida cada archivo individualmente y devuelve un resumen de los resultados."""
        results = []
        for file in files:
            result = await self.upload_file(file, folder, metadata)
            results.append(result)
        return results

    def download_file(self, key: str) -> bytes:
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=key)
            return response["Body"].read()
        except ClientError as e:
            print(f"R2 Client error: {e.response['Error']['Message']}")
            raise HTTPException(
                status_code=500,
                detail=f"R2 Client error: {e.response['Error']['Message']}",
            )
        except Exception as e:
            print(f"Error downloading file: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error downloading file: {str(e)}"
            )

    def delete_file(self, key: str) -> None:
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
        except ClientError as e:
            print(f"R2 Client error: {e.response['Error']['Message']}")
            raise HTTPException(
                status_code=500,
                detail=f"R2 Client error: {e.response['Error']['Message']}",
            )
        except Exception as e:
            print(f"Error deleting file: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error deleting file: {str(e)}"
            )


# Instancia global del cliente de R2 para ser utilizada en toda la aplicación
r2_client = R2Client()


# Función de utilidad para obtener metadata de un archivo en R2
def get_file_metadata_from_r2(key: str) -> dict:
    return r2_client.get_document_metadata(key)


# Función de utilidad para subir archivos a R2, que puede ser utilizada en los endpoints de FastAPI
async def upload_file_to_r2(
    file: UploadFile, folder: str, metadata: Optional[dict] = None
) -> dict:
    return await r2_client.upload_file(file, folder, metadata)


# Función de utilidad para subir múltiples archivos a R2
async def upload_multiple_files_to_r2(
    files: list[UploadFile], folder: str = "documents", metadata: Optional[dict] = None
) -> list[dict]:
    return await r2_client.upload_multiple_files(files, folder, metadata)


# Función de utilidad para descargar archivos desde R2
def download_file_from_r2(key: str) -> bytes:
    return r2_client.download_file(key)


# Función de utilidad para eliminar archivos desde R2
def delete_file_from_r2(key: str) -> None:
    r2_client.delete_file(key)
