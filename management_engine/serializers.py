from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .models import Project, Task, TaskComment

User = get_user_model()

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Inject live database status definitions directly into the JWT token payload
        token['global_role'] = user.global_role
        token['is_project_manager'] = user.is_project_manager
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        # Ensure the structural user profile mapping returns clean values immediately back to React
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'full_name': self.user.full_name,
            'global_role': self.user.global_role,
            'is_project_manager': self.user.is_project_manager
        }
        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'global_role']


class TaskCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.full_name')

    class Meta:
        model = TaskComment
        fields = ['id', 'task', 'author', 'author_name', 'content', 'created_at']


class TaskSerializer(serializers.ModelSerializer):
    # 🚀 CHANGED: Use nested read-only user attributes for layout data mapping
    leader_details = UserSerializer(source='leader', read_only=True)
    member_details = UserSerializer(source='members', many=True, read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'project', 'name', 'description', 'priority', 
            'leader', 'leader_details', 'members', 'member_details', 
            'fixed_start_date', 'duration_days', 'start_date', 'end_date', 
            'completion_status_percentage'
        ]


class ProjectSerializer(serializers.ModelSerializer):
    # Dynamic properties computed on your model methods layer
    completion_percentage = serializers.IntegerField(source='completion_status_percentage', read_only=True)
    
    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'client', 'manager', 'start_date', 'end_date', 'completion_percentage']