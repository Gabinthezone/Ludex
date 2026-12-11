<script setup>
import { ref, onMounted, watch } from 'vue'
import api from '../services/api'

const props = defineProps({
  juegoEditar: Object
})
const emit = defineEmits(['guardado', 'cancelado'])

const form = ref({
  titulo: '', 
  descripcion: '', // <-- Nuevo campo
  anio_lanzamiento: null, 
  precio: null,
  genero: [], 
  plataforma: '', 
  desarrolladora: '', 
  portada: '', 
  activo: true
})

const generos = ref([])
const plataformas = ref([])
const desarrolladoras = ref([])
const errores = ref({})
const generoSeleccionadoDropdown = ref('')

async function cargarCatalogos() {
  try {
    const [g, p, d] = await Promise.all([
      api.get('/generos/'), api.get('/plataformas/'), api.get('/desarrolladoras/')
    ])
    generos.value = g.data; plataformas.value = p.data; desarrolladoras.value = d.data
  } catch (error) { errores.value = { general: ['Error al cargar catálogos.'] } }
}

watch(() => props.juegoEditar, (nuevoJuego) => {
  if (nuevoJuego) {
    const generosArray = nuevoJuego.genero ? nuevoJuego.genero.split(',').map(s => s.trim()) : []
    form.value = { 
      titulo: nuevoJuego.titulo, 
      descripcion: nuevoJuego.descripcion || '', // <-- Cargar descripción
      anio_lanzamiento: nuevoJuego.anio_lanzamiento,
      precio: nuevoJuego.precio, 
      genero: generosArray,
      plataforma: nuevoJuego.plataforma, 
      desarrolladora: nuevoJuego.desarrolladora,
      portada: nuevoJuego.portada || '', 
      activo: nuevoJuego.activo
    }
  }
}, { immediate: true })

function agregarGeneroDesdeDropdown() {
  if (!generoSeleccionadoDropdown.value) return
  const nombreGenero = generoSeleccionadoDropdown.value
  if (form.value.genero.includes(nombreGenero)) return alert('Ya está seleccionado.')
  if (form.value.genero.length >= 5) return alert('Máximo 5 géneros.')
  form.value.genero.push(nombreGenero)
  generoSeleccionadoDropdown.value = ''
}

function quitarGenero(nombre) {
  form.value.genero = form.value.genero.filter(g => g !== nombre)
}

async function enviarFormulario() {
  errores.value = {}
  
  if (form.value.genero.length === 0) {
    alert('Debes seleccionar al menos un género.')
    return
  }

  const payload = {
    titulo: form.value.titulo,
    descripcion: form.value.descripcion, // <-- Enviar descripción
    anio_lanzamiento: form.value.anio_lanzamiento,
    precio: form.value.precio,
    genero: form.value.genero.join(', '),
    plataforma: form.value.plataforma,
    desarrolladora: form.value.desarrolladora,
    portada: form.value.portada,
    activo: form.value.activo
  }

  const config = {
    headers: { 'Content-Type': 'application/json' }
  }

  try {
    if (props.juegoEditar) {
      await api.put(`/videojuegos/${props.juegoEditar.id}/`, payload, config)
    } else {
      await api.post('/videojuegos/', payload, config)
    }
    emit('guardado')
  } catch (error) {
    if (error.response && error.response.data) {
      errores.value = error.response.data
    } else {
      errores.value = { general: ['Error de conexión.'] }
    }
  }
}

onMounted(cargarCatalogos)
</script>

