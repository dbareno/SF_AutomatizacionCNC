import pandas as pd
from utilities.sql_utilities import SqlUtilities
import xlsxwriter


query_bottero = 'SELECT * FROM CNC_BOTTERO_Corriente_Mandril'
query_23 = 'SELECT * FROM CNC_Master_23_Corriente_Mandril'
query_335A = 'SELECT * FROM CNC_Master_33_5A_Corriente_Mandril'
query_335B = 'SELECT * FROM CNC_Master_33_5B_Corriente_Mandril'
query_335C = 'SELECT * FROM CNC_Master_33_5C_Corriente_Mandril'
query_35 = 'SELECT * FROM CNC_Master_35_Corriente_Mandril'

datos_bottero=SqlUtilities.get_database(query_bottero)
datos_23 = SqlUtilities.get_database(query_23)
datos_335A = SqlUtilities.get_database(query_335A)
datos_335B = SqlUtilities.get_database(query_335B)
datos_335C = SqlUtilities.get_database(query_335C)
datos_35 = SqlUtilities.get_database(query_35)

datos_bottero=datos_bottero[datos_bottero["TIEMPO"]>'2024-06-01']
datos_23=datos_23[datos_23["TIEMPO"]>'2024-06-01']
datos_335A=datos_335A[datos_335A["TIEMPO"]>'2024-06-01']
datos_335B=datos_335B[datos_335B["TIEMPO"]>'2024-06-01']
datos_335C=datos_335C[datos_335C["TIEMPO"]>'2024-06-01']
datos_35=datos_35[datos_35["TIEMPO"]>'2024-06-01']

