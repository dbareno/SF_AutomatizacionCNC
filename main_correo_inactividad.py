from utilities.sql_utilities import SqlUtilities
from utilities.send_email import SendEmail
import pandas as pd
import warnings
import datetime 

warnings.filterwarnings("ignore")

query="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_BOTTERO_Corriente_Mandril"
bottero=SqlUtilities.get_database(query)

query="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_23_Corriente_Mandril"
m23=SqlUtilities.get_database(query)

query="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_33_5A_Corriente_Mandril"
m335a=SqlUtilities.get_database(query)

query="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_33_5B_Corriente_Mandril"
m335b=SqlUtilities.get_database(query)

query="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_33_5C_Corriente_Mandril"
m335c=SqlUtilities.get_database(query)

queryy="SELECT ID, TIEMPO, DATO = CASE WHEN DATO > 0 THEN 1 ELSE 0 END, DIA = CAST(DATEADD(HOUR, 3, TIEMPO) as date), TURNO = CASE WHEN DATEPART(HOUR, TIEMPO) >= 5 AND DATEPART(HOUR, TIEMPO) < 13 THEN 2 WHEN DATEPART(HOUR, TIEMPO) >= 13 AND DATEPART(HOUR, TIEMPO) < 21 THEN 3 ELSE 1 END FROM CNC_Master_35_Corriente_Mandril"
m35=SqlUtilities.get_database(query)


bottero=bottero['DATO'].tail(5)
m23=m23['DATO'].tail(5)
m335a=m335a['DATO'].tail(5)
m335b=m335b['DATO'].tail(5)
m335c=m335c['DATO'].tail(5)
m35=m35['DATO'].tail(5)
cnc=[bottero, m23, m335a, m335b, m335c, m35]
for element in cnc:
    if all(value == 0 for value in element):
            variable_name = [name for name, obj in globals().items() if obj is element][0]   
            SendEmail.enviar_mail(cnc=variable_name,tiempo=datetime.datetime.now())