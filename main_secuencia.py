from utilities.sql_utilities import SqlUtilities
from logic.t_secuencia import T_secuencia
import pandas as pd

base_datos=pd.read_excel('data_loader/SF_Tabla_BufferCNC.xlsx')
self=T_secuencia()
range_cluster = (max(base_datos['Perimetro']) - min(base_datos['Perimetro'])) / 4
grupos = T_secuencia.agrupar_lites(self, base_datos, range_cluster)

for i, grupo in enumerate(grupos):
    print(f"Grupo {i+1}")
    print(len(grupos[i]))
    zfers = [grupo['ZFER'] for grupo in grupos[i]]
    perimetro = [grupo['Perimetro'] for grupo in grupos[i]]
    clase = [grupo['PartShort'] for grupo in grupos[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}") #para pruebas de division de grupos

"""mecanizados_por_cnc= T_secuencia.distribuir_cristales(self, grupos)

for i, elemento in enumerate(mecanizados_por_cnc):
    print(f"CNC {i+1}")
    print(len(elemento))
    zfers = [grupo['ZFER'] for grupo in mecanizados_por_cnc[i]]
    perimetro = [grupo['Perimetro'] for grupo in mecanizados_por_cnc[i]]
    clase = [grupo['PartShort'] for grupo in mecanizados_por_cnc[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")
    tiempos = [grupo['Tiempo'] for grupo in mecanizados_por_cnc[i]]
    print(f'tiempos de mecanizado del grupo por lite en orden {tiempos}')

    suma_tiempos = sum(tiempos)
    print(f'Suma de tiempos de mecanizado del Grupo {i+1}: {suma_tiempos}')

    tiempo_adicional = T_secuencia.calcular_tiempos_setup_asignaciones(self, clase)
    print(f'Tiempo adicional por cambios de clase del Grupo {i+1}: {tiempo_adicional}')
    
    tiempo_total = suma_tiempos + tiempo_adicional
    print(f'Tiempo total del Grupo {i+1} incluyendo cambios de clase: {tiempo_total}')""" #distribución sin optimización


secuencia_optimizada = T_secuencia.optimizar(self, base_datos, range_cluster = range_cluster)

for i, elemento in enumerate(secuencia_optimizada):
    print(f"CNC {i+1}")
    print(len(elemento))
    zfers = [grupo['ZFER'] for grupo in secuencia_optimizada[i]]
    perimetro = [grupo['Perimetro'] for grupo in secuencia_optimizada[i]]
    clase = [grupo['PartShort'] for grupo in secuencia_optimizada[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")
    tiempos = [grupo['Tiempo'] for grupo in secuencia_optimizada[i]]
    print(f'tiempos de mecanizado del grupo por lite en orden {tiempos}')

    suma_tiempos = sum(tiempos)
    print(f'Suma de tiempos de mecanizado del Grupo {i+1}: {suma_tiempos}')

    tiempo_adicional = T_secuencia.calcular_tiempos_setup_asignaciones(self, clase)
    print(f'Tiempo adicional por cambios de clase del Grupo {i+1}: {tiempo_adicional}')
    
    tiempo_total = suma_tiempos + tiempo_adicional
    print(f'Tiempo total del Grupo {i+1} incluyendo cambios de clase: {tiempo_total}')
