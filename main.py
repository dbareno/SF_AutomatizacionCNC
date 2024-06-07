from utilities.sql_utilities import SqlUtilities
import pandas as pd

query="SELECT TIEMPO, DATO FROM CNC_Master_23_Corriente_Mandril"
datos_bottero = SqlUtilities.get_database(query)


query="SELECT ID, TIEMPO, DATO= CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_23_Corriente_Mandril"
datos_botero_bi= SqlUtilities.get_database(query)

"""
#agrupar
datos_bottero['grupo'] = (datos_bottero['DATO'] != datos_bottero['DATO'].shift()).cumsum()
print(datos_bottero['grupo'])

#sumar grupos
resultado = datos_bottero[datos_bottero['DATO'] == 1].groupby('grupo')['TIEMPO'].apply(lambda x: (x - x.min()).sum())
print(resultado)
"""