"""BOTTERO """
fecha_inicio = pd.to_datetime('2024-06-02 06:00')
fecha_fin = pd.to_datetime('2024-06-04 21:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-05 04:00')
fecha_fin = pd.to_datetime('2024-06-05 11:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-06 04:00')
fecha_fin = pd.to_datetime('2024-06-06 13:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-09 00:00')
fecha_fin = pd.to_datetime('2024-06-11 07:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_bottero = datos_bottero[(datos_bottero['TIEMPO'] < fecha_inicio) | (datos_bottero['TIEMPO'] > fecha_fin)]

"""M23 """
fecha_inicio = pd.to_datetime('2024-06-09 00:00')
fecha_fin = pd.to_datetime('2024-06-11 07:00')
datos_23 = datos_23[(datos_23['TIEMPO'] < fecha_inicio) | (datos_23['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_23 = datos_23[(datos_23['TIEMPO'] < fecha_inicio) | (datos_23['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_23 = datos_23[(datos_23['TIEMPO'] < fecha_inicio) | (datos_23['TIEMPO'] > fecha_fin)]


"""M335A"""


fecha_inicio = pd.to_datetime('2024-06-02 12:00')
fecha_fin = pd.to_datetime('2024-06-04 20:00')
datos_335A = datos_335A[(datos_335A['TIEMPO'] < fecha_inicio) | (datos_335A['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-09 00:00')
fecha_fin = pd.to_datetime('2024-06-11 07:00')
datos_335A = datos_335A[(datos_335A['TIEMPO'] < fecha_inicio) | (datos_335A['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_335A = datos_335A[(datos_335A['TIEMPO'] < fecha_inicio) | (datos_335A['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_335A = datos_335A[(datos_335A['TIEMPO'] < fecha_inicio) | (datos_335A['TIEMPO'] > fecha_fin)]



"""M335B"""

fecha_inicio = pd.to_datetime('2024-06-02 12:00')
fecha_fin = pd.to_datetime('2024-06-04 20:00')
datos_335B = datos_335B[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335B['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-09 00:00')
fecha_fin = pd.to_datetime('2024-06-11 07:00')
datos_335B = datos_335B[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335B['TIEMPO'] > fecha_fin)]


fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_335B = datos_335B[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335B['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_335B = datos_335B[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335B['TIEMPO'] > fecha_fin)]

"""M335C"""

fecha_inicio = pd.to_datetime('2024-06-02 12:00')
fecha_fin = pd.to_datetime('2024-06-04 20:00')
datos_335C = datos_335C[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335C['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-09 00:00')
fecha_fin = pd.to_datetime('2024-06-11 07:00')
datos_335C = datos_335C[(datos_335B['TIEMPO'] < fecha_inicio) | (datos_335C['TIEMPO'] > fecha_fin)]


fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_335C = datos_335C[(datos_335C['TIEMPO'] < fecha_inicio) | (datos_335C['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_335C = datos_335C[(datos_335C['TIEMPO'] < fecha_inicio) | (datos_335C['TIEMPO'] > fecha_fin)]



"""M35"""

fecha_inicio = pd.to_datetime('2024-06-05 13:00')
fecha_fin = pd.to_datetime('2024-06-06 07:00')
datos_35 = datos_35[(datos_35['TIEMPO'] < fecha_inicio) | (datos_35['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-09 04:00')
fecha_fin = pd.to_datetime('2024-06-11 08:00')
datos_35 = datos_35[(datos_35['TIEMPO'] < fecha_inicio) | (datos_35['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-12 12:00')
fecha_fin = pd.to_datetime('2024-06-13 08:00')
datos_35 = datos_35[(datos_35['TIEMPO'] < fecha_inicio) | (datos_35['TIEMPO'] > fecha_fin)]

fecha_inicio = pd.to_datetime('2024-06-15 00:00')
fecha_fin = pd.to_datetime('2024-06-17 07:00')
datos_35 = datos_35[(datos_35['TIEMPO'] < fecha_inicio) | (datos_35['TIEMPO'] > fecha_fin)]

def asignar_turno(hora):
    if hora >= pd.to_datetime('21:00').time() or hora < pd.to_datetime('05:00').time():
        return 'Turno 1'
    elif hora >= pd.to_datetime('05:00').time() and hora < pd.to_datetime('13:00').time():
        return 'Turno 2'
    else:
        return 'Turno 3'
    
datos_bottero['HORA'] = pd.to_datetime(datos_bottero['TIEMPO']).dt.time 
datos_23['HORA'] = pd.to_datetime(datos_23['TIEMPO']).dt.time   
datos_335A['HORA'] = pd.to_datetime(datos_335A['TIEMPO']).dt.time   
datos_335B['HORA'] = pd.to_datetime(datos_335B['TIEMPO']).dt.time   
datos_335C['HORA'] = pd.to_datetime(datos_335C['TIEMPO']).dt.time   
datos_35['HORA'] = pd.to_datetime(datos_35['TIEMPO']).dt.time   


datos_bottero['Turno'] = datos_bottero['HORA'].apply(asignar_turno)
datos_23['Turno'] = datos_23['HORA'].apply(asignar_turno)
datos_335A['Turno'] = datos_335A['HORA'].apply(asignar_turno)
datos_335B['Turno'] = datos_335B['HORA'].apply(asignar_turno)
datos_335C['Turno'] = datos_335C['HORA'].apply(asignar_turno)
datos_35['Turno'] = datos_35['HORA'].apply(asignar_turno)


archivo_excel = 'eficiencia_filtrada.xlsx'
writer = pd.ExcelWriter(archivo_excel, engine='xlsxwriter')

# Guardar cada DataFrame en una hoja separada
datos_bottero.to_excel(writer, sheet_name='bottero', index=False)
datos_23.to_excel(writer, sheet_name='m23', index=False)
datos_335A.to_excel(writer, sheet_name='m335A', index=False)
datos_335B.to_excel(writer, sheet_name='m335B', index=False)
datos_335C.to_excel(writer, sheet_name='m335C', index=False)
datos_35.to_excel(writer, sheet_name='m35', index=False)

# Cerrar el escritor para guardar los cambios en el archivo
writer.close()


