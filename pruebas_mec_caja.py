import pandas as pd
import sys
import matplotlib.pyplot as plt
max=41
df = pd.DataFrame({'Radios': range(1, max+1)})
err_a=0
err_b_c=0
err_d_e=0
err_f_g=0

#print(df.iloc[0,0])
resultados = []
for element in df['Radios']:
    if element < max:
        if element > 1:
            dif_a_b_c = tipo_a - tipo_b_c
            dif_a_d_e = tipo_a - tipo_d_e
            dif_b_c_d_e = tipo_b_c - tipo_d_e
            dif_prom = (dif_a_b_c + dif_a_d_e + dif_b_c_d_e) / 3
        else:
            dif_a_b_c = 0
            dif_a_d_e = 0
            dif_b_c_d_e = 0
            dif_prom = (dif_a_b_c + dif_a_d_e + dif_b_c_d_e) / 3
        tipo_a = (3 * df.iloc[element,0] * 3 * 3.14159 / 4) + (2 * df.iloc[element,0] ) + err_a
        tipo_b_c = (4* df.iloc[element,0]* 3.14159 / 2) + (2 * df.iloc[element,0]) + (df.iloc[element,0]) + err_b_c
        tipo_d_e = (3 * df.iloc[element,0] * 3.14159) + err_d_e
        tipo_f_g = (df.iloc[element,0] * 3.14159 / 2)

        resultados.append((tipo_a, tipo_b_c, tipo_d_e, tipo_f_g, dif_a_b_c, dif_a_d_e, dif_b_c_d_e, dif_prom))        
    else:
        sys.exit

df_resultado = pd.DataFrame(resultados, columns=['Tipo_A', 'Tipo_B_C', 'Tipo_D_E', 'Tipo_F_G', 'Diferencia A y B_C', 'Diferencia A y D_E', 'Diferencia B_C y D_E', 'Diferencia promedio'])
df_resultado['Radios']=df
#print(df_resultado)
print(len(df_resultado))
print(df_resultado)

plt.figure(figsize=(10, 6))
plt.plot(df_resultado['Radios'], df_resultado['Tipo_A'], label='Tipo A')
plt.plot(df_resultado['Radios'], df_resultado['Tipo_B_C'], label='Tipo B/C')
plt.plot(df_resultado['Radios'], df_resultado['Tipo_D_E'], label='Tipo D/E')
plt.plot(df_resultado['Radios'], df_resultado['Tipo_F_G'], label='Tipo F/G')
plt.plot(df_resultado['Radios'], df_resultado['Diferencia A y B_C'], label='Dif A_B_C')
plt.plot(df_resultado['Radios'], df_resultado['Diferencia A y D_E'], label='Dif A_D_E')
plt.plot(df_resultado['Radios'], df_resultado['Diferencia B_C y D_E'], label='Dif B_C_D_E')
plt.xlabel('Radio')
plt.ylabel('Valores')
plt.title('Valores de cada tipo en función del radio')
plt.legend()
plt.grid(True)
plt.show()

