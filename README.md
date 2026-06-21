### Paso a paso para instalar un proyecto
- Instalar en entorno viartual: python -m venv .venv (con cmd)
- Activar el entorno virtual: .venv\Scripts\activate.bat
- Instalar dependencias necesarias segun el caso: pip install fastapi uvicorn sqlalchemy pydantic pillow python-multipart httpx openai
- Correr el servidor: uvicorn app.main:app --reload



### Notas
- ¿Qué es Form(...)?
En FastAPI, cuando defines un endpoint, este espera recibir los datos en formato JSON (tipo de contenido application/json) por defecto.

Sin embargo, para poder subir archivos (imágenes, PDFs, etc.), el protocolo HTTP nos obliga a usar un formato llamado multipart/form-data (datos de formulario estructurados en partes).

Form(...) es una clase de FastAPI que le indica al framework: "Oye, no busques esta variable en un JSON. Búscala en los campos de texto del formulario que viene junto con el archivo".
Los tres puntos (...) representan el objeto Ellipsis en Python, y en FastAPI significan que ese campo es obligatorio. Si el cliente no lo envía, la API rechazará la petición automáticamente con un error 422 Unprocessable Entity.