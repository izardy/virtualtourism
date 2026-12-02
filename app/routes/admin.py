import json
import os
import secrets
from functools import wraps
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Destination, Hotspot, User
from ..services.uploads import UploadError, delete_upload, save_upload

bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*a, **kw):
        if not current_user.is_admin:
            abort(403)
        return fn(*a, **kw)
    return wrapper


@bp.before_request
def check_csrf():
    if request.method == "POST":
        if not (current_user.is_authenticated and current_user.is_admin):
            abort(403)                       # before the token check, so a visitor learns nothing from the error
        sent = request.form.get("_csrf", "")
        if not sent or not secrets.compare_digest(sent, session.get("_csrf", "")):
            abort(400, "Invalid form token. Reload the page and try again.")


def _redirect(dest_id=None):
    return redirect(url_for("admin.dashboard", dest=dest_id) if dest_id else url_for("admin.dashboard"))


def _text(name, limit=5000):
    return (request.form.get(name) or "").strip()[:limit]


def _float(name):
    raw = (request.form.get(name) or "0").strip() or "0"
    try:
        return float(raw)
    except ValueError:
        raise UploadError(f"{name.replace('_', ' ')} must be a number")


# ---------------------------------------------------------------- dashboard
@bp.route("/")
@admin_required
def dashboard():
    destinations = Destination.query.order_by(Destination.name).all()
    selected = db.session.get(Destination, request.args.get("dest", type=int) or 0) or (destinations[0] if destinations else None)
    users = User.query.order_by(User.created_at.desc()).limit(50).all()
    return render_template("admin.html", destinations=destinations, selected=selected, users=users)


# ---------------------------------------------------------------- destinations
def _apply_destination(d):
    name = _text("name", 200)
    if not name:
        raise UploadError("Name is required")
    d.name, d.location = name, _text("location", 200)
    d.category, d.description = _text("category", 100), _text("description", 20000)
    for field, kind in (("thumbnail", "image"), ("hero_image", "image"), ("model_path", "model")):
        new = save_upload(request.files.get(field), kind)
        if new:
            old = getattr(d, field)
            setattr(d, field, new)
            if old and old != new:
                db.session.flush()
                delete_upload(old)


@bp.route("/destinations", methods=["POST"])
@admin_required
def create_destination():
    d = Destination(is_published=0)        # new destinations start as drafts: check them, then press "Draft" to publish
    try:
        _apply_destination(d)
    except UploadError as e:
        flash(str(e), "error")
        return _redirect()
    db.session.add(d)
    db.session.commit()
    flash(f"Added {d.name} as a draft. Check it, then publish it from the Draft button.", "success")
    return _redirect(d.id)


@bp.route("/destinations/<int:dest_id>", methods=["POST"])
@admin_required
def update_destination(dest_id):
    d = db.session.get(Destination, dest_id) or abort(404)
    try:
        _apply_destination(d)
    except UploadError as e:
        db.session.rollback()
        flash(str(e), "error")
        return _redirect(dest_id)
    db.session.commit()
    flash("Destination saved.", "success")
    return _redirect(dest_id)


@bp.route("/destinations/<int:dest_id>/publish", methods=["POST"])
@admin_required
def toggle_publish(dest_id):
    d = db.session.get(Destination, dest_id) or abort(404)
    d.is_published = 0 if d.is_published else 1
    db.session.commit()
    flash(f"{'Published' if d.is_published else 'Unpublished'}: {d.name}.", "success")
    return _redirect(dest_id)


@bp.route("/destinations/<int:dest_id>/feature", methods=["POST"])
@admin_required
def toggle_feature(dest_id):
    d = db.session.get(Destination, dest_id) or abort(404)
    if not d.is_featured:
        # only one featured at a time
        Destination.query.update({"is_featured": 0})
        d.is_featured = 1
    else:
        d.is_featured = 0
    db.session.commit()
    flash(f"{'Set as featured' if d.is_featured else 'Removed from featured'}: {d.name}.", "success")
    return _redirect(dest_id)


@bp.route("/destinations/<int:dest_id>/delete", methods=["POST"])
@admin_required
def delete_destination(dest_id):
    d = db.session.get(Destination, dest_id) or abort(404)
    # two-step confirm: the form must include confirm_name matching the destination name
    if request.form.get("confirm_name", "").strip() != d.name:
        flash("Name did not match. Destination was NOT deleted.", "error")
        return _redirect(dest_id)
    files = [d.thumbnail, d.hero_image, d.model_path] + [x for h in d.hotspots for x in (h.image_path, h.audio_path)]
    db.session.delete(d)
    db.session.commit()
    for f in files:
        delete_upload(f)
    flash("Destination deleted.", "success")
    return _redirect()


# ---------------------------------------------------------------- hotspots
def _apply_hotspot(h):
    title = _text("title", 200)
    if not title:
        raise UploadError("Title is required")
    h.title, h.description = title, _text("description", 20000)
    h.x_position, h.y_position, h.z_position = _float("x_position"), _float("y_position"), _float("z_position")
    for field, kind in (("image_path", "image"), ("audio_path", "audio")):
        new = save_upload(request.files.get(field.replace("_path", "")), kind)
        if new:
            old = getattr(h, field)
            setattr(h, field, new)
            if old and old != new:
                db.session.flush()
                delete_upload(old)


