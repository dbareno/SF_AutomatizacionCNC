from utilities.sql_utilities import SqlUtilities
import pandas as pd

query='SELECT * FROM CNC_BOTTERO_Corriente_Mandril'
credenciales = "/data_loader/datosplanta.env"
SqlUtilities.connect_sql(credenciales)
datos_bottero = SqlUtilities.get_database(query)