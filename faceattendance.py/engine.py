"""Face detection and recognition (OpenCV YuNet detector + SFace recogniser).

Both are small neural-network models that ship inside OpenCV; the two model
files are downloaded once into ``models/`` by ``download_models.py``.
"""
import os
import urllib.request

import cv2
import numpy as np

from config import MODELS_DIR, MIN_SHARPNESS, MIN_FACE_WIDTH
from rules import yaw_from_landmarks

MODEL_FILES = {
    "face_detection_yunet_2023mar.onnx":
        "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
    "face_recognition_sface_2021dec.onnx":
        "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx",
}


def ensure_models():
    """Download any missing model file (a public OpenCV model, about 39 MB in total)."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    for name, url in MODEL_FILES.items():
        target = os.path.join(MODELS_DIR, name)
        if os.path.isfile(target) and os.path.getsize(target) > 100_000:
            continue
        part = target + ".part"
        urllib.request.urlretrieve(url, part)
        os.replace(part, target)
    return MODELS_DIR


class Face:
    def __init__(self, row):
        self.row = row.astype(np.float32)
        x, y, w, h = (int(round(v)) for v in row[:4])
        self.box = (x, y, w, h)
        self.score = float(row[14])
        self.landmarks = row[4:14].reshape(5, 2)

    @property
    def yaw(self):
        return yaw_from_landmarks(self.landmarks)


class FaceEngine:
    def __init__(self, score_threshold=0.7, max_side=640):
        ensure_models()
        self.max_side = max_side
        self._detector = cv2.FaceDetectorYN.create(
            os.path.join(MODELS_DIR, "face_detection_yunet_2023mar.onnx"), "",
            (320, 320), score_threshold, 0.3, 5000)
        self._recognizer = cv2.FaceRecognizerSF.create(
            os.path.join(MODELS_DIR, "face_recognition_sface_2021dec.onnx"), "")

    def detect(self, bgr):
        """All faces in the picture, largest first."""
        h, w = bgr.shape[:2]
        scale = 1.0
        small = bgr
        if max(h, w) > self.max_side:
            scale = self.max_side / max(h, w)
            small = cv2.resize(bgr, (int(w * scale), int(h * scale)))
        self._detector.setInputSize((small.shape[1], small.shape[0]))
        _, rows = self._detector.detect(small)
        if rows is None:
            return []
        faces = []
        for row in rows:
            row = row.copy()
            row[:14] /= scale                      # back to the original picture size
            faces.append(Face(row))
        faces.sort(key=lambda f: f.box[2] * f.box[3], reverse=True)
        return faces

    def embed(self, bgr, face):
        """128 numbers describing the face, scaled to length 1."""
        aligned = self._recognizer.alignCrop(bgr, face.row)
        vec = self._recognizer.feature(aligned).flatten().astype(np.float32)
        return vec / (np.linalg.norm(vec) + 1e-9)

    def quality(self, bgr, face, frontal=False):
        """(ok, hint). Only good photos are allowed into the face database."""
        h, w = bgr.shape[:2]
        x, y, fw, fh = face.box
        if x < 0 or y < 0 or x + fw > w or y + fh > h:
            return False, "Move to the centre of the picture"
        if fw < MIN_FACE_WIDTH:
            return False, "Move closer to the camera"
        if face.score < 0.85:
            return False, "Face not clear"
        crop = cv2.cvtColor(bgr[y:y + fh, x:x + fw], cv2.COLOR_BGR2GRAY)
        crop = cv2.resize(crop, (112, 112))
        if crop.mean() < 45:
            return False, "Too dark - add light"
        if crop.mean() > 215:
            return False, "Too bright"
        if cv2.Laplacian(crop, cv2.CV_64F).var() < MIN_SHARPNESS:
            return False, "Hold still (blurry)"
        if frontal and abs(face.yaw) > 0.3:
            return False, "Look straight at the camera"
        return True, "OK"
