from collections import Counter
import os
import pickle
from django.http import JsonResponse
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Animal, Like
from .serializers import AnimalSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
import traceback
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import LabelEncoder
import numpy as np
import pandas as pd
from django.conf import settings
from pymongo import MongoClient
import joblib
from sklearn.preprocessing import LabelEncoder


class AnimalListView(APIView):
    
   #permission_classes = [IsAuthenticated]
   parser_classes = [MultiPartParser, FormParser]


   def get(self, request, pk=None):
        if pk is None:
            pets = Animal.objects.all()
            serializer = AnimalSerializer(pets, many=True)
            print(f"Serialized data: {serializer.data}")
            return Response({"pets": serializer.data}, status=status.HTTP_200_OK)
        else:
            pet = get_object_or_404(Animal, pk=pk)
            serializer = AnimalSerializer(pet)
            return Response(serializer.data, status=status.HTTP_200_OK)


   def post(self, request):
    data = request.data.copy()  
    data['added_by'] = request.user.id  # Ajoute l'utilisateur connecté

    serializer = AnimalSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

   def put(self, request, pk):
        pet = self.get_object(pk)
        serializer = AnimalSerializer(pet, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


   def delete(self, request, pk):
        pet = self.get_object(pk)
        pet.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



   def get_object(self, pk):
        return get_object_or_404(Animal, pk=pk)
   

class AnimalApprovalView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pets = Animal.objects.filter(added_by=request.user)
        serializer = AnimalSerializer(pets, many=True)
        return Response(serializer.data)
    
    def post(self, request, pk, action):
        pet = get_object_or_404(Animal, pk=pk)

        if action == 'approve':
            pet.is_approved = True
            pet.available = True
            pet.save()
            return Response({"message": "Pet approved successfully"}, status=status.HTTP_200_OK)
        elif action == 'reject':
            pet.delete()
            return Response({"message": "Pet rejected and deleted successfully"}, status=status.HTTP_200_OK)
        else:
            return Response({"message": "Invalid action"}, status=status.HTTP_400_BAD_REQUEST)



        
class AddLikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        pet_id = request.data.get('pet')
        print(f"Received pet_id: {pet_id}")  

        if not pet_id:
            return Response({"error": "Pet ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        pet = Animal.objects.filter(id=pet_id).first()
        if not pet:
            return Response({"error": "Pet not found"}, status=status.HTTP_404_NOT_FOUND)

        # Check if the user has already liked the pet
        if Like.objects.filter(user=request.user, pet=pet).exists():
            return Response({"error": "You already liked this pet"}, status=status.HTTP_400_BAD_REQUEST)

        # Add like
        like = Like.objects.create(user=request.user, pet=pet)
        print(f"Like created for user {request.user} on pet {pet.id}")  # Vérifiez si le like est créé
        return Response({"message": "Pet liked successfully"}, status=status.HTTP_201_CREATED)



class RemoveLikeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pet_id):
        try:
            # Récupérer le Like correspondant à l'utilisateur et au pet
            like_qs = Like.objects.filter(pet_id=pet_id, user=request.user)

            if not like_qs.exists():
                return Response({"error": "Like not found."}, status=status.HTTP_404_NOT_FOUND)

            # Supprimer tous les likes correspondants 
            like_qs.delete()
            return Response({"message": "Pet removed from favourites."}, status=status.HTTP_204_NO_CONTENT)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class FavouritePetsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            likes = Like.objects.filter(user=request.user).select_related('pet')  #retrieving related pet objects in a single query
            pets = [like.pet for like in likes]

            if not pets:
                return Response({"message": "You have not liked any pets yet."}, status=404)

            serializer = AnimalSerializer(pets, many=True)
            return Response(serializer.data, status=200)
        
        except Like.DoesNotExist:
            return Response({"message": "No likes found for the user."}, status=404)
    





#Recommendation 

class AnimalRecommendationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Récupérer les animaux likés par l'utilisateur connecté
        liked_pets = Like.objects.filter(user=request.user).select_related('pet')
        pets = [like.pet for like in liked_pets]

        if not pets:
            return Response({"message": "You have not liked any pets yet."}, status=404)

        # Extraire les caractéristiques des animaux likés
        pet_data = []
        species_encoder = LabelEncoder()
        breed_encoder = LabelEncoder()

        # Encoder les espèces et races globalement
        #fit() permet d'analyser toutes les espèces 
        # et races uniques présentes dans le modèle Animal et de leur attribuer un identifiant numérique.

        species_encoder.fit([pet.species for pet in Animal.objects.all()])
        breed_encoder.fit([pet.breed for pet in Animal.objects.all()])

        for pet in pets:
            species = species_encoder.transform([pet.species])[0] #transform en variable numerique
            breed = breed_encoder.transform([pet.breed])[0]
            age = pet.age
            sex = 1 if pet.sex == 'female' else 0
            pet_data.append([species, breed, age, sex])

        pet_vectors = np.array(pet_data)

       # Déterminer les espèces préférées de l'utilisateur (basé sur les likes)
        preferred_species = list(set([pet.species for pet in pets]))

        # Filtrer uniquement les animaux de la même espèce
        all_pets = Animal.objects.exclude(id__in=[pet.id for pet in pets]).filter(species__in=preferred_species)

        all_pet_vectors = []
        all_pet_ids = []

        for pet in all_pets:
            try:
                species = species_encoder.transform([pet.species])[0]
                breed = breed_encoder.transform([pet.breed])[0]
            except ValueError:
                # Ignorer les animaux ayant des espèces ou races inconnues
                continue
            age = pet.age
            sex = 1 if pet.sex == 'female' else 0
            all_pet_vectors.append([species, breed, age, sex])
            all_pet_ids.append(pet.id)

        if not all_pet_vectors:
            return Response({"message": "No pets available for recommendation."}, status=404)

        all_pet_vectors = np.array(all_pet_vectors)

        similarities = cosine_similarity(pet_vectors, all_pet_vectors)
        similar_pet_indices = np.argsort(similarities.mean(axis=0))[::-1][:5]

        # Obtenir les IDs correspondants
        recommended_pet_ids = [all_pet_ids[int(i)] for i in similar_pet_indices]

        recommended_pets = Animal.objects.filter(id__in=recommended_pet_ids)
        serializer = AnimalSerializer(recommended_pets, many=True)
        return Response({"recommended_pets": serializer.data}, status=200)