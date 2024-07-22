import pandas as pd

class Programacion_lotes:

    def __init__(self):

        file_path = 'data_loader/Histórico Lotes.xlsx'
        self.lista_corte = pd.read_excel(file_path, sheet_name='Lotes')
        file_path = 'data_loader/SF_TiemposMecanizado.xlsx'
        self.auxiliar_mecanizado = pd.read_excel(file_path)

    def tratamiento_datos(self):
        
        self.lista_corte = self.lista_corte.loc[self.lista_corte["ESTADO SAP"] == '01CORTE']
        self.lista_corte['ZFER'] = self.lista_corte['ZFER'].astype(int).astype(str)
        self.lista_corte['id_unico'] = self.lista_corte.apply(
            lambda row: str(int(row['ZFER'])) + str(row['KEY MODEL']),
            axis=1
        )
        self.auxiliar_mecanizado['id_unico'] = self.auxiliar_mecanizado['ZFER'].astype(str) + self.auxiliar_mecanizado['ClaveModelo'].astype(str)
        self.lista_corte_merged = self.lista_corte.merge(self.auxiliar_mecanizado[['id_unico', 'Operacion1', 'Perimetro', 'Area', 'C_Chaflan', 'C_Caja', 'C_Bisel', 'C_BrilloC', 'C_BrilloP', 'C_CantoP', 'C_CantoC', 'Largo', 'Ancho', 'Material']], on='id_unico', how='left')
        self.lista_corte_merged.drop_duplicates(subset='OF', keep='first', inplace=True)
        self.lista_corte_merged['C_Notch'] = 0
        self.lista_corte_merged['C_Perforaciones'] = 0
        self.lista_corte_merged.rename(columns={'PIEZA': 'PartShort'}, inplace=True)
        self.lista_corte_merged.rename(columns={'Largo' : 'LARGO'}, inplace=True)
        self.lista_corte_merged.rename(columns={'Ancho' : 'ANCHO'}, inplace=True)
        self.lista_corte_merged.rename(columns={'Material' : 'Clase'}, inplace=True)
        return self.lista_corte_merged
    
    def tiempos_mec_linea_corte(self, lista_corte_mecanizado, lista_corte_pasadas):

        for index, row in lista_corte_pasadas.iterrows():
            x = lista_corte_pasadas.iloc[index]
            tiempos = Functions.tiempo_acabado(self_functions, x)
            #buffer.iloc[index]['Tiempo']=tiempos['Tiempo']
            lista_corte_mecanizado.loc[index, 'Tiempo'] = tiempos['Tiempo']





