import numpy as np
from minisom import MiniSom
import pandas as pd

# Datos de ejemplo (características de los lotes)
data = np.array([[1, 0, 1, 1],  # Lote 1: Chaflán, Canto plano, Pieza grande
                 [0, 1, 0, 0],  # Lote 2: Bisel
                 [1, 1, 0, 1],  # Lote 3: Chaflán, Bisel, Pieza grande
                 [0, 0, 1, 0],  # Lote 4: Canto plano
                 [1, 0, 0, 1],  # Lote 5: Chaflán, Pieza grande
                 [0, 1, 1, 0],  # Lote 6: Bisel, Canto plano
                 [1, 1, 1, 0],  # Lote 7: Chaflán, Bisel, Canto plano
                 [0, 1, 0, 1],  # Lote 8: Bisel, Pieza grande
                 [1, 0, 1, 0],  # Lote 9: Chaflán, Canto plano
                 [1, 0, 1, 0],  # Lote 10: Chaflán, Canto plano
                 [1, 0, 1, 0],  # Lote 11: Chaflán, Canto plano
                 [0, 0, 0, 1]]) # Lote 12: Pieza grande

# Características de cada CNC (por ejemplo, [Chaflán, Canto plano, Pieza grande])
cnc_caracteristicas = np.array([[1, 1, 0],  # CNC 1: Chaflán, Canto plano
                                [1, 0, 1],  # CNC 2: Chaflán, Pieza grande
                                [0, 1, 1],  # CNC 3: Pieza grande
                                [1, 0, 1],
                                [1, 0, 0],
                                [0, 1, 0],
                                # ... (otros CNCs) ...
                                ])

# Parámetros del SOM
num_neurons = len(cnc_caracteristicas)  # Ahora tenemos 6 CNCs
learning_rate = 0.1
epochs = 100

# Inicializar el mapa de Kohonen
som = MiniSom(x=1, y=num_neurons, input_len=data.shape[1], sigma=1.0, learning_rate=learning_rate)

# Inicializar los pesos aleatoriamente
som.random_weights_init(data)

# Entrenar el SOM
print("Entrenando el SOM...")
for epoch in range(epochs):
    for sample in data:
        som.update(sample, som.winner(sample), epoch, epochs)
print("Entrenamiento completado.")

# Asignar cada lote a un CNC
assignments = np.array([som.winner(d) for d in data])

# Imprimir la asignación de lotes a CNCs
for i, assign in enumerate(assignments):
    cnc_index = assign[1]
    caracteristicas_cnc = cnc_caracteristicas[cnc_index]
    print(f"Lote {i+1} asignado al CNC {cnc_index+1} (Características CNC: {caracteristicas_cnc})")