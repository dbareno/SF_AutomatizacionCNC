from itertools import groupby
import pandas as pd
import numpy as np
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utilities.sql_utilities import SqlUtilities

class T_secuencia:

    def __init__(self):
        """
        self.query = (
            "SELECT ZFER, PERIMETRO, TIEMPO_MECANIZADO  FROM SF_Tabla_BufferCNC"
        )
        self.buffer_cnc = SqlUtilities.get_database(self.query)
        return self.buffer_cnc
    """
        self.groups=[]
        self.evaluaciones=[]
        self.cncs = [
        {'CNC': 'M33_5A'},
        {'CNC': 'M33_5B'},
        {'CNC': 'M33_5C'},
        {'CNC': 'M35'},
        {'CNC': 'M23'},
        {'CNC': 'Bottero'},
        ]
        self.capacidades = {
        'M33_5A': {'Canto en C': 100, 'Canto plano': 100, 'Biseles': 100, 'Chaflanes': 100, 'Cajas': 100, 'Perforaciones': 100},
        'M33_5B': {'Canto en C': 100, 'Canto plano': 100, 'Biseles': 100, 'Chaflanes': 100, 'Cajas': 100, 'Perforaciones': 100},
        'M33_5C': {'Canto en C': 100, 'Canto plano': 100, 'Biseles': 100, 'Chaflanes': 100, 'Cajas': 100, 'Perforaciones': 100},
        'M35': {'Canto en C': 100, 'Canto plano': 100, 'Biseles': 80, 'Chaflanes': 100, 'Cajas': 100, 'Perforaciones': 100},
        'M23': {'Canto en C': 100, 'Canto plano': 100, 'Biseles': 0, 'Chaflanes': 30, 'Cajas': 100, 'Perforaciones': 100},
        'Bottero': {'Canto en C': 60, 'Canto plano': 100, 'Biseles': 0, 'Chaflanes': 30, 'Cajas': 100, 'Perforaciones': 100},
        }

    
    def agrupar_lites(self, lites, range):

        lites_sorted = lites.sort_values(by='Perimetro') 
        for _, g in groupby(lites_sorted.to_dict('records'), key=lambda x: x['Perimetro'] // range):
            self.groups.append(list(g))
        
        return self.groups
  
 
    def distribuir_cristales(self, cristales_por_grupo):
        num_maquinas = 6
        total_cristales = sum(len(grupo) for grupo in cristales_por_grupo)
        cristales_por_maquina = int(np.ceil(total_cristales / num_maquinas))
        maquinas = [[] for _ in range(num_maquinas)]
        maquina_idx = 0

        for grupo in cristales_por_grupo:
            for cristal in grupo:
                if len(maquinas[maquina_idx]) < cristales_por_maquina:
                    maquinas[maquina_idx].append(cristal)
                else:
                    maquina_idx = (maquina_idx + 1) % num_maquinas
                    if len(maquinas[maquina_idx]) < cristales_por_maquina:
                        maquinas[maquina_idx].append(cristal)
                    else:
                        # Si todas las máquinas han alcanzado la cantidad de cristales_por_maquina,
                        # se rompe el bucle y se pasa al siguiente grupo
                        break

        return maquinas
    
