"""
Views for employees app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Employee, Department
from .forms import EmployeeRegistrationForm, EmployeeUpdateForm, CustomLoginForm


def is_admin_or_hr(user):
    """Check if user is admin or HR."""
    return user.is_authenticated and (user.is_admin() or user.is_hr())


def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
    else:
        form = CustomLoginForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """User logout view."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard(request):
    """Main dashboard view."""
    user = request.user
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(status='active').count()
    departments = Department.objects.count()
    
    recent_employees = Employee.objects.all()[:5]
    
    context = {
        'user': user,
        'total_employees': total_employees,
        'active_employees': active_employees,
        'departments': departments,
        'recent_employees': recent_employees,
    }
    return render(request, 'dashboard.html', context)


@login_required
@user_passes_test(is_admin_or_hr)
def employee_list(request):
    """List all employees with search and filter."""
    employees = Employee.objects.all()
    
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        employees = employees.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(employee_id__icontains=search_query)
        )
    
    if role_filter:
        employees = employees.filter(role=role_filter)
    
    if status_filter:
        employees = employees.filter(status=status_filter)
    
    paginator = Paginator(employees, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'role_choices': Employee.ROLE_CHOICES,
        'status_choices': Employee.EMPLOYEE_STATUS,
    }
    return render(request, 'employee_list.html', context)


@login_required
@user_passes_test(is_admin_or_hr)
def employee_create(request):
    """Create new employee."""
    if request.method == 'POST':
        form = EmployeeRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                employee = form.save()
                messages.success(request, f'Employee {employee.get_full_name()} created successfully!')
                return redirect('employee_list')
            except Exception as e:
                messages.error(request, f'Error creating employee: {str(e)}')
        else:
            # Log form errors for debugging
            error_messages = []
            for field, errors in form.errors.items():
                for error in errors:
                    error_messages.append(f"{field}: {error}")
            messages.error(request, 'Please correct the errors below.')
            if error_messages:
                messages.error(request, 'Form errors: ' + ' | '.join(error_messages[:5]))
    else:
        form = EmployeeRegistrationForm()
    
    return render(request, 'employee_form.html', {'form': form, 'action': 'Create'})


@login_required
@user_passes_test(is_admin_or_hr)
def employee_update(request, pk):
    """Update employee information."""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeUpdateForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, f'Employee {employee.get_full_name()} updated successfully!')
                return redirect('employee_list')
            except Exception as e:
                messages.error(request, f'Error updating employee: {str(e)}')
        else:
            # Log form errors for debugging
            error_messages = []
            for field, errors in form.errors.items():
                for error in errors:
                    error_messages.append(f"{field}: {error}")
            messages.error(request, 'Please correct the errors below.')
            if error_messages:
                messages.error(request, 'Form errors: ' + ' | '.join(error_messages[:5]))
    else:
        form = EmployeeUpdateForm(instance=employee)
    
    return render(request, 'employee_form.html', {'form': form, 'employee': employee, 'action': 'Update'})


@login_required
@user_passes_test(is_admin_or_hr)
def employee_delete(request, pk):
    """Delete employee."""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        employee_name = employee.get_full_name()
        employee.delete()
        messages.success(request, f'Employee {employee_name} deleted successfully!')
        return redirect('employee_list')
    
    return render(request, 'employee_delete.html', {'employee': employee})


@login_required
def employee_detail(request, pk):
    """View employee details."""
    employee = get_object_or_404(Employee, pk=pk)
    can_edit = request.user.is_hr() or request.user.pk == employee.pk
    
    return render(request, 'employee_detail.html', {'employee': employee, 'can_edit': can_edit})


@login_required
def profile(request):
    """User profile view."""
    return render(request, 'profile.html', {'employee': request.user})

