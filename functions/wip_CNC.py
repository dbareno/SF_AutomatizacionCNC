from functions.sql_utilities import SqlUtilities
import pandas as pd


class AuditorWipCnc():

    def __init__(self):

        self.query_cal = """
                    SELECT 
                        Orden, KeyModel, NivelAGP, Complejidad
                    FROM 
                        TCAL_CALENDARIO_COLOMBIA_DIRECT
                    WHERE 
                        Puestodetrabajo = '01CORTE'
                        AND PlanCurve = 'CURVE'
                        AND TIPO_NOTIFI = 'APROBADO'
                    """
        
        self.query_tipo_pieza= """
                        SELECT 
                            Orden, ClaveModelo, Operacion2 AS Pintura, TiempoMecanizado
                        FROM 
                            SF_TiemposMecanizado
                        WHERE 
                            Operacion1 <> ''
                        """
        
    def wip_general(self):
        self.wip = SqlUtilities.get_database_cal(self.query_cal)
        self.pint_paq =SqlUtilities.get_database_sf(self.query_tipo_pieza)
        self.wip_merge = self.wip.merge(
        self.pint_paq,
        left_on=['Orden', 'KeyModel'],
        right_on=['Orden', 'ClaveModelo'],
        how='left'
    )
        self.wip_merge = self.wip_merge.dropna(subset=['TiempoMecanizado'])
        total_mecanizados = self.wip_merge['TiempoMecanizado'].sum()
        print(f"Cantidad de pinturas en WIP {len(self.wip_merge)}")
        print(f"suma total: {total_mecanizados}")

    def wip_pinturas(self):
        wip_pinturas = self.wip_merge[self.wip_merge['Pintura'].str.contains('VITRIFICADO', na=False)]
        total_tiempo_pinturas = wip_pinturas['TiempoMecanizado'].sum()
        print("wip_pinturas")
        print(wip_pinturas)
        print(f"Cantidad de pinturas en WIP {len(wip_pinturas)}")
        print(f"tiempo total: {total_tiempo_pinturas}")
    
    def wip_paquetes(self):
        wip_paquetes = self.wip_merge[self.wip_merge['Pintura'].fillna('') == '']
        total_tiempo_paquetes = wip_paquetes['TiempoMecanizado'].sum()
        print("wip paquetes")
        print(wip_paquetes)
        print(f"Cantidad de paquetes en WIP {len(wip_paquetes)}")
        print(f"tiempo total: {total_tiempo_paquetes}")
    
    def ejecutar(self):
        self.wip_general()
        self.wip_pinturas()
        self.wip_paquetes()

