from logic.functions import Functions
from logic.programacion_lotes import Programacion_lotes
import pandas as pd


self_programacion = Programacion_lotes()
lista_corte_mecanizado = Programacion_lotes.tratamiento_datos(self_programacion)
lista_corte_mecanizado = lista_corte_mecanizado.dropna(subset=['Operacion1'], inplace=False)
lista_corte_mecanizado = lista_corte_mecanizado.reset_index(drop=True)
self_functions = Functions()
lista_corte_pasadas = Functions.agregar_pasadas(self_functions, lista_corte_mecanizado)
lista_corte_pasadas = lista_corte_pasadas.reset_index(drop=True)

for index, row in lista_corte_pasadas.iterrows():
    x = lista_corte_pasadas.iloc[index]
    tiempos = Functions.tiempo_acabado(self_functions, x)
    #buffer.iloc[index]['Tiempo']=tiempos['Tiempo']
    lista_corte_mecanizado.loc[index, 'Tiempo'] = tiempos['Tiempo']

suma_tiempos = lista_corte_mecanizado.groupby('PRIORIDAD')['Tiempo'].sum().reset_index()

print(suma_tiempos)