@bp.route("/destinations/<int:dest_id>/hotspots", methods=["POST"])
@admin_required
def create_hotspot(dest_id):
    db.session.get(Destination, dest_id) or abort(404)
    h = Hotspot(destination_id=dest_id)
    # assign the next sort_order
    h.sort_order = db.session.query(db.func.coalesce(db.func.max(Hotspot.sort_order), -1)).filter_by(destination_id=dest_id).scalar() + 1
    try:
        _apply_hotspot(h)
    except UploadError as e:
        flash(str(e), "error")
        return _redirect(dest_id)
    db.session.add(h)
    db.session.commit()
    flash(f"Hotspot '{h.title}' created.", "success")
    return _redirect(dest_id)


@bp.route("/hotspots/<int:hid>", methods=["POST"])
@admin_required
def update_hotspot(hid):
    h = db.session.get(Hotspot, hid) or abort(404)
    try:
        _apply_hotspot(h)
    except UploadError as e:
        db.session.rollback()
        flash(str(e), "error")
        return _redirect(h.destination_id)
    db.session.commit()
    flash("Hotspot saved.", "success")
    return _redirect(h.destination_id)


@bp.route("/hotspots/<int:hid>/move", methods=["POST"])
@admin_required
def move_hotspot(hid):
    h = db.session.get(Hotspot, hid) or abort(404)
    direction = request.form.get("direction")
    peers = Hotspot.query.filter_by(destination_id=h.destination_id).order_by(Hotspot.sort_order).all()
    idx = next((i for i, p in enumerate(peers) if p.id == h.id), None)
    if idx is None:
        return _redirect(h.destination_id)
    swap_idx = idx - 1 if direction == "up" else idx + 1
    if 0 <= swap_idx < len(peers):
        peers[idx].sort_order, peers[swap_idx].sort_order = peers[swap_idx].sort_order, peers[idx].sort_order
        db.session.commit()
    return _redirect(h.destination_id)


@bp.route("/hotspots/<int:hid>/delete", methods=["POST"])
@admin_required
def delete_hotspot(hid):
    h = db.session.get(Hotspot, hid) or abort(404)
    dest_id, files = h.destination_id, [h.image_path, h.audio_path]
    db.session.delete(h)
    db.session.commit()
    for f in files:
        delete_upload(f)
    flash("Hotspot deleted.", "success")
    return _redirect(dest_id)


# ---------------------------------------------------------------- sync hotspots from build output
@bp.route("/destinations/<int:dest_id>/sync-hotspots", methods=["POST"])
@admin_required
def sync_hotspots(dest_id):
    d = db.session.get(Destination, dest_id) or abort(404)
    from ..destinations import site_of
    site = site_of(d)
    if not site:
        flash("Cannot determine site name from the model path.", "error")
        return _redirect(dest_id)
    hotspots_file = os.path.join(current_app.root_path, "..", "blender", "out", site, "hotspots.json")
    if not os.path.isfile(hotspots_file):
        # try the legacy flat path
        hotspots_file = os.path.join(current_app.root_path, "..", "blender", "out", "hotspots.json")
    if not os.path.isfile(hotspots_file):
        flash(f"Build output not found at blender/out/{site}/hotspots.json — run twin_pipeline.py first.", "error")
        return _redirect(dest_id)
    data = json.load(open(hotspots_file))
    updated, created = 0, 0
    for slug, v in data.items():
        title = slug.replace("-", " ").title()
        x, y, z = v["gltf_xyz"]
        h = next((hs for hs in d.hotspots if hs.title.lower() == title.lower()), None)
        if h:
            h.x_position, h.y_position, h.z_position = x, y, z
            updated += 1
        else:
            # create a stub so the position is at least recorded
            nh = Hotspot(destination_id=dest_id, title=title, x_position=x, y_position=y, z_position=z,
                         sort_order=len(d.hotspots))
            db.session.add(nh)
            created += 1
    db.session.commit()
    flash(f"Synced hotspot positions from build: {updated} updated, {created} new stubs created.", "success")
    return _redirect(dest_id)


# ---------------------------------------------------------------- narration text (read only via API for the panel)
@bp.route("/hotspots/<int:hid>/narration")
@admin_required
def narration_text(hid):
    h = db.session.get(Hotspot, hid) or abort(404)
    from ..destinations import site_of
    site = site_of(h.destination)
    slug = h.title.lower().replace(" ", "-")
    path = os.path.join(current_app.root_path, "..", "content", "narration", site, f"{slug}.txt") if site else None
    if path and os.path.isfile(path):
        return open(path).read()
    # try flat path
    path2 = os.path.join(current_app.root_path, "..", "content", "narration", f"{slug}.txt")
    if os.path.isfile(path2):
        return open(path2).read()
    return "", 404
