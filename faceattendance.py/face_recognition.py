import time
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

import cv2

import repo
import rules
import session_state
from config import (get_connection, load_photo, MATCH_THRESHOLD, MATCH_MARGIN, LATE_AFTER_MIN)
from engine import FaceEngine

FONT = ("times new roman", 12, "bold")
CONFIRM_FRAMES = 3          # the same student must be seen this many frames in a row
WINDOW = "Attendance session"


def _label(img, text, x, y, color):
    """Readable text: dark outline, coloured fill."""
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)


class Face_Recognition:
    """Start (or resume) a class session; the camera then marks students
    Present or Late, and finishing the session marks the rest Absent."""

    def __init__(self, root):
        self.root = root
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Attendance session")

        tk.Label(root, text="FACE RECOGNITION", font=("times new roman", 30, "bold"),
                 bg="white", fg="green").place(x=0, y=0, width=sw, height=45)
        half = sw // 2
        pic_h = 170
        self._pics = [load_photo("scanning2.jpg", (half, pic_h)), load_photo("scanning3.jpg", (sw - half, pic_h))]
        tk.Label(root, image=self._pics[0]).place(x=0, y=50, width=half, height=pic_h)
        tk.Label(root, image=self._pics[1]).place(x=half, y=50, width=sw - half, height=pic_h)

        self.var_subject = tk.StringVar()
        self.var_late = tk.IntVar(value=LATE_AFTER_MIN)
        self.var_dep = tk.StringVar(value="All")
        self.var_course = tk.StringVar(value="All")
        self.var_div = tk.StringVar(value="All")
        self.var_live = tk.IntVar(value=1)
        self.var_resume = tk.StringVar()
        self._open = {}

        form = tk.LabelFrame(root, text="Class session", bg="white", font=FONT)
        form.place(x=20, y=228, width=sw - 40, height=250)

        def lab(text, r, c):
            tk.Label(form, text=text, bg="white", font=FONT).grid(row=r, column=c, padx=10, pady=8, sticky="w")

        lab("Subject", 0, 0)
        self.subject_combo = ttk.Combobox(form, textvariable=self.var_subject, width=28, font=FONT)
        self.subject_combo.grid(row=0, column=1, padx=6)
        lab("Late after (minutes)", 0, 2)
        tk.Spinbox(form, from_=0, to=120, textvariable=self.var_late, width=6, font=FONT).grid(row=0, column=3, sticky="w")
        self.combos = {}
        for i, (label, var, column) in enumerate((("Department", self.var_dep, "Dep"),
                                                  ("Course", self.var_course, "Course"),
                                                  ("Division", self.var_div, "Division"))):
            lab(label, 1, i * 2)
            combo = ttk.Combobox(form, textvariable=var, state="readonly", width=16, font=FONT)
            combo.grid(row=1, column=i * 2 + 1, padx=6, sticky="w")
            self.combos[column] = combo
        tk.Checkbutton(form, text="Require liveness check (the student turns their head slightly - blocks photos)",
                       variable=self.var_live, bg="white", font=("times new roman", 12)).grid(
            row=2, column=0, columnspan=6, padx=10, sticky="w")
        lab("Resume open session", 3, 0)
        self.resume_combo = ttk.Combobox(form, textvariable=self.var_resume, state="readonly", width=60, font=FONT)
        self.resume_combo.grid(row=3, column=1, columnspan=4, padx=6, sticky="w")
        tk.Button(form, text="Start New Session", command=self.start_new, cursor="hand2", font=("times new roman", 15, "bold"),
                  bg="darkgreen", fg="white", width=20).grid(row=4, column=0, columnspan=2, pady=12, padx=10, sticky="w")
        tk.Button(form, text="Resume Selected Session", command=self.resume, cursor="hand2",
                  font=("times new roman", 15, "bold"), bg="darkblue", fg="white", width=24).grid(
            row=4, column=2, columnspan=3, pady=12, sticky="w")
        self._load_choices()

    # ---------------------------------------------------------------- choices
    def _load_choices(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            for column, combo in self.combos.items():
                cur.execute(f"SELECT DISTINCT {column} FROM student WHERE {column} IS NOT NULL AND {column}<>'' "
                            f"AND {column} NOT LIKE 'Select%' ORDER BY {column}")      # fixed column names
                combo["values"] = ["All"] + [r[0] for r in cur.fetchall()]
            cur.execute("SELECT DISTINCT Subject FROM class_session ORDER BY Subject")
            self.subject_combo["values"] = [r[0] for r in cur.fetchall()]
            conn.close()
        except Exception:
            for combo in self.combos.values():
                combo["values"] = ["All"]
        self._open = {}
        try:
            for s in repo.open_sessions():
                self._open[f"#{s['id']}  {s['Subject']}  (started {s['Started']:%d %b %H:%M})"] = s["id"]
        except Exception:
            pass
        self.resume_combo["values"] = list(self._open)
        self.resume_combo.set(next(iter(self._open), ""))

    def _pick(self, var):
        return None if var.get() in ("", "All") else var.get()

    # ---------------------------------------------------------------- actions
    def start_new(self):
        subject = self.var_subject.get().strip()
        if not subject:
            messagebox.showerror("Error", "Type or choose the Subject first.", parent=self.root)
            return
        try:
            late = int(self.var_late.get())
        except (tk.TclError, ValueError):
            messagebox.showerror("Error", "'Late after' must be a number of minutes.", parent=self.root)
            return
        session_id = repo.create_session(subject, self._pick(self.var_dep), self._pick(self.var_course),
                                         self._pick(self.var_div), late, session_state.username())
        self.run_session(session_id)

    def resume(self):
        session_id = self._open.get(self.var_resume.get())
        if not session_id:
            messagebox.showerror("Error", "There is no open session to resume.", parent=self.root)
            return
        self.run_session(session_id)

    # --------------------------------------------------------------- the loop
    def run_session(self, session_id):
        session = repo.get_session(session_id)
        templates = repo.load_templates()
        if not templates:
            messagebox.showerror("No faces registered",
                                 "No face data yet. Enrol students in 'Student Details' first.", parent=self.root)
            return
        roster = {r[0]: r for r in repo.expected_students(session)}
        marked = repo.marked_ids(session_id)
        statuses = {}
        user = session_state.username()
        live_required = bool(self.var_live.get())
        engine = FaceEngine()
        tracker, passed, confirm = rules.LivenessTracker(), set(), {}
        newly = []

        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            messagebox.showerror("Error", "Could not open the camera.", parent=self.root)
            return
        conn = get_connection()
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                now = datetime.now()
                seen = set()
                for face in engine.detect(frame)[:6]:
                    x, y, w, h = face.box
                    try:
                        sid, score, _ = rules.identify(templates, engine.embed(frame, face),
                                                       MATCH_THRESHOLD, MATCH_MARGIN)
                    except cv2.error:
                        continue
                    if sid is None:
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                        _label(frame, "Unknown", x, max(20, y - 8), (80, 80, 255))
                        continue
                    info = roster.get(sid)
                    if info is None:
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 2)
                        _label(frame, "Not in this class", x, max(20, y - 8), (0, 165, 255))
                        continue
                    name = info[2]
                    if sid in marked:
                        colour = (0, 200, 0) if statuses.get(sid, "Present") == "Present" else (0, 165, 255)
                        cv2.rectangle(frame, (x, y), (x + w, y + h), colour, 2)
                        _label(frame, f"{name} - {statuses.get(sid, 'Present')}", x, max(20, y - 8), colour)
                        continue
                    seen.add(sid)
                    confirm[sid] = confirm.get(sid, 0) + 1
                    if sid not in passed and tracker.update(sid, time.time(), face.yaw):
                        passed.add(sid)
                    live_ok = (not live_required) or sid in passed
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 200, 0), 2)
                    if not live_ok:
                        _label(frame, f"{name}: turn your head slightly", x, max(20, y - 8), (255, 200, 0))
                    elif confirm[sid] < CONFIRM_FRAMES:
                        _label(frame, f"{name}...", x, max(20, y - 8), (255, 200, 0))
                    else:
                        status = rules.status_for(session["Started"], now, session["Late_after_min"])
                        repo.mark(conn, session, (sid, info[1], name, info[3]), status, "auto",
                                  round(float(score), 3), None, user, now)
                        marked.add(sid)
                        statuses[sid] = status
                        newly.append(f"{name} ({status})")
                for sid in list(confirm):
                    if sid not in seen:
                        confirm[sid] = 0
                _label(frame, f"{session['Subject']}   Present/Late: {len(marked & set(roster))}/{len(roster)}"
                              "   (Esc = stop)", 10, 24, (255, 255, 255))
                cv2.imshow(WINDOW, frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (13, 27, ord("q")) or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
        except Exception as exc:
            messagebox.showerror("Error", f"The session stopped: {exc}", parent=self.root)
        finally:
            cap.release()
            cv2.destroyAllWindows()
            conn.close()

        if newly:
            messagebox.showinfo("Marked in this run", "\n".join(newly), parent=self.root)
        missing = [r for r in roster if r not in marked]
        if messagebox.askyesno(
                "Finish session?",
                f"{len(missing)} student(s) have not been seen.\n\nMark them Absent and close this session?\n"
                "(Choose No to keep it open and resume later.)", parent=self.root):
            absent = repo.finalize_session(session_id, user)
            messagebox.showinfo("Session closed", f"{absent} student(s) marked Absent.", parent=self.root)
        self._load_choices()


if __name__ == "__main__":
    window = tk.Tk()
    Face_Recognition(window)
    window.mainloop()
