import ezdxf
import os
import math
from functions.sql_utilities import SqlUtilities
import pandas as pd
"""
Esta clase se encarga de ajustar a topes (estación 1) todas las piezas catalogadas como laterales (izq,der, frontral, trasero, extendido)

"""
class DXF_Vidrio_Lateral:
    def __init__(self, dxf_vidrio):
        self.dxf_vidrio = dxf_vidrio
        self.dxf_topes = r"data_loader\topes mesa v1.dxf"
        nombre_dxf = os.path.splitext(os.path.basename(self.dxf_vidrio))[0]
        self.salida_carpeta = r"C:\Users\dibareno\OneDrive - AGP GROUP\SmartFactory_plano\CNC_Archivos_mecanizado\auto_ajuste_topes\laterales"
        os.makedirs(self.salida_carpeta, exist_ok=True)
        self.salida_path = os.path.join(self.salida_carpeta, f"{nombre_dxf}_ajustado.dxf")

    def cargar_dxf(self, ruta):
        doc = ezdxf.readfile(ruta)
        return doc, doc.modelspace()

    def extraer_linea_inferior(self):
        _, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)
        lineas = []

        for entity in msp_vidrio:
            if entity.dxftype() == "LINE":
                x1, y1 = entity.dxf.start.x, entity.dxf.start.y
                x2, y2 = entity.dxf.end.x, entity.dxf.end.y
                longitud = math.dist([x1, y1], [x2, y2])
                pendiente = abs((y2 - y1) / ((x2 - x1) or 1e-6))
                #Filtramos líneas "casi horizontales"
                if pendiente < 1:
                    lineas.append(((x1, y1), (x2, y2), longitud))

            elif entity.dxftype() in ["LWPOLYLINE", "POLYLINE"]:
                if entity.dxftype() == "LWPOLYLINE":
                    puntos = list(entity.vertices())
                else:
                    #Para POLYLINE, iteramos sobre vertex.dxf.location
                    puntos = [tuple(vertex.dxf.location) for vertex in entity.vertices]

                for i in range(len(puntos) - 1):
                    x1, y1 = puntos[i][:2]
                    x2, y2 = puntos[i + 1][:2]
                    longitud = math.dist([x1, y1], [x2, y2])
                    pendiente = abs((y2 - y1) / ((x2 - x1) or 1e-6))
                    if pendiente < 1:
                        lineas.append(((x1, y1), (x2, y2), longitud))

        if not lineas:
            raise ValueError("No se encontraron líneas horizontales en el DXF del vidrio.")

        #Seleccionar la línea con el menor valor de Y (la más inferior)
        #Tomamos el mínimo de las coordenadas Y de cada extremo, y luego
        #escogemos la línea cuyo extremo sea más bajo.
        linea_inferior = min(
            lineas,
            key=lambda l: min(l[0][1], l[1][1])
        )

        return linea_inferior


    def extraer_circulos_referencia(self):
        """
        Carga todos los círculos y:
          - Círculo inferior: el más cercano a y=185.728
          - Círculo lateral: se fuerza a (347.588, 315.623, 13)
            buscándolo en el DXF o asignándolo directamente
        """
        _, msp_topes = self.cargar_dxf(self.dxf_topes)
        circulos = []
        for entity in msp_topes:
            if entity.dxftype() == "CIRCLE":
                x, y, r = entity.dxf.center.x, entity.dxf.center.y, entity.dxf.radius
                circulos.append((x, y, r))

        if not circulos:
            raise ValueError("No se encontraron círculos en el DXF de los topes.")

        circulo_inferior = min(circulos, key=lambda c: abs(c[1] - 185.728))

        #Para el círculo lateral, localizamos el que está cerca de (347.588, 315.623)
        objetivo = (347.588, 315.623)
        circulo_lateral = min(
            circulos,
            key=lambda c: math.dist([c[0], c[1]], objetivo)
        )

        return circulo_inferior, circulo_lateral

    def encontrar_punto_mas_cercano_a_circulo(self, segmento, circulo):
        (x1, y1), (x2, y2), _ = segmento
        (xc, yc, _) = circulo
        dx = x2 - x1
        dy = y2 - y1
        denom = dx**2 + dy**2
        if denom < 1e-9:
            return (x1, y1)
        t = ((xc - x1) * dx + (yc - y1) * dy) / denom
        t = max(0, min(1, t))
        x_proy = x1 + t * dx
        y_proy = y1 + t * dy
        return (x_proy, y_proy)

    def distancia_punto_a_circulo(self, punto, circulo):
        x, y = punto
        xc, yc, r = circulo
        # Distancia desde el punto hasta la circunferencia
        return abs(math.dist([x, y], [xc, yc]) - r)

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


    def calcular_desplazamiento(self, linea_inferior, circulo_inferior, circulo_lateral):
        """
        Ajusta la altura (dy) para la tangencia inferior y
        la posición en X (dx) para tangencia lateral.
        """
        # --- Ajuste en Y (tangencia inferior) ---
        _, y1 = linea_inferior[0]
        _, yc_inf, r_inf = circulo_inferior
        altura_deseada = yc_inf + r_inf
        altura_actual = y1
        dy = altura_deseada - altura_actual
        dz = 0
        return dy, dz
        

    def normalizar_unidades(self, doc_salida, doc_vidrio):
        unidades_vidrio = doc_vidrio.header.get("$INSUNITS", 4)  #4 = mm por defecto
        doc_salida.header["$INSUNITS"] = unidades_vidrio

    def guardar_archivos(self, doc_salida):
        dxf_path = self.salida_path
        doc_salida.saveas(dxf_path)

    def alinear_vidrio(self):
        try:
            #1)Extraer círculos
            circulo_inferior, circulo_lateral = self.extraer_circulos_referencia()
            (xc_inf, yc_inf, r_inf) = circulo_inferior
            (xc_lat, yc_lat, r_lat) = circulo_lateral

            #2)Extraer línea inferior y calcular dy
            linea_inferior = self.extraer_linea_inferior()
            _, y1 = linea_inferior[0]
            dy = (yc_inf + r_inf) - y1  # mover en Y

            #3)Cargar vidrio y trasladar en Y
            doc_vidrio, msp_vidrio = self.cargar_dxf(self.dxf_vidrio)
            for ent in msp_vidrio:
                ent.translate(0, dy, 0)
            pasos = 50
            direccion_movimiento = 'izquierda'
            #4)Calcular dx muestreando
            dx = self.calcular_desplazamiento_x_tangencia(
                msp_vidrio, 
                xc_lat,    
                yc_lat,     
                r_lat,     
                pasos,   
                direccion_movimiento
            )

            if dx is None:
                print("No se encontró desplazamiento en X que logre tangencia.")
                dx = 0

            #5)Trasladar en X
            for ent in msp_vidrio:
                ent.translate(dx, 0, 0)

            #6)Cargar topes, crear DXF de salida, etc.
            doc_topes, msp_topes = self.cargar_dxf(self.dxf_topes)
            doc_salida = ezdxf.new()
            msp_salida = doc_salida.modelspace()

            for ent in msp_topes:
                msp_salida.add_entity(ent.copy())

            for ent in msp_vidrio:
                msp_salida.add_entity(ent.copy())

            self.normalizar_unidades(doc_salida, doc_vidrio)
            self.guardar_archivos(doc_salida)

        except ValueError as e:
            print(f"Error al alinear el vidrio: {e}")
