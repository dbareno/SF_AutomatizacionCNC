import ezdxf
import os
import math
from functions.sql_utilities import SqlUtilities
import pandas as pd

"""
Clase encargada de alinear automáticamente piezas laterales para la estación 1 
de la Master 23, usando referencias geométricas de tangencia inferior y lateral.

Se procesan archivos DXF, aplicando desplazamientos para alinear el vidrio 
según puntos de referencia físicos, simulando el ajuste a topes.
"""


class TopesLateralesM23:

    def __init__(self, dxf_vidrio):
        """
        Inicializa las coordenadas de referencia (tangencia inferior y lateral)
        y define la ruta de guardado del archivo DXF ya alineado.
        """
        # Referencia de tangencia inferior (Y)
        self.referencia_inferior_y = -1125

        # Referencia de tangencia lateral (X, Y) y radio del círculo de tope
        self.referencia_lateral_x = 324
        self.referencia_lateral_y = -1005
        self.radio_lateral = 13

        # Ruta del archivo original
        self.dxf_vidrio = dxf_vidrio

        # Preparar ruta de salida
        nombre_dxf = os.path.splitext(os.path.basename(self.dxf_vidrio))[0]
        self.salida_carpeta = (
            r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\TOPES 23\EXT1"
        )
        os.makedirs(self.salida_carpeta, exist_ok=True)
        self.salida_path = os.path.join(self.salida_carpeta, f"{nombre_dxf}.dxf")

    def cargar_dxf(self, ruta):
        """Carga el archivo DXF desde la ruta especificada y retorna el documento y su espacio modelo."""
        doc = ezdxf.readfile(ruta)
        return doc, doc.modelspace()

    def calcular_desplazamiento_x_tangencia(
        self, msp_vidrio, xc, yc, r, pasos, direccion
    ):
        """
        Calcula el desplazamiento en X necesario para que la geometría del vidrio
        quede tangente al círculo de tope lateral sin invadirlo.

        Args:
            msp_vidrio: Espacio modelo del archivo DXF.
            xc, yc: Coordenadas del centro del círculo de tope.
            r: Radio del círculo de tope.
            pasos: Cantidad de subdivisiones por segmento para muestreo.
            direccion: 'izquierda' o 'derecha' según la ubicación del tope.

        Returns:
            dx óptimo para alinear tangencialmente el vidrio.
        """

        dx_values = []  # Acumula posibles desplazamientos

        for entity in msp_vidrio:
            # Convertir geometría en lista de puntos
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
                continue  # Ignorar geometrías no lineales

            # Muestreo de puntos intermedios
            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                for step in range(pasos + 1):
                    t = step / pasos
                    xm = x1 + t * (x2 - x1)
                    ym = y1 + t * (y2 - y1)

                    dist_y_sq = (ym - yc) ** 2
                    if dist_y_sq <= r * r:
                        raiz = math.sqrt(r * r - dist_y_sq)
                        dx_der = (xc + raiz) - xm
                        dx_izq = (xc - raiz) - xm
                        dx_values.append(dx_der if direccion == "izquierda" else dx_izq)

        if not dx_values:
            return None

        return max(dx_values) if direccion == "izquierda" else min(dx_values)

    def normalizar_unidades(self, doc_vidrio):
        """Normaliza la unidad del archivo DXF a milímetros (valor 4) si no está definido."""
        unidades_vidrio = doc_vidrio.header.get("$INSUNITS", 4)
        doc_vidrio.header["$INSUNITS"] = unidades_vidrio

    def guardar_archivos(self, doc_salida):
        """Guarda el archivo DXF resultante en la ruta de salida."""
        doc_salida.saveas(self.salida_path)

    def alinear_vidrio(self):
        """
        Ejecuta el proceso completo de alineación:
        - Detecta la Y más baja y alinea con el tope inferior.
        - Calcula y aplica el dx lateral para alineación tangente.
        - Limpia puntos residuales y normaliza unidades.
        - Guarda el nuevo archivo DXF ajustado.
        """
        try:
            doc_vidrio, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)

            # Obtener y mínima
            y_min = float("inf")
            for ent in msp_vidrio:
                if ent.dxftype() == "LINE":
                    y_min = min(y_min, ent.dxf.start.y, ent.dxf.end.y)
                elif ent.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                    puntos = (
                        list(ent.vertices())
                        if ent.dxftype() == "LWPOLYLINE"
                        else [tuple(v.dxf.location) for v in ent.vertices]
                    )
                    y_min = min(y_min, *[pt[1] for pt in puntos])

            # Aplicar desplazamiento en Y
            dy = self.referencia_inferior_y - y_min
            for ent in msp_vidrio:
                ent.translate(0, dy, 0)

            # Calcular desplazamiento en X para tangencia lateral
            pasos = 50
            dx = self.calcular_desplazamiento_x_tangencia(
                msp_vidrio,
                self.referencia_lateral_x,
                self.referencia_lateral_y,
                self.radio_lateral,
                pasos,
                direccion="izquierda",
            )
            if dx is None:
                print("No se encontró desplazamiento en X que logre tangencia.")
                dx = 0

            for ent in msp_vidrio:
                ent.translate(dx, 0, 0)

            # Limpieza: eliminar puntos residuales en origen
            for ent in list(msp_vidrio):
                if ent.dxftype() == "POINT" and ent.dxf.location.isclose((0, 0, 0)):
                    msp_vidrio.delete_entity(ent)

            # Asignar color estándar (negro o blanco según fondo)
            for ent in msp_vidrio:
                ent.dxf.color = 7

            self.normalizar_unidades(doc_vidrio)
            self.guardar_archivos(doc_vidrio)

        except Exception as e:
            print(f"Error al alinear el vidrio: {e}")
