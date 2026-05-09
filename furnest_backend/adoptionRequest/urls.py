from django.urls import path
from . import views


urlpatterns = [
    path('', views.AdoptionRequestView.as_view(), name='pets'),
    path('new', views.AdoptionRequestView.as_view()),
    path('<int:pk>', views.AdoptionRequestView.as_view()),
    path('<int:pk>/delete', views.AdoptionRequestView.as_view()),
    path('<int:pk>/update', views.AdoptionRequestView.as_view()),
    
]
