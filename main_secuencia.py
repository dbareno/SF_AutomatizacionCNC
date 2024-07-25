from utilities.sql_utilities import SqlUtilities
from logic.t_secuencia import T_secuencia
import pandas as pd


self_sql = SqlUtilities()
self_secuencia = T_secuencia()
base_datos = pd.read_excel("data_loader/SF_Tabla_BufferCNC.xlsx")
# base_datos = base_datos[base_datos["CNC"] == 0] #Para unicamente distribuir lites no asignados
secuencia_optimizada = T_secuencia.optimizar(self_secuencia, base_datos)


for i, elemento in enumerate(secuencia_optimizada):
    print(f"CNC {i+1}")
    print(len(elemento))
    zfers = [grupo["ZFER"] for grupo in secuencia_optimizada[i]]
    perimetro = [grupo["Perimetro"] for grupo in secuencia_optimizada[i]]
    clase = [grupo["PartShort"] for grupo in secuencia_optimizada[i]]
    print(f"{zfers} con perimetro {perimetro} y de clase {clase}")
    tiempos = [grupo["Tiempo"] for grupo in secuencia_optimizada[i]]
    print(f"tiempos de mecanizado del grupo por lite en orden {tiempos}")

    suma_tiempos = sum(tiempos)
    print(f"Suma de tiempos de mecanizado del Grupo {i+1}: {suma_tiempos}")

    tiempo_adicional = T_secuencia.calcular_tiempos_setup_asignaciones(
        self_secuencia, clase
    )
    print(f"Tiempo adicional por cambios de clase del Grupo {i+1}: {tiempo_adicional}")

    tiempo_total = suma_tiempos + tiempo_adicional
    print(f"Tiempo total del Grupo {i+1} incluyendo cambios de clase: {tiempo_total}")


for idx, grupo in enumerate(secuencia_optimizada):
    for cristal in grupo:
        id_cnc = idx + 1
        # print(idx + 1)
        # id_unico_cristal = cristal["zfer_clave_modelo"]
        # print(id_unico_cristal)
        """query = "I N S E R T INTO SF_Tabla_BufferCNC CNC VALUES '{id_cnc}' WHERE ID_UNICO ='{id_unico_cristal} "
                SqlUtilities.get_database_sf(query)"""
