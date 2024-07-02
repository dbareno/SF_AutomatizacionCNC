import json


class TxtUtilities:

    def __init__(self):
        self.nombre_archivo='data_loader/state.txt'

    def leer_archivo(self):
        try:
            with open(self.nombre_archivo, 'r') as archivo:
                self.contenido = archivo.read()
                return self.contenido
        except FileNotFoundError:
            print(f"El archivo '{self.nombre_archivo}' no existe.")
            return None
        
    def modificar_valor(self, cnc_nombre, nuevo_valor):
        try:
            cnc_dict = json.loads(self.contenido)
            cnc_dict[cnc_nombre] = nuevo_valor
            return json.dumps(cnc_dict)
        except json.JSONDecodeError:
            print("Error al decodificar el contenido del archivo.")

    def reescribir_archivo(self, nuevo_contenido):
        try:
            with open(self.nombre_archivo, 'w') as archivo:
                archivo.write(nuevo_contenido)
                print(f"Archivo '{self.nombre_archivo}' modificado correctamente.")
        except PermissionError:
            print(f"No se puede escribir en el archivo '{self.nombre_archivo}'. Permiso denegado.")

    def valor_elemento(self):

        estado = json.loads(self.contenido)  # Decodifica el contenido como un diccionario
        return estado

