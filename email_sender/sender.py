"""
Envío de emails. Usa Resend (https://resend.com) como proveedor principal
por su buena entregabilidad y tier gratuito (100 emails/día, 3000/mes).
Si RESEND_API_KEY no está configurada, cae a Gmail SMTP (más limitado:
Gmail limita a ~500 emails/día por cuenta y puede marcar la cuenta si
detecta patrones de envío masivo, incluso siendo B2B legítimo).

IMPORTANTE (cumplimiento): incluir siempre una línea de "no quiero recibir
más este tipo de mensajes" y respetar de inmediato cualquier pedido de baja
o respuesta negativa (ver main.py: status 'rechazado' nunca se vuelve a
contactar).
"""
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import requests
from config import settings

RESEND_URL = "https://api.resend.com/emails"

UNSUBSCRIBE_NOTE = (
    '<p style="font-size:12px;color:#94a3b8;margin-top:24px;">'
    "Si preferís no recibir más este tipo de mensajes, respondé este correo "
    "indicando \"no gracias\" y no te volveremos a escribir.</p>"
)


def send_email(to_email: str, subject: str, html_body: str) -> None:
    full_body = html_body + UNSUBSCRIBE_NOTE

    if settings.RESEND_API_KEY:
        _send_via_resend(to_email, subject, full_body)
    elif settings.GMAIL_ADDRESS and settings.GMAIL_APP_PASSWORD:
        _send_via_gmail(to_email, subject, full_body)
    else:
        raise RuntimeError(
            "No hay proveedor de email configurado. Completá RESEND_API_KEY "
            "o GMAIL_ADDRESS + GMAIL_APP_PASSWORD en el .env."
        )


def _send_via_resend(to_email: str, subject: str, html_body: str) -> None:
    headers = {
        "Authorization": f"Bearer {settings.RESEND_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "from": f"{settings.SENDER_NAME} <{settings.SENDER_EMAIL}>",
        "to": [to_email],
        "subject": subject,
        "html": html_body,
    }
    resp = requests.post(RESEND_URL, headers=headers, json=payload, timeout=20)
    resp.raise_for_status()


def _send_via_gmail(to_email: str, subject: str, html_body: str) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{settings.SENDER_NAME} <{settings.GMAIL_ADDRESS}>"
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(settings.GMAIL_ADDRESS, settings.GMAIL_APP_PASSWORD)
        server.sendmail(settings.GMAIL_ADDRESS, to_email, msg.as_string())
