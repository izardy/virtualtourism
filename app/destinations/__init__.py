"""Destinations shipped with the app: one module per destination (copy muzium_perang.py to add one, then list it in ALL).

Each module defines SITE, DESTINATION, HOTSPOTS and optionally THEME. Destinations added through the admin panel need no
module: they get DEFAULT_THEME.
"""
import os

from . import muzium_perang

ALL = [muzium_perang]

# the viewer's wording; {name} is replaced by the destination's name
DEFAULT_THEME = dict(
    loading_chip="Entering {name}",
    begin_button="Begin the tour",
    chapter_title="{name}",
    guided_title="Guided tour",
    guided_length="Sit back and listen",
    guided_body="A narrator walks you through every story. You cannot steer, but you can look around freely. "
                "In a headset the guide moves with soft fades to keep you comfortable.",
    intro_label="Welcome",
    end_chip="The tour is over",
    haunt="on",                      # "off" for a destination where eerie night effects would not suit
)


def site_of(dest):
    """Site name of a destination row: the stem of its model file (static/models/<site>.glb)."""
    return os.path.splitext(os.path.basename(dest.model_path))[0] if dest and dest.model_path else None


def theme_for(dest):
    site = site_of(dest)
    mod = next((m for m in ALL if m.SITE == site), None)
    t = dict(DEFAULT_THEME, **getattr(mod, "THEME", {}))
    return {k: v.format(name=dest.name) for k, v in t.items()}
