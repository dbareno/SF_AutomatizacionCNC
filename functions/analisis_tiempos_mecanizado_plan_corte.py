import os
import pandas as pd
from datetime import datetime, timedelta
from functions.log_manager import LogManager
from functions.sql_utilities import SqlUtilities
from functions.sharepoint_function import SharePointConnector
from openpyxl import load_workbook
from math import ceil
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
                        Orden IN ({orden_str})
                        AND Operacion1 = 'MECANIZADO'
                """

        self.df_mecanizados = SqlUtilities.get_database_sf(query)

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def adicion_tiempos_mecanizado(self):
        """
        Adiciona los tiempos de mecanizado al DataFrame de zfer filtradas.
        Une los datos consultados con los datos obtenidos del plan de corte y ajusta los tiempos según el tipo de operación.
        Añade tiempos corregidos según análisis por máquina sobre una funcion general:
        * Paquetes: 0.8152 * Tiempo Mecanizado + 3.4291
        * Pinturas: 1.0485 * Tiempo Mecanizado + 2.9163
        """

        # Unir los DataFrames por la columna 'ZFER'
        df_resultado = pd.merge(
            self.ordenes_filtrados, self.df_mecanizados, on="Orden", how="left"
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

        # Aplicar el ajuste de tiempo
        def ajustar_tiempo(row):
            if row["Vitrificado"] == "VITRIFICADO":
                return 1.0485 * row["Tiempo Mecanizado"] + 2.9163
            else:
                return 0.8152 * row["Tiempo Mecanizado"] + 3.4291

        df_resultado["Tiempo Ajustado"] = df_resultado.apply(ajustar_tiempo, axis=1)

        print(f"DataFrame resultante con tiempos de mecanizado:\n{df_resultado}")
        return df_resultado

    def calcular_fin_estimado(self, fecha_inicio: datetime, maquinas_disponibles: int = 3):
        """
        Calcula la hora estimada de finalización del plan de corte para pinturas y paquetes.
        :param fecha_inicio: Fecha y hora de inicio del proceso.
        :param maquinas_disponibles: Cantidad de máquinas disponibles (por defecto 3).
        """
        if not hasattr(self, "df_resultado_final"):
            raise ValueError("No se ha generado el DataFrame con tiempos ajustados. Ejecuta 'adicion_tiempos_mecanizado()' primero.")

        df = self.df_resultado_final

        pinturas = df[df["Vitrificado"] == "VITRIFICADO"]
        paquetes = df[df["Vitrificado"] == ""]

        self.tiempo_pinturas = pinturas["Tiempo Ajustado"].sum()
        self.tiempo_paquetes = paquetes["Tiempo Ajustado"].sum()

        tiempo_fin_pinturas = fecha_inicio + timedelta(minutes=self.tiempo_pinturas / maquinas_disponibles)
        tiempo_fin_paquetes = fecha_inicio + timedelta(minutes=self.tiempo_paquetes / maquinas_disponibles)

        print(f"🔵 Fin estimado pinturas: {tiempo_fin_pinturas.strftime('%Y-%m-%d %H:%M')} ({self.tiempo_pinturas/maquinas_disponibles:.2f} min)")
        print(f"🟢 Fin estimado paquetes: {tiempo_fin_paquetes.strftime('%Y-%m-%d %H:%M')} ({self.tiempo_paquetes/maquinas_disponibles:.2f} min)")


    def recomendar_maquinas(self, duracion_objetivo_minutos: int = 720, maquinas_pinturas: int = 3, maquinas_paquetes: int = 3):
        """
        Recomienda la cantidad de máquinas necesarias para cumplir el plan de corte dentro de un tiempo dado.
        :param duracion_objetivo_minutos: Tiempo máximo deseado (por defecto 12 horas = 720 minutos).
        """
        if not hasattr(self, "df_resultado_final"):
            raise ValueError("No se ha generado el DataFrame con tiempos ajustados. Ejecuta 'adicion_tiempos_mecanizado()' primero.")

        maquinas_pinturas_necesarias = ceil(self.tiempo_pinturas/duracion_objetivo_minutos)
        maquinas_paquetes_necesarias = ceil(self.tiempo_paquetes/duracion_objetivo_minutos)

        print(f"¤ Tiempo total mecanizado pinturas: {self.tiempo_pinturas/maquinas_pinturas:.2f} minutos")
        print(f"¤ Tiempo total mecanizado paquetes: {self.tiempo_paquetes/maquinas_paquetes:.2f} minutos")
        print(f"╚ Máquinas necesarias para cumplir en {duracion_objetivo_minutos} min los paquetes: {maquinas_paquetes_necesarias}")
        print(f"╚ Máquinas necesarias para cumplir en {duracion_objetivo_minutos} min las pinturas: {maquinas_pinturas_necesarias}")

    # @log_manager.log_errors(sector="WIP Plan Corte")
    def ejecutar(self, fecha_inicio: datetime = None):
        """
        Ejecuta todo el flujo del análisis:
        - Encuentra los lites activos en el plan de corte.
        - Consulta los tiempos de mecanizado asociados.
        - Añade esta información al DataFrame final.
        - Calcula y muestra los tiempos acumulados de pintura y paquetes.
        - Calcula fin estimado y recomienda máquinas según carga total.
        
        :param fecha_inicio: Fecha y hora de inicio del plan de corte. Si no se indica, se toma la actual.
        """
        self.encontrar_lites_plan_de_corte()
        self.calcular_tiempos_mecanizado()
        
        res = self.adicion_tiempos_mecanizado()
        self.df_resultado_final = res  # Guardar el DataFrame para otras funciones

        # Usar ahora si no se especificó una fecha de inicio
        if fecha_inicio is None:
            fecha_inicio = datetime.now()

        # Calcular fin estimado
        self.calcular_fin_estimado(fecha_inicio=fecha_inicio)

        # Recomendar máquinas
        self.recomendar_maquinas()
