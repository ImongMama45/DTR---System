"""
Views for DTR System
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime, date, time
from calendar import monthrange
from .models import User, Attendance
from .forms import LoginForm, UserCreationForm, AttendanceEditForm

def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('user_page')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            student_id = form.cleaned_data['student_id']
            password = form.cleaned_data['password']
            
            try:
                user = User.objects.get(student_id=student_id)
                user = authenticate(request, username=user.username, password=password)
                
                if user is not None:
                    login(request, user)
                    if user.is_admin:
                        return redirect('admin_page')
                    return redirect('user_page')
                else:
                    messages.error(request, 'Invalid credentials')
            except User.DoesNotExist:
                messages.error(request, 'User not found')
    else:
        form = LoginForm()
    
    return render(request, 'TestApp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def time_in_out_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        now = datetime.now()
        current_date = now.date()
        current_time = now.time()
        
        # Get or create attendance record for today
        attendance, created = Attendance.objects.get_or_create(
            user=request.user,
            date=current_date
        )
        
        # Determine if AM or PM (before 1 PM is AM, 1 PM onwards is PM)
        is_am = current_time < time(13, 0)
        
        if action == 'time_in':
            if is_am:
                if attendance.am_in is None:
                    attendance.am_in = current_time
                    attendance.save()
                    messages.success(request, f'AM Time In recorded: {current_time.strftime("%I:%M %p")}')
                else:
                    messages.warning(request, 'You have already timed in for AM')
            else:
                if attendance.pm_in is None:
                    attendance.pm_in = current_time
                    attendance.save()
                    messages.success(request, f'PM Time In recorded: {current_time.strftime("%I:%M %p")}')
                else:
                    messages.warning(request, 'You have already timed in for PM')
        
        elif action == 'time_out':
            if is_am:
                if attendance.am_in is not None and attendance.am_out is None:
                    attendance.am_out = current_time
                    attendance.save()
                    messages.success(request, f'AM Time Out recorded: {current_time.strftime("%I:%M %p")}')
                elif attendance.am_in is None:
                    messages.warning(request, 'You must time in before timing out')
                else:
                    messages.warning(request, 'You have already timed out for AM')
            else:
                if attendance.pm_in is not None and attendance.pm_out is None:
                    attendance.pm_out = current_time
                    attendance.save()
                    messages.success(request, f'PM Time Out recorded: {current_time.strftime("%I:%M %p")}')
                elif attendance.pm_in is None:
                    messages.warning(request, 'You must time in before timing out')
                else:
                    messages.warning(request, 'You have already timed out for PM')
        
        return redirect('time_in_out')
    
    # Get today's attendance
    today = date.today()
    attendance = Attendance.objects.filter(user=request.user, date=today).first()
    
    context = {
        'attendance': attendance,
        'current_time': datetime.now(),
    }
    
    return render(request, 'TestApp/time_in_out.html', context)


@login_required
def user_page(request):
    # Get current month and year or from request
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    # Get all attendance records for the month
    attendances = Attendance.objects.filter(
        user=request.user,
        date__month=month,
        date__year=year
    )
    
    # Split into first and second half
    first_half = {}
    second_half = {}
    
    days_in_month = monthrange(year, month)[1]
    
    for day in range(1, 16):
        first_half[day] = None
    
    for day in range(16, days_in_month + 1):
        second_half[day] = None
    
    for att in attendances:
        day = att.date.day
        if day <= 15:
            first_half[day] = att
        else:
            second_half[day] = att
    
    # Calculate totals
    total_hours = sum(att.total_hours for att in attendances)
    
    context = {
        'first_half': first_half,
        'second_half': second_half,
        'month': month,
        'year': year,
        'total_hours': total_hours,
        'month_name': date(year, month, 1).strftime('%B'),
    }
    
    return render(request, 'TestApp/user_page.html', context)


@login_required
def admin_page(request):
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin only.')
        return redirect('user_page')
    
    users = User.objects.filter(is_admin=False).order_by('student_id')
    
    # Get current month
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    context = {
        'users': users,
        'month': month,
        'year': year,
        'month_name': date(year, month, 1).strftime('%B'),
    }
    
    return render(request, 'TestApp/admin_page.html', context)


@login_required
def admin_user_detail(request, user_id):
    if not request.user.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('user_page')
    
    user = get_object_or_404(User, id=user_id)
    
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    attendances = Attendance.objects.filter(
        user=user,
        date__month=month,
        date__year=year
    )
    
    first_half = {}
    second_half = {}
    
    days_in_month = monthrange(year, month)[1]
    
    for day in range(1, 16):
        first_half[day] = None
    
    for day in range(16, days_in_month + 1):
        second_half[day] = None
    
    for att in attendances:
        day = att.date.day
        if day <= 15:
            first_half[day] = att
        else:
            second_half[day] = att
    
    total_hours = sum(att.total_hours for att in attendances)
    
    context = {
        'view_user': user,
        'first_half': first_half,
        'second_half': second_half,
        'month': month,
        'year': year,
        'total_hours': total_hours,
        'month_name': date(year, month, 1).strftime('%B'),
    }
    
    return render(request, 'TestApp/admin_user_detail.html', context)


@login_required
def admin_edit_attendance(request, attendance_id):
    if not request.user.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('user_page')
    
    attendance = get_object_or_404(Attendance, id=attendance_id)
    
    if request.method == 'POST':
        form = AttendanceEditForm(request.POST, instance=attendance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Attendance record updated successfully')
            return redirect('admin_user_detail', user_id=attendance.user.id)
    else:
        form = AttendanceEditForm(instance=attendance)
    
    context = {
        'form': form,
        'attendance': attendance,
    }
    
    return render(request, 'TestApp/admin_edit_attendance.html', context)


@login_required
def admin_delete_attendance(request, attendance_id):
    if not request.user.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('user_page')
    
    attendance = get_object_or_404(Attendance, id=attendance_id)
    user_id = attendance.user.id
    attendance.delete()
    messages.success(request, 'Attendance record deleted successfully')
    
    return redirect('admin_user_detail', user_id=user_id)


@login_required
def admin_create_user(request):
    if not request.user.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('user_page')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully')
            return redirect('admin_page')
    else:
        form = UserCreationForm()
    
    return render(request, 'TestApp/admin_create_user.html', {'form': form})

