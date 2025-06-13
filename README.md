# 🏭 Sistema de Automatización CNC – Smart Factory

Este proyecto permite automatizar el procesamiento y transformación de archivos DXF utilizados en procesos CNC, alineando piezas según referencias físicas, generando transformaciones óptimas y auditando el estado de mecanizado (WIP) en tiempo real. Las salidas permiten mejorar la eficiencia del área de programación y prevenir cuellos de botella operativos.

---

## 1. Descripción general

El sistema alinea piezas planas según topes físicos reales (laterales o inferiores), calcula la mejor transformación geométrica mediante optimización no lineal y genera archivos DXF listos para corte. Adicionalmente, audita la cantidad y tipo de piezas pendientes por mecanizar y genera alertas automáticas si los tiempos acumulados están por debajo de umbrales críticos.

---

## 2. Requisitos del sistema

- Python 3.9+
- Librerías necesarias: especificadas en `requirements.txt`
- Acceso a:
  - Carpeta compartida en red donde se alojan DXFs y resultados
  - Servidor SQL con acceso a las tablas de órdenes, mecanizado y planes de corte
  - Servidor MongoDB para registrar alertas
  - Instalación de Tesseract OCR (si se usa el módulo de reconocimiento por imagen)
  - Poppler (si se usa lectura de PDF)

---

## 3. Instalación

```bash
git clone https://github.com/mi-empresa/smartfactory-cnc.git
cd smartfactory-cnc
pip install -r requirements.txt
```


Crear o importar los archivos .env en la carpeta data_loader como en el siguiente ejemplo:

```bash
DB_USER=usuario
DB_PASSWORD=clave
DB_SERVER=servidor
DB_NAME=nombreBD
DB_DRIVER=ODBC Driver 17 for SQL Server

MONGO_HOST=ip:puerto
MONGO_DATABASE=SmartFactory
MONGO_COLLECTION=AlertasWIPCNC
```

Estas variables se consumen desde sql_utilities.py y mongo_connector.py.


## 4. Como usar

```bash
python main.py ConsultaMecanizados

Opciones disponibles:

Opción	Descripción
ConsultaMecanizados	Alinea, transforma y guarda DXFs para la máquina 33.5
Topes23	Alinea, transforma y guarda DXFs ajustados a topes de la máquina 23
WIP	Ejecuta auditoría CNC: tiempo disponible para mecanizado y alerta si es bajo
WIPPC	Calcula los tiempos del plan de corte en el corto plazo (1 día)
```


## 5. Flujo principal (main.py)

El archivo main.py permite ejecutar cualquier flujo definido por palabra clave. También puede ser ejecutado en scripts .bat o en tareas programadas.

Ejemplo de uso:

```bash
python main.py Topes23
```

## 6. Esructura del repositorio

```bash
ESMARTFACTORY-CNC/
├── data_loader/                # Importadores y archivos de configuración (.env)
│   └── importer.py             # Importa clases clave para main
├── functions/                  # Módulos funcionales
│   ├── analisis_tiempos_mecanizado_plan_corte.py
│   ├── auto_topes_laterales_m23.py
│   ├── buscador_archivos_mecanizado.py
│   ├── log_manager.py
│   ├── mongo_connector.py
│   ├── mover_a_topes_laterales.py
│   ├── muestrear_dxf.py
│   ├── sql_utilities.py
│   ├── transform_dxf.py
│   ├── wip_CNC.py
├── main.py                    # Flujo principal por opción
├── main_mandrilCNC.py         # Análisis de ciclos de mandril y esperas anómalas
├── Mecanizado.bat             # Ejecutable rápido para DXFs
├── AuditorWIP.bat             # Ejecutable rápido para auditorías
├── requirements.txt           # Librerías necesarias
├── Git_Colaboracion_Guia.md   # Buenas prácticas para contribuir
```


## 7. Conexiones Externas 

SQL Server: Accede a órdenes, operaciones y planes de corte mediante variables de entorno.

MongoDB: Se usa para registrar y consultar alertas de WIP.

OCR y PDF: Algunos módulos utilizan Tesseract + pdf2image para extraer texto de planos PDF.

## 8. Resultados Generados 

con_archivo_mecanizado.xlsx: Lista de piezas que ya tienen archivo generado.

resultados_transformaciones.xlsx: Piezas que no pudieron alinearse con bajo error.

Archivos DXF transformados: Se guardan en rutas compartidas \\192.168.2.2\....

## 8. Contacto y soporte

Responsable: Diego Bareño

Correo: dbareno@agpglass.com

Si no está disponible, contactar con el equipo de IT.