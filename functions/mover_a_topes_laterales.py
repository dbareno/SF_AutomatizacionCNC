import ezdxf
import os
import math
from functions.sql_utilities import SqlUtilities
import pandas as pd

"""
Clase encargada de ajustar piezas laterales a los topes físicos de la estación 1 
utilizando geometría definida en un archivo DXF.

Este ajuste implica:
- Alinear la parte inferior del vidrio con el tope inferior.
- Alinear el lateral del vidrio con el tope lateral izquierdo.
- Realizar translaciones en X y Y sin alterar geometría original.
"""


class DXF_Vidrio_Lateral:

    def __init__(self, dxf_vidrio):
        """
        Inicializa las rutas, nombre y carpeta de salida.

        :param dxf_vidrio: Ruta del archivo DXF de la pieza de vidrio.
        """
        self.dxf_vidrio = dxf_vidrio
        self.dxf_topes = r"data_loader\topes mesa v1.dxf"
        nombre_dxf = os.path.splitext(os.path.basename(self.dxf_vidrio))[0]
        self.salida_carpeta = r"\\192.168.2.2\cnc-revisados\automatizacion_topes\EXT1"
        os.makedirs(self.salida_carpeta, exist_ok=True)
        self.salida_path = os.path.join(self.salida_carpeta, f"{nombre_dxf}.dxf")

    def cargar_dxf(self, ruta):
        """Carga un archivo DXF y retorna el documento y su espacio modelo."""
        doc = ezdxf.readfile(ruta)
        return doc, doc.modelspace()

    def extraer_linea_inferior(self):
        """
        Busca la línea más baja (menor coordenada Y) que sea casi horizontal
        en el DXF de la pieza.
        """
        _, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)
        lineas = []

        for entity in msp_vidrio:
            if entity.dxftype() == "LINE":
                x1, y1 = entity.dxf.start.x, entity.dxf.start.y
                x2, y2 = entity.dxf.end.x, entity.dxf.end.y
                pendiente = abs((y2 - y1) / ((x2 - x1) or 1e-6))
                if pendiente < 1:  # Línea casi horizontal
                    longitud = math.dist([x1, y1], [x2, y2])
                    lineas.append(((x1, y1), (x2, y2), longitud))
            elif entity.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                puntos = (
                    list(entity.vertices())
                    if entity.dxftype() == "LWPOLYLINE"
                    else [tuple(vertex.dxf.location) for vertex in entity.vertices]
                )
                for i in range(len(puntos) - 1):
                    x1, y1 = puntos[i][:2]
                    x2, y2 = puntos[i + 1][:2]
                    pendiente = abs((y2 - y1) / ((x2 - x1) or 1e-6))
                    if pendiente < 1:
                        longitud = math.dist([x1, y1], [x2, y2])
                        lineas.append(((x1, y1), (x2, y2), longitud))

        if not lineas:
            raise ValueError(
                "No se encontraron líneas horizontales en el DXF del vidrio."
            )

        # Seleccionar la línea con el punto más bajo (menor Y)
        return min(lineas, key=lambda l: min(l[0][1], l[1][1]))

    def extraer_circulos_referencia(self):
        """
        Extrae los círculos del DXF de topes y selecciona:
        - El círculo inferior: el más cercano a y=185.728
        - El círculo lateral: el más cercano a (347.588, 315.623)
        """
        _, msp_topes = self.cargar_dxf(self.dxf_topes)
        circulos = [
            (ent.dxf.center.x, ent.dxf.center.y, ent.dxf.radius)
            for ent in msp_topes
            if ent.dxftype() == "CIRCLE"
        ]

        if not circulos:
            raise ValueError("No se encontraron círculos en el DXF de los topes.")

        circulo_inferior = min(circulos, key=lambda c: abs(c[1] - 185.728))
        circulo_lateral = min(
            circulos, key=lambda c: math.dist([c[0], c[1]], [347.588, 315.623])
        )
        return circulo_inferior, circulo_lateral

    def encontrar_punto_mas_cercano_a_circulo(self, segmento, circulo):
        """
        Retorna el punto más cercano al círculo desde un segmento de línea.
        """
        (x1, y1), (x2, y2), _ = segmento
        (xc, yc, _) = circulo
        dx, dy = x2 - x1, y2 - y1
        denom = dx**2 + dy**2
        if denom < 1e-9:
            return (x1, y1)
        t = max(0, min(1, ((xc - x1) * dx + (yc - y1) * dy) / denom))
        return (x1 + t * dx, y1 + t * dy)

    def distancia_punto_a_circulo(self, punto, circulo):
        """Retorna la diferencia entre el punto y la circunferencia del círculo."""
        x, y = punto
        xc, yc, r = circulo
        return abs(math.dist([x, y], [xc, yc]) - r)

    def calcular_desplazamiento_x_tangencia(
        self, msp_vidrio, xc, yc, r, pasos, direccion
    ):
        """
        Calcula el desplazamiento horizontal (dx) necesario para alinear
        tangencialmente la pieza con un círculo.
        """
        dx_values = []

        for entity in msp_vidrio:
            if entity.dxftype() == "LINE":
                pts = [
                    (entity.dxf.start.x, entity.dxf.start.y),
                    (entity.dxf.end.x, entity.dxf.end.y),
                ]
            elif entity.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                raw_pts = (
                    list(entity.vertices())
                    if entity.dxftype() == "LWPOLYLINE"
                    else [tuple(v.dxf.location) for v in entity.vertices]
                )
                pts = [p[:2] for p in raw_pts]
            else:
                continue

            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                for step in range(pasos + 1):
                    t = step / pasos
                    xm = x1 + t * (x2 - x1)
                    ym = y1 + t * (y2 - y1)
                    dist_y_sq = (ym - yc) ** 2
                    if dist_y_sq <= r**2:
                        raiz = (r**2 - dist_y_sq) ** 0.5
                        dx_der = (xc + raiz) - xm
                        dx_izq = (xc - raiz) - xm
                        dx_values.append(dx_der if direccion == "izquierda" else dx_izq)

        if not dx_values:
            return None
        return max(dx_values) if direccion == "izquierda" else min(dx_values)

    def calcular_desplazamiento(
        self, linea_inferior, circulo_inferior, circulo_lateral
    ):
        """
        Calcula el desplazamiento vertical para alinear la línea inferior con el tope inferior.
        """
        _, y1 = linea_inferior[0]
        _, yc_inf, r_inf = circulo_inferior
        dy = (yc_inf + r_inf) - y1
        dz = 0
        return dy, dz

    def normalizar_unidades(self, doc_vidrio):
        """Asegura que las unidades del DXF estén en milímetros (INSUNITS=4)."""
        unidades_vidrio = doc_vidrio.header.get("$INSUNITS", 4)
        doc_vidrio.header["$INSUNITS"] = unidades_vidrio

    def guardar_archivos(self, doc_salida):
        """Guarda el archivo DXF procesado en la carpeta de salida."""
        doc_salida.saveas(self.salida_path)

    def alinear_vidrio(self):
        """
        Ejecuta todo el proceso de alineación de la pieza:
        - Extrae topes.
        - Encuentra línea inferior.
        - Aplica desplazamiento Y y luego X.
        - Normaliza unidades y guarda.
        """
        try:
            circulo_inferior, circulo_lateral = self.extraer_circulos_referencia()
            (xc_inf, yc_inf, r_inf) = circulo_inferior
            (xc_lat, yc_lat, r_lat) = circulo_lateral

            linea_inferior = self.extraer_linea_inferior()
            _, y1 = linea_inferior[0]
            dy = (yc_inf + r_inf) - y1  # Desplazamiento en Y

            doc_vidrio, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)

            # Aplicar desplazamiento en Y
            for ent in msp_vidrio:
                ent.translate(0, dy, 0)

            # Desplazamiento en X (tangencia lateral)
            pasos = 50
            direccion_movimiento = "izquierda"
            dx = self.calcular_desplazamiento_x_tangencia(
                msp_vidrio, xc_lat, yc_lat, r_lat, pasos, direccion_movimiento
            )

            if dx is None:
                print("No se encontró desplazamiento en X que logre tangencia.")
                dx = 0

            # Aplicar desplazamiento en X
            for ent in msp_vidrio:
                ent.translate(dx, 0, 0)

            # Limpiar puntos residuales
            for ent in list(msp_vidrio):
                if ent.dxftype() == "POINT" and ent.dxf.location.isclose((0, 0, 0)):
                    msp_vidrio.delete_entity(ent)

            # Color estándar
            for ent in msp_vidrio:
                ent.dxf.color = 7

            self.normalizar_unidades(doc_vidrio)
            self.guardar_archivos(doc_vidrio)

        except ValueError as e:
            print(f"Error al alinear el vidrio: {e}")
