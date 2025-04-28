from data_loader.importer import *

def main(opcion):
    if opcion == "AnalisisMandril":
        self_analisis_mandril = AnalizadorOperacionCNC()
        self_analisis_mandril.analizar(fecha_inicio='2025-04-07', fecha_fin=None)
        self_analisis_mandril.analizar_duracion_mecanizados(fecha_inicio='2025-04-07', fecha_fin=None)
        self_analisis_mandril.resumen()
        self_analisis_mandril.resumen_mecanizados()

if __name__ == "__main__":
    opcion = sys.argv[1]
    main(opcion)