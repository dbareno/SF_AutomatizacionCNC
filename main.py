from data_loader.importer import *

def main(opcion):
    if opcion == "ConsultaMecanizados":
        self = ArchivosMecanizado()
        ArchivosMecanizado.ejecutar_lectura_mecanizados(self)
    
if __name__ == "__main__":
    opcion = sys.argv[1]
    main(opcion)