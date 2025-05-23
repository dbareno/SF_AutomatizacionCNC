import os
import pandas as pd
from datetime import datetime, timedelta
from functions.log_manager import LogManager
from functions.sql_utilities import SqlUtilities
from functions.sharepoint_function import SharePointConnector
from openpyxl import load_workbook
import warnings

#Se suprime cualquier advertencia en la ejecución del código
warnings.filterwarnings("ignore")
log_manager = LogManager()  # Instancia de LogManager para registrar errores


#Clase que maneja la lectura de archivos de mecanizado desde diversas carpetas en red y SQL.
class ArchivosMecanizado:

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def __init__(self):
        #Se definen las rutas a las carpetas donde se encuentran los archivos de mecanizado.
        self.carpeta_ex1 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\EXT 1"
        self.carpeta_ex2 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\EXT 2"
        self.carpeta_x5 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\PIEZAS X5"
        self.carpeta_x5_2_5 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\PIEZAS X5\PIEZAS X5 2.5"
        self.carpeta_no_cnc = r"C:\\Users\\dibareno\\OneDrive - AGP GROUP\\SmartFactory_plano\\CNC_Archivos_mecanizado\\archivos_no_cnc.xlsx"

        #Inicialización de los DataFrames que almacenarán los archivos leídos y otros datos
        self.df_total_creados = None
        self.df_ex1 = None
        self.df_ex2 = None
        self.df_x5 = None
        self.df_x5_2_5 = None
        self.archivos_zfer = None

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def obtener_dataframes(self):
        archivos_ex1 = os.listdir(self.carpeta_ex1)
        archivos_ex2 = os.listdir(self.carpeta_ex2)
        archivos_x5 = os.listdir(self.carpeta_x5)
        archivos_x5_2_5 = os.listdir(self.carpeta_x5_2_5)

        self.df_ex1 = pd.DataFrame(archivos_ex1, columns=["DOCUMENTO"])
        self.df_ex2 = pd.DataFrame(archivos_ex2, columns=["DOCUMENTO"])
        self.df_x5 = pd.DataFrame(archivos_x5, columns=["DOCUMENTO"])
        self.df_x5_2_5 = pd.DataFrame(archivos_x5_2_5, columns=["DOCUMENTO"])
        self.df_archivos_no_cnc = pd.read_excel(self.carpeta_no_cnc)

        self.df_total_creados = pd.concat([self.df_ex1, self.df_ex2, self.df_x5, self.df_x5_2_5, self.df_archivos_no_cnc])
        return self.df_total_creados

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def guardar_excel(self):
        self.df_ex1.to_excel("ex1.xlsx", index=False)
        self.df_ex2.to_excel("ex2.xlsx", index=False)
        self.df_x5.to_excel("x5.xlsx", index=False)
        self.df_x5_2_5.to_excel("x5_2_5.xlsx", index=False)

    @log_manager.log_errors(sector="Buscador lites en plan de corte")
    def encontrar_lites_plan_de_corte(self):
        df_plan_corte = SharePointConnector.obtener_excel_plan_corte(hoja="Plan de corte")
        df_lotes = SharePointConnector.obtener_excel_plan_corte(hoja="Lotes")

        df_plan_corte["Fecha corte"] = pd.to_datetime(df_plan_corte["Fecha corte"], errors="coerce")

        fecha_hoy = datetime.today().date()
        fecha_ayer = fecha_hoy - timedelta(days=2)

        df_filtrado = df_plan_corte[
            df_plan_corte["Fecha corte"].dt.date.isin([fecha_ayer, fecha_hoy])
        ]

        prioridades_filtradas = df_filtrado["Prioridad"].dropna().unique()
        df_lotes_filtrado = df_lotes[df_lotes["PRIORIDAD"].isin(prioridades_filtradas)]

        zfers_lotes = df_lotes_filtrado[["ZFER", "PRIORIDAD"]].dropna()
        zfers_lotes["ZFER"] = zfers_lotes["ZFER"].astype(int)
        self.zfers_filtrados = zfers_lotes

    @log_manager.log_errors(sector="Buscador dxf mecanizado")
    def buscador_archivos_mecanizado(self):
        zfer_list = self.zfers_filtrados["ZFER"].unique().tolist()
        zfer_str = ", ".join(f"'{x}'" for x in zfer_list)
        query = f"""SELECT DISTINCT 
                    DXF.Material, 
                    DXF.DOCUMENTO, 
                    DXF.POSICION, 
                    BOM.TEXTO1
                    FROM ODATA_ZFER_RUTAS_DXF DXF WITH(NOLOCK)
                    LEFT JOIN ODATA_ZFER_BOM BOM WITH(NOLOCK)
                        ON DXF.Material = BOM.MATERIAL 
                        AND DXF.POSICION = BOM.POSICION
                    WHERE  
                        DXF.MATERIAL IN ({zfer_str})
                        AND DXF.RUTA NOT LIKE '%Corte PC%' 
                        AND DXF.DOCUMENTO NOT LIKE '%PU%' 
                        AND DXF.DOCUMENTO NOT LIKE '%PC%' 
                        AND DXF.ALTERNATIVA = 1 
                        AND DXF.POSICION NOT LIKE '%05'
                        AND BOM.TEXTO1 LIKE 'MECANIZAR%'
                    ORDER BY DXF.Material DESC
                """
        self.archivos_zfer = SqlUtilities.get_database_sap(query)

    @log_manager.log_errors(sector="Buscador Cantos")
    def encontrar_zfer_cantos(self):
        query = """
                SELECT DISTINCT ZFER, C_CantoC, C_cantoP
                 FROM SF_TiemposMecanizado WITH (NOLOCK)
                 WHERE Operacion1 = 'MECANIZADO'
                """
        return SqlUtilities.get_database_sf(query)

    @log_manager.log_errors(sector="Buscador Planos")
    def encontrar_planos(self):
        query = """
                SELECT MATERIAL as ZFER, PLANO
                FROM ODATA_ZFER_RUTAS_JPG WITH (NOLOCK)
                """
        return SqlUtilities.get_database_sap(query)

    @log_manager.log_errors(sector="Buscador lites Corte")
    def comparar_creados_y_solicitados(self):
        self.df_total_creados["DOCUMENTO"] = self.df_total_creados["DOCUMENTO"].str.replace(".icp", "", regex=True)

        df_zfer_cantos = self.encontrar_zfer_cantos()
        df_planos = self.encontrar_planos()

        df_comparado = self.df_total_creados.merge(self.archivos_zfer, on="DOCUMENTO", how="outer", indicator=True)
        df_comparado = df_comparado.rename(columns={"DOCUMENTO": "Nombre_Archivo", "Material": "ZFER"})
        df_comparado = df_comparado.merge(df_zfer_cantos, on="ZFER", how="left")
        df_comparado = df_comparado.merge(df_planos, on="ZFER", how="left")

        df_comparado["PLANO_LINK"] = df_comparado["PLANO"].apply(
            lambda x: f'=HYPERLINK("file://\{x}", "Abrir Plano")' if pd.notna(x) else "")

        documentos_comunes = df_comparado[df_comparado["_merge"] == "both"].drop(columns=["_merge", "PLANO"])
        documentos_comunes.sort_values(by="ZFER", inplace=True)

        solo_en_dxf = df_comparado[df_comparado["_merge"] == "right_only"].drop(columns=["_merge", "PLANO"])
        solo_en_dxf.sort_values(by="ZFER", inplace=True)

        # ✅ Eliminar solo si MAQ/PER prefijado está en los programados
        # 1. Obtener todos los nombres programados sin prefijo (como AG1531100A400)
        raices_programadas = documentos_comunes["Nombre_Archivo"].str.upper().unique()

        # 2. Revisar si existe MAQ+raíz o PER+raíz en carpeta
        documentos_creados = self.df_total_creados["DOCUMENTO"].str.upper().unique()
        documentos_creados_set = set(documentos_creados)
        prefijos = ["MAQ", "PER"]

        # 3. Si para una raíz programada existe MAQX o PERX en carpeta, eliminar X de solo_en_dxf
        excluir_por_prefijado = {
            raiz for raiz in raices_programadas
            if any(f"{prefijo}{raiz}" in documentos_creados_set for prefijo in prefijos)
        }
        solo_en_dxf = solo_en_dxf[~solo_en_dxf["Nombre_Archivo"].str.upper().isin(excluir_por_prefijado)]


        solo_en_dxf = solo_en_dxf.drop_duplicates(subset=["Nombre_Archivo"])

        archivo_salida_comunes = "con_archivo_mecanizado.xlsx"
        archivo_salida_dxf = r"C:\\Users\\dibareno\\OneDrive - AGP GROUP\\SmartFactory_plano\\CNC_Archivos_mecanizado\\sin_archivo_mecanizado.xlsx"

        documentos_comunes.to_excel(archivo_salida_comunes, index=False, engine='openpyxl')
        solo_en_dxf.to_excel(archivo_salida_dxf, index=False, engine='openpyxl')

        def aplicar_hipervinculos(archivo, df):
            wb = load_workbook(archivo)
            ws = wb.active
            col_num = df.columns.get_loc("PLANO_LINK") + 1
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=col_num, max_col=col_num):
                for cell in row:
                    if cell.value and cell.value.startswith('=HYPERLINK'):
                        cell.value = f'{cell.value}'
            wb.save(archivo)

        aplicar_hipervinculos(archivo_salida_comunes, documentos_comunes)
        aplicar_hipervinculos(archivo_salida_dxf, solo_en_dxf)

        print("Archivos nuevos creados con hipervínculos!")
        return solo_en_dxf

    def ejecutar_lectura_mecanizados(self):
        self.obtener_dataframes()
        self.encontrar_lites_plan_de_corte()
        self.buscador_archivos_mecanizado()
        solo_en_dxf = self.comparar_creados_y_solicitados()
        return solo_en_dxf
