from django.urls import path
from . import views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('time-in-out/', views.time_in_out_view, name='time_in_out'),
    path('user/', views.user_page, name='user_page'),
    path('admin-panel/', views.admin_page, name='admin_page'),
    path('admin-panel/user/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),  # Changed
    path('admin-panel/attendance/<int:attendance_id>/edit/', views.admin_edit_attendance, name='admin_edit_attendance'),  # Changed
    path('admin-panel/attendance/<int:attendance_id>/delete/', views.admin_delete_attendance, name='admin_delete_attendance'),  # Changed
    path('admin-panel/create-user/', views.admin_create_user, name='admin_create_user'),  # Changed
]