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
mecanizados_pasadas = Functions.agregar_pasadas(self_functions, lista_mecanizados)
for index, row in mecanizados_pasadas.iterrows():
    id_unico = row["id_unico"]
    tiempos = Functions.tiempo_acabado(self_functions, row)
    lista_optimizados.loc[lista_optimizados["id_unico"] == id_unico, "Tiempo"] = (
        tiempos["Tiempo"]
    )
    
agrupacion_materiales = Programacion_lotes.agrupacion_material(self_programacion, lista_optimizados)
alertas = Programacion_lotes.evaluar_optimizaciones(self_programacion)

lista_agrupada = Programacion_lotes.agrupacion_material(
    self_programacion, lista_optimizados
)
alertas = Programacion_lotes.evaluar_optimizaciones(self_programacion)
lista_agrupada["Pintura/Paquete"] = pd.Categorical(
    lista_agrupada["Pintura/Paquete"], categories=["PINTURA", "PAQUETE"], ordered=True
)
lista_agrupada_sorted = lista_agrupada.sort_values(
    by=["Pintura/Paquete", "Cantidad_Mecanizados"],
    ascending=[
        True,
        False,
    ],  # Primero por 'Pintura/Paquete' en orden ascendente, luego por 'Cantidad_Mecanizados' en orden descendente
)
lista_agrupada_sorted = lista_agrupada_sorted.reset_index(drop=True)
orden_corte = "El orden que se debe cortar este frente de carga es: "
for _, row in lista_agrupada_sorted.iterrows():
    orden_corte += f"{row['Material']} de tipo {row['Pintura/Paquete']}, "
orden_corte = orden_corte.rstrip(", ")
mecanizados = lista_mecanizados.groupby(['Material', 'Tipo_Familia'])['Tiempo'].sum().reset_index()
lista_agrupada_sorted = pd.merge(
    lista_agrupada_sorted,
    mecanizados,
    on=['Material', 'Tipo_Familia'],
    how='left'
)
lista_agrupada_sorted["Desfase"] = lista_agrupada_sorted.apply(lambda row:  Programacion_lotes.obtener_desfase(row["Tipo_Familia"], row["Pintura/Paquete"], self_programacion.desfases), axis = 1)




"""
prueba secuenciación cnc

"""

secuencia_optimizada = T_secuencia.optimizar(
    self_secuencia, lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"]
)
secuencia_optimizada = T_secuencia.asignar_indices(secuencia_optimizada)
for i, elemento in enumerate(secuencia_optimizada):
    print(f"CNC {i+1}")
    print(len(elemento))
    orden = [grupo["Orden"] for grupo in secuencia_optimizada[i]]
    clave_modelo = [grupo["ClaveModelo"] for grupo in secuencia_optimizada[i]]
    perimetro = [grupo["Perimetro"] for grupo in secuencia_optimizada[i]]
    clase = [grupo["PartShort"] for grupo in secuencia_optimizada[i]]
    print(f"{orden} de la clave modelo {clave_modelo} con perimetro {perimetro} y de clase {clase}")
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
