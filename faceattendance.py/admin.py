import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

import auth
import backup
import repo
import session_state
from config import add_header, add_background, get_connection, BACKUP_DIR

FONT = ("times new roman", 12, "bold")


class AdminWindow:
    def __init__(self, root):
        self.root = root
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Administration")
        header_h = 130
        add_header(root, ("developer.jpg", "photolaptop.jpeg", "helpdesk.jpeg"), header_h)
        bg = add_background(root, header_h)
        tk.Label(bg, text="ADMINISTRATION", font=("times new roman", 30, "bold"),
                 bg="white", fg="darkred").place(x=0, y=0, width=sw, height=45)
        if not session_state.is_admin():
            tk.Label(bg, text="Only an administrator can open this screen.", font=("times new roman", 18, "bold"),
                     bg="white", fg="red").place(x=40, y=80)
            return
        book = ttk.Notebook(bg)
        book.place(x=10, y=55, width=sw - 30, height=sh - header_h - 120)
        self._users_tab(book)
        self._audit_tab(book)
        self._backup_tab(book)

    # ------------------------------------------------------------------ users
    def _users_tab(self, book):
        tab = tk.Frame(book, bg="white")
        book.add(tab, text="  Users  ")
        bar = tk.Frame(tab, bg="white")
        bar.pack(fill="x", padx=8, pady=8)
        for text, cmd, color in (("Add user", self.add_user, "darkgreen"),
                                 ("Reset password", self.reset_password, "blue"),
                                 ("Enable / Disable", self.toggle_user, "darkorange")):
            tk.Button(bar, text=text, command=cmd, font=FONT, bg=color, fg="white",
                      width=16, cursor="hand2").pack(side="left", padx=4)
        self.users = ttk.Treeview(tab, columns=("user", "name", "role", "active"), show="headings", height=12)
        for key, title, width in (("user", "Username", 160), ("name", "Full name", 260),
                                  ("role", "Role", 100), ("active", "Active", 80)):
            self.users.heading(key, text=title)
            self.users.column(key, width=width)
        self.users.pack(fill="both", expand=1, padx=8, pady=(0, 8))
        self.refresh_users()

    def refresh_users(self):
        self.users.delete(*self.users.get_children())
        for username, name, role, active in auth.list_users():
            self.users.insert("", "end", iid=username, values=(username, name, role, "yes" if active else "no"))

    def _selected_user(self):
        chosen = self.users.selection()
        if not chosen:
            messagebox.showerror("Error", "Select a user first.", parent=self.root)
            return None
        return chosen[0]

    def add_user(self):
        win = tk.Toplevel(self.root)
        win.title("Add user")
        win.geometry("360x330")
        win.grab_set()
        fields = {}
        for label, key, secret in (("Username", "user", False), ("Full name", "name", False),
                                   ("Password", "pw", True)):
            tk.Label(win, text=label, font=FONT).pack(anchor="w", padx=20, pady=(10, 0))
            fields[key] = tk.StringVar()
            ttk.Entry(win, textvariable=fields[key], show="*" if secret else "", width=34).pack(padx=20)
        tk.Label(win, text="Role", font=FONT).pack(anchor="w", padx=20, pady=(10, 0))
        role = tk.StringVar(value="teacher")
        ttk.Combobox(win, textvariable=role, values=auth.ROLES, state="readonly", width=31).pack(padx=20)

        def save():
            try:
                auth.create_user(fields["user"].get().strip(), fields["pw"].get(), role.get(), fields["name"].get())
            except auth.AuthError as exc:
                messagebox.showerror("Error", str(exc), parent=win)
                return
            repo.audit(session_state.username(), "user_add", f"{fields['user'].get().strip()} ({role.get()})")
            win.destroy()
            self.refresh_users()
        tk.Button(win, text="Create", command=save, font=FONT, bg="darkgreen", fg="white", width=14).pack(pady=18)

    def reset_password(self):
        user = self._selected_user()
        if not user:
            return
        password = simpledialog.askstring("Reset password", f"New password for {user}:", show="*", parent=self.root)
        if not password:
            return
        try:
            auth.reset_password(user, password)
        except auth.AuthError as exc:
            messagebox.showerror("Error", str(exc), parent=self.root)
            return
        repo.audit(session_state.username(), "password_reset", user)
        messagebox.showinfo("Done", f"Password changed for {user}.", parent=self.root)

    def toggle_user(self):
        user = self._selected_user()
        if not user:
            return
        active = self.users.item(user)["values"][3] == "yes"
        if user == session_state.username() and active:
            messagebox.showerror("Error", "You cannot disable your own account.", parent=self.root)
            return
        try:
            auth.set_active(user, not active)
        except auth.AuthError as exc:
            messagebox.showerror("Error", str(exc), parent=self.root)
            return
        repo.audit(session_state.username(), "user_enable" if not active else "user_disable", user)
        self.refresh_users()

    # ------------------------------------------------------------------ audit
    def _audit_tab(self, book):
        tab = tk.Frame(book, bg="white")
        book.add(tab, text="  Audit log  ")
        tk.Button(tab, text="Refresh", command=self.refresh_audit, font=FONT, bg="blue", fg="white",
                  width=12).pack(anchor="w", padx=8, pady=8)
        self.audit = ttk.Treeview(tab, columns=("at", "user", "action", "detail"), show="headings")
        for key, title, width in (("at", "When", 150), ("user", "User", 110),
                                  ("action", "Action", 130), ("detail", "Detail", 700)):
            self.audit.heading(key, text=title)
            self.audit.column(key, width=width)
        self.audit.pack(fill="both", expand=1, padx=8, pady=(0, 8))
        self.refresh_audit()

    def refresh_audit(self):
        self.audit.delete(*self.audit.get_children())
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT At, Username, Action, Detail FROM audit_log ORDER BY id DESC LIMIT 500")
            for at, user, action, detail in cur.fetchall():
                self.audit.insert("", "end", values=(str(at), user, action, detail))
        finally:
            conn.close()

    # ----------------------------------------------------------------- backup
    def _backup_tab(self, book):
        tab = tk.Frame(book, bg="white")
        book.add(tab, text="  Backups  ")
        tk.Label(tab, text="A backup is made automatically the first time the app opens each day (last 14 kept).\n"
                           "It contains student, attendance, session and audit records - not passwords or face templates.",
                 bg="white", font=("times new roman", 12), justify="left").pack(anchor="w", padx=10, pady=10)
        bar = tk.Frame(tab, bg="white")
        bar.pack(anchor="w", padx=8)
        tk.Button(bar, text="Back up now", command=self.backup_now, font=FONT, bg="darkgreen", fg="white",
                  width=16).pack(side="left", padx=4)
        tk.Button(bar, text="Open backup folder", command=self.open_folder, font=FONT, bg="blue", fg="white",
                  width=18).pack(side="left", padx=4)
        self.backups = tk.Listbox(tab, font=("Consolas", 11), height=12)
        self.backups.pack(fill="both", expand=1, padx=10, pady=10)
        self.refresh_backups()

    def refresh_backups(self):
        self.backups.delete(0, "end")
        for path in backup.list_backups():
            self.backups.insert("end", f"{os.path.basename(path)}   {os.path.getsize(path) // 1024} KB")

    def backup_now(self):
        try:
            path = backup.run_backup()
        except Exception as exc:
            messagebox.showerror("Backup failed", str(exc), parent=self.root)
            return
        repo.audit(session_state.username(), "backup", os.path.basename(path))
        self.refresh_backups()
        messagebox.showinfo("Backup", f"Saved:\n{path}", parent=self.root)

    def open_folder(self):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        os.startfile(BACKUP_DIR)


if __name__ == "__main__":
    window = tk.Tk()
    AdminWindow(window)
    window.mainloop()
