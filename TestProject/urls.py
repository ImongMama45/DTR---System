"""
URL Configuration for dtr_project
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('TestApp.urls')),
]

