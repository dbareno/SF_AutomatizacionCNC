from pdf2image import convert_from_path
import pytesseract
from PIL import Image

"""
Este script convierte un archivo PDF en imágenes, recorta zonas específicas de interés
(plano técnico y tabla de orden), y extrae texto mediante OCR con Tesseract.

Requiere:
- Tesseract instalado localmente.
- Poppler para Windows.
"""

# Ruta al ejecutable de Tesseract (ajustar según la instalación local)
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\dibareno\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
)

# Convertir el PDF a imágenes por página (alta resolución para mejor OCR)
pages = convert_from_path(
    r"functions\lat_tlc.pdf",
    dpi=300,
    poppler_path=r"C:\Users\dibareno\Documents\Python Scripts\poppler-24.08.0\Library\bin",
)

# Guardar primera página como imagen
pages[0].save("pagina1.png", "PNG")

# Guardar última página (usualmente contiene info de orden)
pages[-1].save("pagina_final.png", "PNG")

# ===== OCR de la zona del plano técnico =====
# Coordenadas de recorte (ajustadas manualmente según el layout del plano)
x1, y1, x2, y2 = 80, 880, 3300, 2530
imagen_recortada = Image.open("pagina1.png").crop((x1, y1, x2, y2))
imagen_recortada.save("recorte_plano.png", "PNG")

# Extraer texto de la imagen recortada (OCR en español)
texto_extraido = pytesseract.image_to_string(imagen_recortada, lang="spa")
print("Texto extraído de la zona del plano:", texto_extraido)

# ===== OCR de la tabla de información (última página) =====
# Coordenadas aproximadas de tabla con datos de orden
x1_tabla, y1_tabla, x2_tabla, y2_tabla = 50, 600, 550, 800
imagen_tabla = Image.open("pagina_final.png").crop(
    (x1_tabla, y1_tabla, x2_tabla, y2_tabla)
)
imagen_tabla.save("recorte_tabla.png", "PNG")

# Extraer texto de la tabla
texto_tabla = pytesseract.image_to_string(imagen_tabla, lang="spa")
print("Texto extraído de la zona de la tabla:", texto_tabla)
