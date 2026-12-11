from django.db import models

class Genero(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Género"
        verbose_name_plural = "Géneros"


class Plataforma(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Plataforma"
        verbose_name_plural = "Plataformas"


class Desarrolladora(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    pais = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Desarrolladora"
        verbose_name_plural = "Desarrolladoras"


class Videojuego(models.Model):
    titulo = models.CharField(max_length=150, verbose_name="Título")
    descripcion = models.TextField(max_length=1000, blank=True, null=True, verbose_name="Descripción")
    anio_lanzamiento = models.IntegerField(verbose_name="Año de lanzamiento")
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio (MXN)")
    
    # Estos campos deben ser de texto para guardar los nombres
    genero = models.CharField(max_length=255, verbose_name="Géneros")
    plataforma = models.CharField(max_length=100, verbose_name="Plataforma")
    desarrolladora = models.CharField(max_length=150, verbose_name="Desarrolladora")
    
    # ¡ESTE ES EL CAMBIO CLAVE! 
    portada = models.URLField(max_length=500, null=True, blank=True, verbose_name="Portada del juego (URL)")
    
    activo = models.BooleanField(default=True, verbose_name="¿Visible en catálogo?")

    def __str__(self):
        return self.titulo

    class Meta:
        verbose_name = "Videojuego"
        verbose_name_plural = "Videojuegos"
