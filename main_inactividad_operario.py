import tkinter as tk
from utilities.sql_utilities import SqlUtilities
import warnings


warnings.filterwarnings("ignore")


def actualizar_color(color_semaforo):

    if color_semaforo == "rojo":
        canvas.itemconfig(semaforo_oval, fill="red")
    elif color_semaforo == "amarillo":
        canvas.itemconfig(semaforo_oval, fill="yellow")
    elif color_semaforo == "verde":
        canvas.itemconfig(semaforo_oval, fill="green")
    elif color_semaforo == "gris":
        canvas.itemconfig(semaforo_oval, fill="gray")


bottero = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_BOTTERO_Corriente_Mandril"
)

m23 = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_23_Corriente_Mandril"
)
m33_5a = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5A_Corriente_Mandril"
)
m33_5b = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5B_Corriente_Mandril"
)
m33_5c = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_33_5C_Corriente_Mandril"
)
m35 = SqlUtilities.get_database(
    query="SELECT CASE WHEN DATO > 0 THEN 1 ELSE 0 END AS DATO FROM CNC_Master_35_Corriente_Mandril"
)


verde = 2
amarillo = 3
rojo = 5
estados = [verde, amarillo, rojo]

for estado in estados:

    cnc_temp = m35.tail(estado) #escribir en ().tail(estado) el nombre de la base de datos a utilizar
    print(cnc_temp)

    if cnc_temp["DATO"].any() and estado == verde:
        color_semaforo = "verde"

    elif (not cnc_temp["DATO"].any()) and estado == amarillo:
        color_semaforo = "amarillo"

    elif (not cnc_temp["DATO"].any()) and estado == rojo:
        color_semaforo = "rojo"


# Crear ventana
ventana = tk.Tk()
ventana.overrideredirect(True)  # No mostrar botones de minimizar/cerrar
ventana.title("Semáforo inactividad")
ventana.attributes("-topmost", True)
ancho_pantalla = ventana.winfo_screenwidth()
alto_pantalla = ventana.winfo_screenheight()
x_pos = ancho_pantalla - 75
y_pos = alto_pantalla - 75
ventana.geometry(f"+{x_pos}+{y_pos}")

# Variable para controlar el estado del semáforo
canvas = tk.Canvas(ventana, width=75, height=75)
canvas.pack()
semaforo_oval = canvas.create_oval(0, 0, 75, 75, fill="gray")
try:
    actualizar_color(color_semaforo)
except:
    actualizar_color(color_semaforo="verde")

ventana.after((50 * 1000), ventana.destroy)
ventana.mainloop()
