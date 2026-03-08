import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import os

# ================= DATABASE CLASS =================
class Database:
    def __init__(self):
        self.conn = sqlite3.connect("student_management.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Users Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )
        """)
        # Students Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT,
                age INTEGER,
                gender TEXT,
                course TEXT,
                email TEXT,
                phone TEXT
            )
        """)
        # Create a default user if none exists
        try:
            self.cursor.execute("INSERT INTO users (username, password) VALUES (?,?)", ("admin", "admin123"))
        except sqlite3.IntegrityError:
            pass
        self.conn.commit()

# ================= LOGIN WINDOW =================
class LoginWindow:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("System Login")
        self.root.geometry("400x300")
        self.root.eval('tk::PlaceWindow . center')

        # UI
        frame = ttk.Frame(root, padding="20")
        frame.pack(expand=True)

        ttk.Label(frame, text="STUDENT SYSTEM LOGIN", font=("Arial", 14, "bold")).grid(row=0, columnspan=2, pady=20)
        
        ttk.Label(frame, text="Username:").grid(row=1, column=0, sticky="w")
        self.username = ttk.Entry(frame)
        self.username.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Password:").grid(row=2, column=0, sticky="w")
        self.password = ttk.Entry(frame, show="*")
        self.password.grid(row=2, column=1, pady=5)

        ttk.Button(frame, text="Login", command=self.check_login).grid(row=3, columnspan=2, pady=20)

    def check_login(self):
        u = self.username.get()
        p = self.password.get()
        self.db.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
        if self.db.cursor.fetchone():
            self.root.destroy() # Close login
            main_root = tk.Tk()
            StudentManagementSystem(main_root, self.db)
            main_root.mainloop()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

