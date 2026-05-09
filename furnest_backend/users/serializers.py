from rest_framework import serializers
from .models import CustomUser
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.hashers import make_password


class CustomUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)  #write_only pour ne soit pas renvoyé dans la réponse

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'role', 'created_at', 'password']

    def update(self, instance, validated_data):
        # If the password is being updated, hash it before saving
        password = validated_data.pop('password', None)
        if password:
            instance.password = make_password(password)  # Hash the password before saving
        
        # Now update other fields
        return super().update(instance, validated_data)



class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)  

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password', 'role']

    def create(self, validated_data):
        email = validated_data.get('email')
        # Vérification de l'unicité de l'email
        if CustomUser.objects.filter(email=email).exists():
            raise serializers.ValidationError("Cet email est déjà utilisé.")
        validated_data['role'] = 'user'
        password = validated_data.pop('password')
        user = CustomUser.objects.create(**validated_data)
        user.set_password(password)  # Hache le mot de passe avant de l'enregistrer
        user.save()
        return user
    
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Injecte le rôle directement dans le token JWT
        token['role'] = user.role  

        return token
    def validate(self, attrs):
        data = super().validate(attrs)

        # Ajouter le rôle de l'utilisateur au token
        user = self.user
        data['role'] = user.role  # Ajoutez le rôle de l'utilisateur au token

        return data