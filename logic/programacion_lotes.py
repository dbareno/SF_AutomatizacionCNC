from utilities.sql_utilities import SqlUtilities
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class Programacion_lotes:

    def __init__(self):
        # Cargar datos input
        file_path = "data_loader/ordenes_optimizadas.xlsx"
        self.plan_lotes = pd.read_excel(file_path, sheet_name="secuencia_lotes")
        self.lista_ordenes = pd.read_excel(file_path, sheet_name="ordenes")
        self.self_sql = SqlUtilities()

        # Datos SQL
        self.self_sql = SqlUtilities()
        self.calendario = SqlUtilities.get_database_calendar(
            "SELECT * FROM TCAL_CALENDARIO_COLOMBIA_DIRECT"
        )
        self.auxiliar_mecanizado = SqlUtilities.get_database_sf(
            "SELECT * FROM SF_TiemposMecanizado"
        )

        # Cargar auxiliares
        self.lista_cristal = pd.read_excel("data_loader/SF_Tabla_Area_Cristal.xlsx")
        self.lista_proyectos = pd.read_excel("data_loader/Cliente_Proyectos.xlsx")
        self.desfases_lite = pd.read_excel(
            "data_loader/SF_Tiempos_Desfase.xlsx", sheet_name="Lite"
        )
        self.desfases_lote = pd.read_excel(
            "data_loader/SF_Tiempos_Desfase.xlsx", sheet_name="Lote"
        )

    def asignar_tipo_familia(self, row):
        if row["Mercado"] == "Benteler":
            if row["PlanCurve"] == "CURVE":
                return "C.x5"
            else:
                return "P.x5"
        elif row["PlanCurve"] == "CURVE":
            if row["Familia"] == "BAJO":
                return "C.nB"
            elif row["Familia"] == "V":
                return "C.nV"
            elif row["Familia"] == "ALTO":
                return "C.nA"
        elif row["PlanCurve"] == "FLAT":
            if row["proyecto"] == "proyecto":
                if row["TempladoQuimico"] == True:
                    return "P.nAProyTQ"
                elif row["Familia"] == "ALTO":
                    return "P.nAProy"
                else:
                    return "P.nVProy"
            elif row["Familia"] == "ALTO":
                return "P.Esp"
            else:
                return "P.partBoV"
        return np.nan

    def lista_ordenes_iteracion(self):

        merged = pd.merge(self.lista_ordenes, self.calendario, on="Orden", how="left")
        merged.dropna(subset="Planta", inplace=True)
        merged["OrdenZFER"] = merged["Orden"].astype(str) + merged["ZFER"].astype(
            int
        ).astype(str)
        self.auxiliar_mecanizado["OrdenZFER"] = self.auxiliar_mecanizado[
            "Orden"
        ].astype(str) + self.auxiliar_mecanizado["ZFER"].astype(str)
        self.auxiliar_mecanizado["ZFER"] = self.auxiliar_mecanizado["ZFER"].astype(str)
        self.lista_orden_iterada = pd.merge(
            merged, self.auxiliar_mecanizado, on=("OrdenZFER", "ZFER"), how="inner"
        )
        self.lista_orden_iterada.rename(columns={"Orden_x": "Orden"}, inplace=True)
        self.lista_orden_iterada = self.lista_orden_iterada[
            ["Orden", "ZFER", "Parte", "Familia", "ColorTOC", "CantHerramental",
             "ClaveModelo", "Operacion2", "Operacion1", "Material", "Area_y", "Mercado", 
             "PlanCurve", "TempladoQuimico", "Cliente", "ClienteDespacho"]
        ]

        self.lista_orden_iterada["Cliente_Despacho"] = self.lista_orden_iterada.apply(
            lambda row: (
                row["ClienteDespacho"]
                if pd.notna(row["ClienteDespacho"]) and row["ClienteDespacho"] != ""
                else row["Cliente"]
            ),
            axis=1,
        )
        

        self.lista_orden_iterada = self.lista_orden_iterada.merge(
            self.lista_proyectos[["Cliente_Despacho", "proyecto"]],
            on="Cliente_Despacho",
            how="left",
        )
        self.lista_orden_iterada["Tipo_Familia"] = self.lista_orden_iterada.apply(
            self.asignar_tipo_familia, axis=1
        )
        self.lista_orden_iterada.drop(
            columns=[
                "Familia",
                "Mercado",
                "PlanCurve",
                "TempladoQuimico",
                "Cliente",
                "ClienteDespacho",
                "proyecto",
                "Parte",
                "Cliente_Despacho",
            ],
            inplace=True,
        )

        self.lista_orden_iterada["Tamano"] = self.lista_orden_iterada["Area_y"].apply(
            lambda x: "GRANDE" if x > 0.9 else "PEQUENA"
        )

        self.lista_orden_iterada.rename(columns={"Area_y": "AREA"}, inplace=True)
        self.lista_orden_iterada["id_unico"] = self.lista_orden_iterada.apply(
            lambda row: f"{row['Orden']}{int(row['ZFER'])}{row['ClaveModelo']}", axis=1
        )
        self.lista_orden_iterada.drop_duplicates(subset="id_unico", inplace=True)
        #Eficiencia para las areas
        self.lista_orden_iterada["AREA"]=self.lista_orden_iterada["AREA"]*1.1

        return self.lista_orden_iterada

    def grupo_por_familia(self, incremento=0):
        grupos = []
        grupo_num = 1
        
        ordenes_unicas = self.lista_orden_iterada.drop_duplicates(subset=["Orden"])

        for familia, group_df in ordenes_unicas.groupby("Tipo_Familia"):
            max_cant = self.cant_max.get(familia, len(group_df)) + incremento

            for i in range(0, len(group_df), max_cant):
                # Filtrar las órdenes únicas para formar un subgrupo
                ordenes_subgrupo = group_df.iloc[i : i + max_cant]["Orden"]
    
                # Filtrar el DataFrame original para incluir todas las filas con esas órdenes
                subgrupo = self.lista_orden_iterada[self.lista_orden_iterada["Orden"].isin(ordenes_subgrupo)].copy()
                subgrupo["Grupo"] = grupo_num
    
                # Añadir el subgrupo a la lista de grupos
                grupos.append(subgrupo)
                grupo_num += 1

        return pd.concat(grupos).reset_index(drop=True)

    def tratamiento_datos_optimizados(self):

        lista_ordenes_merged = pd.merge(
            self.lista_ordenes,
            self.calendario,
            left_on="Orden",
            right_on="Orden",
            how="left",

        )  # Merge lista_ordenes con calendario
        ordenes_nan = lista_ordenes_merged[
            lista_ordenes_merged["Planta"].isna()
        ]  # Buscar ordenes con planta NaN

        try:
            if not ordenes_nan.empty:
                raise ValueError(
                    "La lista de ordenes trae valores NaN porque no los encuentra en calendario"
                )
        except ValueError as e:
            print(e)
            if e:
                print("guardando ordenes con error en odenes_null.xlsx")
                ordenes_nan.to_excel("ordenes_null.xlsx", index=False)
                print("Eliminando ordenes con error")

                lista_ordenes_merged.dropna(
                    subset="Planta", inplace=True
                )  # Visualizar NaN's en excel y eliminar del df principal para evitar errores en código
        lista_ordenes_merged["ZFER"] = lista_ordenes_merged["ZFER"].astype(int)
        lista_ordenes_merged["OrdenZFER"] = lista_ordenes_merged["Orden"].astype(
            str
        ) + lista_ordenes_merged["ZFER"].astype(str)
        lista_ordenes_merged = lista_ordenes_merged.drop(columns=["Orden"])
        self.auxiliar_mecanizado["OrdenZFER"] = self.auxiliar_mecanizado[
            "Orden"
        ].astype(str) + self.auxiliar_mecanizado["ZFER"].astype(str)
        self.zfer_exploid = pd.merge(
            lista_ordenes_merged,
            self.auxiliar_mecanizado,
            on=("OrdenZFER", "ZFER"),
            how="inner",
        )
        self.zfer_exploid = self.zfer_exploid[
            [
                "Orden",
                "ZFER",
                "Prioridad",
                "Parte",
                "Familia",
                "ColorTOC",
                "CantHerramental",
                "ClaveModelo",
                "Mercado",
                "PlanCurve",
                "TempladoQuimico",
                "Cliente",
                "ClienteDespacho",
                "Material",
                "Largo_y",
                "Ancho",
                "Perimetro",
                "Area_y",
                "Operacion1",
                "Operacion2",
                "C_Chaflan",
                "C_Caja",
                "C_Bisel",
                "C_BrilloC",
                "C_BrilloP",
                "C_CantoC",
                "C_CantoP",
            ]
        ]
        self.zfer_exploid["Cliente_Despacho"] = self.zfer_exploid.apply(
            lambda row: (
                row["ClienteDespacho"]
                if pd.notna(row["ClienteDespacho"]) and row["ClienteDespacho"] != ""
                else row["Cliente"]
            ),
            axis=1,
        )  # Encontrar cliente final para funcion de familias

        self.zfer_exploid = self.zfer_exploid.merge(
            self.lista_proyectos[["Cliente_Despacho", "proyecto"]],
            on="Cliente_Despacho",
            how="left",
        )
        self.zfer_exploid["Tipo_Familia"] = self.zfer_exploid.apply(
            self.asignar_tipo_familia, axis=1
        )  # Asignar familias con funcion

        self.zfer_exploid.drop(
            columns=[
                "Familia",
                "Mercado",
                "PlanCurve",
                "TempladoQuimico",
                "Cliente",
                "ClienteDespacho",
                "proyecto",
            ],
            inplace=True,
        )
        self.zfer_exploid["C_Notch"] = 0
        self.zfer_exploid["C_Perforaciones"] = 0
        self.zfer_exploid["ZFER"] = self.zfer_exploid["ZFER"].astype(int).astype(str)
        self.zfer_exploid["id_unico"] = self.zfer_exploid.apply(
            lambda row: str(row["Orden"])
            + str(int(row["ZFER"]))
            + str(row["ClaveModelo"]),
            axis=1,
        )
        self.zfer_exploid["Tiempo"] = pd.NA
        self.zfer_exploid["Tamano"] = self.zfer_exploid["Area_y"].apply(
            lambda x: "GRANDE" if x > 0.9 else "PEQUENA"
        )
        self.zfer_exploid.drop_duplicates(subset="id_unico", keep="first", inplace=True)
        self.zfer_exploid.rename(
            columns={
                "Parte": "PartShort",
                "Largo_y": "LARGO",
                "Ancho": "ANCHO",
                "Area_y": "AREA",
            },
            inplace=True,
        )

        zfer_exploid_mecanizados = self.zfer_exploid[
            self.zfer_exploid["Operacion1"] == "MECANIZADO"
        ]
        zfer_exploid_pinturas = self.zfer_exploid[
            self.zfer_exploid["Operacion2"] == "VITRIFICADO"
        ]

        zfer_exploid_pinturas = zfer_exploid_pinturas.reset_index(drop=True)
        #Corrección de eficiencia para las areas
        self.zfer_exploid["AREA"]=self.zfer_exploid["AREA"]*1.1

        return self.zfer_exploid, zfer_exploid_mecanizados, zfer_exploid_pinturas

    def agrupacion_material(self, lista_optimizada):
        # Paso 1: Agrupación inicial y agregación de datos
        agrupacion = (
            lista_optimizada.groupby(["Material", "Tipo_Familia", "Operacion2"])
            .agg(
                id_unico=("id_unico", list),
                Cantidad_Ordenes=("Orden", lambda x: len(set(x))),
                Cantidad_Lites=("id_unico", "size"),
                Cantidad_Mecanizados=(
                    "Operacion1",
                    lambda x: (x == "MECANIZADO").sum(),
                ),
                Cantidad_Grandes=("Tamano", lambda x: (x == "GRANDE").sum()),
                Cantidad_Pequenas=("Tamano", lambda x: (x == "PEQUENA").sum()),
                AREA=("AREA", "sum"),
            )
            .reset_index()
        )

        # Paso 2: Cálculo de proporciones y fusión con datos adicionales
        agrupacion["Relacion_Grandes"] = (
            agrupacion["Cantidad_Grandes"] / agrupacion["Cantidad_Lites"]
        )
        agrupacion["Relacion_Pequenas"] = (
            agrupacion["Cantidad_Pequenas"] / agrupacion["Cantidad_Lites"]
        )

        # Paso 3: Fusión con datos de cristales y cálculo de la cantidad de cristales
        agrupacion = agrupacion.merge(
            self.lista_cristal, left_on="Material", right_on="material2", how="left"
        )
        agrupacion["Cantidad_cristales"] = agrupacion["AREA"] / (
            agrupacion["MEDIDA"] * 0.85
        )

        # Paso 4: Limpieza y renombrado de columnas
        agrupacion.drop(columns=["material2", "COD MATERIAL", "MATERIAL"], inplace=True)
        agrupacion.drop_duplicates(subset="id_unico", keep="first", inplace=True)

        # Paso 5: Asignación de valores a "Pintura/Paquete"
        agrupacion.rename(columns={"Operacion2": "Pintura/Paquete"}, inplace=True)
        agrupacion["Pintura/Paquete"] = agrupacion["Pintura/Paquete"].apply(
            lambda x: (
                "PINTURA"
                if x == "VITRIFICADO"
                else ("PAQUETE" if pd.isna(x) or x == "" else x)
            )
        )

        # Paso 6: Fusión con desfases y eliminación de duplicados
        agrupacion = agrupacion.merge(
            self.desfases_lite[["Tipo_Familia", "corte"]], on="Tipo_Familia", how="left"
        )
        agrupacion.drop_duplicates(subset="id_unico", inplace=True)

        return agrupacion

    def evaluar_optimizaciones(self, df, df_agrupado):
        alertas = []
        self.cant_max = {
            "C.nB": 32,
            "C.nV": 15,
            "C.x5": 12,
            "C.nA": 10,
            "P.partBoV": 26,
            "P.x5": 24,
            "P.nVProy": 35,
            "P.nAProy": 15,
            "P.nAProyTQ": 17,
            "P.Esp": 16,
        }
    # Evaluar piezas por familia
        for tipo_familia, max_value in self.cant_max.items():
            df_familia = df[df["Tipo_Familia"].str.contains(tipo_familia, na=False)]
            cantidad_ordenes_familia = df_familia["Orden"].nunique()

            if not df_familia.empty:
                if cantidad_ordenes_familia != max_value:
                    comparacion = (
                        "menos" if cantidad_ordenes_familia < max_value else "más"
                    )

                    alertas.append(
                        f"Alerta: {tipo_familia} tiene {comparacion} órdenes ({cantidad_ordenes_familia}) que el valor ideal ({max_value})."
                    )

        # Evaluar relación de piezas pequeñas y piezas grandes
        for _, row in df_agrupado[df_agrupado["Relacion_Pequenas"] < 0.75].iterrows():
            alertas.append(
                f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una relación de piezas pequeñas menor a 0.75 ({row['Relacion_Pequenas']:.2f})"
            )

        # Evaluar cantidad de cristales para corte
        for _, row in df_agrupado[
            (df_agrupado["Cantidad_cristales"] < 2)
            & ((df_agrupado["Cantidad_cristales"] % 1) < 0.5)
        ].iterrows():
            porcentaje = row["Cantidad_cristales"] % 1 * 100
            cant_laminas = (row["Cantidad_cristales"] // 1) + 1
            alertas.append(
                f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una cantidad de laminas: {cant_laminas:.0f} con optimización de ultima lamina de {porcentaje:.2f}%"
            )

        return alertas

    def obtener_desfase(tipo_familia, tipo_pintura_paquete, desfases_dict):
        if tipo_pintura_paquete == "PINTURA":
            return desfases_dict.get(
                tipo_familia, 0
            )  # Retorna 0 si el tipo de familia no está en el diccionario
        return 0  # No aplica desfase si no es pintura

    def tiempo_corte_material(self, lista_agrupada_sorted):
        lista_agrupada_sorted["Tiempo_corte(min)"] = lista_agrupada_sorted.apply(
            lambda row: row["Cantidad_Lites"] * row["corte"], axis=1
        )

    def generar_secuencia_corte(self, lista_agrupada_sorted):
        # Agrupar por Tipo_Familia y calcular el tiempo total de corte para Pintura
        familias = (
            lista_agrupada_sorted[lista_agrupada_sorted["Pintura/Paquete"] == "PINTURA"]
            .groupby("Tipo_Familia")["Tiempo_corte(min)"]
            .sum()
            .reset_index(name="Tiempo_Pintura")
            .sort_values(by="Tiempo_Pintura", ascending=False)
        )

        # Crear la secuencia de corte
        secuencia_corte = []

        for _, row in familias.iterrows():
            tipo_familia = row["Tipo_Familia"]

            # Filtrar por Tipo_Familia
            grupo = lista_agrupada_sorted[
                lista_agrupada_sorted["Tipo_Familia"] == tipo_familia
            ]

            # Calcular tiempos
            tiempo_pintura = row["Tiempo_Pintura"]
            tiempo_paquete = grupo[grupo["Pintura/Paquete"] == "PAQUETE"][
                "Tiempo_corte(min)"
            ].sum()
            desfase = self.desfases_lite.get(tipo_familia, 0)

            # Añadir filas a la secuencia de corte
            secuencia_corte.append(
                {
                    "Tipo_Familia": tipo_familia,
                    "Pintura/Paquete": "PINTURA",
                    "Tiempo_Acumulado": tiempo_pintura,
                }
            )

            secuencia_corte.append(
                {
                    "Tipo_Familia": tipo_familia,
                    "Pintura/Paquete": "PAQUETE",
                    "Tiempo_Acumulado": tiempo_pintura + desfase + tiempo_paquete,
                }
            )

        return pd.DataFrame(secuencia_corte).reset_index(drop=True)

    def agrupacion_material_iterada(self, lista_optimizada):
        # Agrupar por Material, Tipo_Familia, Operacion2, y Grupo para obtener las estadísticas requeridas
        self.lista_agrupada = (
            lista_optimizada.groupby(["Material", "Tipo_Familia", "Operacion2", "Grupo"])
            .agg(
                id_unico=("id_unico", list),
                Cantidad_Ordenes=("Orden", lambda x: len(set(x))),
                Cantidad_Lites=("id_unico", "size"),
                Cantidad_Mecanizados=("Operacion1", lambda x: (x == "MECANIZADO").sum()),
                Cantidad_Grandes=("Tamano", lambda x: (x == "GRANDE").sum()),
                Cantidad_Pequenas=("Tamano", lambda x: (x == "PEQUENA").sum()),
                AREA=("AREA", "sum"),
            )
            .reset_index()
        )

        # Calcular relaciones de Grandes y Pequeñas
        self.lista_agrupada["Relacion_Grandes"] = (
            self.lista_agrupada["Cantidad_Grandes"] / self.lista_agrupada["Cantidad_Lites"]
        )
        self.lista_agrupada["Relacion_Pequenas"] = (
            self.lista_agrupada["Cantidad_Pequenas"] / self.lista_agrupada["Cantidad_Lites"]
        )

        # Merge con self.lista_cristal
        self.lista_agrupada = self.lista_agrupada.merge(
            self.lista_cristal, left_on="Material", right_on="material2", how="left"
        ).drop(columns=["material2", "COD MATERIAL", "MATERIAL"])

        # Calcular Cantidad_cristales
        self.lista_agrupada["Cantidad_cristales"] = self.lista_agrupada["AREA"] / (
            self.lista_agrupada["MEDIDA"] * 0.85
        )

        # Renombrar y transformar la columna Operacion2 a Pintura/Paquete
        self.lista_agrupada.rename(
            columns={"Operacion2": "Pintura/Paquete"}, inplace=True
        )
        self.lista_agrupada["Pintura/Paquete"] = self.lista_agrupada[
            "Pintura/Paquete"
        ].apply(
            lambda x: (
                "PINTURA"
                if x == "VITRIFICADO"
                else "PAQUETE" if pd.isna(x) or x == "" else x
            )
        )

        # Merge con desfases_lite para agregar el corte correspondiente
        self.lista_agrupada = pd.merge(
            self.lista_agrupada,
            self.desfases_lite[["Tipo_Familia", "corte"]],
            on="Tipo_Familia",
            how="left",
        ).drop_duplicates(subset="id_unico")

        return self.lista_agrupada

    def evaluar_iteracion(
        self, agrupacion_lotes_familia, agrupacion_lotes_familia_materiales
    ):
        # Inicializar un diccionario para almacenar las alertas por grupo
        alertas_lotes_familia = {}

        # Obtener el rango de grupos
        grupos = agrupacion_lotes_familia["Grupo"].unique()

        # Iterar sobre cada grupo
        for grupo in grupos:
            # Filtrar los DataFrames por el grupo actual
            df_familia = agrupacion_lotes_familia[
                agrupacion_lotes_familia["Grupo"] == grupo
            ]
            df_materiales = agrupacion_lotes_familia_materiales[
                agrupacion_lotes_familia_materiales["Grupo"] == grupo
            ]

            # Evaluar optimizaciones y generar alertas
            alertas_iterada = self.evaluar_optimizaciones(df_familia, df_materiales)

            # Si hay alertas, almacenarlas en el diccionario
            if alertas_iterada:
                alertas_lotes_familia[grupo] = pd.DataFrame({"Alerta": alertas_iterada})

        return alertas_lotes_familia


    def optimizar_agrupaciones(self):
        mejor_alertas = None
        mejor_agrupacion_lotes_familia = None
        mejor_agrupacion_lotes_familia_materiales = None
        mejor_incremento = 0
        lista_orden_iterada_drop_duplicates = self.lista_orden_iterada.drop_duplicates(subset = "Orden", inplace = False)
        lista_orden_iterada_drop_duplicates['cant_max'] = lista_orden_iterada_drop_duplicates["Tipo_Familia"].map(self.cant_max)
        min_elementos = np.ceil((lista_orden_iterada_drop_duplicates['cant_max'].min()) *1.3).astype(int)- np.ceil((lista_orden_iterada_drop_duplicates['cant_max'].min())).astype(int)
        #Iterar sobre los incrementos para ajustar el tamaño de los grupos por familia
        for incremento in range(min_elementos):  #Ajustar incrementos de cantidad por familia

            #Agrupar por familia con el tamaño ajustado del grupo
            agrupacion_lotes_familia = self.grupo_por_familia(incremento)

            #Agrupar materiales según los grupos
            agrupacion_lotes_familia_materiales = self.agrupacion_material_iterada(
                agrupacion_lotes_familia
            )

            #Evaluar optimizaciones y generar alertas

            alertas_lotes_familia = self.evaluar_iteracion(
                agrupacion_lotes_familia, agrupacion_lotes_familia_materiales
            )

            #Comparar y almacenar el mejor resultado

            if mejor_alertas is None or len(alertas_lotes_familia) < len(mejor_alertas):
                mejor_alertas = alertas_lotes_familia
                mejor_agrupacion_lotes_familia = agrupacion_lotes_familia
                mejor_agrupacion_lotes_familia_materiales = (
                    agrupacion_lotes_familia_materiales
                )
                mejor_incremento = incremento

            #Si no hay alertas, se ha encontrado la agrupación óptima

            if not alertas_lotes_familia:
                break

        print(
            f"Mejor agrupación fue encontrada con menor número de alertas con incremento de {mejor_incremento} órdenes"
        )

        return (
            mejor_agrupacion_lotes_familia,
            mejor_agrupacion_lotes_familia_materiales,
            mejor_alertas,
        )
