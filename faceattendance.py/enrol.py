"""Registering faces: live enrolment from the camera (quality-checked) and
rebuilding the face database from the saved photos."""
import glob
import os
import re
import time

import cv2

import repo
from config import DATA_DIR, get_connection
from engine import FaceEngine

# (name, how many photos, text shown to the person)
STEPS = (("centre", 6, "Look straight at the camera"),
         ("turn_left", 3, "Turn your head slightly to YOUR LEFT"),
         ("turn_right", 3, "Turn your head slightly to YOUR RIGHT"))
MIN_SAMPLES = 8
TIMEOUT = 120          # seconds
PHOTO_RE = re.compile(r"^user\.(\d+)\.(\d+)\.jpe?g$", re.IGNORECASE)


def pose_bin(yaw):
    if abs(yaw) < 0.12:
        return "centre"
    if yaw > 0.22:
        return "turn_left"        # nose moves to the right of the raw picture = person's left
    if yaw < -0.22:
        return "turn_right"
    return None


def _padded_crop(frame, box, pad=0.4, size=300):
    h, w = frame.shape[:2]
    x, y, bw, bh = box
    half = int(max(bw, bh) * (1 + pad) / 2)
    cx, cy = x + bw // 2, y + bh // 2
    crop = frame[max(0, cy - half):min(h, cy + half), max(0, cx - half):min(w, cx + half)]
    return cv2.resize(crop, (size, size))


def _text(img, text, y, color=(255, 255, 255)):
    cv2.putText(img, text, (14, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
    cv2.putText(img, text, (14, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)


def remove_photos(student_id):
    removed = 0
    for path in glob.glob(os.path.join(DATA_DIR, f"user.{int(student_id)}.*")):
        os.remove(path)
        removed += 1
    return removed


def enrol_student(student_id, user):
    """Open the camera and collect good, varied face samples. Nothing is changed
    unless at least MIN_SAMPLES good samples were collected. Returns that count
    (0 when cancelled or failed). Raises RuntimeError if the camera is unavailable."""
    engine = FaceEngine()
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise RuntimeError("Could not open the camera.")
    wanted = {name: count for name, count, _ in STEPS}
    got = {name: [] for name in wanted}        # name -> [(crop, vector)]
    last_taken = 0.0
    started = time.time()
    try:
        while time.time() - started < TIMEOUT:
            ok, frame = cap.read()
            if not ok:
                break
            faces = engine.detect(frame)
            view = frame.copy()
            target = next((s for s in STEPS if len(got[s[0]]) < s[1]), None)
            if target is None:
                break
            hint, color = target[2], (255, 255, 255)
            if len(faces) == 0:
                hint, color = "No face found", (0, 165, 255)
            elif len(faces) > 1:
                hint, color = "Only one person please", (0, 165, 255)
            else:
                face = faces[0]
                x, y, w, h = face.box
                good, why = engine.quality(frame, face)
                cv2.rectangle(view, (x, y), (x + w, y + h), (0, 255, 0) if good else (0, 165, 255), 2)
                if not good:
                    hint, color = why, (0, 165, 255)
                else:
                    pose = pose_bin(face.yaw)
                    if pose in got and len(got[pose]) < wanted[pose] and time.time() - last_taken > 0.35:
                        got[pose].append((_padded_crop(frame, face.box), engine.embed(frame, face)))
                        last_taken = time.time()
            total = sum(len(v) for v in got.values())
            view = cv2.flip(view, 1)           # mirror view feels natural
            _text(view, f"Student {student_id}: {total}/{sum(wanted.values())} photos", 28)
            _text(view, hint, 60, color)
            _text(view, "Esc = cancel", view.shape[0] - 14)
            cv2.imshow("Face enrolment", view)
            if cv2.waitKey(1) & 0xFF == 27:
                got = {name: [] for name in wanted}
                break
            if cv2.getWindowProperty("Face enrolment", cv2.WND_PROP_VISIBLE) < 1:
                got = {name: [] for name in wanted}
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

    samples = [item for name in wanted for item in got[name]]
    if len(samples) < MIN_SAMPLES:
        return 0
    os.makedirs(DATA_DIR, exist_ok=True)
    remove_photos(student_id)                  # a re-enrolment replaces the old photos
    for n, (crop, _vec) in enumerate(samples, start=1):
        cv2.imwrite(os.path.join(DATA_DIR, f"user.{int(student_id)}.{n}.jpg"), crop)
    repo.save_templates(student_id, [vec for _c, vec in samples])
    repo.audit(user, "face_enrol", f"student {student_id}: {len(samples)} samples")
    return len(samples)


def _spread(items, count):
    if len(items) <= count:
        return list(items)
    step = len(items) / count
    return [items[int(i * step)] for i in range(count)]


def rebuild_templates(user, per_student=40):
    """Re-read every saved photo and rebuild the face database.
    Returns [(student_id, name, usable_photos, total_photos)]. A student whose
    photos are all unusable keeps their existing templates."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Student_id, Name FROM student ORDER BY CAST(Student_id AS UNSIGNED)")
        students = cur.fetchall()
    finally:
        conn.close()

    photos = {}
    if os.path.isdir(DATA_DIR):
        for file in sorted(os.listdir(DATA_DIR)):
            m = PHOTO_RE.match(file)
            if m:
                photos.setdefault(str(int(m.group(1))), []).append(os.path.join(DATA_DIR, file))

    engine = FaceEngine()
    report = []
    for sid, name in students:
        files = _spread(photos.get(str(int(sid)), []) if str(sid).isdigit() else [], per_student)
        vectors = []
        for path in files:
            img = cv2.imread(path)
            if img is None:
                continue
            p = img.shape[0] // 2          # old photos are tight crops; add context for the detector
            img = cv2.copyMakeBorder(img, p, p, p, p, cv2.BORDER_REPLICATE)
            faces = engine.detect(img)
            if faces and faces[0].score >= 0.8:
                vectors.append(engine.embed(img, faces[0]))
        if vectors:
            repo.save_templates(sid, vectors)
        report.append((sid, name, len(vectors), len(files)))
    repo.audit(user, "train", "; ".join(f"{s}:{u}/{t}" for s, _n, u, t in report))
    return report
