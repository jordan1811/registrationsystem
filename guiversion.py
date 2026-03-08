import tkinter as tk
from tkinter import ttk, messagebox

class StudentRegistrationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Registration System")
        self.root.geometry("800x600")

        # Internal Data Storage
        self.students = {} # Key: ID, Value: {name, age, course}

        # --- GUI Layout ---
        
        # 1. Header
        title = tk.Label(self.root, text="Student Registration System", font=("Arial", 20, "bold"), pady=20)
        title.pack()

        # 2. Input Frame (Left Side)
        input_frame = tk.LabelFrame(self.root, text="Student Details", padx=20, pady=20)
        input_frame.pack(side="left", fill="y", padx=20, pady=20)

        # Labels & Entry Fields
        tk.Label(input_frame, text="Student ID:").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_id = tk.Entry(input_frame)
        self.ent_id.grid(row=0, column=1, pady=5)

        tk.Label(input_frame, text="Name:").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_name = tk.Entry(input_frame)
        self.ent_name.grid(row=1, column=1, pady=5)

        tk.Label(input_frame, text="Age:").grid(row=2, column=0, sticky="w", pady=5)
        self.ent_age = tk.Entry(input_frame)
        self.ent_age.grid(row=2, column=1, pady=5)

        tk.Label(input_frame, text="Course:").grid(row=3, column=0, sticky="w", pady=5)
        self.ent_course = tk.Entry(input_frame)
        self.ent_course.grid(row=3, column=1, pady=5)

        # Buttons
        btn_frame = tk.Frame(input_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Add Student", command=self.add_student, width=15, bg="green", fg="white").pack(pady=5)
        tk.Button(btn_frame, text="Update Record", command=self.update_student, width=15).pack(pady=5)
        tk.Button(btn_frame, text="Delete Selected", command=self.delete_student, width=15, bg="red", fg="white").pack(pady=5)
        tk.Button(btn_frame, text="Clear Fields", command=self.clear_entries, width=15).pack(pady=5)

        # 3. Table Frame (Right Side)
        table_frame = tk.Frame(self.root)
        table_frame.pack(side="right", expand=True, fill="both", padx=20, pady=20)

        # Treeview (The Table)
        columns = ("id", "name", "age", "course")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree.heading("id", text="Student ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("age", text="Age")
        self.tree.heading("course", text="Course")
        
        self.tree.column("id", width=80)
        self.tree.column("name", width=150)
        self.tree.column("age", width=50)
        
        self.tree.pack(expand=True, fill="both")
        
        # Bind table selection to a function to auto-fill fields
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    # --- Functions ---

    def add_student(self):
        s_id = self.ent_id.get().strip()
        name = self.ent_name.get().strip()
        age = self.ent_age.get().strip()
        course = self.ent_course.get().strip()

        if not (s_id and name and age and course):
            messagebox.showerror("Input Error", "All fields are required!")
            return

        if s_id in self.students:
            messagebox.showerror("Duplicate ID", "A student with this ID already exists.")
            return

        try:
            age = int(age)
        except ValueError:
            messagebox.showerror("Input Error", "Age must be a number.")
            return

        # Store Data
        self.students[s_id] = {"name": name, "age": age, "course": course}
        self.update_table()
        self.clear_entries()
        messagebox.showinfo("Success", f"Student {name} added!")

    def update_student(self):
        s_id = self.ent_id.get().strip()
        if s_id not in self.students:
            messagebox.showerror("Error", "Enter a valid Student ID to update.")
            return

        self.students[s_id] = {
            "name": self.ent_name.get().strip(),
            "age": self.ent_age.get().strip(),
            "course": self.ent_course.get().strip()
        }
        self.update_table()
        messagebox.showinfo("Success", "Record updated!")

    def delete_student(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Error", "Please select a student from the table.")
            return
        
        s_id = self.tree.item(selected_item)['values'][0]
        del self.students[str(s_id)]
        self.update_table()
        self.clear_entries()
        messagebox.showinfo("Deleted", "Student record removed.")

    def update_table(self):
        """Refreshes the Treeview with current dictionary data."""
        # Clear current table
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Repopulate
        for s_id, info in self.students.items():
            self.tree.insert("", "end", values=(s_id, info['name'], info['age'], info['course']))

    def on_tree_select(self, event):
        """Fills the entry fields when a row is clicked."""
        selected_item = self.tree.selection()
        if selected_item:
            item_data = self.tree.item(selected_item)['values']
            self.clear_entries()
            self.ent_id.insert(0, item_data[0])
            self.ent_name.insert(0, item_data[1])
            self.ent_age.insert(0, item_data[2])
            self.ent_course.insert(0, item_data[3])

    def clear_entries(self):
        self.ent_id.delete(0, tk.END)
        self.ent_name.delete(0, tk.END)
        self.ent_age.delete(0, tk.END)
        self.ent_course.delete(0, tk.END)

# Run the Application
if __name__ == "__main__":
    root = tk.Tk()
    app = StudentRegistrationSystem(root)
    root.mainloop()