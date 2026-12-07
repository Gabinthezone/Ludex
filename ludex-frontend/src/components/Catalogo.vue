<script setup>
import { ref, onMounted, computed } from 'vue'
import api from '../services/api'
import VistaPrevia from './VistaPrevia.vue'

const props = defineProps({ isAdmin: Boolean })
const emit = defineEmits(['editar'])

const juegos = ref([])
const desarrolladoras = ref([])
const plataformas = ref([])
const generos = ref([])

// --- Variables de los Filtros ---
const busqueda = ref('')
const filtroDesarrolladora = ref('')
const filtroPlataforma = ref('')
const filtroGenero = ref('')
const filtroPrecioMin = ref('')
const filtroPrecioMax = ref('')

// Vista previa
const juegoSeleccionado = ref(null)

async function cargarDatos() {
  try {
    const [j, d, p, g] = await Promise.all([
      api.get('/videojuegos/'), 
      api.get('/desarrolladoras/'), 
      api.get('/plataformas/'),
      api.get('/generos/')
    ])
    juegos.value = j.data
    desarrolladoras.value = d.data
    plataformas.value = p.data
    generos.value = g.data
  } catch (error) {
    console.error("Error al cargar datos:", error)
  }
}

// --- Lógica de Filtrado ---
const juegosFiltrados = computed(() => {
  return juegos.value.filter(juego => {
    const termino = busqueda.value.toLowerCase()
    const coincideBusqueda = 
      juego.titulo.toLowerCase().includes(termino) || 
      (juego.desarrolladora && juego.desarrolladora.toLowerCase().includes(termino))

    const coincideDev = filtroDesarrolladora.value ? juego.desarrolladora === filtroDesarrolladora.value : true
    const coincidePlat = filtroPlataforma.value ? juego.plataforma === filtroPlataforma.value : true
    const coincideGen = filtroGenero.value ? juego.genero.includes(filtroGenero.value) : true

    const precio = parseFloat(juego.precio)
    const min = filtroPrecioMin.value ? parseFloat(filtroPrecioMin.value) : 0
    const max = filtroPrecioMax.value ? parseFloat(filtroPrecioMax.value) : Infinity
    const coincidePrecio = precio >= min && precio <= max
    
    return coincideBusqueda && coincideDev && coincidePlat && coincideGen && coincidePrecio
  })
})

// --- Lógica de Agrupación Alfabética ---
const juegosAgrupados = computed(() => {
  // 1. Ordenamos alfabéticamente por título
  const ordenados = [...juegosFiltrados.value].sort((a, b) => 
    a.titulo.localeCompare(b.titulo, 'es', { sensitivity: 'base' })
  )

  // 2. Agrupamos por letra inicial
  const grupos = {}
  ordenados.forEach(juego => {
    // Tomamos la primera letra y la pasamos a mayúscula
    let letra = juego.titulo.charAt(0).toUpperCase()
    
    // Si no es una letra (ej. un número), lo agrupamos en "#"
    if (!/^[A-ZÑ]/.test(letra)) {
      letra = '#'
    }

    if (!grupos[letra]) {
      grupos[letra] = []
    }
    grupos[letra].push(juego)
  })

  return grupos
})

function limpiarFiltros() {
  busqueda.value = ''
  filtroDesarrolladora.value = ''
  filtroPlataforma.value = ''
  filtroGenero.value = ''
  filtroPrecioMin.value = ''
  filtroPrecioMax.value = ''
}

async function eliminarJuego(id) {
  if (!confirm('¿Eliminar juego?')) return
  await api.delete(`/videojuegos/${id}/`); cargarDatos()
}

async function ocultarJuego(juego) {
  await api.patch(`/videojuegos/${juego.id}/`, { activo: !juego.activo }); cargarDatos()
}

onMounted(cargarDatos)
</script>

