from utilities.sql_utilities import SqlUtilities
import pandas as pd
import numpy as np


class Programacion_lotes:

    def __init__(self):

        file_path = "data_loader/Histórico Lotes.xlsx"
        self.lista_corte = pd.read_excel(file_path, sheet_name="Lotes")
        file_path = "data_loader/ordenes_optimizadas.xlsx"
        self.lista_ordenes = pd.read_excel(file_path)
        file_path = "data_loader/calendario.xlsx"
        self.calendario = pd.read_excel(file_path, sheet_name="Consulta1")
        self.self_sql = SqlUtilities()
        query = "SELECT * FROM SF_TiemposMecanizado"
        self.auxiliar_mecanizado = SqlUtilities.get_database_sf(query)
        file_path = "data_loader/SF_Tabla_Area_Cristal.xlsx"
        self.lista_cristal = pd.read_excel(file_path)
        file_path = "data_loader/Cliente_Proyectos.xlsx"
        self.lista_proyectos = pd.read_excel(file_path)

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

    def tratamiento_datos_historico_lotes(self):

        self.lista_corte = self.lista_corte.loc[
            self.lista_corte["ESTADO SAP"] == "01CORTE"
        ]
        self.lista_ordenes_merged = self.lista_ordenes_merged.drop(columns=["Orden"])
        self.lista_corte["id_unico"] = self.lista_corte.apply(
            lambda row: str(int(row["ZFER"])) + str(row["KEY MODEL"]), axis=1
        )
        self.auxiliar_mecanizado["id_unico"] = self.auxiliar_mecanizado["ZFER"].astype(
            str
        ) + self.auxiliar_mecanizado["ClaveModelo"].astype(str)
        self.lista_corte_merged = self.lista_corte.merge(
            self.auxiliar_mecanizado[
                [
                    "id_unico",
                    "Operacion1",
                    "Perimetro",
                    "Area",
                    "C_Chaflan",
                    "C_Caja",
                    "C_Bisel",
                    "C_BrilloC",
                    "C_BrilloP",
                    "C_CantoP",
                    "C_CantoC",
                    "Largo",
                    "Ancho",
                    "Material",
                ]
            ],
            on="id_unico",
            how="left",
        )
        self.lista_corte_merged.drop_duplicates(subset="OF", keep="first", inplace=True)
        self.lista_corte_merged["C_Notch"] = 0
        self.lista_corte_merged["C_Perforaciones"] = 0
        self.lista_corte_merged.rename(columns={"PIEZA": "PartShort"}, inplace=True)
        self.lista_corte_merged.rename(columns={"Largo": "LARGO"}, inplace=True)
        self.lista_corte_merged.rename(columns={"Ancho": "ANCHO"}, inplace=True)
        self.lista_corte_merged.rename(columns={"Material": "Clase"}, inplace=True)
        return self.lista_corte_merged

    def tratamiento_datos_optimizados(self):

        self.lista_ordenes_merged = pd.merge(
            self.lista_ordenes,
            self.calendario,
            left_on="Orden",
            right_on="Orden",
            how="left",
        )
        self.lista_ordenes_merged = self.lista_ordenes_merged.drop(columns=["Orden"])
        self.zfer_exploid = pd.merge(
            self.lista_ordenes_merged, self.auxiliar_mecanizado, on="ZFER", how="inner"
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

        return self.zfer_exploid

    def agrupacion_material(self, lista_optimizada):
        self.material = set()
        self.cant_max = {
            "BAJO": 32,
            "V": 15,
            "X5": 12,
            "ALTO": 10,
            "Particion_bajo": 26,
            "Particion_x5": 24,
            "Proyecto_V": 35,
            "Proyecto_alto": 15,
            "Proyecto_alto_TQ": 17,
            "Proyecto_especial": 16,
        }
        self.completos = ["Alto", "Proyecto_alto", "Proyecto_especial"]
        self.desfases = {
            "Bajo": 5,
            "V": 3,
            "X5": 6,
            "Particion_bajo": 4,
            "Particion_x5": 5,
            "Proyecto_V": 5,
            "Proyecto_alto_TQ": 6,
        }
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

        return self.lista_agrupada

    def evaluar_optimizaciones(self):
        alertas = []

        # Evaluar ordenes por material
        condicion0 = 1
        # Evaluar relacion de piezas pequeñas y piezas grandes
        condicion1 = self.lista_agrupada[
            self.lista_agrupada["Relacion_Pequenas"] < 0.75
        ]
        for index, row in condicion1.iterrows():
            mensaje = f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una relación de piezas pequeñas menor a 0.75 ({row['Relacion_Pequenas']})"
            alertas.append(mensaje)

        # Evaluar Cantidad Cristal para corte
        condicion2 = self.lista_agrupada[
            (self.lista_agrupada["Cantidad_cristales"] < 2)
            & ((self.lista_agrupada["Cantidad_cristales"] % 1) < 0.5)
        ]
        for index, row in condicion2.iterrows():
            porcentaje = row["Cantidad_cristales"] % 1
            mensaje = f"Alerta: El material {row['Material']} de la familia {row['Tipo_Familia']} y de tipo {row['Pintura/Paquete']} tiene una cantidad de cristales menor a 2 con optimización de {porcentaje*100}%"
            alertas.append(mensaje)
            
        return alertas
