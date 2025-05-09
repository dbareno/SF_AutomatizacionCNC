import ezdxf
import os
import math
from functions.sql_utilities import SqlUtilities
import pandas as pd
"""
Esta clase se encarga de ajustar a topes (estación 1) todas las piezas catalogadas como laterales 
(izq,der, frontral, trasero, extendido)
Unicamente para la master 23
"""
class TopesLateralesM23:
    def __init__(self, dxf_vidrio):
        """Cargue de coordenadas relevantes para los topes de piezas pequeñas"""
        self.referencia_inferior_y = -1125
        self.referencia_lateral_x = 324
        self.referencia_lateral_y = -1005
        self.radio_lateral = 13

        """Cargue de piezas"""
        self.dxf_vidrio = dxf_vidrio
        nombre_dxf = os.path.splitext(os.path.basename(self.dxf_vidrio))[0]
        self.salida_carpeta = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\TOPES 23\EXT1"
        os.makedirs(self.salida_carpeta, exist_ok=True)
        self.salida_path = os.path.join(self.salida_carpeta, f"{nombre_dxf}.dxf")

    def cargar_dxf(self, ruta):
        doc = ezdxf.readfile(ruta)
        return doc, doc.modelspace()

    def calcular_desplazamiento_x_tangencia(self, msp_vidrio, xc, yc, r, pasos, direccion):
        """
        Retorna el dx para que el vidrio NO invada el círculo (xc, yc, r)
        y quede tangente por fuera, muestreando cada segmento en 'pasos' subdivisiones.

        lado_circulo='izquierda' => el círculo está a la izquierda, queremos el vidrio a la derecha
        lado_circulo='derecha'   => el círculo está a la derecha, queremos el vidrio a la izquierda
        """
        # Lista para ir guardando los dx necesarios para que cada punto esté JUSTO a r de distancia.
        dx_values = []

        for entity in msp_vidrio:
            # Obtenemos puntos de cada segmento (línea o polilínea)
            if entity.dxftype() == "LINE":
                pts = [(entity.dxf.start.x, entity.dxf.start.y),
                    (entity.dxf.end.x,   entity.dxf.end.y)]
            elif entity.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                if entity.dxftype() == "LWPOLYLINE":
                    raw_pts = list(entity.vertices())
                else:
                    #Para POLYLINE, se puede iterar sobre 'entity.vertices' sin paréntesis
                    raw_pts = [tuple(v.dxf.location) for v in entity.vertices]

                pts = [p[:2] for p in raw_pts]  # (x, y)
            else:
                continue  #Ignorar ARCs, SPLINE, etc. o manejarlos aparte.

            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i+1]
                for step in range(pasos+1):
                    t = step / pasos
                    xm = x1 + t*(x2 - x1)
                    ym = y1 + t*(y2 - y1)

                    #Calculamos la distancia vertical al centro
                    dist_y_sq = (ym - yc)**2
                    if dist_y_sq <= r*r:
                        #Hay 2 soluciones: +raíz o -raíz
                        raiz = (r*r - dist_y_sq)**0.5  # sqrt(r^2 - (y- yc)^2)

                        #dx si queremos el vidrio a la derecha del círculo (circulo izq):
                        #=> x_m + dx >= x_c + raiz
                        #=> dx >= (x_c + raiz) - x_m
                        dx_der = (xc + raiz) - xm

                        #dx si queremos el vidrio a la izquierda del círculo (circulo der):
                        #=> x_m + dx <= x_c - raiz
                        #=> dx <= (x_c - raiz) - x_m
                        dx_izq = (xc - raiz) - xm

                        if direccion == 'izquierda':
                            #El círculo está a la izq, queremos la rama +raíz (forma x_c + raiz)
                            dx_values.append(dx_der)
                        else:
                            #El círculo está a la der, queremos la rama -raíz
                            dx_values.append(dx_izq)

        if not dx_values:
            return None  #No hubo puntos que generen una posible tangencia

        if direccion == 'izquierda':
            #Para que el vidrio quede por fuera, necesitamos tomar el MÁXIMO dx
            #de modo que *todos* los puntos queden a x >= x_c + raiz
            return max(dx_values)
        else:
            #Para que el vidrio quede por fuera a la izquierda, tomamos el MÍNIMO dx
            return min(dx_values)


    def normalizar_unidades(self, doc_vidrio):
        unidades_vidrio = doc_vidrio.header.get("$INSUNITS", 4)  #4 = mm por defecto
        doc_vidrio.header["$INSUNITS"] = unidades_vidrio

    def guardar_archivos(self, doc_salida):
        dxf_path = self.salida_path
        doc_salida.saveas(dxf_path)

    def alinear_vidrio(self):
        try:
            # 1) Cargar el vidrio
            doc_vidrio, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)

            # 2) Obtener la coordenada Y mínima (más inferior) entre todas las líneas
            y_min = float('inf')
            for ent in msp_vidrio:
                if ent.dxftype() == "LINE":
                    y1 = ent.dxf.start.y
                    y2 = ent.dxf.end.y
                    y_min = min(y_min, y1, y2)
                elif ent.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                    if ent.dxftype() == "LWPOLYLINE":
                        puntos = list(ent.vertices())
                    else:
                        puntos = [tuple(v.dxf.location) for v in ent.vertices]
                    for pt in puntos:
                        y_min = min(y_min, pt[1])

            # 3) Calcular desplazamiento en Y para tangencia inferior
            dy = (self.referencia_inferior_y) - y_min
            for ent in msp_vidrio:
                ent.translate(0, dy, 0)

            # 4) Calcular desplazamiento en X para tangencia lateral
            pasos = 50
            direccion_movimiento = 'izquierda'  # porque el tope está a la izquierda
            dx = self.calcular_desplazamiento_x_tangencia(
                msp_vidrio,
                self.referencia_lateral_x,
                self.referencia_lateral_y,
                self.radio_lateral,
                pasos,
                direccion_movimiento
            )
            if dx is None:
                print("No se encontró desplazamiento en X que logre tangencia.")
                dx = 0

            for ent in msp_vidrio:
                ent.translate(dx, 0, 0)

            # 5) Limpieza y guardado
            for ent in list(msp_vidrio):
                if ent.dxftype() == "POINT" and ent.dxf.location.isclose((0, 0, 0)):
                    msp_vidrio.delete_entity(ent)

            for ent in msp_vidrio:
                ent.dxf.color = 7  # Negro/blanco según fondo

            self.normalizar_unidades(doc_vidrio)
            self.guardar_archivos(doc_vidrio)

        except Exception as e:
            print(f"Error al alinear el vidrio: {e}")

