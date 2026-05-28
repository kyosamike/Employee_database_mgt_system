import mysql.connector
from mysql.connector import Error


def connect_db():
    """Establishes a connection to the XAMPP MySQL database server."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",  # Default XAMPP username
            password="",  # Default XAMPP password (blank)
            database="company_db"  # Make sure this matches your XAMPP database name!
        )
        return conn
    except Error as e:
        print(f"XAMPP Database connection error: {e}")
        return None


def add_employee(name, dept, salary):
    """C: Create - Adds a new employee record letting MySQL handle the auto-increment ID."""
    conn = connect_db()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        # EmployeeID is skipped entirely so MySQL's AUTO_INCREMENT assigns it
        query = "INSERT INTO Employees (Name, Department, Salary) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, dept, salary))
        conn.commit()
        return True, "Employee added successfully!"
    except Error as e:
        return False, f"Database error: {e}"
    finally:
        conn.close()


def fetch_all_employees():
    """R: Read - Fetches all records to display."""
    conn = connect_db()
    if not conn: return []

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Employees")
        return cursor.fetchall()
    except Error as e:
        print(f"Fetch error: {e}")
        return []
    finally:
        conn.close()


def search_employees(criterion, search_term):
    """R: Read - Searches employees by a specific whitelisted field."""
    conn = connect_db()
    if not conn: return []

    valid_columns = {"EmployeeID": "EmployeeID", "Name": "Name", "Department": "Department"}
    column = valid_columns.get(criterion)
    if not column: return []

    try:
        cursor = conn.cursor()
        if column == "EmployeeID":
            query = f"SELECT * FROM Employees WHERE {column} = %s"
            cursor.execute(query, (search_term,))
        else:
            query = f"SELECT * FROM Employees WHERE {column} LIKE %s"
            cursor.execute(query, (f"%{search_term}%",))
        return cursor.fetchall()
    except Error as e:
        print(f"Search error: {e}")
        return []
    finally:
        conn.close()


def update_employee(emp_id, name, dept, salary):
    """U: Update - Modifies details of an existing employee by ID."""
    conn = connect_db()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        query = "UPDATE Employees SET Name = %s, Department = %s, Salary = %s WHERE EmployeeID = %s"
        cursor.execute(query, (name, dept, salary, emp_id))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"No employee found with ID {emp_id}."
        return True, "Employee details updated successfully!"
    except Error as e:
        return False, f"Database error: {e}"
    finally:
        conn.close()


def delete_employee(emp_id):
    """D: Delete - Removes a record by ID."""
    conn = connect_db()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        query = "DELETE FROM Employees WHERE EmployeeID = %s"
        cursor.execute(query, (emp_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"No employee found with ID {emp_id}."
        return True, "Employee deleted successfully!"
    except Error as e:
        return False, f"Database error: {e}"
    finally:
        conn.close()