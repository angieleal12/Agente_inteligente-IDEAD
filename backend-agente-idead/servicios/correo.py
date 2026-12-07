"""Servicio para el envío de correos transaccionales vía SMTP."""

import os
import smtplib
import ssl
from email.message import EmailMessage

from dotenv import load_dotenv


class ServicioCorreo:
    def __init__(self) -> None:
        load_dotenv()
        self._host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self._port = int(os.getenv("SMTP_PORT", "587"))
        self._user = os.getenv("SMTP_USER")
        self._password = os.getenv("SMTP_PASSWORD")

    def enviar_recuperacion_password(self, destinatario: str, codigo: str) -> None:
        if not self._user or not self._password:
            raise RuntimeError("Faltan SMTP_USER o SMTP_PASSWORD en el archivo .env.")

        mensaje = EmailMessage()
        mensaje["Subject"] = "Código de recuperación - Panel Administrativo UPMT"
        mensaje["From"] = self._user
        mensaje["To"] = destinatario
        mensaje.set_content(
            f"Tu código de recuperación es: {codigo}\n\n"
            "Este código es de un solo uso y vence en 15 minutos."
        )

        with smtplib.SMTP(self._host, self._port, timeout=15) as servidor:
            servidor.starttls(context=ssl.create_default_context())
            servidor.login(self._user, self._password)
            servidor.send_message(mensaje)