import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utilities.sql_utilities import SqlUtilities
import pandas as pd

base_datos = pd.read_excel("data_loader/SF_Tabla_BufferCNC.xlsx")
# Escritura de registros en DB con lectura de sticker
sticker = (
    "todos los registros que se puedan adquirir desde el sticker capturados como DF?"
)

if sticker["MAQ"]:  # Evaluar si está presente la banda negra que indica mecanizado
    orden = sticker["Orden"]
    clave_modelo = sticker["CLAVE_MODELO"]
    query = (
        "SELECT ORDEN, ZFER, DATE_NOTIF FROM VW_CAMBIOESTADO ORDER BY DATE_NOTIF DESC"
    )
    data_cambio_estado = SqlUtilities.get_database_com(query)

    for element in data_cambio_estado:
        if data_cambio_estado["ORDEN"] == orden:
            zfer = data_cambio_estado["ZFER"]
        else:
            print("No hay elementos que coincidan con la orden registrada")

    query = "SELECT * FROM SF_TiemposMecanizado_ZFER"
    consulta_zfer = SqlUtilities.get_database_sf(query)
    for elemento in consulta_zfer:
        if (consulta_zfer["ZFER"] == zfer) and (
            consulta_zfer["ClaveModelo"] == clave_modelo
        ):
            zfer_clave_modelo = str(orden) + str(zfer) + clave_modelo
            clase = consulta_zfer["Material"]
            largo = consulta_zfer["Largo"]
            ancho = consulta_zfer["Ancho"]
            area = consulta_zfer["Area"]
            perimetro = consulta_zfer["Perimetro"]
            perimetro_caja = 0  # No existe aún
            partshort = consulta_zfer["Parte"]
            chaflan = consulta_zfer["C_Chaflan"]
            caja = consulta_zfer["C_Caja"]
            bisel = consulta_zfer["C_Bisel"]
            brilloc = consulta_zfer["C_BrilloC"]
            brillop = consulta_zfer["C_BrilloP"]
            cantoc = consulta_zfer["C_CantoC"]
            cantop = consulta_zfer["C_CantoP"]
            notch = 0  # no existe aún
            perforaciones = 0  # no existe aún
            query = """I N S E R T INTO SF_Tabla_BufferCNC (Orden, ZFER, CLAVE_MODELO, ZFER_CLAVE_MODELO CLASE, LARGO, ANCHO, Area,
                    Perimetro, PerimetroCaja, PartShort, C_Chaflan, C_Caja, C_Bisel, C_BrilloC, C_BrilloP,
                    C_CantoC, C_CantoP, C_Notch, C_Perforaciones)
                    VALUES ("{orden}", "{zfer}", "{clave_modelo}", "{zfer_clave_modelo}" "{clase}", "{largo}", "{ancho}", "{area}", "{perimetro}", "{perimetro_caja}", 
                    "{partshort}", "{chaflan}", "{caja}", "{bisel}", "{brilloc}", "{brillop}",
                    "{cantoc}", "{cantop}", "{notch}", "{perforaciones}")"""
            SqlUtilities.get_database(query)

base_datos["zfer_clave_modelo"] = (
    base_datos["Orden"].astype(str)
    + base_datos["ZFER"].astype(str)
    + base_datos["CLAVE_MODELO"]
)  # borrar cuando se actualice usando stickers en db

# Eliminar registros en DB con consulta de SAP

query = "SELECT PEDIDO, ZFER, TIPO_NOTIF, PTO_TRABAJO, DATE_NOTIF FROM VW_CAMBIOESTADO WHERE TIPO_NOTIF = 'APROBADO' AND PTO_TRABAJO = '02CNC'"
data_cambio_estado = SqlUtilities.get_database_com(query)


# verificar si todos los lites asignados a una cnc fueron mecanizados o no
cnc_todos_mecanizados = base_datos.groupby("CNC")["MEC"].apply(lambda x: (x == 1).all())
id_cnc_terminadas = cnc_todos_mecanizados[
    cnc_todos_mecanizados
].index.tolist()  # retorna los elementos con true

# dataframe con todos los elementos de las cnc completamente mecanizados
df_mecanizados_completos = base_datos[base_datos["CNC"].isin(id_cnc_terminadas)]
id_a_eliminar = df_mecanizados_completos["zfer_clave_modelo"].tolist()
id_a_eliminar = ", ".join(f"'{id}'" for id in id_a_eliminar)

query = (
    f""" D E L E T E FROM SF_BufferCNC WHERE zfer_clave_modelo in ({id_a_eliminar})"""
)
#SqlUtilities.get_database_sf(query)

def asignar_zfers_done_list(grupo):
    # Obtener los números de 'col3' donde 'col2' es igual a 1
    zfers_asignados = grupo.loc[grupo["MEC"] == 1, "ZFER"].tolist()
    return pd.Series([zfers_asignados], index=["zfers Asignados"])


# Agrupar por 'CNC' y aplicar la función definida
done_list = base_datos.groupby("CNC").apply(asignar_zfers_done_list)





query = """
UPDATE SF_Tabla_BufferCNC
SET CNC = 0
FROM SF_Tabla_BufferCNC
JOIN SF_CNC_Activas ON SF_Tabla_BufferCNC.CNC = SF_CNC_Activas.CNC
WHERE SF_CNC_Activas.ACTIVA = FALSE;
"""
#SqlUtilities.get_database_sf(query)

    