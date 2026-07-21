"""
Genera un archivo HTML autocontenido (Tailwind vía CDN) para la landing
demo de un negocio, usando la plantilla base y los copys generados
(por Claude o por el fallback de reglas).
"""
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

from config import settings

TEMPLATES_DIR = Path(__file__).parent / "templates"

env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)

# Color de acento según grupo de rubro, para que cada demo no se vea idéntica
ACCENT_BY_RUBRO = {
    "restaurante": "amber", "cafetería": "amber", "panadería": "amber",
    "gimnasio": "red", "kinesiología": "red", "spa": "rose", "estética": "rose",
    "clínica odontológica": "sky", "veterinaria": "emerald", "óptica": "sky",
    "ferretería": "orange", "vivero": "green", "inmobiliaria": "indigo",
    "estudio contable": "slate", "estudio jurídico": "slate",
    "taller mecánico": "zinc", "peluquería": "fuchsia", "tienda de ropa": "violet",
}


def build_demo_html(business: dict, copy: dict) -> str:
    rubro = (business.get("category") or "").lower()
    accent = ACCENT_BY_RUBRO.get(rubro, "blue")

    template = env.get_template("base.html")
    return template.render(
        name=business.get("name"),
        address=business.get("address"),
        rating=business.get("rating"),
        reviews_count=business.get("reviews_count"),
        photo_url=business.get("photo_url"),
        whatsapp=business.get("whatsapp") or settings.WHATSAPP_NUMBER,
        accent=accent,
        hero_titulo=copy.get("hero_titulo", business.get("name")),
        hero_subtitulo=copy.get("hero_subtitulo", ""),
        sobre_nosotros=copy.get("sobre_nosotros", ""),
        servicios=copy.get("servicios", []),
    )


def save_demo_html(business_id: int, html: str) -> Path:
    out_path = settings.DEMOS_DIR / f"{business_id}.html"
    out_path.write_text(html, encoding="utf-8")
    return out_path
