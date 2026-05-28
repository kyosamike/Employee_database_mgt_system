import tkinter as tk
from tkinter import ttk, messagebox
import database as db  # This imports your XAMPP database.py module


class EmployeeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Database Management System")
        self.root.geometry("850x500")  # Fits beautifully on standard screens

        # --- Input Form State Variables (ID tracking variable is retained strictly for background calculations) ---
        self.var_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_dept = tk.StringVar()
        self.var_salary = tk.StringVar()
        self.var_search_by = tk.StringVar(value="Name")
        self.var_search_txt = tk.StringVar()

        # --- Build Layout Grid Modules ---
        self.create_form_frame()
        self.create_search_frame()
        self.create_table_frame()

        # Load whatever data is currently in your XAMPP table right at startup
        self.refresh_table_data()

    def create_form_frame(self):
        """Creates the left side input entry panel for CRUD controls."""
        form_frame = tk.LabelFrame(self.root, text="Employee Details", font=("Arial", 12, "bold"), padx=10, pady=10)
        form_frame.place(x=15, y=15, width=320, height=460)

        # Form fields setup - Employee ID has been removed from user input fields
        labels = ["Name:", "Department:", "Salary:"]
        variables = [self.var_name, self.var_dept, self.var_salary]

        for i, text in enumerate(labels):
            lbl = tk.Label(form_frame, text=text, font=("Arial", 10))
            lbl.grid(row=i, column=0, sticky="w", pady=12)
            entry = tk.Entry(form_frame, textvariable=variables[i], font=("Arial", 10))
            entry.grid(row=i, column=1, pady=12, padx=5, sticky="ew")

        # Action Buttons Layout Matrix
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=30)

        tk.Button(btn_frame, text="Add", width=12, bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
                  command=self.handle_add).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Update", width=12, bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
                  command=self.handle_update).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="Delete", width=12, bg="#f44336", fg="white", font=("Arial", 9, "bold"),
                  command=self.handle_delete).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Clear Form", width=12, bg="#757575", fg="white", font=("Arial", 9, "bold"),
                  command=self.clear_entries).grid(row=1, column=1, padx=5, pady=5)

    def create_search_frame(self):
        """Creates the top-right filtering layout panel."""
        search_frame = tk.LabelFrame(self.root, text="Search Filters", font=("Arial", 11, "bold"), padx=10, pady=5)
        search_frame.place(x=350, y=15, width=480, height=80)

        tk.Label(search_frame, text="Search By:", font=("Arial", 10)).grid(row=0, column=0, padx=5)

        # Dropdown selection for criteria
        combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, values=["EmployeeID", "Name", "Department"],
                             width=12, state="readonly")
        combo.grid(row=0, column=1, padx=5)

        tk.Entry(search_frame, textvariable=self.var_search_txt, font=("Arial", 10), width=18).grid(row=0, column=2,
                                                                                                    padx=5)

        tk.Button(search_frame, text="Search", bg="#FF9800", fg="white", width=8, font=("Arial", 9, "bold"),
                  command=self.handle_search).grid(row=0, column=3, padx=5)
        tk.Button(search_frame, text="Show All", bg="#009688", fg="white", width=8, font=("Arial", 9, "bold"),
                  command=self.refresh_table_data).grid(row=0, column=4, padx=5)

    def create_table_frame(self):
        """Creates the main visual spreadsheet table grid view."""
        table_frame = tk.Frame(self.root, bd=2, relief="ridge")
        table_frame.place(x=350, y=110, width=480, height=365)

        # Grid view layout setup with vertical and horizontal scrollbars
        sc_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        sc_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)

        self.emp_table = ttk.Treeview(table_frame, columns=("id", "name", "dept", "salary"), xscrollcommand=sc_x.set,
                                      yscrollcommand=sc_y.set)
        sc_x.pack(side=tk.BOTTOM, fill=tk.X)
        sc_y.pack(side=tk.RIGHT, fill=tk.Y)
        sc_x.config(command=self.emp_table.xview)
        sc_y.config(command=self.emp_table.yview)

        # Define structural headings
        self.emp_table.heading("id", text="ID")
        self.emp_table.heading("name", text="Name")
        self.emp_table.heading("dept", text="Department")
        self.emp_table.heading("salary", text="Salary")

        self.emp_table["show"] = "headings"  # Suppresses default ghost index column

        self.emp_table.column("id", width=60, anchor="center")
        self.emp_table.column("name", width=150)
        self.emp_table.column("dept", width=130)
        self.emp_table.column("salary", width=100, anchor="e")

        self.emp_table.pack(fill=tk.BOTH, expand=1)

        # Binding interaction: clicking a row populates variables for updates and deletion tracking targets
        self.emp_table.bind("<ButtonRelease-1>", self.get_selected_row)

    # --- Strict Frontend Validation Controls ---
    def validate_inputs(self, check_id=True):
        """Validates entry fields inside Python variables before passing down to SQL queries."""
        try:
            if check_id:
                if not self.var_id.get().strip():
                    raise ValueError("No Employee selected. Click a row in the table first to Update or Delete.")
                int(self.var_id.get())

            name = self.var_name.get().strip()
            dept = self.var_dept.get().strip()

            # Fix: Ensure Name and Department contain only alphabet letters and spaces
            if not name or not dept:
                raise ValueError("Name and Department components are structural prerequisites.")
            if not name.replace(" ", "").isalpha():
                raise ValueError("Name must contain letters only.")
            if not dept.replace(" ", "").isalpha():
                raise ValueError("Department must contain letters only.")

            salary = float(self.var_salary.get())  # Forces float validation
            if salary < 0:
                raise ValueError("Salary metric cannot contain a negative numeric evaluation.")

            return True
        except ValueError as err:
            messagebox.showerror("Input Validation Failure", f"Please check entry errors:\n{err}")
            return False

    # --- UI & Database Communications Bridges ---
    def refresh_table_data(self):
        """Flushes and reloads table records straight from XAMPP database server."""
        self.emp_table.delete(*self.emp_table.get_children())
        for row in db.fetch_all_employees():
            self.emp_table.insert("", tk.END, values=row)
        self.var_search_txt.set("")

    def handle_add(self):
        # We pass False here because the database generates the ID on record creation
        if not self.validate_inputs(check_id=False): return

        success, message = db.add_employee(
            self.var_name.get().strip(),
            self.var_dept.get().strip(),
            float(self.var_salary.get())
        )
        if success:
            messagebox.showinfo("Success", message)
            self.refresh_table_data()
            self.clear_entries()
        else:
            messagebox.showerror("Database Rejection", message)

    def handle_update(self):
        # We pass True here because we need an established ID map to alter a target record row
        if not self.validate_inputs(check_id=True): return

        success, message = db.update_employee(
            int(self.var_id.get()),
            self.var_name.get().strip(),
            self.var_dept.get().strip(),
            float(self.var_salary.get())
        )
        if success:
            messagebox.showinfo("Success", message)
            self.refresh_table_data()
            self.clear_entries()
        else:
            messagebox.showerror("Database Rejection", message)

    def handle_delete(self):
        emp_id = self.var_id.get().strip()
        if not emp_id:
            messagebox.showerror("Error", "Please click an employee row from the display table list first.")
            return

        if messagebox.askyesno("Confirm Deletion", f"Permanently remove Employee ID {emp_id} record?"):
            success, message = db.delete_employee(int(emp_id))
            if success:
                messagebox.showinfo("Success", message)
                self.refresh_table_data()
                self.clear_entries()
            else:
                messagebox.showerror("Database Rejection", message)

    def handle_search(self):
        search_term = self.var_search_txt.get().strip()
        if not search_term:
            messagebox.showwarning("Warning", "Please fill in a query term inside the filter slot entry box.")
            return

        results = db.search_employees(self.var_search_by.get(), search_term)
        self.emp_table.delete(*self.emp_table.get_children())
        for row in results:
            self.emp_table.insert("", tk.END, values=row)

    def get_selected_row(self, event):
        """Fills entry boxes and stores the row ID silently when clicking on a table record row."""
        cursor_row = self.emp_table.focus()
        contents = self.emp_table.item(cursor_row)
        row = contents['values']
        if row:
            self.var_id.set(row[0])  # Stores the ID out of sight for Update/Delete processes
            self.var_name.set(row[1])
            self.var_dept.set(row[2])
            self.var_salary.set(row[3])

    def clear_entries(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_dept.set("")
        self.var_salary.set("")


if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeApp(root)
    root.mainloop()