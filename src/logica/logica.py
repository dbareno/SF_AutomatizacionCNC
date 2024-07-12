import datetime as dt
import re
import time
import pandas as pd
import random
import os
import math
import warnings

warnings.filterwarnings("ignore")

class Logica:    
    def __init__(self,path_inactividad,path_productividad):
        self.ruta_inactividad = path_inactividad
        self.ruta_productividad = path_productividad
        self.ruta_foto=()
    def leer_inactividad(self):
        with open(self.ruta_inactividad) as f:
            inactividad_actual = f.read()
            inactividad_actual = inactividad_actual.replace(' ', '').replace('\n', '')
        return inactividad_actual
    def iluminar_inactividad(self, window, inactividad_actual, luz_apagada, luz_roja, luz_amarilla, luz_verde):
        key_list = ['-LUZ1-','-LUZ2-','-LUZ3-']
        for key in key_list:
            window[key].update(luz_apagada)
        if inactividad_actual >= '5':
            window[key_list[0]].update(luz_roja)
        if '5' > inactividad_actual >= '3':
            window[key_list[1]].update(luz_amarilla)
        if inactividad_actual < '3':
            window[key_list[2]].update(luz_verde)
        return window
    def leer_productividad(self):
        with open(self.ruta_productividad) as f:
            status = f.read()
            status = status.replace(' ','').replace('\n', '')
        return status
    def status_productividad(self, window, P_OK, P_NOOK):
        status = self.leer_productividad()
        if status == '1':
            window['-PROD-'].update(P_OK)
        else:
            window['-PROD-'].update(P_NOOK)
        return window
    
    def todo_list(queue):

        zfers = [grupo['ZFER'] for grupo in queue[1]]
        tipo_pieza = [grupo['PartShort'] for grupo in queue[1]]
        cristal = [grupo['CLAVE_MODELO'] for grupo in queue[1]]
        data=[]

        for i in range(len(cristal)):
            data.append([zfers[i], tipo_pieza[i], cristal[i]])

        return data




    
