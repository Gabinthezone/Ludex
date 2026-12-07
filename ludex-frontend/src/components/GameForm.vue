<script setup>
import { ref, onMounted, watch } from 'vue'
import api from '../services/api'

const props = defineProps({
  juegoEditar: Object
})
const emit = defineEmits(['guardado', 'cancelado'])

const form = ref({
  titulo: '', 
  anio_lanzamiento: null, 
  precio: null,
  genero: [], // Array de strings: ["Acción", "RPG"]
  plataforma: '', 
  desarrolladora: '', 
  activo: true
})

const generos = ref([])
const plataformas = ref([])
const desarrolladoras = ref([])
const errores = ref({})
const mensajeExito = ref('')
const imagenArchivo = ref(null)
const nombreArchivo = ref('Ningún archivo seleccionado')

const generoSeleccionadoDropdown = ref('')


function notificar(mensaje, tipo = 'error') {
  window.dispatchEvent(new CustomEvent('mostrar-toast', { 
    detail: { mensaje, tipo } 
  }))
}


async function cargarCatalogos() {
  try {
    const [g, p, d] = await Promise.all([
      api.get('/generos/'), 
      api.get('/plataformas/'), 
      api.get('/desarrolladoras/')
    ])
    generos.value = g.data
    plataformas.value = p.data
    desarrolladoras.value = d.data
  } catch (error) { 
    errores.value = { general: ['Error al cargar catálogos.'] } 
  }
}

watch(() => props.juegoEditar, (nuevoJuego) => {
  if (nuevoJuego) {
    // Si viene de editar, separamos el texto "Acción, RPG" en un array
    const generosArray = nuevoJuego.genero ? nuevoJuego.genero.split(',').map(s => s.trim()) : []
    
    form.value = { 
      titulo: nuevoJuego.titulo, 
      anio_lanzamiento: nuevoJuego.anio_lanzamiento,
      precio: nuevoJuego.precio, 
      genero: generosArray,
      plataforma: nuevoJuego.plataforma, 
      desarrolladora: nuevoJuego.desarrolladora,
      activo: nuevoJuego.activo
    }
  }
}, { immediate: true })

// Lógica del dropdown de géneros
function agregarGeneroDesdeDropdown() {
  if (!generoSeleccionadoDropdown.value) return
  const nombreGenero = generoSeleccionadoDropdown.value
  
  if (form.value.genero.includes(nombreGenero)) {
    notificar('Ese género ya está seleccionado.')
    return
  }
  
  if (form.value.genero.length >= 5) {
    notificar('Solo puedes seleccionar hasta 5 géneros.')
    return
  }
  
  form.value.genero.push(nombreGenero)
  generoSeleccionadoDropdown.value = '' // Limpiar dropdown
}

function quitarGenero(nombre) {
  form.value.genero = form.value.genero.filter(g => g !== nombre)
}

function manejarImagen(event) {
  const file = event.target.files[0]
  if (file) {
    imagenArchivo.value = file
    nombreArchivo.value = file.name
  }
}

