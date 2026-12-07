from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Videojuego, Genero, Plataforma, Desarrolladora
from .serializers import (
    VideojuegoSerializer, GeneroSerializer,
    PlataformaSerializer, DesarrolladoraSerializer
)


class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer


class PlataformaViewSet(viewsets.ModelViewSet):
    queryset = Plataforma.objects.all()
    serializer_class = PlataformaSerializer


class DesarrolladoraViewSet(viewsets.ModelViewSet):
    queryset = Desarrolladora.objects.all()
    serializer_class = DesarrolladoraSerializer


class VideojuegoViewSet(viewsets.ModelViewSet):
    queryset = Videojuego.objects.all()
    serializer_class = VideojuegoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly] # <-- Regla clave

    # Opcional: Filtrar para que los clientes no vean los inactivos
    def get_queryset(self):
        queryset = Videojuego.objects.all()
        # Si es un cliente (no autenticado), solo ve los activos
        if not self.request.user.is_staff:
            return queryset.filter(activo=True)
        return queryset