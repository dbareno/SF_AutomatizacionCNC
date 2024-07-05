from utilities.sql_utilities import SqlUtilities
import pandas as pd


class T_secuencia:

    def __init__(self):
        self.query = (
            "SELECT ZFER, PERIMETRO, TIEMPO_MECANIZADO  FROM SF_Tabla_BufferCNC"
        )
        self.buffer_cnc = SqlUtilities.get_database(self.query)
        return self.buffer_cnc

    def tiempo_setup(self, lite_1, lite_2):
        if lite_1["PARTSHORT"] == "PBS" and lite_2["PARTSHORT"] == "PBS":
            self.t_set = 1
        elif (lite_1["PARTSHORT"] == "PBS" and lite_2["PARTSHORT"] == "POS") or (
            lite_1["PARTSHORT"] == "POS" and lite_2["PARTSHORT"] == "PBS"
        ):
            self.t_set = 2
        elif (lite_1["PARTSHORT"] == "POS" and lite_2["PARTSHORT"] == "LT") or (
            lite_1["PARTSHORT"] == "LT" and lite_2["PARTSHORT"] == "POS"
        ):
            self.t_set = 3
        elif (lite_1["PARTSHORT"] == "PBS" and lite_2["PARTSHORT"] == "LT") or (
            lite_1["PARTSHORT"] == "LT" and lite_2["PARTSHORT"] == "PBS"
        ):
            self.t_set = 5
            return self.t_set
    
    def secuencia_lites(self):
        
        if not secuencia:
            for i in len(self.buffer_cnc):
                lite_1
            
            secuencia = [lite_1['ZFER']+lite_2['ZFER']]



        
 
"""
    def tiempo_secuencia(self, lite_1, lite_2):
        if not secuencia:
            secuencia = [lite_1["TIEMPO_MECANIZADO"].value()]
            self.buffer_cnc["SECUENCIA"] = [lite_1["ZFER"]]
        else:
            secuencia = [secuencia + lite_2["TIEMPO MECANIZADO"].value()]

        self.buffer_cnc["SECUENCIA"] = [self.buffer_cnc["SECUENCIA"] + lite_2["ZFER"]]
        self.buffer_cnc["TIMEPO_SECUENCIA"] = secuencia
        return self.buffer_cnc
"""