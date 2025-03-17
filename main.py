from data_loader.importer import *

def main(opcion):
    if opcion == "ConsultaMecanizados":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = ArchivosMecanizado.ejecutar_lectura_mecanizados(self_buscador_archivos)    
        df_rutas = BuscadorDXF.obtener_ruta_dxf(self= BuscadorDXF(sin_programar))
        
        for ruta in df_rutas['RUTA']:
            vidrio = f"\{ruta}"
            alineador = DXF_Vidrio_Lateral(vidrio)
            alineador.alinear_vidrio()

if __name__ == "__main__":
    opcion = sys.argv[1]
    main(opcion)