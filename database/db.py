"""
Capa de acceso a datos (SQLite). Todas las operaciones sobre `businesses`
y `emails_log` pasan por acá para mantener el resto del código desacoplado
del motor de base de datos.
"""
import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path

from config import settings


def init_db():
    """Crea las tablas si no existen. Se llama una vez al arrancar main.py"""
    schema_path = Path(__file__).parent / "schema.sql"
    with get_connection() as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))


@contextmanager
def get_connection():
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def upsert_business(data: dict) -> int:
    """
    Inserta un negocio nuevo o ignora si el place_id ya existe.
    Devuelve el id interno del negocio.
    """
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM businesses WHERE place_id = ?", (data["place_id"],)
        ).fetchone()
        if existing:
            return existing["id"]

        cols = (
            "place_id", "name", "category", "zone", "address", "phone", "email",
            "website", "instagram", "facebook", "whatsapp", "rating",
            "reviews_count", "opening_hours", "is_open_now", "photo_url", "logo_url",
        )
        values = tuple(data.get(c) for c in cols)
        placeholders = ", ".join("?" for _ in cols)
        cur = conn.execute(
            f"INSERT INTO businesses ({', '.join(cols)}) VALUES ({placeholders})",
            values,
        )
        return cur.lastrowid


def update_business(business_id: int, **fields):
    if not fields:
        return
    fields["updated_at"] = "CURRENT_TIMESTAMP_PLACEHOLDER"
    set_clause = []
    values = []
    for k, v in fields.items():
        if k == "updated_at":
            set_clause.append("updated_at = datetime('now')")
            continue
        if isinstance(v, (dict, list)):
            v = json.dumps(v, ensure_ascii=False)
        set_clause.append(f"{k} = ?")
        values.append(v)
    values.append(business_id)
    with get_connection() as conn:
        conn.execute(
            f"UPDATE businesses SET {', '.join(set_clause)} WHERE id = ?", values
        )

def set_business_status(business_id: int, status: str):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE businesses
            SET status = ?
            WHERE id = ?
            """,
            (status, business_id),
        )
        conn.commit()


def get_business(business_id: int) -> sqlite3.Row:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM businesses WHERE id = ?", (business_id,)
        ).fetchone()


def get_businesses_by_status(status: str, limit: int = None) -> list:
    query = "SELECT * FROM businesses WHERE status = ? ORDER BY score DESC"
    params = (status,)
    if limit:
        query += " LIMIT ?"
        params = (status, limit)
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def get_pending_followups(days: int) -> list:
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT * FROM businesses
            WHERE status = 'contactado'
              AND email_sent_count = 1
              AND datetime(last_contacted_at) <= datetime('now', ?)
            """,
            (f"-{days} days",),
        ).fetchall()


def log_email(business_id: int, email_type: str, subject: str, body: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO emails_log (business_id, email_type, subject, body) "
            "VALUES (?, ?, ?, ?)",
            (business_id, email_type, subject, body),
        )


def get_stats() -> dict:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM businesses").fetchone()["c"]
        sin_web = conn.execute(
            "SELECT COUNT(*) c FROM businesses WHERE website IS NULL OR website = ''"
        ).fetchone()["c"]
        by_status = conn.execute(
            "SELECT status, COUNT(*) c FROM businesses GROUP BY status"
        ).fetchall()
        emails_sent = conn.execute("SELECT COUNT(*) c FROM emails_log").fetchone()["c"]
        return {
            "total_negocios": total,
            "sin_web": sin_web,
            "por_estado": {r["status"]: r["c"] for r in by_status},
            "emails_enviados": emails_sent,
        }
