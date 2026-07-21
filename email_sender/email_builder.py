"""
Arma el asunto y cuerpo (HTML) del email inicial y de seguimiento,
a partir de los datos del negocio y los copys generados.
"""
from config import settings


def build_initial_email(business: dict, copy: dict, demo_url: str) -> tuple[str, str]:
    subject = f"Una propuesta de sitio web para {business['name']}"

    whatsapp_line = ""
    if settings.WHATSAPP_NUMBER:
        whatsapp_line = (
            f'<p>También podés escribirme directo por '
            f'<a href="https://wa.me/{settings.WHATSAPP_NUMBER}">WhatsApp</a>.</p>'
        )

    body = f"""
    <div style="font-family:Segoe UI, sans-serif; color:#1e293b; max-width:560px;">
      <p>Hola,</p>
      <p>{copy.get('email_intro', '')}</p>
      <p>Vi que todavía no cuentan con una página web propia, así que preparé
      sin compromiso una propuesta de cómo podría verse un sitio para su negocio.</p>
      <p>Pueden verla acá: <a href="{demo_url}">{demo_url}</a></p>
      <p>Espero que les guste.</p>
      <p>{copy.get('email_cierre', '')}</p>
      {whatsapp_line}
      <p>Muchas gracias.<br>{settings.SENDER_NAME}</p>
    </div>
    """
    return subject, body


def build_followup_email(business: dict, demo_url: str) -> tuple[str, str]:
    subject = f"¿Pudiste ver la propuesta para {business['name']}?"
    body = f"""
    <div style="font-family:Segoe UI, sans-serif; color:#1e293b; max-width:560px;">
      <p>Hola de nuevo,</p>
      <p>Te escribo porque hace unos días te compartí una propuesta de sitio web
      para <strong>{business['name']}</strong> y quería saber si llegaste a verla:</p>
      <p><a href="{demo_url}">{demo_url}</a></p>
      <p>Si te interesa charlar sobre convertirla en tu web definitiva, con gusto
      coordinamos una llamada breve. Si no es el momento, no hay problema,
      no te vuelvo a escribir.</p>
      <p>Saludos,<br>{settings.SENDER_NAME}</p>
    </div>
    """
    return subject, body
