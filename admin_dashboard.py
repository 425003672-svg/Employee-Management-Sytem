from datetime import date
import os
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import django

# 1. Ensure the folder containing manage.py is on sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# 2. Initialize Django ORM before importing models
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "employee_system.settings")
django.setup()

# 3. Import Django ORM classes after django.setup()
from django.db import IntegrityError
from employees.models import Employee


class EmployeeDialog(tk.Toplevel):
    """Modal dialog used for both creating and updating an Employee record."""

    def __init__(self, parent, title: str, employee: Employee | None = None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.saved = False
        self.error_message: str | None = None

        frame = ttk.Frame(self, padding=14)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Full Name:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.full_name_entry = ttk.Entry(frame, width=28)
        self.full_name_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.email_entry = ttk.Entry(frame, width=28)
        self.email_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Position:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.position_entry = ttk.Entry(frame, width=28)
        self.position_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Department:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.department_entry = ttk.Entry(frame, width=28)
        self.department_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Date Hired (YYYY-MM-DD):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        self.date_hired_entry = ttk.Entry(frame, width=28)
        self.date_hired_entry.grid(row=4, column=1, padx=5, pady=5)

        if employee is not None:
            self.full_name_entry.insert(0, employee.full_name)
            self.email_entry.insert(0, employee.email)
            self.position_entry.insert(0, employee.position)
            self.department_entry.insert(0, employee.department)
            self.date_hired_entry.insert(0, employee.date_hired.isoformat())
        else:
            self.date_hired_entry.insert(0, date.today().isoformat())

        btn_row = ttk.Frame(frame)
        btn_row.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky=tk.E)
        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_row, text="Save", command=lambda: self._on_save(employee)).pack(side=tk.RIGHT)

        self.transient(parent)
        self.grab_set()
        self.full_name_entry.focus_set()

    def _on_save(self, employee: Employee | None):
        full_name = self.full_name_entry.get().strip()
        email = self.email_entry.get().strip()
        position = self.position_entry.get().strip()
        department = self.department_entry.get().strip()
        date_str = self.date_hired_entry.get().strip()

        if not all([full_name, email, position, department, date_str]):
            messagebox.showwarning("Missing Fields", "Please fill out all employee fields.", parent=self)
            return

        try:
            hired_date = date.fromisoformat(date_str)
        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Use YYYY-MM-DD format for Date Hired (e.g., 2026-11-27).",
                parent=self,
            )
            return

        try:
            if employee is None:
                Employee.objects.create(
                    full_name=full_name,
                    email=email,
                    position=position,
                    department=department,
                    date_hired=hired_date,
                )
            else:
                employee.full_name = full_name
                employee.email = email
                employee.position = position
                employee.department = department
                employee.date_hired = hired_date
                employee.full_clean()
                employee.save()
        except IntegrityError:
            messagebox.showerror(
                "Duplicate Email",
                "An employee with that email already exists.",
                parent=self,
            )
            return
        except Exception as exc:
            messagebox.showerror("Save Failed", f"Could not save employee: {exc}", parent=self)
            return

        self.saved = True
        self.destroy()


