# from rest_framework import status
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from rest_framework.permissions import AllowAny
# from .serializers import UserRegistrationSerializer
# from rest_framework import generics, status
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.exceptions import PermissionDenied
# from django.shortcuts import get_object_or_404
# from .models import User
# from rest_framework_simplejwt.views import TokenObtainPairView
# from .serializers import UserSerializer # Ensure you import your serializer
# from .serializers import CustomTokenObtainPairSerializer


# class AdminInviteUserView(generics.CreateAPIView):
#     permission_classes = [IsAuthenticated]
    
#     # 🔄 FIXED: This MUST be placed right here at the class level!
#     serializer_class = UserSerializer 

#     def create(self, request, *args, **kwargs):
#         # Enforce Admin security checks manually
#         if request.user.global_role != 'Admin':
#             raise PermissionDenied("Only System Admins can issue organizational invites.")
            
#         email = request.data.get('email')
#         global_role = request.data.get('global_role', 'Common')
#         is_pm = request.data.get('is_project_manager', False)
#         full_name = request.data.get('full_name', '')

#         if not email:
#             return Response({"error": "An email address is required."}, status=status.HTTP_400_BAD_REQUEST)

#         # Build out the unique placeholder user profile account shell
#         placeholder_username = f"invited_{email.split('@')[0]}"
        
#         # Prevent inviting an email that already exists
#         if User.objects.filter(email=email).exists():
#             return Response({"error": "A user with this email already exists."}, status=status.HTTP_400_BAD_REQUEST)

#         user = User.objects.create(
#             username=placeholder_username,
#             email=email,
#             full_name=full_name,
#             global_role=global_role,
#             is_project_manager=is_pm,
#             is_invited=True,
#             is_active=False # Kept locked down until password activation link is used
#         )
        
#         # Output the invitation link tracking details to the console log window
#         print(f"\n🚀 --- INVITATION LINK GENERATED ---")
#         print(f"URL: http://localhost:5173/accept-invite/{user.invite_token}\n")

#         serializer = self.get_serializer(user)
#         return Response(serializer.data, status=status.HTTP_201_CREATED)

# class AcceptInvitationView(generics.GenericAPIView):
#     permission_classes = [] # Publicly accessible link for new hires

#     def post(self, request, *args, **kwargs):
#         token = request.data.get('token')
#         username = request.data.get('username')
#         password = request.data.get('password')

#         user = get_object_or_404(User, invite_token=token, is_invited=True)
        
#         # Check if username is already taken by someone else
#         if User.objects.filter(username=username).exists():
#             return Response({"error": "This username is already taken."}, status=status.HTTP_400_BAD_REQUEST)

#         # Finalize registration parameters
#         user.username = username
#         user.set_password(password)
#         user.is_invited = False
#         user.is_active = True # Unlocks full ecosystem access
#         user.save()

#         return Response({"success": "Account successfully activated! You can now log into the portal."}, status=status.HTTP_200_OK)

# class RegisterView(APIView):
#     permission_classes = [AllowAny]  # Anyone can hit this endpoint to sign up

#     def post(self, request):
#         serializer = UserRegistrationSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(
#                 {"message": "User registered successfully!"}, 
#                 status=status.HTTP_201_CREATED
#             )
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
# class CustomTokenObtainPairView(TokenObtainPairView):
#     serializer_class = CustomTokenObtainPairSerializer