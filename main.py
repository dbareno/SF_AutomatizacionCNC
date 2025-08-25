from data_loader.importer import *
import os
import sys
import pandas as pd

"""
Script principal para ejecutar distintas funcionalidades de automatización CNC:

Opciones disponibles:
- ConsultaMecanizados: Analiza archivos sin programar, alinea y transforma piezas para máquina 33.5.
- Topes23: Similar a lo anterior, pero para máquina 23 (TopesLateralesM23).
- WIP: Ejecuta el auditor de WIP CNC y genera alertas si hay tiempo insuficiente.
- WIPPC: Ejecuta análisis de tiempos de mecanizado en el plan de corte.
"""

resultados = []  # Lista para guardar errores de transformación si el error > 100


def main(opcion):
    if opcion == "ConsultaMecanizados":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = self_buscador_archivos.ejecutar_lectura_mecanizados()

        df_rutas = BuscadorDXF(sin_programar).obtener_ruta_dxf()

        # Paso 1: Alinear con DXF_Vidrio_Lateral
        for ruta in df_rutas["RUTA"]:
            try:
                vidrio = f"\\{ruta}"
                alineador = DXF_Vidrio_Lateral(vidrio)
                alineador.alinear_vidrio()
            except Exception as e:
                print(f"Error alineando {ruta}: {e}")

        # Paso 2: Aplicar transformaciones y guardar
        ruta_out = r"\\192.168.2.2\cnc-revisados\automatizacion_topes\EXT2"
        for ruta in df_rutas["RUTA"]:
            try:
                ruta = f"\\{ruta}"
                transform = CalcularTransformaciones(ruta, maquina="33.5")
                theta_opt, tx_opt, ty_opt, error_final = transform.calcular_minimos()

                if error_final < 100:
                    mover = MoverCristal()
                    nombre_archivo = os.path.basename(ruta)
                    ruta_salida = os.path.join(ruta_out, nombre_archivo)
                    mover.transformar_dxf_2d(
                        ruta, ruta_salida, theta_opt, tx_opt, ty_opt
                    )
                else:
                    resultados.append(
                        {
                            "theta_opt": theta_opt,
                            "tx_opt": tx_opt,
                            "ty_opt": ty_opt,
                            "error_final": error_final,
                        }
                    )
            except Exception as e:
                print(f"Error transformando {ruta}: {e}")

        # Guardar errores de transformación
        df_resultados = pd.DataFrame(resultados)
        df_resultados.to_excel("resultados_transformaciones.xlsx", index=False)

    elif opcion == "Topes23":
        self_buscador_archivos = ArchivosMecanizado()
        sin_programar = self_buscador_archivos.ejecutar_lectura_mecanizados()
        print("Encontrando archivos sin programar...")

        df_rutas = BuscadorDXF(sin_programar).obtener_ruta_dxf()

        # Paso 1: Alinear usando TopesLateralesM23
        for ruta in df_rutas["RUTA"]:
            try:
                vidrio = f"\\{ruta}"
                alineador = TopesLateralesM23(vidrio)
                alineador.alinear_vidrio()
            except Exception as e:
                print(f"Error alineando {ruta}: {e}")

        # Paso 2: Aplicar transformaciones para máquina 23
        ruta_out = r"\\192.168.2.2\cnc-revisados\PROGRAMACION CNC\TOPES 23\EXT2"
        for ruta in df_rutas["RUTA"]:
            try:
                ruta = f"\\{ruta}"
                transform = CalcularTransformaciones(ruta, maquina="23")
                theta_opt, tx_opt, ty_opt, error_final = transform.calcular_minimos()

                if error_final < 100:
                    mover = MoverCristal()
                    nombre_archivo = os.path.basename(ruta)
                    ruta_salida = os.path.join(ruta_out, nombre_archivo)
                    mover.transformar_dxf_2d(
                        ruta, ruta_salida, theta_opt, tx_opt, ty_opt
                    )
                else:
                    resultados.append(
                        {
                            "theta_opt": theta_opt,
                            "tx_opt": tx_opt,
                            "ty_opt": ty_opt,
                            "error_final": error_final,
                        }
                    )
            except Exception as e:
                print(f"Error transformando {ruta}: {e}")

    elif opcion == "WIP":
        # Ejecuta auditor de WIP CNC (tiempos de pintura y paquete)
        wip_cnc = AuditorWipCnc()
        wip_cnc.ejecutar()

    elif opcion == "WIPPC":
        # Ejecuta auditor de piezas programadas para corte (plan de corte)
        wip_plan_corte = WipPlanCorte()
        wip_plan_corte.ejecutar()
    
    elif opcion == "ALERTA_PUESTA_PUNTO_CNC": 
        """
        Ejecución de alerta para puesta a punto CNC
        1. Revisa si hay inactividad 10 min al inicio del turno
        2. Envía alerta por whatsapp 15 minutos depues del inicio de turno
        """
        # Ejecuta el script de graficar actividad
        graficar_actividad = GraficadorActividadTurno()
        graficar_actividad.ejecutar_puesta_punto()
    
    elif opcion == "SUBIR_INACTIVIDAD":
        """
        Ejecución de alerta para subida de inactividad
        1. Actualiza cada hora la base de datos de la powerapp de inactividad CNC
        2. Analiza para evitar registros duplicados
        """
        # Ejecuta el script de graficar actividad
        graficar_actividad = GraficadorActividadTurno()
        graficar_actividad.ejecutar(False,False)
    
    elif opcion == "ALERTA_FIN_TURNO":
        """
        Ejecución de alerta para fin de turno CNC
        1. Resumen de tiempos de puesta apunto y cierre de inactividades
        2. Se ejecuta 1 hora antes del fin de turno
        """
        # Ejecuta el script de graficar actividad
        graficar_actividad = GraficadorActividadTurno()
        graficar_actividad.ejecutar(False,True)


    else:
        print(f"Opción no válida: {opcion}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Debes ingresar una opción. Ejemplo:")
        print("python main.py ConsultaMecanizados")
        sys.exit(1)

    opcion = sys.argv[1]
    main(opcion)
