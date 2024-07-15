from itertools import groupby
from sklearn.cluster import KMeans
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
            },
            "M33_5B": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
            },
            "M33_5C": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
            },
            "M35": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 80,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
            },
            "M23": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 0,
                "C_Chaflan": 30,
                "C_Caja": 100,
                "C_Perforaciones": 100,
            },
            "Bottero": {
                "C_CantoC": 60,
                "C_CantoP": 100,
                "C_Bisel": 0,
                "C_Chaflan": 30,
                "C_Caja": 100,
                "C_Perforaciones": 100,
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

        # Reorganizar cristales por clase
        cristales_por_clase = {}
        for grupo in cristales_por_grupo:
            for cristal in grupo:
                clase = cristal["PartShort"]
                if clase not in cristales_por_clase:
                    cristales_por_clase[clase] = []
                cristales_por_clase[clase].append(cristal)

        # Distribuir cristales por clase
        for clase, cristales in cristales_por_clase.items():
            cristales.sort(key=lambda x: x["Perimetro"])  # Ordenar por perímetro

            for cristal in cristales:
                maquina_asignada = False
                while not maquina_asignada:
                    try:
                        maquina_idx = self.obtener_maquina_optima(cristal)
                        if len(maquinas[maquina_idx]) < cristales_por_maquina:
                            maquinas[maquina_idx].append(cristal)
                            maquina_asignada = True
                        else:
                            # Si la máquina óptima está llena, busque otra máquina con menos carga que pueda manejar el cristal
                            cargas_maquinas = [len(m) for m in maquinas]
                            maquinas_disponibles = [
                                i
                                for i in range(num_maquinas)
                                if self.verificar_maquina(cristal, i)
                            ]
                            if not maquinas_disponibles:
                                raise ValueError(
                                    "No hay máquina adecuada para manejar este cristal."
                                )

                            maquinas_con_menos_carga = sorted(
                                maquinas_disponibles, key=lambda x: cargas_maquinas[x]
                            )
                            for idx in maquinas_con_menos_carga:
                                if len(maquinas[idx]) < cristales_por_maquina:
                                    maquinas[idx].append(cristal)
                                    maquina_asignada = True
                                    break
                            if not maquina_asignada:
                                raise ValueError(
                                    "Todas las máquinas adecuadas están llenas."
                                )
                    except ValueError as e:
                        print(f"Error: {e}. Cristal no asignado: {cristal['ZFER']}")
                        maquina_asignada = True

        return maquinas

    def verificar_maquina(self, cristal, maquina_ideal):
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

        maquina = self.cncs[maquina_ideal]
        cnc = maquina["CNC"]
        if cnc in self.capacidades:
            for columna in columnas_operaciones:
                if columna in cristal and cristal[columna] > 0:
                    if (
                        columna in self.capacidades[cnc]
                        and cristal[columna] > self.capacidades[cnc][columna]
                    ):
                        return False
            return True
        return False

    def calcular_tiempos_setup_asignaciones(self, clases):
        tiempo_adicional = 0
        for i in range(1, len(clases)):
            if clases[i - 1] == clases[i]:
                tiempo_adicional += 1
            elif (clases[i - 1] == "PBS" or "ESP" and clases[i] == "POS") or (
                clases[i - 1] == "POS" and clases[i] == "PBS" or "ESP"
            ):
                tiempo_adicional += 2
            elif (clases[i - 1] == "PBS" or "ESP" and clases[i] == "LT") or (
                clases[i - 1] == "LT" and clases[i] == "PBS" or "ESP"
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
        delta = 0  # peso del toc
        toc = 0  # color de etiquetas
        valor_objetivo = (
            alpha * total_cambios_clase
            + beta * total_desviacion_perimetro
            + delta * toc
        )

        return valor_objetivo

    def optimizar(self, lites, iteraciones=100):
        mejor_grupos = self.agrupar_lites_kmeans(lites)
        mejor_valor_objetivo = self.funcion_objetivo(mejor_grupos)
        mejor_distribucion = self.distribuir_cristales(mejor_grupos)
        lites_sorted = lites.sort_values(by="Perimetro").reset_index(drop=True)
        range_cluster = self.metodo_del_codo(
            lites_sorted["Perimetro"].values.reshape(-1, 1)
        )

        for _ in range(iteraciones):
            # Generar una nueva solución
            nuevos_grupos = self.agrupar_lites(
                lites.sample(frac=1).reset_index(drop=True), range_cluster
            )
            nueva_distribucion = self.distribuir_cristales(nuevos_grupos)
            nuevo_valor_objetivo = self.funcion_objetivo(
                nuevos_grupos
            )  # Evalúar la nueva solución

            if (
                nuevo_valor_objetivo < mejor_valor_objetivo
            ):  # Si la nueva solución es mejor, actualizar
                mejor_distribucion = nueva_distribucion
                mejor_valor_objetivo = nuevo_valor_objetivo

        for i in range(len(mejor_distribucion)):
            mejor_distribucion[i] = sorted(
                mejor_distribucion[i], key=lambda x: x["PartShort"]
            )
        return mejor_distribucion

    def agrupar_lites_kmeans(self, lites, n_clusters=None):
        lites_sorted = lites.sort_values(by="Perimetro").reset_index(drop=True)

        if n_clusters is None:  # para asignación de clusters automatica
            n_clusters = self.metodo_del_codo(
                lites_sorted["Perimetro"].values.reshape(-1, 1)
            )

        kmeans = KMeans(n_clusters=n_clusters)
        lites_sorted["Cluster"] = kmeans.fit_predict(lites_sorted[["Perimetro"]])
        grouped = lites_sorted.groupby("Cluster")
        grupos = []

        for _, group in grouped:
            group_sorted = group.sort_values(by="PartShort").reset_index(
                drop=True
            )  # agrupación por clases
            grupos.append(group_sorted.to_dict("records"))

        self.groups = grupos
        return self.groups

    def metodo_del_codo(self, data):
        distortions = []
        K = range(1, 11)
        for k in K:
            kmeans = KMeans(n_clusters=k)
            kmeans.fit(data)
            distortions.append(kmeans.inertia_)

        diffs = np.diff(distortions)
        second_diffs = np.diff(diffs)
        optimal_k = (
            np.argmax(second_diffs) + 2
        )  # +2 porque np.diff reduce el tamaño dos veces

        return optimal_k
