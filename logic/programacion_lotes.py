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
    
    
    def asignacion_laminas(lista_optimizados):
        laminas_corte = []
        lamina = []
        count_grandes = 0
        count_pequenas = 0
        count_familia = {}
        material = set()
        cant_max = {"Bajo" : 32, "V" : 15, "X5" : 12, "Alto" : 10, "Particion_bajo" : 26, "Particion_x5" : 24,
                    "Proyecto_V": 35, "Proyecto_alto" : 15, "Proyecto_alto_TQ" : 17, "Proyecto_especial" : 16}
        completos = ["Alto", "Proyecto_alto", "Proyecto_especial"]
        desfases = {"Bajo" : 5, "V" : 3, "X5" : 6, "Particion_bajo" : 4, "Particion_x5" : 5, "Proyecto_V": 5,
                    "Proyecto_alto_TQ" : 6}
        
        """      
        for _, row in lista_optimizados.iterrows():
            familia = row['Familia']
            if familia not in count_familia:
                count_familia[familia] = 0
    
            #Verificar proporciones y limites por familia
            if row['Tamano'] == 'GRANDE' and count_grandes / (count_grandes + count_pequenas) < 0.2:
                count_grandes += 1
                lamina.append(row)
                count_familia[familia] += 1
                material.add(row['Material'])
            elif row['Tamano'] == 'PEQUENA' and count_pequenas / (count_grandes + count_pequenas) < 0.8:
                count_pequenas += 1
                lamina.append(row)
                count_familia[familia] += 1
                material.add(row['Material'])
            else:
            #Verificar si el lite se puede agregar dependiendo de la restricciones de cantidad por familia y tamaño
                if count_familia[familia] < cant_max and row['Material'] in material:
                    lamina.append(row)
                    count_familia[familia] += 1
                    if row['Tamano'] == 'GRANDE':
                        count_grandes += 1
                    else:
                        count_pequenas += 1
                else:
                #Empezar una nueva lámina
                    laminas_corte.append(lamina)
                    lamina = [row]
                    count_grandes = 1 if row['Tamano'] == 'GRANDE' else 0
                    count_pequenas = 1 if row['Tamano'] == 'PEQUENA' else 0
                    count_familia = {familia: 1}
                    material = {row['Material']}
    
        laminas_corte.append(lamina)
        return laminas_corte
        """
