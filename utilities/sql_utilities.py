import sqlalchemy
import pyodbc
import os
import sys
import pandas as pd



class SqlUtilities:
    def connect_sql(credenciales: dict):

        server_c = '192.168.2.188'
        db_c = 'Sensores'
        driver_c = 'SQL Server'
        user_c = 'Mantenimiento'
        password_c = '@GPgl4$$2024'

        # Conexión SQL para recibir datos
        conn = pyodbc.connect(
            f"Driver={driver_c};"
            f"Server={server_c};"
            f"Database={db_c};"
            f"UID={user_c};"
            f"PWD={password_c};"
            "Trusted_Connections=yes"
        )

        # Conexión SQL para enviar datos
        connection_url = sqlalchemy.URL.create(
            "mssql+pyodbc",
            username=user_c,
            password=password_c,
            host=server_c,
            database=db_c,
            port=1433,
            query={
                "driver": driver_c,
                "TrustServerCertificate": "yes",
            },
        )
        engine = sqlalchemy.create_engine(connection_url)
        connection = engine.connect()
        return conn

    def get_database(query: str):
        ruta_ejecutable = sys.argv[0]
        carpeta_actual = os.path.dirname(os.path.abspath(ruta_ejecutable))
        ruta_archivo = os.path.join(carpeta_actual, 'data_loader', 'datosplanta.env')
        conn = SqlUtilities.connect_sql(ruta_archivo)
        bd = pd.read_sql(sql=query, con=conn)
        return bd

    def get_database_sf(query: str):
        ruta_ejecutable = sys.argv[0]
        carpeta_actual = os.path.dirname(os.path.abspath(ruta_ejecutable))
        ruta_archivo = os.path.join(carpeta_actual, 'data_loader', 'datos_sf.env')
        conn = SqlUtilities.connect_sql(ruta_archivo)
        bd = pd.read_sql(sql=query, con=conn)
        return bd
    
    def get_database_com(query: str):
        ruta_ejecutable = sys.argv[0]
        carpeta_actual = os.path.dirname(os.path.abspath(ruta_ejecutable))
        ruta_archivo = os.path.join(carpeta_actual, 'data_loader', 'datos_com.env')
        conn = SqlUtilities.connect_sql(ruta_archivo)
        bd = pd.read_sql(sql=query, con=conn)
        return bd
    