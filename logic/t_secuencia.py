from itertools import groupby
from sklearn.cluster import KMeans
from utilities.sql_utilities import SqlUtilities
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
            {"CNC": "Bottero", "operativa": True},
            {"CNC": "M23", "operativa": True},
            {"CNC": "M35", "operativa": True},
            {"CNC": "M33_5A", "operativa": True},
            {"CNC": "M33_5B", "operativa": True},
            {"CNC": "M33_5C", "operativa": True},
        ]
        self.capacidades = {
            "Bottero": {
                "C_CantoC": 60,
                "C_CantoP": 100,
                "C_Bisel": 0,
                "C_Chaflan": 30,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 0,
            },
            "M23": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 0,
                "C_Chaflan": 30,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 100,
            },
            "M35": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 80,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 100,
            },
            "M33_5A": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 100,
            },
            "M33_5B": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 100,
            },
            "M33_5C": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 100,
                "C_Chaflan": 100,
                "C_Caja": 100,
                "C_Perforaciones": 100,
                "V_EXT": 100,
            },
        }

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
            "V_EXT",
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
        # Filtrar solo las máquinas operativas
        maquinas_operativas = [maquina for maquina in self.cncs if maquina["operativa"]]
        num_maquinas = len(maquinas_operativas)
        maquinas = [[] for _ in range(num_maquinas)]
        tiempos_mecanizado = [
            0
        ] * num_maquinas  # Inicializar tiempos de mecanizado para cada máquina

        # Calcular el tiempo total de mecanizado del buffer y determinar el tiempo máximo teórico por máquina
        total_tiempo_buffer = sum(
            cristal["Tiempo"] for grupo in cristales_por_grupo for cristal in grupo
        )
        tiempo_maximo_teorico_por_maquina = total_tiempo_buffer / num_maquinas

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

            maquina_idx = 0  # Índice de la máquina actual
            for cristal in cristales:
                maquina_asignada = False
                while not maquina_asignada:
                    try:
                        if maquina_idx >= num_maquinas:
                            # Asignar el cristal a la máquina con menor tiempo de mecanizado
                            maquina_idx = tiempos_mecanizado.index(
                                min(tiempos_mecanizado)
                            )
                            maquinas[maquina_idx].append(cristal)
                            tiempos_mecanizado[maquina_idx] += cristal["Tiempo"]
                            maquina_asignada = True
                        else:
                            # Verificar si la máquina actual puede manejar el cristal y no ha superado el tiempo máximo teórico
                            if (
                                self.verificar_maquina(cristal, maquina_idx)
                                and tiempos_mecanizado[maquina_idx] + cristal["Tiempo"]
                                <= tiempo_maximo_teorico_por_maquina
                            ):
                                maquinas[maquina_idx].append(cristal)
                                tiempos_mecanizado[maquina_idx] += cristal["Tiempo"]
                                maquina_asignada = True
                            else:
                                # Pasar a la siguiente máquina si la actual no puede manejar el cristal o ha alcanzado el tiempo máximo
                                maquina_idx += 1
                    except ValueError as e:
                        print(f"Error: {e}. Cristal no asignado: {cristal['ZFER']}")
                        maquina_asignada = True

        return maquinas

    def verificar_maquina(self, cristal, maquina_ideal):
        if maquina_ideal == 0 and cristal.get("ClaveModelo") == "01VEXT":
            return False
        if maquina_ideal == 1 and cristal.get("ClaveModelo") == "01VEXT":
            return False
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

    def optimizar(self, lites, iteraciones=5):
        mejor_grupos = self.agrupar_lites_kmeans(lites)
        mejor_valor_objetivo = self.funcion_objetivo(mejor_grupos)
        mejor_distribucion = self.distribuir_cristales(mejor_grupos)
        lites_sorted = lites.sort_values(by="Perimetro").reset_index(drop=True)
        range_cluster = self.metodo_del_codo(
            lites_sorted["Perimetro"].values.reshape(-1, 1)
        )

        for _ in range(iteraciones):
            # Generar una nueva solución
            nuevos_grupos = self.agrupar_lites_kmeans(
                lites.sample(frac=1).reset_index(drop=True), range_cluster
            )
            nueva_distribucion = self.distribuir_cristales(nuevos_grupos)
            nuevo_valor_objetivo = self.funcion_objetivo(
                nuevos_grupos
            )  # Evalúar la nueva solución

            for i in range(len(mejor_distribucion)):
                mejor_distribucion[i] = sorted(
                    mejor_distribucion[i], key=lambda x: x["PartShort"]
                )

            if (
                nuevo_valor_objetivo < mejor_valor_objetivo
            ):  # Si la nueva solución es mejor, actualizar
                mejor_distribucion = nueva_distribucion
                mejor_valor_objetivo = nuevo_valor_objetivo
                # Ordenar cada grupo por perímetro
            for i in range(len(mejor_distribucion)):
                mejor_distribucion[i] = sorted(
                    mejor_distribucion[i], key=lambda x: x["Perimetro"]
                )

        return mejor_distribucion

    def agrupar_lites_kmeans(self, lites, n_clusters=None):
        lites_agrupados = lites.sort_values(by="Perimetro").reset_index(drop=True)

        if n_clusters is None:  # para asignación de clusters automatica
            n_clusters = self.metodo_del_codo(
                lites_agrupados["Perimetro"].values.reshape(-1, 1)
            )

        kmeans = KMeans(n_clusters=n_clusters)
        lites_agrupados["Cluster"] = kmeans.fit_predict(lites_agrupados[["Perimetro"]])
        grouped = lites_agrupados.groupby("Cluster")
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

    def secuencia_cnc_optimizada(self, secuencia_optimizada):
        df_list = []
        with pd.ExcelWriter("Asignacion_CNC.xlsx") as writer:
            for i, elemento in enumerate(secuencia_optimizada):
                cnc_name = self.cncs[i]["CNC"]
                # Extraer los datos de cada elemento en secuencia_optimizada
                orden = [grupo["Orden"] for grupo in secuencia_optimizada[i]]
                clave_modelo = [
                    grupo["ClaveModelo"] for grupo in secuencia_optimizada[i]
                ]
                perimetro = [grupo["Perimetro"] for grupo in secuencia_optimizada[i]]
                clase = [grupo["PartShort"] for grupo in secuencia_optimizada[i]]
                tiempos = [grupo["Tiempo"] for grupo in secuencia_optimizada[i]]

                # Calcular la suma de tiempos y el tiempo adicional
                suma_tiempos = sum(tiempos)
                tiempo_adicional = T_secuencia.calcular_tiempos_setup_asignaciones(
                    self, clase
                )
                tiempo_total = suma_tiempos + tiempo_adicional

                # Crear un DataFrame para el CNC actual
                df_cnc = pd.DataFrame(
                    {
                        "CNC": cnc_name,
                        "Orden": orden,
                        "ClaveModelo": clave_modelo,
                        "Perimetro": perimetro,
                        "Clase": clase,
                        "Tiempo": tiempos,
                        "SumaTiempos": [suma_tiempos] * len(tiempos),
                        "TiempoAdicional": [tiempo_adicional] * len(tiempos),
                        "TiempoTotal": [tiempo_total] * len(tiempos),
                    }
                )

                df_cnc.to_excel(writer, sheet_name=f"{cnc_name}", index=False)
                print(f"Hoja de excel para {cnc_name} generado")
