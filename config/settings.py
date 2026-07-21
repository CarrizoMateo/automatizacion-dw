"""
Configuración central del sistema de generación de leads.
Todos los valores sensibles se leen desde variables de entorno (.env).
Copiá .env.example a .env y completá tus credenciales antes de correr el proyecto.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# --- Credenciales / API keys ---
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")

VERCEL_TOKEN = os.getenv("VERCEL_TOKEN", "")
VERCEL_TEAM_ID = os.getenv("VERCEL_TEAM_ID", "")  # opcional, si usás un team de Vercel

# SerpApi (https://serpapi.com) - para detectar Instagram/Facebook del negocio.
# Se usa en vez de scrapear Google/Instagram/Facebook directamente porque esos
# sitios bloquean scraping automatizado casi de inmediato. Tier gratuito: 100
# búsquedas/mes. Si se deja vacío, el sistema simplemente omite este paso.
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")  # proveedor de email recomendado
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")  # fallback SMTP
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")  # fallback SMTP

SENDER_NAME = os.getenv("SENDER_NAME", "Tu Nombre")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", GMAIL_ADDRESS)
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "")  # formato internacional sin '+', ej: 5491122334455

# --- Zona de búsqueda ---
ZONES = [
    "San Isidro, Buenos Aires",
    "Tigre, Buenos Aires",
    "Vicente López, Buenos Aires",
    "Olivos, Buenos Aires",
    "Martínez, Buenos Aires",
    "Acassuso, Buenos Aires",
    "Beccar, Buenos Aires",
    "San Fernando, Buenos Aires",
    "Don Torcuato, Buenos Aires",
    "General Pacheco, Buenos Aires",
    "Boulogne, Buenos Aires",
    "Villa Adelina, Buenos Aires",
    "Florida, Buenos Aires",
    "Munro, Buenos Aires",
    "Carapachay, Buenos Aires",
]

# Rubros a buscar (se combinan con cada zona). Ajustá esta lista a gusto.
RUBROS = [
    "restaurante", "cafetería", "gimnasio", "peluquería", "estética",
    "clínica odontológica", "veterinaria", "ferretería", "inmobiliaria",
    "estudio contable", "estudio jurídico", "taller mecánico", "panadería",
    "vivero", "óptica", "kinesiología", "spa", "tienda de ropa",
]

# --- Umbrales de calidad / priorización ---
MIN_RATING = 4.3
MIN_REVIEWS = 50

# --- Ritmo de envío ---
DAILY_CONTACT_LIMIT = int(os.getenv("DAILY_CONTACT_LIMIT", "15"))
MIN_DELAY_SECONDS = 120  # 2 minutos
MAX_DELAY_SECONDS = 300  # 5 minutos
FOLLOWUP_AFTER_DAYS = int(os.getenv("FOLLOWUP_AFTER_DAYS", "5"))

# --- Rutas ---
DB_PATH = str(BASE_DIR / "database" / "leads.db")
DEMOS_DIR = BASE_DIR / "assets" / "demos"
SCREENSHOTS_DIR = BASE_DIR / "assets" / "screenshots"
LOGS_DIR = BASE_DIR / "logs"

for d in (DEMOS_DIR, SCREENSHOTS_DIR, LOGS_DIR):
    d.mkdir(parents=True, exist_ok=True)
