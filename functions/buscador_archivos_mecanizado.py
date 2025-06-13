import os
import pandas as pd
from datetime import datetime, timedelta
from functions.log_manager import LogManager
from functions.sql_utilities import SqlUtilities
from functions.sharepoint_function import SharePointConnector
from openpyxl import load_workbook
import warnings

# Se suprimen advertencias para evitar ruido en consola
warnings.filterwarnings("ignore")
log_manager = LogManager()  # Gestor de logs para errores

"""
Clase que maneja la lectura, comparación y validación de archivos de mecanizado.

- Lee los archivos disponibles en carpetas de red.
- Consulta los lites programados desde SharePoint y SAP.
- Valida qué archivos han sido generados o están pendientes.
- Crea reportes en Excel incluyendo hipervínculos a los planos.
"""


class ArchivosMecanizado:

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def __init__(self):
        """
        Inicializa las rutas de carpetas donde están los archivos DXF generados para CNC,
        y define atributos para almacenar DataFrames temporales.
        """
        # Rutas a carpetas compartidas
        self.carpeta_ex1 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\EXT 1"
        self.carpeta_ex2 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\EXT 2"
        self.carpeta_x5 = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\PIEZAS X5"
        self.carpeta_x5_2_5 = (
            r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\PIEZAS X5\PIEZAS X5 2.5"
        )
        self.carpeta_no_cnc = r"C:\\Users\\dibareno\\OneDrive - AGP GROUP\\SmartFactory_plano\\CNC_Archivos_mecanizado\\archivos_no_cnc.xlsx"

        # Inicialización de atributos tipo DataFrame
        self.df_total_creados = None
        self.df_ex1 = None
        self.df_ex2 = None
        self.df_x5 = None
        self.df_x5_2_5 = None
        self.archivos_zfer = None

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def obtener_dataframes(self):
        """
        Lee los nombres de archivos DXF en las carpetas compartidas y archivos no CNC.
        Retorna un único DataFrame concatenado con todos los nombres de archivos.
        """
        archivos_ex1 = os.listdir(self.carpeta_ex1)
        archivos_ex2 = os.listdir(self.carpeta_ex2)
        archivos_x5 = os.listdir(self.carpeta_x5)
        archivos_x5_2_5 = os.listdir(self.carpeta_x5_2_5)

        # Crear DataFrames individuales
        self.df_ex1 = pd.DataFrame(archivos_ex1, columns=["DOCUMENTO"])
        self.df_ex2 = pd.DataFrame(archivos_ex2, columns=["DOCUMENTO"])
        self.df_x5 = pd.DataFrame(archivos_x5, columns=["DOCUMENTO"])
        self.df_x5_2_5 = pd.DataFrame(archivos_x5_2_5, columns=["DOCUMENTO"])
        self.df_archivos_no_cnc = pd.read_excel(self.carpeta_no_cnc)

        # Concatenar todos
        self.df_total_creados = pd.concat(
            [
                self.df_ex1,
                self.df_ex2,
                self.df_x5,
                self.df_x5_2_5,
                self.df_archivos_no_cnc,
            ]
        )

        return self.df_total_creados

    @log_manager.log_errors(sector="Lectura Archivos Mecanizado")
    def guardar_excel(self):
        """
        Guarda los archivos listados en Excel para análisis posterior o debugging.
        """
        self.df_ex1.to_excel("ex1.xlsx", index=False)
        self.df_ex2.to_excel("ex2.xlsx", index=False)
        self.df_x5.to_excel("x5.xlsx", index=False)
        self.df_x5_2_5.to_excel("x5_2_5.xlsx", index=False)

    @log_manager.log_errors(sector="Buscador lites en plan de corte")
    def encontrar_lites_plan_de_corte(self):
        """
        Consulta en SharePoint los lites con prioridad para hoy y días recientes (hasta 2 días atrás),
        luego filtra los ZFERs relevantes según la prioridad encontrada.
        """
        df_plan_corte = SharePointConnector.obtener_excel_plan_corte(
            hoja="Plan de corte"
        )
        df_lotes = SharePointConnector.obtener_excel_plan_corte(hoja="Lotes")

        df_plan_corte["Fecha corte"] = pd.to_datetime(
            df_plan_corte["Fecha corte"], errors="coerce"
        )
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
        """
        Consulta en SAP los archivos DXF que se deben generar (de tipo MECANIZADO),
        excluyendo rutas de corte PC y otros formatos no deseados.
        """
        zfer_list = self.zfers_filtrados["ZFER"].unique().tolist()
        zfer_str = ", ".join(f"'{x}'" for x in zfer_list)

        query = f"""
            SELECT DISTINCT 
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
        """Consulta en SQL Server los tipos de canto (C_CantoC, C_cantoP) por ZFER."""
        query = """
            SELECT DISTINCT ZFER, C_CantoC, C_cantoP
            FROM SF_TiemposMecanizado WITH (NOLOCK)
            WHERE Operacion1 = 'MECANIZADO'
        """
        return SqlUtilities.get_database_sf(query)

    @log_manager.log_errors(sector="Buscador Planos")
    def encontrar_planos(self):
        """Consulta en SAP los planos asociados a cada ZFER."""
        query = """
            SELECT MATERIAL as ZFER, PLANO
            FROM ODATA_ZFER_RUTAS_JPG WITH (NOLOCK)
        """
        return SqlUtilities.get_database_sap(query)

    @log_manager.log_errors(sector="Buscador lites Corte")
    def comparar_creados_y_solicitados(self):
        """
        Compara los archivos DXF solicitados vs los que ya han sido generados.
        - Detecta diferencias.
        - Elimina duplicados por prefijos como MAQ y PER.
        - Agrega hipervínculos a los planos en el Excel generado.
        """
        # Normalizar nombres
        self.df_total_creados["DOCUMENTO"] = self.df_total_creados[
            "DOCUMENTO"
        ].str.replace(".icp", "", regex=True)

        # Consultas auxiliares
        df_zfer_cantos = self.encontrar_zfer_cantos()
        df_planos = self.encontrar_planos()

        # Unión de datos
        df_comparado = self.df_total_creados.merge(
            self.archivos_zfer, on="DOCUMENTO", how="outer", indicator=True
        )
        df_comparado.rename(
            columns={"DOCUMENTO": "Nombre_Archivo", "Material": "ZFER"}, inplace=True
        )
        df_comparado = df_comparado.merge(df_zfer_cantos, on="ZFER", how="left")
        df_comparado = df_comparado.merge(df_planos, on="ZFER", how="left")

        # Hipervínculo a plano
        df_comparado["PLANO_LINK"] = df_comparado["PLANO"].apply(
            lambda x: f'=HYPERLINK("file://\{x}", "Abrir Plano")' if pd.notna(x) else ""
        )

        # Archivos encontrados vs faltantes
        documentos_comunes = df_comparado[df_comparado["_merge"] == "both"].drop(
            columns=["_merge", "PLANO"]
        )
        documentos_comunes.sort_values(by="ZFER", inplace=True)

        solo_en_dxf = df_comparado[df_comparado["_merge"] == "right_only"].drop(
            columns=["_merge", "PLANO"]
        )
        solo_en_dxf.sort_values(by="ZFER", inplace=True)

        # Eliminar duplicados prefijados (MAQ, PER)
        raices_programadas = documentos_comunes["Nombre_Archivo"].str.upper().unique()
        documentos_creados = self.df_total_creados["DOCUMENTO"].str.upper().unique()
        documentos_creados_set = set(documentos_creados)
        prefijos = ["MAQ", "PER"]

        excluir_por_prefijado = {
            raiz
            for raiz in raices_programadas
            if any(f"{prefijo}{raiz}" in documentos_creados_set for prefijo in prefijos)
        }
        solo_en_dxf = solo_en_dxf[
            ~solo_en_dxf["Nombre_Archivo"].str.upper().isin(excluir_por_prefijado)
        ]
        solo_en_dxf = solo_en_dxf.drop_duplicates(subset=["Nombre_Archivo"])

        # Guardar archivos
        archivo_salida_comunes = "con_archivo_mecanizado.xlsx"
        archivo_salida_dxf = r"C:\\Users\\dibareno\\OneDrive - AGP GROUP\\SmartFactory_plano\\CNC_Archivos_mecanizado\\sin_archivo_mecanizado.xlsx"

        documentos_comunes.to_excel(
            archivo_salida_comunes, index=False, engine="openpyxl"
        )
        solo_en_dxf.to_excel(archivo_salida_dxf, index=False, engine="openpyxl")

        # Aplicar hipervínculos reales en Excel
        def aplicar_hipervinculos(archivo, df):
            wb = load_workbook(archivo)
            ws = wb.active
            col_num = df.columns.get_loc("PLANO_LINK") + 1
            for row in ws.iter_rows(
                min_row=2, max_row=ws.max_row, min_col=col_num, max_col=col_num
            ):
                for cell in row:
                    if cell.value and cell.value.startswith("=HYPERLINK"):
                        cell.value = f"{cell.value}"
            wb.save(archivo)

        aplicar_hipervinculos(archivo_salida_comunes, documentos_comunes)
        aplicar_hipervinculos(archivo_salida_dxf, solo_en_dxf)

        print("Archivos nuevos creados con hipervínculos!")
        return solo_en_dxf

    def ejecutar_lectura_mecanizados(self):
        """
        Ejecuta la secuencia completa para identificar archivos solicitados vs generados.
        """
        self.obtener_dataframes()
        self.encontrar_lites_plan_de_corte()
        self.buscador_archivos_mecanizado()
        solo_en_dxf = self.comparar_creados_y_solicitados()
        return solo_en_dxf
