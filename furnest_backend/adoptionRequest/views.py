from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import AdoptionRequest, Animal
from .serializers import AdoptionRequestSerializer
from rest_framework.permissions import IsAuthenticated

class AdoptionRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        status_filter = request.query_params.get('status')
        
        if pk is not None:
            adoption_request = get_object_or_404(AdoptionRequest, pk=pk)
            serializer = AdoptionRequestSerializer(adoption_request)
            return Response(serializer.data, status=status.HTTP_200_OK)

        requests = AdoptionRequest.objects.all()
        
        if status_filter:
            requests = requests.filter(status=status_filter)
            
        serializer = AdoptionRequestSerializer(requests, many=True)
        return Response({"adoption_requests": serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        # Ajouter l'utilisateur authentifié directement à request.data
        request.data['user'] = request.user.id

        # Sérialiser les données d'adoption
        serializer = AdoptionRequestSerializer(data=request.data, context={'request': request})

        # Si les données sont valides, on enregistre la demande
        if serializer.is_valid():
            serializer.save()  # L'utilisateur est déjà inclus via request.data
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
     adoption_request = get_object_or_404(AdoptionRequest, pk=pk)
    
     # Mettre à jour manuellement si nécessaire
     if 'status' in request.data:
        adoption_request.status = request.data['status']
     
        serializer = AdoptionRequestSerializer(adoption_request, data=request.data, partial=True)
    
     if serializer.is_valid():
        adoption_request.save()  # Sauvegarde l'objet avec les données modifiées
        return Response(serializer.data, status=status.HTTP_200_OK)
    
     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        adoption_request = self.get_object(pk)
        adoption_request.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def get_object(self, pk):  #récupérer une demande d'adoption par son identifiant pk
        return get_object_or_404(AdoptionRequest, pk=pk)
