"""
Búsqueda de negocios usando la Google Places API (New).

Por qué Places API y no scraping directo de Google Maps:
Google detecta y bloquea (captchas / bans de IP) el scraping automatizado de
Maps casi de inmediato apenas hay volumen diario, lo que rompe la
"automatización total" que pide el proyecto. La Places API es la vía oficial
y estable, con tier gratuito mensual (usualmente suficiente para búsquedas
locales acotadas a zonas específicas).

Requiere: GOOGLE_PLACES_API_KEY en el .env, con "Places API (New)" habilitada
en Google Cloud Console.
"""

import time
import requests

from config import settings

TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join([
    "places.id",
    "places.displayName",
    "places.formattedAddress",
    "places.internationalPhoneNumber",
    "places.websiteUri",
    "places.rating",
    "places.userRatingCount",
    "places.currentOpeningHours.openNow",
    "places.photos",
    "places.primaryTypeDisplayName",
])


def search_businesses(rubro: str, zona: str, max_results: int = 20) -> list[dict]:
    """
    Busca negocios de un rubro en una zona usando Text Search.
    """

    if not settings.GOOGLE_PLACES_API_KEY:
        raise RuntimeError(
            "Falta GOOGLE_PLACES_API_KEY en el .env. Generá una en "
            "https://console.cloud.google.com/ (habilitar 'Places API (New)')."
        )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": settings.GOOGLE_PLACES_API_KEY,
        "X-Goog-FieldMask": FIELD_MASK,
    }

    body = {
        "textQuery": f"{rubro} en {zona}",
        "languageCode": "es",
        "maxResultCount": min(max_results, 20),
    }

    resp = requests.post(TEXT_SEARCH_URL, headers=headers, json=body, timeout=20)
    resp.raise_for_status()

    data = resp.json()

    results = []

    for place in data.get("places", []):

        website = place.get("websiteUri", "")

        # Si Google ya informa una web oficial, descartamos el negocio.
        if website:
            continue

        # ------------------------------------------------------------------
        # FUTURA MEJORA:
        #
        # Aquí agregaremos una segunda verificación para detectar negocios
        # que sí tienen una web aunque Google Places no la informe.
        #
        # Ejemplo:
        #
        # if has_real_website(nombre, zona):
        #     continue
        #
        # ------------------------------------------------------------------

        photo_url = None

        photos = place.get("photos", [])

        if photos:
            photo_name = photos[0].get("name")

            if photo_name:
                photo_url = (
                    f"https://places.googleapis.com/v1/{photo_name}/media"
                    f"?maxWidthPx=800&key={settings.GOOGLE_PLACES_API_KEY}"
                )

        results.append({
            "place_id": place.get("id"),
            "name": place.get("displayName", {}).get("text", ""),
            "category": place.get("primaryTypeDisplayName", {}).get("text", rubro),
            "zone": zona,
            "address": place.get("formattedAddress", ""),
            "phone": place.get("internationalPhoneNumber", ""),
            "email": None,
            "website": None,
            "instagram": None,
            "facebook": None,
            "whatsapp": None,
            "rating": place.get("rating", 0) or 0,
            "reviews_count": place.get("userRatingCount", 0) or 0,
            "opening_hours": None,
            "is_open_now": int(
                place.get("currentOpeningHours", {}).get("openNow", False)
            ),
            "photo_url": photo_url,
            "logo_url": None,
        })

    return results


def search_all_zones_rubros(delay_seconds: float = 1.0) -> list[dict]:
    """
    Recorre todas las combinaciones zona x rubro configuradas en settings.py.
    """

    all_results = []

    for zona in settings.ZONES:
        for rubro in settings.RUBROS:
            try:
                found = search_businesses(rubro, zona)
                all_results.extend(found)

            except requests.HTTPError as e:
                print(f"[scraper] Error buscando '{rubro}' en '{zona}': {e}")

            time.sleep(delay_seconds)

    return all_results
