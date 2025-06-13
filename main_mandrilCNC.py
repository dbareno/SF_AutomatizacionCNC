from data_loader.importer import *
import sys

"""
Script principal para ejecutar diferentes flujos de análisis o auditoría
según la opción enviada por línea de comandos.

Uso desde terminal:
    python main.py AnalisisMandril
"""


def main(opcion):
    if opcion == "AnalisisMandril":
        # Instancia del analizador de mandril de la CNC
        self_analisis_mandril = AnalizadorOperacionCNC()

        # Ejecutar análisis de cambios de estado del mandril
        self_analisis_mandril.analizar(
            fecha_inicio="2025-04-29 15:31:00", fecha_fin="2025-04-29 16:28:00"
        )

        # Analizar duraciones individuales de mecanizados
        self_analisis_mandril.analizar_duracion_mecanizados(
            fecha_inicio="2025-04-29 15:31:00", fecha_fin="2025-04-29 16:28:00"
        )

        # Mostrar resumen de tiempos de espera y mecanizado
        self_analisis_mandril.resumen()
        self_analisis_mandril.resumen_mecanizados()


if __name__ == "__main__":
    # Captura la opción desde línea de comandos
    if len(sys.argv) < 2:
        print(
            "Debes proporcionar una opción. Ejemplo:\n   python main.py AnalisisMandril"
        )
        sys.exit(1)

    opcion = sys.argv[1]
    main(opcion)
