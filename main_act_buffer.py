import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utilities.sql_utilities import SqlUtilities
import pandas as pd


# Escritura de registros en DB con lectura de sticker
sticker = (
    "todos los registros que se puedan adquirir desde el sticker capturados como DF?"
)

if sticker["MAQ"]:  # Evaluar si está presente la banda negra que indica mecanizado
    op = sticker["op"]
    query = "SELECT ID_CLIENTE, PEDIDO, ZFER FROM VW_CAMBIOESTADO"
    data_cambio_estado = SqlUtilities.get_database_com(query)

    for element in data_cambio_estado:
        if data_cambio_estado["PEDIDO"] == op:
            zfer = data_cambio_estado["ZFER"]
            clave_modelo = data_cambio_estado[""]
        else:
            print("No hay elementos que coincidan con la orden registrada")

    query = "SELECT * FROM SF_TiemposMecanizado_ZFER"
    consulta_zfer = SqlUtilities.get_database_sf(query)
    clase = consulta_zfer["CLASE"]
    largo = consulta_zfer["LARGO"]
    ancho = consulta_zfer["ANCHO"]
    area = consulta_zfer["Area"]
    perimetro = consulta_zfer["Perimetro"]
    partshort = consulta_zfer["PartShort"]
    chaflan = consulta_zfer["C_CHaflan"]
    caja = consulta_zfer["C_Caja"]
    bisel = consulta_zfer["C_Bisel"]
    brilloc = consulta_zfer["C_BrilloC"]
    brillop = consulta_zfer["C_BrilloP"]
    cantoc = consulta_zfer["C_CantoC"]
    cantop = consulta_zfer["C_CantoP"]
    notch = consulta_zfer["C_Notch"]
    perforaciones = consulta_zfer["C_Perforaciones"]
    query = """I N S E R T INTO SF_Tabla_BufferCNC (ZFER, CLASE, LARGO, ANCHO, Area,
            Perimetro, PartShort, C_Chaflan, C_Caja, C_Bisel, C_BrilloC, C_BrilloP,
            C_CantoC, C_CantoP, C_Notch, C_Perforaciones)
            VALUES ("{zfer}", "{clase}", "{largo}", "{ancho}", "{area}", "{perimetro}",
            "{partshort}", "{chaflan}", "{caja}", "{bisel}", "{brilloc}", "{brillop}",
            "{cantoc}", "{cantop}", "{notch}", "{perforaciones}")"""
    SqlUtilities.get_database(query)


# Eliminar registros en DB con consulta de SAP

query = "SELECT PEDIDO, ZFER, TIPO_NOTIF, PTO_TRABAJO, DATE_NOTIF FROM VW_CAMBIOESTADO WHERE TIPO_NOTIF = 'APROBADO' AND PTO_TRABAJO = '02CNC'"
data_cambio_estado = SqlUtilities.get_database_com(query)

for element in data_cambio_estado:
    try:
        zfer_salida = data_cambio_estado['ZFER']
        query = "D E L E T E FROM SF_Tabla_BufferCNC WHERE ZFER = '{zfer_salida}'"
        cnc_output = SqlUtilities.get_database_sf(query)
    except:
        print("No hay lites a eliminar de la base de datos")