<template>
  <div>
    <!-- Panel de Filtros (Igual que antes) -->
    <div class="filtros-bar">
      <div class="fila-filtros">
        <input v-model="busqueda" placeholder="🔍 Buscar por título o desarrolladora..." class="buscador" />
        <button class="btn-outline" @click="limpiarFiltros">Limpiar</button>
      </div>

      <div class="fila-filtros">
        <select v-model="filtroDesarrolladora">
          <option value="">Desarrolladora (Todas)</option>
          <option v-for="d in desarrolladoras" :key="d.id" :value="d.nombre">{{ d.nombre }}</option>
        </select>

        <select v-model="filtroPlataforma">
          <option value="">Plataforma (Todas)</option>
          <option v-for="p in plataformas" :key="p.id" :value="p.nombre">{{ p.nombre }}</option>
        </select>

        <select v-model="filtroGenero">
          <option value="">Género (Todos)</option>
          <option v-for="g in generos" :key="g.id" :value="g.nombre">{{ g.nombre }}</option>
        </select>

        <div class="precio-rango">
          <span>$</span>
          <input v-model="filtroPrecioMin" type="number" placeholder="Mín" />
          <span>-</span>
          <input v-model="filtroPrecioMax" type="number" placeholder="Máx" />
        </div>
      </div>
    </div>

    <!-- Mensaje si no hay resultados -->
    <div v-if="Object.keys(juegosAgrupados).length === 0" class="vacio">
      No se encontraron videojuegos con esos filtros.
    </div>
    
    <!-- Renderizado por Secciones Alfabéticas -->
    <div v-else class="secciones-container">
      <div v-for="(juegosDeLetra, letra) in juegosAgrupados" :key="letra" class="seccion-letra">
        
        <!-- Título de la sección (A, B, C...) -->
        <h2 class="titulo-letra">{{ letra }}</h2>
        
        <!-- Grid de tarjetas de esa letra -->
        <div class="grid">
          <div v-for="juego in juegosDeLetra" :key="juego.id" class="tarjeta">
            <div class="portada" :class="{ 'oculto': !juego.activo }" @click="juegoSeleccionado = juego" style="cursor: pointer;">
              <img v-if="juego.portada" :src="juego.portada" :alt="juego.titulo" />
              <div v-else class="sin-imagen">Sin Portada</div>
              <div v-if="!juego.activo" class="cinta-oculto">Oculto</div>
            </div>
            
            <div class="info">
              <h3>{{ juego.titulo }}</h3>
              <p class="etiqueta">
                <span class="dev">{{ juego.desarrolladora }}</span> 
                <span class="separador" v-if="juego.desarrolladora && juego.plataforma">•</span>
                <span class="plat">{{ juego.plataforma }}</span>
              </p>
              <p class="precio">${{ juego.precio }} MXN</p>
              
              <button v-if="!props.isAdmin" class="btn-outline" style="width: 100%; margin-top: auto;" @click="juegoSeleccionado = juego">Ver Detalles</button>

              <div v-if="props.isAdmin" class="acciones-admin">
                <button class="btn-outline" @click="emit('editar', juego)">Editar</button>
                <button class="btn-outline" @click="ocultarJuego(juego)">{{ juego.activo ? 'Ocultar' : 'Mostrar' }}</button>
                <button class="btn-danger" @click="eliminarJuego(juego.id)">X</button>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>

    <VistaPrevia v-if="juegoSeleccionado" :juego="juegoSeleccionado" @cerrar="juegoSeleccionado = null" />
  </div>
</template>

<style scoped>
/* (Mantén los estilos de la barra de filtros igual que antes) */
.filtros-bar { display: flex; flex-direction: column; gap: 12px; margin-bottom: 30px; background: var(--bg-panel); padding: 20px; border-radius: var(--border-radius); box-shadow: 0 4px 10px rgba(0,0,0,0.3); border: 1px solid var(--primary-light); }
.fila-filtros { display: flex; gap: 12px; flex-wrap: wrap; }
.filtros-bar input, .filtros-bar select { padding: 10px; background-color: var(--bg-main); border: 1px solid var(--primary-light); color: var(--text-main); border-radius: 6px; font-family: inherit; }
.filtros-bar input:focus, .filtros-bar select:focus { outline: none; border-color: var(--accent); }
.buscador { flex: 1; min-width: 250px; }
.fila-filtros select { flex: 1; min-width: 150px; }
.precio-rango { display: flex; align-items: center; background: var(--bg-main); border: 1px solid var(--primary-light); border-radius: 6px; padding: 0 10px; flex: 1; min-width: 180px; }
.precio-rango span { color: var(--text-muted); font-weight: bold; }
.precio-rango input { border: none; background: transparent; width: 100%; text-align: center; padding: 10px 5px; }
.precio-rango input:focus { outline: none; }

/* --- NUEVOS ESTILOS PARA LAS SECCIONES --- */
.secciones-container {
  display: flex;
  flex-direction: column;
  gap: 40px; /* Espacio entre la sección A y la B */
}

.seccion-letra {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.titulo-letra {
  color: var(--accent);
  font-size: 2rem;
  font-weight: 900;
  margin: 0;
  padding-bottom: 5px;
  border-bottom: 2px solid var(--primary-light);
  text-shadow: 0 0 10px rgba(242, 204, 15, 0.2);
}

/* Grid y tarjetas */
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 20px; }
.tarjeta { background: var(--bg-panel); border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); display: flex; flex-direction: column; border: 1px solid var(--primary-light); transition: transform 0.2s; }
.tarjeta:hover { transform: translateY(-4px); border-color: var(--accent); box-shadow: 0 6px 15px rgba(71, 27, 166, 0.4); }
.portada { height: 280px; position: relative; background: var(--bg-main); }
.portada.oculto img { opacity: 0.5; filter: grayscale(100%); }
.portada img { width: 100%; height: 100%; object-fit: cover; }
.sin-imagen { display: flex; height: 100%; align-items: center; justify-content: center; color: var(--text-muted); }
.cinta-oculto { position: absolute; top: 10px; right: -30px; background: #d32f2f; color: white; padding: 5px 30px; transform: rotate(45deg); font-weight: bold; font-size: 12px; }
.info { padding: 15px; display: flex; flex-direction: column; flex-grow: 1; }
h3 { margin: 0 0 5px 0; font-size: 1.1rem; color: var(--text-main); }
.etiqueta { color: var(--text-muted); font-size: 0.85rem; margin: 0 0 10px 0; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.etiqueta .dev { color: #a882ff; font-weight: 600; }
.etiqueta .separador { color: var(--accent); font-weight: bold; }
.etiqueta .plat { color: #e0e0e0; }
.precio { font-size: 1.3rem; font-weight: 900; color: var(--accent); margin: 10px 0; }
.acciones-admin { display: flex; gap: 5px; margin-top: auto; padding-top: 15px; border-top: 1px solid var(--primary-light); }
.acciones-admin button { padding: 6px; font-size: 12px; flex: 1; }
.vacio { text-align: center; padding: 50px; color: var(--text-muted); font-size: 1.2rem; }
</style>