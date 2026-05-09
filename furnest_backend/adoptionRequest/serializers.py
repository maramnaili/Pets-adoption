from rest_framework import serializers
from .models import AdoptionRequest
from pets.models import Animal

class AdoptionRequestSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    pet_name = serializers.CharField(source='pet.name', read_only=True)
    pet_image = serializers.CharField(source='pet.image', read_only=True)  
    pet_species = serializers.CharField(source='pet.species', read_only=True)  
    pet_breed = serializers.CharField(source='pet.breed', read_only=True)
    pet_sex = serializers.CharField(source='pet.sex', read_only=True)
    pet_age = serializers.IntegerField(source='pet.age', read_only=True)

    class Meta:
        model = AdoptionRequest
        fields = ['id', 'user', 'user_username','user_email', 'pet', 'pet_name', 'pet_image', 'phone', 'experience', 'message', 'status', 'created_at',
                  'pet_species', 'pet_breed', 'pet_sex', 'pet_age']
        
         # status and created_at are read-only and cannot be modified directly
        read_only_fields = ['status', 'created_at']

    def create(self, validated_data):
        user = self.context['request'].user  # Récupère l'utilisateur à partir du contexte de la requête
        validated_data['user'] = user
        return super().create(validated_data)