async function enviarFormulario() {
  errores.value = {}
  
  if (form.value.genero.length === 0) {
    notificar('Debes seleccionar al menos un género.')
    return
  }

  const formData = new FormData()
  formData.append('titulo', form.value.titulo)
  formData.append('anio_lanzamiento', form.value.anio_lanzamiento)
  formData.append('precio', form.value.precio)
  
  // Unimos los géneros en un solo texto: "Acción, RPG"
  formData.append('genero', form.value.genero.join(', '))
  
  // IMPORTANTE: form.value.plataforma ahora guarda el texto, no el ID
  formData.append('plataforma', form.value.plataforma)
  formData.append('desarrolladora', form.value.desarrolladora)
  formData.append('activo', form.value.activo)
  
  if (imagenArchivo.value) {
    formData.append('portada', imagenArchivo.value)
  }

  try {
    if (props.juegoEditar) {
      await api.put(`/videojuegos/${props.juegoEditar.id}/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    } else {
      await api.post('/videojuegos/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }
    notificar('Videojuego guardado correctamente.', 'exito')
    emit('guardado')
  } catch (error) {
    if (error.response && error.response.data) {
      errores.value = error.response.data
      notificar('Revisa los campos en rojo, hay errores de validación.', 'error')
    } else {
      notificar('Error de conexión con el servidor.', 'error')
    }
  }
}

onMounted(cargarCatalogos)
</script>

<template>
  <div class="form-container">
    <h2>{{ props.juegoEditar ? 'Editar Videojuego' : 'Registrar Videojuego' }}</h2>
    
    <form @submit.prevent="enviarFormulario">
      <!-- Título -->
      <div class="form-group">
        <label>Título</label>
        <input v-model="form.titulo" type="text" placeholder="Ej. The Legend of Zelda" />
        <p v-if="errores.titulo" class="error">{{ errores.titulo[0] }}</p>
      </div>

      <!-- Fila: Año y Precio -->
      <div class="row">
        <div class="form-group">
          <label>Año</label>
          <input v-model.number="form.anio_lanzamiento" type="number" placeholder="Ej. 2023" />
          <p v-if="errores.anio_lanzamiento" class="error">{{ errores.anio_lanzamiento[0] }}</p>
        </div>
        <div class="form-group">
          <label>Precio (MXN)</label>
          <input v-model.number="form.precio" type="number" step="0.01" placeholder="Ej. 999.00" />
          <p v-if="errores.precio" class="error">{{ errores.precio[0] }}</p>
        </div>
      </div>

      <!-- Géneros -->
      <div class="form-group">
        <label>Géneros <span class="label-hint">(Mín 1, Máx 5)</span></label>
        <div class="dropdown-add">
          <select v-model="generoSeleccionadoDropdown" @change="agregarGeneroDesdeDropdown">
            <option value="" disabled>-- Seleccione un género --</option>
            <option 
              v-for="g in generos.filter(g => !form.genero.includes(g.nombre))" 
              :key="g.id" 
              :value="g.nombre"
            >
              {{ g.nombre }}
            </option>
          </select>
        </div>

        <div class="tags-container" v-if="form.genero.length > 0">
          <span v-for="nombre in form.genero" :key="nombre" class="tag-genero">
            {{ nombre }}
            <button type="button" class="btn-quitar" @click="quitarGenero(nombre)">×</button>
          </span>
        </div>
        <p v-if="errores.genero" class="error">{{ errores.genero[0] }}</p>
      </div>

      <!-- Fila: Plataforma y Desarrolladora -->
      <div class="row">
        <div class="form-group">
          <label>Plataforma</label>
          <!-- IMPORTANTE: El value es p.nombre para guardar texto -->
          <select v-model="form.plataforma">
            <option value="">-- Seleccione --</option>
            <option v-for="p in plataformas" :key="p.id" :value="p.nombre">{{ p.nombre }}</option>
          </select>
          <p v-if="errores.plataforma" class="error">{{ errores.plataforma[0] }}</p>
        </div>
        <div class="form-group">
          <label>Desarrolladora</label>
          <!-- IMPORTANTE: El value es d.nombre para guardar texto -->
          <select v-model="form.desarrolladora">
            <option value="">-- Seleccione --</option>
            <option v-for="d in desarrolladoras" :key="d.id" :value="d.nombre">{{ d.nombre }}</option>
          </select>
          <p v-if="errores.desarrolladora" class="error">{{ errores.desarrolladora[0] }}</p>
        </div>
      </div>

      <!-- Portada -->
      <div class="form-group">
        <label>Portada (Opcional)</label>
        <div class="file-input-wrapper">
          <input type="file" id="file-upload" @change="manejarImagen" accept="image/*" />
          <label for="file-upload" class="btn-outline file-label">
            📁 Seleccionar Imagen
          </label>
          <span class="file-name">{{ nombreArchivo }}</span>
        </div>
        <p v-if="errores.portada" class="error">{{ errores.portada[0] }}</p>
      </div>

      <!-- Switch de Visibilidad -->
      <div class="form-group checkbox-group">
        <label class="switch-label">
          <input type="checkbox" v-model="form.activo" />
          <span class="slider"></span>
          Visible en el catálogo
        </label>
        <p v-if="errores.activo" class="error">{{ errores.activo[0] }}</p>
      </div>
      
      <!-- Botones de Acción -->
      <div class="acciones">
        <button type="submit" class="btn-primary">Guardar Videojuego</button>
        <button type="button" class="btn-outline" @click="emit('cancelado')">Cancelar</button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.form-container {
  background: var(--bg-panel); 
  padding: 30px; 
  border-radius: var(--border-radius);
  max-width: 700px; 
  margin: 0 auto; 
  box-shadow: 0 8px 20px rgba(0,0,0,0.5);
  border: 1px solid var(--primary);
}

h2 { 
  margin-top: 0; 
  text-align: center; 
  color: var(--accent); 
  margin-bottom: 25px; 
}

.row {
  display: flex;
  gap: 15px;
}
.row .form-group { flex: 1; }

.label-hint {
  color: var(--text-muted); 
  font-size: 12px; 
  font-weight: normal;
}

/* --- Estilos del Dropdown y Etiquetas de Géneros --- */
.dropdown-add {
  margin-bottom: 10px;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}

.tag-genero {
  background: var(--bg-main);
  border: 1px solid var(--primary-light);
  color: var(--accent);
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-quitar {
  background: transparent;
  color: var(--text-muted);
  border: none;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 0.2s;
}

.btn-quitar:hover {
  color: #ff5252;
}

/* --- Estilo del Input de Archivos --- */
.file-input-wrapper {
  display: flex;
  align-items: center;
  gap: 15px;
}
.file-input-wrapper input[type="file"] {
  display: none; 
}
.file-label {
  display: inline-block;
  padding: 10px 20px;
  cursor: pointer;
  margin: 0;
  border-radius: 4px;
  transition: 0.3s;
}
.file-label:hover { 
  background: var(--bg-hover); 
  border-color: var(--accent); 
}
.file-name {
  color: var(--text-muted);
  font-size: 13px;
  font-style: italic;
}

/* --- Switch de Visibilidad --- */
.checkbox-group { 
  display: flex; 
  align-items: center; 
  margin: 20px 0; 
}
.switch-label {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  font-size: 15px;
  color: var(--text-main);
}
.switch-label input { display: none; }
.slider {
  width: 44px; height: 24px;
  background-color: var(--bg-main);
  border: 1px solid var(--primary-light);
  border-radius: 34px;
  position: relative;
  transition: .4s;
}
.slider:before {
  position: absolute; content: "";
  height: 16px; width: 16px;
  left: 3px; bottom: 3px;
  background-color: var(--text-muted);
  border-radius: 50%;
  transition: .4s;
}
.switch-label input:checked + .slider { 
  background-color: var(--primary); 
  border-color: var(--accent); 
}
.switch-label input:checked + .slider:before {
  transform: translateX(20px);
  background-color: var(--accent);
}

/* --- Acciones --- */
.acciones {
  display: flex; 
  gap: 15px; 
  margin-top: 30px;
}
.acciones button { 
  flex: 1; 
  padding: 12px; 
  font-size: 16px; 
}
</style>