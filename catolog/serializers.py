import base64
import requests
from django.conf import settings
from rest_framework import serializers
from .models import Videojuego, Genero, Plataforma, Desarrolladora


class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = '__all__'

    def validate_nombre(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("El nombre del género debe tener al menos 2 caracteres.")
        if len(value) > 50:
            raise serializers.ValidationError("El nombre del género no puede exceder 50 caracteres.")
        return value.strip()


class PlataformaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plataforma
        fields = '__all__'

    def validate_nombre(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("El nombre de la plataforma debe tener al menos 2 caracteres.")
        if len(value) > 50:
            raise serializers.ValidationError("El nombre de la plataforma no puede exceder 50 caracteres.")
        return value.strip()


class DesarrolladoraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Desarrolladora
        fields = '__all__'

    def validate_nombre(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("El nombre de la desarrolladora debe tener al menos 2 caracteres.")
        if len(value) > 100:
            raise serializers.ValidationError("El nombre de la desarrolladora no puede exceder 100 caracteres.")
        return value.strip()

    def validate_pais(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("El país debe tener al menos 2 caracteres.")
        if len(value) > 50:
            raise serializers.ValidationError("El país no puede exceder 50 caracteres.")
        if any(char.isdigit() for char in value):
            raise serializers.ValidationError("El país no puede contener números.")
        return value.strip()


class VideojuegoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Videojuego
        fields = '__all__'
        extra_kwargs = {
            'titulo': {
                'label': 'Título',
                'error_messages': {
                    'blank': 'Por favor, ingrese el título del videojuego.',
                    'required': 'El título es un campo obligatorio.',
                    'max_length': 'El título no puede superar los 150 caracteres.'
                }
            },
            'anio_lanzamiento': {
                'label': 'Año de lanzamiento',
                'error_messages': {
                    'invalid': 'Por favor, ingrese un año válido (solo números enteros).',
                    'required': 'El año de lanzamiento es obligatorio.',
                    'null': 'El año de lanzamiento no puede estar vacío.'
                }
            },
            'precio': {
                'label': 'Precio (MXN)',
                'error_messages': {
                    'invalid': 'Ingrese un precio válido (ej. 800.00).',
                    'required': 'El precio es obligatorio.',
                    'max_digits': 'El precio es demasiado alto. Verifique la cantidad.',
                    'max_decimal_places': 'El precio solo puede tener 2 decimales.',
                    'max_whole_digits': 'El precio excede el límite permitido.'
                }
            },
            'genero': {
                'label': 'Géneros',
                'error_messages': {
                    'null': 'Por favor, seleccione al menos un género.',
                    'required': 'El género es obligatorio.'
                }
            },
            'plataforma': {
                'label': 'Plataforma',
                'error_messages': {
                    'null': 'Por favor, seleccione una plataforma.',
                    'required': 'La plataforma es obligatoria.'
                }
            },
            'desarrolladora': {
                'label': 'Desarrolladora',
                'error_messages': {
                    'null': 'Por favor, seleccione una desarrolladora.',
                    'required': 'La desarrolladora es obligatoria.'
                }
            },
            'portada': {'required': False, 'allow_null': True},
            'activo': {'required': False}
        }

    # ---------- Validaciones campo por campo ----------

    def validate_titulo(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("El título es demasiado corto. Ingrese al menos 2 letras.")
        if len(value) > 150:
            raise serializers.ValidationError("El título es muy largo. Máximo 150 caracteres.")
        if value.isdigit():
            raise serializers.ValidationError("El título no puede ser solo números.")
        return value

    def validate_anio_lanzamiento(self, value):
        if not isinstance(value, int):
            raise serializers.ValidationError("El año debe ser un número entero.")
        if value < 1950 or value > 2026:
            raise serializers.ValidationError("Año inválido. Debe estar entre 1950 y 2026.")
        return value

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError("El precio debe ser mayor a 0 MXN.")
        if value > 3000:
            raise serializers.ValidationError("El precio no puede exceder 3000 MXN.")
        return value

    def validate_genero(self, value):
        if not value or len(value.strip()) == 0:
            raise serializers.ValidationError("Debe seleccionar al menos un género.")
        return value

    # ---------- Validación cruzada ----------

    def validate(self, data):
        anio = data.get('anio_lanzamiento')
        precio = data.get('precio')
        if anio is not None and precio is not None:
            if anio < 2000 and precio > 1200:
                raise serializers.ValidationError(
                    "Un juego anterior al año 2000 no debería costar más de 1200 MXN."
                )
            if anio > 2026:
                raise serializers.ValidationError("No puedes registrar juegos del futuro.")
        return data

    # ---------- Lógica de ImgBB ----------

    def subir_a_imgbb(self, archivo_imagen):
        """Sube la imagen a ImgBB y devuelve la URL."""
        url = "https://api.imgbb.com/1/upload"
        # ImgBB espera la imagen en base64
        imagen_b64 = base64.b64encode(archivo_imagen.read()).decode('utf-8')
        payload = {
            "key": settings.IMGBB_API_KEY,
            "image": imagen_b64,
        }
        try:
            response = requests.post(url, data=payload)
            response.raise_for_status()
            return response.json()["data"]["url"]
        except Exception as e:
            print(f"Error subiendo a ImgBB: {e}")
            return None

    def create(self, validated_data):
        # Extraemos el archivo de imagen si viene en la petición (FormData)
        archivo = self.initial_data.get('portada') 
        if archivo and not isinstance(archivo, str):
            url_imagen = self.subir_a_imgbb(archivo)
            if url_imagen:
                validated_data['portada'] = url_imagen
            else:
                validated_data['portada'] = None
        return super().create(validated_data)

    def update(self, instance, validated_data):
        archivo = self.initial_data.get('portada')
        if archivo and not isinstance(archivo, str):
            url_imagen = self.subir_a_imgbb(archivo)
            if url_imagen:
                validated_data['portada'] = url_imagen
        return super().update(instance, validated_data)