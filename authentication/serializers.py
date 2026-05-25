# # 📑 C:\riya\saysync-pm\authentication\serializers.py
# from rest_framework import serializers
# from .models import User
# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

# # 🔄 ADD THIS: This is what your view is failing to find!
# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ['id', 'username', 'email', 'full_name', 'global_role', 'is_project_manager', 'is_invited']


# # (Keep your registration or other serializers below this line if you have them)
# class UserRegistrationSerializer(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True)

#     class Meta:
#         model = User
#         fields = ['id', 'username', 'email', 'password', 'full_name', 'global_role', 'is_project_manager']

#     def create(self, validated_data):
#         user = User.objects.create_user(
#             username=validated_data['username'],
#             email=validated_data.get('email', ''),
#             full_name=validated_data.get('full_name', ''),
#             global_role=validated_data.get('global_role', 'Common'),
#             is_project_manager=validated_data.get('is_project_manager', False)
#         )
#         user.set_password(validated_data['password'])
#         user.save()
#         return user
    
# class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
#     def validate(self, attrs):
#         data = super().validate(attrs)
        
#         # Inject custom user details dictionary straight into the response payload
#         data['user'] = {
#             'id': self.user.id,
#             'username': self.user.username,
#             'email': self.user.email,
#             'global_role': self.user.global_role,
#             'is_project_manager': self.user.is_project_manager,
#         }
#         return data