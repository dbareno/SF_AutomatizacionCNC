from utilities.sql_utilities import SqlUtilities
import pandas as pd
import warnings

warnings.filterwarnings("ignore")
orden = 10987082
self_sql = SqlUtilities()
zfer = SqlUtilities.get_database_calendar(
f"SELECT ZFER FROM TCAL_CALENDARIO_COLOMBIA_DIRECT WHERE ORDEN = '{orden}'"
)
zfer = zfer.iloc[0]['ZFER']
archivos_dxf  = SqlUtilities.get_database_ing(f"SELECT DOCUMENTO, RUTA FROM ODATA_ZFER_RUTAS_DXF WHERE MATERIAL = '{zfer}'")
archivos_dxf  = archivos_dxf[~archivos_dxf['DOCUMENTO'].str.contains('PU|PC', case=False, na=False)]
archivos_dxf = archivos_dxf.drop_duplicates(subset='DOCUMENTO', inplace= True)


#print(archivos_dxf)