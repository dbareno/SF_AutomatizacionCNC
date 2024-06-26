import pandas as pd

datos_anomalias_tamglass = pd.read_csv("SmartFactory_AlertasTamglass.csv")
print(datos_anomalias_tamglass)

datos_anomalias_tamglass = datos_anomalias_tamglass.drop(0, axis= 0)
datos_anomalias_tamglass = datos_anomalias_tamglass.drop('Inicio de ciclo', axis=1)
datos_anomalias_tamglass = datos_anomalias_tamglass.drop('_id', axis=1)
datos_anomalias_tamglass.to_excel('datos_anomalias_tamglass.xlsx', index=False)