# ================= MAIN APPLICATION =================
class StudentManagementSystem:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("Student Management System v1.0")
        self.root.geometry("1280x720")

        # Variables
        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.gender_var = tk.StringVar()
        self.course_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.search_var = tk.StringVar()

        self.setup_gui()
        self.refresh_table()
        self.update_stats()

    def setup_gui(self):
        # Styles
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        
        # Header
        header = tk.Frame(self.root, bg="#2c3e50", height=70)
        header.pack(side="top", fill="x")
        tk.Label(header, text="STUDENT MANAGEMENT DASHBOARD", bg="#2c3e50", fg="white", font=("Arial", 18, "bold")).pack(pady=15)

        # Left Sidebar (Controls)
        sidebar = ttk.LabelFrame(self.root, text="Registration Form", padding=10)
        sidebar.pack(side="left", fill="y", padx=10, pady=10)

        fields = [
            ("Student ID", self.id_var), ("Full Name", self.name_var),
            ("Age", self.age_var), ("Course", self.course_var),
            ("Email", self.email_var), ("Phone", self.phone_var)
        ]

        for i, (label, var) in enumerate(fields):
            ttk.Label(sidebar, text=label).grid(row=i*2, column=0, sticky="w", pady=(5,0))
            ttk.Entry(sidebar, textvariable=var, width=30).grid(row=i*2+1, column=0, pady=(0,10))

        ttk.Label(sidebar, text="Gender").grid(row=12, column=0, sticky="w")
        gender_combo = ttk.Combobox(sidebar, textvariable=self.gender_var, values=["Male", "Female", "Other"], state="readonly")
        gender_combo.grid(row=13, column=0, pady=(0,10), sticky="ew")

        # Buttons
        btn_frame = ttk.Frame(sidebar)
        btn_frame.grid(row=14, column=0, pady=20)
        ttk.Button(btn_frame, text="Save", command=self.add_student).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Update", command=self.update_student).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Delete", command=self.delete_student).pack(side="left", padx=2)
        ttk.Button(sidebar, text="Clear Fields", command=self.clear_fields).grid(row=15, column=0, sticky="ew")

        # Right Content Area
        content = ttk.Frame(self.root)
        content.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Stats Area
        self.stats_label = tk.Label(content, text="", font=("Arial", 10, "italic"), fg="#7f8c8d")
        self.stats_label.pack(anchor="w")

        # Search Bar
        search_frame = ttk.Frame(content)
        search_frame.pack(fill="x", pady=5)
        ttk.Label(search_frame, text="Search:").pack(side="left")
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=5)
        search_entry.bind("<KeyRelease>", self.search_student)
        ttk.Button(search_frame, text="Export CSV", command=self.export_data).pack(side="right")

        # Table (Treeview)
        scroll_y = ttk.Scrollbar(content, orient="vertical")
        cols = ("ID", "Name", "Age", "Gender", "Course", "Email", "Phone")
        self.student_table = ttk.Treeview(content, columns=cols, show="headings", yscrollcommand=scroll_y.set)
        scroll_y.config(command=self.student_table.yview)
        scroll_y.pack(side="right", fill="y")
        
        for col in cols:
            self.student_table.heading(col, text=col)
            self.student_table.column(col, width=100)
        
        self.student_table.pack(fill="both", expand=True)
        self.student_table.bind("<<TreeviewSelect>>", self.get_cursor)

    # ================= CORE LOGIC =================

    def add_student(self):
        if self.id_var.get() == "" or self.name_var.get() == "":
            messagebox.showerror("Error", "ID and Name are mandatory!")
            return
        try:
            self.db.cursor.execute("INSERT INTO students VALUES (?,?,?,?,?,?,?)", (
                self.id_var.get(), self.name_var.get(), self.age_var.get(),
                self.gender_var.get(), self.course_var.get(), self.email_var.get(),
                self.phone_var.get()
            ))
            self.db.conn.commit()
            self.refresh_table()
            self.clear_fields()
            messagebox.showinfo("Success", "Student Registered Successfully")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")

    def refresh_table(self):
        self.db.cursor.execute("SELECT * FROM students")
        rows = self.db.cursor.fetchall()
        self.display_rows(rows)
        self.update_stats()

    def display_rows(self, rows):
        self.student_table.delete(*self.student_table.get_children())
        for row in rows:
            self.student_table.insert('', 'end', values=row)

    def get_cursor(self, ev):
        cursor_row = self.student_table.focus()
        content = self.student_table.item(cursor_row)
        row = content['values']
        if row:
            self.id_var.set(row[0])
            self.name_var.set(row[1])
            self.age_var.set(row[2])
            self.gender_var.set(row[3])
            self.course_var.set(row[4])
            self.email_var.set(row[5])
            self.phone_var.set(row[6])

    def update_student(self):
        self.db.cursor.execute("""UPDATE students SET name=?, age=?, gender=?, course=?, email=?, phone=? 
                                  WHERE student_id=?""", (
            self.name_var.get(), self.age_var.get(), self.gender_var.get(),
            self.course_var.get(), self.email_var.get(), self.phone_var.get(),
            self.id_var.get()
        ))
        self.db.conn.commit()
        self.refresh_table()
        messagebox.showinfo("Success", "Record Updated")

    def delete_student(self):
        if self.id_var.get() == "":
            messagebox.showerror("Error", "Select a student to delete")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this record?"):
            self.db.cursor.execute("DELETE FROM students WHERE student_id=?", (self.id_var.get(),))
            self.db.conn.commit()
            self.refresh_table()
            self.clear_fields()

    def search_student(self, ev):
        val = self.search_var.get()
        self.db.cursor.execute(f"SELECT * FROM students WHERE student_id LIKE '%{val}%' OR name LIKE '%{val}%' OR course LIKE '%{val}%'")
        rows = self.db.cursor.fetchall()
        self.display_rows(rows)

    def update_stats(self):
        self.db.cursor.execute("SELECT COUNT(*) FROM students")
        total = self.db.cursor.fetchone()[0]
        self.db.cursor.execute("SELECT COUNT(DISTINCT course) FROM students")
        courses = self.db.cursor.fetchone()[0]
        self.stats_label.config(text=f"📊 Dashboard: Total Students: {total} | Active Courses: {courses}")

    def export_data(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if path:
            self.db.cursor.execute("SELECT * FROM students")
            rows = self.db.cursor.fetchall()
            with open(path, "w", newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "Age", "Gender", "Course", "Email", "Phone"])
                writer.writerows(rows)
            messagebox.showinfo("Exported", f"Data exported to {path}")

    def clear_fields(self):
        self.id_var.set(""); self.name_var.set(""); self.age_var.set("")
        self.gender_var.set(""); self.course_var.set(""); self.email_var.set("")
        self.phone_var.set("")

# ================= RUN SYSTEM =================
if __name__ == "__main__":
    db = Database()
    root = tk.Tk()
    app = LoginWindow(root, db)
    root.mainloop()