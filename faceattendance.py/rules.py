"""Pure decision logic (no camera, database or windows), so it can be tested."""
from collections import deque

import numpy as np


def status_for(started, now, late_after_min):
    """Present up to `late_after_min` minutes after the class started, else Late."""
    return "Present" if (now - started).total_seconds() <= late_after_min * 60 else "Late"


def student_percentages(rows):
    """rows: (student_id, name, status). Present and Late count as attended,
    Absent counts against, Excused is left out. Returns
    {student_id: (name, attended, total, percent or None)}."""
    agg = {}
    for sid, name, status in rows:
        entry = agg.setdefault(sid, [name, 0, 0])
        if status in ("Present", "Late"):
            entry[1] += 1
        if status in ("Present", "Late", "Absent"):
            entry[2] += 1
    return {sid: (n, att, tot, round(100.0 * att / tot, 1) if tot else None)
            for sid, (n, att, tot) in agg.items()}


def below_threshold(percentages, minimum):
    out = [(sid, *v) for sid, v in percentages.items() if v[3] is not None and v[3] < minimum]
    return sorted(out, key=lambda r: r[4])


def identify(templates, feature, threshold, margin, top_k=3):
    """templates: {student_id: array(n, 128)} of unit vectors; feature: unit vector.
    Returns (student_id or None, best_score, second_best_score). A face is accepted
    only if it is above `threshold` AND clearly better than the next student."""
    scores = {}
    for sid, matrix in templates.items():
        top = np.sort(matrix @ feature)[::-1][:top_k]
        scores[sid] = float(top.mean())
    if not scores:
        return None, 0.0, 0.0
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best_id, best = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else -1.0
    if best >= threshold and (best - second) >= margin:
        return best_id, best, second
    return None, best, second


def yaw_from_landmarks(landmarks):
    """Rough left/right head turn from the 5 face landmarks
    (right eye, left eye, nose, mouth corners). 0 = facing the camera."""
    right_eye, left_eye, nose = landmarks[0], landmarks[1], landmarks[2]
    eye_distance = abs(left_eye[0] - right_eye[0])
    if eye_distance < 1:
        return 0.0
    return float((nose[0] - (right_eye[0] + left_eye[0]) / 2.0) / eye_distance)


class LivenessTracker:
    """A flat photo held up to the camera does not turn its head. A person is
    'live' once their head has moved by `min_range` within `window` seconds."""

    def __init__(self, min_range=0.22, window=5.0):
        self.min_range = min_range
        self.window = window
        self._history = {}

    def update(self, key, t, yaw):
        history = self._history.setdefault(key, deque())
        history.append((t, yaw))
        while history and t - history[0][0] > self.window:
            history.popleft()
        values = [y for _, y in history]
        return (max(values) - min(values)) >= self.min_range
