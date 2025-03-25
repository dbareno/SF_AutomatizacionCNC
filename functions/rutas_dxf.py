from functions.sql_utilities import SqlUtilities

class BuscadorDXF():
      
    def __init__(self, bd_zfer):
        self.bd_zfer = bd_zfer["ZFER"]

    def obtener_ruta_dxf(self):

            self.lista_zfer = self.bd_zfer.tolist()
            lista_query_zfer = ", ".join(str(mat) for mat in self.lista_zfer)

            query = f"""
                        WITH cte AS (
                            SELECT 
                                MATERIAL, 
                                RUTA,
                                ROW_NUMBER() OVER (PARTITION BY MATERIAL ORDER BY RUTA) AS rn
                            FROM [dbo].[ODATA_ZFER_RUTAS_DXF]
                            WHERE MATERIAL IN ({lista_query_zfer})
                            AND RUTA NOT LIKE '%Corte PC%'
                            AND DOCUMENTO NOT LIKE '%PU%'
                            AND DOCUMENTO NOT LIKE '%PC%'
                        )
                        SELECT MATERIAL, RUTA
                        FROM cte
                        WHERE rn = 50;
                    """

            df_rutas = SqlUtilities.get_database_sap(query)
            return df_rutas