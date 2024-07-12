import datetime as dt
import os
import sys
#from src.interfaz.gui import AppHornoComplex
from src.interfaz.gui_v2 import AppHornoComplex
from src.logica.logica import Logica
#from src.data.connect import conn
inactividad = './src/data/inactividad.txt'
productividad = './src/data/productividad.txt'

logica = Logica(inactividad,productividad)

def main():

    app = AppHornoComplex(
        logo='./src/interfaz/logo_sglass blanco.png', 
        title='SIMULADOR DISTRIBUCIÓN M33_5A',
        width =1920,
        height=1080,
        M33_5A = './src/interfaz/M33_5A.png',
        P_OK = './src/interfaz/P_OK.png',
        P_NOOK = './src/interfaz/P_NO OK.png',
        rojo =  './src/interfaz/rojo.png',
        amarillo ='./src/interfaz/amarillo.png',
        verde = './src/interfaz/verde.png',
        apagado='./src/interfaz/apagado.png',
        logica=logica
        )
    window = app.window
    app.ejecutar(window)

if __name__ == "__main__":
    main()