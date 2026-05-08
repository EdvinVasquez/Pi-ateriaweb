Pasos para resolver el ModuleNotFoundError para Flask

1) Abrir una terminal en la carpeta del proyecto (donde está el archivo "Piñateriaweb\requirements.txt").

2) Crear y activar un entorno virtual (Windows):
   python -m venv .venv
   .venv\Scripts\activate

3) Instalar dependencias:
   pip install -r requirements.txt

4) Ejecutar la aplicación desde el mismo entorno virtual:
   python Piñateriaweb\app.py

Notas:
- Si usas Visual Studio, asegúrate de seleccionar el intérprete que apunta a ".venv" en las opciones del proyecto.
- He añadido un script "install_deps.bat" en la raíz del repo para Windows que crea el virtualenv e instala las dependencias.
- Revisa también las variables de entorno en `app.py`: actualmente hay llamadas a `os.getenv` con valores en vez de nombres de variable; deberían ser nombres como `CLOUDINARY_CLOUD_NAME`, `DATABASE_URL`, etc.

Si quieres puedo:
- Añadir versiones fijas en `requirements.txt`.
- Corregir `app.py` para usar nombres de variables de entorno apropiados y valores por defecto seguros.
