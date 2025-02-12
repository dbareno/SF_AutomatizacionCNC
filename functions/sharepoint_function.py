from office365.runtime.auth.user_credential import UserCredential
from office365.sharepoint.client_context import ClientContext
from office365.sharepoint.files.file import File
import pandas as pd
import json
from io import BytesIO

class SharePointConnector():
    def obtener_excel_plan_corte():
        try:
            #Cargar credenciales desde el JSON
            with open('data_loader/datos_sharepoint.json', 'r') as file:
                credentials = json.load(file)

            site_url = "https://agpglass.sharepoint.com/sites/EquipoPlaneacinColombia"
            username = credentials["username"]
            password = credentials["password"]

            ctx = ClientContext(site_url).with_credentials(UserCredential(username, password))

            #Definir la biblioteca y carpeta
            biblioteca_nombre = "Documentos Compartilhados"  # Prueba con "Shared Documents" si no funciona
            carpeta_general = "General"
            carpeta_frente = "Frente de liberación"
            archivo_nombre = "Historico Lotes.xlsx"

            #Construir la ruta correcta dentro de SharePoint
            ruta_relativa = f"{biblioteca_nombre}/{carpeta_general}/{carpeta_frente}/{archivo_nombre}"
            print(f"Intentando descargar: {ruta_relativa}")

            #Descargar el archivo desde SharePoint
            response = File.open_binary(ctx, f"/sites/EquipoPlaneacinColombia/{ruta_relativa}")
            bytes_file_obj = BytesIO(response.content)

            #Leer el archivo Excel con Pandas (Especificando solo la hoja "Lotes")
            print("Cargando hoja 'Lotes' en Pandas...")
            df = pd.read_excel(bytes_file_obj, sheet_name="Lotes")  # Limita a 1000 filas para pruebas

            print(f"Archivo descargado y hoja 'Lotes' cargada correctamente.")
            return df

        except Exception as e:
            print(f"Error al descargar el archivo: {e}")
            return None
