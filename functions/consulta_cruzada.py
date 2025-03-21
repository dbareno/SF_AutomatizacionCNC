from functions.sql_utilities import SqlUtilities
import pandas as pd


query_dxf = """
            SELECT MATERIAL, POSICION, DOCUMENTO, RUTA 
            FROM ODATA_ZFER_RUTAS_DXF DXF WITH(NOLOCK)

            WHERE  
                        DXF.RUTA NOT LIKE '%Corte PC%' 
                        AND DXF.DOCUMENTO NOT LIKE '%PU%' 
                        AND DXF.DOCUMENTO NOT LIKE '%PC%' 
                        AND DXF.ALTERNATIVA = 1 
                        AND DXF.POSICION NOT LIKE '%05'
                        AND BOM.TEXTO1 LIKE 'MECANIZAR%'
            """

df_dxf = SqlUtilities.get_database_sap(query_dxf)

query_afvc = """
            SELECT NumHojaRuta, ClaveModelo
            FROM ODATA_AFVC_HROrdenes_Posiciones WITH (NOLOCK)
            """

df_hoja_ruta = SqlUtilities.get_database_sap(query_afvc)

query_afko = """
            SELECT Material, 

            """