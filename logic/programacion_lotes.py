from utilities.sql_utilities import SqlUtilities
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class Programacion_lotes:

    def __init__(self):

        file_path = "data_loader/Histórico Lotes.xlsx"  # No necesaria
        self.lista_corte = pd.read_excel(file_path, sheet_name="Lotes")
        file_path = "data_loader/Histórico Lotes.xlsx"  # No necesaria
        self.plan_lotes = pd.read_excel(file_path, sheet_name="CONTROL PLAN CORTE")
        file_path = "data_loader/ordenes_optimizadas.xlsx"  # Lista de entrada
        self.lista_ordenes = pd.read_excel(file_path)
        self.self_sql = SqlUtilities()
        query = "SELECT * FROM TCAL_CALENDARIO_COLOMBIA_DIRECT"  # Obligatoria
        self.calendario = SqlUtilities.get_database_calendar(query)
        query = "SELECT * FROM SF_TiemposMecanizado"  # Obligatoria
        self.auxiliar_mecanizado = SqlUtilities.get_database_sf(query)
        query = "SELECT * FROM SF_TiemposMecanizado_ZFER"  # Obligatoria
        self.tmec_zfer = SqlUtilities.get_database_sf(query)
        file_path = (
            "data_loader/SF_Tabla_Area_Cristal.xlsx"  # Obligatoria para opt cristal
        )
        self.lista_cristal = pd.read_excel(file_path)
        file_path = "data_loader/Cliente_Proyectos.xlsx"  # Obligatoria para familias
        self.lista_proyectos = pd.read_excel(file_path)
        self.desfases = {
            "C.nB": 300,
            "C.nV": 180,
            "C.x5": 360,
            "C.nA": 0,
            "P.partBoV": 240,
            "P.x5": 300,
            "P.nVProy": 300,
            "P.nAProy": 0,
            "P.nAProyTQ": 360,
            "P.Esp": 0,
        }  # convertirlo en lectura excel #Obligatorio para desfases entre pintura paquete
        file_path = "data_loader/SF_Tiempos_Desfase.xlsx"
        self.lista_desfase = pd.read_excel(
            file_path, sheet_name="Lite"
        )  # desfase por lite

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

        lista_ordenes_merged = pd.merge(
            self.lista_ordenes,
            self.calendario,
            left_on="Orden",
            right_on="Orden",
            how="left",
        )
        lista_ordenes_merged.dropna(subset="Planta", inplace=True)
        lista_ordenes_merged["ZFER"] = lista_ordenes_merged["ZFER"].astype(int)
        lista_ordenes_merged["OrdenZFER"] = lista_ordenes_merged["Orden"].astype(
            str
        ) + lista_ordenes_merged["ZFER"].astype(str)
        lista_ordenes_merged = lista_ordenes_merged.drop(columns=["Orden"])
        self.auxiliar_mecanizado["OrdenZFER"] = self.auxiliar_mecanizado[
            "Orden"
        ].astype(str) + self.auxiliar_mecanizado["ZFER"].astype(str)
        self.lista_orden_iterada = pd.merge(
            lista_ordenes_merged,
            self.auxiliar_mecanizado,
            on=("OrdenZFER", "ZFER"),
            how="inner",
        )
        self.lista_orden_iterada = self.lista_orden_iterada[
            [
                "Orden",
                "ZFER",
                "Parte",
                "Familia",
                "ColorTOC",
                "CantHerramental",
                "ClaveModelo",
                "Operacion2",
                "Operacion1",
                "Material",
                "Area_y",
                "Mercado",
                "PlanCurve",
                "TempladoQuimico",
                "Cliente",
                "ClienteDespacho",
            ]
        ]
        # self.lista_orden_iterada = self.lista_orden_iterada[self.lista_orden_iterada["Orden"] <= 50000000 ]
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
            lambda row: str(row["Orden"])
            + str(int(row["ZFER"]))
            + str(row["ClaveModelo"]),
            axis=1,
        )
        self.lista_orden_iterada.drop_duplicates(subset="Orden", inplace=True)

        return self.lista_orden_iterada

    def grupo_por_familia(self, incremento=0):
        grupos = []
        grupo_num = 1
    
        for familia, group_df in self.lista_orden_iterada.groupby("Tipo_Familia"):
            max_cant = self.cant_max.get(familia, len(group_df)) + incremento
    
            for i in range(0, len(group_df), max_cant):
                subgrupo = group_df.iloc[i : i + max_cant].copy()
                subgrupo["Grupo"] = grupo_num
                grupos.append(subgrupo)
                grupo_num += 1
    
        df_grupos = pd.concat(grupos).reset_index(drop=True)
        return df_grupos


    def tratamiento_datos_optimizados(self):

        lista_ordenes_merged = pd.merge(
            self.lista_ordenes,
            self.calendario,
            left_on="Orden",
            right_on="Orden",
            how="left",
        )
        try:
            if lista_ordenes_merged["Planta"].isnull().values.any():
                raise ValueError(
                    "La lista de ordenes trae valores NaN porque no los encuentra en calendario"
                )
        except ValueError as e:
            print(e)
            if e:
                ordenes_nan = lista_ordenes_merged[
                    lista_ordenes_merged["Planta"].isnull()
                ]
                print("guardando ordenes con error en odenes_null.xlsx")
                ordenes_nan.to_excel("ordenes_null.xlsx", index=False)
                print("Eliminando ordenes con error")
                lista_ordenes_merged.dropna(subset="Planta", inplace=True)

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
        )
        self.zfer_exploid = self.zfer_exploid.merge(
            self.lista_proyectos[["Cliente_Despacho", "proyecto"]],
            on="Cliente_Despacho",
            how="left",
        )
        self.zfer_exploid["Tipo_Familia"] = self.zfer_exploid.apply(
            self.asignar_tipo_familia, axis=1
        )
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
        self.zfer_exploid["C_Perforaciones"] = 0
        self.zfer_exploid["Tiempo"] = pd.NA
        self.zfer_exploid["Tamano"] = self.zfer_exploid["Area_y"].apply(
            lambda x: "GRANDE" if x > 0.9 else "PEQUENA"
        )
        self.zfer_exploid.drop_duplicates(subset="id_unico", keep="first", inplace=True)
        self.zfer_exploid.rename(columns={"Parte": "PartShort"}, inplace=True)
        self.zfer_exploid.rename(columns={"Largo_y": "LARGO"}, inplace=True)
        self.zfer_exploid.rename(columns={"Ancho": "ANCHO"}, inplace=True)
        self.zfer_exploid.rename(columns={"Area_y": "AREA"}, inplace=True)
        self.zfer_exploid = self.zfer_exploid.reset_index(drop=True)
        zfer_exploid_mecanizados = self.zfer_exploid[
            self.zfer_exploid["Operacion1"] == "MECANIZADO"
        ]
        zfer_exploid_mecanizados = zfer_exploid_mecanizados.reset_index(drop=True)
        zfer_exploid_pinturas = self.zfer_exploid[
            self.zfer_exploid["Operacion2"] == "VITRIFICADO"
        ]
        zfer_exploid_pinturas = zfer_exploid_pinturas.reset_index(drop=True)

        return self.zfer_exploid, zfer_exploid_mecanizados, zfer_exploid_pinturas

    """def tratamiento_datos_nulls(self, ordenes_null):
        
        lista_null_merged = pd.merge(
            ordenes_null,
            self.t_mec_ZFER,
            left_on="Orden",
            right_on="Orden",
            how="left",
        )
        try:
            if lista_ordenes_merged["Planta"].isnull().values.any():
                raise ValueError(
                    "La lista de ordenes trae valores NaN porque no los encuentra en calendario"
                )
        except ValueError as e:
            print(e)
            if e:
                ordenes_nan = lista_ordenes_merged[
                    lista_ordenes_merged["Planta"].isnull()
                ]
                print("guardando ordenes con error en odenes_null.xlsx")
                ordenes_nan.to_excel("ordenes_null.xlsx", index=False)
                print("Eliminando ordenes con error")
                lista_ordenes_merged.dropna(subset="Planta", inplace=True)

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
        )
        self.zfer_exploid = self.zfer_exploid.merge(
            self.lista_proyectos[["Cliente_Despacho", "proyecto"]],
            on="Cliente_Despacho",
            how="left",
        )
        self.zfer_exploid["Tipo_Familia"] = self.zfer_exploid.apply(
            self.asignar_tipo_familia, axis=1
        )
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
        self.zfer_exploid["C_Perforaciones"] = 0
        self.zfer_exploid["Tiempo"] = pd.NA
        self.zfer_exploid["Tamano"] = self.zfer_exploid["Area_y"].apply(
            lambda x: "GRANDE" if x > 0.9 else "PEQUENA"
        )
        self.zfer_exploid.drop_duplicates(subset="id_unico", keep="first", inplace=True)
        self.zfer_exploid.rename(columns={"Parte": "PartShort"}, inplace=True)
        self.zfer_exploid.rename(columns={"Largo_y": "LARGO"}, inplace=True)
        self.zfer_exploid.rename(columns={"Ancho": "ANCHO"}, inplace=True)
        self.zfer_exploid.rename(columns={"Area_y": "AREA"}, inplace=True)
        self.zfer_exploid = self.zfer_exploid.reset_index(drop=True)
        zfer_exploid_mecanizados = self.zfer_exploid[
            self.zfer_exploid["Operacion1"] == "MECANIZADO"
        ]
        zfer_exploid_mecanizados = zfer_exploid_mecanizados.reset_index(drop=True)
        zfer_exploid_pinturas = self.zfer_exploid[
            self.zfer_exploid["Operacion2"] == "VITRIFICADO"
        ]
        zfer_exploid_pinturas = zfer_exploid_pinturas.reset_index(drop=True)

        return self.zfer_exploid, zfer_exploid_mecanizados, zfer_exploid_pinturas"""

        

    def agrupacion_material(self, lista_optimizada):
        self.completos = ["Alto", "Proyecto_alto", "Proyecto_especial"]
        familia_por_material = (
            lista_optimizada.groupby(["Material", "Tipo_Familia", "Operacion2"])
            .size()
            .reset_index(name="count")
        )
        self.lista_agrupada = pd.DataFrame(
            familia_por_material, columns=["Material", "Tipo_Familia", "Operacion2"]
        )
        self.lista_agrupada = (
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
        self.lista_agrupada["Relacion_Grandes"] = (
            self.lista_agrupada["Cantidad_Grandes"]
            / self.lista_agrupada["Cantidad_Lites"]
        )
        self.lista_agrupada["Relacion_Pequenas"] = (
            self.lista_agrupada["Cantidad_Pequenas"]
            / self.lista_agrupada["Cantidad_Lites"]
        )
        self.lista_agrupada = self.lista_agrupada.merge(
            self.lista_cristal, left_on="Material", right_on="material2", how="left"
        )
        self.lista_agrupada.drop(
            columns=["material2", "COD MATERIAL", "MATERIAL"], inplace=True
        )
        self.lista_agrupada["Cantidad_cristales"] = self.lista_agrupada["AREA"] / (
            self.lista_agrupada["MEDIDA"] * 0.85
        )
        self.lista_agrupada.drop_duplicates(
            subset="id_unico", keep="first", inplace=True
        )
        self.lista_agrupada.rename(
            columns={"Operacion2": "Pintura/Paquete"}, inplace=True
        )
        self.lista_agrupada["Pintura/Paquete"] = self.lista_agrupada[
            "Pintura/Paquete"
        ].apply(
            lambda x: (
                "PINTURA"
                if x == "VITRIFICADO"
                else ("PAQUETE" if pd.isna(x) or x == "" else x)
            )
        )

        self.lista_agrupada["Cantidad_cristales"] = self.lista_agrupada["AREA"] / (
            self.lista_agrupada["MEDIDA"] * 0.85
        )
        self.lista_agrupada.drop_duplicates(
            subset="id_unico", keep="first", inplace=True
        )
        self.lista_agrupada.rename(
            columns={"Operacion2": "Pintura/Paquete"}, inplace=True
        )
        self.lista_agrupada["Pintura/Paquete"] = self.lista_agrupada[
            "Pintura/Paquete"
        ].apply(
            lambda x: (
                "PINTURA"
                if x == "VITRIFICADO"
                else ("PAQUETE" if pd.isna(x) or x == "" else x)
            )
        )
        self.lista_agrupada = pd.merge(
            self.lista_agrupada,
            self.lista_desfase[["Tipo_Familia", "corte"]],
            on="Tipo_Familia",
            how="left",
        )
        self.lista_agrupada.drop_duplicates(subset="id_unico", inplace=True)

        return self.lista_agrupada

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
            df = df[
                df["Tipo_Familia"].str.contains(tipo_familia, na=False)
            ]  # Filtrar DF y obtener coincidencias de familia
            if not df.empty:  # Si hay coincidencias verificar cantidades
                cantidad_ordenes_familia = df["Orden"].nunique()
                if cantidad_ordenes_familia < max_value:
                    alertas.append(
                        f"Alerta: {tipo_familia} tiene menos órdenes ({cantidad_ordenes_familia}) que el valorideal ({max_value})."
                    )
                elif cantidad_ordenes_familia > max_value:
                    alertas.append(
                        f"Alerta: {tipo_familia} tiene más órdenes ({cantidad_ordenes_familia}) que el valor ideal ({max_value})."
                    )
        # Evaluar relacion de piezas pequeñas y piezas grandes
        condicion1 = df_agrupado[df_agrupado["Relacion_Pequenas"] < 0.75]
        for index, row in condicion1.iterrows():
            mensaje = f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una relación de piezas pequeñas menor a 0.75 ({row['Relacion_Pequenas']})"
            alertas.append(mensaje)

        # Evaluar Cantidad Cristal para corte
        condicion2 = df_agrupado[
            (df_agrupado["Cantidad_cristales"] < 2)
            & ((df_agrupado["Cantidad_cristales"] % 1) < 0.5)
        ]
        for index, row in condicion2.iterrows():
            porcentaje = row["Cantidad_cristales"] % 1
            mensaje = f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una cantidad de cristales menor a 2 con optimización de {porcentaje*100}%"
            alertas.append(mensaje)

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
        # Inicializa la lista para almacenar la secuencia
        secuencia_corte = []

        # Se Agrupan por Tipo_Familia y se calcula el tiempo total de corte para pinturas
        familias = (
            lista_agrupada_sorted.groupby("Tipo_Familia")
            .apply(
                lambda df: df[df["Pintura/Paquete"] == "PINTURA"][
                    "Tiempo_corte(min)"
                ].sum()
            )
            .reset_index()
            .rename(columns={0: "Tiempo_Pintura"})
        )

        # Se Ordenan las familias por el total de tiempo de corte para Pintura en orden descendente
        familias = familias.sort_values(by="Tiempo_Pintura", ascending=False)

        # Se Itera sobre cada familia ordenada
        for _, row in familias.iterrows():
            tipo_familia = row["Tipo_Familia"]

            # Se Filtra el grupo por Tipo_Familia
            grupo = lista_agrupada_sorted[
                lista_agrupada_sorted["Tipo_Familia"] == tipo_familia
            ]

            # Se divide el grupo en Pintura y Paquete
            grupo_pintura = grupo[grupo["Pintura/Paquete"] == "PINTURA"]
            grupo_paquete = grupo[grupo["Pintura/Paquete"] == "PAQUETE"]

            # Se obtiene el desfase para esta familia
            desfase = self.desfases.get(tipo_familia, 0)

            # Se calcula el tiempo total de corte para Pintura y Paquete
            tiempo_pintura = grupo_pintura["Tiempo_corte(min)"].sum()
            tiempo_paquete = grupo_paquete["Tiempo_corte(min)"].sum()

            secuencia_corte.append(
                {  # Se añaden las filas a la secuencia de corte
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
        secuencia_corte_df = pd.DataFrame(secuencia_corte).reset_index(drop=True)

        return secuencia_corte_df

    def agrupacion_material_iterada(self, lista_optimizada):
        self.completos = ["Alto", "Proyecto_alto", "Proyecto_especial"]

        familia_por_material = (
            lista_optimizada.groupby(
                ["Material", "Tipo_Familia", "Operacion2", "Grupo"]
            )
            .size()
            .reset_index(name="count")
        )

        self.lista_agrupada = pd.DataFrame(
            familia_por_material,
            columns=["Material", "Tipo_Familia", "Operacion2", "Grupo"],
        )

        self.lista_agrupada = (
            lista_optimizada.groupby(
                ["Material", "Tipo_Familia", "Operacion2", "Grupo"]
            )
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

        self.lista_agrupada["Relacion_Grandes"] = (
            self.lista_agrupada["Cantidad_Grandes"]
            / self.lista_agrupada["Cantidad_Lites"]
        )
        self.lista_agrupada["Relacion_Pequenas"] = (
            self.lista_agrupada["Cantidad_Pequenas"]
            / self.lista_agrupada["Cantidad_Lites"]
        )

        self.lista_agrupada = self.lista_agrupada.merge(
            self.lista_cristal, left_on="Material", right_on="material2", how="left"
        )
        self.lista_agrupada.drop(
            columns=["material2", "COD MATERIAL", "MATERIAL"], inplace=True
        )

        self.lista_agrupada["Cantidad_cristales"] = self.lista_agrupada["AREA"] / (
            self.lista_agrupada["MEDIDA"] * 0.85
        )

        self.lista_agrupada.drop_duplicates(
            subset="id_unico", keep="first", inplace=True
        )

        self.lista_agrupada.rename(
            columns={"Operacion2": "Pintura/Paquete"}, inplace=True
        )

        self.lista_agrupada["Pintura/Paquete"] = self.lista_agrupada[
            "Pintura/Paquete"
        ].apply(
            lambda x: (
                "PINTURA"
                if x == "VITRIFICADO"
                else ("PAQUETE" if pd.isna(x) or x == "" else x)
            )
        )

        self.lista_agrupada = pd.merge(
            self.lista_agrupada,
            self.lista_desfase[["Tipo_Familia", "corte"]],
            on="Tipo_Familia",
            how="left",
        )

        self.lista_agrupada.drop_duplicates(subset="id_unico", inplace=True)

        return self.lista_agrupada
    
    def evaluar_iteracion(self, agrupacion_lotes_familia, agrupacion_lotes_familia_materiales):
        min_grupo = agrupacion_lotes_familia["Grupo"].min()
        max_grupo = agrupacion_lotes_familia["Grupo"].max()
        alertas_lotes_familia = {}        
        for grupo in range(min_grupo, max_grupo + 1):
            alertas_iterada = self.evaluar_optimizaciones(
                agrupacion_lotes_familia[agrupacion_lotes_familia["Grupo"] == grupo],
                agrupacion_lotes_familia_materiales[
                    agrupacion_lotes_familia_materiales["Grupo"] == grupo
                ],
            )

            if alertas_iterada:
                # Crear un DataFrame con la cantidad de alertas
                df_alertas = pd.DataFrame({"Alerta": alertas_iterada})

                # Almacenar el DataFrame en el diccionario
                alertas_lotes_familia[grupo] = df_alertas
                
        return alertas_lotes_familia

    def optimizar_agrupaciones(self):
        mejor_alertas = None
        mejor_agrupacion_lotes_familia = None
        mejor_agrupacion_lotes_familia_materiales = None
    
        for incremento in range(0, 30):  # Ajusta el rango según lo que necesites

            # Generar iteración de órdenes por familia
            lista_ordenes_iterada = self.lista_ordenes_iteracion()
            
            # Agrupar por familia con el tamaño ajustado del grupo
            agrupacion_lotes_familia = self.grupo_por_familia(incremento)
            
            # Agrupar materiales según los grupos
            agrupacion_lotes_familia_materiales = self.agrupacion_material_iterada(agrupacion_lotes_familia)
            
            # Evaluar optimizaciones
            alertas_lotes_familia = self.evaluar_iteracion(agrupacion_lotes_familia, agrupacion_lotes_familia_materiales)
            
            # Comparar y almacenar el mejor resultado
            if mejor_alertas is None or len(alertas_lotes_familia) < len(mejor_alertas):
                mejor_alertas = alertas_lotes_familia
                mejor_agrupacion_lotes_familia = agrupacion_lotes_familia
                mejor_agrupacion_lotes_familia_materiales = agrupacion_lotes_familia_materiales
                mejor_incremento = incremento
            
            # Si encuentras una iteración con 0 alertas, puedes detener el ciclo
            if len(alertas_lotes_familia) == 0:
                break
    
        # Al final del ciclo, mejor_alertas contendrá las alertas del mejor agrupamiento
        print(f"Mejor agrupación fue encontrada con menor número de alertas con incremento de {mejor_incremento}")

        
        return mejor_agrupacion_lotes_familia, mejor_agrupacion_lotes_familia_materiales, mejor_alertas


