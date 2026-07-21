"""
Dashboard mínimo para visualizar el estado del sistema.
Correr con: python -m dashboard.app
Abre en http://localhost:5000
"""
from flask import Flask, render_template, redirect, request
from database import db

app = Flask(__name__)


@app.route("/")
def index():
    stats = db.get_stats()

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    no_website = request.args.get("no_website")
    has_email = request.args.get("has_email")

    query = """
        SELECT *
        FROM businesses
        WHERE 1=1
    """

    params = []

    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")

    if status:
        query += " AND status = ?"
        params.append(status)

    if no_website:
        query += " AND (website IS NULL OR website = '')"

    if has_email:
        query += " AND email IS NOT NULL AND email != ''"

    query += """
        ORDER BY score DESC, reviews_count DESC
        LIMIT 300
    """

    with db.get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return render_template(
        "index.html",
        stats=stats,
        businesses=rows,
        search=search,
        status=status,
        no_website=no_website,
        has_email=has_email,
    )
@app.route("/business/<int:business_id>")
def business(business_id):
    with db.get_connection() as conn:
        business = conn.execute(
            "SELECT * FROM businesses WHERE id = ?",
            (business_id,),
        ).fetchone()

    return render_template(
        "business.html",
        business=business,
    )

@app.route("/business/<int:business_id>/discard", methods=["POST"])
def discard_business(business_id):
    db.set_business_status(business_id, "descartado")
    return redirect(f"/business/{business_id}")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
