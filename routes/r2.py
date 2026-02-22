from fastapi import APIRouter, UploadFile, File, Response
from core.r2 import (
    delete_file_from_r2,
    download_file_from_r2,
    get_file_metadata_from_r2,
    upload_file_to_r2,
    upload_multiple_files_to_r2,
)

router = APIRouter(prefix="/r2", tags=["R2"])


@router.post("/upload")
async def upload_file(file: UploadFile = File(...), folder: str = "documents"):
    """
    Subir un archivo a R2. El archivo se almacenará en la carpeta especificada (por defecto "documents").

    - **file**: El archivo a subir.
    - **folder**: La carpeta en R2 donde se almacenará el archivo (opcional, por defecto "documents").
    """

    result = await upload_file_to_r2(file, folder, metadata={"uploaded_by": "groguu"})
    return {
        "success": True,
        "message": "File uploaded successfully",
        "file": result,
    }


@router.post("/upload-multiple")
async def upload_multiple_files(
    files: list[UploadFile] = File(...), folder: str = "documents"
):
    """Subir múltiples archivos a R2. Los archivos se almacenarán en la carpeta especificada (por defecto "documents").

    - **files**: La lista de archivos a subir.
    - **folder**: La carpeta en R2 donde se almacenarán los archivos (opcional, por defecto "documents").
    """

    results = await upload_multiple_files_to_r2(
        files, folder, metadata={"uploaded_by": "groguu"}
    )
    return {
        "success": True,
        "message": "Files uploaded successfully",
        "results": results,
    }


@router.get("/download/{key:path}")
def download_file(key: str):
    """
    Descargar un archivo desde R2 utilizando su key.

    - **key**: La key del archivo en R2 (puede incluir la ruta si el archivo está dentro de una carpeta).

    """

    # Obtener metadata del archivo (opcional, para verificar que el archivo existe antes de descargarlo)
    metadata = get_file_metadata_from_r2(key)

    # Obtener el contenido del archivo desde R2
    file_content = download_file_from_r2(key)

    # Extraer el nombre del archivo del key (si el key tiene una estructura de carpeta)
    filename = key.split("/")[-1] if "/" in key else key

    return Response(
        content=file_content,
        media_type=metadata.get("content_type", "application/octet-stream"),
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/delete/{key:path}")
def delete_file(key: str):
    """
    Eliminar un archivo de R2 utilizando su key.

    - **key**: La key del archivo en R2 (puede incluir la ruta si el archivo está dentro de una carpeta).
    """

    delete_file_from_r2(key)
    return {"success": True, "message": "File deleted successfully"}
