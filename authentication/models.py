# from django.contrib.auth.models import AbstractUser
# from django.db import models

# class User(AbstractUser):
#     ROLE_CHOICES = [
#         ('Admin', 'System Administrator'),
#         ('Company Management', 'Company Management'),
#         ('ProjectManager', 'Project Manager'),
#         ('TaskLeader', 'Task Leader'),
#         ('TaskMember', 'Task Member'),
#         ('Client', 'Project Client'),
#     ]
#     global_role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='TaskMember')

#     def __str__(self):
#         return f"{self.username} ({self.get_global_role_display()})"