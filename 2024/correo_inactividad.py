from utilities.sql_utilities import SqlUtilities
from utilities.send_email import SendEmail
from utilities.txt_utilities import TxtUtilities
import pandas as pd
import json
import warnings
import datetime

warnings.filterwarnings("ignore")

bottero = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_BOTTERO_Corriente_Mandril"
)
m23 = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_23_Corriente_Mandril"
)
m33_5a = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5A_Corriente_Mandril"
)
m33_5b = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5B_Corriente_Mandril"
)
m33_5c = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5C_Corriente_Mandril"
)
m35 = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_35_Corriente_Mandril"
)

bottero = bottero["DATO"].tail(5)
m23 = m23["DATO"].tail(5)
m33_5a = m33_5a["DATO"].tail(5)
m33_5b = m33_5b["DATO"].tail(5)
m33_5c = m33_5c["DATO"].tail(5)
m35 = m35["DATO"].tail(5)
cnc = [bottero, m23, m33_5a, m33_5b, m33_5c, m35]

self = TxtUtilities()
for element in cnc:

    TxtUtilities.leer_archivo(self)
    variable_name = [name for name, obj in globals().items() if obj is element][0]
    print(variable_name)
    estado = TxtUtilities.valor_elemento(self)[variable_name]
    print(estado)

    if all(value == 0 for value in element) and estado == 0:
        SendEmail.enviar_mail(cnc=variable_name, tiempo=datetime.datetime.now())
        nuevo_contenido = TxtUtilities.modificar_valor(
            self, cnc_nombre=variable_name, nuevo_valor=1
        )
        TxtUtilities.reescribir_archivo(self, nuevo_contenido)

    elif any(value == 1 for value in element) and estado == 1:
        nuevo_contenido = TxtUtilities.modificar_valor(
            self, cnc_nombre=variable_name, nuevo_valor=0
        )
        TxtUtilities.reescribir_archivo(self, nuevo_contenido)
