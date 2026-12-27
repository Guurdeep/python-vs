from tkinter import*
from tkinter import ttk
from PIL import Image,ImageTk
from tkinter import messagebox
import sys
from config import get_connection, DATA_DIR, IMAGE_DIR
import enrol, repo, session_state
import cv2
import os


class Student:
    def __init__(self,root):
        self.root=root
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        self.root.title("face recognition system")

        # variables
        self.var_dep=StringVar()
        self.var_course=StringVar()
        self.var_year=StringVar()
        self.var_semester=StringVar()
        self.var_std_id=StringVar()
        self.var_std_name=StringVar()
        self.var_div=StringVar()
        self.var_roll=StringVar()
        self.var_gender=StringVar()
        self.var_dob=StringVar()
        self.var_email=StringVar()
        self.var_phone=StringVar()
        self.var_address=StringVar()
        self.var_teacher=StringVar()
        self.var_consent=IntVar()
        

    # 1st image
        img=Image.open(os.path.join(IMAGE_DIR,"face image.png"))
        img=img.resize((456,130),Image.Resampling.LANCZOS)
        self.photoimg=ImageTk.PhotoImage(img)
    
        f_lbl=Label(self.root,image=self.photoimg)
        f_lbl.place(x=0,y=0,width=456,height=130)
        
    # 2nd image
        img1=Image.open(os.path.join(IMAGE_DIR,"school-facial-recognition.jpg"))
        img1=img1.resize((460,130),Image.Resampling.LANCZOS)
        self.photoimg1=ImageTk.PhotoImage(img1)

        f_lbl=Label(self.root,image=self.photoimg1)
        f_lbl.place(x=456,y=0,width=460,height=130)

    # 3rd image
        img2=Image.open(os.path.join(IMAGE_DIR,"faceimage2.jpeg"))
        img2=img2.resize((460,130),Image.Resampling.LANCZOS)
        self.photoimg2=ImageTk.PhotoImage(img2)

        f_lbl=Label(self.root,image=self.photoimg2)
        f_lbl.place(x=900,y=0,width=460,height=130)

    # background image
        img3=Image.open(os.path.join(IMAGE_DIR,"backgnd.png"))
        img3=img3.resize((screen_width,screen_height-130),Image.Resampling.LANCZOS)
        self.photoimg3=ImageTk.PhotoImage(img3)

        bg_img=Label(self.root,image=self.photoimg3)
        bg_img.place(x=0,y=130,width=screen_width,height=screen_height-130)

        title_lbl=Label(bg_img,text="STUDENT MANAGEMENT SYSTEM",font=("times new roman",35,"bold"),bg="white",fg="darkgreen")
        title_lbl.place(x=0,y=0,width=screen_width,height=40)

        main_frame=Frame(bg_img,bd=2)
        main_frame.place(x=0,y=42,width=screen_width-10,height=screen_height-180)

    # left label frame
        left_frame=LabelFrame(main_frame,bd=2,bg="white",relief=RIDGE,text="Student Details",font=("times new roman",12,"bold"))
        panel_width = (screen_width - 30) // 2
        left_frame.place(x=0,y=5,width=panel_width,height=505)
        
        img_left=Image.open(os.path.join(IMAGE_DIR,"hands1.jpg"))
        img_left=img_left.resize((panel_width,75),Image.Resampling.LANCZOS)
        self.photoimg_left=ImageTk.PhotoImage(img_left)

        f_lbl=Label(left_frame,image=self.photoimg_left)
        f_lbl.place(x=0,y=0,width=panel_width,height=75)
        

    # current course info
        current_course_frame=LabelFrame(left_frame,bd=2,bg="white",relief=RIDGE,text="Current Course Information",font=("times new roman",12,"bold"))
        current_course_frame.place(x=5,y=78,width=panel_width-10,height=100)

    # Department
        dep_label=Label(current_course_frame,text="Department",font=("times new roman",12,"bold"),bg="white")
        dep_label.grid(row=0,column=0,padx=10,sticky=W)

        dep_combo=ttk.Combobox(current_course_frame,textvariable=self.var_dep,font=("times new roman",12,"bold"),state="readonly",width=20)
        dep_combo["values"]=("Select Department","Computer","MNC","ECE","Electrical","Civil","Mechanical")
        dep_combo.current(0)
        dep_combo.grid(row=0,column=1,padx=10,pady=5,sticky=W)

    # Course
        course_label=Label(current_course_frame,text="Course",font=("times new roman",12,"bold"),bg="white")
        course_label.grid(row=0,column=2,padx=30,sticky=W)

        course_combo=ttk.Combobox(current_course_frame,textvariable=self.var_course,font=("times new roman",12,"bold"),state="readonly",width=20)
        course_combo["values"]=("Select Course","FE","SE","TE","BE")
        course_combo.current(0)
        course_combo.grid(row=0,column=3,padx=10,pady=5,sticky=W)

        
    # Year
        year_label=Label(current_course_frame,text="Year",font=("times new roman",12,"bold"),bg="white")
        year_label.grid(row=1,column=0,padx=10,sticky=W)

        year_combo=ttk.Combobox(current_course_frame,textvariable=self.var_year,font=("times new roman",12,"bold"),state="readonly",width=20)
        year_combo["values"]=("Select Year","2021-25","2022-26","2023-27","2024-28")
        year_combo.current(0)
        year_combo.grid(row=1,column=1,padx=10,pady=5,sticky=W)

    # semester
        semester_label=Label(current_course_frame,text="Semester",font=("times new roman",12,"bold"),bg="white")
        semester_label.grid(row=1,column=2,padx=30,sticky=W)

        semester_combo=ttk.Combobox(current_course_frame,textvariable=self.var_semester,font=("times new roman",12,"bold"),state="readonly",width=20)
        semester_combo["values"]=("Select Semester","Semester-1","Semester-2","Semester-3","Semester-4")
        semester_combo.current(0)
        semester_combo.grid(row=1,column=3,padx=10,pady=5,sticky=W)

    # Class Student info
        class_student_frame=LabelFrame(left_frame,bd=2,bg="white",relief=RIDGE,text="Class Student Information",font=("times new roman",12,"bold"))
        class_student_frame.place(x=5,y=188,width=panel_width-10,height=300)

    # student id
        studentId_label=Label(class_student_frame,text="StudentId",font=("times new roman",12,"bold"),bg="white")
        studentId_label.grid(row=0,column=0,padx=10,pady=5,sticky=W)

        studentId_entry=ttk.Entry(class_student_frame,textvariable=self.var_std_id,width=20,font=("times new roman",13,"bold"))
        studentId_entry.grid(row=0,column=1,padx=10,pady=5,sticky=W)

    # student name
        studentName_label=Label(class_student_frame,text="Student Name:",font=("times new roman",12,"bold"),bg="white")
        studentName_label.grid(row=0,column=2,padx=10,pady=5,sticky=W)

        studentName_entry=ttk.Entry(class_student_frame,textvariable=self.var_std_name,width=18,font=("times new roman",13,"bold"))
        studentName_entry.grid(row=0,column=3,padx=10,pady=5,sticky=W)

    #  class division
        class_div_label=Label(class_student_frame,text="Class Division:",font=("times new roman",12,"bold"),bg="white")
        class_div_label.grid(row=1,column=0,padx=10,pady=5,sticky=W)

        # class_div_entry=ttk.Entry(class_student_frame,textvariable=self.var_div,width=20,font=("times new roman",13,"bold"))
        # class_div_entry.grid(row=1,column=1,padx=10,pady=5,sticky=W)

        div_combo=ttk.Combobox(class_student_frame,textvariable=self.var_div,font=("times new roman",12,"bold"),state="readonly",width=20)
        div_combo["values"]=("Select Division","A","B","C")
        div_combo.current(0)
        div_combo.grid(row=1,column=1,padx=10,pady=5,sticky=W)


    # Roll no 
        roll_no_label=Label(class_student_frame,text="Roll no:",font=("times new roman",12,"bold"),bg="white")
        roll_no_label.grid(row=1,column=2,padx=10,pady=5,sticky=W)

        roll_no_entry=ttk.Entry(class_student_frame,textvariable=self.var_roll,width=18,font=("times new roman",13,"bold"))
        roll_no_entry.grid(row=1,column=3,padx=10,pady=5,sticky=W)

    # Gender
        gender_label=Label(class_student_frame,text="Gender:",font=("times new roman",12,"bold"),bg="white")
        gender_label.grid(row=2,column=0,padx=10,pady=5,sticky=W)

        # gender_entry=ttk.Entry(class_student_frame,width=20,textvariable=self.var_gender,font=("times new roman",13,"bold"))
        # gender_entry.grid(row=2,column=1,padx=10,pady=5,sticky=W)

        gender_combo=ttk.Combobox(class_student_frame,textvariable=self.var_gender,font=("times new roman",12,"bold"),state="readonly",width=20)
        gender_combo["values"]=("Select Gender","Male","Female","Other")
        gender_combo.current(0)
        gender_combo.grid(row=2,column=1,padx=10,pady=5,sticky=W)


    # DOB
        dob_label=Label(class_student_frame,text="DOB:",font=("times new roman",12,"bold"),bg="white")
        dob_label.grid(row=2,column=2,padx=10,pady=5,sticky=W)

        dob_entry=ttk.Entry(class_student_frame,textvariable=self.var_dob,width=18,font=("times new roman",13,"bold"))
        dob_entry.grid(row=2,column=3,padx=10,pady=5,sticky=W)

    # Email
        email_label=Label(class_student_frame,text="Email:",font=("times new roman",12,"bold"),bg="white")
        email_label.grid(row=3,column=0,padx=10,pady=5,sticky=W)

        email_entry=ttk.Entry(class_student_frame,textvariable=self.var_email,width=20,font=("times new roman",13,"bold"))
        email_entry.grid(row=3,column=1,padx=10,pady=5,sticky=W)

    # Phone no
        phone_label=Label(class_student_frame,text="Phone No:",font=("times new roman",12,"bold"),bg="white")
        phone_label.grid(row=3,column=2,padx=10,pady=5,sticky=W)

        phone_entry=ttk.Entry(class_student_frame,textvariable=self.var_phone,width=18,font=("times new roman",13,"bold"))
        phone_entry.grid(row=3,column=3,padx=10,pady=5,sticky=W)

    # Address
        address_label=Label(class_student_frame,text="Address:",font=("times new roman",12,"bold"),bg="white")
        address_label.grid(row=4,column=0,padx=10,pady=5,sticky=W)

        address_entry=ttk.Entry(class_student_frame,textvariable=self.var_address,width=20,font=("times new roman",13,"bold"))
        address_entry.grid(row=4,column=1,padx=10,pady=5,sticky=W)

    # Teacher Name
        teacher_label=Label(class_student_frame,text="Teacher Name:",font=("times new roman",12,"bold"),bg="white")
        teacher_label.grid(row=4,column=2,padx=10,pady=5,sticky=W)

        teacher_entry=ttk.Entry(class_student_frame,textvariable=self.var_teacher,width=18,font=("times new roman",13,"bold"))
        teacher_entry.grid(row=4,column=3,padx=10,pady=5,sticky=W)

    # radio buttons
        self.var_radio1=StringVar()
        radiobtn1=ttk.Radiobutton(class_student_frame,variable=self.var_radio1,text="Take Photo sample",value="Yes")
        radiobtn1.grid(row=5,column=0,pady=8)
    
        radiobtn2=ttk.Radiobutton(class_student_frame,variable=self.var_radio1,text="No Photo sample",value="No")
        radiobtn2.grid(row=5,column=1,pady=8)

        consent_chk=Checkbutton(class_student_frame,text="Student consents to face data use",variable=self.var_consent,bg="white",font=("times new roman",11,"bold"))
        consent_chk.grid(row=5,column=2,columnspan=2,pady=8,sticky=W)
    
    # buttons frame
        btn_frame=Frame(class_student_frame,bd=2,relief=RIDGE,bg="white")
        btn_frame.place(x=0,y=210,width=panel_width-10,height=33)
    
        save_btn=Button(btn_frame,text="Save",command=self.add_data,width=16,font=("times new roman",13,"bold"),bg="blue",fg="white")
        save_btn.grid(row=0,column=0)
    
        update_btn=Button(btn_frame,text="Update",command=self.update_data,width=16,font=("times new roman",13,"bold"),bg="blue",fg="white")
        update_btn.grid(row=0,column=1)
    
        delete_btn=Button(btn_frame,text="Delete",command=self.delete_data,width=16,font=("times new roman",13,"bold"),bg="blue",fg="white")
        delete_btn.grid(row=0,column=2)
    
        reset_btn=Button(btn_frame,text="Reset",command=self.reset_data,width=16,font=("times new roman",13,"bold"),bg="blue",fg="white")
        reset_btn.grid(row=0,column=3)
    
        btn_frame1=Frame(class_student_frame,bd=2,relief=RIDGE,bg="white")
        btn_frame1.place(x=0,y=240,width=panel_width-10,height=32)
    
        take_photo_btn=Button(btn_frame1,text="Take Photo Sample",command=self.generate_dataset,width=22,font=("times new roman",13,"bold"),bg="blue",fg="white")
        take_photo_btn.grid(row=0,column=0)
    
        update_photo_btn=Button(btn_frame1,text="Update Photo Sample",command=self.generate_dataset,width=22,font=("times new roman",13,"bold"),bg="blue",fg="white")
        update_photo_btn.grid(row=0,column=1)

        delete_face_btn=Button(btn_frame1,text="Delete Face Data",command=self.delete_face_data,width=22,font=("times new roman",13,"bold"),bg="red",fg="white")
        delete_face_btn.grid(row=0,column=2)
        
        
    
     
     # right label frame
        Right_frame=LabelFrame(main_frame,bd=2,bg="white",relief=RIDGE,text="Student Details",font=("times new roman",12,"bold"))
        Right_frame.place(x=panel_width+10,y=5,width=panel_width,height=505)
    
        img_right=Image.open(os.path.join(IMAGE_DIR,"hands1.jpg"))
        img_right=img_right.resize((panel_width-10,130),Image.Resampling.LANCZOS)
        self.photoimg_right=ImageTk.PhotoImage(img_right)
    
        f_lbl=Label(Right_frame,image=self.photoimg_right)
        f_lbl.place(x=5,y=0,width=panel_width-10,height=130)
    
        # search system
        Search_frame=LabelFrame(Right_frame,bd=2,bg="white",relief=RIDGE,text="Search system",font=("times new roman",12,"bold"))
        Search_frame.place(x=5,y=115,width=panel_width-10,height=65)
    
        search_label=Label(Search_frame,text="Search By:",font=("times new roman",12,"bold"),bg="red",fg="white")
        search_label.grid(row=0,column=0,padx=10,pady=5,sticky=W)


        self.var_search_by=StringVar()
        self.var_search_txt=StringVar()

        search_combo=ttk.Combobox(Search_frame,textvariable=self.var_search_by,font=("times new roman",12,"bold"),state="readonly",width=15)
        search_combo["values"]=("Select","Roll_No","Phone_No")
        search_combo.current(0)
        search_combo.grid(row=0,column=1,padx=2,pady=10,sticky=W)

        search_entry=ttk.Entry(Search_frame,textvariable=self.var_search_txt,width=15,font=("times new roman",13,"bold"))
        search_entry.grid(row=0,column=2,padx=10,pady=5,sticky=W)

        search_btn=Button(Search_frame,text="Search",command=self.search_data,cursor="hand2",width=12,font=("times new roman",12,"bold"),bg="blue",fg="white")
        search_btn.grid(row=0,column=3,padx=4)

        showAll_btn=Button(Search_frame,text="Show All",command=self.fetch_data,cursor="hand2",width=12,font=("times new roman",12,"bold"),bg="blue",fg="white")
        showAll_btn.grid(row=0,column=4,padx=4)
    
    # table frame
        table_frame=Frame(Right_frame,bd=2,bg="white",relief=RIDGE)
        table_frame.place(x=5,y=190,width=panel_width-10,height=295)

        scroll_x=ttk.Scrollbar(table_frame,orient=HORIZONTAL)         
        scroll_y=ttk.Scrollbar(table_frame,orient=VERTICAL)

        self.student_table=ttk.Treeview(table_frame,column=("dep","course","year","sem","id","name","div","roll","gender","dob","email","phone","address","teacher","photo"),xscrollcommand=scroll_x.set,yscrollcommand=scroll_y.set)

        scroll_x.pack(side=BOTTOM,fill=X)
        scroll_y.pack(side=RIGHT,fill=Y)
        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("dep",text="Department")
        self.student_table.heading("course",text="Course")
        self.student_table.heading("year",text="Year")
        self.student_table.heading("sem",text="Semester")
        self.student_table.heading("id",text="StudentId")
        self.student_table.heading("name",text="Name")
        self.student_table.heading("roll", text="Roll")
        self.student_table.heading("gender", text="Gender")

        self.student_table.heading("div",text="Division")
        self.student_table.heading("dob",text="DOB")
        self.student_table.heading("email",text="Email")
        self.student_table.heading("phone",text="Phone")
        self.student_table.heading("address",text="Address")
        self.student_table.heading("teacher",text="Teacher")
        self.student_table.heading("photo",text="PhotoSampleStatus")
        self.student_table["show"]="headings"

        self.student_table.column("dep",width=100)
        self.student_table.column("course",width=100)
        self.student_table.column("year",width=100)
        self.student_table.column("sem",width=100)
        self.student_table.column("id",width=100)
        self.student_table.column("name",width=100)
        self.student_table.column("roll",width=100)
        self.student_table.column("gender",width=100)
        self.student_table.column("div",width=100)
        self.student_table.column("dob",width=100)
        self.student_table.column("email",width=100)
        self.student_table.column("phone",width=100)
        self.student_table.column("address",width=100)
        self.student_table.column("teacher",width=100)
        self.student_table.column("photo",width=150)

        self.student_table.pack(fill=BOTH,expand=1)
        self.student_table.bind("<ButtonRelease>",self.get_cursor)
        # only an administrator may add, change, delete or register faces
        if not session_state.is_admin():
            for frame in (btn_frame,btn_frame1):
                for widget in frame.winfo_children():
                    if widget.cget("text")!="Reset":
                        widget.config(state=DISABLED)
        self.fetch_data()

    # ---- helpers
    def _form_ok(self):
        if self.var_dep.get()=="Select Department" or self.var_std_name.get().strip()=="" or self.var_std_id.get().strip()=="":
            messagebox.showerror("Error","All Fields Are Required",parent=self.root)
            return False
        student_id=self.var_std_id.get().strip()
        if not (student_id.isascii() and student_id.isdigit()):
            messagebox.showerror("Error","Student ID must be a whole number (1, 2, 3 ...). The camera uses it to recognise the student.",parent=self.root)
            return False
        email=self.var_email.get().strip()
        if email and "@" not in email:
            messagebox.showerror("Error","Email address is not valid",parent=self.root)
            return False
        self.var_std_id.set(str(int(student_id)))   # 007 and 7 are the same student
        return True

    def _save_changes(self):
        """Update the student with the Student ID in the form. False if there is none."""
        conn=get_connection()
        try:
            my_cursor=conn.cursor()
            my_cursor.execute("select 1 from student where Student_id=%s",(self.var_std_id.get(),))
            if my_cursor.fetchone() is None:
                return False
            my_cursor.execute("update student set Dep=%s,Course=%s,Year=%s,Semester=%s,Name=%s,Division=%s,Roll=%s,Gender=%s,Dob=%s,Email=%s,Phone=%s,Address=%s,Teacher=%s,PhotoSample=%s,Consent=%s,Consent_date=IF(%s=1 AND Consent_date IS NULL,CURDATE(),Consent_date) where Student_id=%s",(
                self.var_dep.get(),
                self.var_course.get(),
                self.var_year.get(),
                self.var_semester.get(),
                self.var_std_name.get().strip(),
                self.var_div.get(),
                self.var_roll.get(),
                self.var_gender.get(),
                self.var_dob.get(),
                self.var_email.get().strip(),
                self.var_phone.get(),
                self.var_address.get(),
                self.var_teacher.get(),
                self.var_radio1.get(),
                self.var_consent.get(),
                self.var_consent.get(),
                self.var_std_id.get(),
            ))
            conn.commit()
            return True
        finally:
            conn.close()

    # function declaration
    def add_data(self):
        if not self._form_ok():
            return
        try:
            conn=get_connection()
            my_cursor=conn.cursor()
            my_cursor.execute("insert into student (Dep,Course,Year,Semester,Student_id,Name,Division,Roll,Gender,Dob,Email,Phone,Address,Teacher,PhotoSample,Consent,Consent_date) values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,IF(%s=1,CURDATE(),NULL))",(
                self.var_dep.get(),
                self.var_course.get(),
                self.var_year.get(),
                self.var_semester.get(),
                self.var_std_id.get(),
                self.var_std_name.get().strip(),
                self.var_div.get(),
                self.var_roll.get(),
                self.var_gender.get(),
                self.var_dob.get(),
                self.var_email.get().strip(),
                self.var_phone.get(),
                self.var_address.get(),
                self.var_teacher.get(),
                self.var_radio1.get(),
                self.var_consent.get(),
                self.var_consent.get(),
            ))
            conn.commit()
            conn.close()
            self.fetch_data()
            messagebox.showinfo("success","Student details has been added successfully",parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    # fetch data
    STUDENT_COLUMNS="Dep,Course,Year,Semester,Student_id,Name,Division,Roll,Gender,Dob,Email,Phone,Address,Teacher,PhotoSample,Consent"

    def _show_rows(self,rows):
        self.student_table.delete(*self.student_table.get_children())
        self.rows_by_iid={}
        for n,row in enumerate(rows):
            iid=str(n)
            self.rows_by_iid[iid]=tuple("" if v is None else str(v) for v in row)
            self.student_table.insert("",END,iid=iid,values=self.rows_by_iid[iid][:15])

    def _load_students(self,where="",params=()):
        try:
            conn=get_connection()
            my_cursor=conn.cursor()
            my_cursor.execute(f"select {self.STUDENT_COLUMNS} from student {where} order by cast(Student_id as unsigned)",params)
            rows=my_cursor.fetchall()
            conn.close()
        except Exception as es:
            messagebox.showerror("Database error",f"Could not load students:\n{es}",parent=self.root)
            return None
        self._show_rows(rows)
        return rows

    def fetch_data(self):
        self._load_students()

    # search
    def search_data(self):
        column={"Roll_No":"Roll","Phone_No":"Phone"}.get(self.var_search_by.get())
        term=self.var_search_txt.get().strip()
        if column is None or term=="":
            messagebox.showerror("Error","Choose Roll_No or Phone_No and type what to look for",parent=self.root)
            return
        rows=self._load_students(f"where {column} like %s",(f"%{term}%",))
        if rows is not None and len(rows)==0:
            messagebox.showinfo("Search","No student found",parent=self.root)


    # get cursor
    def get_cursor(self,event=""):
        cursor_focus=self.student_table.focus()
        # use the text kept from the database: the table widget would turn
        # values like 0123 into 123
        data=self.rows_by_iid.get(cursor_focus)
        if not data or len(data)<16:
            return
        for var,value in zip((self.var_dep,self.var_course,self.var_year,self.var_semester,
                              self.var_std_id,self.var_std_name,self.var_div,self.var_roll,
                              self.var_gender,self.var_dob,self.var_email,self.var_phone,
                              self.var_address,self.var_teacher,self.var_radio1,self.var_consent),data):
            var.set(value)

    #  update function
    def update_data(self):
        if not self._form_ok():
            return
        if not messagebox.askyesno("Update","Do you want to update this student's details?",parent=self.root):
            return
        try:
            if not self._save_changes():
                messagebox.showerror("Error","No student with this Student ID. Use Save to add a new student.",parent=self.root)
                return
            self.fetch_data()
            messagebox.showinfo("Success","Student details successfully updated",parent=self.root)
        except Exception as es:
            messagebox.showerror("Error",f"Due To:{str(es)}",parent=self.root)

    # delete function
    def delete_data(self):
        if self.var_std_id.get()=="":
            messagebox.showerror("Error","student id must be required",parent=self.root)
        else:
            try:
                delete=messagebox.askyesno("Student Delete page ","Delete this student and all their face data? Attendance history is kept.",parent=self.root)
                if delete>0:
                    conn=get_connection()
                    my_cursor=conn.cursor()
                    sql="delete from student where Student_id=%s"
                    val=(self.var_std_id.get(),)
                    my_cursor.execute(sql,val)
                    repo.delete_templates(self.var_std_id.get())
                    if self.var_std_id.get().isdigit():
                        enrol.remove_photos(self.var_std_id.get())
                    repo.audit(session_state.username(),"student_delete",f"student {self.var_std_id.get()}")
                else:
                    if not delete:
                        return
                conn.commit()
                self.fetch_data()
                conn.close()
                messagebox.showinfo("Delete","Successfully deleted student details",parent=self.root)
            except Exception as es:
                 messagebox.showerror("Error",f"Due To:{str(es)}",parent=self.root)
    # privacy: remove a student's face photos and face data, keep the record
    def delete_face_data(self):
        if not session_state.is_admin():
            return
        sid=self.var_std_id.get().strip()
        if not sid.isdigit():
            messagebox.showerror("Error","Click a student in the table first.",parent=self.root)
            return
        if not messagebox.askyesno("Delete face data","Delete all saved face photos and face data of this student?\nThe student record and attendance history stay.",parent=self.root):
            return
        templates=repo.delete_templates(sid)
        photos=enrol.remove_photos(sid)
        try:
            conn=get_connection()
            my_cursor=conn.cursor()
            my_cursor.execute("update student set PhotoSample='No' where Student_id=%s",(sid,))
            conn.commit()
            conn.close()
        except Exception as es:
            messagebox.showerror("Error",f"Due To:{str(es)}",parent=self.root)
        repo.audit(session_state.username(),"face_data_delete",f"student {sid}: {templates} templates, {photos} photos")
        self.fetch_data()
        messagebox.showinfo("Done",f"Removed {photos} photo(s) and {templates} face template(s).",parent=self.root)

    # reset data
    def reset_data(self):
        self.var_dep.set("Select Department")
        self.var_course.set("Select Course")
        self.var_year.set("Select Year")
        self.var_semester.set("Select Semester")
        self.var_std_id.set("")
        self.var_std_name.set("")
        self.var_div.set("Select Division")
        self.var_roll.set("")
        self.var_gender.set("Select Gender")
        self.var_dob.set("")
        self.var_email.set("")
        self.var_phone.set("")
        self.var_address.set("")
        self.var_teacher.set("")
        self.var_radio1.set("")
        self.var_consent.set(0)
    
    # register the face: quality-checked camera enrolment
    def generate_dataset(self):
        if not session_state.is_admin():
            messagebox.showerror("Error","Only an administrator can register faces.",parent=self.root)
            return
        if not self._form_ok():
            return
        if not self.var_consent.get():
            messagebox.showerror("Consent required","Tick 'Student consents to face data use' before taking face samples.",parent=self.root)
            return
        try:
            saved=self._save_changes()
        except Exception as es:
            messagebox.showerror("Error",f"Due To: {str(es)}",parent=self.root)
            return
        if not saved:
            messagebox.showerror("Error","Save this student first, then take the photo sample.",parent=self.root)
            return
        student_id=self.var_std_id.get()
        if not messagebox.askyesno("Face samples","Look at the camera and follow the on-screen hints.\n\nThis replaces any existing face photos and face data of this student. Continue?",parent=self.root):
            return
        try:
            count=enrol.enrol_student(student_id,session_state.username())
        except Exception as es:
            messagebox.showerror("Error",str(es),parent=self.root)
            return
        if count==0:
            messagebox.showinfo("Cancelled","Not enough good face samples were collected. Nothing was changed.",parent=self.root)
            return
        self.var_radio1.set("Yes")
        self._save_changes()
        self.fetch_data()
        self.reset_data()
        messagebox.showinfo("Result",f"Saved {count} good face samples for student {student_id}. The face data is ready to use.",parent=self.root)


if __name__=="__main__":
    root=Tk()
    obj=Student(root)
    root.mainloop()