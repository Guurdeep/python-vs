import csv
import os
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import ttk, messagebox, filedialog

import notify
import repo
import reports
import session_state
from config import add_header, add_background, get_connection, EXPORT_DIR

FONT = ("times new roman", 12, "bold")
BTN = ("times new roman", 11, "bold")
SEARCH_FIELDS = {"Student ID": "Student_id", "Roll": "Roll", "Name": "Name", "Department": "Dep"}
STATUSES = ("Present", "Late", "Absent", "Excused")
COLUMNS = (("sid", "Student ID", 80), ("roll", "Roll", 70), ("name", "Name", 190), ("dep", "Department", 110),
           ("subject", "Subject", 150), ("date", "Date", 95), ("time", "Time", 80),
           ("status", "Status", 80), ("method", "By", 70))
COLORS = {"Present": "#d4f4dd", "Late": "#ffe8c2", "Absent": "#ffd0d0", "Excused": "#dbe7ff"}


def _fmt_time(value):
    if isinstance(value, timedelta):
        secs = int(value.total_seconds())
        return "%02d:%02d:%02d" % (secs // 3600, secs % 3600 // 60, secs % 60)
    return str(value)


class Attendance:
    def __init__(self, root):
        self.root = root
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Attendance")
        self.var_date = tk.StringVar(value=date.today().isoformat())
        self.var_by = tk.StringVar(value="Name")
        self.var_text = tk.StringVar()
        self.var_status = tk.StringVar(value="Any")
        self.var_summary = tk.StringVar()
        self.var_count = tk.StringVar()
        self.shown_rows = []

        header_h = 130
        add_header(root, ("attendance.jpeg", "attendance1.jpeg", "attendance2.jpeg"), header_h)
        bg = add_background(root, header_h)
        tk.Label(bg, text="ATTENDANCE RECORDS", font=("times new roman", 30, "bold"),
                 bg="white", fg="darkgreen").place(x=0, y=0, width=sw, height=45)

        find = tk.LabelFrame(bg, text="Find and manage records", bg="white", font=FONT)
        find.place(x=10, y=50, width=sw - 30, height=140)
        tk.Label(find, text="Date:", bg="white", font=FONT).grid(row=0, column=0, padx=(8, 2), pady=4, sticky="w")
        ttk.Entry(find, textvariable=self.var_date, width=12, font=FONT).grid(row=0, column=1)
        tk.Label(find, text="Search by:", bg="white", font=FONT).grid(row=0, column=2, padx=(12, 2))
        ttk.Combobox(find, textvariable=self.var_by, values=tuple(SEARCH_FIELDS), state="readonly",
                     width=11, font=FONT).grid(row=0, column=3)
        ttk.Entry(find, textvariable=self.var_text, width=16, font=FONT).grid(row=0, column=4, padx=4)
        tk.Label(find, text="Status:", bg="white", font=FONT).grid(row=0, column=5, padx=(12, 2))
        ttk.Combobox(find, textvariable=self.var_status, values=("Any",) + STATUSES, state="readonly",
                     width=9, font=FONT).grid(row=0, column=6)

        def button(text, command, col, row, color="blue", span=1):
            tk.Button(find, text=text, command=command, width=14, cursor="hand2", font=BTN, bg=color,
                      fg="white").grid(row=row, column=col, columnspan=span, padx=3, pady=3, sticky="w")
        button("Search", self.search, 7, 0)
        button("Show Today", self.show_today, 8, 0)
        button("Show All", self.show_all, 9, 0)
        button("Export CSV", self.export_csv, 0, 1, "darkgreen", 2)
        button("Export Excel", self.export_excel, 2, 1, "darkgreen", 2)
        button("Export PDF", self.export_pdf, 4, 1, "darkgreen", 2)
        button("Edit Status", self.edit_status, 7, 1, "darkorange")
        button("Add Manual", self.add_manual, 8, 1, "darkorange")
        button("Email Absentees", self.email_absentees, 9, 1, "purple")
        self.delete_btn = tk.Button(find, text="Delete Selected", command=self.delete_selected, width=14,
                                    cursor="hand2", font=BTN, bg="red", fg="white")
        self.delete_btn.grid(row=2, column=0, columnspan=2, padx=3, pady=3, sticky="w")
        if not session_state.is_admin():
            self.delete_btn.config(state="disabled")
        tk.Label(find, textvariable=self.var_summary, bg="white", fg="darkblue", font=FONT).grid(
            row=2, column=2, columnspan=6, padx=8, sticky="w")
        tk.Label(find, textvariable=self.var_count, bg="white", font=FONT).grid(row=2, column=8, columnspan=2, sticky="w")

        frame = tk.Frame(bg, bd=2, relief=tk.RIDGE, bg="white")
        frame.place(x=10, y=198, width=sw - 30, height=sh - header_h - 270)
        sx = ttk.Scrollbar(frame, orient=tk.HORIZONTAL)
        sy = ttk.Scrollbar(frame, orient=tk.VERTICAL)
        self.table = ttk.Treeview(frame, columns=[c[0] for c in COLUMNS], show="headings",
                                  xscrollcommand=sx.set, yscrollcommand=sy.set)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.config(command=self.table.xview)
        sy.config(command=self.table.yview)
        for key, title, width in COLUMNS:
            self.table.heading(key, text=title)
            self.table.column(key, width=width, anchor="center")
        for status, colour in COLORS.items():
            self.table.tag_configure(status, background=colour)
        self.table.pack(fill=tk.BOTH, expand=1)
        self.show_today()

    # ---------------------------------------------------------------- queries
    def load_rows(self, where="", params=()):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, Student_id, Roll, Name, Dep, Subject, Att_date, Att_time, Status, Method "
                        "FROM attendance " + where + " ORDER BY Att_date DESC, Att_time DESC", params)
            rows = cur.fetchall()
            conn.close()
        except Exception as es:
            messagebox.showerror("Database error", str(es), parent=self.root)
            return
        self.table.delete(*self.table.get_children())
        self.shown_rows = []
        for rid, sid, roll, name, dep, subject, d, t, status, method in rows:
            values = (sid, roll, name, dep, subject or "", str(d), _fmt_time(t), status, method)
            self.shown_rows.append(values)
            self.table.insert("", tk.END, iid=str(rid), values=values, tags=(status,))
        self.var_count.set(f"{len(rows)} record(s)")
        self.update_summary()

    def update_summary(self):
        day = self.var_date.get().strip()
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            day = date.today().isoformat()
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM student")
            total = cur.fetchone()[0]
            cur.execute("SELECT Status, COUNT(*) FROM attendance WHERE Att_date=%s GROUP BY Status", (day,))
            counts = dict(cur.fetchall())
            conn.close()
            self.var_summary.set(f"{day}:  Present {counts.get('Present', 0)}   Late {counts.get('Late', 0)}   "
                                 f"Absent {counts.get('Absent', 0)}   ({total} students registered)")
        except Exception:
            self.var_summary.set("")

    # ---------------------------------------------------------------- filters
    def show_today(self):
        self.var_date.set(date.today().isoformat())
        self.var_text.set("")
        self.var_status.set("Any")
        self.load_rows("WHERE Att_date=%s", (date.today().isoformat(),))

    def show_all(self):
        self.var_text.set("")
        self.var_status.set("Any")
        self.load_rows()

    def search(self):
        clauses, params = [], []
        day = self.var_date.get().strip()
        if day:
            try:
                datetime.strptime(day, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Date must look like 2026-12-27 (YYYY-MM-DD).", parent=self.root)
                return
            clauses.append("Att_date=%s")
            params.append(day)
        text = self.var_text.get().strip()
        if text:
            field = SEARCH_FIELDS.get(self.var_by.get())
            if not field:
                messagebox.showerror("Error", "Choose what to search by.", parent=self.root)
                return
            clauses.append(f"{field} LIKE %s")          # field comes from the fixed list above
            params.append(f"%{text}%")
        if self.var_status.get() in STATUSES:
            clauses.append("Status=%s")
            params.append(self.var_status.get())
        self.load_rows("WHERE " + " AND ".join(clauses) if clauses else "", tuple(params))

    # ---------------------------------------------------------------- exports
    def _ask_path(self, extension, label):
        os.makedirs(EXPORT_DIR, exist_ok=True)
        return filedialog.asksaveasfilename(
            parent=self.root, initialdir=EXPORT_DIR, defaultextension=extension,
            initialfile=f"attendance_{date.today().isoformat()}{extension}", filetypes=[(label, "*" + extension)])

    def _have_rows(self):
        if not self.shown_rows:
            messagebox.showinfo("Export", "There are no records on screen to export.", parent=self.root)
        return bool(self.shown_rows)

    def export_csv(self):
        if not self._have_rows():
            return
        path = self._ask_path(".csv", "CSV files")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as fh:
                writer = csv.writer(fh)
                writer.writerow([c[1] for c in COLUMNS])
                writer.writerows(self.shown_rows)
        except OSError as es:
            messagebox.showerror("Error", f"Could not save the file:\n{es}", parent=self.root)
            return
        messagebox.showinfo("Export", f"Saved {len(self.shown_rows)} record(s) to:\n{path}", parent=self.root)

    def export_excel(self):
        if not self._have_rows():
            return
        path = self._ask_path(".xlsx", "Excel files")
        if path:
            reports.export_xlsx(path, {"Attendance": ([c[1] for c in COLUMNS], self.shown_rows)})
            messagebox.showinfo("Export", f"Saved:\n{path}", parent=self.root)

    def export_pdf(self):
        if not self._have_rows():
            return
        path = self._ask_path(".pdf", "PDF files")
        if path:
            reports.export_pdf(path, "Attendance records", [c[1] for c in COLUMNS], self.shown_rows,
                               self.var_summary.get())
            messagebox.showinfo("Export", f"Saved:\n{path}", parent=self.root)

    # ---------------------------------------------------- corrections (logged)
    def _dialog(self, title, with_student=False):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("420x330" if with_student else "420x220")
        win.grab_set()
        return win

    def edit_status(self):
        chosen = self.table.selection()
        if len(chosen) != 1:
            messagebox.showerror("Error", "Select exactly one record.", parent=self.root)
            return
        values = self.table.item(chosen[0])["values"]
        win = self._dialog("Edit status")
        tk.Label(win, text=f"{values[2]}  -  {values[4]}  {values[5]}", font=FONT).pack(pady=(14, 4))
        status = tk.StringVar(value=values[7])
        ttk.Combobox(win, textvariable=status, values=STATUSES, state="readonly", font=FONT, width=16).pack()
        tk.Label(win, text="Reason (required)", font=FONT).pack(pady=(12, 0))
        reason = tk.StringVar()
        ttk.Entry(win, textvariable=reason, width=44).pack(padx=16)

        def save():
            try:
                repo.set_status(int(chosen[0]), status.get(), reason.get(), session_state.username())
            except ValueError as exc:
                messagebox.showerror("Error", str(exc), parent=win)
                return
            win.destroy()
            self.search()
        tk.Button(win, text="Save change", command=save, font=FONT, bg="darkgreen", fg="white", width=16).pack(pady=14)

    def add_manual(self):
        sessions = repo.open_sessions()
        if not sessions:
            messagebox.showinfo("Add manual", "There is no open class session. Start one in 'Face Detector' first.",
                                parent=self.root)
            return
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT Student_id, Roll, Name, Dep FROM student ORDER BY CAST(Student_id AS UNSIGNED)")
            students = cur.fetchall()
        finally:
            conn.close()
        win = self._dialog("Add manual record", with_student=True)
        session_names = {f"#{s['id']} {s['Subject']}": s for s in sessions}
        student_names = {f"{s[0]} - {s[2]}": s for s in students}
        pick_session, pick_student, status, reason = (tk.StringVar(value=next(iter(session_names))),
                                                      tk.StringVar(), tk.StringVar(value="Present"), tk.StringVar())
        for label, var, values in (("Class session", pick_session, list(session_names)),
                                   ("Student", pick_student, list(student_names)),
                                   ("Status", status, list(STATUSES))):
            tk.Label(win, text=label, font=FONT).pack(pady=(10, 0))
            ttk.Combobox(win, textvariable=var, values=values, state="readonly", font=FONT, width=34).pack()
        tk.Label(win, text="Reason (required)", font=FONT).pack(pady=(10, 0))
        ttk.Entry(win, textvariable=reason, width=44).pack(padx=16)

        def save():
            if pick_student.get() not in student_names:
                messagebox.showerror("Error", "Choose a student.", parent=win)
                return
            if not reason.get().strip():
                messagebox.showerror("Error", "A reason is required for a manual record.", parent=win)
                return
            student = student_names[pick_student.get()]
            conn2 = get_connection()
            try:
                created = repo.mark(conn2, session_names[pick_session.get()], student, status.get(), "manual",
                                    None, reason.get().strip()[:200], session_state.username())
                if created:
                    repo.audit(session_state.username(), "attendance_add",
                               f"student {student[0]} {status.get()} ({reason.get().strip()[:120]})", conn2)
            finally:
                conn2.close()
            if not created:
                messagebox.showinfo("Add manual", "This student already has a record for that session. "
                                    "Use 'Edit Status' instead.", parent=win)
                return
            win.destroy()
            self.show_today()
        tk.Button(win, text="Add record", command=save, font=FONT, bg="darkgreen", fg="white", width=16).pack(pady=12)

    def delete_selected(self):
        chosen = self.table.selection()
        if not chosen:
            messagebox.showerror("Error", "Select one or more rows first.", parent=self.root)
            return
        if not messagebox.askyesno("Delete", f"Delete {len(chosen)} attendance record(s)?", parent=self.root):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.executemany("DELETE FROM attendance WHERE id=%s", [(int(i),) for i in chosen])
            conn.commit()
            repo.audit(session_state.username(), "attendance_delete", f"{len(chosen)} record(s)", conn)
            conn.close()
        except Exception as es:
            messagebox.showerror("Database error", str(es), parent=self.root)
            return
        self.search()

    # ------------------------------------------------------------------ email
    def email_absentees(self):
        day = self.var_date.get().strip()
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Put the date to use in the Date box (YYYY-MM-DD).", parent=self.root)
            return
        if not notify.smtp_configured():
            messagebox.showinfo("Email not set up",
                                "To send absence emails, add FA_SMTP_HOST, FA_SMTP_FROM (and user/password) "
                                "to the .env file. See .env.example.", parent=self.root)
            return
        people = notify.absentees(day)
        if not people:
            messagebox.showinfo("Email", f"No absent students with a valid email address on {day}.", parent=self.root)
            return
        preview = "\n".join(f"  {p[1]} <{p[2]}>" for p in people[:8]) + ("\n  ..." if len(people) > 8 else "")
        if not messagebox.askyesno("Send emails?", f"Send an absence notice to {len(people)} student(s)?\n\n{preview}",
                                   parent=self.root):
            return
        sender = os.environ["FA_SMTP_FROM"]
        messages = [notify.build_absence_message(sender, p[2], p[1], p[3] or "class", day) for p in people]
        try:
            sent, failed = notify.send_messages(messages)
        except Exception as exc:
            messagebox.showerror("Email failed", str(exc), parent=self.root)
            return
        repo.audit(session_state.username(), "email_absent", f"{day}: sent {sent}, failed {len(failed)}")
        messagebox.showinfo("Email", f"Sent {sent}. Failed {len(failed)}." +
                            ("\n" + "\n".join(f"{a}: {e}" for a, e in failed[:5]) if failed else ""), parent=self.root)


if __name__ == "__main__":
    window = tk.Tk()
    Attendance(window)
    window.mainloop()
