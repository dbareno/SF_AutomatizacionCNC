"""
The use of this code is exclusive for AGP Glass and cannot be sold or distributed to other companies.
Unauthorized distribution of this code is a violation of AGP intellectual property.

Author: Juan Pablo Rodriguez Garcia (jpgarcia@agpglass.com)
"""

import pandas as pd
import math
import warnings

warnings.filterwarnings("ignore")


class Functions:
    def __init__(self):
        self.df_avances = pd.read_excel("data_loader/SF_Tabla_AvancesCNC.xlsx")

    def agregar_pasadas(self, df):
        df_copy = df.copy()
        """
        Esta función agrega los tipos de acabado faltantes a partir del canto inicial, definiendo el número de pasadas:
            Chaflan -> 2 Desbaste plano, 1 Acabado Plano, 1 Chaflan P1, 1 Chaflan P2, 1 Chaflan P3
            Bisel -> 2 Desbaste plano, 1 Acabado Plano, 1 Brillo Plano  1 Bisel P1, 1 Bisel P2, 1 Bisel P3, 1 Bisel Brillo
            BrilloC -> 2 Desbaste plano, 1 acabado C, 1 Brillo
            BrilloP -> 2 Desbaste plano, 1 acabado plano, 1 Brillo
            CantoC -> 2 Desbaste plano, 1 acabado C, 1 Brillo
            CantoP -> 2 Desbaste plano, 1 acabado plano
            Caja -> 2 Desbaste plano, 1 Acabado plano, 1 Fresado, 1 Avellanado
            Notch -> 2 Desbaste plano, 1 Acabado Plano, 1 Avellanado
            Perforaciones -> 2 Desbaste plano, 1 Acabado plano, 1 Brillo, 1 Perforado, 1 Fresado, 1 Avellanado
        """
        df_copy.loc[
            (df["C_Chaflan"] == 1),
            ["Desbaste", "AcabadoPlano", "Chaflan1", "Chaflan2", "Chaflan3"],
        ] = pd.DataFrame(
            [
                {
                    "Desbaste": 2,
                    "AcabadoPlano": 1,
                    "Chaflan1": 1,
                    "Chaflan2": 1,
                    "Chaflan3": 1,
                }
            ]
            * len(df)
        )
        df_copy.loc[
            (df["C_Bisel"] == 1),
            [
                "Desbaste",
                "AcabadoPlano",
                "BrilloP",
                "BiselP1",
                "BiselP2",
                "BiselP3",
                "BiselBrillo",
            ],
        ] = pd.DataFrame(
            [
                {
                    "Desbaste": 2,
                    "AcabadoPlano": 1,
                    "BrilloP": 1,
                    "BiselP1": 1,
                    "BiselP2": 2,
                    "BiselP3": 1,
                    "BiselBrillo": 1,
                }
            ]
            * len(df)
        )
        df_copy.loc[(df["C_BrilloC"] == 1), ["Desbaste", "AcabadoC", "BrilloC"]] = (
            pd.DataFrame([{"Desbaste": 2, "AcabadoC": 1, "BrilloC": 1}] * len(df))
        )
        df_copy.loc[(df["C_BrilloP"] == 1), ["Desbaste", "AcabadoPlano", "BrilloP"]] = (
            pd.DataFrame([{"Desbaste": 2, "AcabadoPlano": 1, "BrilloP": 1}] * len(df))
        )
        df_copy.loc[(df["C_CantoC"] == 1), ["Desbaste", "AcabadoC", "BrilloC"]] = (
            pd.DataFrame([{"Desbaste": 2, "AcabadoC": 1, "BrilloC": 1}] * len(df))
        )
        df_copy.loc[(df["C_CantoP"] == 1), ["Desbaste", "AcabadoPlano"]] = pd.DataFrame(
            [{"Desbaste": 2, "AcabadoPlano": 1}] * len(df)
        )
        df_copy.loc[
            (df["C_Caja"] == 1), ["Desbaste", "AcabadoPlano", "Fresado", "Avellanado"]
        ] = pd.DataFrame(
            [{"Desbaste": 2, "AcabadoPlano": 1, "Fresado": 1, "Avellanado": 1}]
            * len(df)
        )
        df_copy.loc[
            (df["C_Notch"] == 1), ["Desbaste", "AcabadoPlano", "Avellanado"]
        ] = pd.DataFrame(
            [{"Desbaste": 2, "AcabadoPlano": 1, "Avellanado": 1}] * len(df)
        )
        df_copy.loc[
            (df["C_Perforaciones"] == 1), ["Perforado", "Fresado", "Avellanado"]
        ] = pd.DataFrame([{"Perforado": 1, "Fresado": 1, "Avellanado": 1}] * len(df))
        df_copy = df_copy.fillna(0)
        return df_copy

    # def definir_cantos(self, df_cambio):
    #     '''
    #     Esta función se encarga de definir el canto más predominante en cada vidrio para asignarselo y retornarlo
    #     como un mismo dataframe
    #     '''
    #     df = df_cambio.copy()
    #     df['Perimetro'] = (df['ANCHO']*2 + df['LARGO']*2)*(1-0.089) # Cálculo de perímetro
    #     # if df['PartShort'] == "POS":
    #     #     area_caja = 62519*math.log(df['Area'])-791776
    #     #     perimetro_caja = 2*math.e**(-12)*(area_caja)**3 - 4*math.e**(-7)*(area_caja)**2 +0.024*(area_caja)+93.805
    #     #     df['PerimetroCaja'] = perimetro_caja

    #     '''
    #     Estos diferenciales pueden venir definidos en lo que solicita el cliente, se le da todos los parámetros exceptuando
    #     el perimetro ya que puede seguir sacándose en función del área
    #     '''
    #     return df

    def tiempo_acabado(self, x):
        """
        Realiza el cálculo del tiempo a partir de las caracterísiticas en el canto
        del vidrio
        """
        avance = self.df_avances.copy()
        # avance = self.df_avances[self.df_avances['Referencia'] == x['CLASE']].copy()
        if not len(avance):
            print(f" error en {x['ZFER']} - {x['CLASE']}")
            return x
        tiempo = 0
        if x["Desbaste"]:
            tiempo += round((x["Perimetro"] / avance["DesbastePlano"]).values[0], 2) * (
                x["Desbaste"]
            )
        if x["AcabadoC"]:
            tiempo += round(x["Perimetro"] / avance["AcabadoC"].values[0], 2)
        if x["BrilloC"]:
            tiempo += round(x["Perimetro"] / avance["BrilloC"].values[0], 2)
        if x["AcabadoPlano"]:
            tiempo += round(x["Perimetro"] / avance["AcabadoPlano"].values[0], 2)
        if x["BrilloP"]:
            tiempo += round(x["Perimetro"] / avance["BrilloPlano"].values[0], 2)
        # Definición de biseles
        if x["PartShort"] in ["PBS", "POS"]:
            if x["BiselP1"]:
                tiempo += round(x["LARGO"] / avance["BiselP1"].values[0], 2)
            if x["BiselP2"]:
                tiempo += round(x["LARGO"] / avance["BiselP2"].values[0], 2)
            if x["BiselP3"]:
                tiempo += round(x["LARGO"] / avance["BiselP3"].values[0], 2)
            if x["BiselBrillo"]:
                tiempo += round(x["LARGO"] / avance["BiselBrillo"].values[0], 2)
        else:
            if x["BiselP1"]:
                tiempo += round(
                    2 * x["Perimetro"] / (3 * avance["BiselP1"]).values[0], 2
                )
            if x["BiselP2"]:
                tiempo += round(
                    2 * x["Perimetro"] / (3 * avance["BiselP2"]).values[0], 2
                )
            if x["BiselP3"]:
                tiempo += round(x["LARGO"] / avance["BiselP3"].values[0], 2)
            if x["BiselBrillo"]:
                tiempo += round(
                    2 * x["Perimetro"] / (3 * avance["BiselBrillo"]).values[0], 2
                )

        # Definición de chaflanes
        if len(x["PartShort"]):
            if x["PartShort"] == "PBS":
                if x["Chaflan1"]:
                    tiempo += round((x["LARGO"] / avance["Chaflan1"]).values[0], 2)
                if x["Chaflan2"]:
                    tiempo += round(x["LARGO"] / avance["Chaflan2"].values[0], 2)
                if x["Chaflan3"]:
                    tiempo += round(x["LARGO"] / avance["Chaflan3"].values[0], 2)
            elif x["PartShort"][0] == "L":
                if x["Chaflan1"]:
                    tiempo += round(
                        x["Perimetro"] / (3 * avance["Chaflan1"]).values[0], 2
                    )
                if x["Chaflan2"]:
                    tiempo += round(
                        x["Perimetro"] / (3 * avance["Chaflan2"]).values[0], 2
                    )
                if x["Chaflan3"]:
                    tiempo += round(x["LARGO"] / avance["Chaflan3"].values[0], 2)

        # Definición de cajas, notch y perforaciones
        if len(x["PartShort"]):
            if x["PartShort"] == "PBS":
                if x["Fresado"]:
                    tiempo += round(112 / 60, 2)
                    # tiempo += round((x['PerimetroCaja']/avance['Fresado']).values[0], 2)
                if x["Avellanado"]:
                    tiempo += round(103 / 60, 2)
                    # tiempo += round(x['PerimetroCaja']/avance['Avellanado'].values[0], 2)
                if x["Perforado"]:
                    tiempo += 1
            elif x["PartShort"][0] == "L":
                if x["Fresado"]:
                    tiempo += round(112 / 60, 2)
                    # tiempo += round((x['PerimetroCaja']/avance['Fresado']).values[0], 2)
                if x["Avellanado"]:
                    tiempo += round(103 / 60, 2)
                    # tiempo += round(x['PerimetroCaja']/avance['Avellanado'].values[0], 2)
            elif x["PartShort"] == "POS":
                if x["Fresado"]:
                    tiempo += round(112 / 60, 2)
                    # tiempo += round((x['Espesor']/avance['Fresado']).values[0], 2)
                if x["Avellanado"]:
                    tiempo += round(103 / 60, 2)
                    # tiempo += round(x['PerimetroCaja']/avance['Avellanado'].values[0], 2)
        x["Tiempo"] = (
            tiempo + 3
        )  # Corrección para el montaje de las herramientas y la pieza
        return x
