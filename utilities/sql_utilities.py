from sqlalchemy import text
import sqlalchemy
import pyodbc
import struct
import warnings
from dotenv import dotenv_values
import time
import os
import pandas as pd


class SqlUtilities:
    def connect_sql(credenciales: dict):
        # Credeciales base de datos
        credenciales = dotenv_values(credenciales)
        # print(credenciales)

        server_c = credenciales["SERVER"]
        db_c = credenciales["DB"]
        driver_c = credenciales["DRIVER"]
        user_c = credenciales["USER"]
        password_c = credenciales["PASSWORD"]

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
        credenciales = r"data_loader/datosplanta.env"
        conn = SqlUtilities.connect_sql(credenciales)
        bd = pd.read_sql(sql=query, con=conn)
        return bd
