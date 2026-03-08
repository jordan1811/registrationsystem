import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class StudentSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Student Registration System (SQLite)")
        self.root.geometry("1100x600")

        # Database Setup
        self.conn = sqlite3.connect("students.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        # Variables for form data
        self.var_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_age = tk.StringVar()
        self.var_course = tk.StringVar()
        self.var_email = tk.StringVar()
        self.var_search = tk.StringVar()

        # --- GUI LAYOUT ---
        
        # Left Frame: Input Form
        form_frame = tk.LabelFrame(self.root, text="Student Details", font=("Arial", 12, "bold"), padx=10, pady=10)
        form_frame.place(x=20, y=20, width=400, height=550)

        labels = ["Student ID:", "Name:", "Age:", "Course:", "Email:"]
        variables = [self.var_id, self.var_name, self.var_age, self.var_course, self.var_email]

        for i, label in enumerate(labels):
            tk.Label(form_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky="w", pady=10)
            tk.Entry(form_frame, textvariable=variables[i], font=("Arial", 10)).grid(row=i, column=1, pady=10, padx=10)

        # Button Frame (Inside Form)
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Add", command=self.add_student, width=8, bg="#4CAF50", fg="white").grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_student, width=8, bg="#2196F3", fg="white").grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_student, width=8, bg="#F44336", fg="white").grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_fields, width=8).grid(row=0, column=3, padx=5)

        # Right Frame: Search & Table
        table_frame = tk.Frame(self.root)
        table_frame.place(x=440, y=20, width=640, height=550)

        # Search Bar
        search_label = tk.Label(table_frame, text="Search (ID/Name):", font=("Arial", 10))
        search_label.pack(side="top", anchor="w")
        search_entry = tk.Entry(table_frame, textvariable=self.var_search, font=("Arial", 10))
        search_entry.pack(side="top", fill="x", pady=5)
        search_entry.bind("<KeyRelease>", self.search_data) # Real-time search

        # Treeview Table
        columns = ("id", "name", "age", "course", "email")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("age", text="Age")
        self.tree.heading("course", text="Course")
        self.tree.heading("email", text="Email")
        
        self.tree.column("id", width=50)
        self.tree.column("age", width=50)
        
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.get_selected_row)

        self.fetch_data() # Load data on startup

    # --- DATABASE LOGIC ---

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                name TEXT,
                age INTEGER,
                course TEXT,
                email TEXT
            )
        """)
        self.conn.commit()

    def add_student(self):
        if self.var_id.get() == "" or self.var_name.get() == "":
            messagebox.showerror("Error", "ID and Name are required!")
            return
        try:
            self.cursor.execute("INSERT INTO students VALUES (?,?,?,?,?)", (
                self.var_id.get(), self.var_name.get(), self.var_age.get(), 
                self.var_course.get(), self.var_email.get()
            ))
            self.conn.commit()
            self.fetch_data()
            self.clear_fields()
            messagebox.showinfo("Success", "Student Added Successfully")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")

    def fetch_data(self):
        """Refreshes the table with all records from database."""
        self.cursor.execute("SELECT * FROM students")
        rows = self.cursor.fetchall()
        self.update_treeview(rows)

    def update_treeview(self, rows):
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", values=row)

    def get_selected_row(self, event):
        """Populates fields when a table row is clicked."""
        cursor_row = self.tree.focus()
        contents = self.tree.item(cursor_row)
        row = contents['values']
        if row:
            self.var_id.set(row[0])
            self.var_name.set(row[1])
            self.var_age.set(row[2])
            self.var_course.set(row[3])
            self.var_email.set(row[4])

    def update_student(self):
        self.cursor.execute("""UPDATE students SET name=?, age=?, course=?, email=? 
                               WHERE id=?""", (
            self.var_name.get(), self.var_age.get(), self.var_course.get(), 
            self.var_email.get(), self.var_id.get()
        ))
        self.conn.commit()
        self.fetch_data()
        messagebox.showinfo("Success", "Record Updated")

    def delete_student(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this student?"):
            self.cursor.execute("DELETE FROM students WHERE id=?", (self.var_id.get(),))
            self.conn.commit()
            self.fetch_data()
            self.clear_fields()

    def search_data(self, event=None):
        """Searches dynamically as you type."""
        query = self.var_search.get()
        self.cursor.execute("SELECT * FROM students WHERE id LIKE ? OR name LIKE ?", 
                            ('%'+query+'%', '%'+query+'%'))
        rows = self.cursor.fetchall()
        self.update_treeview(rows)

    def clear_fields(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_age.set("")
        self.var_course.set("")
        self.var_email.set("")

if __name__ == "__main__":
    root = tk.Tk()
    obj = StudentSystem(root)
    root.mainloop()