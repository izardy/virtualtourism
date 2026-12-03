import os
from flask import Blueprint, abort, current_app, jsonify
from flask_login import current_user
from ..extensions import db
from ..models import Destination

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/destinations")
def destinations():
    q = Destination.query.order_by(Destination.name)
    if not (current_user.is_authenticated and current_user.is_admin): q = q.filter_by(is_published=1)   # drafts stay hidden
    return jsonify([d.to_dict() for d in q])


@bp.route("/destinations/<int:dest_id>/hotspots")
def hotspots(dest_id):
    dest = db.session.get(Destination, dest_id) or abort(404)
    if not dest.is_published and not (current_user.is_authenticated and current_user.is_admin): abort(404)
    return jsonify({"destination": dest.to_dict(), "hotspots": [h.to_dict() for h in dest.hotspots],
                    "points_url": _data_url(dest, "points"), "tour_url": _data_url(dest, "tour"),
                    "intro_map_url": _data_url(dest, "intro_map")})


def _data_url(dest, kind):
    """Optional JSON next to the model: static/data/<model name>_points.json (map labels), _tour.json (guided tour) or
    _intro_map.json (opening flight over the country and state, content/make_intro_map.py)."""
    if not dest.model_path:
        return None
    stem = os.path.splitext(os.path.basename(dest.model_path))[0]
    rel = f"data/{stem}_{kind}.json"
    return f"/static/{rel}" if os.path.isfile(os.path.join(current_app.root_path, "static", rel)) else None
