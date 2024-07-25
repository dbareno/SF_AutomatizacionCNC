from utilities.sql_utilities import SqlUtilities
import pandas as pd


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
