from tkinter import*
from tkinter import ttk
from PIL import Image,ImageTk
from tkinter import messagebox
import enrol, session_state
from config import IMAGE_DIR
import cv2
import os
import numpy as np



class Train:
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

        header_height = sy(45)
        spacing = sy(10)
        usable_height = screen_height - header_height - (spacing * 3)
        top_image_height = max(sy(180), usable_height // 3)
        button_height = max(sy(45), usable_height // 7)
        bottom_image_height = max(sy(180), usable_height - top_image_height - button_height)

        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        self.root.title("face recognition system")


        title_lbl=Label(self.root,text="TRAIN DATA SET",font=("times new roman",35,"bold"),bg="white",fg="red")
        title_lbl.place(x=0,y=0,width=screen_width,height=header_height)

        img_top=Image.open(os.path.join(IMAGE_DIR,"hands1.jpg"))
        img_top=img_top.resize((screen_width,top_image_height),Image.Resampling.LANCZOS)
        self.photoimg_top=ImageTk.PhotoImage(img_top)

        f_lbl=Label(self.root,image=self.photoimg_top)
        f_lbl.place(x=0,y=header_height + spacing,width=screen_width,height=top_image_height)

        # button
        b1_1=Button(self.root,text="TRAIN DATA",command=self.train_classifier,cursor="hand2",font=("times new roman",30,"bold"),bg="red",fg="white")
        b1_1.place(x=0,y=header_height + spacing + top_image_height + spacing,width=screen_width,height=button_height)

        img_bottom=Image.open(os.path.join(IMAGE_DIR,"hands1.jpg"))
        img_bottom=img_bottom.resize((screen_width,bottom_image_height),Image.Resampling.LANCZOS)
        self.photoimg_bottom=ImageTk.PhotoImage(img_bottom)

        f_lbl=Label(self.root,image=self.photoimg_bottom)
        f_lbl.place(x=0,y=header_height + spacing + top_image_height + spacing + button_height + spacing,width=screen_width,height=bottom_image_height)

    def train_classifier(self):
        if not session_state.is_admin():
            messagebox.showerror("Error","Only an administrator can rebuild the face data.",parent=self.root)
            return
        self.root.config(cursor="watch")
        self.root.update()
        try:
            report=enrol.rebuild_templates(session_state.username())
        except Exception as es:
            messagebox.showerror("Error",f"Could not rebuild the face data:\n{es}",parent=self.root)
            return
        finally:
            self.root.config(cursor="")
        lines=[]
        for sid,name,usable,total in report:
            if total==0:
                note="no photos - register this student's face"
            elif usable==0:
                note=f"none of {total} photos usable - register the face again"
            elif usable<8:
                note=f"only {usable} of {total} photos usable - register again for best results"
            else:
                note=f"OK ({usable} of {total} photos used)"
            lines.append(f"{sid}  {name}:  {note}")
        messagebox.showinfo("Face data rebuilt","\n".join(lines) if lines else "No students found.",parent=self.root)



if __name__=="__main__":
    root=Tk()
    obj=Train(root)
    root.mainloop()