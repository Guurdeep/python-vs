"""Application log: logs/app.log (rotating, so it never grows without limit)."""
import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from config import LOG_DIR


def setup():
    os.makedirs(LOG_DIR, exist_ok=True)
    handler = RotatingFileHandler(os.path.join(LOG_DIR, "app.log"), maxBytes=500_000,
                                  backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not any(isinstance(h, RotatingFileHandler) for h in root.handlers):
        root.addHandler(handler)

    def hook(exc_type, exc, tb):
        logging.getLogger("faceattendance").error("Uncaught error", exc_info=(exc_type, exc, tb))
        sys.__excepthook__(exc_type, exc, tb)
    sys.excepthook = hook
    logging.getLogger("faceattendance").info("Application started")
