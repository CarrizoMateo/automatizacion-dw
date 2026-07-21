"""
Publica un archivo HTML estático como un deployment en Vercel usando la
REST API oficial (v13/deployments), con el token personal del usuario.

Requiere VERCEL_TOKEN en el .env (Account Settings > Tokens en vercel.com).
VERCEL_TEAM_ID es opcional, sólo si el token pertenece a un team.
"""
import base64
import re
import requests

from config import settings

DEPLOY_URL = "https://api.vercel.com/13/deployments"


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:50] or "demo"


def publish_demo(business_name: str, business_id: int, html_content: str) -> str:
    """
    Sube un único archivo index.html como proyecto estático a Vercel.
    Devuelve la URL pública del deployment.
    """
    if not settings.VERCEL_TOKEN:
        raise RuntimeError(
            "Falta VERCEL_TOKEN en el .env. Generalo en "
            "https://vercel.com/account/tokens"
        )

    project_name = f"{_slugify(business_name)}-{business_id}"

    headers = {
        "Authorization": f"Bearer {settings.VERCEL_TOKEN}",
        "Content-Type": "application/json",
    }
    params = {}
    if settings.VERCEL_TEAM_ID:
        params["teamId"] = settings.VERCEL_TEAM_ID

    body = {
        "name": project_name,
        "target": "production",
        "files": [
            {
                "file": "index.html",
                "data": base64.b64encode(html_content.encode("utf-8")).decode("ascii"),
                "encoding": "base64",
            }
        ],
        "projectSettings": {"framework": None},
    }

    resp = requests.post(DEPLOY_URL, headers=headers, params=params, json=body, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    url = data.get("url")
    if not url:
        raise RuntimeError(f"Vercel no devolvió una URL. Respuesta: {data}")
    return f"https://{url}"
