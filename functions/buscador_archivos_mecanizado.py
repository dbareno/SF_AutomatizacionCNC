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

        #Inicialización de los DataFrames que almacenarán los archivos leídos y otros datos
        self.df_total_creados = None
        self.df_ex1 = None
        self.df_ex2 = None
        self.df_x5 = None
        self.df_x5_2_5 = None
        self.archivos_zfer = None

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def obtener_dataframes(self):
        #Lee los archivos de cada carpeta y los guarda en DataFrames.
        archivos_ex1 = os.listdir(self.carpeta_ex1)
        archivos_ex2 = os.listdir(self.carpeta_ex2)
        archivos_x5 = os.listdir(self.carpeta_x5)
        archivos_x5_2_5 = os.listdir(self.carpeta_x5_2_5)
        
        #Convierte los nombres de los archivos en DataFrames
        self.df_ex1 = pd.DataFrame(archivos_ex1, columns=["DOCUMENTO"])
        self.df_ex2 = pd.DataFrame(archivos_ex2, columns=["DOCUMENTO"])
        self.df_x5 = pd.DataFrame(archivos_x5, columns=["DOCUMENTO"])
        self.df_x5_2_5 = pd.DataFrame(archivos_x5_2_5, columns=["DOCUMENTO"])
        
        #Combina todos los DataFrames en uno solo
        self.df_total_creados = pd.concat([self.df_ex1, self.df_ex2, self.df_x5, self.df_x5_2_5])
        return self.df_total_creados

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def guardar_excel(self):
        #Guarda los DataFrames en archivos Excel separados
        self.df_ex1.to_excel("ex1.xlsx", index=False)
        self.df_ex2.to_excel("ex2.xlsx", index=False)
        self.df_x5.to_excel("x5.xlsx", index=False)
        self.df_x5_2_5.to_excel("x5_2_5.xlsx", index=False)

    @log_manager.log_errors(sector="Buscador lites en plan de corte")
    def encontrar_lites_plan_de_corte(self):
        
        #Cargar datos desde SharePoint
        df_plan_corte = SharePointConnector.obtener_excel_plan_corte(hoja="Plan de corte")
        df_lotes = SharePointConnector.obtener_excel_plan_corte(hoja="Lotes")

        #Convertir "Fecha Corte" a datetime si no lo es
        df_plan_corte["Fecha corte"] = pd.to_datetime(df_plan_corte["Fecha corte"], errors="coerce")

        #Definir rango de fechas (ayer y hoy)
        fecha_hoy = datetime.today().date()
        fecha_ayer = fecha_hoy - timedelta(days=2)

        #Filtrar órdenes de ayer y hoy
        df_filtrado = df_plan_corte[
            df_plan_corte["Fecha corte"].dt.date.isin([fecha_ayer, fecha_hoy])
        ]

        #Extraer valores únicos de "Prioridad" del filtro
        prioridades_filtradas = df_filtrado["Prioridad"].dropna().unique()

        #Filtrar df_lotes por coincidencias en la columna "PRIORIDAD"
        df_lotes_filtrado = df_lotes[df_lotes["PRIORIDAD"].isin(prioridades_filtradas)]

        #Extraer los valores de ZFER de df_lotes filtrado
        zfers_lotes = df_lotes_filtrado[["ZFER", "PRIORIDAD"]].dropna()
        zfers_lotes["ZFER"] = zfers_lotes["ZFER"].astype(int)  # Convertir a int
        self.zfers_filtrados = zfers_lotes

    @log_manager.log_errors(sector="Buscador dxf mecanizado")
    def buscador_archivos_mecanizado(self):
        """
        Esta función está encargada de utilizar la lista de zfers que se encuentran al momento de cruzar los zfers con los lotes
        """
        #Usa los registros obtenidos para buscar archivos de mecanizado en la base de datos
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
        
        #Obtiene los archivos correspondientes a los materiales desde la base de datos
        self.archivos_zfer = SqlUtilities.get_database_sap(query)
    
    @log_manager.log_errors(sector="Buscador Cantos")
    def encontrar_zfer_cantos(self):
        query = """
                SELECT DISTINCT ZFER, C_CantoC, C_cantoP
                 FROM SF_TiemposMecanizado WITH (NOLOCK)
                 WHERE Operacion1 = 'MECANIZADO'
                """
        df_zfer_cantos = SqlUtilities.get_database_sf(query)
        return df_zfer_cantos
    
    @log_manager.log_errors(sector="Buscador Planos")
    def encontrar_planos(self):
        query = """
                SELECT MATERIAL as ZFER, PLANO
                FROM ODATA_ZFER_RUTAS_JPG WITH (NOLOCK)
                """
        df_zfer_planos = SqlUtilities.get_database_sap(query)
        return df_zfer_planos

    @log_manager.log_errors(sector="Buscador lites Corte")
    def comparar_creados_y_solicitados(self):
        # Elimina la extensión ".icp" de los documentos creados
        self.df_total_creados["DOCUMENTO"] = self.df_total_creados["DOCUMENTO"].str.replace(".icp", "", regex=True)
        
        # Obtiene los datos de SF_TiemposMecanizado con la función encontrar_zfer_cantos()
        df_zfer_cantos = self.encontrar_zfer_cantos()  # DataFrame con ZFER, C_cantoC, C_cantoP

        # Obtiene los planos con la función encontrar_planos()
        df_planos = self.encontrar_planos()  # DataFrame con ZFER y PLANO (rutas de los planos)

        # Realiza la comparación entre los archivos creados y los solicitados en la base de datos
        df_comparado = self.df_total_creados.merge(self.archivos_zfer, on="DOCUMENTO", how="outer", indicator=True)
        
        # Cambio de nombres de columna para mayor facilidad de entendimiento
        df_comparado = df_comparado.rename(columns={"DOCUMENTO": "Nombre_Archivo", "Material": "ZFER"})

        # Merge para agregar C_cantoC y C_cantoP
        df_comparado = df_comparado.merge(df_zfer_cantos, on="ZFER", how="left")

        # Merge para agregar la ruta del plano
        df_comparado = df_comparado.merge(df_planos, on="ZFER", how="left")

        # Crear la columna de hipervínculo en Excel con la fórmula HYPERLINK
        df_comparado["PLANO_LINK"] = df_comparado["PLANO"].apply(
            lambda x: f'=HYPERLINK("file://\{x}", "Abrir Plano")' if pd.notna(x) else "")

        # Filtrar documentos que están en ambos conjuntos (comunes)
        documentos_comunes = df_comparado[df_comparado["_merge"] == "both"].drop(columns=["_merge", "PLANO"])
        documentos_comunes.sort_values(by="ZFER", inplace=True)

        # Filtrar documentos que solo están en los solicitados (dxf)
        solo_en_dxf = df_comparado[df_comparado["_merge"] == "right_only"].drop(columns=["_merge", "PLANO"])
        solo_en_dxf.sort_values(by="ZFER", inplace=True)

        # Rutas de salida para los archivos Excel
        archivo_salida_comunes = "con_archivo_mecanizado.xlsx"
        archivo_salida_dxf = r"C:\Users\dibareno\OneDrive - AGP GROUP\SmartFactory_plano\CNC_Archivos_mecanizado\sin_archivo_mecanizado.xlsx"

        # Guardar en Excel usando openpyxl para que Excel reconozca las fórmulas
        documentos_comunes.to_excel(archivo_salida_comunes, index=False, engine='openpyxl')
        solo_en_dxf.to_excel(archivo_salida_dxf, index=False, engine='openpyxl')

        # Función para asegurarse de que Excel interprete correctamente las fórmulas de HYPERLINK
        def aplicar_hipervinculos(archivo, df):
            wb = load_workbook(archivo)
            ws = wb.active

            # Obtener el índice de la columna PLANO_LINK
            col_num = df.columns.get_loc("PLANO_LINK") + 1

            # Reescribir las celdas en la columna de hipervínculo como fórmulas
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=col_num, max_col=col_num):
                for cell in row:
                    if cell.value and cell.value.startswith('=HYPERLINK'):  # Verificar que la celda no sea None
                        cell.value = f'{cell.value}'

            # Guardar el archivo modificado
            wb.save(archivo)

        # Aplicar hipervínculos en ambos archivos
        aplicar_hipervinculos(archivo_salida_comunes, documentos_comunes)
        aplicar_hipervinculos(archivo_salida_dxf, solo_en_dxf)

        print("Archivos nuevos creados con hipervínculos!")

        return solo_en_dxf



    def ejecutar_lectura_mecanizados(self):
        #Ejecuta el proceso completo de lectura y comparación de archivos
        self.obtener_dataframes()
        self.encontrar_lites_plan_de_corte()
        self.buscador_archivos_mecanizado()
        solo_en_dxf = self.comparar_creados_y_solicitados()
        return solo_en_dxf

