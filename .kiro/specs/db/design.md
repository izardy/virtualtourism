# Design: Database and Seed Data

## Overview
Three SQLAlchemy models in `app/models/`, one shared `db = SQLAlchemy()` instance. Tables are created with `db.create_all()` at startup. `create_all()` never adds columns to an existing table, so `app/db_migrate.py: ensure_schema()` adds the newer columns to a database made by an older version (no Alembic).

## Models
```python
class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = Integer PK
    email = String(255), nullable
    username = String(120), not null
    avatar_url = String(500)
    provider = String(20), not null          # google | microsoft | github
    provider_id = String(255), not null
    created_at = DateTime, default=datetime.utcnow
    __table_args__ = (UniqueConstraint("provider", "provider_id"),)

class Destination(db.Model):
    __tablename__ = "destinations"
    id, name (not null), description (Text), location, category,
    thumbnail, hero_image, model_path
    is_published (Integer, default 1), is_featured (Integer, default 0)    # added 2026-12-02
    hotspots = relationship("Hotspot", backref="destination",
                            cascade="all, delete-orphan", order_by="Hotspot.sort_order")

class Hotspot(db.Model):
    __tablename__ = "hotspots"
    id, destination_id (FK destinations.id, not null), title (not null),
    description (Text), sort_order (Integer, default 0),                  # added 2026-12-02
    x_position, y_position, z_position (Float, default 0.0),
    image_path, audio_path
```
Paths are stored relative to `static/` (for example `models/muzium_perang.glb`).

## Design notes
- Fields match the specified schema exactly. Interesting facts are stored inside `description` (paragraph, then a `Facts:` bullet list), avoiding extra columns. `to_dict()` splits them for the API.
- Gallery images for a destination are derived from the hotspot `image_path` values plus `hero_image`, so no gallery table is needed.
- SQLite foreign keys are enabled with a `PRAGMA foreign_keys=ON` connect listener so cascade delete works.
- The database URI defaults to `sqlite:///virtualtourism.db` (instance folder resolved by Flask-SQLAlchemy) and can be overridden by `DATABASE_URL`.

## Seed
`app/seed.py: seed_if_empty()` is called inside the app context after `create_all()`. It checks `Destination.query.count() == 0`, then inserts Muzium Perang Penang and its 10 hotspots from `seed_data.py` (see content spec for text and coordinates). Because it runs only on an empty table, repeated runs create no duplicates.

## Error handling
Commit inside try/except with `db.session.rollback()` on failure; log and re-raise at startup so a broken seed is visible.

## Testing
Create an in-memory DB, run seed twice, assert 1 destination and 10 hotspots; delete the destination and assert 0 hotspots remain.

## As built
- Database file: `instance/virtualtourism.db` (Flask-SQLAlchemy resolves `sqlite:///virtualtourism.db` into the instance folder); override with `DATABASE_URL`.
- Seed: `app/seed_data.py` holds the destination text, 10 hotspots (positions in glTF metres from the Blender export) and asset paths; `app/seed.py: seed_if_empty()` runs inside `create_app`.
- Verified: a fresh database started under gunicorn with two workers (`--preload`) produced exactly 1 destination and 10 hotspots.
- Deleting a destination cascades to its hotspots (`PRAGMA foreign_keys=ON` listener).

## As built: destination modules, order, publishing (2026-12-02)
- **Seed source:** `app/seed_data.py` no longer exists. Each destination is a module in `app/destinations/` (`DESTINATION`, `HOTSPOTS`, optional `THEME`), listed in `ALL`. `seed_if_empty()` adds shipped destinations that are missing (matched by name) and writes `sort_order` from the list order; `flask --app app sync-destinations` adds or updates rows without deleting, and keeps an order an admin set by hand.
- **`sort_order`:** hotspots are listed, toured and shown in this order (the admin panel moves them up and down). New hotspots go last.
- **`is_published`:** 0 = draft. Drafts are hidden from the landing page, Explore, `/destination/<id>`, `/viewer/<id>` and the API for everyone except admins. Destinations created in the admin panel start as drafts; shipped ones are live.
- **`is_featured`:** at most one destination is featured (the landing hero); with none featured the first live destination is used.
- **`ensure_schema()`:** runs at every start after `create_all()`. For an older database it adds the three columns, numbers each destination's hotspots in their old id order, and features the first destination. Tested on a copy of a database made before the change; a second run changes nothing.

