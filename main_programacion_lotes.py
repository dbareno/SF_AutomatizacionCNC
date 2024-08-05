from logic.functions import Functions
from logic.t_secuencia import T_secuencia
from logic.programacion_lotes import Programacion_lotes
from utilities.sql_utilities import SqlUtilities
import pandas as pd

print("Inicializando clases")
self_secuencia = T_secuencia()
self_programacion = Programacion_lotes()
self_functions = Functions()

print("Tratamiento de datos")
lista_optimizados = Programacion_lotes.tratamiento_datos_optimizados(self_programacion)
lista_optimizados = lista_optimizados.reset_index(drop=True)
lista_mecanizados = lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"]
lista_pinturas = lista_optimizados[lista_optimizados["Operacion2"] == "VITRIFICADO"]
lista_mecanizados = lista_mecanizados.reset_index(drop=True)
lista_pinturas = lista_pinturas.reset_index(drop=True)

print("Asignando operaciones por lite")
mecanizados_pasadas = Functions.agregar_pasadas(self_functions, lista_mecanizados)
for index, row in mecanizados_pasadas.iterrows():
    id_unico = row["id_unico"]
    tiempos = Functions.tiempo_acabado(self_functions, row)
    lista_optimizados.loc[lista_optimizados["id_unico"] == id_unico, "Tiempo"] = (
        tiempos["Tiempo"]
    )
print("Agrupando ordenes por materiales")
agrupacion_materiales = Programacion_lotes.agrupacion_material(
    self_programacion, lista_optimizados
)
alertas = Programacion_lotes.evaluar_optimizaciones(self_programacion)
lista_agrupada = Programacion_lotes.agrupacion_material(
    self_programacion, lista_optimizados
)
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

lista_agrupada = Programacion_lotes.agrupacion_material(
    self_programacion, lista_optimizados
)

print("Generando alertas para optimización de material")
alertas = Programacion_lotes.evaluar_optimizaciones(self_programacion)

print("Generando secuencia para corte de lote")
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
mecanizados = (
    lista_mecanizados.groupby(["Material", "Tipo_Familia"])["Tiempo"]
    .sum()
    .reset_index()
)
lista_agrupada_sorted = pd.merge(
    lista_agrupada_sorted, mecanizados, on=["Material", "Tipo_Familia"], how="left"
)
lista_agrupada_sorted["Desfase"] = lista_agrupada_sorted.apply(
    lambda row: Programacion_lotes.obtener_desfase(
        row["Tipo_Familia"], row["Pintura/Paquete"], self_programacion.desfases
    ),
    axis=1,
)

print("Generando secuencias para CNC")
secuencia_optimizada = T_secuencia.optimizar(
    self_secuencia, lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"]
)
print("Asignando lista final de CNC's")
T_secuencia.secuencia_cnc_optimizada(self_secuencia, secuencia_optimizada)
