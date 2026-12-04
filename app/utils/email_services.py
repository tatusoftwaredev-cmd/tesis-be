import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_temp_password_email(to_email: str, user_name: str, temp_password: str):
    smtp_host = os.getenv("SMTP_HOST", "://gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not smtp_user or not smtp_password:
        raise RuntimeError(
            "Faltan las variables SMTP_USER y SMTP_PASSWORD en la configuración del servidor."
        )

    msg = MIMEMultipart()
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg["Subject"] = "Restablecimiento de contraseña - Acceso temporal"

    body = (
        f"Hola {user_name},\n\n"
        f"Se ha solicitado un restablecimiento de tu contraseña de Administrador.\n"
        f"Tu nueva contraseña temporal es: {temp_password}\n\n"
        f"Por seguridad, el sistema te solicitará cambiar esta contraseña "
        f"inmediatamente al iniciar sesión.\n\n"
        f"Saludos."
    )

    msg.attach(MIMEText(body, "plain", "utf-8"))

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)
