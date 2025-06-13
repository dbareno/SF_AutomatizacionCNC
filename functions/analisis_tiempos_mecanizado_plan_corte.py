import os
import pandas as pd
from datetime import datetime, timedelta
from functions.log_manager import LogManager
from functions.sql_utilities import SqlUtilities
from functions.sharepoint_function import SharePointConnector
from openpyxl import load_workbook
import warnings

# Se suprimen las advertencias para evitar mensajes innecesarios en la consola
warnings.filterwarnings("ignore")
log_manager = LogManager()  # Instancia de LogManager para registrar errores

"""
Clase encargada de gestionar el análisis de los lotes programados en el plan de corte.

Este módulo permite:
- Encontrar los lites programados según prioridad y fecha (hoy y mañana).
- Consultar los tiempos de mecanizado desde base de datos.
- Añadir esta información a un DataFrame del plan de corte.
- Calcular tiempos totales de pinturas y paquetes, útiles para estimación de carga en máquinas CNC.
"""


class WipPlanCorte:

    def __init__(self):
        """
        Inicializa los atributos que serán usados a lo largo del análisis.
        """
        self.zfers_filtrados = None
        self.df_plan_corte = None
        self.df_lotes = None

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def encontrar_lites_plan_de_corte(self):
        """
        Busca los lites programados en el plan de corte con prioridad asignada y cuya fecha sea hoy o mañana.
        Se filtran las órdenes correspondientes para posterior análisis de mecanizado.
        """
        df_plan_corte = SharePointConnector.obtener_excel_plan_corte(
            hoja="Plan de corte"
        )
        df_lotes = SharePointConnector.obtener_excel_plan_corte(hoja="Lotes")

        # Convertir a datetime la columna de fechas
        df_plan_corte["Fecha corte"] = pd.to_datetime(
            df_plan_corte["Fecha corte"], errors="coerce"
        )

        fecha_hoy = datetime.today().date()
        fecha_manana = fecha_hoy + timedelta(days=1)

        # Filtrar solo fechas de hoy y mañana
        df_filtrado = df_plan_corte[
            df_plan_corte["Fecha corte"].dt.date.isin([fecha_manana, fecha_hoy])
        ]

        print(f"fechas de corte filtradas: {fecha_manana}, {fecha_hoy}")
        print(f"lotes encontrados: {len(df_filtrado)}")
        print(
            f"fechas del plan de corte:\n{df_filtrado['Fecha corte'].dt.date.unique()}"
        )

        # Obtener prioridades únicas y buscar en el archivo de lotes
        prioridades_filtradas = df_filtrado["Prioridad"].dropna().unique()
        df_lotes_filtrado = df_lotes[df_lotes["PRIORIDAD"].isin(prioridades_filtradas)]

        ordenes_lotes = df_lotes_filtrado[["OF", "PRIORIDAD"]].dropna()
        ordenes_lotes.rename(columns={"OF": "Orden"}, inplace=True)
        ordenes_lotes["Orden"] = ordenes_lotes["Orden"].astype(int)
        self.ordenes_filtrados = ordenes_lotes

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def calcular_tiempos_mecanizado(self):
        """
        Calcula los tiempos de mecanizado para los lites encontrados en el plan de corte.
        Hace consulta a la tabla `SF_TiemposMecanizado` para recuperar información relevante.
        """
        orden_list = self.ordenes_filtrados["Orden"].unique().tolist()
        orden_str = ", ".join(f"'{x}'" for x in orden_list)

        # Consulta SQL para obtener los tiempos de mecanizado
        query = f"""SELECT
                        Orden,
                        ZFER, 
                        TiempoMecanizado,
                        Operacion1,
                        Operacion2
                    FROM 
                        SF_TiemposMecanizado
                    WHERE 
                        ZFER IN ({orden_str})
                        AND Operacion1 = 'MECANIZADO'
                """

        self.df_mecanizados = SqlUtilities.get_database_sf(query)

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def adicion_tiempos_mecanizado(self):
        """
        Adiciona los tiempos de mecanizado al DataFrame de órdenes filtradas.
        Une los datos consultados con los datos obtenidos del plan de corte.
        """

        # Unir los DataFrames por la columna 'ZFER'
        df_resultado = pd.merge(
            self.ordenes_filtrados, self.df_mecanizados, on="ZFER", how="left"
        )

        # Renombrar columnas para mayor comprensión
        df_resultado.rename(
            columns={
                "TiempoMecanizado": "Tiempo Mecanizado",
                "Operacion2": "Vitrificado",
                "Operacion1": "Mecanizado",
            },
            inplace=True,
        )

        print(f"DataFrame resultante con tiempos de mecanizado:\n{df_resultado}")
        return df_resultado

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def ejecutar(self):
        """
        Ejecuta todo el flujo del análisis:
        - Encuentra los lites activos en el plan de corte.
        - Consulta los tiempos de mecanizado asociados.
        - Añade esta información al DataFrame final.
        - Calcula y muestra los tiempos acumulados de pintura y paquetes.
        """
        self.encontrar_lites_plan_de_corte()
        self.calcular_tiempos_mecanizado()
        res = self.adicion_tiempos_mecanizado()

        # Cálculo de tiempos agrupados por tipo
        tiempo_pinturas = res[res["Vitrificado"] == "VITRIFICADO"][
            "Tiempo Mecanizado"
        ].sum()
        tiempo_paquetes = res[res["Vitrificado"] == ""]["Tiempo Mecanizado"].sum()

        print(
            f"Tiempo total de pinturas: {tiempo_pinturas/3} minutos entre las 3 cnc, cantidad total de pinturas: {len(res[res['Vitrificado'] == 'VITRIFICADO'])}"
        )
        print(
            f"Tiempo total de paquetes: {tiempo_paquetes/3} minutos entre las 3 cnc, cantidad total de paquetes: {len(res[res['Vitrificado'] == ''])}"
        )
