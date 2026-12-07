from django.contrib import admin
from .models import Videojuego, Genero, Plataforma, Desarrolladora

admin.site.register(Videojuego)
admin.site.register(Genero)
admin.site.register(Plataforma)
admin.site.register(Desarrolladora)