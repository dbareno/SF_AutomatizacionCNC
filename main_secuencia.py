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
    zfers = [grupo['ZFER'] for grupo in cantidad_mecanizados_cnc[i]]
    perimetro = [grupo['Perimetro'] for grupo in cantidad_mecanizados_cnc[i]]
    clase = [grupo['PartShort'] for grupo in cantidad_mecanizados_cnc[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")
    tiempos = [grupo['Tiempo'] for grupo in cantidad_mecanizados_cnc[i]]
    print(f'tiempos de mecanizado del grupo por lite en orden {tiempos}')
    
    suma_tiempos = sum(tiempos)
    print(f'Suma de tiempos de mecanizado del Grupo {i+1}: {suma_tiempos}')

    tiempo_adicional = T_secuencia.calcular_tiempos_setup_asignaciones(self, clase)
    print(f'Tiempo adicional por cambios de clase del Grupo {i+1}: {tiempo_adicional}')
    
    # Tiempo total incluyendo los tiempos adicionales por cambios de clase
    tiempo_total = suma_tiempos + tiempo_adicional
    print(f'Tiempo total del Grupo {i+1} incluyendo cambios de clase: {tiempo_total}')

print(base_datos[1:1][1:2])

#grupos_optimizados = T_secuencia.optimizar(self, base_datos)

#cantidad_mecanizados_cnc = T_secuencia.distribuir_cristales(grupos_optimizados)