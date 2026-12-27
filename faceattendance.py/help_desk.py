import tkinter as tk
from tkinter import ttk

from config import add_header, add_background, load_photo

HELP_TEXT = """HOW TO USE THIS SYSTEM

0.  SIGN IN
    On the very first start you create the administrator account. An administrator can do everything.
    A teacher can run class sessions, see and correct attendance and use the dashboard.

1.  STUDENT DETAILS  (administrator)
    Fill in the form and press Save. The Student ID must be a number (1, 2, 3 ...) and unique.
    Tick "Student consents to face data use", then press Take Photo Sample and follow the hints on the
    camera window: look straight, then turn your head slightly left and right. About 12 good photos are
    kept; blurry, dark or off-centre ones are skipped. Taking the sample again replaces the old one.
    Update changes a student, Search / Show All find students, Delete Face Data removes only the
    face photos and face data, Delete removes the student and their face data (attendance stays).

2.  TRAIN DATA  (administrator)
    Rebuilds the face data from the saved photos and tells you which students need to register their
    face again. It is not needed after Take Photo Sample, which prepares the face data itself.

3.  FACE DETECTOR  (class session)
    Type the Subject, choose when a student counts as Late, optionally limit the class to a department,
    course or division, then press Start New Session. Several students can be in front of the camera at
    once. With the liveness check on, each student turns their head slightly, so a photo cannot be used.
    Early arrivals are marked Present, later ones Late. Press Esc to stop; you can then finish the
    session (everyone not seen is marked Absent) or keep it open and resume it later.

4.  ATTENDANCE
    Records are coloured by status. Search by date, student ID, roll, name, department or status.
    Edit Status and Add Manual need a reason and are written to the audit log. Export to CSV, Excel
    or PDF. Email Absentees sends a notice to absent students after you confirm the list.

5.  DASHBOARD
    Attendance by day and by student for any period, with the students under the attendance line.

6.  ADMINISTRATION  (administrator)
    Add teachers, reset passwords, enable or disable users, read the audit log and make backups.

7.  PHOTOS
    Opens the folder that holds the saved face pictures.


IF SOMETHING GOES WRONG

*   The camera does not open: close any other app that uses the webcam (Zoom, Teams, browser tabs).
*   A known student shows as "Unknown": take their photo sample again in good front light.
*   "Not in this class": the student's department, course or division does not match the session.
*   "Database error": make sure the MySQL service is running and the login details in the .env
    file are correct (see .env.example).
*   "Too many wrong attempts": wait five minutes, or ask an administrator to reset the password.
*   Pictures are missing from the screens: set FA_IMAGE_DIR in the .env file.
"""


class HelpDesk:
    def __init__(self, root):
        self.root = root
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Help Desk")

        header_h = 130
        add_header(root, ("helpdesk.jpeg", "photolaptop.jpeg", "scanning.jpg"), header_h)
        bg = add_background(root, header_h)

        tk.Label(bg, text="HELP DESK", font=("times new roman", 30, "bold"),
                 bg="white", fg="darkblue").place(x=0, y=0, width=sw, height=45)

        side_w = min(320, sw // 4)
        self.side_photo = load_photo("helpdesk.jpeg", (side_w, side_w))
        side = tk.Label(bg, image=self.side_photo, bd=2, relief=tk.RIDGE)
        side.image = self.side_photo   # keep a reference so Tk does not drop the picture
        side.place(x=20, y=60, width=side_w, height=side_w)

        card = tk.Frame(bg, bd=2, relief=tk.RIDGE, bg="white")
        card.place(x=side_w + 40, y=60, width=sw - side_w - 60, height=sh - header_h - 140)
        scroll = ttk.Scrollbar(card, orient=tk.VERTICAL)
        text = tk.Text(card, wrap="word", font=("times new roman", 14), bg="white", bd=0,
                       padx=14, pady=10, yscrollcommand=scroll.set)
        scroll.config(command=text.yview)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        text.pack(fill=tk.BOTH, expand=1)
        text.insert("1.0", HELP_TEXT)
        text.config(state="disabled")


if __name__ == "__main__":
    window = tk.Tk()
    HelpDesk(window)
    window.mainloop()
