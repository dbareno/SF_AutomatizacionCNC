from functions.sql_utilities import SqlUtilities

"""
Clase para buscar la ruta de archivos DXF asociada a una lista de ZFERs.

Realiza una consulta SQL sobre la tabla [ODATA_ZFER_RUTAS_DXF],
aplicando filtros para excluir rutas de corte y documentos no mecanizables.
"""


class BuscadorDXF:

    def __init__(self, bd_zfer):
        """
        Inicializa el buscador con un DataFrame que contiene la columna 'ZFER'.

        :param bd_zfer: DataFrame con la columna 'ZFER' que indica los materiales a buscar.
        """
        self.bd_zfer = bd_zfer["ZFER"]

    def obtener_ruta_dxf(self):
        """
        Construye una consulta SQL para extraer las rutas DXF válidas
        para los materiales ZFER especificados.
        Aplica filtros para excluir rutas de corte tipo PC y documentos no mecanizables.

        :return: DataFrame con columnas ['MATERIAL', 'RUTA']
        """
        # Convertir lista de ZFERs a formato SQL
        self.lista_zfer = self.bd_zfer.tolist()
        lista_query_zfer = ", ".join(str(mat) for mat in self.lista_zfer)

        # Consulta SQL con CTE y ROW_NUMBER para obtener una ruta por material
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
            WHERE rn > 0;
        """

        # Ejecutar la consulta y retornar resultados
        df_rutas = SqlUtilities.get_database_sap(query)
        return df_rutas
