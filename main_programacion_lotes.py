from logic.functions import Functions
from logic.t_secuencia import T_secuencia
from logic.programacion_lotes import Programacion_lotes
from utilities.sql_utilities import SqlUtilities
import pandas as pd

self_secuencia = T_secuencia()
self_programacion = Programacion_lotes()
self_functions = Functions()


lista_optimizados = Programacion_lotes.tratamiento_datos_optimizados(self_programacion)
lista_optimizados = lista_optimizados.reset_index(drop=True)
lista_mecanizados = lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"]
lista_pinturas = lista_optimizados[lista_optimizados["Operacion2"] == "VITRIFICADO"]
lista_mecanizados = lista_mecanizados.reset_index(drop=True)
lista_pinturas = lista_pinturas.reset_index(drop=True)
lista_paquetes = lista_optimizados[lista_optimizados["Operacion2"] != "VITRIFICADO"]
lista_paquetes = lista_paquetes.reset_index(drop=True)
mecanizados_pasadas = Functions.agregar_pasadas(self_functions, lista_mecanizados)

for index, row in mecanizados_pasadas.iterrows():
    id_unico = row["id_unico"]
    tiempos = Functions.tiempo_acabado(self_functions, row)
    lista_optimizados.loc[lista_optimizados["id_unico"] == id_unico, "Tiempo"] = (
        tiempos["Tiempo"]
    )

lista_optimizados["Tiempo"] = lista_optimizados["Tiempo"].fillna(0)
material_agrupado = Programacion_lotes.agrupacion_material(
    self_programacion, lista_optimizados
)
material_agrupado = material_agrupado.drop_duplicates(subset=["id_unico"])
alertas = Programacion_lotes.evaluar_optimizaciones(self_programacion)
material_agrupado_sorted = material_agrupado.sort_values(
    by="Cantidad_Pinturas", ascending=False
)
material_agrupado_sorted = material_agrupado_sorted.reset_index(drop=True)
Secuencia_Corte = ", ".join(
    [
        f"({index+1} - {row['Material']})"
        for index, row in material_agrupado_sorted.iterrows()
    ]
)
print(Secuencia_Corte)


"""
prueba secuenciación cnc

"""

secuencia_optimizada = T_secuencia.optimizar(
    self_secuencia, lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"]
)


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


"""
fin prueba
"""
