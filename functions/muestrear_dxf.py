import ezdxf
import numpy as np
import matplotlib.pyplot as plt

"""
Clase encargada de cargar archivos DXF y extraer su geometría plana 
en forma de listas de puntos. 
Soporta entidades: LINE, ARC, CIRCLE, LWPOLYLINE y POLYLINE.

Permite:
- Extraer geometría y puntos para análisis o alineación.
- Visualizar gráficamente las entidades.
"""


class Explode_DXF:

    def __init__(self, ruta_dxf):
        """
        Inicializa la clase leyendo el archivo DXF indicado.

        :param ruta_dxf: Ruta del archivo DXF a analizar.
        """
        self.ruta_dxf = ruta_dxf
        doc = ezdxf.readfile(ruta_dxf)
        self.msp = doc.modelspace()

        # Estructuras para almacenar geometría
        self.lines = []
        self.arcs = []
        self.circles = []
        self.all_points = []  # Todos los puntos muestreados

    def explode_polyline(self, entity):
        """
        Dada una polilínea (POLYLINE o LWPOLYLINE), extrae sus entidades
        virtuales (LINE y ARC) y las procesa como entidades individuales.

        :param entity: Entidad DXF de tipo POLYLINE o LWPOLYLINE.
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

                # Asegurar continuidad del ángulo
                if end_angle < start_angle:
                    end_angle += 360

                angles = np.linspace(
                    np.radians(start_angle), np.radians(end_angle), 100
                )
                arc_x = center.x + radius * np.cos(angles)
                arc_y = center.y + radius * np.sin(angles)

                self.arcs.append((arc_x, arc_y))
                self.all_points.extend(list(zip(arc_x, arc_y)))

    def process_entities(self):
        """
        Procesa todas las entidades del DXF y extrae sus datos geométricos.

        :return: Lista de puntos [(x1, y1), (x2, y2), ...]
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
                angles = np.linspace(
                    np.radians(start_angle), np.radians(end_angle), 100
                )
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
                self.explode_polyline(entity)

        return self.all_points

    def plot_geometry(self):
        """
        Genera una visualización gráfica (con Matplotlib) del contenido extraído:
        - Líneas (azul)
        - Arcos (rojo)
        - Círculos (verde)
        - Puntos muestreados (negro)
        """
        plt.figure(figsize=(8, 6))

        for x_vals, y_vals in self.lines:
            plt.plot(x_vals, y_vals, color="blue", linewidth=1)

        for arc_x, arc_y in self.arcs:
            plt.plot(arc_x, arc_y, color="red", linewidth=1)

        for circ_x, circ_y in self.circles:
            plt.plot(circ_x, circ_y, color="green", linewidth=1)

        if len(self.all_points) > 0:
            pts = np.array(self.all_points)
            plt.scatter(
                pts[:, 0],
                pts[:, 1],
                s=1,
                c="black",
                alpha=0.5,
                label="Puntos del contorno",
            )

        plt.axis("equal")
        plt.title(f"Geometría extraída de {self.ruta_dxf}")
        plt.legend()
        plt.show()
