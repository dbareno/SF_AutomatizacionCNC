import ezdxf
import numpy as np
import matplotlib.pyplot as plt

class Explode_DXF:
    def __init__(self, ruta_dxf):
        """
        Inicializa la clase leyendo el DXF y almacenando el modelspace.
        Crea las listas para guardar la geometría.
        """
        self.ruta_dxf = ruta_dxf
        doc = ezdxf.readfile(ruta_dxf)
        self.msp = doc.modelspace()

        # Almacenan la geometría extraída
        self.lines = []
        self.arcs = []
        self.circles = []
        self.all_points = []

    def explode_polyline(self, entity):
        """
        Dada una POLYLINE o LWPOLYLINE, crea entidades virtuales (LINE, ARC) 
        y las añade a self.lines, self.arcs, etc.
        """
        for sub_entity in entity.virtual_entities():
            if sub_entity.dxftype() == "LINE":
                start = sub_entity.dxf.start
                end = sub_entity.dxf.end
                self.lines.append(([start.x, end.x], [start.y, end.y]))
                self.all_points.append([start.x, start.y])
                self.all_points.append([end.x, end.y])

            elif sub_entity.dxftype() == "ARC":
                center = sub_entity.dxf.center
                radius = sub_entity.dxf.radius
                start_angle = sub_entity.dxf.start_angle
                end_angle = sub_entity.dxf.end_angle
                if end_angle < start_angle:
                    end_angle += 360
                angles = np.linspace(np.radians(start_angle), 
                                     np.radians(end_angle), 100)
                arc_x = center.x + radius * np.cos(angles)
                arc_y = center.y + radius * np.sin(angles)
                self.arcs.append((arc_x, arc_y))
                self.all_points.extend(list(zip(arc_x, arc_y)))

    def process_entities(self):
        """
        Recorre todas las entidades del modelspace y extrae su geometría 
        en las listas correspondientes.
        """
        for entity in self.msp:
            tipo = entity.dxftype()

            if tipo == "LINE":
                start, end = entity.dxf.start, entity.dxf.end
                self.lines.append(([start.x, end.x], [start.y, end.y]))
                self.all_points.append([start.x, start.y])
                self.all_points.append([end.x, end.y])

            elif tipo == "ARC":
                center = entity.dxf.center
                radius = entity.dxf.radius
                start_angle = entity.dxf.start_angle
                end_angle = entity.dxf.end_angle
                if end_angle < start_angle:
                    end_angle += 360
                angles = np.linspace(np.radians(start_angle), 
                                     np.radians(end_angle), 100)
                arc_x = center.x + radius * np.cos(angles)
                arc_y = center.y + radius * np.sin(angles)
                self.arcs.append((arc_x, arc_y))
                self.all_points.extend(list(zip(arc_x, arc_y)))

            elif tipo == "CIRCLE":
                center = entity.dxf.center
                radius = entity.dxf.radius
                angles = np.linspace(0, 2 * np.pi, 100)
                circ_x = center.x + radius * np.cos(angles)
                circ_y = center.y + radius * np.sin(angles)
                self.circles.append((circ_x, circ_y))
                self.all_points.extend(list(zip(circ_x, circ_y)))

            elif tipo in ["POLYLINE", "LWPOLYLINE"]:
                # Explota la polilínea en subentidades
                self.explode_polyline(entity)
            
        print("max")
        print(max(self.all_points[0]))
        print(min(self.all_points[0]))
        
        print("min")
        print(max(self.all_points[1]))
        print(min(self.all_points[1]))
        
        
        return self.all_points

    def plot_geometry(self):
        """
        Genera una ventana de Matplotlib para mostrar:
        - Líneas (azules)
        - Arcos (rojos)
        - Círculos (verdes)
        - Puntos muestreados (negro)
        """
        plt.figure(figsize=(8, 6))

        # 1) Dibujar las líneas
        for (x_vals, y_vals) in self.lines:
            plt.plot(x_vals, y_vals, color='blue', linewidth=1)

        # 2) Dibujar arcos
        for (arc_x, arc_y) in self.arcs:
            plt.plot(arc_x, arc_y, color='red', linewidth=1)

        # 3) Dibujar círculos
        for (circ_x, circ_y) in self.circles:
            plt.plot(circ_x, circ_y, color='green', linewidth=1)

        # 4) Dibujar los puntos (si quieres verlos)
        if len(self.all_points) > 0:
            pts = np.array(self.all_points)
            plt.scatter(pts[:, 0], pts[:, 1], 
                        s=1, c='black', alpha=0.5, 
                        label='Puntos del contorno')

        plt.axis('equal')
        plt.title(f"Geometría extraída de {self.ruta_dxf}")
        plt.legend()
        plt.show()


if __name__ == "__main__":
    ruta = r"\\192.168.2.2\cnc-revisados\MAZDA\MAZDA 6 SKYACTIV 4D S 2016\V-00 BLINTECH\11220A100.dxf"
    exploder = Explode_DXF(ruta)
    exploder.process_entities()   # Procesa todo el modelspace
    exploder.plot_geometry()      # Dibuja la geometría