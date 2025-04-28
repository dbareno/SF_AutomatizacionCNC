from functions.sql_utilities import SqlUtilities
import pandas as pd
      

class AnalizadorOperacionCNC:
    def __init__(self, umbral_minutos=5):
        """
        Inicializa el analizador.

        :param dataframe: DataFrame original con columnas ['TIEMPO', 'DATO'].
        :param umbral_minutos: Tiempo máximo para considerar una espera como "normal".
        """
        query = """
                    SELECT *
                    FROM CNC_Master_23_Corriente_Mandril
                    ORDER BY TIEMPO DESC    
                """
        df = SqlUtilities.get_database_mtto(query)
        self.df_original = df.copy()
        self.umbral_normal = pd.Timedelta(minutes=umbral_minutos)
        self.ciclos = None
        self.ciclos_activados = None
        self.esperas = None
        self.promedio_normal = None
        self.std_normal = None
        self.umbral_anomalo = None
        self.ciclos_mecanizados_validos = None
        self.promedio_duracion = None
        self.std_duracion = None
        self.umbral_duracion_anomala = None
   

    def procesar_datos(self, fecha_inicio=None, fecha_fin=None):
        """Prepara los datos: ordena, marca mandril activo, detecta cambios.

        :param fecha_inicio: Fecha a partir de la cual filtrar los eventos.
        """
        self.df_original['TIEMPO'] = pd.to_datetime(self.df_original['TIEMPO'])
        if fecha_inicio:
            fecha_inicio = pd.to_datetime(fecha_inicio)
            self.df_original = self.df_original[self.df_original['TIEMPO'] >= fecha_inicio]
        if fecha_fin:
            fecha_fin = pd.to_datetime(fecha_fin)
            self.df_original = self.df_original[self.df_original['TIEMPO']<= fecha_fin]
        self.df_original = self.df_original.sort_values('TIEMPO').reset_index(drop=True)
        self.df_original['MANDRIL_ACTIVO'] = self.df_original['DATO'] != 0
        self.df_original['CAMBIO_ESTADO'] = self.df_original['MANDRIL_ACTIVO'].ne(
            self.df_original['MANDRIL_ACTIVO'].shift()
        )
        self.df_original['GRUPO'] = self.df_original['CAMBIO_ESTADO'].cumsum()

    def calcular_ciclos(self):
        """Agrupa los datos en ciclos de actividad e inactividad."""
        self.ciclos = self.df_original.groupby(['GRUPO', 'MANDRIL_ACTIVO']).agg(
            INICIO=('TIEMPO', 'first'),
            FIN=('TIEMPO', 'last'),
            DURACION=('TIEMPO', lambda x: (x.max() - x.min()))
        ).reset_index()

    def calcular_esperas(self):
        """Calcula los tiempos de espera entre ciclos activos."""
        self.ciclos_activados = self.ciclos[self.ciclos['MANDRIL_ACTIVO'] == True].reset_index(drop=True)
        self.ciclos_activados['INICIO_SIGUIENTE'] = self.ciclos_activados['INICIO'].shift(-1)
        self.ciclos_activados['TIEMPO_ESPERA'] = self.ciclos_activados['INICIO_SIGUIENTE'] - self.ciclos_activados['FIN']
        self.esperas = self.ciclos_activados.dropna(subset=['TIEMPO_ESPERA'])

    def calcular_patron_normal(self):
        """Calcula el promedio y la desviación estándar de las esperas normales."""
        esperas_normales = self.esperas[self.esperas['TIEMPO_ESPERA'] <= self.umbral_normal]
        self.promedio_normal = esperas_normales['TIEMPO_ESPERA'].mean()
        self.std_normal = esperas_normales['TIEMPO_ESPERA'].std()
        self.umbral_anomalo = self.promedio_normal + 2 * self.std_normal

    def clasificar_esperas(self):
        """Clasifica las esperas en NORMAL o ANOMALO."""
        self.esperas['CLASIFICACION'] = self.esperas['TIEMPO_ESPERA'].apply(
            lambda x: 'NORMAL' if x <= self.umbral_anomalo else 'ANOMALO'
        )

    def analizar(self, fecha_inicio=None, fecha_fin=None):
        """Ejecuta todo el flujo completo de análisis de esperas."""
        self.procesar_datos(fecha_inicio, fecha_fin)
        self.calcular_ciclos()
        self.calcular_esperas()
        self.calcular_patron_normal()
        self.clasificar_esperas()

    def analizar_duracion_mecanizados(self, fecha_inicio=None, fecha_fin=None):
        """Analiza la duración de los mecanizados para detectar anomalias."""
        if self.ciclos is None or fecha_inicio:
            self.procesar_datos(fecha_inicio, fecha_fin)
            self.calcular_ciclos()

        # Filtrar sólo mecanizados activos mayores o iguales a 2 minutos y menores o iguales a 20 minutos
        self.ciclos_mecanizados_validos = self.ciclos[
            (self.ciclos['MANDRIL_ACTIVO'] == True) & (self.ciclos['DURACION'] >= pd.Timedelta(minutes=2))
        ].reset_index(drop=True)

        self.ciclos_mecanizados_validos = self.ciclos_mecanizados_validos[
            (self.ciclos_mecanizados_validos['MANDRIL_ACTIVO'] == True) & (self.ciclos_mecanizados_validos['DURACION'] <= pd.Timedelta(minutes=20))
        ].reset_index(drop=True)

        # Calcular estadísticas
        self.promedio_duracion = self.ciclos_mecanizados_validos['DURACION'].mean()
        self.std_duracion = self.ciclos_mecanizados_validos['DURACION'].std()
        self.umbral_duracion_anomala = self.promedio_duracion + 2 * self.std_duracion

        # Clasificar cada mecanizado
        self.ciclos_mecanizados_validos['CLASIFICACION'] = self.ciclos_mecanizados_validos['DURACION'].apply(
            lambda x: 'NORMAL' if x <= self.umbral_duracion_anomala else 'ANOMALO'
        )

    def obtener_resultados_esperas(self):
        """Devuelve el dataframe de esperas con clasificación."""
        return self.esperas

    def obtener_resultados_mecanizados(self):
        """Devuelve el dataframe de mecanizados con clasificación."""
        return self.ciclos_mecanizados_validos

    def resumen(self):
        """Muestra un resumen estadístico básico de esperas."""
        print(f"Promedio espera normal: {self.promedio_normal}")
        print(f"Desviación estándar normal: {self.std_normal}")
        print(f"Umbral de anomalia en espera: {self.umbral_anomalo}")

    def resumen_mecanizados(self):
        """Muestra un resumen estadístico básico de mecanizados."""
        print(f"Promedio duración normal: {self.promedio_duracion}")
        print(f"Desviación estándar duración: {self.std_duracion}")
        print(f"Umbral de anomalia en duración: {self.umbral_duracion_anomala}")
