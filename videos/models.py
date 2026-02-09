from django.db import models

class Video(models.Model):
    youtube_id = models.CharField(max_length=100, unique=True)
    titulo = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    thumbnail_url = models.URLField()
    fecha_publicacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo
