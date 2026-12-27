import os
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import ttk, messagebox, filedialog

import reports
import rules
from config import add_header, add_background, get_connection, EXPORT_DIR, MIN_PERCENT

FONT = ("times new roman", 12, "bold")
BLUE, GREEN, RED, GREY = "#2b6cb0", "#2f855a", "#c53030", "#718096"


def draw_day_bars(canvas, width, height, days):
    """days: [(label, percent)] as vertical bars."""
    canvas.delete("all")
    canvas.create_text(8, 10, anchor="w", text="Attendance % by day", font=FONT, fill="#1a202c")
    if not days:
        canvas.create_text(width // 2, height // 2, text="No records in this period", fill=GREY, font=FONT)
        return
    left, bottom, top = 36, height - 26, 30
    canvas.create_line(left, bottom, width - 8, bottom, fill=GREY)
    for tick in (0, 50, 100):
        y = bottom - (bottom - top) * tick / 100
        canvas.create_text(left - 4, y, anchor="e", text=str(tick), fill=GREY, font=("Arial", 8))
        canvas.create_line(left, y, width - 8, y, fill="#e2e8f0")
    slot = (width - left - 12) / len(days)
    step = max(1, len(days) // 12)
    for i, (label, percent) in enumerate(days):
        x0 = left + i * slot + slot * 0.15
        x1 = left + (i + 1) * slot - slot * 0.15
        y = bottom - (bottom - top) * percent / 100
        canvas.create_rectangle(x0, y, x1, bottom, fill=GREEN if percent >= MIN_PERCENT else RED, outline="")
        if slot > 26 or i % step == 0:
            canvas.create_text((x0 + x1) / 2, y - 7, text=f"{percent:.0f}", font=("Arial", 8), fill="#1a202c")
        if i % step == 0:
            canvas.create_text((x0 + x1) / 2, bottom + 12, text=label, font=("Arial", 8), fill=GREY)


def draw_student_bars(canvas, width, height, items):
    """items: [(name, percent)] as horizontal bars with the minimum line."""
    canvas.delete("all")
    canvas.create_text(8, 10, anchor="w", text=f"Attendance % by student (red = under {MIN_PERCENT}%)",
                       font=FONT, fill="#1a202c")
    if not items:
        canvas.create_text(width // 2, height // 2, text="No records in this period", fill=GREY, font=FONT)
        return
    label_w, right, top = 150, 46, 28
    row_h = min(24, (height - top - 6) / len(items))
    scale = (width - label_w - right) / 100
    line_x = label_w + MIN_PERCENT * scale
    for i, (name, percent) in enumerate(items):
        y = top + i * row_h
        canvas.create_text(label_w - 6, y + row_h / 2, anchor="e", text=name[:20], font=("Arial", 9), fill="#1a202c")
        canvas.create_rectangle(label_w, y + 3, label_w + percent * scale, y + row_h - 3,
                                fill=GREEN if percent >= MIN_PERCENT else RED, outline="")
        canvas.create_text(label_w + percent * scale + 4, y + row_h / 2, anchor="w", text=f"{percent:.0f}%",
                           font=("Arial", 9), fill="#1a202c")
    canvas.create_line(line_x, top - 4, line_x, height - 4, fill=BLUE, dash=(4, 3))


class Dashboard:
    def __init__(self, root):
        self.root = root
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Dashboard")
        self.var_from = tk.StringVar(value=(date.today() - timedelta(days=30)).isoformat())
        self.var_to = tk.StringVar(value=date.today().isoformat())
        self.var_dep = tk.StringVar(value="All")
        self.var_subject = tk.StringVar(value="All")
        self.kpis = {k: tk.StringVar(value="-") for k in ("students", "sessions", "average", "absent")}
        self.per_student, self.per_day = [], []

        header_h = 130
        add_header(root, ("attendance1.jpeg", "photolaptop.jpeg", "scanning.jpg"), header_h)
        bg = add_background(root, header_h)
        tk.Label(bg, text="DASHBOARD", font=("times new roman", 30, "bold"), bg="white",
                 fg="darkblue").place(x=0, y=0, width=sw, height=45)

        bar = tk.LabelFrame(bg, text="Period", bg="white", font=FONT)
        bar.place(x=10, y=50, width=sw - 30, height=58)
        col = 0
        for label, var in (("From", self.var_from), ("To", self.var_to)):
            tk.Label(bar, text=label, bg="white", font=FONT).grid(row=0, column=col, padx=(8, 2), pady=6)
            ttk.Entry(bar, textvariable=var, width=11, font=FONT).grid(row=0, column=col + 1)
            col += 2
        tk.Label(bar, text="Department", bg="white", font=FONT).grid(row=0, column=col, padx=(10, 2))
        self.dep_combo = ttk.Combobox(bar, textvariable=self.var_dep, state="readonly", width=12, font=FONT)
        self.dep_combo.grid(row=0, column=col + 1)
        tk.Label(bar, text="Subject", bg="white", font=FONT).grid(row=0, column=col + 2, padx=(10, 2))
        self.subject_combo = ttk.Combobox(bar, textvariable=self.var_subject, state="readonly", width=16, font=FONT)
        self.subject_combo.grid(row=0, column=col + 3)
        for i, (text, cmd, color) in enumerate((("Apply", self.refresh, "blue"),
                                                ("Excel", self.export_excel, "darkgreen"),
                                                ("PDF", self.export_pdf, "darkred"))):
            tk.Button(bar, text=text, command=cmd, font=FONT, bg=color, fg="white", width=8,
                      cursor="hand2").grid(row=0, column=col + 4 + i, padx=4)

        card_w = (sw - 30 - 30) // 4
        for i, (key, title) in enumerate((("students", "Students"), ("sessions", "Sessions held"),
                                          ("average", "Average attendance"), ("absent", "Absent records"))):
            card = tk.Frame(bg, bg="white", bd=1, relief=tk.RIDGE)
            card.place(x=10 + i * (card_w + 10), y=114, width=card_w, height=62)
            tk.Label(card, text=title, bg="white", fg=GREY, font=("times new roman", 11, "bold")).pack(pady=(4, 0))
            tk.Label(card, textvariable=self.kpis[key], bg="white", fg="#1a202c",
                     font=("times new roman", 20, "bold")).pack()

        self.chart_w = (sw - 40) // 2
        self.chart_h = 200
        self.days_canvas = tk.Canvas(bg, width=self.chart_w, height=self.chart_h, bg="white", highlightthickness=1,
                                     highlightbackground="#cbd5e0")
        self.days_canvas.place(x=10, y=184)
        self.students_canvas = tk.Canvas(bg, width=self.chart_w, height=self.chart_h, bg="white", highlightthickness=1,
                                         highlightbackground="#cbd5e0")
        self.students_canvas.place(x=20 + self.chart_w, y=184)

        tk.Label(bg, text=f"Students under {MIN_PERCENT}% attendance", bg="white", fg=RED, font=FONT).place(x=10, y=390)
        table_frame = tk.Frame(bg, bd=2, relief=tk.RIDGE)
        table_frame.place(x=10, y=414, width=sw - 30, height=max(80, sh - header_h - 414 - 70))
        self.low = ttk.Treeview(table_frame, columns=("id", "name", "att", "tot", "pct"), show="headings")
        for key, title, width in (("id", "Student ID", 90), ("name", "Name", 260), ("att", "Attended", 90),
                                  ("tot", "Sessions", 90), ("pct", "Percent", 90)):
            self.low.heading(key, text=title)
            self.low.column(key, width=width, anchor="center")
        self.low.pack(fill="both", expand=1)

        self._load_filters()
        self.refresh()

    def _load_filters(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT Dep FROM student WHERE Dep IS NOT NULL AND Dep<>'' ORDER BY Dep")
            self.dep_combo["values"] = ["All"] + [r[0] for r in cur.fetchall()]
            cur.execute("SELECT DISTINCT Subject FROM attendance WHERE Subject IS NOT NULL ORDER BY Subject")
            self.subject_combo["values"] = ["All"] + [r[0] for r in cur.fetchall()]
            conn.close()
        except Exception:
            self.dep_combo["values"] = self.subject_combo["values"] = ["All"]

    def _period(self):
        try:
            start = datetime.strptime(self.var_from.get().strip(), "%Y-%m-%d").date()
            end = datetime.strptime(self.var_to.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Error", "Dates must look like 2026-12-27 (YYYY-MM-DD).", parent=self.root)
            return None
        if start > end:
            messagebox.showerror("Error", "'From' is after 'To'.", parent=self.root)
            return None
        return start, end

    def refresh(self):
        period = self._period()
        if not period:
            return
        where, params = "WHERE Att_date BETWEEN %s AND %s", [period[0], period[1]]
        student_where, student_params = "", []
        if self.var_dep.get() != "All":
            where += " AND Dep=%s"
            params.append(self.var_dep.get())
            student_where, student_params = "WHERE Dep=%s", [self.var_dep.get()]
        if self.var_subject.get() != "All":
            where += " AND Subject=%s"
            params.append(self.var_subject.get())
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT Student_id, Name, Status, Att_date, Session_id FROM attendance " + where, tuple(params))
            rows = cur.fetchall()
            cur.execute("SELECT COUNT(*) FROM student " + student_where, tuple(student_params))
            students = cur.fetchone()[0]
            conn.close()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self.per_student_raw = rules.student_percentages((r[0], r[1], r[2]) for r in rows)
        self.per_student = sorted(((sid, *v) for sid, v in self.per_student_raw.items() if v[3] is not None),
                                  key=lambda r: r[4])
        by_day = {}
        for _sid, _name, status, day, _session in rows:
            if status in ("Present", "Late", "Absent"):
                a = by_day.setdefault(day, [0, 0])
                a[1] += 1
                a[0] += status in ("Present", "Late")
        self.per_day = [(d.strftime("%d %b"), 100.0 * a / t) for d, (a, t) in sorted(by_day.items())]

        counted = [r for r in rows if r[2] in ("Present", "Late", "Absent")]
        attended = sum(1 for r in counted if r[2] in ("Present", "Late"))
        self.kpis["students"].set(str(students))
        self.kpis["sessions"].set(str(len({r[4] for r in rows if r[4] is not None})))
        self.kpis["average"].set(f"{100.0 * attended / len(counted):.0f}%" if counted else "-")
        self.kpis["absent"].set(str(sum(1 for r in rows if r[2] == "Absent")))

        draw_day_bars(self.days_canvas, self.chart_w, self.chart_h, self.per_day[-31:])
        draw_student_bars(self.students_canvas, self.chart_w, self.chart_h,
                          [(r[1], r[4]) for r in self.per_student[:12]])
        self.low.delete(*self.low.get_children())
        for sid, name, att, tot, pct in rules.below_threshold(self.per_student_raw, MIN_PERCENT):
            self.low.insert("", "end", values=(sid, name, att, tot, f"{pct:.0f}%"))

    # ------------------------------------------------------------------ export
    def _export_rows(self):
        return [(sid, name, att, tot, pct) for sid, name, att, tot, pct in self.per_student]

    def _ask_path(self, extension, label):
        os.makedirs(EXPORT_DIR, exist_ok=True)
        return filedialog.asksaveasfilename(
            parent=self.root, initialdir=EXPORT_DIR, defaultextension=extension,
            initialfile=f"attendance_report_{date.today().isoformat()}{extension}",
            filetypes=[(label, "*" + extension)])

    def export_excel(self):
        if not self.per_student:
            messagebox.showinfo("Export", "There is nothing to export for this period.", parent=self.root)
            return
        path = self._ask_path(".xlsx", "Excel files")
        if path:
            reports.export_xlsx(path, {
                "Per student": (("Student ID", "Name", "Attended", "Sessions", "Percent"), self._export_rows()),
                "Per day": (("Day", "Attendance %"), [(d, round(p, 1)) for d, p in self.per_day]),
            })
            messagebox.showinfo("Export", f"Saved:\n{path}", parent=self.root)

    def export_pdf(self):
        if not self.per_student:
            messagebox.showinfo("Export", "There is nothing to export for this period.", parent=self.root)
            return
        path = self._ask_path(".pdf", "PDF files")
        if path:
            reports.export_pdf(path, "Attendance report", ("Student ID", "Name", "Attended", "Sessions", "Percent"),
                               self._export_rows(),
                               f"{self.var_from.get()} to {self.var_to.get()}  |  Department: {self.var_dep.get()}"
                               f"  |  Subject: {self.var_subject.get()}")
            messagebox.showinfo("Export", f"Saved:\n{path}", parent=self.root)


if __name__ == "__main__":
    window = tk.Tk()
    Dashboard(window)
    window.mainloop()
