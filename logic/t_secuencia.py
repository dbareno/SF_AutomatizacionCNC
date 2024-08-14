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
            },
            "M23": {
                "C_CantoC": 100,
                "C_CantoP": 100,
                "C_Bisel": 0,
                "C_Chaflan": 30,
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
        }
        file_path = "data_loader/ordenes_optimizadas.xlsx"
        self.secuencia_corte_lotes_programado = pd.read_excel(file_path, sheet_name="secuencia_lotes")

    def distribuir_cristales(self, cristales_por_grupo, cant_lites):
        # Filtrar solo las máquinas operativas
        maquinas_operativas = [maquina for maquina in self.cncs if maquina["operativa"]]
        num_maquinas = len(maquinas_operativas)
        maquinas = [[] for _ in range(num_maquinas)]
        tiempos_mecanizado = [0] * num_maquinas  # Inicializar tiempos de mecanizado para cada máquina
    
        # Calcular el tiempo total de mecanizado del buffer y determinar el tiempo máximo teórico por máquina
        total_tiempo_buffer = sum(
            cristal["Tiempo"] for grupo in cristales_por_grupo for cristal in grupo
        )
        tiempo_maximo_teorico_por_maquina = (total_tiempo_buffer / num_maquinas) + (cant_lites / num_maquinas)
    
        # Reorganizar cristales por clase
        cristales_por_clase = {}
        for grupo in cristales_por_grupo:
            for cristal in grupo:
                clase = cristal["PartShort"]
                if clase not in cristales_por_clase:
                    cristales_por_clase[clase] = []
                cristales_por_clase[clase].append(cristal)
    
        # Crear un diccionario de prioridades para ordenar los cristales
        prioridades = self.secuencia_corte_lotes_programado[['Prioridad', 'Tipo_Lote']].drop_duplicates().sort_values(by=['Prioridad', 'Tipo_Lote'])
        prioridad_dict = prioridades.set_index('Prioridad')['Tipo_Lote'].to_dict()
    
        # Reorganizar cristales en base a la prioridad y tipo de lote
        cristales_ordenados = []
        for prioridad in sorted(prioridad_dict.keys()):
            tipo_lote = prioridad_dict[prioridad]
            cristales_tipo_lote = []
            for clase, cristales in cristales_por_clase.items():
                cristales_tipo_lote.extend(
                    [cristal for cristal in cristales if cristal.get('Prioridad') == prioridad]
                )
            cristales_tipo_lote.sort(key=lambda x: x["Perimetro"])  # Ordenar por perímetro
            cristales_ordenados.extend(cristales_tipo_lote)
    
        # Asignar Operacion1 y Operacion2 según Tipo_Lote
        for cristal in cristales_ordenados:
            tipo_lote = cristal.get("Tipo_Lote", '')  # Ajusta esta clave si es diferente
            if tipo_lote == 'PINTURA':
                operacion1 = 'MECANIZADO'
                operacion2 = 'VITRIFICADO'
            elif tipo_lote == 'PAQUETE':
                operacion1 = 'MECANIZADO'
                operacion2 = ''
    
            maquina_asignada = False
            intentos = 0  # Contador de intentos para evitar loop infinito
    
            while not maquina_asignada and intentos < num_maquinas:
                maquina_idx = tiempos_mecanizado.index(min(tiempos_mecanizado))
    
                # Verificar si la máquina actual puede manejar el cristal y no ha superado el tiempo máximo teórico
                if (
                    self.verificar_maquina(cristal, maquina_idx)
                    and tiempos_mecanizado[maquina_idx] + cristal["Tiempo"] <= tiempo_maximo_teorico_por_maquina
                ):
                    maquinas[maquina_idx].append(cristal)
                    tiempos_mecanizado[maquina_idx] += cristal["Tiempo"]
                    maquina_asignada = True
                else:
                    intentos += 1
                    maquina_idx = (maquina_idx + 1) % num_maquinas
    
            if not maquina_asignada:
                # Filtrar las máquinas operativas que pueden operar con el cristal actual (máquinas 2 a 5)
                maquina_idx = min(
                    range(2, 6),
                    key=lambda idx: (
                        tiempos_mecanizado[idx]
                        if self.verificar_maquina(cristal, idx)
                        else float("inf")
                    ),
                )
    
                if self.verificar_maquina(cristal, maquina_idx):
                    maquinas[maquina_idx].append(cristal)
                    tiempos_mecanizado[maquina_idx] += cristal["Tiempo"]
                else:
                    # Si no se puede asignar a ninguna máquina operativa, imprimir un mensaje de error
                    print(
                        f"Error: No se puede asignar el cristal {cristal['ZFER']} a ninguna máquina disponible."
                    )
    
        return maquinas




    def verificar_maquina(self, cristal, maquina_ideal):
        if maquina_ideal == 0 and cristal.get("ClaveModelo") == "01VEXT":
            return False
        elif maquina_ideal == 1 and cristal.get("ClaveModelo") == "01VEXT":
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

    def optimizar(self, lites, cant_lites, iteraciones=1000):
        mejor_grupos = self.agrupar_lites_kmeans(lites)
        mejor_valor_objetivo = self.funcion_objetivo(mejor_grupos)
        mejor_distribucion = self.distribuir_cristales(mejor_grupos, cant_lites)
        lites_sorted = lites.sort_values(by="Perimetro").reset_index(drop=True)
        range_cluster = self.metodo_del_codo(
            lites_sorted["Perimetro"].values.reshape(-1, 1)
        )

        for _ in range(iteraciones):
            # Generar una nueva solución
            nuevos_grupos = self.agrupar_lites_kmeans(
                lites.sample(frac=1).reset_index(drop=True), range_cluster
            )
            nueva_distribucion = self.distribuir_cristales(nuevos_grupos, cant_lites)
            nueva_distribucion = [sorted(distribucion, key=lambda x: (x['Prioridad'], x['Perimetro'])) for distribucion in nueva_distribucion]
            nuevo_valor_objetivo = self.funcion_objetivo(
                nuevos_grupos
            )  # Evalúar la nueva solución

            if (
                nuevo_valor_objetivo < mejor_valor_objetivo
            ):  # Si la nueva solución es mejor, actualizar
                mejor_distribucion = nueva_distribucion
                mejor_valor_objetivo = nuevo_valor_objetivo
                # Ordenar cada grupo por perímetro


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
        df_cnc = []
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
                prioridad = [grupo["Prioridad"] for grupo in secuencia_optimizada[i]]
                tipo_cristal = [grupo["Operacion2"] for grupo in secuencia_optimizada[i]]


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
                        "Prioridad": prioridad,
                        "Pintura": tipo_cristal

                    }
                )

                df_cnc.to_excel(writer, sheet_name=f"{cnc_name}", index=False)
                print(f"Hoja de excel para {cnc_name} generado")
