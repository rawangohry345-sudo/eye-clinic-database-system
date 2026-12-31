import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import mysql.connector #conect database to python
from mysql.connector import Error #import errors i sql 

# EyeCare GUI prototype for the existing eye_clinic MySQL schema.
# Use synthetic/demo data only. This is not a production-ready medical system.

NAVY, BLUE, BG, GREEN = "#142B4A", "#2878D0", "#F4F7FC", "#168A67"
WHITE, TEXT, MUTED, BORDER = "#FFFFFF", "#1F2D3D", "#68788A", "#DCE5EF"
PALE_BLUE, PALE_GREEN = "#EAF2FC", "#E8F5F0"

# a group of checkboxes; get() returns the ticked values as one comma separated string
class CheckGroup(ttk.Frame):
    def __init__(self, parent, values):
        super().__init__(parent)
        self.vars = {}
        for i, value in enumerate(values):
            self.vars[value] = tk.BooleanVar()
            ttk.Checkbutton(self, text=value, variable=self.vars[value]).grid(row=i//3, column=i%3, sticky="w", padx=(0,10))
    def get(self):
        return ",".join(v for v, var in self.vars.items() if var.get())

DAYS = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]

class EyeCare:
    def __init__(self, root): #instructor of class
        self.root = root #creating window
        root.title("EyeCare | Clinic Management")
        root.geometry("1360x850")
        root.minsize(1050, 680)
        root.configure(bg=BG)
        # any database error is shown to the user instead of failing silently in the terminal
        root.report_callback_exception = lambda exc, val, tb: messagebox.showerror("Operation failed", str(val))
        self.setup_styles()
        password = simpledialog.askstring("Database Login", "Enter MySQL root password:", show="*", parent=root)
        if password is None: #asking for password
            root.destroy()
            return
        try:
            self.db = mysql.connector.connect(host="localhost", user="root",
                                              password=password, database="eye_clinic" , autocommit=True)
        except Error as e:
            messagebox.showerror("Connection error", str(e))
            root.destroy()
            return
        self.build()
        self.refresh_all()
        root.protocol("WM_DELETE_WINDOW", self.close) #disconnect safely database when exit

    def rows(self, sql, params=()): #function get rows of data based on query sql commands string input
        cur = self.db.cursor()
        try:
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            cur.close()

    def execute(self, sql, params=()): #function get rows of data based on updating sql commands string input
        cur = self.db.cursor()
        try:
            cur.execute(sql, params)
            self.db.commit()
            return cur.lastrowid
        except Exception:
            self.db.rollback()
            raise
        finally:
            cur.close()

    def setup_styles(self): #function creates general style for whole app
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.root.option_add("*Font", ("Segoe UI", 10))
        style.configure(".", font=("Segoe UI", 10), foreground=TEXT)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("TLabelframe", background=WHITE, bordercolor=BORDER,
                         relief="solid", borderwidth=1)
        style.configure("TLabelframe.Label", background=WHITE, foreground=NAVY,
                         font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 9, "bold"),
                         padding=(13, 8), background=PALE_BLUE,
                         foreground=NAVY, bordercolor="#C9D9EC")
        style.map("TButton",
                  background=[("active", "#D8E7F8"), ("pressed", BLUE)],
                  foreground=[("pressed", WHITE), ("active", NAVY)])

        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(3, 5, 3, 0))
        style.configure("TNotebook.Tab", padding=(17, 10), background="#E7EDF5",
                         foreground="#536477", font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", WHITE), ("active", "#DCE8F6")],
                  foreground=[("selected", BLUE), ("active", NAVY)])

        style.configure("Treeview", background=WHITE, fieldbackground=WHITE,
                         foreground=TEXT, rowheight=31, borderwidth=0,
                         font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=NAVY, foreground=WHITE,
                         font=("Segoe UI", 9, "bold"), padding=(8, 10), relief="flat")
        style.map("Treeview",
                  background=[("selected", "#D9E9FB")],
                  foreground=[("selected", NAVY)])
        style.configure("Vertical.TScrollbar", background="#E7EDF5",
                         troughcolor=BG, bordercolor=BG, arrowsize=14)
        style.configure("Horizontal.TScrollbar", background="#E7EDF5",
                         troughcolor=BG, bordercolor=BG, arrowsize=14)

    def build(self):#build mai skeleton of app
        head = tk.Frame(self.root, bg=NAVY, height=78) #navigation bar
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Label(head, text="✚  EYECARE", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 22, "bold")).pack(side="left", padx=(26, 18))
        tk.Label(head, text="CLINIC MANAGEMENT  •  WORKSPACE", bg=NAVY, fg="#B9CBE0",
                 font=("Segoe UI", 9, "bold")).pack(side="left", pady=(7, 0))
        tk.Label(head, text="●  CONNECTED  |  eye_clinic", bg="#1D3B5F", fg="#B8F0D5",
                 font=("Segoe UI", 9, "bold"), padx=14, pady=8).pack(side="right", padx=24)

        body = ttk.Frame(self.root, padding=14)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Clinic Workspace", font=("Segoe UI", 21, "bold"),
                  foreground=NAVY).pack(anchor="w", pady=(3, 1))
        ttk.Label(body, text="Manage patient journeys, appointments, examinations, prescriptions and billing.",
                  foreground=MUTED).pack(anchor="w", pady=(2, 12))
        self.nb = ttk.Notebook(body)#for crating tabs
        self.nb.pack(fill="both", expand=True)

        self.pages = {}
        specs = [
            ("Dashboard", "dash"), ("Patients", "patients"),
            ("Appointments", "appointments"), ("Exams & Tests", "exams"),
            ("Prescriptions", "prescriptions"), ("Billing", "billing"),
            ("Doctors & Staff", "staff")
        ]
        for title, key in specs:
            page = ttk.Frame(self.nb)
            self.nb.add(page, text=title)
            self.pages[key] = page
        self.build_dashboard()
        self.build_patients()
        self.build_appointments()
        self.build_exams()
        self.build_prescriptions()
        self.build_billing()
        self.build_staff()
        # reload from MySQL when switching tabs, so changes made in Workbench also appear here
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self.refresh_all())

    def table(self, parent, columns, height, label, search_by, exact=False): #creating tables view (search_by = the only columns searched)
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)
        # search bar above the table
        bar = ttk.Frame(frame)
        bar.grid(row=0,column=0,columnspan=2,sticky="w",pady=(0,6))
        search = tk.StringVar() # holds the text typed in the search box
        ttk.Label(bar, text=f"Search by {label}:").pack(side="left", padx=(0,6))
        ttk.Entry(bar, textvariable=search, width=35).pack(side="left")
        ttk.Button(bar, text="Clear", command=lambda: search.set("")).pack(side="left", padx=6)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        tree.tag_configure("odd", background="#F4F8FD")
        tree.tag_configure("even", background=WHITE)
        for c in columns:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=360 if c=="Schedule_or_shifts" else max(112, min(230, len(c)*13)), anchor="center",
                        minwidth=90, stretch=True)
        sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=1,column=0,sticky="nsew")
        sy.grid(row=1,column=1,sticky="ns")
        sx.grid(row=2,column=0,sticky="ew")
        frame.rowconfigure(1,weight=1); frame.columnconfigure(0,weight=1)
        tree.search = search
        tree.search_cols = [columns.index(c) for c in search_by]
        tree.exact = exact # True: the whole value must match (for numbers)
        tree.all_rows = [] # all rows loaded from the database
        tree.row_values = {} # original text of every visible row
        search.trace_add("write", lambda *args: self.show_rows(tree)) # filter while typing
        return tree

    def fill(self, tree, data): #clearing any old rows out of a table and populating it fresh with new database query results
        tree.all_rows = [tuple("" if x is None else str(x) for x in row) for row in data]
        self.show_rows(tree)

    def show_rows(self, tree): # display only the rows that contain the search text
        word = tree.search.get().strip().lower()
        tree.delete(*tree.get_children())
        matches = []
        for row in tree.all_rows:
            value = " ".join(row[i] for i in tree.search_cols).lower()
            if tree.exact: found = not word or value == word
            else: found = " " + word in " " + value # start of the first name, last name or full name
            if found: matches.append(row)
        tree.row_values = {}
        for index, row in enumerate(matches):
            item = tree.insert("", "end", values=row,
                               tags=("even" if index % 2 == 0 else "odd",))
            tree.row_values[item] = row

    def title(self, page, title, subtitle): # consistent section heading and gray subtitle at the top of any tab page.
        ttk.Label(page, text=title, font=("Segoe UI", 16, "bold"),
                  foreground=NAVY).pack(anchor="w", padx=16, pady=(15, 3))
        ttk.Label(page, text=subtitle, foreground=MUTED).pack(
            anchor="w", padx=16, pady=(0, 9))

    def buttons(self, page, items): #creating a horizontal toolbar of action buttons across the top of a tab page
        bar = ttk.Frame(page, padding=(14, 7))
        bar.pack(fill="x")
        for label, fn in items:
            ttk.Button(bar, text=label, command=fn).pack(side="left", padx=(0, 8), pady=2)

    def dialog(self, title, fields, save, geometry="600x650"): # reusable popup form for adding/editing records
        win = tk.Toplevel(self.root)
        win.title(f"EyeCare  |  {title}")
        win.geometry(geometry)
        win.configure(bg=BG)
        win.transient(self.root)
        win.grab_set()
        outer = ttk.Frame(win, padding=20)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text=title, font=("Segoe UI", 16, "bold"),
                  foreground=NAVY).pack(anchor="w", pady=(0, 12))
        foot=ttk.Frame(outer); foot.pack(side="bottom",fill="x",pady=(10,0)) # packed first so it stays at the bottom
        canvas=tk.Canvas(outer,highlightthickness=0,bg=BG); sb=ttk.Scrollbar(outer,orient="vertical",command=canvas.yview)
        form=ttk.Frame(canvas); form.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0),window=form,anchor="nw"); canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left",fill="both",expand=True); sb.pack(side="right",fill="y")
        widgets={}
        for i, spec in enumerate(fields):
            label, kind, *opts=spec
            ttk.Label(form,text=label).grid(row=i,column=0,sticky="w",padx=(0,10),pady=7)
            if kind=="combo":
                w=ttk.Combobox(form,values=opts[0],state="readonly",width=36)
            elif kind=="text":
                w=tk.Text(form,width=38,height=3)
            elif kind=="checks":
                w=CheckGroup(form,opts[0])
            else:
                w=ttk.Entry(form,width=39)
            w.grid(row=i,column=1,sticky="ew",pady=7); widgets[label]=w
        form.columnconfigure(1,weight=1)
        def submit():
            vals={k:(w.get("1.0","end").strip() if isinstance(w,tk.Text) else w.get().strip()) for k,w in widgets.items()}
            try:
                if save(vals): win.destroy()
            except Exception as e:
                messagebox.showerror("Could not save",str(e),parent=win)
        ttk.Button(foot,text="Save",command=submit).pack(side="right",padx=4)
        ttk.Button(foot,text="Cancel",command=win.destroy).pack(side="right")
        return widgets

    def selected(self, tree): # the selected row, or None with a warning
        sel = tree.selection()
        if not sel: messagebox.showwarning("Select","Select a row first."); return None
        return tree.row_values[sel[0]]

    def transaction(self, statements): # run several (sql, params) together: all succeed or none
        cur = self.db.cursor()
        try:
            self.db.start_transaction()
            for sql, params in statements:
                cur.execute(sql, params)
            self.db.commit()
        except Exception: self.db.rollback(); raise
        finally: cur.close()

    def confirm_delete(self, what):
        return messagebox.askyesno("Confirm delete", f"Delete {what} permanently from the database?", icon="warning")

    def set_values(self, widgets, values): # pre-fill an edit form with the current data
        for label, value in values.items():
            w = widgets[label]
            value = "" if value is None else str(value)
            if isinstance(w, tk.Text): w.insert("1.0", value)
            elif isinstance(w, ttk.Combobox): w.set(value)
            elif isinstance(w, CheckGroup):
                for name, var in w.vars.items(): var.set(name in value.split(","))
            else: w.insert(0, value)

    def require(self, v, optional=()):
        for label, value in v.items():
            if not value and "optional" not in label and label not in optional:
                raise ValueError(f"{label} is required.")

    def check_ssn(self, ssn): # the national ID must be exactly 14 digits
        if len(ssn)!=14 or not ssn.isdigit(): raise ValueError("National ID must contain 14 digits.")
        return ssn

    def pick(self, options, ssn): # the drop-down item that belongs to this SSN
        return next((o for o in options if o.split(" | ")[0] == ssn), "")

    def opts(self, sql): ## run a SELECT query and return its rows, 
        return self.rows(sql)

