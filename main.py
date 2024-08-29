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
lista_optimizados, lista_mecanizados, lista_pinturas = (
    Programacion_lotes.tratamiento_datos_optimizados(self_programacion)
)

print("Asignando operaciones y tiempos por lite")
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
lista_agrupada_sorted.drop_duplicates(subset="id_unico", keep="first", inplace=True)

print("Generando alertas para lista de ordenes sin tener encuenta la cantidad max por familia")
alertas = Programacion_lotes.evaluar_optimizaciones(
    self_programacion, lista_optimizados, lista_agrupada
)
# Hasta aquí debería iterar según la cantidad de piezas por lote


print("Generando secuencia para corte de lote")
lista_agrupada_sorted = lista_agrupada_sorted.reset_index(drop=True)
orden_corte = lista_agrupada_sorted[
    [
        "Material",
        "Tipo_Familia",
        "Pintura/Paquete",
        "Cantidad_Lites",
        "Cantidad_Mecanizados",
    ]
]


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
        row["Tipo_Familia"], row["Pintura/Paquete"], self_programacion.desfases_lite
    ),
    axis=1,
)
Programacion_lotes.tiempo_corte_material(self_programacion, lista_agrupada_sorted)

print("Generando secuencias para CNC")
cant_lites = len(lista_mecanizados)
secuencia_optimizada = T_secuencia.optimizar(
    self_secuencia,
    lista_optimizados[lista_optimizados["Operacion1"] == "MECANIZADO"],
    cant_lites,
)
print("Asignando lista final de CNC's")
T_secuencia.secuencia_cnc_optimizada(self_secuencia, secuencia_optimizada, lista_pinturas)

print("Asignando secuencias de lotes")
secuencia_corte_lotes = Programacion_lotes.generar_secuencia_corte(
    self_programacion, lista_agrupada_sorted
)
print(secuencia_corte_lotes)

print("Generando iteracion de ordenes por familia")
lista_ordenes_iterada = Programacion_lotes.lista_ordenes_iteracion(self_programacion)
agrupacion_lotes_familia = Programacion_lotes.grupo_por_familia(self_programacion)
agrupacion_lotes_familia_materiales = Programacion_lotes.agrupacion_material_iterada(
    self_programacion, agrupacion_lotes_familia
)

print("Evaluando optimizaciones para iteracion")
alertas_lotes_familia = Programacion_lotes.evaluar_iteracion(self_programacion, agrupacion_lotes_familia, agrupacion_lotes_familia_materiales)
mejor_agrupacion_lotes_familia, mejor_agrupacion_lotes_familia_materiales, mejor_alertas = Programacion_lotes.optimizar_agrupaciones(self_programacion)
print("Exportando alertas optimizadas en alertas_por_grupo_optimizadas.xlsx")
# Exportar los DataFrames a un archivo Excel con una hoja por grupo
with pd.ExcelWriter("alertas_por_grupo_optimizadas.xlsx") as writer:
    for grupo, df in mejor_alertas.items():
        df.to_excel(writer, sheet_name=f"Grupo_{grupo}", index=False)
# len(dfs_por_grupo[3])
# all_exist = lista_ordenes[lista_ordenes["Orden"].isin(lista_optimizados["Orden"])]
# all_NOT_exist = lista_ordenes[~lista_ordenes["Orden"].isin(lista_optimizados["Orden"])]

agrupacion_lotes_familia_materiales = Programacion_lotes.agrupacion_material_iterada(self_programacion, agrupacion_lotes_familia)
min_grupo = agrupacion_lotes_familia["Grupo"].min()
max_grupo = agrupacion_lotes_familia["Grupo"].max()
dfs_por_grupo = {}
for grupo in range(min_grupo, max_grupo + 1):
    alertas_iterada = Programacion_lotes.evaluar_optimizaciones(
        self_programacion, 
        agrupacion_lotes_familia[agrupacion_lotes_familia["Grupo"] == grupo], 
        agrupacion_lotes_familia_materiales[agrupacion_lotes_familia_materiales["Grupo"] == grupo]
    )

    if alertas_iterada:       
        # Crear un DataFrame con la cantidad de alertas
        df_alertas = pd.DataFrame({
            'Alerta': alertas_iterada
        })
        
        # Almacenar el DataFrame en el diccionario
        dfs_por_grupo[grupo] = df_alertas
print("Exportando alertas no optimizadas en alertas_por_grupo_no_optimizadas.xlsx")
# Exportar los DataFrames a un archivo Excel con una hoja por grupo
with pd.ExcelWriter('alertas_por_grupo_no_optimizadas.xlsx') as writer:
    for grupo, df in dfs_por_grupo.items():
        df.to_excel(writer, sheet_name=f'Grupo_{grupo}', index=False)
#len(dfs_por_grupo[3])
#all_exist = lista_ordenes[lista_ordenes["Orden"].isin(lista_optimizados["Orden"])]
#all_NOT_exist = lista_ordenes[~lista_ordenes["Orden"].isin(lista_optimizados["Orden"])]

print("Exportando lotes_optimizados para planeación en Lotes_Optimizados.xlsx")
lotes_sin_optimizar = agrupacion_lotes_familia.drop_duplicates(subset = "Orden")
lotes_sin_optimizar = lotes_sin_optimizar.drop(columns = ["Operacion1", "Operacion2", "id_unico", "ClaveModelo"])

lotes_finales_optimizados = mejor_agrupacion_lotes_familia.drop_duplicates(subset = "Orden")
lotes_finales_optimizados = lotes_finales_optimizados.drop(columns = ["Operacion1", "Operacion2", "id_unico", "ClaveModelo", "AREA", "Tamano"])

lotes_finales_optimizados.to_excel("Lotes_Optimizados.xlsx", index = False)
    
print("Finalizado")

