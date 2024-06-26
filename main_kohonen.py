import numpy as np
from minisom import MiniSom
import pandas as pd

# Diferenciales chaflan, caja, bisel, brilloC, brilloP, cantoC, CantoP
data = np.array([[0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 1
                 [0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 2
                 [0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 3
                 [0, 0, 0, 1, 0, 0 ,0 ],  # Zfer/clave modelo 4
                 [0, 1, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 5
                 [0, 1, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 6
                 [0, 1, 0, 1, 0, 0 ,0 ],  # Zfer/clave modelo 7
                 [0, 1, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 8
                 [0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 9
                 [0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 10
                 [0, 0, 0, 0, 0, 0 ,1 ],  # Zfer/clave modelo 11
                 [0, 0, 0, 1, 0, 0 ,0 ]]) # Zfer/clave modelo 12

# Características de cada CNC (por ejemplo, [Chaflán, Canto plano, Pieza grande])
cnc_caracteristicas = np.array([[1, 1, 1, 1, 1, 1],  # CNC1 M33_5A: Canto en C, Canto Plano, Biseles, Chaflanes, Cajas, Perforaciones
                                [1, 1, 1, 1, 1, 1],  # CNC2 M33_5B: Canto en C, Canto Plano, Biseles, Chaflanes, Cajas, Perforaciones
                                [1, 1, 1, 1, 1, 1],  # CNC3 M33_5C: Canto en C, Canto Plano, Biseles, Chaflanes, Cajas, Perforaciones
                                [1, 1, 0.8, 1, 1, 1],  # CNC4 M35: Canto en C, Canto Plano, Biseles, Chaflanes, Cajas, Perforaciones
                                [1, 1, 0, 0.3, 1, 0],  # CNC5 M23: Canto en C, Canto Plano, Chaflanes, Cajas
                                [0.6, 1, 0, 0.3, 1, 0],  # CNC6 Bottero: Canto en C, Canto Plano, Chaflanes, Cajas
                                ])

# Parámetros del SOM
num_neurons = len(cnc_caracteristicas) 
learning_rate = 0.1
epochs = 100

som = MiniSom(x=1, y=num_neurons, input_len=data.shape[1], sigma=1.0, learning_rate=learning_rate)
som.random_weights_init(data)

print("Entrenando el SOM...")
for epoch in range(epochs):
    for sample in data:
        som.update(sample, som.winner(sample), epoch, epochs)
print("Entrenamiento completado.")

assignments = np.array([som.winner(d) for d in data])
s
for i, assign in enumerate(assignments):
    cnc_index = assign[1]
    caracteristicas_cnc = cnc_caracteristicas[cnc_index]
    print(f"Zfer {i+1} asignado al CNC {cnc_index+1}")