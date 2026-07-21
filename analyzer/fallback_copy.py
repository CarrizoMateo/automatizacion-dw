"""
Generador de textos basado en reglas simples, usado cuando no hay
ANTHROPIC_API_KEY configurada. Permite probar todo el pipeline sin costo.
Los textos son más genéricos que los generados por Claude, pero funcionales.
"""

SERVICIOS_POR_RUBRO = {
    "restaurante": ["Carta y menú del día", "Reservas online", "Delivery y take away"],
    "cafetería": ["Menú de cafetería", "Pedidos para llevar", "Eventos y espacios"],
    "gimnasio": ["Planes de entrenamiento", "Clases grupales", "Membresías"],
    "peluquería": ["Corte y color", "Turnos online", "Tratamientos capilares"],
    "estética": ["Tratamientos faciales", "Turnos online", "Promociones"],
    "clínica odontológica": ["Consultas y diagnóstico", "Turnos online", "Tratamientos"],
    "veterinaria": ["Consultas y vacunación", "Turnos online", "Emergencias"],
    "ferretería": ["Catálogo de productos", "Consultas por WhatsApp", "Envíos"],
    "inmobiliaria": ["Propiedades en venta", "Propiedades en alquiler", "Tasaciones"],
}
DEFAULT_SERVICIOS = ["Nuestros servicios", "Atención personalizada", "Consultas por WhatsApp"]


def generate_fallback_package(business: dict) -> dict:
    name = business.get("name", "el negocio")
    rubro = (business.get("category") or "").lower()
    servicios = SERVICIOS_POR_RUBRO.get(rubro, DEFAULT_SERVICIOS)

    return {
        "fortaleza": f"{name} tiene muy buena reputación entre sus clientes"
                     f" ({business.get('rating')}★, {business.get('reviews_count')} reseñas).",
        "oportunidad": "Todavía no cuenta con una página web propia que muestre todo esto online.",
        "hero_titulo": name,
        "hero_subtitulo": f"{business.get('category', 'Tu negocio de confianza')} en {business.get('zone', '')}",
        "sobre_nosotros": f"{name} es un negocio de la zona reconocido por sus clientes, "
                           f"con una calificación de {business.get('rating')} estrellas. "
                           f"Nos enfocamos en brindar un servicio de calidad todos los días.",
        "servicios": servicios,
        "email_intro": f"Mientras buscaba negocios de la zona encontré el perfil de {name} "
                        f"y me llamó la atención su buena reputación "
                        f"({business.get('rating')}★, {business.get('reviews_count')} reseñas).",
        "email_cierre": "Si les interesa conversar sobre cómo convertirla en una web definitiva, estaré encantado de ayudar.",
    }
