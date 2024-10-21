from utilities.sql_utilities import SqlUtilities
import pandas as pd
import matplotlib.pyplot as plt

query = """SELECT 
    [Date], 
	[Plano_Curvo],
    AVG([Zona_A]) AS Avg_Zona_A,
    AVG([Zona_B]) AS Avg_Zona_B,
    AVG([Zona_C]) AS Avg_Zona_C,
    AVG([Zona_D]) AS Avg_Zona_D,
    AVG([Zona_E]) AS Avg_Zona_E,
    AVG([Zona_F]) AS Avg_Zona_F,
    AVG([Zona_G]) AS Avg_Zona_G,
    AVG([Zona_H]) AS Avg_Zona_H,
    MAX([Zona_A]) - MIN([Zona_A]) AS Rango_Zona_A,
    MAX([Zona_B]) - MIN([Zona_B]) AS Rango_Zona_B,
    MAX([Zona_C]) - MIN([Zona_C]) AS Rango_Zona_C,
    MAX([Zona_D]) - MIN([Zona_D]) AS Rango_Zona_D,
    MAX([Zona_E]) - MIN([Zona_E]) AS Rango_Zona_E,
    MAX([Zona_F]) - MIN([Zona_F]) AS Rango_Zona_F,
    MAX([Zona_G]) - MIN([Zona_G]) AS Rango_Zona_G,
    MAX([Zona_H]) - MIN([Zona_H]) AS Rango_Zona_H
FROM [SmartFactory].[dbo].[SF_Esfuerzos_GASP]
GROUP BY [Date],[Plano_Curvo]
ORDER BY [Date],[Plano_Curvo]"""
df = SqlUtilities.get_database_sf(query)



# Definir una función que grafique las cartas de control para un subconjunto de datos
def graficar_cartas_control(subgrupo, plano_curvo_value):
    # Calcular los promedios y rangos del subgrupo
    medias = subgrupo[['Avg_Zona_A', 'Avg_Zona_B', 'Avg_Zona_C', 'Avg_Zona_D',
                       'Avg_Zona_E', 'Avg_Zona_F', 'Avg_Zona_G', 'Avg_Zona_H']].mean(axis=1)
    rangos = subgrupo[['Rango_Zona_A', 'Rango_Zona_B', 'Rango_Zona_C', 'Rango_Zona_D',
                       'Rango_Zona_E', 'Rango_Zona_F', 'Rango_Zona_G', 'Rango_Zona_H']].mean(axis=1)

    # Calcular las medias y límites de control
    media_global = medias.mean()
    rango_global = rangos.mean()

    n = 8  # Tamaño del subgrupo (zonas)
    A2 = 0.577  # Coeficiente para n=8
    D3 = 0.136  # Para n=8
    D4 = 1.864  # Para n=8

    UCL_X = media_global + A2 * rango_global
    LCL_X = media_global - A2 * rango_global
    UCL_R = D4 * rango_global
    LCL_R = D3 * rango_global

    # Graficar las cartas de control
    plt.figure(figsize=(12, 6))

    # Graficar carta X (Promedios)
    plt.subplot(2, 1, 1)
    plt.plot(medias, marker='o', linestyle='-', color='b', label='Promedios')
    plt.axhline(media_global, color='green', linestyle='--', label='Media global')
    plt.axhline(UCL_X, color='red', linestyle='--', label='Límite Superior (UCL)')
    plt.axhline(LCL_X, color='red', linestyle='--', label='Límite Inferior (LCL)')
    plt.title(f'Carta de Control - Promedio (X̄) de Esfuerzos para Plano_Curvo={plano_curvo_value}')
    plt.xlabel('Observaciones')
    plt.ylabel('Promedio de Esfuerzos')
    plt.legend()

    # Graficar carta R (Rango)
    plt.subplot(2, 1, 2)
    plt.plot(rangos, marker='o', linestyle='-', color='b', label='Rangos')
    plt.axhline(rango_global, color='green', linestyle='--', label='Rango medio')
    plt.axhline(UCL_R, color='red', linestyle='--', label='Límite Superior (UCL)')
    plt.axhline(LCL_R, color='red', linestyle='--', label='Límite Inferior (LCL)')
    plt.title(f'Carta de Control - Rango (R) de Esfuerzos para Plano_Curvo={plano_curvo_value}')
    plt.xlabel('Observaciones')
    plt.ylabel('Rango de Esfuerzos')
    plt.legend()

    plt.tight_layout()
    plt.show()

# Generar gráficos para cada valor de Plano_Curvo
for plano_curvo_value in df['Plano_Curvo'].unique():
    subgrupo = df[df['Plano_Curvo'] == plano_curvo_value]  # Filtrar por Plano_Curvo
    graficar_cartas_control(subgrupo, plano_curvo_value)
