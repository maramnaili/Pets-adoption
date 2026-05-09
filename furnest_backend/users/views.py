from pets.models import Animal
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.permissions import IsAuthenticated


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CustomUser
from .serializers import CustomUserSerializer, UserCreateSerializer

class CustomUserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user  # Get the logged-in user
        serializer = CustomUserSerializer(user)
        return Response(serializer.data)

    def put(self, request):
        user = request.user  
        data = request.data

        if 'password' in data and data['password']:
            user.set_password(data['password']) #hash password
            del data['password']  # Remove the password from data so it isn't serialized again

        # Update the user data with the rest of the provided fields
        serializer = CustomUserSerializer(user, data=data, partial=True)

        if serializer.is_valid():
            user.save()  
            # Generate a new token if the password was updated
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            return Response({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,  
                'access': access_token,
                'refresh': str(refresh),
                'detail': 'Utilisateur mis à jour avec succès'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class UserCreateView(APIView):
    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()  # Create user and hash password
            refresh = RefreshToken.for_user(user)  # Create refresh and access tokens
            access_token = str(refresh.access_token)
            print(f"User Role: {user.role}") 
            return Response({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,  # Include the role
                'access': access_token,
                'refresh': str(refresh),
                'detail': 'Utilisateur créé avec succès'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class CustomTokenObtainPairView(TokenObtainPairView):  #utiliser le serializer personnalisé au lieu de celui par défaut
    def get_serializer_class(self):
        from users.serializers import CustomTokenObtainPairSerializer 
        return CustomTokenObtainPairSerializer 
    







