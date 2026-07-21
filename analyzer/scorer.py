"""
Asigna un puntaje (0-100) a cada negocio según los criterios pedidos:
rating alto, muchas reseñas, sin sitio web, datos de contacto disponibles,
abierto actualmente, buenas fotos.
"""
from config import settings

WEIGHTS = {
    "rating": 25,
    "reviews": 20,
    "no_website": 15,  # ya viene filtrado por el scraper, pero suma puntos igual
    "has_phone": 10,
    "has_email": 5,
    "open_now": 10,
    "has_photo": 10,
    "has_social": 5,
}


def score_business(business: dict) -> float:
    score = 0.0

    rating = business.get("rating") or 0
    if rating >= settings.MIN_RATING:
        # escala 4.3 -> 0, 5.0 -> puntaje pleno
        score += WEIGHTS["rating"] * min((rating - settings.MIN_RATING) / (5.0 - settings.MIN_RATING), 1.0)

    reviews = business.get("reviews_count") or 0
    if reviews >= settings.MIN_REVIEWS:
        # escala logarítmica simple: 50 reseñas -> puntaje base, 500+ -> pleno
        import math
        score += WEIGHTS["reviews"] * min(math.log(reviews / settings.MIN_REVIEWS + 1, 10), 1.0)

    if not business.get("website"):
        score += WEIGHTS["no_website"]

    if business.get("phone"):
        score += WEIGHTS["has_phone"]

    if business.get("email"):
        score += WEIGHTS["has_email"]

    if business.get("is_open_now"):
        score += WEIGHTS["open_now"]

    if business.get("photo_url"):
        score += WEIGHTS["has_photo"]

    if business.get("instagram") or business.get("facebook"):
        score += WEIGHTS["has_social"]

    return round(min(score, 100), 2)


def meets_minimum_criteria(business: dict) -> bool:
    """Filtro duro antes de siquiera calcular el score."""
    if business.get("website"):
        return False
    rating = business.get("rating") or 0
    reviews = business.get("reviews_count") or 0
    # Se acepta si cumple rating+reviews, O si tiene buen contacto disponible
    # (para no descartar negocios chicos con buen potencial pero pocas reseñas)
    strong_reputation = rating >= settings.MIN_RATING and reviews >= settings.MIN_REVIEWS
    has_contact = bool(business.get("phone") or business.get("email"))
    return strong_reputation or (rating >= 4.0 and has_contact)
