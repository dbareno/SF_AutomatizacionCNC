from logic.functions import Functions
from utilities.sql_utilities import SqlUtilities
import pandas as pd
import warnings


warnings.filterwarnings("ignore")

self=Functions()

buffer = pd.read_excel("data_loader/SF_Tabla_BufferCNC.xlsx")
#buffer = Functions.definir_cantos(self, buffer)
buffer_pasadas = Functions.agregar_pasadas(self, buffer)

for index, row in buffer_pasadas.iterrows():
    x = buffer_pasadas.iloc[index]
    tiempos = Functions.tiempo_acabado(self, x)
    #buffer.iloc[index]['Tiempo']=tiempos['Tiempo']
    buffer.loc[index, 'Tiempo'] = tiempos['Tiempo']     
    
buffer.to_excel('data_loader/SF_Tabla_BufferCNC.xlsx', index=False)