<template>
  <div class="form-container">
    <h2>{{ props.juegoEditar ? 'Editar Videojuego' : 'Registrar Videojuego' }}</h2>
    
    <form @submit.prevent="enviarFormulario">
      <div class="form-group">
        <label>Título</label>
        <input v-model="form.titulo" type="text" placeholder="Ej. The Legend of Zelda" />
        <p v-if="errores.titulo" class="error">{{ errores.titulo[0] }}</p>
      </div>

      <!-- Nuevo campo de descripción -->
      <div class="form-group">
        <label>Descripción</label>
        <textarea v-model="form.descripcion" rows="3" placeholder="Escribe una breve sinopsis del juego..."></textarea>
        <p v-if="errores.descripcion" class="error">{{ errores.descripcion[0] }}</p>
      </div>

      <div class="row">
        <div class="form-group">
          <label>Año</label>
          <input v-model.number="form.anio_lanzamiento" type="number" />
          <p v-if="errores.anio_lanzamiento" class="error">{{ errores.anio_lanzamiento[0] }}</p>
        </div>
        <div class="form-group">
          <label>Precio (MXN)</label>
          <input v-model.number="form.precio" type="number" step="0.01" />
          <p v-if="errores.precio" class="error">{{ errores.precio[0] }}</p>
        </div>
      </div>

      <div class="form-group">
        <label>Géneros <span class="label-hint">(Mín 1, Máx 5)</span></label>
        <div class="dropdown-add">
          <select v-model="generoSeleccionadoDropdown" @change="agregarGeneroDesdeDropdown">
            <option value="" disabled>-- Seleccione un género --</option>
            <option v-for="g in generos.filter(g => !form.genero.includes(g.nombre))" :key="g.id" :value="g.nombre">
              {{ g.nombre }}
            </option>
          </select>
        </div>
        <div class="tags-container" v-if="form.genero.length > 0">
          <span v-for="nombre in form.genero" :key="nombre" class="tag-genero">
            {{ nombre }} <button type="button" class="btn-quitar" @click="quitarGenero(nombre)">×</button>
          </span>
        </div>
      </div>

      <div class="row">
        <div class="form-group">
          <label>Plataforma</label>
          <select v-model="form.plataforma">
            <option value="">-- Seleccione --</option>
            <option v-for="p in plataformas" :key="p.id" :value="p.nombre">{{ p.nombre }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>Desarrolladora</label>
          <select v-model="form.desarrolladora">
            <option value="">-- Seleccione --</option>
            <option v-for="d in desarrolladoras" :key="d.id" :value="d.nombre">{{ d.nombre }}</option>
          </select>
        </div>
      </div>

      <div class="form-group">
        <label>Portada (Pega el link de la imagen)</label>
        <input v-model="form.portada" type="url" placeholder="https://ejemplo.com/imagen.jpg" />
        <p v-if="errores.portada" class="error">{{ errores.portada[0] }}</p>
        <small style="color: var(--text-muted);">Puedes subir una foto a ImgBB y pegar el enlace directo aquí.</small>
      </div>

      <div class="form-group checkbox-group">
        <label class="switch-label">
          <input type="checkbox" v-model="form.activo" />
          <span class="slider"></span>
          Visible en el catálogo
        </label>
      </div>
      
      <div class="acciones">
        <button type="submit" class="btn-primary">Guardar Videojuego</button>
        <button type="button" class="btn-outline" @click="emit('cancelado')">Cancelar</button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.form-container { background: var(--bg-panel); padding: 30px; border-radius: var(--border-radius); max-width: 700px; margin: 0 auto; box-shadow: 0 8px 20px rgba(0,0,0,0.5); border: 1px solid var(--primary); }
h2 { margin-top: 0; text-align: center; color: var(--accent); margin-bottom: 25px; }
.row { display: flex; gap: 15px; }
.row .form-group { flex: 1; }
.label-hint { color: var(--text-muted); font-size: 12px; font-weight: normal; }
.dropdown-add { margin-bottom: 10px; }
.tags-container { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.tag-genero { background: var(--bg-main); border: 1px solid var(--primary-light); color: var(--accent); padding: 6px 12px; border-radius: 20px; font-size: 14px; display: flex; align-items: center; gap: 8px; }
.btn-quitar { background: transparent; color: var(--text-muted); border: none; font-size: 16px; font-weight: bold; cursor: pointer; padding: 0; }
.btn-quitar:hover { color: #ff5252; }
.checkbox-group { display: flex; align-items: center; margin: 20px 0; }
.switch-label { display: flex; align-items: center; gap: 12px; cursor: pointer; font-size: 15px; color: var(--text-main); }
.switch-label input { display: none; }
.slider { width: 44px; height: 24px; background-color: var(--bg-main); border: 1px solid var(--primary-light); border-radius: 34px; position: relative; transition: .4s; }
.slider:before { position: absolute; content: ""; height: 16px; width: 16px; left: 3px; bottom: 3px; background-color: var(--text-muted); border-radius: 50%; transition: .4s; }
.switch-label input:checked + .slider { background-color: var(--primary); border-color: var(--accent); }
.switch-label input:checked + .slider:before { transform: translateX(20px); background-color: var(--accent); }
.acciones { display: flex; gap: 15px; margin-top: 30px; }
.acciones button { flex: 1; padding: 12px; font-size: 16px; }

/* Estilo para el nuevo textarea */
textarea {
  width: 100%;
  background-color: var(--bg-main);
  border: 1px solid var(--primary-light);
  color: var(--text-main);
  padding: 10px;
  border-radius: 6px;
  font-family: inherit;
  resize: vertical;
  box-sizing: border-box;
}
textarea:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 5px rgba(242, 204, 15, 0.3);
}
</style>