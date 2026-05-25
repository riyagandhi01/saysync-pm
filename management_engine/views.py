import uuid
from rest_framework import viewsets, generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.views import TokenObtainPairView
from django.db.models import Q

from .models import Project, Task, TaskComment, User
from .serializers import (
    ProjectSerializer, TaskSerializer, TaskCommentSerializer, 
    UserSerializer, CustomTokenObtainPairSerializer
)

# --- SECURITY SYSTEM CONTROL AND USER PROVISIONING VIEWS ---

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class AdminManagedRegisterView(APIView):
    """Endpoint for creating a new user."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if getattr(request.user, 'global_role', '') != 'Admin':
            raise PermissionDenied("Only System Administrators can create users.")

        username = request.data.get('username')
        email = request.data.get('email')
        full_name = request.data.get('full_name', '')
        global_role = request.data.get('global_role', 'TaskMember')

        if User.objects.filter(username=username).exists():
            return Response({"error": "This username is already taken."}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(email=email).exists():
            return Response({"error": "This email is already registered."}, status=status.HTTP_400_BAD_REQUEST)

        is_pm = True if global_role == 'ProjectManager' else False
        temp_password = "TemporarySecuredFallbackPassword123!"
        generated_token = uuid.uuid4()

        user = User.objects.create_user(
            username=username,
            email=email,
            password=temp_password,
            full_name=full_name,
            global_role=global_role,
            is_project_manager=is_pm,
            is_invited=True,
            invite_token=generated_token,
            is_active=True
        )

        invite_link = f"http://localhost:5173/?token={generated_token}"

        return Response({
            "success": "Account provisioned successfully.",
            "invite_link": invite_link
        }, status=status.HTTP_201_CREATED)


class AdminUserListView(generics.ListAPIView):
    """Returns an array listing of accounts to Admins and Project Managers for workflow assignment."""
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_queryset(self):
        user = self.request.user
        raw_role = getattr(user, 'global_role', '') or ''
        role = str(raw_role).strip().replace(" ", "").lower()
        
        # 🚀 RE-ENGINEERED ACCESS CONTROL: Allow Admins, Company Managers, and Project Managers
        is_management = role in ['admin', 'companymanagement', 'projectmanager'] or getattr(user, 'is_project_manager', False)
        
        if not is_management:
            raise PermissionDenied("Access restricted to Project Management and Administration personnel.")
            
        # Project Managers can see valid operational personnel, Admins see everyone
        return User.objects.all().order_by('-id')


class AdminUserDetailView(APIView):
    """Endpoint to EDIT and DELETE specific user identities."""
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        if getattr(request.user, 'global_role', '') != 'Admin':
            raise PermissionDenied("Access Violation: Operation restricted.")
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"error": "User profile not found."}, status=status.HTTP_404_NOT_FOUND)

        user.username = request.data.get('username', user.username)
        user.email = request.data.get('email', user.email)
        user.full_name = request.data.get('full_name', user.full_name)
        user.global_role = request.data.get('global_role', user.global_role)
        user.is_project_manager = True if user.global_role == 'ProjectManager' else False
        user.save()

        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        if getattr(request.user, 'global_role', '') != 'Admin':
            raise PermissionDenied("Access Violation: Operation restricted.")
        
        try:
            user = User.objects.get(pk=pk)
            if user == request.user:
                return Response({"error": "Safety Restriction: You cannot delete your own active Admin session account."}, status=status.HTTP_400_BAD_REQUEST)
            
            user.delete()
            return Response({"success": "User account permanently removed from PostgreSQL."}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User profile not found."}, status=status.HTTP_404_NOT_FOUND)

# --- WORKSPACE PIPELINE FUNCTION VIEWS ---

class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ProjectSerializer

    def get_queryset(self):
        user = self.request.user
        raw_role = getattr(user, 'global_role', '') or ''
        role = str(raw_role).strip().replace(" ", "").lower()
        
        if role in ['admin', 'companymanagement']:
            return Project.objects.all().order_by('-id')
        
        if role == 'client':
            return Project.objects.filter(client=user).order_by('-id')

        is_pm = (role == 'projectmanager' or getattr(user, 'is_project_manager', False))
        if is_pm:
            return Project.objects.filter(
                Q(manager=user) | 
                Q(tasks__leader=user) | 
                Q(tasks__members=user)
            ).distinct().order_by('-id')
            
        return Project.objects.filter(
            Q(tasks__leader=user) | Q(tasks__members=user)
        ).distinct().order_by('-id')

    def perform_create(self, serializer):
        serializer.save(manager=self.request.user)

class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer

    def get_queryset(self):
        user = self.request.user
        role = getattr(user, 'global_role', 'TaskMember')

        if role in ['Admin', 'Company Management']:
            return Task.objects.all()
        if role == 'Client':
            return Task.objects.filter(project__client=user)

        return Task.objects.filter(
            Q(project__manager=user) | Q(leader=user) | Q(members=user)
        ).distinct()

    def create(self, request, *args, **kwargs):
        if getattr(request.user, 'global_role', '') != 'ProjectManager':
            return Response({"detail": "Only Project Managers can append tasks."}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        user = request.user
        role = getattr(user, 'global_role', 'TaskMember')
        task = self.get_object()

        if role == 'ProjectManager' and task.project.manager == user:
            return super().update(request, *args, **kwargs)
        
        if task.leader == user:
            allowed_fields = {'completion_status_percentage'}
            if not set(request.data.keys()).issubset(allowed_fields):
                return Response({"detail": "Task Leaders are restricted to modifying completion percentage metrics."}, status=status.HTTP_403_FORBIDDEN)
            
            task.completion_status_percentage = request.data.get('completion_status_percentage', task.completion_status_percentage)
            task.save()
            return Response(TaskSerializer(task).data)
        
        return Response({"detail": "Write access verification rejected for this task item."}, status=status.HTTP_403_FORBIDDEN)


class TaskCommentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskCommentSerializer
    queryset = TaskComment.objects.all()

    def create(self, request, *args, **kwargs):
        user = request.user
        task_id = request.data.get('task')
        
        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return Response({"detail": "Target task not found."}, status=status.HTTP_404_NOT_FOUND)

        comment = TaskComment.objects.create(task=task, author=user, content=request.data.get('content'))
        return Response(TaskCommentSerializer(comment).data, status=status.HTTP_201_CREATED)
    

class CompleteInvitationOnboardingView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token_str = request.data.get('token')
        password = request.data.get('password')

        if not token_str or not password:
            return Response({"error": "Missing activation token or password parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(invite_token=token_str, is_invited=True)
        except (User.DoesNotExist, ValueError):
            return Response({"error": "This activation link is invalid, expired, or has already been used."}, status=status.HTTP_400_BAD_REQUEST)

        if len(password) < 8:
            return Response({"error": "Security Restriction: Password must be at least 8 characters long."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(password)
        user.is_invited = False
        user.invite_token = uuid.uuid4()
        user.save()

        return Response({"success": "Your account has been securely configured! You can now sign in using your username and new password."}, status=status.HTTP_200_OK)