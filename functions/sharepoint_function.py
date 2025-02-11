from office365.runtime.auth.user_credential import UserCredential
from office365.sharepoint.client_context import ClientContext
from office365.sharepoint.files.file import File
import pandas as pd
from io import BytesIO
import json

class SharePointConnector():
    
    def __init__(self):
        with open('data_loader\datos_sharepoint.json', 'r') as file:
            credentials = json.load(file)
        self.url = credentials["url"]
        self.username = credentials["username"]
        self.password = credentials["password"]
        self.name_hoja = credentials["name_hoja"]

    def sharepoint_f(self):
        try:
            
            # Divide la URL en partes usando '/' como delimitador
            parts = self.url.split('/')
            sharepoint_url='/'.join(parts[:3])
            site_url = sharepoint_url +'/'+ '/'.join(parts[3:5])
            
            # Encuentra la posición de '?web'
            query_position = self.url.find('?web')
            
            # Si '?web' no se encuentra, toma toda la URL
            if query_position == -1:
                query_position = len(self.url)
            
            # Divide la URL en partes usando '/' como delimitador hasta antes de '?web'
            parts = self.url[:query_position].split('/')
            
            relative_url='/'+'/'.join(parts[3:])
                    
            
            # Autenticación
            ctx = ClientContext(site_url).with_credentials(UserCredential(self.username, self.password))
            
            
            # Descargar archivo
            
            response = File.open_binary(ctx, relative_url)
            
            bytes_file_obj = BytesIO(response.content)
            
            
            if self.name_hoja==None:
                df = pd.read_excel(bytes_file_obj)
            else:
                # Leer el archivo Excel en un DataFrame de pandas
                df = pd.read_excel(bytes_file_obj,self.name_hoja)
        
            # Mostrar el contenido del DataFrame
            # print(df)
            return df
        except Exception as e:
            print(f"Error al descargar o leer el archivo: {e}")


            

     



 


    



