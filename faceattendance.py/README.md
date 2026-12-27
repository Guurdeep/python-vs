# Face Recognition Attendance System

![tests](https://github.com/Guurdeep/python-vs/actions/workflows/faceattendance.yml/badge.svg)

A desktop app that registers students, learns their faces from the webcam and marks attendance for each class
automatically. Python, Tkinter, OpenCV (YuNet detector + SFace recogniser), MySQL.

## What it does

| Area | Details |
|---|---|
| **Sign in and roles** | First start creates the administrator. Passwords are stored only as salted PBKDF2 hashes; 5 wrong tries lock an account for 5 minutes. **Administrator**: everything. **Teacher**: class sessions, attendance, dashboard. |
| **Student details** | Add, update, delete, search. A consent box is required before any face data is taken. *Delete Face Data* removes a student's photos and face data but keeps their record. |
| **Face enrolment** | The camera guides the student (look straight, turn slightly left and right) and keeps only sharp, well-lit, centred, single-person frames: about 12 photos. |
| **Recognition** | Several faces at once. A face is accepted only above a similarity limit **and** clearly better than the next student. A face must be seen on 3 frames in a row. |
| **Liveness check** | The student turns their head slightly before being marked, which a flat photo cannot do. (A video replay of a person could still fool it.) |
| **Class sessions** | Subject, late-after minutes, optional department / course / division. Present, Late, Absent. Finishing a session marks everyone not seen as Absent. Sessions can be resumed. |
| **Corrections** | Edit Status and Add Manual need a reason and go to the audit log. |
| **Reports** | Dashboard (attendance by day and student, students under the limit), CSV / Excel / PDF export, optional absence e-mails (only after you confirm the list). |
| **Safety** | Daily automatic backup (14 kept), audit log, rotating application log, face photos and data excluded from git. |

## Setup

1. Install Python 3.10 or newer and MySQL.
2. `pip install -r requirements.txt`
3. Create the database once: `CREATE DATABASE face_recognizer;` (all tables are created and upgraded automatically).
4. Copy `.env.example` to `.env` and fill in your MySQL login. Optionally set `FA_IMAGE_DIR`, thresholds and e-mail.
5. `python download_models.py` (the two OpenCV face models, about 39 MB; also done automatically on first use).
6. `python main.py` and create the administrator account.

## Workflow

1. **Student Details**: fill the form (Student ID must be a number), tick consent, **Save**, then **Take Photo Sample**.
2. **Face Detector**: type the subject and press **Start New Session**; students look at the camera.
3. Press Esc, then finish the session to mark the rest Absent.
4. **Attendance** and **Dashboard** for review and reports.

## Tests and CI

* `pip install -r requirements-dev.txt`, then `python -m pytest tests` runs the tests on a throw-away MySQL database named `face_recognizer_test`
  (created and dropped by the tests; your real database is never touched).
* `.github/workflows/faceattendance.yml` (in the repository root) runs the tests on GitHub Actions with a MySQL service
  and builds a Windows app as a downloadable artifact.

## Known limitations

* The liveness check stops a photo, not a video replay of a person. For high-stakes use add a second factor.
* Camera capture uses the Windows DirectShow backend, so live enrolment and sessions are Windows-only for now.
* Accuracy depends on light and framing: the app rejects poor enrolment photos, but a poorly lit classroom still hurts matching.
* Only an administrator can register faces; there is no self-service enrolment.
* The two face models are downloaded from the public OpenCV model zoo on first use (about 39 MB).

## Notes

* Login details and limits live in `.env`, never in the code. `.env`, `data/`, `models/`, `logs/`, `backups/` and `exports/` are git-ignored.
* Face photos are personal biometric data: keep the machine and the `data/` folder protected and delete them when a student leaves
  (*Delete Face Data*).
* The older LBPH `classifier.xml` is no longer used.
