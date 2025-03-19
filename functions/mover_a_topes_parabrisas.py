import numpy as np
from scipy.optimize import least_squares
from muestrear_dxf import Explode_DXF

class Mover_parabrisas:
    def __init__(self):
        """
        Inicializa sin datos. 
        Posteriormente, usar set_pieza() y set_circulos().
        """
        self.puntos_pieza = None
        """self.circulos = [
        (2703, 1013, 13),
        (1896, 1013, 13),
        (3031, 700, 13)
        ]"""
        self.circulos = [
        (360.581, 315.221, 13),
        (587.588, 198.724, 13),
        (857.588, 198.724, 13)
        ]
        self.resultado = None  # Guardará el resultado de la optimización

    def set_pieza(self, puntos_pieza):
        """
        Define la geometría local de la pieza como un array Nx2 de puntos (x,y).
        """
        # Verificamos que sea un array NumPy Nx2
        pts = np.array(puntos_pieza, dtype=float)
        if pts.ndim != 2 or pts.shape[1] != 2:
            raise ValueError("puntos_pieza debe ser un array Nx2.")
        self.puntos_pieza = pts

    def set_circulos(self):
        """
        Define la lista de círculos como [(cx1, cy1, r1), (cx2, cy2, r2), ...].
        """
        # Validar que cada elemento tenga 3 valores
        for c in self.circulos:
            if len(c) != 3:
                raise ValueError("Cada círculo debe ser (cx, cy, r).")
        self.circulos = self.circulos

    @staticmethod
    def _transformar_punto(params, punto_local):
        """
        Aplica rotación + traslación a un punto (x, y).
        params = [theta, tx, ty]
        """
        theta, tx, ty = params
        x, y = punto_local
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        x_rot = x*cos_t - y*sin_t
        y_rot = x*sin_t + y*cos_t
        return np.array([x_rot + tx, y_rot + ty])

    def _funcion_error(self, params):
        """
        Función de error para least_squares.
        Calcula la diferencia dist_min - r para cada círculo.
        """
        if self.puntos_pieza is None or self.circulos is None:
            raise RuntimeError("Debes definir puntos_pieza y circulos antes de optimizar.")

        errores = []
        for (cx, cy, r) in self.circulos:
            dist_min = float('inf')
            for pt in self.puntos_pieza:
                pt_global = self._transformar_punto(params, pt)
                dist = np.linalg.norm(pt_global - np.array([cx, cy]))
                if dist < dist_min:
                    dist_min = dist
            # Error = dist_min - r
            errores.append(dist_min - r)
        return np.array(errores)

    def resolver_tangencia(self, theta_inicial=0.0, tx_inicial=(1140-2928), ty_inicial=(-828.33-200)):
        """
        Ejecuta la optimización de mínimos cuadrados para encontrar
        [theta, tx, ty] que hagan la pieza tangente a los círculos.
        Guarda el resultado en self.resultado.
        """
        if self.puntos_pieza is None or self.circulos is None:
            raise RuntimeError("Debes definir puntos_pieza y circulos antes de resolver tangencia.")

        p_inicial = [theta_inicial, tx_inicial, ty_inicial]
        self.resultado = least_squares(self._funcion_error, p_inicial)
        return self.resultado

    def get_transformacion_optima(self):
        """
        Retorna (theta, tx, ty) de la solución.
        """
        if self.resultado is None:
            raise RuntimeError("No se ha resuelto la tangencia aún.")
        return self.resultado.x

    def get_error_residual(self):
        """
        Retorna el valor 'cost' de la optimización (suma de errores^2 / 2).
        """
        if self.resultado is None:
            raise RuntimeError("No se ha resuelto la tangencia aún.")
        return self.resultado.cost


# Ejemplo de uso
if __name__ == "__main__":
    # 1) Instanciamos la clase
    mover = Mover_parabrisas()
    ruta = r"\\192.168.2.2\cnc-revisados\MAZDA\MAZDA 6 SKYACTIV 4D S 2016\V-00 BLINTECH\11220A100.dxf"
    exploder = Explode_DXF(ruta)
    points_pieza  = exploder.process_entities()   # Procesa todo el modelspace
    mover.set_pieza(points_pieza)
    mover.set_circulos()

    # 2) Ejecutamos la optimización
    resultado = mover.resolver_tangencia()

    # 3) Obtenemos la solución
    theta_opt, tx_opt, ty_opt = mover.get_transformacion_optima()
    error_final = mover.get_error_residual()

    print("Solución encontrada:")
    print("  θ =", theta_opt, "radianes")
    print("  tx =", tx_opt)
    print("  ty =", ty_opt)
    print("Error residual =", error_final)
