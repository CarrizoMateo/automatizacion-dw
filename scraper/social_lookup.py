"""
Detección de redes sociales de un negocio.

La Google Places API no expone links de Instagram/Facebook (sólo sitio web
"oficial"). Para completar ese dato sin caer en scraping directo de Google,
Instagram o Facebook (que bloquean automatización casi de inmediato), usamos
SerpApi (https://serpapi.com): un servicio de búsqueda que devuelve
resultados de Google ya parseados, de forma soportada y estable.

Requiere SERPAPI_KEY en el .env. Si no está configurada, esta función no se
ejecuta y los campos instagram/facebook quedan vacíos (no rompe el pipeline).

Limitación importante: esto sólo detecta que el negocio TIENE un perfil de
Instagram/Facebook, no qué tan seguido publica ni si responde mensajes/
comentarios (ese dato requeriría acceso autenticado a la Instagram Graph API
con permisos del dueño de cada cuenta, algo que no se puede automatizar para
negocios de terceros). Por eso el scoring sólo suma puntos por "tiene redes
activas encontradas", no por frecuencia de publicación.
"""
import re
import requests

from config import settings

SERPAPI_URL = "https://serpapi.com/search"


def _google_search(query: str) -> list[dict]:
    params = {
        "engine": "google",
        "q": query,
        "api_key": settings.SERPAPI_KEY,
        "num": 5,
        "hl": "es",
        "gl": "ar",
    }
    resp = requests.get(SERPAPI_URL, params=params, timeout=20)
    resp.raise_for_status()
    return resp.json().get("organic_results", [])


def _extract_link(results: list[dict], domain: str) -> str | None:
    for r in results:
        link = r.get("link", "")
        if domain in link:
            return link.split("?")[0]
    return None


def phone_to_whatsapp(phone: str) -> str | None:
    """Convierte un teléfono internacional (+54 9 11 2233-4455) al formato
    numérico que requieren los links de wa.me (sólo dígitos)."""
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    return digits or None


def detect_social_media(name: str, zone: str, address: str = "") -> dict:
    """
    Busca el Instagram y Facebook públicos de un negocio.
    Devuelve {"instagram": url|None, "facebook": url|None}.
    No lanza excepción si SerpApi falla: devuelve vacío y loguea el error
    para no frenar el resto del pipeline por un dato secundario.
    """
    if not settings.SERPAPI_KEY:
        return {"instagram": None, "facebook": None}

    query_base = f'"{name}" {zone}'
    social = {"instagram": None, "facebook": None}

    try:
        results = _google_search(f"{query_base} instagram")
        social["instagram"] = _extract_link(results, "instagram.com/")
    except requests.RequestException as e:
        print(f"[social_lookup] Error buscando Instagram de '{name}': {e}")

    try:
        results = _google_search(f"{query_base} facebook")
        social["facebook"] = _extract_link(results, "facebook.com/")
    except requests.RequestException as e:
        print(f"[social_lookup] Error buscando Facebook de '{name}': {e}")

    return social
