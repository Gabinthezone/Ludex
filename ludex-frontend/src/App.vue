<script setup>
import { ref, onMounted } from 'vue'
import GameForm from './components/GameForm.vue'
import LoginForm from './components/LoginForm.vue'
import Catalogo from './components/Catalogo.vue'
import AdminCatalogos from './components/AdminCatalogos.vue'
import ToastNotification from './components/ToastNotification.vue'

const vistaActual = ref('login') // Por defecto veremos el catálogo
const isAdmin = ref(false)
const juegoAEditar = ref(null)



function verificarSesion() {
  const token = localStorage.getItem('access_token')
  isAdmin.value = !!token
}

function alHacerLogin() {
  isAdmin.value = true
  vistaActual.value = 'catalogo'
}

function alTerminarFormulario() {
  juegoAEditar.value = null
  vistaActual.value = 'catalogo'
}

function cerrarSesion() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  isAdmin.value = false
  vistaActual.value = 'catalogo' // Al salir, vuelve a la vista de cliente
}

onMounted(verificarSesion)
</script>

<template>
  <div class="app-layout">
    <!-- Navbar -->

 <nav class="navbar">

      <h2 class="logo">LUDEX</h2>
      <div class="nav-links">
        
        <!-- Botón de Catálogo -->
        <button 
          v-if="vistaActual !== 'login'" 
          :class="vistaActual === 'catalogo' ? 'btn-primary' : 'btn-outline'" 
          @click="vistaActual = 'catalogo'"
        >
          Ver Catálogo
        </button>
        
        <!-- Opciones de Admin -->
        <template v-if="isAdmin">
          <!-- Botón de Gestionar Listas -->
          <button 
            :class="vistaActual === 'admin-catalogos' ? 'btn-primary' : 'btn-outline'" 
            @click="vistaActual = 'admin-catalogos'"
          >
            Gestionar Listas
          </button>
          
          <!-- Botón de Nuevo Juego -->
          <button 
            :class="vistaActual === 'formulario' ? 'btn-primary' : 'btn-outline'" 
            @click="vistaActual = 'formulario'; juegoAEditar = null"
          >
            + Nuevo Juego
          </button>
          
          <!-- Botón Salir -->
          <button class="btn-danger" @click="cerrarSesion">Salir</button>
        </template>

        <!-- Botón para Cliente -->
        <button v-if="!isAdmin && vistaActual !== 'login'" class="btn-accent" @click="vistaActual = 'login'">
          Iniciar Sesión
        </button>
      </div>
    </nav>

    <div class="container">
      <!-- Vistas -->
      <LoginForm v-if="vistaActual === 'login'" @loginSuccess="alHacerLogin" @entrarInvitado="vistaActual = 'catalogo'" />
      
      <Catalogo v-if="vistaActual === 'catalogo'" :isAdmin="isAdmin" @editar="(juego) => { juegoAEditar = juego; vistaActual = 'formulario' }" />
      
      <div v-if="vistaActual === 'formulario'">
        <GameForm :juegoEditar="juegoAEditar" @guardado="alTerminarFormulario" @cancelado="vistaActual = 'catalogo'" />
      </div>

      <div v-if="vistaActual === 'admin-catalogos' && isAdmin">
        <h2>Administrar Catálogos</h2>
        <AdminCatalogos />
      </div>
    </div>
    <ToastNotification />
  </div>
</template>

<style scoped>
.navbar {
  background-color: var(--bg-panel); /* Fondo oscuro */
  padding: 15px 30px; 
  display: flex; 
  justify-content: space-between; 
  align-items: center;
  border-bottom: 2px solid var(--primary);
  box-shadow: 0 4px 12px rgba(0,0,0,0.5);
  margin-bottom: 30px;
}

.logo { 
  margin: 0; 
  color: var(--accent); /* Amarillo Mango */
  font-size: 28px; 
  font-weight: 900; 
  letter-spacing: 2px;
  text-transform: uppercase;
  text-shadow: 0 0 10px rgba(242, 204, 15, 0.4); /* Brillo neón */
}

.nav-links { 
  display: flex; 
  gap: 10px; 
  flex-wrap: wrap; 
  align-items: center;
}
</style>