<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const generos = ref([])
const plataformas = ref([])
const desarrolladoras = ref([])

const nuevoGenero = ref('')
const nuevaPlataforma = ref('')
const nuevaDesarrolladora = ref({ nombre: '', pais: '' })

const mensaje = ref('')

function notificar(mensaje, tipo = 'error') {
  window.dispatchEvent(new CustomEvent('mostrar-toast', { 
    detail: { mensaje, tipo } 
  }))
}

async function cargarDatos() {
  const [g, p, d] = await Promise.all([
    api.get('/generos/'), api.get('/plataformas/'), api.get('/desarrolladoras/')
  ])
  generos.value = g.data; plataformas.value = p.data; desarrolladoras.value = d.data
}

// --- GÉNEROS ---
async function agregarGenero() {
  if (!nuevoGenero.value) return
  try {
    await api.post('/generos/', { nombre: nuevoGenero.value })
    nuevoGenero.value = ''; mensaje.value = 'Género agregado'; cargarDatos()
  } catch (e) { notificar(e.response?.data?.nombre[0] || 'Error al agregar') }
}

async function editarGenero(genero) {
  const nuevoNombre = prompt('Editar nombre del género:', genero.nombre)
  if (nuevoNombre && nuevoNombre.trim() !== '') {
    try {
      await api.put(`/generos/${genero.id}/`, { nombre: nuevoNombre })
      mensaje.value = 'Género actualizado'; cargarDatos()
    } catch (e) { notificar(e.response?.data?.nombre[0] || 'Error al editar') }
  }
}

async function eliminarGenero(id) {
  if (!confirm('¿Seguro que deseas eliminar este género?')) return
  try {
    await api.delete(`/generos/${id}/`)
    mensaje.value = 'Género eliminado'; cargarDatos()
  } catch (e) { notificar('No se puede eliminar porque está en uso por un videojuego.') }
}

// --- PLATAFORMAS ---
async function agregarPlataforma() {
  if (!nuevaPlataforma.value) return
  try {
    await api.post('/plataformas/', { nombre: nuevaPlataforma.value })
    nuevaPlataforma.value = ''; mensaje.value = 'Plataforma agregada'; cargarDatos()
  } catch (e) { notificar(e.response?.data?.nombre[0] || 'Error al agregar') }
}

async function editarPlataforma(plataforma) {
  const nuevoNombre = prompt('Editar nombre de la plataforma:', plataforma.nombre)
  if (nuevoNombre && nuevoNombre.trim() !== '') {
    try {
      await api.put(`/plataformas/${plataforma.id}/`, { nombre: nuevoNombre })
      mensaje.value = 'Plataforma actualizada'; cargarDatos()
    } catch (e) { notificar(e.response?.data?.nombre[0] || 'Error al editar') }
  }
}

async function eliminarPlataforma(id) {
  if (!confirm('¿Seguro que deseas eliminar esta plataforma?')) return
  try {
    await api.delete(`/plataformas/${id}/`)
    mensaje.value = 'Plataforma eliminada'; cargarDatos()
  } catch (e) { notificar('No se puede eliminar porque está en uso.') }
}

// --- DESARROLLADORAS ---
async function agregarDesarrolladora() {
  if (!nuevaDesarrolladora.value.nombre || !nuevaDesarrolladora.value.pais) return
  try {
    await api.post('/desarrolladoras/', nuevaDesarrolladora.value)
    nuevaDesarrolladora.value = { nombre: '', pais: '' }; mensaje.value = 'Desarrolladora agregada'; cargarDatos()
  } catch (e) { notificar(e.response?.data?.nombre[0] || 'Error al agregar') }
}

async function editarDesarrolladora(dev) {
  const nuevoNombre = prompt('Editar nombre:', dev.nombre)
  if (nuevoNombre === null) return // Si cancela
  const nuevoPais = prompt('Editar país:', dev.pais)
  if (nuevoPais === null) return
  
  if (nuevoNombre.trim() !== '' && nuevoPais.trim() !== '') {
    try {
      await api.put(`/desarrolladoras/${dev.id}/`, { nombre: nuevoNombre, pais: nuevoPais })
      mensaje.value = 'Desarrolladora actualizada'; cargarDatos()
    } catch (e) { notificar('Error al editar') }
  }
}

async function eliminarDesarrolladora(id) {
  if (!confirm('¿Seguro que deseas eliminar esta desarrolladora?')) return
  try {
    await api.delete(`/desarrolladoras/${id}/`)
    mensaje.value = 'Desarrolladora eliminada'; cargarDatos()
  } catch (e) { notificar('No se puede eliminar porque está en uso.') }
}

onMounted(cargarDatos)
</script>

