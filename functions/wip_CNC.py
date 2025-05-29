from functions.sql_utilities import SqlUtilities
import pandas as pd

"""
    Esta clase se encarga de auditar la cantidad de piezas esperando a mecanizar de tipo pintura o paquete
    con el fin de entregar un aviso cuando se tenga un menor tiempo de mecanizado a un tiempo definido según
    la tarea programada o la ejecución dada por el usuario (recomendada 1 hora y sincronizada con calendario)
"""

class AuditorWipCnc():

    def __init__(self):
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
        self.wip = SqlUtilities.get_database_cal(self.query_cal)
        self.pint_paq = SqlUtilities.get_database_sf(self.query_tipo_pieza)
        self.wip_merge = self.wip.merge(
            self.pint_paq,
            left_on=['Orden', 'KeyModel'],
            right_on=['Orden', 'ClaveModelo'],
            how='left'
        )
        self.wip_merge = self.wip_merge.dropna(subset=['TiempoMecanizado'])
        self.total_mecanizados = self.wip_merge['TiempoMecanizado'].sum()

        print(f"Cantidad total en WIP: {len(self.wip_merge)}")
        print(f"Suma total mecanizados: {self.total_mecanizados}")

    def wip_pinturas(self):
        self.wip_pinturas = self.wip_merge[self.wip_merge['Pintura'].str.contains('VITRIFICADO', na=False)]
        self.total_tiempo_pinturas = self.wip_pinturas['TiempoMecanizado'].sum()

        print("WIP Pinturas")
        print(self.wip_pinturas)
        print(f"Cantidad: {len(self.wip_pinturas)}")
        print(f"Tiempo total: {self.total_tiempo_pinturas}")

    def wip_paquetes(self):
        self.wip_paquetes = self.wip_merge[self.wip_merge['Pintura'].fillna('') == '']
        self.total_tiempo_paquetes = self.wip_paquetes['TiempoMecanizado'].sum()

        print("WIP Paquetes")
        print(self.wip_paquetes)
        print(f"Cantidad: {len(self.wip_paquetes)}")
        print(f"Tiempo total: {self.total_tiempo_paquetes}")

    def ejecutar(self):
        self.wip_general()
        self.wip_pinturas()
        self.wip_paquetes()

        alarma = 0
        alertas = []

        if self.total_tiempo_pinturas < 60:
            alarma = 1
            alertas.append("pinturas")

        if self.total_tiempo_paquetes < 60:
            alarma = 1
            alertas.append("paquetes")

        if alarma:
            tipos = " y ".join(alertas)
            print(f"⚠️ ALERTA: El tiempo total de {tipos} es menor a 60 minutos. Revisar posibles faltantes o errores en producción.")

        return alarma


