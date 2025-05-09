import pandas as pd
import numpy as np
from scipy.optimize import least_squares
from functions.muestrear_dxf import Explode_DXF

class CalcularTransformaciones:
    def __init__(self, ruta, maquina):
        """
        Inicializa sin datos. 
        Posteriormente, usar set_pieza() y set_circulos().
        """
        self.maquina = maquina
        if maquina == '33.5':
            self.puntos_pieza = None
            self.circulos_grandes = [
            (2703.635, 1013.022, 13),
            (1896.635, 1013.022, 13),
            (3031.388, 700.060, 13)
            ]
            self.circulos_pequeno = [
            (347.588, 315.623, 13),
            (587.588, 185.724, 13),
            (857.588, 185.724, 13)
            ]
        elif maquina == '23':
            self.puntos_pieza = None
            self.circulos_grandes = [
            (1784.820, -213.812, 13),
            (984.820, -213.812, 13),
            (2136.687, -568.003, 13)
            ]
            self.circulos_pequeno = [
            (324.663, -1005, 13),
            (515, -1138, 13),
            (749.116, -1138, 13)
            ]
        self.resultado = None  # Guardará el resultado de la optimización

        self.ruta = ruta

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
    
    def calcular_parametros_iniciales(self, all_points):

        df_points = pd.DataFrame(all_points)
        x_min = df_points[0].min()
        x_max = df_points[0].max()
        y_min = df_points[1].min()
        y_max = df_points[1].max()

        tam_x = x_max - x_min #Encontrar en el rectangulo minimo el vlaor mas alejado en x  
        tam_y = y_max - y_min #Encontrar en el rectangulo minimo el vlaor mas alejado en y

        tx_0 = (0-x_min) #Asegurar el punto minimo hacia el 0,0 del plano
        ty_0 = (0-y_min) #Asegurar el punto minimo hacia el 0,0 del plano 
        
        if self.maquina == '33.5':
            if tam_x * tam_y < ((3031-1896)*(1013-700)):
                topes_x_aprox = min(c[0] for c in self.circulos_pequeno) + 100
                topes_y_aprox = min(c[1] for c in self.circulos_pequeno) + 100
                self.circulos = self.circulos_pequeno
                self.tx_inicial = tx_0 + topes_x_aprox
                self.ty_inicial = ty_0 + topes_y_aprox
            else:
                topes_x_aprox = max(c[0] for c in self.circulos_grandes) - 100  # -26 para diametro - 10 valor de seguridad para aproximacion a primera iteracion a topes
                topes_y_aprox = min(c[1] for c in self.circulos_grandes) - 100  # valor de aproximacion para primera itracion a topes
                self.circulos = self.circulos_grandes
                self.tx_inicial = tx_0 + (topes_x_aprox - tam_x)
                self.ty_inicial = ty_0 + (topes_y_aprox - tam_y)
        
        elif self.maquina == '23': 
            if tam_x * tam_y < ((2136-984)*(568-213)):
                topes_x_aprox = min(c[0] for c in self.circulos_pequeno) + 100
                topes_y_aprox = min(c[1] for c in self.circulos_pequeno) + 100
                self.circulos = self.circulos_pequeno
                self.tx_inicial = tx_0 + topes_x_aprox
                self.ty_inicial = ty_0 + topes_y_aprox
            else:
                topes_x_aprox = max(c[0] for c in self.circulos_grandes) - 100  # -26 para diametro - 10 valor de seguridad para aproximacion a primera iteracion a topes
                topes_y_aprox = min(c[1] for c in self.circulos_grandes) - 100  # valor de aproximacion para primera itracion a topes
                self.circulos = self.circulos_grandes
                self.tx_inicial = tx_0 + (topes_x_aprox - tam_x)
                self.ty_inicial = ty_0 + (topes_y_aprox - tam_y)

    def resolver_tangencia(self, theta_inicial=0):
        """
        Ejecuta la optimización de mínimos cuadrados para encontrar
        [theta, tx, ty] que hagan la pieza tangente a los círculos.
        Guarda el resultado en self.resultado.
        """
        if self.puntos_pieza is None or self.circulos is None:
            raise RuntimeError("Debes definir puntos_pieza y circulos antes de resolver tangencia.")

        p_inicial = [theta_inicial, self.tx_inicial, self.ty_inicial]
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
    
    def calcular_minimos(self):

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
    
