from tkinter import*
from tkinter import ttk
from PIL import Image,ImageTk
from student import Student
import os
from train import Train
from face_recognition import Face_Recognition
from attendance import Attendance
from help_desk import HelpDesk
from developer import Developer
from tkinter import messagebox
from config import DATA_DIR, IMAGE_DIR
import session_state, auth, subprocess, sys
from tkinter import simpledialog
from dashboard import Dashboard
from admin import AdminWindow

class Face_Recognition_System:
    def __init__(self,root):
        self.root=root
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        design_width = 1366
        design_height = 768

        def sx(value):
            return max(1, round(value * screen_width / design_width))

        def sy(value):
            return max(1, round(value * screen_height / design_height))

        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        self.root.title("face recognition system")

    # 1st image
        first_width = sx(450)
        second_width = sx(451)
        third_width = screen_width - first_width - second_width

        header_height = sy(130)
        content_top = sy(85)
        content_bottom = sy(330)
        card_width = max(sx(160), min(sx(230), screen_width // 6))
        card_height = max(sy(160), min(sy(220), screen_height // 4))
        button_height = max(sy(32), min(sy(40), screen_height // 20))

        def card_x(index):
            gap = max(sx(10), (screen_width - (4 * card_width)) // 5)
            return gap + index * (card_width + gap)

        img=Image.open(os.path.join(IMAGE_DIR,"university1.jpeg"))
        img=img.resize((first_width,130),Image.Resampling.LANCZOS)
        self.photoimg=ImageTk.PhotoImage(img)
    
        f_lbl=Label(self.root,image=self.photoimg)
        f_lbl.place(x=0,y=0,width=first_width,height=130)

    # 2nd image
        img1=Image.open(os.path.join(IMAGE_DIR,"face recognition image.png"))
        img1=img1.resize((second_width,130),Image.Resampling.LANCZOS)
        self.photoimg1=ImageTk.PhotoImage(img1)

        f_lbl=Label(self.root,image=self.photoimg1)
        f_lbl.place(x=first_width,y=0,width=second_width,height=130)

    # 3rd image
        img2=Image.open(os.path.join(IMAGE_DIR,"university2.jpg"))
        img2=img2.resize((third_width,130),Image.Resampling.LANCZOS)
        self.photoimg2=ImageTk.PhotoImage(img2)

        f_lbl=Label(self.root,image=self.photoimg2)
        f_lbl.place(x=first_width+second_width,y=0,width=third_width,height=130)

    # background image
        img3=Image.open(os.path.join(IMAGE_DIR,"backgnd.png"))
        img3=img3.resize((screen_width,screen_height-header_height),Image.Resampling.LANCZOS)
        self.photoimg3=ImageTk.PhotoImage(img3)

        bg_img=Label(self.root,image=self.photoimg3)
        bg_img.place(x=0,y=header_height,width=screen_width,height=screen_height-header_height)

        title_lbl=Label(bg_img,text="FACE RECOGNITION ATTENDANCE SYSTEM SOFTWARE",font=("times new roman",30,"bold"),bg="white",fg="red",anchor="center")
        title_lbl.place(x=0,y=0,width=screen_width,height=sy(45))

        # signed-in user and shortcuts
        bar=Frame(bg_img,bg="white")
        bar.place(x=0,y=sy(46),width=screen_width-24,height=sy(34))
        Label(bar,text=f"  Signed in: {session_state.current['name']} ({session_state.current['role']})",bg="white",fg="darkblue",font=("times new roman",12,"bold")).pack(side=LEFT)
        for text,cmd in (("Logout",self.logout),("Change password",self.change_password),("Dashboard",self.dashboard_data),("Administration",self.admin_data)):
            Button(bar,text=text,command=cmd,cursor="hand2",font=("times new roman",11,"bold"),bg="darkblue",fg="white").pack(side=RIGHT,padx=3,pady=2)

        # student buttton
        img4=Image.open(os.path.join(IMAGE_DIR,"student.jpeg"))
        img4=img4.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg4=ImageTk.PhotoImage(img4)

        b1=Button(bg_img,image=self.photoimg4,command=self.student_details,cursor="hand2")
        b1.place(x=card_x(0),y=content_top,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="STUDENT DETAILS",command=self.student_details,cursor="hand2",font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(0),y=content_top + card_height - button_height,width=card_width,height=button_height)

        # Detect face buttton
        img5=Image.open(os.path.join(IMAGE_DIR,"facedetector.jpeg"))
        img5=img5.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg5=ImageTk.PhotoImage(img5)

        b1=Button(bg_img,image=self.photoimg5,cursor="hand2",command=self.face_data)
        b1.place(x=card_x(1),y=content_top,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Face Detector",cursor="hand2",command=self.face_data,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(1),y=content_top + card_height - button_height,width=card_width,height=button_height)

        # Attendance face buttton
        img6=Image.open(os.path.join(IMAGE_DIR,"attendance2.jpeg"))
        img6=img6.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg6=ImageTk.PhotoImage(img6)

        b1=Button(bg_img,image=self.photoimg6,cursor="hand2",command=self.attendance_data)
        b1.place(x=card_x(2),y=content_top,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Attendance",cursor="hand2",command=self.attendance_data,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(2),y=content_top + card_height - button_height,width=card_width,height=button_height)

        # Help face buttton
        img7=Image.open(os.path.join(IMAGE_DIR,"helpdesk.jpeg"))
        img7=img7.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg7=ImageTk.PhotoImage(img7)

        b1=Button(bg_img,image=self.photoimg7,cursor="hand2",command=self.help_data)
        b1.place(x=card_x(3),y=content_top,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Help Desk",cursor="hand2",command=self.help_data,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(3),y=content_top + card_height - button_height,width=card_width,height=button_height)

        # Train face buttton
        img8=Image.open(os.path.join(IMAGE_DIR,"train.jpeg"))
        img8=img8.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg8=ImageTk.PhotoImage(img8)

        b1=Button(bg_img,image=self.photoimg8,cursor="hand2",command=self.train_data)
        b1.place(x=card_x(0),y=content_bottom,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Train Data",cursor="hand2",command=self.train_data,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(0),y=content_bottom + card_height - button_height,width=card_width,height=button_height)

        # Photos face buttton
        img9=Image.open(os.path.join(IMAGE_DIR,"photos.jpg"))
        img9=img9.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg9=ImageTk.PhotoImage(img9)

        b1=Button(bg_img,image=self.photoimg9,cursor="hand2",command=self.open_img)
        b1.place(x=card_x(1),y=content_bottom,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Photos",cursor="hand2",command=self.open_img,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(1),y=content_bottom + card_height - button_height,width=card_width,height=button_height)

        # Developer face buttton
        img10=Image.open(os.path.join(IMAGE_DIR,"developer.jpg"))
        img10=img10.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg10=ImageTk.PhotoImage(img10)

        b1=Button(bg_img,image=self.photoimg10,cursor="hand2",command=self.developer_data)
        b1.place(x=card_x(2),y=content_bottom,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Developer",cursor="hand2",command=self.developer_data,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(2),y=content_bottom + card_height - button_height,width=card_width,height=button_height)

        # Exit face buttton
        img11=Image.open(os.path.join(IMAGE_DIR,"exit.jpeg"))
        img11=img11.resize((220,220),Image.Resampling.LANCZOS)
        self.photoimg11=ImageTk.PhotoImage(img11)

        b1=Button(bg_img,image=self.photoimg11,cursor="hand2",command=self.iExit)
        b1.place(x=card_x(3),y=content_bottom,width=card_width,height=card_height)

        b1_1=Button(bg_img,text="Exit",cursor="hand2",command=self.iExit,font=("times new roman",15,"bold"),bg="darkblue",fg="white")
        b1_1.place(x=card_x(3),y=content_bottom + card_height - button_height,width=card_width,height=button_height)

    def open_img(self):
        os.makedirs(DATA_DIR,exist_ok=True)
        os.startfile(DATA_DIR)

# functions buttons
    def student_details(self):
        self.new_window = Toplevel(self.root)
        self.app=Student(self.new_window)


    def train_data(self):
        self.new_window = Toplevel(self.root)
        self.app=Train(self.new_window)

    def face_data(self):
        self.new_window = Toplevel(self.root)
        self.app=Face_Recognition(self.new_window)

    def attendance_data(self):
        self.new_window = Toplevel(self.root)
        self.app=Attendance(self.new_window)

    def help_data(self):
        self.new_window = Toplevel(self.root)
        self.app=HelpDesk(self.new_window)

    def developer_data(self):
        self.new_window = Toplevel(self.root)
        self.app=Developer(self.new_window)

    def iExit(self):
        if messagebox.askyesno("Exit","Do you want to exit this program?",parent=self.root):
            self.root.destroy()

    def dashboard_data(self):
        self.new_window = Toplevel(self.root)
        self.app=Dashboard(self.new_window)

    def admin_data(self):
        self.new_window = Toplevel(self.root)
        self.app=AdminWindow(self.new_window)

    def change_password(self):
        old=simpledialog.askstring("Change password","Current password:",show="*",parent=self.root)
        if not old:
            return
        new=simpledialog.askstring("Change password","New password (8+ characters, letters and numbers):",show="*",parent=self.root)
        if not new:
            return
        try:
            auth.change_password(session_state.current['username'],old,new)
        except auth.AuthError as exc:
            messagebox.showerror("Error",str(exc),parent=self.root)
            return
        messagebox.showinfo("Done","Password changed.",parent=self.root)

    def logout(self):
        session_state.logout()
        subprocess.Popen([sys.executable]+sys.argv)
        self.root.destroy()

    


def _on_tk_error(self,exc,val,tb):
    import logging
    logging.getLogger("faceattendance").error("Unhandled error",exc_info=(exc,val,tb))
    messagebox.showerror("Unexpected error",f"{val}\n\nDetails were saved to logs/app.log")


if __name__=="__main__":
    import logging, logsetup, schema, login, backup
    logsetup.setup()
    Tk.report_callback_exception=_on_tk_error
    root=Tk()
    root.withdraw()
    try:
        schema.migrate()
    except Exception as es:
        messagebox.showerror("Database error",f"Could not prepare the database:\n{es}\n\nCheck that the MySQL service is running and the .env file is correct.")
        raise SystemExit(1)
    if not login.run_login(root):
        raise SystemExit(0)
    try:
        backup.maybe_daily_backup()
    except Exception:
        logging.getLogger("faceattendance").exception("Daily backup failed")
    root.deiconify()
    obj=Face_Recognition_System(root)
    root.mainloop()
