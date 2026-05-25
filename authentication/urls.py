# from django.urls import path
# from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
# from .views import AcceptInvitationView, AdminInviteUserView, CustomTokenObtainPairView, RegisterView

# urlpatterns = [
#     # Sign Up endpoint
#     path('register/', RegisterView.as_view(), name='auth_register'),
    
#     # Log In endpoint (SimpleJWT automatically extracts user credentials and issues tokens)
#     path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    
#     # Token Refresh endpoint (used later by React when the login session expires)
#     path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
#     path('admin/invite-user/', AdminInviteUserView.as_view(), name='admin-invite'),
#     path('accept-invitation/', AcceptInvitationView.as_view(), name='accept-invite'),
# ]