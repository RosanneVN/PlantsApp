import os
import uuid
from fastapi import UploadFile, HTTPException, status

UPLOAD_DIR = "app/uploads"

# Aseguramos que la carpeta de subidas exista
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Extensiones permitidas
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

def save_uploaded_image(file: UploadFile) -> str:
    """
    Valida y guarda una imagen subida en el disco local.
    Devuelve la ruta donde se guardó la imagen.
    """
    # 1. Validar la extensión del archivo
    _, ext = os.path.splitext(file.filename.lower())
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Extensión no permitida. Formatos válidos: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # 2. Generar un nombre único para evitar sobrescribir imágenes existentes
    unique_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # 3. Guardar el archivo en el disco escribiendo en chunks (pedazos)
    # Esto evita consumir toda la RAM si la imagen es muy grande
    try:
        with open(file_path, "wb") as buffer:
            # Leer el archivo en pedazos de 1MB (1024 * 1024 bytes)
            while chunk := file.file.read(1024 * 1024):
                buffer.write(chunk)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar la imagen: {str(e)}"
        )
    
    # Devuelve la ruta relativa que guardaremos en la base de datos
    return file_path
