import pandas as pd
import numpy as np
from scipy.optimize import least_squares
from functions.muestrear_dxf import Explode_DXF

"""
Clase encargada de calcular la transformación geométrica (rotación y traslación)
necesaria para que una pieza representada por puntos 2D quede tangente a un conjunto
de círculos (representando topes físicos) definidos por la máquina CNC.

El proceso incluye:
- Cálculo de parámetros iniciales.
- Optimización por mínimos cuadrados.
- Identificación de la mejor alineación (θ, tx, ty).
"""


class CalcularTransformaciones:

    def __init__(self, ruta, maquina):
        """
        Inicializa la clase según la máquina especificada ('23' o '33.5').

        :param ruta: Ruta del archivo DXF que contiene la geometría de la pieza.
        :param maquina: Identificador de la máquina (afecta los topes de referencia).
        """
        self.maquina = maquina
        self.ruta = ruta
        self.puntos_pieza = None
        self.resultado = None

        # Definición de topes (círculos) según máquina
        if maquina == "33.5":
            self.circulos_grandes = [
                (2703.635, 1013.022, 13),
                (1896.635, 1013.022, 13),
                (3031.388, 700.060, 13),
            ]
            self.circulos_pequeno = [
                (347.588, 315.623, 13),
                (587.588, 185.724, 13),
                (857.588, 185.724, 13),
            ]
        elif maquina == "23":
            self.circulos_grandes = [
                (1784.820, -213.812, 13),
                (984.820, -213.812, 13),
                (2136.687, -568.003, 13),
            ]
            self.circulos_pequeno = [
                (324.663, -1005, 13),
                (515, -1138, 13),
                (749.116, -1138, 13),
            ]

    def set_pieza(self, puntos_pieza):
        """
        Define la geometría local de la pieza como array Nx2.

        :param puntos_pieza: Lista o array de coordenadas (x, y).
        """
        pts = np.array(puntos_pieza, dtype=float)
        if pts.ndim != 2 or pts.shape[1] != 2:
            raise ValueError("puntos_pieza debe ser un array Nx2.")
        self.puntos_pieza = pts

    def set_circulos(self):
        """
        Verifica que los círculos estén definidos correctamente como (x, y, r).
        """
        for c in self.circulos:
            if len(c) != 3:
                raise ValueError("Cada círculo debe tener el formato (cx, cy, r).")

    @staticmethod
    def _transformar_punto(params, punto_local):
        """
        Aplica rotación y traslación a un punto.

        :param params: Lista con [theta, tx, ty]
        :param punto_local: Coordenada original (x, y)
        :return: Coordenada transformada
        """
        theta, tx, ty = params
        x, y = punto_local
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        x_rot = x * cos_t - y * sin_t
        y_rot = x * sin_t + y * cos_t
        return np.array([x_rot + tx, y_rot + ty])

    def _funcion_error(self, params):
        """
        Calcula el vector de errores para optimización.

        :param params: Parámetros [θ, tx, ty]
        :return: Diferencias entre distancia mínima y radio para cada círculo.
        """
        if self.puntos_pieza is None or self.circulos is None:
            raise RuntimeError(
                "Debes definir puntos_pieza y circulos antes de optimizar."
            )

        errores = []
        for cx, cy, r in self.circulos:
            dist_min = float("inf")
            for pt in self.puntos_pieza:
                pt_global = self._transformar_punto(params, pt)
                dist = np.linalg.norm(pt_global - np.array([cx, cy]))
                if dist < dist_min:
                    dist_min = dist
            errores.append(
                dist_min - r
            )  # El error deseado es la diferencia con el radio
        return np.array(errores)

    def calcular_parametros_iniciales(self, all_points):
        """
        Calcula una aproximación inicial a tx, ty con base en el tamaño y ubicación
        de la pieza, comparado con los topes predefinidos.

        :param all_points: Lista de puntos que conforman la geometría de la pieza.
        """
        df_points = pd.DataFrame(all_points)
        x_min, x_max = df_points[0].min(), df_points[0].max()
        y_min, y_max = df_points[1].min(), df_points[1].max()

        tam_x = x_max - x_min
        tam_y = y_max - y_min

        tx_0 = -x_min
        ty_0 = -y_min

        # Heurística para determinar si usar topes grandes o pequeños
        if self.maquina == "33.5":
            if tam_x * tam_y < ((3031 - 1896) * (1013 - 700)):
                self.circulos = self.circulos_pequeno
                topes_x_aprox = min(c[0] for c in self.circulos) + 100
                topes_y_aprox = min(c[1] for c in self.circulos) + 100
                self.tx_inicial = tx_0 + topes_x_aprox
                self.ty_inicial = ty_0 + topes_y_aprox
            else:
                self.circulos = self.circulos_grandes
                topes_x_aprox = max(c[0] for c in self.circulos) - 100
                topes_y_aprox = min(c[1] for c in self.circulos) - 100
                self.tx_inicial = tx_0 + (topes_x_aprox - tam_x)
                self.ty_inicial = ty_0 + (topes_y_aprox - tam_y)

        elif self.maquina == "23":
            if tam_x * tam_y < ((2136 - 984) * (568 - 213)):
                self.circulos = self.circulos_pequeno
                topes_x_aprox = min(c[0] for c in self.circulos) + 100
                topes_y_aprox = min(c[1] for c in self.circulos) + 100
                self.tx_inicial = tx_0 + topes_x_aprox
                self.ty_inicial = ty_0 + topes_y_aprox
            else:
                self.circulos = self.circulos_grandes
                topes_x_aprox = max(c[0] for c in self.circulos) - 100
                topes_y_aprox = min(c[1] for c in self.circulos) - 100
                self.tx_inicial = tx_0 + (topes_x_aprox - tam_x)
                self.ty_inicial = ty_0 + (topes_y_aprox - tam_y)

    def resolver_tangencia(self, theta_inicial=0):
        """
        Resuelve el problema de tangencia mediante optimización numérica.

        :param theta_inicial: Ángulo de rotación inicial (en radianes).
        :return: Resultado de la optimización (objeto de least_squares).
        """
        if self.puntos_pieza is None or self.circulos is None:
            raise RuntimeError(
                "Debes definir puntos_pieza y circulos antes de resolver tangencia."
            )

        p_inicial = [theta_inicial, self.tx_inicial, self.ty_inicial]
        self.resultado = least_squares(self._funcion_error, p_inicial)
        return self.resultado

    def get_transformacion_optima(self):
        """
        Retorna la transformación (theta, tx, ty) hallada por el optimizador.
        """
        if self.resultado is None:
            raise RuntimeError("No se ha resuelto la tangencia aún.")
        return self.resultado.x

    def get_error_residual(self):
        """
        Retorna el valor 'cost' del optimizador (suma de errores^2 / 2).
        """
        if self.resultado is None:
            raise RuntimeError("No se ha resuelto la tangencia aún.")
        return self.resultado.cost

    def calcular_minimos(self):
        """
        Proceso completo:
        - Lee geometría desde archivo DXF.
        - Calcula aproximaciones.
        - Ejecuta optimización.
        - Imprime y retorna resultados.
        """
        exploder = Explode_DXF(self.ruta)
        all_points = exploder.process_entities()
        self.calcular_parametros_iniciales(all_points=all_points)
        self.set_pieza(all_points)
        self.set_circulos()

        resultado = self.resolver_tangencia()
        theta_opt, tx_opt, ty_opt = self.get_transformacion_optima()
        error_final = self.get_error_residual()

        print("Solución encontrada:")
        print("  θ =", theta_opt, "radianes")
        print("  tx =", tx_opt)
        print("  ty =", ty_opt)
        print("Error residual =", error_final)

        return theta_opt, tx_opt, ty_opt, error_final
