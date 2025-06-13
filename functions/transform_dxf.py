import ezdxf
import math
import numpy as np


"""
Clase encargada de aplicar transformaciones 2D (rotación y traslación) sobre archivos DXF
y combinar múltiples archivos DXF en uno solo.

Utiliza la biblioteca `ezdxf` para manipulación directa de entidades CAD.
"""


class MoverCristal:

    def transformar_dxf_2d(self, ruta_entrada, ruta_salida, theta, tx, ty):
        """
        Aplica una transformación 2D a un archivo DXF:
        - Rotación θ (en radianes) alrededor del origen (0,0)
        - Traslación (tx, ty)

        Afecta todas las entidades del modelspace compatibles: LINE, ARC, CIRCLE, POLYLINE, LWPOLYLINE.
        Guarda el resultado en un nuevo archivo en `ruta_salida`.

        :param ruta_entrada: Ruta del archivo DXF original.
        :param ruta_salida: Ruta donde se guardará el DXF transformado.
        :param theta: Ángulo de rotación en radianes.
        :param tx: Desplazamiento en X.
        :param ty: Desplazamiento en Y.
        """

        # Lee el DXF de entrada
        doc = ezdxf.readfile(ruta_entrada)
        msp = doc.modelspace()

        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        deg_theta = math.degrees(theta)

        def rot_trans(x, y):
            """
            Aplica la rotación + traslación en 2D a un punto (x, y).
            """
            x_rot = x * cos_t - y * sin_t
            y_rot = x * sin_t + y * cos_t
            return (x_rot + tx, y_rot + ty)

        # Recorre todas las entidades
        for e in msp:
            tipo = e.dxftype()

            if tipo == "LINE":
                # Transformar start y end
                x1, y1, z1 = e.dxf.start
                x2, y2, z2 = e.dxf.end
                (nx1, ny1) = rot_trans(x1, y1)
                (nx2, ny2) = rot_trans(x2, y2)
                # Actualizar
                e.dxf.start = (nx1, ny1, z1)  # conservamos z
                e.dxf.end = (nx2, ny2, z2)
                e.dxf.color = 7

            elif tipo == "CIRCLE":
                # Centro
                cx, cy, cz = e.dxf.center
                (ncx, ncy) = rot_trans(cx, cy)
                e.dxf.center = (ncx, ncy, cz)
                e.dxf.color = 7
                # Radio no cambia (rotación no afecta escalado)
                # Angulo no aplica, es un círculo completo

            elif tipo == "ARC":
                # Centro
                cx, cy, cz = e.dxf.center
                (ncx, ncy) = rot_trans(cx, cy)
                e.dxf.center = (ncx, ncy, cz)
                # El radio no cambia
                # Ajustar ángulos de inicio/fin si quieres
                # El "start_angle" y "end_angle" se definen en ABSOLUTO (grados)
                # respecto al eje X global.
                # Si rotas el arco en 'theta' => sumas deg_theta:
                e.dxf.start_angle += deg_theta
                e.dxf.end_angle += deg_theta
                e.dxf.color = 7

            elif tipo in ["LWPOLYLINE", "POLYLINE"]:
                # Recorremos vértices
                if tipo == "LWPOLYLINE":
                    # lwpolyline => e.vertices() retorna tuplas (x, y, [bulge, ...])
                    new_points = []
                    for vx in e.vertices():
                        x, y = vx[0], vx[1]
                        (nx, ny) = rot_trans(x, y)
                        # Reconstruimos la tupla, conservando bulge si existe
                        if len(vx) >= 5:
                            bulge = vx[4]
                            new_points.append((nx, ny, 0, 0, bulge))
                        else:
                            new_points.append((nx, ny))
                    e.clear()  # eliminamos vértices anteriores
                    e.set_points(new_points, format="xyb")
                    # 'xyb' => (x, y, bulge)
                else:
                    # polilinea clásica => e.is_2d_polyline, e.vertices
                    # transformamos location.x, location.y
                    for v in e.vertices:
                        x, y, z = v.dxf.location.x, v.dxf.location.y, v.dxf.location.z
                        nx, ny = rot_trans(x, y)
                        v.dxf.location = (nx, ny, z)
                e.dxf.color = 7
                # Si ARC segments con bulge => no se ajustan ángulos
                # (la polilínea conserva la forma en su "bulge" local).

            # Agregar else para más tipos de entidad (SPLINE, ELLIPSE, etc.) si hace falta

        # Guardar el DXF transformado
        doc.saveas(ruta_salida)
        print(f"este dxf ha sido actualizado {ruta_salida}")

    def combinar_dxf(self, ruta_dxf1, ruta_dxf2, ruta_salida):
        """
        Combina dos archivos DXF:
        - Abre `ruta_dxf1` como base.
        - Copia todas las entidades de `ruta_dxf2` al modelspace del primero.
        - Guarda el resultado en `ruta_salida`.

        :param ruta_dxf1: Ruta del DXF base.
        :param ruta_dxf2: Ruta del DXF con entidades a copiar.
        :param ruta_salida: Ruta de salida del nuevo DXF combinado.
        """
        # 1) Lee el primer DXF (base)
        doc1 = ezdxf.readfile(ruta_dxf1)
        msp1 = doc1.modelspace()

        # 2) Lee el segundo DXF
        doc2 = ezdxf.readfile(ruta_dxf2)
        msp2 = doc2.modelspace()

        # 3) Copiar todas las entidades del modelspace de doc2 a doc1
        #    Opción A: manualmente con copy()
        for e in msp2:
            new_e = e.copy()  # clona la entidad
            msp1.add_entity(new_e)

        doc1.saveas(ruta_salida)
        print(f"Combinado guardado en: {ruta_salida}")
