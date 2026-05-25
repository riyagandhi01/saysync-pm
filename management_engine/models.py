import datetime
import uuid
from django.conf import settings
from django.db import models
from django.db.models import Avg
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = [
        ('Admin', 'System Administrator'),
        ('Company Management', 'Company Management'),
        ('ProjectManager', 'Project Manager'),
        ('TaskMember', 'Task Member'),  # Regular team member accounts
        ('Client', 'Project Client'),
    ]
    global_role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='TaskMember')
    full_name = models.CharField(max_length=255, blank=True)
    is_project_manager = models.BooleanField(default=False)
    
    # Invitation System Fallbacks (Kept for compatibility layers)
    is_invited = models.BooleanField(default=False)
    invite_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    def __str__(self):
        return f"{self.username} ({self.get_global_role_display()})"


class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='client_projects')
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_projects')

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    completion_status_percentage = models.IntegerField(default=0)

    def calculate_metrics(self):
        tasks = self.tasks.all()
        if not tasks.exists():
            # Keep dates intact or set to safe defaults without clearing database visibility
            self.completion_status_percentage = 0
            Project.objects.filter(id=self.id).update(
                completion_status_percentage=0
            )
        else:
            valid_starts = [t.start_date for t in tasks if t.start_date]
            valid_ends = [t.end_date for t in tasks if t.end_date]
            
            self.start_date = min(valid_starts) if valid_starts else None
            self.end_date = max(valid_ends) if valid_ends else None
            
            avg_completion = tasks.aggregate(Avg('completion_status_percentage'))['completion_status_percentage__avg']
            self.completion_status_percentage = int(avg_completion) if avg_completion is not None else 0
        
            Project.objects.filter(id=self.id).update(
                start_date=self.start_date,
                end_date=self.end_date,
                completion_status_percentage=self.completion_status_percentage
            )

    def __str__(self):
        return self.name


class ProjectMembership(models.Model):
    WORKSPACE_ROLE_CHOICES = [
        ('Task Leader', 'Task Leader'),
        ('Task Member', 'Task Member'),
        ('Client', 'Project Client'),
    ]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='project_assignments')
    project_role = models.CharField(max_length=20, choices=WORKSPACE_ROLE_CHOICES)

    class Meta:
        unique_together = ('project', 'user')


class Task(models.Model):
    PRIORITY_CHOICES = [('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    
    leader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='led_tasks')
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='joined_tasks')
    
    dependencies = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='dependent_tasks')
    fixed_start_date = models.DateField(null=True, blank=True)
    duration_days = models.IntegerField(default=1)
    completion_status_percentage = models.IntegerField(default=0)

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    def update_schedule(self):
        if self.dependencies.exists():
            dep_end_dates = [dep.end_date for dep in self.dependencies.all() if dep.end_date]
            self.start_date = max(dep_end_dates) if dep_end_dates else self.fixed_start_date
        else:
            self.start_date = self.fixed_start_date

        if self.start_date:
            self.end_date = self.start_date + datetime.timedelta(days=self.duration_days)
        else:
            self.end_date = None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.update_schedule()
        Task.objects.filter(id=self.id).update(start_date=self.start_date, end_date=self.end_date)
        if self.project:
            self.project.calculate_metrics()


class TaskComment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='task_comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)