from django.db import models
from users.models import CustomUser
from pets.models import Animal

class AdoptionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    pet = models.ForeignKey(Animal, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)  
    experience = models.CharField(max_length=255)  
    message = models.TextField(blank=True)  
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.pet.name} ({self.status})"
