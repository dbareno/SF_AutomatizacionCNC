import warnings
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utilities.sql_utilities import SqlUtilities
from utilities.txt_utilities import TxtUtilities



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


verde = 2
amarillo = 3
rojo = 5
estados = [verde, amarillo, rojo]

for estado in estados:

    cnc_temp = m33_5c.tail(estado) #escribir en ().tail(estado) el nombre de la base de datos a utilizar
    print(cnc_temp)

    if cnc_temp["DATO"].any() and estado == verde:
        color_semaforo = "1"

    elif (not cnc_temp["DATO"].any()) and estado == amarillo:
        color_semaforo = "3"

    elif (not cnc_temp["DATO"].any()) and estado == rojo:
        color_semaforo = "5"


ruta_archivo_estado_gui = "src/data/inactividad.txt"
TxtUtilities.modificar_numero_en_archivo(ruta_archivo_estado_gui, color_semaforo )