# These functions fetch data from the database and format it as text for the drop-down lists.
    def patients(self):
        return [f"{r[0]} | {r[1]} {r[2]} | {r[3]}" for r in self.opts(
            "SELECT pt.SSN,p.F_name,p.L_name,pt.Patient_number FROM Patient pt JOIN Person p ON p.SSN=pt.SSN ORDER BY p.F_name")]
    def doctors(self):
        return [f"{r[0]} | Dr. {r[1]} {r[2]}" for r in self.opts(
            "SELECT d.SSN,p.F_name,p.L_name FROM Doctor d JOIN Person p ON p.SSN=d.SSN")]
    def nurses(self):
        return [f"{r[0]} | {r[1]} {r[2]}" for r in self.opts(
            "SELECT n.SSN,p.F_name,p.L_name FROM Nurse n JOIN Person p ON p.SSN=n.SSN")]
    def receptionists(self):
        return [f"{r[0]} | {r[1]} {r[2]}" for r in self.opts(
            "SELECT r.SSN,p.F_name,p.L_name FROM Receptionist r JOIN Person p ON p.SSN=r.SSN")]

# draw the dashboard tab: summary cards and today's appointments table (data is filled by refresh_dash)
    def build_dashboard(self):
        p=self.pages["dash"]; self.title(p,"Dashboard","Live totals from MySQL.")
        cards=ttk.Frame(p,padding=12); cards.pack(fill="x"); self.stats={}
        for key,label in [("patients","Patients"),("appointments","Appointments"),("exams","Eye exams"),("invoices","Invoices"),("paid","Paid amount")]:
            box = ttk.LabelFrame(cards, text=label, padding=(15, 18))
            box.pack(side="left", expand=True, fill="x", padx=6, pady=4)
            self.stats[key] = ttk.Label(box, text="—",
                                        font=("Segoe UI", 22, "bold"),
                                        foreground=BLUE, background=WHITE)
            self.stats[key].pack()
        ttk.Label(p, text="Today's appointments", font=("Segoe UI", 12, "bold"),
                  foreground=NAVY).pack(anchor="w", padx=16, pady=(12, 2))
        self.today=self.table(p,("ID","Patient","Doctor","Date_time","Status"),8,
            "patient name",("Patient",))
# (data is filled by refresh_dash)
    def refresh_dash(self):
        queries={"patients":"SELECT COUNT(*) FROM Patient","appointments":"SELECT COUNT(*) FROM Appointment",
                 "exams":"SELECT COUNT(*) FROM Eye_Exam","invoices":"SELECT COUNT(*) FROM Invoice",
                 "paid":"SELECT COALESCE(SUM(Amount),0) FROM Payment"}
        for k,q in queries.items():
            v=self.rows(q)[0][0]; self.stats[k].config(text=f"{v:,.2f}" if k=="paid" else str(v))
        self.fill(self.today,self.rows("""SELECT a.Appointment_ID,CONCAT(p.F_name,' ',p.L_name),
            CONCAT(d.F_name,' ',d.L_name),a.Date_time,a.Status FROM Appointment a
            JOIN Person p ON p.SSN=a.Patient_SSN JOIN Person d ON d.SSN=a.Doctor_SSN
            WHERE DATE(a.Date_time)=CURDATE() ORDER BY a.Date_time"""))
  # draw the patients tab: buttons and table
    def build_patients(self):
        p=self.pages["patients"]; self.title(p,"Patient Management","Register, search, view and edit patient records.")
        self.buttons(p,[("+ Register patient",self.add_patient),("Edit selected",self.edit_patient),("Delete selected",self.delete_patient),("Refresh",self.refresh_patients)])
        self.ptree=self.table(p,("SSN","Patient_number","First_name","Last_name","Gender","Birth_date","Phone","Email"),12,
            "patient name",("First_name","Last_name"))
# load patients from the database into the table
    def refresh_patients(self):
        self.fill(self.ptree,self.rows("""SELECT p.SSN,pt.Patient_number,p.F_name,p.L_name,p.Gender,p.Birth_date,
            (SELECT GROUP_CONCAT(Phone) FROM Person_Phone WHERE SSN=p.SSN),p.Email
            FROM Patient pt JOIN Person p ON p.SSN=pt.SSN ORDER BY p.F_name"""))
