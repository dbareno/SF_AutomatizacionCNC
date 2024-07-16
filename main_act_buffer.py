import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utilities.sql_utilities import SqlUtilities
import pandas as pd

base_datos=pd.read_excel('data_loader/SF_Tabla_BufferCNC.xlsx')
# Escritura de registros en DB con lectura de sticker
sticker = (
    "todos los registros que se puedan adquirir desde el sticker capturados como DF?"
)

if sticker["MAQ"]:  # Evaluar si está presente la banda negra que indica mecanizado
    orden = sticker["Orden"]
    clave_modelo = sticker["CLAVE_MODELO"]
    query = "SELECT ORDEN, ZFER, DATE_NOTIF FROM VW_CAMBIOESTADO ORDER BY DATE_NOTIF DESC"
    data_cambio_estado = SqlUtilities.get_database_com(query)

    for element in data_cambio_estado:
        if data_cambio_estado["ORDEN"] == orden:
            zfer = data_cambio_estado["ZFER"]
        else:
            print("No hay elementos que coincidan con la orden registrada")

    query = "SELECT * FROM SF_TiemposMecanizado_ZFER"
    consulta_zfer = SqlUtilities.get_database_sf(query)
    for elemento in consulta_zfer:
        if (consulta_zfer["ZFER"] == zfer) and (consulta_zfer["ClaveModelo"] == clave_modelo):
            clase = consulta_zfer["Material"]
            largo = consulta_zfer["Largo"]
            ancho = consulta_zfer["Ancho"]
            area = consulta_zfer["Area"]
            perimetro = consulta_zfer["Perimetro"]
            perimetro_caja = 0 #No existe aún
            partshort = consulta_zfer["Parte"]
            chaflan = consulta_zfer["C_Chaflan"]
            caja = consulta_zfer["C_Caja"]
            bisel = consulta_zfer["C_Bisel"]
            brilloc = consulta_zfer["C_BrilloC"]
            brillop = consulta_zfer["C_BrilloP"]
            cantoc = consulta_zfer["C_CantoC"]
            cantop = consulta_zfer["C_CantoP"]
            notch = 0 #no existe aún
            perforaciones = 0 #no existe aún
            query = """I N S E R T INTO SF_Tabla_BufferCNC (Orden, ZFER, CLAVE_MODELO, CLASE, LARGO, ANCHO, Area,
                    Perimetro, PerimetroCaja, PartShort, C_Chaflan, C_Caja, C_Bisel, C_BrilloC, C_BrilloP,
                    C_CantoC, C_CantoP, C_Notch, C_Perforaciones)
                    VALUES ("{orden}", "{zfer}", "{clave_modelo}", "{clase}", "{largo}", "{ancho}", "{area}", "{perimetro}", "{perimetro_caja}", 
                    "{partshort}", "{chaflan}", "{caja}", "{bisel}", "{brilloc}", "{brillop}",
                    "{cantoc}", "{cantop}", "{notch}", "{perforaciones}")"""
            SqlUtilities.get_database(query)


# Eliminar registros en DB con consulta de SAP

query = "SELECT PEDIDO, ZFER, TIPO_NOTIF, PTO_TRABAJO, DATE_NOTIF FROM VW_CAMBIOESTADO WHERE TIPO_NOTIF = 'APROBADO' AND PTO_TRABAJO = '02CNC'"
data_cambio_estado = SqlUtilities.get_database_com(query)


#verificar si todos los lites asignados a una cnc fueron mecanizados o no
lites_mecanizados = base_datos.groupby('CNC')['MEC'].apply(lambda x: (x == 1).all())
cnc_terminadas = lites_mecanizados[lites_mecanizados].index.tolist() #retorna los elementos con true

def asignar_zfers(grupo):
    # Obtener los números de 'col3' donde 'col2' es igual a 1
    zfers_asignados = grupo.loc[grupo['MEC'] == 1, 'ZFER'].tolist()
    return pd.Series([zfers_asignados], index=['zfers Asignados'])

# Agrupar por 'CNC' y aplicar la función definida
resultado = base_datos.groupby('CNC').apply(asignar_zfers)


for element in data_cambio_estado: #Borrar para cnc_terminadas
    try:
        zfer_salida = data_cambio_estado['ZFER']
        query = "D E L E T E FROM SF_Tabla_BufferCNC WHERE ZFER = '{zfer_salida}'"
        cnc_output = SqlUtilities.get_database_sf(query)
    except:
        print("No hay lites a eliminar de la base de datos")
