from pdf2image import convert_from_path
import pytesseract
from PIL import Image


pytesseract.pytesseract.tesseract_cmd = r"C:\Users\dibareno\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

# Convertir el PDF a imágenes (una imagen por página)
pages = convert_from_path(r'functions\lat_tlc.pdf', dpi=300, poppler_path=r"C:\Users\dibareno\Documents\Python Scripts\poppler-24.08.0\Library\bin")

# Guardar la primera página como imagen
pages[0].save('pagina1.png', 'PNG')

# Suponiendo que la parte trasera es la última página, guárdala también
pages[-1].save('pagina_final.png', 'PNG')

# Ejemplo de recorte de la zona de interés en la primera página:
# (Las coordenadas deben definirse según la ubicación exacta de la región junto al plano de dibujo)
x1, y1, x2, y2 = 80, 880, 3300, 2530
imagen_recortada = Image.open('pagina1.png').crop((x1, y1, x2, y2))
imagen_recortada.save('recorte_plano.png', 'PNG')

# Aplicar OCR a la imagen recortada (configurando el idioma a español)
texto_extraido = pytesseract.image_to_string(imagen_recortada, lang='spa')
print("Texto extraído de la zona del plano:", texto_extraido)


#recorte info orden
x1_tabla, y1_tabla, x2_tabla, y2_tabla = 50, 600, 550, 800  
imagen_tabla = Image.open('pagina_final.png').crop((x1_tabla, y1_tabla, x2_tabla, y2_tabla))
imagen_tabla.save('recorte_tabla.png', 'PNG')

# Aplicar OCR a la zona recortada de la tabla
texto_tabla = pytesseract.image_to_string(imagen_tabla, lang='spa')
print("Texto extraído de la zona de la tabla:", texto_tabla)


