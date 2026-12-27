"""The photo-quality gate that keeps blurry, dark or badly framed faces out of the face database."""
import numpy as np

from engine import Face, FaceEngine

STRAIGHT = [40, 50, 80, 50, 60, 70, 45, 90, 75, 90]       # eyes, nose, mouth corners


def make_face(x=200, y=100, w=150, h=150, score=0.95, landmarks=STRAIGHT):
    return Face(np.array([x, y, w, h, *landmarks, score], dtype=np.float32))


def textured(brightness=127):
    rng = np.random.default_rng(1)
    noise = rng.integers(0, 255, (480, 640, 3)).astype(np.float32)
    return np.clip(noise * (brightness / 127.0), 0, 255).astype(np.uint8)


def check(image, face, frontal=False):
    return FaceEngine.quality(None, image, face, frontal)      # the check uses no engine state


def test_good_face_is_accepted():
    assert check(textured(), make_face()) == (True, "OK")


def test_face_touching_the_edge_is_rejected():
    ok, hint = check(textured(), make_face(x=-5))
    assert not ok and "centre" in hint


def test_small_face_is_rejected():
    ok, hint = check(textured(), make_face(w=60, h=60))
    assert not ok and "closer" in hint


def test_unsure_detection_is_rejected():
    ok, hint = check(textured(), make_face(score=0.6))
    assert not ok and "not clear" in hint


def test_dark_picture_is_rejected():
    ok, hint = check(textured(brightness=10), make_face())
    assert not ok and "dark" in hint


def test_overexposed_picture_is_rejected():
    ok, hint = check(np.full((480, 640, 3), 255, dtype=np.uint8), make_face())
    assert not ok and "bright" in hint


def test_blurry_picture_is_rejected():
    ok, hint = check(np.full((480, 640, 3), 128, dtype=np.uint8), make_face())
    assert not ok and "blurry" in hint


def test_turned_head_is_rejected_only_when_frontal_is_required():
    turned = [40, 50, 80, 50, 100, 70, 45, 90, 75, 90]        # nose far to one side
    face = make_face(landmarks=turned)
    assert check(textured(), face, frontal=False)[0] is True
    ok, hint = check(textured(), face, frontal=True)
    assert not ok and "straight" in hint
