from django.urls import path
from . import views


urlpatterns = [
    path('', views.AnimalListView.as_view(), name='pets'),
    path('new', views.AnimalListView.as_view()),
    path('<int:pk>', views.AnimalListView.as_view()),
    path('<int:pk>/delete', views.AnimalListView.as_view()),
    path('<int:pk>/update', views.AnimalListView.as_view()),
    path('<int:pk>/approval/<str:action>', views.AnimalApprovalView.as_view(), name='animal-approval'),
    path('my-posted-pets', views.AnimalApprovalView.as_view(), name='my_posted_pets'),

    path('likes', views.AddLikeView.as_view(), name='add-like'),
    path('<int:pet_id>/like', views.RemoveLikeView.as_view(), name='toggle-like'),
    path('favourites', views.FavouritePetsView.as_view(), name='favourites'),


    path('recommendations', views.AnimalRecommendationView.as_view(), name='recommendations'),

]
