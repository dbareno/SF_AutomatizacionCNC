from functions.sql_utilities import SqlUtilities
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import os
import matplotlib.dates as mdates

class GraficadorActividadTurno:

    def __init__(self):
        self.carpeta_diagramas = r'C:\Users\dibareno\AGP GROUP\GRP - SGlass Smart Factory - COLOMBIA - Documentos\General\Reporte actividades\CNC'
        if not os.path.exists(self.carpeta_diagramas):
            os.makedirs(self.carpeta_diagramas)

        self.sql = SqlUtilities()

        # --- Queries base (deben devolver TIEMPO, DATO) ---
        self.fuentes_sql = [
            {"name": "Bottero",      "base_query": "SELECT TIEMPO, DATO FROM CNC_BOTTERO_Corriente_Mandril"},
            {"name": "MASTER_23",    "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_23_Corriente_Mandril"},
            {"name": "Master 35",    "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_35_Corriente_Mandril"},
            {"name": "Master 33_5A", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5A_Corriente_Mandril"},
            {"name": "Master 33_5B", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5B_Corriente_Mandril"},
            {"name": "Master 33_5C", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5C_Corriente_Mandril"},
        ]

    def obtener_timestamp_turno_actual(self):
        ahora = datetime.now()
        dia_semana = ahora.weekday()

        if dia_semana == 0 and ahora.hour >= 21:
            inicio_turno = ahora.replace(hour=21, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=8)
        elif dia_semana in [1, 2, 3, 4, 5] and ahora.hour >= 20:
            inicio_turno = ahora.replace(hour=20, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=9)
        elif dia_semana == 0 and ahora >= ahora.replace(hour=5) and ahora < ahora.replace(hour=13):
            inicio_turno = ahora.replace(hour=5, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=8)
        elif dia_semana in [1, 2, 3, 4] and ahora >= ahora.replace(hour=5) and ahora < ahora.replace(hour=12, minute=30):
            inicio_turno = ahora.replace(hour=5, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=7.5)
        elif dia_semana == 5 and ahora >= ahora.replace(hour=5) and ahora < ahora.replace(hour=11):
            inicio_turno = ahora.replace(hour=5, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=6)
        elif dia_semana == 0 and ahora >= ahora.replace(hour=13) and ahora < ahora.replace(hour=21):
            inicio_turno = ahora.replace(hour=13, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=8)
        elif dia_semana in [1, 2, 3, 4] and ahora >= ahora.replace(hour=12, minute=30) and ahora < ahora.replace(hour=20):
            inicio_turno = ahora.replace(hour=12, minute=30, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=7.5)
        elif dia_semana == 5 and ahora >= ahora.replace(hour=11) and ahora < ahora.replace(hour=17):
            inicio_turno = ahora.replace(hour=11, minute=0, second=0, microsecond=0)
            fin_turno = inicio_turno + timedelta(hours=6)
        elif ahora.hour < 5:
            ayer = ahora - timedelta(days=1)
            if ayer.weekday() in [1, 2, 3, 4, 5]:
                inicio_turno = ayer.replace(hour=20, minute=0, second=0, microsecond=0)
                fin_turno = inicio_turno + timedelta(hours=9)
            elif ayer.weekday() == 0:
                inicio_turno = ayer.replace(hour=21, minute=0, second=0, microsecond=0)
                fin_turno = inicio_turno + timedelta(hours=8)
            else:
                return None, None
        else:
            return None, None

        print(f"[INFO] Turno actual: {inicio_turno} a {fin_turno}")
        return inicio_turno, fin_turno

    def _build_query_with_range(self, base_query, inicio_turno, fin_turno):
        ini = inicio_turno.strftime("%Y-%m-%d %H:%M:%S")
        fin = fin_turno.strftime("%Y-%m-%d %H:%M:%S")
        return f"""
            WITH src AS ({base_query})
            SELECT TIEMPO, DATO
            FROM src
            WHERE TIEMPO >= '{ini}' AND TIEMPO <= '{fin}';
        """

    def obtener_serie_binaria(self, inicio_turno, fin_turno, fuente_cfg):
        query = self._build_query_with_range(fuente_cfg["base_query"], inicio_turno, fin_turno)
        df = SqlUtilities.get_database_mtto(query)
        if df is None or df.empty:
            print(f"[INFO] {fuente_cfg['name']}: sin datos.")
            timeline = pd.date_range(start=inicio_turno, end=fin_turno, freq='1min')
            return pd.Series(0, index=timeline)

        df['TIEMPO'] = pd.to_datetime(df['TIEMPO'])
        df['DATO'] = pd.to_numeric(df['DATO'], errors='coerce').fillna(0)
        df = df[(df['TIEMPO'] >= inicio_turno) & (df['TIEMPO'] <= fin_turno)]
        df['minuto'] = df['TIEMPO'].dt.floor('min')
        por_minuto = df.groupby('minuto')['DATO'].max()
        timeline = pd.date_range(start=inicio_turno, end=fin_turno, freq='1min')
        por_minuto = por_minuto.reindex(timeline, fill_value=0)
        
        # Actividad: cualquier valor > 0
        return (por_minuto > 0).astype(int)
    
    def serie_a_intervalos(self, serie):
        """
        Convierte una serie binaria (0/1 por minuto) en intervalos de actividad.
        """
        serie = serie.copy()

        # Detectar cambios de estado (0→1 o 1→0)
        cambios = serie.shift(1) != serie
        grupos = cambios.cumsum()

        # Agrupar por cada tramo
        df = pd.DataFrame({
            "Fecha_inicio": serie.groupby(grupos).apply(lambda x: x.index[0]),
            "Fecha_fin": serie.groupby(grupos).apply(lambda x: x.index[-1]),
            "actividad": serie.groupby(grupos).first()
        }).reset_index(drop=True)

        # Calcular duración en minutos
        df["Duracion_minutos"] = (df["Fecha_fin"] - df["Fecha_inicio"]).dt.total_seconds() / 60
        return df[["Fecha_inicio", "Fecha_fin", "Duracion_minutos", "actividad"]]




    def graficar_serie_binaria(self, serie, nombre_fuente):
        archivo_imagen = os.path.join(self.carpeta_diagramas, f"{nombre_fuente}.png")
        plt.figure(figsize=(10, 5))

        # Gráfica principal (azul por defecto)
        plt.step(serie.index, serie.values, where='post', label="Actividad")

        # Calcular intervalos
        intervalos = self.serie_a_intervalos(serie)

        # Pintar en rojo los intervalos largos de inactividad
        for _, row in intervalos.iterrows():
            if row["actividad"] == 0 and row["Duracion_minutos"] > 4:
                plt.axvspan(row["Fecha_inicio"], row["Fecha_fin"], 
                            color="red", alpha=0.3)

                # Texto en el centro del área sombreada
                x_centro = row["Fecha_inicio"] + (row["Fecha_fin"] - row["Fecha_inicio"]) / 2
                plt.text(x_centro, 0.5,        # posición (tiempo, altura en el gráfico)
                        f"{int(row['Duracion_minutos'])} min", 
                        ha="center", va="center", fontsize=8, color="black",
                        rotation=90,   # 🔹 gira el texto 90 grados
                        bbox=dict(facecolor="white", alpha=0.7, edgecolor="none"))


        plt.title(f"Actividad – {nombre_fuente}")
        plt.xlabel("Hora")
        plt.ylabel("Activididad")
        plt.ylim(-0.1, 1.1)
        plt.grid(True)
        # --- Formato del eje X ---
        ax = plt.gca()
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m %H:%M"))
        ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=20))
        plt.xticks(rotation=90)  # opcional, para que no se encimen
        plt.tight_layout()

        # Mostrar en pantalla
        #plt.show()
        # Guardar si quieres
        plt.savefig(archivo_imagen)
        plt.close()


    def ejecutar(self):
        inicio, fin = self.obtener_timestamp_turno_actual()
        if not inicio or not fin:
            return
        for fuente in self.fuentes_sql:
            serie = self.obtener_serie_binaria(inicio, fin, fuente)
            self.graficar_serie_binaria(serie, fuente["name"])
            serie = self.obtener_serie_binaria(inicio, fin, fuente)
            tabla = self.serie_a_intervalos(serie)
            #print(f"\nTabla de intervalos – {fuente['name']}:")
            #print(tabla.head(10))   # 🔹 muestra los primeros 10 intervalos

