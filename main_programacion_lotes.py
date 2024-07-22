from logic.functions import Functions
from logic.programacion_lotes import Programacion_lotes


self = Programacion_lotes()
lista_corte_mecanizado = Programacion_lotes.tratamiento_datos(self)
lista_corte_mecanizado = lista_corte_mecanizado.dropna(subset=['Operacion1'], inplace=False)
self = Functions()
lista_corte_pasadas = Functions.agregar_pasadas(self, lista_corte_mecanizado)
lista_corte_mecanizado = lista_corte_mecanizado.reset_index(drop=True)
lista_corte_pasadas = lista_corte_pasadas.reset_index(drop=True)

for index, row in lista_corte_pasadas.iterrows():
    x = lista_corte_pasadas.iloc[index]
    tiempos = Functions.tiempo_acabado(self, x)
    #buffer.iloc[index]['Tiempo']=tiempos['Tiempo']
    lista_corte_mecanizado['Tiempo'] = tiempos['Tiempo']

print(lista_corte_mecanizado['Tiempo'])