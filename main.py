from data_loader.importer import *

resultados = []
def main(opcion):
    if opcion == "ConsultaMecanizados":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = ArchivosMecanizado.ejecutar_lectura_mecanizados(self_buscador_archivos)    
        df_rutas = BuscadorDXF.obtener_ruta_dxf(self= BuscadorDXF(sin_programar))
        
        """for ruta in df_rutas['RUTA']:
            vidrio = f"\{ruta}"
            alineador = DXF_Vidrio_Lateral(vidrio)
            alineador.alinear_vidrio()
            """
        ruta_out = r"\\192.168.2.2\cnc-revisados\automatizacion_topes"

        for ruta in df_rutas['RUTA']:
            ruta = f"\{ruta}"
            transform = CalcularTransformaciones(ruta)
            theta_opt, tx_opt, ty_opt, error_final = transform.calcular_minimos()
            mover = MoverCristal()
            nombre_archivo = os.path.basename(ruta)
            ruta_salida = os.path.join(ruta_out, nombre_archivo)
            mover.transformar_dxf_2d(ruta, ruta_salida, theta_opt, tx_opt, ty_opt)
            #mover.combinar_dxf(r"data_loader\topes mesa v1.dxf", r"data_loader\mi_dibujo_transformado.dxf", r"data_loader\mi_dibujo_transformado.dxf" )
            fila_resultado = {
                'theta_opt': theta_opt,
                'tx_opt': tx_opt,
                'ty_opt': ty_opt,
                'error_final': error_final
            }
            resultados.append(fila_resultado)
    
        df_resultados = pd.DataFrame(resultados)   
        df_resultados.to_excel("resultados_transformaciones.xlsx", index=False)

if __name__ == "__main__":
    opcion = sys.argv[1]
    main(opcion)