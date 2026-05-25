from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    CompleteInvitationOnboardingView, ProjectViewSet, TaskViewSet, TaskCommentViewSet,
    CustomTokenObtainPairView, AdminManagedRegisterView, AdminUserListView, AdminUserDetailView
)

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'task-comments', TaskCommentViewSet, basename='task-comment')

urlpatterns = [
    # Router viewset CRUD endpoints
    path('', include(router.urls)),

    # Identity, Authentication & User Provisioning Matrix
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # 🚀 ADD THIS LINE BELOW - It maps the general list endpoint that React is looking for!
    path('auth/users/', AdminUserListView.as_view(), name='admin-user-list'),
    
    # Individual Detail Endpoint (Edit/Delete)
    path('auth/users/<int:pk>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    
    # Creation Endpoint
    path('auth/register-managed/', AdminManagedRegisterView.as_view(), name='admin-create-user'),
    # Append this URL row inside your management_engine/urls.py 'urlpatterns' list:

    path('auth/complete-onboarding/', CompleteInvitationOnboardingView.as_view(), name='complete-onboarding'),
]