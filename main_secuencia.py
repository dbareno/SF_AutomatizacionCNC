from utilities.sql_utilities import SqlUtilities
from logic.t_secuencia import T_secuencia
import pandas as pd

base_datos=pd.read_excel('data_loader/SF_Tabla_BufferCNC.xlsx')
self=T_secuencia()
range = (max(base_datos['Perimetro']) - min(base_datos['Perimetro'])) / 4
print(range)
grupos = T_secuencia.agrupar_lites(self, base_datos, range)

"""for i, grupo in enumerate(grupos):
    print(f"Grupo {i+1}")
    print(len(grupos[i]))
    zfers = [grupo['ZFER'] for grupo in grupos[i]]
    perimetro = [grupo['Perimetro'] for grupo in grupos[i]]
    clase = [grupo['PartShort'] for grupo in grupos[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")""" #para pruebas de division de grupos

cantidad_mecanizados_cnc= T_secuencia.distribuir_cristales(self, grupos)

for i, elemento in enumerate(cantidad_mecanizados_cnc):
    print(f"Grupo {i+1}")
    print(len(cantidad_mecanizados_cnc[i]))
    zfers = [grupo['ZFER'] for grupo in cantidad_mecanizados_cnc[i]]
    perimetro = [grupo['Perimetro'] for grupo in cantidad_mecanizados_cnc[i]]
    clase = [grupo['PartShort'] for grupo in cantidad_mecanizados_cnc[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")