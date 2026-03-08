import sys

# Global dictionary to store student records
# Structure: { student_id: {"name": str, "age": int, "course": str} }
students = {}

def clear_screen():
    """Prints empty lines to keep the CLI readable."""
    print("\n" * 2)

def get_valid_input(prompt, input_type=str):
    """Helper function to handle input validation."""
    while True:
        try:
            user_input = input(prompt).strip()
            if not user_input:
                print("Field cannot be empty.")
                continue
            return input_type(user_input)
        except ValueError:
            print(f"Invalid input. Please enter a {input_type.__name__}.")

def add_student():
    print("--- Add New Student ---")
    s_id = get_valid_input("Enter Student ID: ")
    
    if s_id in students:
        print(f"Error: Student with ID {s_id} already exists.")
        return

    name = get_valid_input("Enter Name: ")
    age = get_valid_input("Enter Age: ", int)
    course = get_valid_input("Enter Course: ")

    students[s_id] = {
        "name": name,
        "age": age,
        "course": course
    }
    print(f"\nStudent {name} registered successfully!")

def remove_student():
    print("--- Remove Student ---")
    s_id = get_valid_input("Enter Student ID to delete: ")
    
    if s_id in students:
        removed = students.pop(s_id)
        print(f"Student {removed['name']} has been removed.")
    else:
        print("Error: Student ID not found.")

def list_students():
    print("--- Registered Students ---")
    if not students:
        print("No students registered in the system.")
        return

    # Table Header
    print(f"{'ID':<10} {'Name':<20} {'Age':<5} {'Course':<20}")
    print("-" * 55)
    
    for s_id, info in students.items():
        print(f"{s_id:<10} {info['name']:<20} {info['age']:<5} {info['course']:<20}")

def update_student():
    print("--- Update Student Information ---")
    s_id = get_valid_input("Enter Student ID to update: ")

    if s_id not in students:
        print("Error: Student ID not found.")
        return

    print("Leave blank and press Enter to keep current value.")
    
    # Update Name
    new_name = input(f"New Name [{students[s_id]['name']}]: ").strip()
    if new_name:
        students[s_id]['name'] = new_name

    # Update Age
    new_age = input(f"New Age [{students[s_id]['age']}]: ").strip()
    if new_age:
        try:
            students[s_id]['age'] = int(new_age)
        except ValueError:
            print("Invalid age entered. Keeping old value.")

    # Update Course
    new_course = input(f"New Course [{students[s_id]['course']}]: ").strip()
    if new_course:
        students[s_id]['course'] = new_course

    print("\nStudent record updated successfully!")

def main_menu():
    """Main control loop for the CLI."""
    while True:
        print("\n=== STUDENT REGISTRATION SYSTEM ===")
        print("1. Add Student")
        print("2. Remove Student")
        print("3. List All Students")
        print("4. Update Student Information")
        print("5. Exit")
        
        choice = input("\nSelect an option (1-5): ").strip()

        if choice == '1':
            add_student()
        elif choice == '2':
            remove_student()
        elif choice == '3':
            list_students()
        elif choice == '4':
            update_student()
        elif choice == '5':
            print("Exiting system. Goodbye!")
            sys.exit()
        else:
            print("Invalid choice. Please select 1-5.")

if __name__ == "__main__":
    main_menu()