import os
from django.shortcuts import render, redirect
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from .youtube_service import YouTubeService
from .models import Video
import google_auth_oauthlib.flow
from google.oauth2.credentials import Credentials

def inicio(request):
    videos = []
    query = request.GET.get('q')
    if query:
        service = YouTubeService()
        videos = service.buscar_videos(query)
    return render(request, 'videos/inicio.html', {'videos': videos, 'query': query})

def detalle_video(request, video_id):
    service = YouTubeService()
    detalles = service.obtener_detalles(video_id)
    
    if request.method == "POST" and detalles:
        Video.objects.get_or_create(
            youtube_id=video_id,
            defaults={
                'titulo': detalles['snippet']['title'],
                'thumbnail_url': detalles['snippet']['thumbnails']['high']['url'],
                'descripcion': detalles['snippet']['description']
            }
        )
        return redirect('mis_videos')
    return render(request, 'videos/detalle_video.html', {'video': detalles, 'video_id': video_id})

def mis_videos(request):
    videos = Video.objects.all().order_by('-fecha_publicacion')
    return render(request, 'videos/mis_videos.html', {'videos': videos})

def oauth_login(request):
    flow = google_auth_oauthlib.flow.Flow.from_client_config(
        {"web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }}, scopes=settings.YOUTUBE_SCOPES)
    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
    auth_url, state = flow.authorization_url(access_type='offline')
    request.session['state'] = state
    return redirect(auth_url)

def oauth_callback(request):
    state = request.session.get('state')
    flow = google_auth_oauthlib.flow.Flow.from_client_config(
        {"web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }}, scopes=settings.YOUTUBE_SCOPES, state=state)
    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
    flow.fetch_token(authorization_response=request.build_absolute_uri())
    creds = flow.credentials
    request.session['credentials'] = {
        'token': creds.token, 'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri, 'client_id': creds.client_id,
        'client_secret': creds.client_secret, 'scopes': creds.scopes
    }
    return redirect('subir_video')

def subir_video(request):
    if not request.session.get('credentials'):
        return redirect('oauth_login')
    
    mensaje = None
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        desc = request.POST.get('descripcion')
        video_file = request.FILES.get('video')

        if video_file and titulo:
            fs = FileSystemStorage()
            filename = fs.save(video_file.name, video_file)
            path = fs.path(filename)
            try:
                creds = Credentials(**request.session['credentials'])
                service = YouTubeService(credentials=creds)
                res = service.subir_video(path, titulo, desc)
                if res and 'id' in res:
                    mensaje = f"✅ Subido! ID: {res['id']}"
                else: mensaje = "❌ Error en API"
            except Exception as e: mensaje = f"❌ Error: {e}"
            finally: 
                if os.path.exists(path): os.remove(path)
    
    return render(request, 'videos/subir_video.html', {'mensaje': mensaje})
