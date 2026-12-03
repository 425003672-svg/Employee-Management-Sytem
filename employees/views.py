
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Q
from django.views.decorators.http import require_POST
from .models import Employee
from .forms import EmployeeForm


@login_required
def home(request):
    employees = Employee.objects.all().order_by('-created_at')

    search = request.GET.get('search', '')

    if search:
        employees = employees.filter(
            Q(full_name__icontains=search) |
            Q(email__icontains=search) |
            Q(position__icontains=search) |
            Q(department__icontains=search)
        )

    context = {
        'employees': employees,
        'total_employees': Employee.objects.count(),
        'search': search,
    }

    return render(request, 'employees/home.html', context)


@login_required
def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = EmployeeForm()

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Add Employee'
    })


@login_required
def edit_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)

        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Edit Employee'
    })


@login_required
def delete_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        employee.delete()
        return redirect('home')

    return render(request, 'employees/confirm_delete.html', {
        'employee': employee
    })


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
