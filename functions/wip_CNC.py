from functions.sql_utilities import SqlUtilities
from functions.mongo_connector import MongoConnector
from functions.log_manager import LogManager
import pandas as pd
import datetime
import warnings

"""
Clase encargada de auditar el WIP (Work in Progress) de piezas programadas para mecanizado tipo pintura o paquete
con el fin de generar alertas si el tiempo estimado de mecanizado acumulado es inferior a un umbral mínimo
(preferiblemente 1 hora). Las alertas se cargan tanto en MongoDB como en SQL Server.
"""

warnings.filterwarnings("ignore")
log_manager = LogManager()  # Instancia de LogManager para registrar errores


class AuditorWipCnc:

    def __init__(self):
        """
        Inicializa las consultas SQL para obtener las órdenes programadas y su clasificación
        por tipo de operación (pintura o paquete).
        """
        self.query_cal = """
            SELECT Orden, KeyModel, NivelAGP, Complejidad
            FROM TCAL_CALENDARIO_COLOMBIA_DIRECT
            WHERE Puestodetrabajo = '01CORTE'
                AND PlanCurve = 'CURVE'
                AND TIPO_NOTIFI = 'APROBADO'
        """

        self.query_tipo_pieza = """
            SELECT Orden, ClaveModelo, Operacion2 AS Pintura, TiempoMecanizado
            FROM SF_TiemposMecanizado
            WHERE Operacion1 <> ''
        """

    def wip_general(self):
        """
        Ejecuta la unión entre las órdenes programadas y su tiempo de mecanizado.
        Calcula el tiempo total de todas las órdenes pendientes.
        """
        self.wip = SqlUtilities.get_database_cal(self.query_cal)
        self.pint_paq = SqlUtilities.get_database_sf(self.query_tipo_pieza)

        self.wip_merge = self.wip.merge(
            self.pint_paq,
            left_on=["Orden", "KeyModel"],
            right_on=["Orden", "ClaveModelo"],
            how="left",
        )
        self.wip_merge = self.wip_merge.dropna(subset=["TiempoMecanizado"])
        self.total_mecanizados = self.wip_merge["TiempoMecanizado"].sum()

        print(f"Cantidad total en WIP: {len(self.wip_merge)}")
        print(f"Suma total mecanizados: {self.total_mecanizados}")

    def wip_pinturas(self):
        """
        Filtra y calcula el WIP exclusivo de piezas con operación de tipo 'VITRIFICADO'.
        """
        self.wip_pinturas = self.wip_merge[
            self.wip_merge["Pintura"].str.contains("VITRIFICADO", na=False)
        ]
        self.total_tiempo_pinturas = self.wip_pinturas["TiempoMecanizado"].sum()

        print("WIP Pinturas")
        print(self.wip_pinturas)
        print(f"Cantidad: {len(self.wip_pinturas)}")
        print(f"Tiempo total: {self.total_tiempo_pinturas}")

    def wip_paquetes(self):
        """
        Filtra y calcula el WIP exclusivo de piezas sin información de operación (=> paquetes).
        """
        self.wip_paquetes = self.wip_merge[self.wip_merge["Pintura"].fillna("") == ""]
        self.total_tiempo_paquetes = self.wip_paquetes["TiempoMecanizado"].sum()

        print("WIP Paquetes")
        print(self.wip_paquetes)
        print(f"Cantidad: {len(self.wip_paquetes)}")
        print(f"Tiempo total: {self.total_tiempo_paquetes}")

    def definir_alerta(self):
        """
        Compara los tiempos de WIP contra un umbral (300 minutos) y define si se debe emitir alerta.
        Guarda el resultado en `self.alertas`.
        """
        self.alertas = []
        umbral = 300  # minutos

        if self.total_tiempo_pinturas < umbral:
            self.alertas.append("pinturas")
        if self.total_tiempo_paquetes < umbral:
            self.alertas.append("paquetes")

        if self.alertas:
            tipos = " y ".join(self.alertas)
            print(f"⚠️ ALERTA: El tiempo total de {tipos} es menor a {umbral} minutos.")

    def obtener_id_mongo_alerta(self):
        """
        Retorna el _id del último documento en la colección `AlertasSalidaHornos` para referenciarlo en SQL.
        """
        self_mongo = MongoConnector()
        coleccion_alerta = self_mongo.db["AlertasSalidaHornos"]
        ultimo_id = self_mongo.get_last_document(
            {"Sector": "Salida Hornos"}, coleccion_alerta
        )
        if ultimo_id:
            id_alerta = ultimo_id["_id"]
            return id_alerta
        return None

    def cargar_bd(self):
        """
        Inserta una alerta por cada tipo de WIP detectado con tiempo insuficiente.
        Registra los eventos tanto en MongoDB como en SQL Server.
        """
        if not getattr(self, "alertas", None):
            return  # No hay alertas que procesar

        mongo = MongoConnector()
        coleccion = mongo.db["AlertasWIPCNC"]

        comentarios = (
            f"Cantidad pinturas: {len(self.wip_pinturas)}, "
            f"Cantidad paquetes: {len(self.wip_paquetes)}"
        )

        for tipo in self.alertas:
            anomalia = f"WIP {tipo} insuficiente"
            descripcion = (
                f"Paquetes: {round(self.total_tiempo_paquetes / 3, 1)} min, "
                f"Pinturas: {round(self.total_tiempo_pinturas / 3, 1)} min"
            )

            doc = {
                "Sector": "CNC",
                "Variable": "WIP",
                "Anomalia": anomalia,
                "Descripcion": descripcion,
                "Estado": "Cerrada",
                "Atendida": True,
                "FechaCreacion": datetime.datetime.now(),
                "FechaCierre": datetime.datetime.now(),
                "Comentarios": comentarios,
            }

            # Insertar en MongoDB
            mongo.insert_single_document(doc, coleccion)
            mongo_id = self.obtener_id_mongo_alerta()

            # Insertar en SQL
            fecha_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            query = f"""
                INSERT INTO SF_AlertasProceso
                    (Sector, Variable, Anomalia, Descripcion, Estado, Atendida,
                     FechaCreacion, FechaCierre, MongoID, Comentarios)
                VALUES
                    ('CNC',
                     'WIP',
                     '{anomalia}',
                     '{descripcion}',
                     'Cerrada',
                     1,
                     '{fecha_str}',
                     '{fecha_str}',
                     '{mongo_id}',
                     '{comentarios}')
            """
            SqlUtilities.insert_database_sf(query)

    def ejecutar(self):
        """
        Ejecuta el flujo completo:
        1. Consulta los datos.
        2. Clasifica por tipo.
        3. Evalúa si hay alerta.
        4. Registra la alerta si aplica.
        """
        self.wip_general()
        self.wip_pinturas()
        self.wip_paquetes()
        self.definir_alerta()
        self.cargar_bd()
