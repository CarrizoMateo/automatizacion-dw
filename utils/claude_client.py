"""
Wrapper simple sobre la API de Anthropic (Claude) para generar contenido
personalizado: análisis del negocio, copys de la landing y el email.

Requiere ANTHROPIC_API_KEY en el .env. Si no está configurada, el sistema
cae automáticamente a `analyzer/fallback_copy.py` con textos genéricos
basados en reglas (para poder probar el pipeline sin costo de API).
"""
import json
import requests
from config import settings

API_URL = "https://api.anthropic.com/v1/messages"


def _call_claude(prompt: str, max_tokens: int = 1200) -> str:
    headers = {
        "x-api-key": settings.ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": settings.ANTHROPIC_MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    resp = requests.post(API_URL, headers=headers, json=body, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    )


def generate_business_package(business: dict) -> dict:
    """
    Genera en una sola llamada:
      - análisis breve (fortaleza, oportunidad, secciones recomendadas)
      - copys de la landing (hero, sobre nosotros, servicios)
      - cuerpo del email personalizado

    Devuelve un dict. Si no hay API key configurada, usa un generador
    basado en reglas (ver analyzer/fallback_copy.py).
    """
    if not settings.ANTHROPIC_API_KEY:
        from analyzer.fallback_copy import generate_fallback_package
        return generate_fallback_package(business)

    prompt = f"""
Sos un copywriter especializado en pequeños negocios locales de Argentina.
Te paso datos públicos de un negocio. Generá un JSON (sin texto extra, sin
markdown, sin backticks) con esta forma exacta:

{{
  "fortaleza": "una frase corta sobre lo que este negocio hace bien, basada en sus reseñas/rating",
  "oportunidad": "una frase corta sobre qué le falta online (no tiene web propia)",
  "hero_titulo": "titulo corto y potente para el hero de su futura landing",
  "hero_subtitulo": "subtitulo de 1 línea",
  "sobre_nosotros": "párrafo breve (2-3 frases) en tono cálido sobre el negocio",
  "servicios": ["servicio 1", "servicio 2", "servicio 3"],
  "email_intro": "1-2 frases para abrir un email frío mencionando el negocio y su reputación",
  "email_cierre": "1 frase de cierre invitando a conversar"
}}

Datos del negocio:
- Nombre: {business.get('name')}
- Rubro: {business.get('category')}
- Zona: {business.get('zone')}
- Rating: {business.get('rating')} ({business.get('reviews_count')} reseñas)
- Dirección: {business.get('address')}

Respondé SOLO el JSON.
"""
    raw = _call_claude(prompt)
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        from analyzer.fallback_copy import generate_fallback_package
        return generate_fallback_package(business)
