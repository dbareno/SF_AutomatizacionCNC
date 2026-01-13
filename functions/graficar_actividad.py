from functions.sql_utilities import SqlUtilities
from functions.alerta_whatsapp import BotWhatsapp
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import os
import matplotlib.dates as mdates

class GraficadorActividadTurno:

    def __init__(self):
        self.carpeta_diagramas = r'C:\Users\smartapps\OneDrive - AGP GROUP\GRP - SGlass Smart Factory - COLOMBIA - General\Reporte actividades\CNC'
        if not os.path.exists(self.carpeta_diagramas):
            os.makedirs(self.carpeta_diagramas)

        self.sql = SqlUtilities()

        # --- Queries base (deben devolver TIEMPO, DATO) ---
        self.fuentes_sql = [
            {"name": "Bottero",      "base_query": "SELECT TIEMPO, DATO FROM CNC_BOTTERO_Corriente_Mandril"},
            {"name": "Master 23",    "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_23_Corriente_Mandril"},
            {"name": "Master 35",    "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_35_Corriente_Mandril"},
            {"name": "Master 33_5A", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5A_Corriente_Mandril"},
            {"name": "Master 33_5B", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5B_Corriente_Mandril"},
            {"name": "Master 33_5C", "base_query": "SELECT TIEMPO, DATO FROM CNC_Master_33_5C_Corriente_Mandril"},
        ]

    def obtener_timestamp_turno_actual(self):
        ahora = datetime.now()#- timedelta(hours=12)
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
        return inicio_turno, fin_turno,ahora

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
        if fuente_cfg['name'] == "Master 33_5C":
            return (por_minuto > 0.5).astype(int)
        else:
            return (por_minuto > 0).astype(int)
    
    def serie_a_intervalos(self, serie, fuente):
        """
        Convierte una serie binaria (0/1 por minuto) en intervalos de actividad.
        """
        serie = serie.copy()

        # Detectar cambios de estado (0→1 o 1→0)
        cambios = serie.shift(1) != serie
        grupos = cambios.cumsum()

        # Agrupar por cada tramo
        fechas_inicio = serie.groupby(grupos).apply(lambda x: x.index[0]).tolist()
        fechas_fin = serie.groupby(grupos).apply(lambda x: x.index[-1]).tolist()
        actividades = serie.groupby(grupos).first().tolist()
        maquinas = [fuente] * len(fechas_inicio)  # mismo valor repetido

        # Construir DataFrame limpio
        df = pd.DataFrame({
            "Fecha_inicio": fechas_inicio,
            "Fecha_fin": fechas_fin,
            "actividad": actividades,
            "Maquina": maquinas
        })

        # Calcular duración en minutos
        df["Duracion_minutos"] = ((df["Fecha_fin"] - df["Fecha_inicio"]).dt.total_seconds() / 60).astype(int)


        return df[["Fecha_inicio", "Fecha_fin", "Duracion_minutos", "actividad", "Maquina"]]





    def graficar_serie_binaria(self, serie, nombre_fuente):
        archivo_imagen = os.path.join(self.carpeta_diagramas, f"{nombre_fuente}.png")
        plt.figure(figsize=(10, 5))

        # Gráfica principal (azul por defecto)
        plt.step(serie.index, serie.values, where='post', label="Actividad")

        # Calcular intervalos
        intervalos = self.serie_a_intervalos(serie,nombre_fuente)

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

    def subir_inactividad(self,adicionar_inactividades,actualizar_inactividad, fuente):
        if not adicionar_inactividades.empty:
            values = []

            for _, row in adicionar_inactividades.iterrows():
                values.append(
                    f"('{row['Fecha_inicio']}', '{row['Fecha_fin']}', {row['Duracion_minutos']}, '{row['Maquina']}')"
                )

            query_insertar = f"""
            INSERT INTO [dbo].[SF_InactividadCNC] (Fecha, Fecha_fin, Minutos, CNC)
            VALUES {",".join(values)};
            """

            #print(query)
            SqlUtilities.insert_database_sf(query_insertar)
        
        if not actualizar_inactividad.empty:

            for _, row in actualizar_inactividad.iterrows():
                query_actualizar = f"""
                UPDATE [dbo].[SF_InactividadCNC]
                SET Fecha_fin = '{row['Fecha_fin_nuevo']}',
                    Minutos   = {row['Duracion_minutos_nuevo']}
                WHERE CNC   = '{row['Maquina']}'
                AND Fecha = '{row['Fecha_inicio']}';
                """
                #print(query_actualizar)
            
            SqlUtilities.insert_database_sf(query_actualizar)

    
    def extraer_inactividades(self, fuente_name, inicio):
        query=f"""
        SELECT Fecha AS Fecha_inicio,
            Fecha_fin,
            Minutos AS Duracion_minutos,
            CNC AS Maquina
        FROM [dbo].[SF_InactividadCNC]
        WHERE Fecha >= '{inicio}' AND CNC = '{fuente_name}'
        """

        inactividades_registradas=SqlUtilities.get_database_sf(query)
        return inactividades_registradas
    
    def filtrar_inactividades(self,inactividades, inactividades_registradas):
        # Normalizar tipos antes de mergear
        inactividades = inactividades.copy()
        inactividades_registradas = inactividades_registradas.copy()

        inactividades["Fecha_inicio"] = pd.to_datetime(inactividades["Fecha_inicio"])
        inactividades_registradas["Fecha_inicio"] = pd.to_datetime(inactividades_registradas["Fecha_inicio"])
        # --- 1. Diferencias en Fecha_inicio (nuevos registros) ---
        adicionar_inactividades = inactividades[
            ~inactividades["Fecha_inicio"].isin(inactividades_registradas["Fecha_inicio"])
        ].copy()

        # --- 2. Coinciden en Fecha_inicio pero difieren en Fecha_fin o Duracion_minutos ---
        comparacion = inactividades.merge(
            inactividades_registradas,
            on=["Fecha_inicio", "Maquina"],  # Clave principal de comparación
            how="inner",
            suffixes=("_nuevo", "_registrado")
        )

        actualizar_inactividad = comparacion[
            (comparacion["Fecha_fin_nuevo"] != comparacion["Fecha_fin_registrado"]) |
            (comparacion["Duracion_minutos_nuevo"] != comparacion["Duracion_minutos_registrado"])
        ].copy()

        return adicionar_inactividades, actualizar_inactividad

    def enviar_whatsapp(self,mensaje):
        bot = BotWhatsapp(grupo="Entregas de turno BP")
        bot.enviar_mensaje(mensaje)
    def inicio_turno(self, inactividades, inicio):
        fin = inicio + pd.Timedelta(hours=1)

        # Filtrar entre inicio e inicio+1h
        filtro = inactividades[
            (inactividades["Fecha_inicio"] >= inicio) &
            (inactividades["Fecha_inicio"] <= fin)
        ]

        # Tomar la primera fila
        primera_inactividad = filtro.head(1)

        return primera_inactividad[["Fecha_inicio", "Duracion_minutos", "Maquina"]]
    def ejecutar_puesta_punto(self):
        self.ejecutar(True,False)
    def texto_alerta_puesta_punto(self, Alerta_puesta_punto,inicio):
        header = "⚠️ ALERTA LAS SIGUIENTES MAQUINAS *SUPERARON EL LIMITE* DE TIEMPO DE PUESTA A PUNTO (10 min) \n\n"

        # Construir cuerpo línea por línea
        lineas = []
        for _, row in Alerta_puesta_punto.iterrows():
            lineas.append(
                f"*{row['Maquina']}*: {row['Duracion_minutos']} min"
            )

        cuerpo = "\n".join(lineas)
        subtitle = f"Comienzo de turno {inicio.strftime('%Y-%m-%d %H:%M:%S')}"
        mensaje = header + subtitle + "\n\n" + cuerpo
        return mensaje,cuerpo
    def extraer_inactividades_turno(self,inicio,fin):
        fin=fin- timedelta(hours=0.5)
        query=f"""
                SELECT 
                    Fecha, Fecha_fin, Minutos, CNC,Operario, Razon, Descripcion
                FROM 
                    [SmartFactory].[dbo].[SF_InactividadCNC]
                WHERE 
                    FECHA_FIN BETWEEN '{inicio}' AND '{fin}' and Fecha_fin is not NULL
                order by 
                    FECHA_FIN desc
 
                 """
        datos_inactividades_turno=SqlUtilities.get_database_sf(query)
        # Total por CNC
        total = datos_inactividades_turno.groupby("CNC").size().rename("inactividades_registradas")

        # Cerradas por CNC (operario y razón no nulos)
        cerradas = datos_inactividades_turno[
            datos_inactividades_turno["Operario"].notna() & datos_inactividades_turno["Razon"].notna()
        ].groupby("CNC").size().rename("inactividades_cerradas")

        # Unir ambas tablas
        resumen = pd.concat([total, cerradas], axis=1).fillna(0)

        # Calcular % cumplimiento
        resumen["cumplimiento"] = (resumen["inactividades_cerradas"] / resumen["inactividades_registradas"] * 100).round(1).astype(str) + "%"

        return resumen
    def Alerta_fin_turno(self,cuerpo_puesta_punto, inicio, fin):
        cierre_inactividades=self.extraer_inactividades_turno(inicio,fin)
        #print(cierre_inactividades)
        mensajes = []

        for cnc, row in cierre_inactividades.iterrows():
            reg = int(row["inactividades_registradas"])
            cerr = int(row["inactividades_cerradas"])
            cumplimiento = str(row["cumplimiento"]).replace(".0", "")  # limpiar 25.0% → 25%
            
            if cumplimiento == "100%":
                mensajes.append(f"*{cnc}* registro de inactividades *100%*")
            else:
                faltan = reg - cerr
                mensajes.append(f"*{cnc}* cierre en un *{cumplimiento}* faltan {faltan} de {reg} inactividades registradas")

        resultado = "\n".join(mensajes)
        #print(resultado)

        header = "⚠️ RESULTADOS INACTIVIDADES CNC \n\n"

       
        subtitle = f"Comienzo de turno {inicio.strftime('%Y-%m-%d %H:%M:%S')}"
        mensaje = (
            header 
            + subtitle 
            + "\n\n" 
            + "*Puesta a punto* \n" 
            + cuerpo_puesta_punto 
            + "\n\n*Cierre de inactividades* \n" 
            + resultado
        )
        self.enviar_whatsapp(mensaje)

    def ejecutar(self,comienzo_turno,fin_turno):
        inicio, fin,ahora = self.obtener_timestamp_turno_actual()
        if not inicio or not fin or not ahora:
            return
        resultados = []  # lista para acumular resultados
        for fuente in self.fuentes_sql:
            serie = self.obtener_serie_binaria(inicio, ahora, fuente)
            self.graficar_serie_binaria(serie, fuente["name"])
            tabla = self.serie_a_intervalos(serie, fuente["name"])
            inactividades = tabla[(tabla["actividad"] == 0) & (tabla["Duracion_minutos"] >= 5)]

            inactividades_registradas=self.extraer_inactividades(fuente["name"], inicio)
            adicionar_inactividades, actualizar_inactividad=self.filtrar_inactividades(inactividades, inactividades_registradas)
            self.subir_inactividad(adicionar_inactividades,actualizar_inactividad, fuente["name"])
            # Obtener primera inactividad del turno
            primera = self.inicio_turno(inactividades, inicio)
            if not primera.empty:
                resultados.append(primera)
            
        
        if resultados:
            tabla_final = pd.concat(resultados, ignore_index=True)
            #print("\nTabla acumulada de inicio de turno:")
            #print(tabla_final)
            # 🔹 Filtrar solo las filas con Duracion_minutos > 10
            Alerta_puesta_punto = tabla_final[tabla_final["Duracion_minutos"] > 10]
            
            if not Alerta_puesta_punto.empty:
                mensaje,cuerpo_puesta_punto=self.texto_alerta_puesta_punto(Alerta_puesta_punto,inicio)

                if comienzo_turno:
                    self.enviar_whatsapp(mensaje)
                if fin_turno:
                    self.Alerta_fin_turno(cuerpo_puesta_punto,inicio,fin)
                    

        

