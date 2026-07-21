"""
Punto de entrada único del agente comercial autónomo.

Uso:
    python main.py                 -> corre el ciclo completo (búsqueda + contacto + seguimientos)
    python main.py --solo-buscar   -> sólo busca y puntúa negocios, no contacta
    python main.py --solo-seguimientos -> sólo procesa seguimientos pendientes

Pensado para correr una vez por día vía cron / Task Scheduler / GitHub Actions.
No queda corriendo en loop infinito: cada ejecución es un ciclo completo.
"""
import argparse
import random
import time
from datetime import datetime, timezone

from config import settings
from database import db
from scraper.places_api import search_all_zones_rubros
from scraper.social_lookup import detect_social_media, phone_to_whatsapp
from analyzer.scorer import score_business, meets_minimum_criteria
from utils.claude_client import generate_business_package
from website_generator.generator import build_demo_html, save_demo_html
from publisher.vercel_publisher import publish_demo
from email_sender.email_builder import build_initial_email, build_followup_email
from email_sender.sender import send_email
from utils.logger import get_logger

log = get_logger("main")

try:
    from utils.screenshot import capture_screenshot
    SCREENSHOTS_ENABLED = True
except Exception:
    SCREENSHOTS_ENABLED = False
    log.warning("Playwright no disponible: se omitirán las capturas de pantalla.")


def step_buscar_y_puntuar():
    log.info("Buscando negocios en Google Places API...")
    encontrados = search_all_zones_rubros()
    log.info(f"Encontrados {len(encontrados)} negocios sin sitio web (antes de filtrar).")

    nuevos = 0
    for negocio in encontrados:
        if not meets_minimum_criteria(negocio):
            continue

        negocio["whatsapp"] = phone_to_whatsapp(negocio.get("phone"))

        try:
            social = detect_social_media(negocio["name"], negocio["zone"], negocio.get("address", ""))
            negocio["instagram"] = social.get("instagram")
            negocio["facebook"] = social.get("facebook")
        except Exception as e:
            log.warning(f"[{negocio['name']}] No se pudo detectar redes sociales: {e}")

        business_id = db.upsert_business(negocio)
        db.update_business(
            business_id,
            instagram=negocio.get("instagram"),
            facebook=negocio.get("facebook"),
            whatsapp=negocio.get("whatsapp"),
        )
        score = score_business(negocio)
        db.update_business(business_id, score=score, status="analizado")
        nuevos += 1
    log.info(f"{nuevos} negocios cargados/actualizados en la base de datos.")


def step_generar_y_contactar():
    candidatos = db.get_businesses_by_status("analizado", limit=settings.DAILY_CONTACT_LIMIT)
    log.info(f"Procesando {len(candidatos)} candidatos para contactar hoy.")

    for row in candidatos:
        business = dict(row)
        bid = business["id"]
        name = business["name"]
        try:
            log.info(f"[{name}] Generando copys personalizados...")
            copy = generate_business_package(business)
            db.update_business(bid, analysis_json=copy)

            log.info(f"[{name}] Generando landing demo...")
            html = build_demo_html(business, copy)
            save_demo_html(bid, html)
            db.update_business(bid, status="demo_creada")

            log.info(f"[{name}] Publicando en Vercel...")
            demo_url = publish_demo(name, bid, html)
            db.update_business(bid, demo_url=demo_url, status="publicada")

            if SCREENSHOTS_ENABLED:
                try:
                    path = capture_screenshot(demo_url, bid)
                    db.update_business(bid, screenshot_path=str(path))
                except Exception as e:
                    log.warning(f"[{name}] No se pudo capturar screenshot: {e}")

            if not business.get("email"):
                log.info(f"[{name}] Sin email público, se omite el envío (queda publicada para seguimiento manual).")
                continue

            subject, body = build_initial_email(business, copy, demo_url)
            send_email(business["email"], subject, body)
            db.log_email(bid, "inicial", subject, body)
            db.update_business(
                bid,
                status="contactado",
                email_sent_count=1,
                last_contacted_at=datetime.now(timezone.utc).isoformat(),
            )
            log.info(f"[{name}] Email enviado a {business['email']}.")

        except Exception as e:
            log.error(f"[{name}] Error en el pipeline: {e}")
            db.update_business(bid, observations=str(e))
            continue

        delay = random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS)
        log.info(f"Esperando {delay/60:.1f} minutos antes del próximo envío...")
        time.sleep(delay)


def step_seguimientos():
    pendientes = db.get_pending_followups(settings.FOLLOWUP_AFTER_DAYS)
    log.info(f"{len(pendientes)} negocios elegibles para seguimiento.")

    for row in pendientes:
        business = dict(row)
        bid = business["id"]
        try:
            subject, body = build_followup_email(business, business["demo_url"])
            send_email(business["email"], subject, body)
            db.log_email(bid, "seguimiento", subject, body)
            db.update_business(
                bid,
                status="seguimiento_enviado",
                email_sent_count=2,
                last_contacted_at=datetime.now(timezone.utc).isoformat(),
            )
            log.info(f"[{business['name']}] Seguimiento enviado.")
        except Exception as e:
            log.error(f"[{business['name']}] Error enviando seguimiento: {e}")

        time.sleep(random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS))


def main():
    parser = argparse.ArgumentParser(description="Agente comercial autónomo")
    parser.add_argument("--solo-buscar", action="store_true")
    parser.add_argument("--solo-seguimientos", action="store_true")
    args = parser.parse_args()

    db.init_db()

    if args.solo_buscar:
        step_buscar_y_puntuar()
    elif args.solo_seguimientos:
        step_seguimientos()
    else:
        step_buscar_y_puntuar()
        step_generar_y_contactar()
        step_seguimientos()

    log.info("Ciclo completado.")


if __name__ == "__main__":
    main()
