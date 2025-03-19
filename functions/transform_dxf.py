import ezdxf
import math
import numpy as np

def transformar_dxf_2d(ruta_entrada, ruta_salida, theta, tx, ty):
    """
    Aplica la transformación 2D:
      - Rotación 'theta' (radianes) alrededor del origen (0,0)
      - Traslación (tx, ty)
    a todas las entidades del DXF (modelspace) y guarda el resultado en 'ruta_salida'.

    Asume que el DXF es principalmente 2D (LINE, ARC, CIRCLE, LWPOLYLINE, POLYLINE).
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
        x_rot = x*cos_t - y*sin_t
        y_rot = x*sin_t + y*cos_t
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
            e.dxf.end   = (nx2, ny2, z2)

        elif tipo == "CIRCLE":
            # Centro
            cx, cy, cz = e.dxf.center
            (ncx, ncy) = rot_trans(cx, cy)
            e.dxf.center = (ncx, ncy, cz)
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
            e.dxf.end_angle   += deg_theta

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
                e.add_vertices(new_points, format='xyb')  
                # 'xyb' => (x, y, bulge)
            else:
                # polilinea clásica => e.is_2d_polyline, e.vertices
                # transformamos location.x, location.y
                for v in e.vertices:
                    x, y, z = v.dxf.location.x, v.dxf.location.y, v.dxf.location.z
                    nx, ny = rot_trans(x, y)
                    v.dxf.location = (nx, ny, z)
                # Si ARC segments con bulge => no se ajustan ángulos 
                # (la polilínea conserva la forma en su "bulge" local).

        # Agregar else para más tipos de entidad (SPLINE, ELLIPSE, etc.) si hace falta

    # Guardar el DXF transformado
    doc.saveas(ruta_salida)

    

# --- Ejemplo de uso ---
if __name__ == "__main__":
    ruta_in = r"\\192.168.2.2\cnc-revisados\MAZDA\MAZDA 6 SKYACTIV 4D S 2016\V-00 BLINTECH\11220A100.dxf"
    ruta_out = "data_loader\mi_dibujo_transformado.dxf"
    theta = 0.009834046948367179
    tx, ty = (-1324.7766311194987, -841.0941539006308)

    transformar_dxf_2d(ruta_in, ruta_out, theta, tx, ty)
    print("DXF transformado guardado en:", ruta_out)

    def combinar_dxf(ruta_dxf1, ruta_dxf2, ruta_salida):
        """
        Carga dos DXF, combina el contenido del segundo en el primero,
        y guarda un nuevo DXF en 'ruta_salida'.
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
            new_e = e.copy()   # clona la entidad
            msp1.add_entity(new_e)
        
        doc1.saveas(ruta_salida)
        print(f"Combinado guardado en: {ruta_salida}")
    
    combinar_dxf(r"data_loader\topes mesa v1.dxf", r"data_loader\mi_dibujo_transformado.dxf", r"data_loader\mi_dibujo_transformado.dxf" )

    

