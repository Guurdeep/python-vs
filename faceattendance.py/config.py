"""Shared settings, database connection and picture helpers.

Login details and tunable limits are NOT stored in the source code. They are
read from environment variables or from a local ``.env`` file next to this
script (see ``.env.example``).
"""
import os

import sys

# next to the program: the source folder, or the folder of the .exe when packaged
BASE_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__)))


def _load_env_file():
    path = os.path.join(BASE_DIR, ".env")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file()


def env_float(name, default):
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return float(default)


def env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return int(default)


# ------------------------------------------------------------------ folders
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
LOG_DIR = os.path.join(BASE_DIR, "logs")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
# folder with the header, button and background pictures (set FA_IMAGE_DIR in .env)
IMAGE_DIR = os.environ.get("FA_IMAGE_DIR", os.path.join(BASE_DIR, "images"))

# ------------------------------------------------------- recognition limits
MATCH_THRESHOLD = env_float("FA_MATCH_THRESHOLD", 0.45)   # cosine score to accept a face
MATCH_MARGIN = env_float("FA_MATCH_MARGIN", 0.08)         # best must beat 2nd best by this
MIN_SHARPNESS = env_float("FA_MIN_SHARPNESS", 25)         # enrolment photo blur limit
MIN_FACE_WIDTH = env_int("FA_MIN_FACE_WIDTH", 90)         # pixels, enrolment
# ----------------------------------------------------------- attendance rules
LATE_AFTER_MIN = env_int("FA_LATE_AFTER_MIN", 10)         # minutes after start = Late
MIN_PERCENT = env_int("FA_MIN_PERCENT", 75)               # warning line on the dashboard

DEVELOPER_NAME = os.environ.get("FA_DEVELOPER_NAME", "the developer")


# ----------------------------------------------------------------- database
def get_connection():
    import mysql.connector
    return mysql.connector.connect(
        host=os.environ.get("FA_DB_HOST", "localhost"),
        user=os.environ.get("FA_DB_USER", "root"),
        password=os.environ.get("FA_DB_PASSWORD", ""),
        database=os.environ.get("FA_DB_NAME", "face_recognizer"),
    )


# ----------------------------------------------------------------- pictures
def load_image(name, size=None, fallback="#1f3a5f"):
    """Open a picture from IMAGE_DIR. A missing file gives a plain coloured
    block instead of crashing the window."""
    from PIL import Image
    try:
        img = Image.open(os.path.join(IMAGE_DIR, name)).convert("RGB")
    except Exception:
        img = Image.new("RGB", size or (200, 200), fallback)
    if size:
        img = img.resize(size, Image.Resampling.LANCZOS)
    return img


def load_photo(name, size=None):
    from PIL import ImageTk
    return ImageTk.PhotoImage(load_image(name, size))


def add_header(root, names, height=130):
    """Banner of pictures across the top of a window."""
    import tkinter as tk
    width = root.winfo_screenwidth()
    keep = []
    for i, name in enumerate(names):
        x0 = width * i // len(names)
        x1 = width * (i + 1) // len(names)
        photo = load_photo(name, (x1 - x0, height))
        keep.append(photo)
        tk.Label(root, image=photo).place(x=x0, y=0, width=x1 - x0, height=height)
    root._header_photos = keep  # keep a reference so Tk does not drop them
    return keep


def add_background(root, top, name="backgnd.png"):
    """Full-width background picture below the header. Returns the label."""
    import tkinter as tk
    width = root.winfo_screenwidth()
    height = root.winfo_screenheight() - top
    photo = load_photo(name, (width, height))
    label = tk.Label(root, image=photo)
    label.place(x=0, y=top, width=width, height=height)
    label.image = photo
    return label
