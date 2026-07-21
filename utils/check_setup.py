"""
Verifica, una por una, que cada credencial del .env esté configurada y
funcione, con una llamada mínima (barata o gratuita) a cada servicio.
No modifica la base de datos ni publica nada.

Uso:
    python -m utils.check_setup
"""
import sys
import requests

from config import settings


def check(nombre, ok, detalle=""):
    simbolo = "✅" if ok else "❌"
    print(f"{simbolo} {nombre}" + (f" — {detalle}" if detalle else ""))
    return ok


def check_google_places():
    if not settings.GOOGLE_PLACES_API_KEY:
        return check("Google Places API", False, "falta GOOGLE_PLACES_API_KEY en .env")
    try:
        from scraper.places_api import search_businesses
        resultados = search_businesses("panadería", "Tigre, Buenos Aires", max_results=1)
        return check("Google Places API", True, f"respondió correctamente ({len(resultados)} resultado/s de prueba)")
    except Exception as e:
        return check("Google Places API", False, str(e))


def check_anthropic():
    if not settings.ANTHROPIC_API_KEY:
        return check("Anthropic API (copys)", True, "no configurada — se usará el generador por reglas (fallback), no es un error")
    try:
        from utils.claude_client import _call_claude
        respuesta = _call_claude("Respondé únicamente con la palabra: ok", max_tokens=10)
        return check("Anthropic API (copys)", "ok" in respuesta.lower(), respuesta.strip())
    except Exception as e:
        return check("Anthropic API (copys)", False, str(e))


def check_vercel():
    if not settings.VERCEL_TOKEN:
        return check("Vercel API", False, "falta VERCEL_TOKEN en .env")
    try:
        headers = {"Authorization": f"Bearer {settings.VERCEL_TOKEN}"}
        resp = requests.get("https://api.vercel.com/v2/user", headers=headers, timeout=15)
        resp.raise_for_status()
        user = resp.json().get("user", {}).get("username", "?")
        return check("Vercel API", True, f"token válido (usuario: {user})")
    except Exception as e:
        return check("Vercel API", False, str(e))


def check_email_provider():
    if settings.RESEND_API_KEY:
        try:
            headers = {"Authorization": f"Bearer {settings.RESEND_API_KEY}"}
            resp = requests.get("https://api.resend.com/domains", headers=headers, timeout=15)
            resp.raise_for_status()
            return check("Resend (email)", True, "API key válida")
        except Exception as e:
            return check("Resend (email)", False, str(e))
    elif settings.GMAIL_ADDRESS and settings.GMAIL_APP_PASSWORD:
        try:
            import smtplib, ssl
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(settings.GMAIL_ADDRESS, settings.GMAIL_APP_PASSWORD)
            return check("Gmail SMTP (email)", True, "login correcto")
        except Exception as e:
            return check("Gmail SMTP (email)", False, str(e))
    else:
        return check("Proveedor de email", False, "no configuraste Resend ni Gmail")


def check_serpapi():
    if not settings.SERPAPI_KEY:
        return check("SerpApi (redes sociales)", True, "no configurada — se omitirá ese paso, no es un error")
    try:
        resp = requests.get(
            "https://serpapi.com/search",
            params={"engine": "google", "q": "test", "api_key": settings.SERPAPI_KEY, "num": 1},
            timeout=15,
        )
        resp.raise_for_status()
        return check("SerpApi (redes sociales)", True, "API key válida")
    except Exception as e:
        return check("SerpApi (redes sociales)", False, str(e))


def check_playwright():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            browser.close()
        return check("Playwright / Chromium (capturas)", True, "instalado correctamente")
    except Exception as e:
        return check("Playwright / Chromium (capturas)", False, f"{e} — corré: playwright install chromium")


def main():
    print("=== Diagnóstico del agente comercial ===\n")
    resultados = [
        check_google_places(),
        check_anthropic(),
        check_vercel(),
        check_email_provider(),
        check_serpapi(),
        check_playwright(),
    ]
    print("\n=== Resumen ===")
    if all(resultados):
        print("Todo listo. Podés correr: python main.py --solo-buscar")
        sys.exit(0)
    else:
        print("Hay al menos una credencial sin funcionar (❌). Revisá el .env antes de correr main.py.")
        sys.exit(1)


if __name__ == "__main__":
    main()
