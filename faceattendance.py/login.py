import tkinter as tk
from tkinter import ttk

import auth
import repo
import session_state
from config import load_photo

FONT = ("times new roman", 12, "bold")


def run_login(root):
    """Sign-in window (or first-run administrator setup). True if signed in."""
    first_run = auth.user_count() == 0
    result = {"ok": False}
    win = tk.Toplevel(root)
    win.title("Create administrator" if first_run else "Sign in")
    win.resizable(False, False)
    width, height = 460, (600 if first_run else 430)
    win.geometry(f"{width}x{height}+{(win.winfo_screenwidth() - width) // 2}+{(win.winfo_screenheight() - height) // 3}")
    win.configure(bg="white")

    banner = load_photo("face recognition image.png", (width, 110))
    tk.Label(win, image=banner).pack()
    win._banner = banner
    tk.Label(win, text="FACE RECOGNITION ATTENDANCE", font=("times new roman", 16, "bold"),
             bg="white", fg="darkblue").pack(pady=(12, 0))
    tk.Label(win, text=("First start: create the administrator account" if first_run else "Please sign in"),
             font=FONT, bg="white", fg="darkgreen").pack(pady=(2, 10))

    form = tk.Frame(win, bg="white")
    form.pack(padx=40, fill="x")
    vars_ = {k: tk.StringVar() for k in ("name", "user", "pw", "pw2")}

    def row(label, key, secret=False):
        tk.Label(form, text=label, font=FONT, bg="white", anchor="w").pack(fill="x", pady=(6, 0))
        entry = ttk.Entry(form, textvariable=vars_[key], show="*" if secret else "", font=("times new roman", 13))
        entry.pack(fill="x")
        return entry

    if first_run:
        row("Full name", "name")
    first_entry = row("Username", "user")
    row("Password", "pw", secret=True)
    if first_run:
        row("Repeat password", "pw2", secret=True)
        tk.Label(form, text="At least 8 characters, with letters and numbers.", bg="white",
                 fg="gray", font=("times new roman", 10)).pack(anchor="w", pady=(4, 0))

    error = tk.StringVar()
    tk.Label(win, textvariable=error, fg="red", bg="white", font=FONT, wraplength=width - 60).pack(pady=6)

    def submit(_event=None):
        username, password = vars_["user"].get().strip(), vars_["pw"].get()
        try:
            if first_run:
                if password != vars_["pw2"].get():
                    error.set("The two passwords do not match.")
                    return
                auth.create_user(username, password, "admin", vars_["name"].get())
            user = auth.authenticate(username, password)
        except auth.AuthError as exc:
            error.set(str(exc))
            return
        if not user:
            error.set("Wrong username or password.")
            return
        session_state.login(user)
        repo.audit(username, "login", "first administrator created" if first_run else "")
        result["ok"] = True
        win.destroy()

    tk.Button(win, text="Create account" if first_run else "Sign in", command=submit, cursor="hand2",
              font=("times new roman", 14, "bold"), bg="darkblue", fg="white", width=18).pack(pady=4)
    win.bind("<Return>", submit)
    win.protocol("WM_DELETE_WINDOW", win.destroy)
    first_entry.focus_set()
    win.grab_set()
    root.wait_window(win)
    return result["ok"]
