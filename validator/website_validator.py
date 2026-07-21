import requests
from urllib.parse import quote

SEARCH_DOMAINS = [
    "instagram.com",
    "facebook.com",
    "maps.google.com",
    "google.com",
]

def has_real_website(name: str, zone: str) -> bool:
    """
    Devuelve True si encuentra un dominio propio.
    De momento implementaremos una versión simple y luego la mejoraremos.
    """

    # Por ahora siempre devuelve False para no romper el flujo.
    # En la siguiente versión la conectaremos con un buscador.
    return False