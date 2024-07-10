from itertools import groupby
import pandas as pd
import numpy as np
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utilities.sql_utilities import SqlUtilities


class T_secuencia:

    def __init__(self):
        """
        self.query = (
            "SELECT ZFER, PERIMETRO, TIEMPO_MECANIZADO  FROM SF_Tabla_BufferCNC"
        )
        self.buffer_cnc = SqlUtilities.get_database(self.query)
        return self.buffer_cnc
        """
        self.groups = []
        self.evaluaciones = []
        self.cncs = [
            {"CNC": "M33_5A"},
            {"CNC": "M33_5B"},
            {"CNC": "M33_5C"},
            {"CNC": "M35"},
            {"CNC": "M23"},
            {"CNC": "Bottero"},
        ]
        self.capacidades = {
            "M33_5A": {
                "Canto en C": 100,
                "Canto plano": 100,
                "Biseles": 100,
                "Chaflanes": 100,
                "Cajas": 100,
                "Perforaciones": 100,
            },
            "M33_5B": {
                "Canto en C": 100,
                "Canto plano": 100,
                "Biseles": 100,
                "Chaflanes": 100,
                "Cajas": 100,
                "Perforaciones": 100,
            },
            "M33_5C": {
                "Canto en C": 100,
                "Canto plano": 100,
                "Biseles": 100,
                "Chaflanes": 100,
                "Cajas": 100,
                "Perforaciones": 100,
            },
            "M35": {
                "Canto en C": 100,
                "Canto plano": 100,
                "Biseles": 80,
                "Chaflanes": 100,
                "Cajas": 100,
                "Perforaciones": 100,
            },
            "M23": {
                "Canto en C": 100,
                "Canto plano": 100,
                "Biseles": 0,
                "Chaflanes": 30,
                "Cajas": 100,
                "Perforaciones": 100,
            },
            "Bottero": {
                "Canto en C": 60,
                "Canto plano": 100,
                "Biseles": 0,
                "Chaflanes": 30,
                "Cajas": 100,
                "Perforaciones": 100,
            },
        }

    def agrupar_lites(self, lites, range):

        lites_sorted = lites.sort_values(by="Perimetro")
        for _, g in groupby(
            lites_sorted.to_dict("records"), key=lambda x: x["Perimetro"] // range
        ):
            self.groups.append(list(g))

        return self.groups

    def obtener_maquina_optima(self, cristal):

        columnas_operaciones = [
            "C_Chaflan",
            "C_Caja",
            "C_Bisel",
            "C_BrilloC",
            "C_BrilloP",
            "C_CantoC",
            "C_CantoP",
            "C_Notch",
            "C_Perforaciones",
        ]

        for i, maquina in enumerate(self.cncs):
            cnc = maquina["CNC"]
            if cnc in self.capacidades:
                operaciones_validas = True
                for columna in columnas_operaciones:
                    if columna in cristal and cristal[columna] > 0:
                        if (
                            columna in self.capacidades[cnc]
                            and cristal[columna] > self.capacidades[cnc][columna]
                        ):
                            operaciones_validas = False
                            break
                if operaciones_validas:
                    return i

        raise ValueError("No hay máquina adecuada para manejar este cristal.")

    def distribuir_cristales(self, cristales_por_grupo):
        num_maquinas = len(self.cncs)
        maquinas = [[] for _ in range(num_maquinas)]
        total_cristales = sum(len(grupo) for grupo in cristales_por_grupo)
        cristales_por_maquina = int(np.ceil(total_cristales / num_maquinas))

        for grupo in cristales_por_grupo:
            for cristal in grupo:
                maquina_asignada = False
                while not maquina_asignada:
                    try:
                        maquina_idx = self.obtener_maquina_optima(cristal)
                        if len(maquinas[maquina_idx]) < cristales_por_maquina:
                            maquinas[maquina_idx].append(cristal)
                            maquina_asignada = True
                        else:
                            # Si la máquina óptima está llena, busque otra máquina con menos carga
                            cargas_maquinas = [len(m) for m in maquinas]
                            maquina_idx = cargas_maquinas.index(min(cargas_maquinas))
                            if len(maquinas[maquina_idx]) < cristales_por_maquina:
                                maquinas[maquina_idx].append(cristal)
                                maquina_asignada = True
                            else:
                                maquina_asignada = False
                    except ValueError as e:
                        print(f"Error: {e}. Cristal no asignado: {cristal['ZFER']}")
                        maquina_asignada = True

        return maquinas

    def calcular_tiempos_setup_asignaciones(self, clases):
        tiempo_adicional = 0
        for i in range(1, len(clases)):
            if clases[i - 1] == clases[i]:
                tiempo_adicional += 1
            elif (clases[i - 1] == "PBS" and clases[i] == "POS") or (
                clases[i - 1] == "POS" and clases[i] == "PBS"
            ):
                tiempo_adicional += 2
            elif (clases[i - 1] == "PBS" and clases[i] == "LT") or (
                clases[i - 1] == "LT" and clases[i] == "PBS"
            ):
                tiempo_adicional += 3
            elif (clases[i - 1] == "POS" and clases[i] == "LT") or (
                clases[i - 1] == "LT" and clases[i] == "POS"
            ):
                tiempo_adicional += 2
        return tiempo_adicional

    def funcion_objetivo(self, grupos):
        total_cambios_clase = 0
        total_desviacion_perimetro = 0

        for grupo in grupos:
            clases = [cristal["PartShort"] for cristal in grupo]
            perimetros = [cristal["Perimetro"] for cristal in grupo]

            total_cambios_clase += self.calcular_tiempos_setup_asignaciones(clases)

            total_desviacion_perimetro += np.std(perimetros)

        # Ajusta pesos de los objetivos
        alpha = 1  # relacionado a los cambios de clase
        beta = 1  # relacionado a los cambios del perimetro
        delta = 0 # peso del toc
        toc = 0 # color de etiquetas

        return alpha * total_cambios_clase + beta * total_desviacion_perimetro + delta * toc

    def optimizar(self, lites, iteraciones=100):
        mejor_grupos = self.agrupar_lites(lites, range)
        mejor_valor_objetivo = self.funcion_objetivo(mejor_grupos)

        for _ in range(iteraciones):
            # Genera una nueva solución (puede ser una permutación de la actual o una completamente nueva)
            nuevos_grupos = self.agrupar_lites(
                lites.sample(frac=1).reset_index(drop=True), range
            )

            # Evalúa la nueva solución
            nuevo_valor_objetivo = self.funcion_objetivo(nuevos_grupos)

            # Si la nueva solución es mejor, actualiza la mejor solución encontrada
            if nuevo_valor_objetivo < mejor_valor_objetivo:
                mejor_grupos = nuevos_grupos
                mejor_valor_objetivo = nuevo_valor_objetivo

        return mejor_grupos
