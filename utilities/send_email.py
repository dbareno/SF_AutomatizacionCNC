from email.message import EmailMessage
import smtplib


class SendEmail:

    def enviar_mail(cnc, tiempo):

        print("Enviando correo...")
        remitente = "pcplanta@agpglass.com"

        mensaje = f"""
        <html>
        <head>
        <style>
        /* Estilos personalizados para el correo */
        body {{
            font-family: Arial, sans-serif;
            background-color: #f2f2f2;
            padding: 20px;
        }}
        .container {{
            background-color: #fff;
            border-radius: 10px;
            padding: 20px;
        }}
        h1 {{
            color: #333;
        }}
        .alert {{
            color: #ff0000;
            font-weight: bold;
        }}
        </style>
        </head>
        <body>
        <div class="container">
            <h1>Seguimiento Inactividad CNC AGP sGlass</h1>
            <p>Se ha detectado la siguiente inactividad:</p>
            <p> Hora: {tiempo} </p>
            <p>La CNC {cnc} registra una inactividad de 5 minutos</p>

            <p>Eesto es un correo enviado automaticamente. Atentamente equipo de Smart Factory AGPsglass Colombia</p>
        </div>
        </body>
        </html>
        """
        email = EmailMessage()
        email["From"] = remitente
        destinatario = ["dbareno@agpglass.com", 'anino@agpglass.com', 'frpena@agpglass.com', 'jdiazf@agpglass.com', 'xarodriguez@agpglass.com']
        email["Subject"] = "Segumiento Inactividad CNC AGP"
        email.add_alternative(mensaje, subtype="html")

        smtp = smtplib.SMTP("smtp-mail.outlook.com", port=587)
        smtp.starttls()
        smtp.login(remitente, "AGPglass2021")
        smtp.sendmail(remitente, destinatario, email.as_string())
        smtp.quit()
        print("Email Enviado con exito..")
