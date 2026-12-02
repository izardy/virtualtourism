"""Tiny schema upgrade for SQLite databases created before a column existed (no Alembic needed for this app).

`db.create_all()` creates missing tables but never adds columns to existing ones, so a database made by an older
version would crash on the new admin columns. `ensure_schema()` adds what is missing and fills sensible values. It is
safe to run on every start.
"""
from sqlalchemy import inspect, text

from .extensions import db

# table -> [(column, SQL type and default)]
NEW_COLUMNS = {
    "hotspots": [("sort_order", "INTEGER NOT NULL DEFAULT 0")],
    "destinations": [("is_published", "INTEGER NOT NULL DEFAULT 1"), ("is_featured", "INTEGER NOT NULL DEFAULT 0")],
}


def ensure_schema():
    insp = inspect(db.engine)
    added = []
    for table, cols in NEW_COLUMNS.items():
        if table not in insp.get_table_names():
            continue
        have = {c["name"] for c in insp.get_columns(table)}
        for name, ddl in cols:
            if name not in have:
                db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
                added.append(f"{table}.{name}")
    if "hotspots.sort_order" in added:
        # keep the order the hotspots already had (by id) within each destination
        rows = db.session.execute(text("SELECT id, destination_id FROM hotspots ORDER BY destination_id, id")).fetchall()
        n = {}
        for hid, did in rows:
            db.session.execute(text("UPDATE hotspots SET sort_order=:o WHERE id=:i"), {"o": n.get(did, 0), "i": hid})
            n[did] = n.get(did, 0) + 1
    if "destinations.is_featured" in added:
        db.session.execute(text("UPDATE destinations SET is_featured=1 WHERE id=(SELECT MIN(id) FROM destinations)"))
    if added:
        db.session.commit()
    return added
