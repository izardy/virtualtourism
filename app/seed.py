from .extensions import db
from .models import Destination, Hotspot
from .destinations import ALL


def seed_if_empty():
    """Add every shipped destination that is not in the database yet (matched by name). Safe to call on every start;
    rows that already exist are left alone (use sync_destinations to push changes)."""
    added = False
    for mod in ALL:
        if Destination.query.filter_by(name=mod.DESTINATION["name"]).first():
            continue
        dest = Destination(**mod.DESTINATION)
        db.session.add(dest)
        db.session.flush()
        for i, h in enumerate(mod.HOTSPOTS):
            db.session.add(Hotspot(destination_id=dest.id, sort_order=i, **h))
        added = True
    if added:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise


def sync_destinations():
    """Push the shipped destination modules into the database: add missing destinations and hotspots, update the fields
    of existing ones (destination by name, hotspot by title). Hotspots added in the admin panel are kept."""
    report = []
    for mod in ALL:
        dest = Destination.query.filter_by(name=mod.DESTINATION["name"]).first()
        if dest is None:
            dest = Destination(**mod.DESTINATION); db.session.add(dest); db.session.flush(); report.append(f"added {dest.name}")
        else:
            for k, v in mod.DESTINATION.items(): setattr(dest, k, v)
            report.append(f"updated {dest.name}")
        by_title = {h.title: h for h in dest.hotspots}
        for i, h in enumerate(mod.HOTSPOTS):
            row = by_title.get(h["title"])
            if row is None:
                db.session.add(Hotspot(destination_id=dest.id, sort_order=i, **h)); report.append(f"  + {h['title']}")
            else:
                for k, v in h.items(): setattr(row, k, v)           # the order an admin set by hand is kept
    db.session.commit()
    return report
