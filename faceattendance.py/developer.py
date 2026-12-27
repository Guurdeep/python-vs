import tkinter as tk

from config import add_header, add_background, load_photo, DEVELOPER_NAME

ABOUT = f"""Face Recognition Attendance System

Developed by {DEVELOPER_NAME}

What it does
  •  Registers students (with their consent) and keeps the records in a MySQL database
  •  Enrols faces from the webcam and rejects blurry, dark or off-centre photos
  •  Recognises several faces at once, with a liveness check against photos
  •  Marks Present, Late and Absent for each class session; every manual change is logged
  •  Shows a dashboard and exports reports to Excel, PDF and CSV; can email absence notices

Built with
  •  Python and Tkinter for the screens
  •  OpenCV (YuNet face detector + SFace face recogniser)
  •  MySQL, Pillow, openpyxl and reportlab
"""


class Developer:
    def __init__(self, root):
        self.root = root
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        root.title("Developer")

        header_h = 130
        add_header(root, ("university1.jpeg", "face recognition image.png", "university2.jpg"), header_h)
        bg = add_background(root, header_h)

        tk.Label(bg, text="DEVELOPER", font=("times new roman", 30, "bold"),
                 bg="white", fg="red").place(x=0, y=0, width=sw, height=45)

        pic = min(420, sh - header_h - 170)
        self.photo = load_photo("developer.jpg", (pic, pic))
        side = tk.Label(bg, image=self.photo, bd=3, relief=tk.RIDGE)
        side.image = self.photo   # keep a reference so Tk does not drop the picture
        side.place(x=30, y=65, width=pic, height=pic)

        card = tk.Frame(bg, bd=2, relief=tk.RIDGE, bg="white")
        card.place(x=pic + 60, y=65, width=sw - pic - 90, height=pic)
        tk.Label(card, text=ABOUT, justify="left", anchor="nw", bg="white",
                 font=("times new roman", 14), padx=16, pady=12).pack(fill=tk.BOTH, expand=1)


if __name__ == "__main__":
    window = tk.Tk()
    Developer(window)
    window.mainloop()
