"""Download the two OpenCV face models (about 39 MB) into models/.
Run once:  python download_models.py"""
from engine import ensure_models

if __name__ == "__main__":
    print("Models are in:", ensure_models())
