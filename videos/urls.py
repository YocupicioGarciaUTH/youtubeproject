from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('video/<str:video_id>/', views.detalle_video, name='detalle_video'),
    path('mis-videos/', views.mis_videos, name='mis_videos'),
    path('oauth/login/', views.oauth_login, name='oauth_login'),
    path('oauth/callback/', views.oauth_callback, name='oauth_callback'),
    path('subir/', views.subir_video, name='subir_video'),
]
