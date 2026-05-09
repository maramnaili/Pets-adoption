from django.urls import path

from . import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


urlpatterns = [
    path('profile/', views.CustomUserListView.as_view(), name='user-profile'),
    path('create/', views.UserCreateView.as_view(), name='user-create'),

     # JWT endpoints
    path('api/token', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
    

]
