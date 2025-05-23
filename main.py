from data_loader.importer import *

resultados = []
def main(opcion):
    if opcion == "ConsultaMecanizados":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = ArchivosMecanizado.ejecutar_lectura_mecanizados(self_buscador_archivos)    
        df_rutas = BuscadorDXF.obtener_ruta_dxf(self= BuscadorDXF(sin_programar))
        
        
        for ruta in df_rutas['RUTA']:
            try:
                vidrio = f"\{ruta}"
                alineador = DXF_Vidrio_Lateral(vidrio)
                alineador.alinear_vidrio()
            except Exception as e:
                print(f"error {e}")
            
        ruta_out = r"\\192.168.2.2\cnc-revisados\automatizacion_topes\EXT2"

        
        for ruta in df_rutas['RUTA']:
            try:
                ruta = f"\{ruta}"
                transform = CalcularTransformaciones(ruta, maquina = '33.5')
                theta_opt, tx_opt, ty_opt, error_final = transform.calcular_minimos()
                if error_final < 100:   
                    mover = MoverCristal()
                    nombre_archivo = os.path.basename(ruta)
                    ruta_salida = os.path.join(ruta_out, nombre_archivo)
                    mover.transformar_dxf_2d(ruta, ruta_salida, theta_opt, tx_opt, ty_opt)
        
                else:
                    fila_resultado = {
                        'theta_opt': theta_opt,
                        'tx_opt': tx_opt,
                        'ty_opt': ty_opt,
                        'error_final': error_final
                    }
                    resultados.append(fila_resultado)
            except Exception as e:
                print(f"Error {e}")


        df_resultados = pd.DataFrame(resultados)   
        df_resultados.to_excel("resultados_transformaciones.xlsx", index=False)



    elif opcion == "Topes23":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = ArchivosMecanizado.ejecutar_lectura_mecanizados(self_buscador_archivos)    
        print("encontrando archivos sin programar")
        df_rutas = BuscadorDXF.obtener_ruta_dxf(self= BuscadorDXF(sin_programar))
        
        for ruta in df_rutas['RUTA']:
            try:
                vidrio = f"\{ruta}"
                alineador = TopesLateralesM23(vidrio)
                alineador.alinear_vidrio()
            except Exception as e:
                print(f"error {e}")
            
        ruta_out = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\TOPES 23\EXT2"
        for ruta in df_rutas['RUTA']:
            try:
                ruta = f"\{ruta}"
                transform = CalcularTransformaciones(ruta, maquina = '23')
                theta_opt, tx_opt, ty_opt, error_final = transform.calcular_minimos()
                if error_final < 100:   
                    mover = MoverCristal()
                    nombre_archivo = os.path.basename(ruta)
                    ruta_salida = os.path.join(ruta_out, nombre_archivo)
                    mover.transformar_dxf_2d(ruta, ruta_salida, theta_opt, tx_opt, ty_opt)
        
                else:
                    fila_resultado = {
                        'theta_opt': theta_opt,
                        'tx_opt': tx_opt,
                        'ty_opt': ty_opt,
                        'error_final': error_final
                    }
                    resultados.append(fila_resultado)
            except Exception as e:
                print(f"Error {e}")
    
    elif opcion == 'WIP':
        wip_cnc = AuditorWipCnc()
        wip_cnc.ejecutar()
                   

        
if __name__ == "__main__":
    opcion = sys.argv[1]
    main(opcion)