# open the registration form, validate, and save in one transaction
    def add_patient(self):
        fields=[("National ID (14 digits)","entry"),("Patient number","entry"),("First name","entry"),("Last name","entry"),
                ("Gender","combo",["Female","Male"]),("Birth date YYYY-MM-DD","entry"),("Phone optional","entry"),
                ("Email optional","entry"),("Address optional","entry")]
        def save(v):
            ssn=v["National ID (14 digits)"]
            if len(ssn)!=14 or not ssn.isdigit(): raise ValueError("National ID must contain 14 digits.")
            datetime.strptime(v["Birth date YYYY-MM-DD"],"%Y-%m-%d")
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("INSERT INTO Person(SSN,F_name,L_name,Gender,Birth_date,Address,Email) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                    (ssn,v["First name"],v["Last name"],v["Gender"],v["Birth date YYYY-MM-DD"],v["Address optional"] or None,v["Email optional"] or None))
                cur.execute("INSERT INTO Patient(SSN,Patient_number,Registration_date) VALUES(%s,%s,CURDATE())",(ssn,v["Patient number"]))
                if v["Phone optional"]: cur.execute("INSERT INTO Person_Phone VALUES(%s,%s)",(ssn,v["Phone optional"]))
                self.db.commit()
            except Exception: self.db.rollback(); raise
            finally: cur.close()
            self.refresh_all(); messagebox.showinfo("Saved","Patient registered."); return True
        self.dialog("Register Patient",fields,save)
 # open a pre-filled form to edit the selected patient
    def edit_patient(self):
        r=self.selected(self.ptree)
        if not r: return
        ssn=r[0]
        fields=[("National ID (14 digits)","entry"),("Patient number","entry"),("First name","entry"),("Last name","entry"),("Gender","combo",["Female","Male"]),
                ("Birth date YYYY-MM-DD","entry"),("Phones optional (comma separated)","entry"),("Email optional","entry"),("Address optional","entry")]
        w=self.dialog("Edit Patient",fields,lambda v:self.save_patient(ssn,v),"680x560")
        address=self.rows("SELECT Address FROM Person WHERE SSN=%s",(ssn,))[0][0]
        self.set_values(w,dict(zip([f[0] for f in fields],[ssn,r[1],r[2],r[3],r[4],r[5],r[6],r[7],address])))
    def save_patient(self,ssn,v):# validate the input and update the patient's personal data
        self.require(v)
        new_ssn=self.check_ssn(v["National ID (14 digits)"])
        datetime.strptime(v["Birth date YYYY-MM-DD"],"%Y-%m-%d")
        phones={x.strip() for x in v["Phones optional (comma separated)"].split(",") if x.strip()}
        self.transaction([
            # change the ID first; ON UPDATE CASCADE updates all related tables
            ("UPDATE Person SET SSN=%s WHERE SSN=%s",(new_ssn,ssn)),
            ("UPDATE Person SET F_name=%s,L_name=%s,Gender=%s,Birth_date=%s,Email=%s,Address=%s WHERE SSN=%s",
             (v["First name"],v["Last name"],v["Gender"],v["Birth date YYYY-MM-DD"],v["Email optional"] or None,v["Address optional"] or None,new_ssn)),
            ("UPDATE Patient SET Patient_number=%s WHERE SSN=%s",(v["Patient number"],new_ssn)),
            ("DELETE FROM Person_Phone WHERE SSN=%s",(new_ssn,))]
            +[("INSERT INTO Person_Phone VALUES(%s,%s)",(new_ssn,x)) for x in phones])
        self.refresh_all(); return True
    def delete_patient(self): # delete the patient and every record that belongs to them
        r=self.selected(self.ptree)
        if not r: return
        ssn=r[0]
        if not self.confirm_delete(f"patient {r[2]} {r[3]} with ALL appointments, exams, prescriptions, surgeries and invoices"): return
        exams="SELECT Exam_ID FROM Eye_Exam WHERE Patient_SSN=%s"
        invoices="""SELECT Invoice_ID FROM Invoice WHERE Appointment_ID IN (SELECT Appointment_ID FROM Appointment WHERE Patient_SSN=%s)
            OR Surgery_ID IN (SELECT Surgery_ID FROM Surgery WHERE Patient_SSN=%s)"""
        # children first, because of the foreign keys
        steps=[(f"DELETE FROM Payment WHERE Invoice_ID IN ({invoices})",(ssn,ssn)),
               ("""DELETE FROM Invoice WHERE Appointment_ID IN (SELECT Appointment_ID FROM Appointment WHERE Patient_SSN=%s)
                   OR Surgery_ID IN (SELECT Surgery_ID FROM Surgery WHERE Patient_SSN=%s)""",(ssn,ssn)),
               ("DELETE FROM Prescription WHERE Patient_SSN=%s",(ssn,)),
               (f"DELETE FROM Glasses_Prescription WHERE Exam_ID IN ({exams})",(ssn,)),
               (f"DELETE FROM Eye_Test WHERE Exam_ID IN ({exams})",(ssn,))]
        for table in ("Eye_Exam","Appointment","Surgery","Reserves","Treats","Admission","Medical_History"):
            steps.append((f"DELETE FROM {table} WHERE Patient_SSN=%s",(ssn,)))
        steps.append(("DELETE FROM Patient WHERE SSN=%s",(ssn,)))
        # keep the person if they are also a staff member
        steps.append(("DELETE FROM Person WHERE SSN=%s AND SSN NOT IN (SELECT SSN FROM Staff)",(ssn,)))
        self.transaction(steps); self.refresh_all()
 # draw the appointments tab: action buttons and table
    def build_appointments(self):
        p=self.pages["appointments"]; self.title(p,"Appointments & Reservations","The database checks doctor working hours and room conflicts.")
        self.buttons(p,[("+ Book appointment",self.add_appointment),("Cancel selected",self.cancel_appointment),("Mark completed",self.complete_appointment),("Edit selected",self.edit_appointment),("Delete selected",self.delete_appointment),("Refresh",self.refresh_appointments)])
        self.atree=self.table(p,("ID","Patient","Doctor","Room","Date_time","End_time","Visit_type","Status","Reason"),12,
            "patient name",("Patient",))
# load all appointments with patient and doctor names, newest first
    def refresh_appointments(self):
        self.fill(self.atree,self.rows("""SELECT a.Appointment_ID,CONCAT(p.F_name,' ',p.L_name),CONCAT(d.F_name,' ',d.L_name),
            a.Room_number,a.Date_time,a.End_time,a.Visit_type,a.Status,a.Reason
            FROM Appointment a JOIN Person p ON p.SSN=a.Patient_SSN JOIN Person d ON d.SSN=a.Doctor_SSN ORDER BY a.Date_time DESC"""))
 # book an appointment: reserve the room, then save the appointment in one transaction
    def add_appointment(self):
        pats,docs,recs=self.patients(),self.doctors(),self.receptionists()
        rooms=[r[0] for r in self.rows("SELECT Room_number FROM Room WHERE Room_type='Examination'")]
        if not pats or not docs or not rooms: messagebox.showwarning("Setup needed","Add a patient, doctor and Examination room first."); return
        fields=[("Patient","combo",pats),("Doctor","combo",docs),("Receptionist optional","combo",[""]+recs),
                ("Examination room","combo",rooms),("Start YYYY-MM-DD HH:MM:SS","entry"),("End YYYY-MM-DD HH:MM:SS","entry"),
                ("Visit type","combo",["New visit","Follow-up"]),("Reason","text")]
        def save(v):
            pat=v["Patient"].split(" | ")[0]; doc=v["Doctor"].split(" | ")[0]
            rec=v["Receptionist optional"].split(" | ")[0] if v["Receptionist optional"] else None
            start=datetime.strptime(v["Start YYYY-MM-DD HH:MM:SS"],"%Y-%m-%d %H:%M:%S")
            end=datetime.strptime(v["End YYYY-MM-DD HH:MM:SS"],"%Y-%m-%d %H:%M:%S")
            if end<=start: raise ValueError("End must be later than start.")
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("INSERT INTO Reserves(Room_number,Start_time,Doctor_SSN,Patient_SSN,End_time,Purpose,Status) VALUES(%s,%s,%s,%s,%s,'Appointment','Active')",
                    (v["Examination room"],start,doc,pat,end))
                cur.execute("""INSERT INTO Appointment(Patient_SSN,Doctor_SSN,Receptionist_SSN,Room_number,Date_time,End_time,Visit_type,Status,Reason)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,'Scheduled',%s)""",(pat,doc,rec,v["Examination room"],start,end,v["Visit type"],v["Reason"] or None))
                self.db.commit()
            except Exception: self.db.rollback(); raise
            finally: cur.close()
            self.refresh_all(); return True
        self.dialog("Book Appointment",fields,save,"700x650")
  # return the selected appointment row, or None with a warning
    def selected_appointment(self):
        return self.selected(self.atree)
    def cancel_appointment(self): # confirm, ask for a reason, then mark the appointment as cancelled
        r=self.selected_appointment()
        if not r:return
        if r[7]!="Scheduled": messagebox.showwarning("Not allowed","Only a Scheduled appointment can be cancelled."); return
        if not messagebox.askyesno("Confirm","Cancel this appointment?"):return
        reason=simpledialog.askstring("Reason","Enter cancellation reason:",parent=self.root)
        if not reason:return
        self.execute("UPDATE Appointment SET Status='Cancelled',Cancel_date=CURDATE(),Cancel_reason=%s WHERE Appointment_ID=%s",(reason,r[0]))
        self.refresh_all()
    def complete_appointment(self):
        r=self.selected_appointment()
        if not r:return
        if r[7]!="Scheduled": messagebox.showwarning("Not allowed","Only a Scheduled appointment can be completed."); return
        if not r[3]: messagebox.showerror("Room required","This appointment needs an examination room."); return
        self.execute("UPDATE Appointment SET Status='Completed' WHERE Appointment_ID=%s",(r[0],))
        self.refresh_all()
    def reservation_delete(self,aid): # the room reservation that was made for this appointment
        return ("""DELETE rv FROM Reserves rv JOIN Appointment a ON rv.Room_number=a.Room_number AND rv.Patient_SSN=a.Patient_SSN
            AND rv.Start_time=a.Date_time AND rv.End_time=a.End_time WHERE a.Appointment_ID=%s""",(aid,))
    def edit_appointment(self):
        r=self.selected_appointment()
        if not r:return
        if r[7]!="Scheduled": messagebox.showwarning("Not allowed","Only a Scheduled appointment can be edited."); return
        aid=r[0]
        pat,doc=self.rows("SELECT Patient_SSN,Doctor_SSN FROM Appointment WHERE Appointment_ID=%s",(aid,))[0]
        docs=self.doctors()
        rooms=[x[0] for x in self.rows("SELECT Room_number FROM Room WHERE Room_type='Examination'")]
        fields=[("Doctor","combo",docs),("Examination room","combo",rooms),("Start YYYY-MM-DD HH:MM:SS","entry"),
                ("End YYYY-MM-DD HH:MM:SS","entry"),("Visit type","combo",["New visit","Follow-up"]),("Reason optional","text")]
        def save(v):
            self.require(v)
            start=datetime.strptime(v["Start YYYY-MM-DD HH:MM:SS"],"%Y-%m-%d %H:%M:%S")
            end=datetime.strptime(v["End YYYY-MM-DD HH:MM:SS"],"%Y-%m-%d %H:%M:%S")
            if end<=start: raise ValueError("End must be later than start.")
            newdoc=v["Doctor"].split(" | ")[0]; room=v["Examination room"]
            # the working-hours trigger only runs on INSERT, so check it here
            if not self.rows("""SELECT 1 FROM Doctor_Schedule WHERE Doctor_SSN=%s AND Day=DAYNAME(%s)
                    AND TIME(%s)>=Start_time AND TIME(%s)<=End_time""",(newdoc,start,start,end)):
                raise ValueError("Outside working hours")
            self.transaction([self.reservation_delete(aid),
                ("INSERT INTO Reserves(Room_number,Start_time,Doctor_SSN,Patient_SSN,End_time,Purpose,Status) VALUES(%s,%s,%s,%s,%s,'Appointment','Active')",
                 (room,start,newdoc,pat,end)),
                ("UPDATE Appointment SET Doctor_SSN=%s,Room_number=%s,Date_time=%s,End_time=%s,Visit_type=%s,Reason=%s WHERE Appointment_ID=%s",
                 (newdoc,room,start,end,v["Visit type"],v["Reason optional"] or None,aid))])
            self.refresh_all(); return True
        w=self.dialog("Edit Appointment",fields,save,"700x600")
        self.set_values(w,dict(zip([f[0] for f in fields],[self.pick(docs,doc),r[3],r[4],r[5],r[6],r[8]])))
    def delete_appointment(self):
        r=self.selected_appointment()
        if not r:return
        aid=r[0]
        if not self.confirm_delete(f"appointment #{aid} with its exam, tests and invoice"): return
        exam="SELECT Exam_ID FROM Eye_Exam WHERE Appointment_ID=%s"
        self.transaction([
            ("DELETE FROM Payment WHERE Invoice_ID IN (SELECT Invoice_ID FROM Invoice WHERE Appointment_ID=%s)",(aid,)),
            ("DELETE FROM Invoice WHERE Appointment_ID=%s",(aid,)),
            (f"DELETE FROM Glasses_Prescription WHERE Exam_ID IN ({exam})",(aid,)),
            (f"DELETE FROM Eye_Test WHERE Exam_ID IN ({exam})",(aid,)),
            ("DELETE FROM Eye_Exam WHERE Appointment_ID=%s",(aid,)),
            self.reservation_delete(aid),
            ("DELETE FROM Appointment WHERE Appointment_ID=%s",(aid,))])
        self.refresh_all()

    def build_exams(self):
        p=self.pages["exams"]; self.title(p,"Examinations & Tests","Record eye examination measurements and diagnostic test results.")
        self.buttons(p,[("+ Record eye exam",self.add_exam),("+ Add test result",self.add_test),
            ("Edit exam",self.edit_exam),("Delete exam",self.delete_exam),("Edit test",self.edit_test),("Delete test",self.delete_test),("Refresh",self.refresh_exams)])
        ttk.Label(p,text="Eye examinations",font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12)
        self.etree=self.table(p,("Exam_ID","Appointment_ID","Patient","Nurse","VA_OD","VA_OS","Pressure_OD","Pressure_OS","Notes"),3,
            "patient name",("Patient",))
        ttk.Label(p,text="Test results",font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12)
        self.ttree=self.table(p,("Test_ID","Exam_ID","Patient","Test_type","Test_date","Eye","Room","Result"),3,
            "patient name",("Patient",))

    def refresh_exams(self):
        self.fill(self.etree,self.rows("""SELECT e.Exam_ID,e.Appointment_ID,CONCAT(p.F_name,' ',p.L_name),
            CONCAT(n.F_name,' ',n.L_name),e.VA_OD,e.VA_OS,e.Pressure_OD,e.Pressure_OS,e.Notes
            FROM Eye_Exam e JOIN Person p ON p.SSN=e.Patient_SSN JOIN Person n ON n.SSN=e.Nurse_SSN ORDER BY e.Exam_ID DESC"""))
        self.fill(self.ttree,self.rows("""SELECT t.Test_ID,t.Exam_ID,CONCAT(p.F_name,' ',p.L_name),t.Test_type,t.Test_date,t.Eye,t.Room_number,t.Result
            FROM Eye_Test t JOIN Eye_Exam e ON e.Exam_ID=t.Exam_ID JOIN Person p ON p.SSN=e.Patient_SSN ORDER BY t.Test_ID DESC"""))

    def add_exam(self):
        appts=[str(r[0])+" | "+str(r[1]) for r in self.rows("""SELECT a.Appointment_ID,a.Date_time FROM Appointment a
            WHERE a.Status='Completed' AND NOT EXISTS(SELECT 1 FROM Eye_Exam e WHERE e.Appointment_ID=a.Appointment_ID)""")]
        nurses=self.nurses()
        if not appts or not nurses: messagebox.showwarning("Missing data","Need a completed appointment and a nurse."); return
        fields=[("Completed appointment","combo",appts),("Nurse","combo",nurses),("VA right","entry"),("VA left","entry"),
                ("Pressure right","entry"),("Pressure left","entry"),("Notes","text")]
        def save(v):
            aid=int(v["Completed appointment"].split(" | ")[0])
            pat=self.rows("SELECT Patient_SSN FROM Appointment WHERE Appointment_ID=%s",(aid,))[0][0]
            self.execute("INSERT INTO Eye_Exam(Appointment_ID,Patient_SSN,Nurse_SSN,VA_OD,VA_OS,Pressure_OD,Pressure_OS,Notes) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
                (aid,pat,v["Nurse"].split(" | ")[0],v["VA right"],v["VA left"],float(v["Pressure right"]),float(v["Pressure left"]),v["Notes"] or None))
            self.refresh_all(); return True
        self.dialog("Record Eye Examination",fields,save)

    def edit_exam(self):
        r=self.selected(self.etree)
        if not r:return
        eid=r[0]; nurses=self.nurses()
        nurse=self.rows("SELECT Nurse_SSN FROM Eye_Exam WHERE Exam_ID=%s",(eid,))[0][0]
        fields=[("Nurse","combo",nurses),("VA right","entry"),("VA left","entry"),
                ("Pressure right","entry"),("Pressure left","entry"),("Notes optional","text")]
        def save(v):
            self.require(v)
            self.execute("UPDATE Eye_Exam SET Nurse_SSN=%s,VA_OD=%s,VA_OS=%s,Pressure_OD=%s,Pressure_OS=%s,Notes=%s WHERE Exam_ID=%s",
                (v["Nurse"].split(" | ")[0],v["VA right"],v["VA left"],float(v["Pressure right"]),float(v["Pressure left"]),v["Notes optional"] or None,eid))
            self.refresh_all(); return True
        w=self.dialog("Edit Eye Examination",fields,save)
        self.set_values(w,dict(zip([f[0] for f in fields],[self.pick(nurses,nurse),r[4],r[5],r[6],r[7],r[8]])))

    def delete_exam(self):
        r=self.selected(self.etree)
        if not r or not self.confirm_delete(f"exam #{r[0]} with its tests and glasses prescription"):return
        self.transaction([(f"DELETE FROM {t} WHERE Exam_ID=%s",(r[0],)) for t in ("Glasses_Prescription","Eye_Test","Eye_Exam")])
        self.refresh_all()

    def edit_test(self):
        r=self.selected(self.ttree)
        if not r:return
        tid=r[0]; nurses=self.nurses()
        nurse=self.rows("SELECT Nurse_SSN FROM Eye_Test WHERE Test_ID=%s",(tid,))[0][0]
        fields=[("Nurse","combo",nurses),("Test type","combo",["OCT","Visual field","Fundus photography"]),
                ("Test date YYYY-MM-DD","entry"),("Eye","combo",["Right","Left","Both"]),("Result optional","text")]
        def save(v):
            self.require(v)
            datetime.strptime(v["Test date YYYY-MM-DD"],"%Y-%m-%d")
            if r[6] and v["Test date YYYY-MM-DD"]!=r[4]: raise ValueError("The test room is reserved for the original date, so the date cannot change.")
            self.execute("UPDATE Eye_Test SET Nurse_SSN=%s,Test_type=%s,Test_date=%s,Eye=%s,Result=%s WHERE Test_ID=%s",
                (v["Nurse"].split(" | ")[0],v["Test type"],v["Test date YYYY-MM-DD"],v["Eye"],v["Result optional"] or None,tid))
            self.refresh_all(); return True
        w=self.dialog("Edit Eye Test",fields,save)
        self.set_values(w,dict(zip([f[0] for f in fields],[self.pick(nurses,nurse),r[3],r[4],r[5],r[7]])))

    def delete_test(self):
        r=self.selected(self.ttree)
        if not r or not self.confirm_delete(f"test #{r[0]}"):return
        self.execute("DELETE FROM Eye_Test WHERE Test_ID=%s",(r[0],)); self.refresh_all()

    def add_test(self):
        exams=[str(r[0]) for r in self.rows("SELECT Exam_ID FROM Eye_Exam")]
        nurses=self.nurses(); rooms=[""]+[r[0] for r in self.rows("SELECT Room_number FROM Room WHERE Room_type='Test'")]
        if not exams or not nurses: messagebox.showwarning("Missing data","Create an eye exam and register a nurse first."); return
        fields=[("Exam ID","combo",exams),("Nurse","combo",nurses),("Test room (leave blank unless separately reserved)","combo",rooms),
                ("Test type","combo",["OCT","Visual field","Fundus photography"]),("Test date YYYY-MM-DD","entry"),
                ("Eye","combo",["Right","Left","Both"]),("Result / findings","text")]
        def save(v):
            datetime.strptime(v["Test date YYYY-MM-DD"],"%Y-%m-%d")
            self.execute("INSERT INTO Eye_Test(Exam_ID,Nurse_SSN,Room_number,Test_type,Test_date,Eye,Result) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                (int(v["Exam ID"]),v["Nurse"].split(" | ")[0],v["Test room (leave blank unless separately reserved)"] or None,v["Test type"],v["Test date YYYY-MM-DD"],v["Eye"],v["Result / findings"] or None))
            self.refresh_all(); return True
        self.dialog("Add Eye Test Result",fields,save)

    def build_prescriptions(self):
        p=self.pages["prescriptions"]; self.title(p,"Prescriptions","Create medication prescriptions and glasses prescriptions.")
        self.buttons(p,[("+ New prescription",self.add_prescription),("+ Add medication",self.add_medicine),
                        ("+ Glasses prescription",self.add_glasses),("Refresh",self.refresh_prescriptions)])
        sub=ttk.Notebook(p); sub.pack(fill="both",expand=True,padx=8)
        def tab(title, actions):
            page=ttk.Frame(sub); sub.add(page,text=title); self.buttons(page,actions); return page
        page=tab("Prescriptions",[("Edit selected",self.edit_prescription),("Delete selected",self.delete_prescription)])
        self.prtree=self.table(page,("Prescription_ID","Patient","Doctor","Exam_ID","Issue_date","Medicine_count"),8,
            "patient name",("Patient",))
        page=tab("Medications",[("Edit selected",self.edit_medicine),("Delete selected",self.delete_medicine)])
        self.mtree=self.table(page,("Prescription_ID","Medication_ID","Name","Form","Strength","Dosage","Per_day","Start_date","End_date"),8,
            "medication name",("Name",))
        page=tab("Glasses",[("Edit selected",self.edit_glasses),("Delete selected",self.delete_glasses)])
        self.gtree=self.table(page,("Glasses_ID","Exam_ID","Issue_date","Sphere_right","Sphere_left","Cylinder_right","Cylinder_left",
            "Axis_right","Axis_left","Near_addition","Pupillary_distance"),8,"exam ID",("Exam_ID",),exact=True)

    def refresh_prescriptions(self):
        self.fill(self.prtree,self.rows("""SELECT pr.Prescription_ID,CONCAT(p.F_name,' ',p.L_name),CONCAT(d.F_name,' ',d.L_name),
            pr.Exam_ID,pr.Issue_date,(SELECT COUNT(*) FROM Prescription_Medication pm WHERE pm.Prescription_ID=pr.Prescription_ID)
            FROM Prescription pr JOIN Person p ON p.SSN=pr.Patient_SSN JOIN Person d ON d.SSN=pr.Doctor_SSN ORDER BY pr.Prescription_ID DESC"""))
        self.fill(self.mtree,self.rows("""SELECT pm.Prescription_ID,pm.Medication_ID,m.Name,m.Form,m.Strength,pm.Dosage,
            pm.Frequency_per_day,pm.Start_date,pm.End_date FROM Prescription_Medication pm
            JOIN Medication m ON m.Medication_ID=pm.Medication_ID ORDER BY pm.Prescription_ID DESC"""))
        self.fill(self.gtree,self.rows("""SELECT Glasses_ID,Exam_ID,Issue_date,Sphere_right,Sphere_left,Cylinder_right,Cylinder_left,
            Axis_right,Axis_left,Near_addition,Pupillary_distance FROM Glasses_Prescription ORDER BY Glasses_ID DESC"""))

    def edit_prescription(self):
        r=self.selected(self.prtree)
        if not r:return
        pid=r[0]; docs=self.doctors()
        doc,pat=self.rows("SELECT Doctor_SSN,Patient_SSN FROM Prescription WHERE Prescription_ID=%s",(pid,))[0]
        exams=[""]+[str(x[0]) for x in self.rows("SELECT Exam_ID FROM Eye_Exam WHERE Patient_SSN=%s",(pat,))]
        fields=[("Doctor","combo",docs),("Exam ID optional","combo",exams),("Issue date YYYY-MM-DD","entry")]
        def save(v):
            self.require(v)
            datetime.strptime(v["Issue date YYYY-MM-DD"],"%Y-%m-%d")
            self.execute("UPDATE Prescription SET Doctor_SSN=%s,Exam_ID=%s,Issue_date=%s WHERE Prescription_ID=%s",
                (v["Doctor"].split(" | ")[0],v["Exam ID optional"] or None,v["Issue date YYYY-MM-DD"],pid))
            self.refresh_all(); return True
        w=self.dialog("Edit Prescription",fields,save,"620x400")
        self.set_values(w,dict(zip([f[0] for f in fields],[self.pick(docs,doc),r[3],r[4]])))

    def delete_prescription(self):
        r=self.selected(self.prtree)
        if not r or not self.confirm_delete(f"prescription #{r[0]} and its medications"):return
        self.execute("DELETE FROM Prescription WHERE Prescription_ID=%s",(r[0],)); self.refresh_all()

    def edit_medicine(self):
        r=self.selected(self.mtree)
        if not r:return
        fields=[("Dosage","entry"),("Frequency per day","entry"),("Start date YYYY-MM-DD","entry"),("End date YYYY-MM-DD","entry")]
        def save(v):
            self.require(v)
            start=datetime.strptime(v["Start date YYYY-MM-DD"],"%Y-%m-%d").date()
            end=datetime.strptime(v["End date YYYY-MM-DD"],"%Y-%m-%d").date()
            if end<start: raise ValueError("End date cannot be before start date.")
            self.execute("UPDATE Prescription_Medication SET Dosage=%s,Frequency_per_day=%s,Start_date=%s,End_date=%s WHERE Prescription_ID=%s AND Medication_ID=%s",
                (v["Dosage"],int(v["Frequency per day"]),start,end,r[0],r[1]))
            self.refresh_all(); return True
        w=self.dialog(f"Edit {r[2]}",fields,save,"620x420")
        self.set_values(w,dict(zip([f[0] for f in fields],r[5:9])))

    def delete_medicine(self):
        r=self.selected(self.mtree)
        if not r or not self.confirm_delete(f"{r[2]} from prescription #{r[0]}"):return
        self.execute("DELETE FROM Prescription_Medication WHERE Prescription_ID=%s AND Medication_ID=%s",(r[0],r[1])); self.refresh_all()

    def edit_glasses(self):
        r=self.selected(self.gtree)
        if not r:return
        labels=["Sphere right","Sphere left","Cylinder right","Cylinder left","Axis right","Axis left","Near addition","Pupillary distance"]
        fields=[("Issue date YYYY-MM-DD","entry")]+[(x,"entry") for x in labels]
        def save(v):
            self.require(v)
            datetime.strptime(v["Issue date YYYY-MM-DD"],"%Y-%m-%d")
            nums=[float(v[x]) for x in labels]
            if not(0<=nums[4]<=180 and 0<=nums[5]<=180):raise ValueError("Axis must be between 0 and 180.")
            self.execute("""UPDATE Glasses_Prescription SET Issue_date=%s,Sphere_right=%s,Sphere_left=%s,Cylinder_right=%s,Cylinder_left=%s,
                Axis_right=%s,Axis_left=%s,Near_addition=%s,Pupillary_distance=%s WHERE Glasses_ID=%s""",(v["Issue date YYYY-MM-DD"],*nums,r[0]))
            self.refresh_all(); return True
        w=self.dialog("Edit Glasses Prescription",fields,save)
        self.set_values(w,dict(zip([f[0] for f in fields],r[2:])))

    def delete_glasses(self):
        r=self.selected(self.gtree)
        if not r or not self.confirm_delete(f"glasses prescription #{r[0]}"):return
        self.execute("DELETE FROM Glasses_Prescription WHERE Glasses_ID=%s",(r[0],)); self.refresh_all()

    def add_prescription(self):
        pats,docs=self.patients(),self.doctors()
        exams=[""]+[str(r[0]) for r in self.rows("SELECT Exam_ID FROM Eye_Exam")]
        if not pats or not docs: messagebox.showwarning("Missing data","Need a patient and doctor first."); return
        fields=[("Patient","combo",pats),("Doctor","combo",docs),("Exam ID optional","combo",exams),("Issue date YYYY-MM-DD","entry")]
        def save(v):
            datetime.strptime(v["Issue date YYYY-MM-DD"],"%Y-%m-%d")
            self.execute("INSERT INTO Prescription(Doctor_SSN,Patient_SSN,Exam_ID,Issue_date) VALUES(%s,%s,%s,%s)",
                (v["Doctor"].split(" | ")[0],v["Patient"].split(" | ")[0],int(v["Exam ID optional"]) if v["Exam ID optional"] else None,v["Issue date YYYY-MM-DD"]))
            self.refresh_all(); return True
        self.dialog("New Prescription",fields,save,"620x440")

    def add_medicine(self):
        prs=[str(r[0]) for r in self.rows("SELECT Prescription_ID FROM Prescription")]
        if not prs: messagebox.showwarning("Missing data","Create a prescription first."); return
        fields=[("Prescription ID","combo",prs),("Medication name","entry"),("Form","entry"),("Strength","entry"),
                ("Dosage","entry"),("Frequency per day","entry"),("Start date YYYY-MM-DD","entry"),("End date YYYY-MM-DD","entry")]
        def save(v):
            start=datetime.strptime(v["Start date YYYY-MM-DD"],"%Y-%m-%d").date()
            end=datetime.strptime(v["End date YYYY-MM-DD"],"%Y-%m-%d").date()
            if end<start: raise ValueError("End date cannot be before start date.")
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("SELECT Medication_ID FROM Medication WHERE Name=%s AND Form=%s AND Strength=%s",(v["Medication name"],v["Form"],v["Strength"]))
                found=cur.fetchone()
                if found: mid=found[0]
                else:
                    cur.execute("INSERT INTO Medication(Name,Form,Strength) VALUES(%s,%s,%s)",(v["Medication name"],v["Form"],v["Strength"]))
                    mid=cur.lastrowid
                cur.execute("INSERT INTO Prescription_Medication VALUES(%s,%s,%s,%s,%s,%s)",
                    (int(v["Prescription ID"]),mid,v["Dosage"],int(v["Frequency per day"]),start,end))
                self.db.commit()
            except Exception:self.db.rollback();raise
            finally:cur.close()
            self.refresh_all();return True
        self.dialog("Add Medication to Prescription",fields,save)

    def add_glasses(self):
        exams=[str(r[0]) for r in self.rows("SELECT Exam_ID FROM Eye_Exam")]
        if not exams: messagebox.showwarning("Missing data","Record an eye exam first.");return
        labels=["Sphere right","Sphere left","Cylinder right","Cylinder left","Axis right","Axis left","Near addition","Pupillary distance"]
        fields=[("Exam ID","combo",exams),("Issue date YYYY-MM-DD","entry")]+[(x,"entry") for x in labels]
        def save(v):
            datetime.strptime(v["Issue date YYYY-MM-DD"],"%Y-%m-%d")
            nums=[float(v[x]) for x in labels]
            if not(0<=nums[4]<=180 and 0<=nums[5]<=180):raise ValueError("Axis must be between 0 and 180.")
            self.execute("""INSERT INTO Glasses_Prescription(Exam_ID,Issue_date,Sphere_right,Sphere_left,Cylinder_right,Cylinder_left,
                Axis_right,Axis_left,Near_addition,Pupillary_distance) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (int(v["Exam ID"]),v["Issue date YYYY-MM-DD"],*nums))
            self.refresh_all();return True
        self.dialog("Glasses Prescription",fields,save)

    def build_billing(self):
        p=self.pages["billing"]; self.title(p,"Billing & Payments","Create invoices, record full payments and process refunds.")
        self.buttons(p,[("+ Create invoice",self.add_invoice),("+ Record payment",self.add_payment),
                        ("Refund payment",self.refund),("Edit invoice",self.edit_invoice),("Delete invoice",self.delete_invoice),("Refresh",self.refresh_billing)])
        self.itree=self.table(p,("Invoice_ID","Patient","Service","Invoice_date","Total","Status","Method","Paid_amount"),12,
            "patient name",("Patient",))

    def refresh_billing(self):
        self.fill(self.itree,self.rows("""SELECT i.Invoice_ID,
            CASE WHEN i.Appointment_ID IS NOT NULL THEN (SELECT CONCAT(p.F_name,' ',p.L_name) FROM Appointment a JOIN Person p ON p.SSN=a.Patient_SSN WHERE a.Appointment_ID=i.Appointment_ID)
            ELSE (SELECT CONCAT(p.F_name,' ',p.L_name) FROM Surgery s JOIN Person p ON p.SSN=s.Patient_SSN WHERE s.Surgery_ID=i.Surgery_ID) END,
            IF(i.Appointment_ID IS NOT NULL,CONCAT('Appointment #',i.Appointment_ID),CONCAT('Surgery #',i.Surgery_ID)),
            i.Invoice_date,i.Total,i.Status,p.Method,p.Amount FROM Invoice i LEFT JOIN Payment p ON p.Invoice_ID=i.Invoice_ID ORDER BY i.Invoice_ID DESC"""))

    def add_invoice(self):
        recs=self.receptionists()
        appts=[""]+[str(r[0]) for r in self.rows("SELECT Appointment_ID FROM Appointment")]
        surgs=[""]+[str(r[0]) for r in self.rows("SELECT Surgery_ID FROM Surgery")]
        if not recs:messagebox.showwarning("Missing data","A receptionist record is required.");return
        fields=[("Receptionist","combo",recs),("Appointment ID optional","combo",appts),("Surgery ID optional","combo",surgs),
                ("Invoice date YYYY-MM-DD","entry"),("Total amount","entry")]
        def save(v):
            datetime.strptime(v["Invoice date YYYY-MM-DD"],"%Y-%m-%d")
            a,s=v["Appointment ID optional"],v["Surgery ID optional"]
            if bool(a)==bool(s):raise ValueError("Choose exactly one appointment or surgery.")
            total=float(v["Total amount"])
            if total<0:raise ValueError("Total cannot be negative.")
            self.execute("INSERT INTO Invoice(Receptionist_SSN,Appointment_ID,Surgery_ID,Invoice_date,Total,Status) VALUES(%s,%s,%s,%s,%s,'Unpaid')",
                (v["Receptionist"].split(" | ")[0],int(a) if a else None,int(s) if s else None,v["Invoice date YYYY-MM-DD"],total))
            self.refresh_all();return True
        self.dialog("Create Invoice",fields,save,"650x500")

    def add_payment(self):
        inv=[f"{r[0]} | total {r[1]}" for r in self.rows("SELECT Invoice_ID,Total FROM Invoice WHERE Status='Unpaid'")]
        if not inv:messagebox.showinfo("No unpaid invoices","No unpaid invoices found.");return
        fields=[("Invoice","combo",inv),("Payment date YYYY-MM-DD","entry"),("Amount","entry"),("Method","combo",["Cash","Card","Bank transfer","Other"])]
        def save(v):
            datetime.strptime(v["Payment date YYYY-MM-DD"],"%Y-%m-%d")
            iid=int(v["Invoice"].split(" | ")[0]); amount=float(v["Amount"])
            total=float(self.rows("SELECT Total FROM Invoice WHERE Invoice_ID=%s",(iid,))[0][0])
            if amount!=total:raise ValueError(f"Current database schema allows one full payment per invoice. Enter {total:.2f}.")
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("INSERT INTO Payment(Invoice_ID,Payment_date,Amount,Method) VALUES(%s,%s,%s,%s)",(iid,v["Payment date YYYY-MM-DD"],amount,v["Method"]))
                cur.execute("UPDATE Invoice SET Status='Paid' WHERE Invoice_ID=%s",(iid,))
                self.db.commit()
            except Exception:self.db.rollback();raise
            finally:cur.close()
            self.refresh_all();return True
        self.dialog("Record Payment",fields,save,"620x450")

    def refund(self):
        inv=[f"{r[0]} | paid {r[1]}" for r in self.rows("SELECT p.Invoice_ID,p.Amount FROM Payment p JOIN Invoice i ON i.Invoice_ID=p.Invoice_ID WHERE i.Status='Paid' AND p.Refund_date IS NULL")]
        if not inv:messagebox.showinfo("No refunds","No eligible payments to refund.");return
        fields=[("Invoice / payment","combo",inv),("Refund date YYYY-MM-DD","entry"),("Refund amount","entry")]
        def save(v):
            datetime.strptime(v["Refund date YYYY-MM-DD"],"%Y-%m-%d")
            iid=int(v["Invoice / payment"].split(" | ")[0]); amount=float(v["Refund amount"])
            paid=float(self.rows("SELECT Amount FROM Payment WHERE Invoice_ID=%s",(iid,))[0][0])
            if amount != paid:raise ValueError("This version records full refunds only. Enter the full paid amount.")
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("UPDATE Payment SET Refund_date=%s,Refund_amount=%s WHERE Invoice_ID=%s",(v["Refund date YYYY-MM-DD"],amount,iid))
                cur.execute("UPDATE Invoice SET Status='Refunded' WHERE Invoice_ID=%s",(iid,))
                self.db.commit()
            except Exception:self.db.rollback();raise
            finally:cur.close()
            self.refresh_all();return True
        self.dialog("Refund Payment",fields,save,"620x420")

    def edit_invoice(self):
        r=self.selected(self.itree)
        if not r:return
        if r[5]!="Unpaid": messagebox.showwarning("Not allowed","Only an Unpaid invoice can be edited."); return
        iid=r[0]; recs=self.receptionists()
        rec=self.rows("SELECT Receptionist_SSN FROM Invoice WHERE Invoice_ID=%s",(iid,))[0][0]
        fields=[("Receptionist","combo",recs),("Invoice date YYYY-MM-DD","entry"),("Total amount","entry")]
        def save(v):
            self.require(v)
            datetime.strptime(v["Invoice date YYYY-MM-DD"],"%Y-%m-%d")
            total=float(v["Total amount"])
            if total<0:raise ValueError("Total cannot be negative.")
            self.execute("UPDATE Invoice SET Receptionist_SSN=%s,Invoice_date=%s,Total=%s WHERE Invoice_ID=%s",
                (v["Receptionist"].split(" | ")[0],v["Invoice date YYYY-MM-DD"],total,iid))
            self.refresh_all(); return True
        w=self.dialog("Edit Invoice",fields,save,"650x400")
        self.set_values(w,dict(zip([f[0] for f in fields],[self.pick(recs,rec),r[3],r[4]])))

    def delete_invoice(self):
        r=self.selected(self.itree)
        if not r or not self.confirm_delete(f"invoice #{r[0]} and its payment"):return
        self.transaction([(f"DELETE FROM {t} WHERE Invoice_ID=%s",(r[0],)) for t in ("Payment","Invoice")])
        self.refresh_all()

    def build_staff(self):
        p=self.pages["staff"];self.title(p,"Doctors & Staff","Add and search doctors, nurses and receptionists.")
        self.buttons(p,[("+ Add doctor",lambda:self.add_staff("Doctor")),("+ Add nurse",lambda:self.add_staff("Nurse")),
                        ("+ Add receptionist",lambda:self.add_staff("Receptionist")),("+ Doctor working hours",self.add_hours),
                        ("Delete hours",self.delete_hours),("Edit selected",self.edit_staff),("Delete selected",self.delete_staff),
                        ("Refresh",self.refresh_staff)])
        self.stree=self.table(p,("Role","SSN","Name","Phone","License_or_desk","Specialty_or_qualification","Schedule_or_shifts"),12,
            "staff name",("Name",))

    def refresh_staff(self):
        self.fill(self.stree,self.rows("""SELECT 'Doctor',d.SSN,CONCAT(p.F_name,' ',p.L_name),
            (SELECT GROUP_CONCAT(Phone) FROM Person_Phone WHERE SSN=d.SSN),d.License_number,CONCAT(d.Subspecialty,' (',d.Degree,')'),
            (SELECT GROUP_CONCAT(CONCAT(Day,' ',TIME_FORMAT(Start_time,'%H:%i'),'-',TIME_FORMAT(End_time,'%H:%i'))
                ORDER BY FIELD(Day,'Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'),Start_time SEPARATOR ', ')
                FROM Doctor_Schedule WHERE Doctor_SSN=d.SSN)
            FROM Doctor d JOIN Person p ON p.SSN=d.SSN UNION ALL
            SELECT 'Nurse',n.SSN,CONCAT(p.F_name,' ',p.L_name),
            (SELECT GROUP_CONCAT(Phone) FROM Person_Phone WHERE SSN=n.SSN),n.License_number,n.Qualification,
            (SELECT GROUP_CONCAT(Shift SEPARATOR ', ') FROM Nurse_Shift WHERE Nurse_SSN=n.SSN)
            FROM Nurse n JOIN Person p ON p.SSN=n.SSN UNION ALL
            SELECT 'Receptionist',r.SSN,CONCAT(p.F_name,' ',p.L_name),
            (SELECT GROUP_CONCAT(Phone) FROM Person_Phone WHERE SSN=r.SSN),CAST(r.Desk_number AS CHAR),'',''
            FROM Receptionist r JOIN Person p ON p.SSN=r.SSN"""))

# check that the working hours are valid before saving them
    def check_hours(self, days, start, end):
        if not days: raise ValueError("Choose at least one working day.")
        if datetime.strptime(end,"%H:%M")<=datetime.strptime(start,"%H:%M"):
            raise ValueError("End time must be later than start time.")

# one form for all staff: saves Person, Staff and the role table in one transaction
    def add_staff(self, role):
        fields=[("National ID (14 digits)","entry"),("First name","entry"),("Last name","entry"),
                ("Gender","combo",["Female","Male"]),("Birth date YYYY-MM-DD","entry"),("Phone optional","entry"),
                ("Email optional","entry"),("Address optional","entry"),("Hire date YYYY-MM-DD","entry"),("Salary","entry")]
        if role=="Doctor":
            fields+=[("License number","entry"),("Subspecialty","entry"),("Degree","entry"),("Working days","checks",DAYS),
                     ("Start time HH:MM","entry"),("End time HH:MM","entry")]
        elif role=="Nurse":
            fields+=[("License number","entry"),("Qualification","entry"),("Shifts","checks",["Morning","Evening","Night"])]
        else:
            fields+=[("Desk number","entry")]
        def save(v):
            ssn=v["National ID (14 digits)"]
            if len(ssn)!=14 or not ssn.isdigit(): raise ValueError("National ID must contain 14 digits.")
            for label,value in v.items():
                if not value and not label.endswith("optional"): raise ValueError(f"{label} is required.")
            datetime.strptime(v["Birth date YYYY-MM-DD"],"%Y-%m-%d")
            datetime.strptime(v["Hire date YYYY-MM-DD"],"%Y-%m-%d")
            salary=float(v["Salary"])
            if salary<0: raise ValueError("Salary cannot be negative.")
            if role=="Doctor": self.check_hours(v["Working days"],v["Start time HH:MM"],v["End time HH:MM"])
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                cur.execute("INSERT INTO Person(SSN,F_name,L_name,Gender,Birth_date,Address,Email) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                    (ssn,v["First name"],v["Last name"],v["Gender"],v["Birth date YYYY-MM-DD"],v["Address optional"] or None,v["Email optional"] or None))
                if v["Phone optional"]: cur.execute("INSERT INTO Person_Phone VALUES(%s,%s)",(ssn,v["Phone optional"]))
                cur.execute("INSERT INTO Staff(SSN,Hire_date,Salary) VALUES(%s,%s,%s)",(ssn,v["Hire date YYYY-MM-DD"],salary))
                if role=="Doctor":
                    cur.execute("INSERT INTO Doctor(SSN,License_number,Subspecialty,Degree) VALUES(%s,%s,%s,%s)",
                        (ssn,v["License number"],v["Subspecialty"],v["Degree"]))
                    for day in v["Working days"].split(","):
                        cur.execute("INSERT INTO Doctor_Schedule VALUES(%s,%s,%s,%s)",(ssn,day,v["Start time HH:MM"],v["End time HH:MM"]))
                elif role=="Nurse":
                    cur.execute("INSERT INTO Nurse(SSN,License_number,Qualification) VALUES(%s,%s,%s)",(ssn,v["License number"],v["Qualification"]))
                    for shift in v["Shifts"].split(","):
                        cur.execute("INSERT INTO Nurse_Shift VALUES(%s,%s)",(ssn,shift))
                else:
                    cur.execute("INSERT INTO Receptionist(SSN,Desk_number) VALUES(%s,%s)",(ssn,int(v["Desk number"])))
                self.db.commit()
            except Exception: self.db.rollback(); raise
            finally: cur.close()
            self.refresh_all(); messagebox.showinfo("Saved",f"{role} added."); return True
        self.dialog(f"Add {role}",fields,save,"660x760")

# add more working days/hours to an existing doctor
    def add_hours(self):
        docs=self.doctors()
        if not docs: messagebox.showwarning("Missing data","Add a doctor first."); return
        fields=[("Doctor","combo",docs),("Working days","checks",DAYS),("Start time HH:MM","entry"),("End time HH:MM","entry")]
        def save(v):
            if not v["Doctor"]: raise ValueError("Choose a doctor.")
            self.check_hours(v["Working days"],v["Start time HH:MM"],v["End time HH:MM"])
            doc=v["Doctor"].split(" | ")[0]
            cur=self.db.cursor()
            try:
                self.db.start_transaction()
                for day in v["Working days"].split(","):
                    cur.execute("INSERT INTO Doctor_Schedule VALUES(%s,%s,%s,%s)",(doc,day,v["Start time HH:MM"],v["End time HH:MM"]))
                self.db.commit()
            except Exception: self.db.rollback(); raise
            finally: cur.close()
            self.refresh_all(); return True
        self.dialog("Doctor Working Hours",fields,save,"660x480")

    def edit_staff(self):
        r=self.selected(self.stree)
        if not r:return
        role,ssn=r[0],r[1]
        fields=[("National ID (14 digits)","entry"),("First name","entry"),("Last name","entry"),("Gender","combo",["Female","Male"]),("Birth date YYYY-MM-DD","entry"),
                ("Phones optional (comma separated)","entry"),("Email optional","entry"),("Address optional","entry"),
                ("Hire date YYYY-MM-DD","entry"),("Salary","entry")]
        current=[ssn]+list(self.rows("""SELECT p.F_name,p.L_name,p.Gender,p.Birth_date,
            (SELECT GROUP_CONCAT(Phone) FROM Person_Phone WHERE SSN=p.SSN),p.Email,p.Address,s.Hire_date,s.Salary
            FROM Person p JOIN Staff s ON s.SSN=p.SSN WHERE p.SSN=%s""",(ssn,))[0])
        if role=="Doctor":
            fields+=[("License number","entry"),("Subspecialty","entry"),("Degree","entry")]
            current+=self.rows("SELECT License_number,Subspecialty,Degree FROM Doctor WHERE SSN=%s",(ssn,))[0]
        elif role=="Nurse":
            fields+=[("License number","entry"),("Qualification","entry"),("Shifts","checks",["Morning","Evening","Night"])]
            current+=self.rows("""SELECT License_number,Qualification,
                (SELECT GROUP_CONCAT(Shift) FROM Nurse_Shift WHERE Nurse_SSN=n.SSN) FROM Nurse n WHERE SSN=%s""",(ssn,))[0]
        else:
            fields+=[("Desk number","entry")]
            current+=self.rows("SELECT Desk_number FROM Receptionist WHERE SSN=%s",(ssn,))[0]
        def save(v):
            self.require(v)
            new_ssn=self.check_ssn(v["National ID (14 digits)"])
            datetime.strptime(v["Birth date YYYY-MM-DD"],"%Y-%m-%d")
            datetime.strptime(v["Hire date YYYY-MM-DD"],"%Y-%m-%d")
            salary=float(v["Salary"])
            if salary<0: raise ValueError("Salary cannot be negative.")
            phones={x.strip() for x in v["Phones optional (comma separated)"].split(",") if x.strip()}
            # change the ID first; ON UPDATE CASCADE updates all related tables
            steps=[("UPDATE Person SET SSN=%s WHERE SSN=%s",(new_ssn,ssn))]
            steps+=[("UPDATE Person SET F_name=%s,L_name=%s,Gender=%s,Birth_date=%s,Email=%s,Address=%s WHERE SSN=%s",
                    (v["First name"],v["Last name"],v["Gender"],v["Birth date YYYY-MM-DD"],v["Email optional"] or None,v["Address optional"] or None,new_ssn)),
                   ("UPDATE Staff SET Hire_date=%s,Salary=%s WHERE SSN=%s",(v["Hire date YYYY-MM-DD"],salary,new_ssn)),
                   ("DELETE FROM Person_Phone WHERE SSN=%s",(new_ssn,))]
            steps+=[("INSERT INTO Person_Phone VALUES(%s,%s)",(new_ssn,x)) for x in phones]
            if role=="Doctor":
                steps.append(("UPDATE Doctor SET License_number=%s,Subspecialty=%s,Degree=%s WHERE SSN=%s",(v["License number"],v["Subspecialty"],v["Degree"],new_ssn)))
            elif role=="Nurse":
                steps.append(("UPDATE Nurse SET License_number=%s,Qualification=%s WHERE SSN=%s",(v["License number"],v["Qualification"],new_ssn)))
                steps.append(("DELETE FROM Nurse_Shift WHERE Nurse_SSN=%s",(new_ssn,)))
                steps+=[("INSERT INTO Nurse_Shift VALUES(%s,%s)",(new_ssn,x)) for x in v["Shifts"].split(",")]
            else:
                steps.append(("UPDATE Receptionist SET Desk_number=%s WHERE SSN=%s",(int(v["Desk number"]),new_ssn)))
            self.transaction(steps); self.refresh_all(); return True
        w=self.dialog(f"Edit {role}",fields,save,"700x760")
        self.set_values(w,dict(zip([f[0] for f in fields],current)))

    def delete_staff(self):
        r=self.selected(self.stree)
        if not r:return
        role,ssn=r[0],r[1]
        # staff who appear in medical or billing records are kept, so patient history is not lost
        used={"Doctor":[("Appointment","Doctor_SSN"),("Prescription","Doctor_SSN"),("Reserves","Doctor_SSN"),("Surgery_Doctor","Doctor_SSN"),("Treats","Doctor_SSN")],
              "Nurse":[("Eye_Exam","Nurse_SSN"),("Eye_Test","Nurse_SSN"),("Surgery_Nurse","Nurse_SSN")],
              "Receptionist":[("Invoice","Receptionist_SSN")]}[role]
        found=[t for t,c in used if self.rows(f"SELECT 1 FROM {t} WHERE {c}=%s LIMIT 1",(ssn,))]
        if found:
            messagebox.showwarning("Cannot delete",f"This {role.lower()} is still used in: {', '.join(found)}.\nDelete or reassign those records first."); return
        if not self.confirm_delete(f"{role.lower()} {r[2]}"):return
        # deleting from Staff also removes the role, schedule and shifts (ON DELETE CASCADE)
        self.transaction([("DELETE FROM Staff WHERE SSN=%s",(ssn,)),
            ("DELETE FROM Person WHERE SSN=%s AND SSN NOT IN (SELECT SSN FROM Patient)",(ssn,))])
        self.refresh_all()

    def delete_hours(self):
        r=self.selected(self.stree)
        if not r:return
        if r[0]!="Doctor": messagebox.showwarning("Select","Select a doctor first."); return
        ssn=r[1]
        hours=[f"{d} {t}" for d,t in self.rows("SELECT Day,TIME_FORMAT(Start_time,'%H:%i') FROM Doctor_Schedule WHERE Doctor_SSN=%s",(ssn,))]
        if not hours: messagebox.showinfo("No hours","This doctor has no working hours."); return
        def save(v):
            self.require(v)
            day,start=v["Working day and start"].split(" ")
            self.execute("DELETE FROM Doctor_Schedule WHERE Doctor_SSN=%s AND Day=%s AND Start_time=%s",(ssn,day,start))
            self.refresh_all(); return True
        self.dialog("Delete Working Hours",[("Working day and start","combo",hours)],save,"620x260")

    def refresh_all(self):
        self.refresh_dash();self.refresh_patients();self.refresh_appointments()
        self.refresh_exams();self.refresh_prescriptions();self.refresh_billing();self.refresh_staff()

    def close(self):
        try:
            if self.db.is_connected():self.db.close()
        finally:self.root.destroy()

if __name__=="__main__":
    root=tk.Tk()
    app=EyeCare(root)
    if hasattr(app,"db"):root.mainloop()