def main():
    root = tk.Tk()
    root.title("Employee Admin Dashboard (Django ORM)")
    root.geometry("880x520")

    employees_cache: list[Employee] = []

    # Search / Filter Bar
    search_frame = ttk.Frame(root, padding=(10, 10, 10, 0))
    search_frame.pack(fill=tk.X)

    ttk.Label(search_frame, text="Search (Name, Email, Position, Dept):").pack(side=tk.LEFT, padx=(0, 6))
    search_var = tk.StringVar()
    search_entry = ttk.Entry(search_frame, textvariable=search_var, width=32)
    search_entry.pack(side=tk.LEFT, padx=(0, 6))

    status_var = tk.StringVar(value="Total Employees: 0")
    ttk.Label(search_frame, textvariable=status_var).pack(side=tk.RIGHT)

    # Table
    columns = ("id", "full_name", "email", "position", "department", "date_hired")
    tree = ttk.Treeview(root, columns=columns, show="headings", height=14)
    tree.heading("id", text="ID")
    tree.heading("full_name", text="Full Name")
    tree.heading("email", text="Email")
    tree.heading("position", text="Position")
    tree.heading("department", text="Department")
    tree.heading("date_hired", text="Date Hired")

    tree.column("id", width=55, anchor=tk.CENTER)
    tree.column("full_name", width=170)
    tree.column("email", width=210)
    tree.column("position", width=140)
    tree.column("department", width=140)
    tree.column("date_hired", width=115, anchor=tk.CENTER)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def render_table(*_):
        query = search_var.get().strip().lower()
        for row in tree.get_children():
            tree.delete(row)

        filtered = [
            emp for emp in employees_cache
            if not query or query in f"{emp.full_name} {emp.email} {emp.position} {emp.department}".lower()
        ]

        for emp in filtered:
            tree.insert(
                "",
                tk.END,
                iid=str(emp.pk),
                values=(
                    emp.pk,
                    emp.full_name,
                    emp.email,
                    emp.position,
                    emp.department,
                    emp.date_hired,
                ),
            )
        status_var.set(f"Total Employees: {len(employees_cache)} | Showing: {len(filtered)}")

    def refresh_employees():
        nonlocal employees_cache
        try:
            employees_cache = list(Employee.objects.order_by("-created_at", "-id"))
            render_table()
        except Exception as exc:
            messagebox.showerror("Load Error", f"Failed to load employees: {exc}")

    def clear_search():
        search_var.set("")
        search_entry.focus_set()

    def get_selected_employee() -> Employee | None:
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an employee row first.")
            return None
        emp_id = int(selected[0])
        emp = Employee.objects.filter(pk=emp_id).first()
        if emp is None:
            messagebox.showerror("Not Found", "The selected employee no longer exists.")
            refresh_employees()
        return emp

    def open_add_dialog():
        dialog = EmployeeDialog(root, "Add Employee")
        root.wait_window(dialog)
        if dialog.saved:
            refresh_employees()
            messagebox.showinfo("Saved", "Employee added successfully.")

    def open_edit_dialog():
        emp = get_selected_employee()
        if emp is None:
            return
        dialog = EmployeeDialog(root, f"Edit Employee #{emp.pk}", employee=emp)
        root.wait_window(dialog)
        if dialog.saved:
            refresh_employees()
            messagebox.showinfo("Updated", "Employee record updated successfully.")

    def delete_selected():
        emp = get_selected_employee()
        if emp is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{emp.full_name}' ({emp.email})?",
        )
        if not confirmed:
            return

        try:
            deleted_count, _ = Employee.objects.filter(pk=emp.pk).delete()
            refresh_employees()
            if deleted_count > 0:
                messagebox.showinfo("Deleted", f"Deleted '{emp.full_name}'.")
            else:
                messagebox.showwarning("Not Deleted", "Employee record was already removed.")
        except Exception as exc:
            messagebox.showerror("Delete Failed", f"Could not delete employee: {exc}")

    search_var.trace_add("write", render_table)
    tree.bind("<Double-1>", lambda _event: open_edit_dialog())

    btn_frame = ttk.Frame(root, padding=(10, 0, 10, 10))
    btn_frame.pack(fill=tk.X)

    ttk.Button(btn_frame, text="Add Employee", command=open_add_dialog).pack(side=tk.LEFT, padx=(0, 6))
    ttk.Button(btn_frame, text="Edit Selected", command=open_edit_dialog).pack(side=tk.LEFT, padx=6)
    ttk.Button(btn_frame, text="Delete Selected", command=delete_selected).pack(side=tk.LEFT, padx=6)
    ttk.Button(btn_frame, text="Clear Search", command=clear_search).pack(side=tk.LEFT, padx=6)
    ttk.Button(btn_frame, text="Refresh", command=refresh_employees).pack(side=tk.RIGHT)

    refresh_employees()
    root.mainloop()


if __name__ == "__main__":
    main()
    