<template>
  <div class="admin-catalogos">
    <transition name="fade">
      <p v-if="mensaje" class="mensaje-exito">{{ mensaje }}</p>
    </transition>
    
    <div class="columnas">
      <!-- Géneros -->
      <div class="caja">
        <h3>Géneros</h3>
        <div class="input-group">
          <input v-model="nuevoGenero" placeholder="Nuevo género" @keyup.enter="agregarGenero" />
          <button class="btn-primary btn-icon" @click="agregarGenero" title="Agregar">+</button>
        </div>
        <ul>
          <li v-for="g in generos" :key="g.id">
            <span class="item-texto">{{ g.nombre }}</span>
            <div class="acciones-item">
              <button class="btn-accion edit" @click="editarGenero(g)" title="Editar">✎</button>
              <button class="btn-accion delete" @click="eliminarGenero(g.id)" title="Eliminar">×</button>
            </div>
          </li>
        </ul>
      </div>

      <!-- Plataformas -->
      <div class="caja">
        <h3>Plataformas</h3>
        <div class="input-group">
          <input v-model="nuevaPlataforma" placeholder="Nueva plataforma" @keyup.enter="agregarPlataforma" />
          <button class="btn-primary btn-icon" @click="agregarPlataforma" title="Agregar">+</button>
        </div>
        <ul>
          <li v-for="p in plataformas" :key="p.id">
            <span class="item-texto">{{ p.nombre }}</span>
            <div class="acciones-item">
              <button class="btn-accion edit" @click="editarPlataforma(p)" title="Editar">✎</button>
              <button class="btn-accion delete" @click="eliminarPlataforma(p.id)" title="Eliminar">×</button>
            </div>
          </li>
        </ul>
      </div>

      <!-- Desarrolladoras -->
      <div class="caja">
        <h3>Desarrolladoras</h3>
        <div class="input-group">
          <input v-model="nuevaDesarrolladora.nombre" placeholder="Nombre" />
          <input v-model="nuevaDesarrolladora.pais" placeholder="País" />
          <button class="btn-primary btn-icon" @click="agregarDesarrolladora" title="Agregar">+</button>
        </div>
        <ul>
          <li v-for="d in desarrolladoras" :key="d.id">
            <span class="item-texto">{{ d.nombre }} <small style="color: var(--text-muted);">({{ d.pais }})</small></span>
            <div class="acciones-item">
              <button class="btn-accion edit" @click="editarDesarrolladora(d)" title="Editar">✎</button>
              <button class="btn-accion delete" @click="eliminarDesarrolladora(d.id)" title="Eliminar">×</button>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-catalogos {
  max-width: 1000px;
  margin: 0 auto;
  padding-top: 20px;
}

.columnas { 
  display: flex; 
  gap: 20px; 
  flex-wrap: wrap; 
}

.caja { 
  flex: 1; 
  min-width: 280px; 
  background: var(--bg-panel); 
  padding: 20px; 
  border-radius: var(--border-radius); 
  box-shadow: 0 4px 10px rgba(0,0,0,0.3); 
  border: 1px solid var(--primary-light);
}

.caja h3 { 
  color: var(--accent); 
  margin-top: 0; 
  margin-bottom: 15px; 
  border-bottom: 1px solid var(--primary-light); 
  padding-bottom: 10px;
  font-size: 1.2rem;
}

.input-group { 
  display: flex; 
  gap: 8px; 
  margin-bottom: 15px; 
}

.input-group input { 
  flex: 1; 
  background: var(--bg-main); 
  color: var(--text-main); 
  border: 1px solid var(--primary-light); 
  padding: 10px; 
  border-radius: 6px; 
  min-width: 0; 
  font-family: inherit;
}

.input-group input:focus { 
  outline: none; 
  border-color: var(--accent); 
}

.btn-icon {
  padding: 0 15px;
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
}

/* --- ESTILOS PARA LOS ELEMENTOS DE LA LISTA --- */
ul { 
  padding-left: 0; 
  list-style-type: none; 
  max-height: 250px; 
  overflow-y: auto; 
  margin: 0; 
}

li { 
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 10px; 
  color: var(--text-main); 
  border-bottom: 1px solid rgba(255,255,255,0.05);
  font-size: 0.95rem;
  transition: background 0.2s;
  border-radius: 4px;
}

li:hover {
  background: rgba(255, 255, 255, 0.03);
}

li:last-child {
  border-bottom: none;
}

.item-texto {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  padding-right: 10px;
}

/* Botones de Editar / Eliminar */
.acciones-item {
  display: flex;
  gap: 5px;
  opacity: 0; /* Ocultos por defecto */
  transition: opacity 0.2s;
}

li:hover .acciones-item {
  opacity: 1; /* Aparecen al pasar el mouse */
}

.btn-accion {
  background: transparent;
  border: none;
  font-size: 16px;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: 0.2s;
}

.btn-accion.edit { color: #a882ff; }
.btn-accion.edit:hover { background: rgba(168, 130, 255, 0.2); color: white; }

.btn-accion.delete { color: #ff5252; }
.btn-accion.delete:hover { background: rgba(255, 82, 82, 0.2); color: white; }

/* Mensaje de éxito flotante */
.mensaje-exito {
  position: fixed;
  top: 80px;
  left: 50%;
  transform: translateX(-50%);
  background: #2e7d32;
  color: white;
  padding: 10px 20px;
  border-radius: 30px;
  font-weight: bold;
  z-index: 100;
  box-shadow: 0 4px 12px rgba(0,0,0,0.4);
  margin: 0;
}

.fade-enter-active, .fade-leave-active { transition: opacity 0.5s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>