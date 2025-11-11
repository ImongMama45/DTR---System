from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import datetime, timedelta

class User(AbstractUser):
    student_id = models.CharField(max_length=20, unique=True)
    is_admin = models.BooleanField(default=False)
    
    # Add related_name to avoid clashes
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='testapp_user_set',
        related_query_name='testapp_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='testapp_user_set',
        related_query_name='testapp_user',
    )
    
    def __str__(self):
        return f"{self.student_id} - {self.get_full_name()}"
    
    class Meta:
        db_table = 'testapp_user'  # Changed from 'dtr_user'
        swappable = 'AUTH_USER_MODEL'  # Add this line - IMPORTANT!


class Attendance(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    am_in = models.TimeField(null=True, blank=True)
    am_out = models.TimeField(null=True, blank=True)
    pm_in = models.TimeField(null=True, blank=True)
    pm_out = models.TimeField(null=True, blank=True)
    total_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'attendance'
        unique_together = ['user', 'date']
        ordering = ['date']
    
    def __str__(self):
        return f"{self.user.student_id} - {self.date}"
    
    def calculate_total_hours(self):
        """Calculate total worked hours for the day"""
        total = 0
        
        if self.am_in and self.am_out:
            am_start = datetime.combine(self.date, self.am_in)
            am_end = datetime.combine(self.date, self.am_out)
            am_hours = (am_end - am_start).total_seconds() / 3600
            total += am_hours
        
        if self.pm_in and self.pm_out:
            pm_start = datetime.combine(self.date, self.pm_in)
            pm_end = datetime.combine(self.date, self.pm_out)
            pm_hours = (pm_end - pm_start).total_seconds() / 3600
            total += pm_hours
        
        self.total_hours = round(total, 2)
        return self.total_hours
    
    def save(self, *args, **kwargs):
        self.calculate_total_hours()
        super().save(*args, **kwargs)