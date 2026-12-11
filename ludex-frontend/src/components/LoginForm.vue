<script setup>
import { ref } from 'vue'
import api from '../services/api'

const emit = defineEmits(['loginSuccess', 'entrarInvitado'])
const username = ref('')
const password = ref('')
const error = ref('')
const cargando = ref(false)

// Variable para controlar la visibilidad de la contraseña
const mostrarPassword = ref(false)

async function hacerLogin() {
  if (!username.value || !password.value) {
    error.value = 'Por favor, llene todos los campos.'
    return
  }
  
  cargando.value = true
  error.value = ''
  
  try {
    const response = await api.post('/token/', {
      username: username.value,
      password: password.value
    })
    localStorage.setItem('access_token', response.data.access)
    localStorage.setItem('refresh_token', response.data.refresh)
    emit('loginSuccess')
  } catch (err) {
    error.value = 'Credenciales incorrectas. Verifique e intente de nuevo.'
  } finally {
    cargando.value = false
  }
}
</script>

<template>
  <div class="login-wrapper">
    <div class="login-card">
      <div class="login-header">
        <h1 class="logo-text">LUDEX</h1>
        <p class="subtitle">Acceso al Sistema</p>
      </div>

      <div class="form-group">
        <label>Usuario</label>
        <input 
          v-model="username" 
          type="text" 
          placeholder="Ingrese su usuario" 
          @keyup.enter="hacerLogin"
        />
      </div>

      <div class="form-group">
        <label>Contraseña</label>
        <div class="password-wrapper">
          <input 
            v-model="password" 
            :type="mostrarPassword ? 'text' : 'password'" 
            placeholder="••••••••" 
            @keyup.enter="hacerLogin"
          />
          
          <!-- Botón con Iconos SVG -->
          <button 
            type="button" 
            class="btn-ojo" 
            @click="mostrarPassword = !mostrarPassword"
            title="Mostrar/Ocultar contraseña"
          >
            <!-- Icono de Ojo Abierto (Mostrar) -->
            <svg v-if="!mostrarPassword" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="icon-svg">
              <path stroke-linecap="round" stroke-linejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
              <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            
            <!-- Icono de Ojo Tachado (Ocultar) -->
            <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="icon-svg">
              <path stroke-linecap="round" stroke-linejoin="round" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
            </svg>
          </button>
        </div>
      </div>
      
      <button class="btn-primary" style="width: 100%; margin-bottom: 15px; font-size: 16px; padding: 12px;" @click="hacerLogin" :disabled="cargando">
        {{ cargando ? 'Cargando...' : 'Iniciar Sesión (Admin)' }}
      </button>
      
      <div class="divisor">
        <span>o</span>
      </div>

      <button class="btn-accent" style="width: 100%; font-size: 16px; padding: 12px;" @click="emit('entrarInvitado')">
        Entrar como Cliente
      </button>
      
      <p v-if="error" class="error" style="text-align: center; margin-top: 15px; font-weight: bold;">
        {{ error }}
      </p>
    </div>
  </div>
</template>

<style scoped>
.login-wrapper {
  display: flex; 
  justify-content: center; 
  align-items: center; 
  min-height: 80vh;
  padding: 20px;
}

.login-card {
  background: var(--bg-panel);
  padding: 40px; 
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.8), 0 0 20px rgba(71, 27, 166, 0.4); 
  width: 100%; 
  max-width: 420px;
  border: 1px solid var(--primary);
  animation: flotar 3s ease-in-out infinite;
}

@keyframes flotar {
  0% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
  100% { transform: translateY(0px); }
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo-text {
  color: var(--accent);
  font-size: 3rem;
  font-weight: 900;
  margin: 0;
  letter-spacing: 4px;
  text-shadow: 0 0 15px rgba(242, 204, 15, 0.6);
}

.subtitle {
  color: var(--text-muted);
  margin-top: 5px;
  font-size: 1rem;
  letter-spacing: 1px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  color: var(--text-muted);
  font-size: 14px;
}

.form-group input {
  background-color: var(--bg-main);
  color: var(--text-main);
  border: 1px solid var(--primary-light);
  border-radius: 8px;
  padding: 12px 15px;
  width: 100%;
  font-size: 15px;
  transition: 0.3s;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 10px rgba(242, 204, 15, 0.2);
}

/* --- Estilos para el botón del ojito (SVG) --- */
.password-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.password-wrapper input {
  padding-right: 45px;
}

.btn-ojo {
  position: absolute;
  right: 10px;
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 5px;
  border-radius: 50%;
  transition: 0.2s;
  display: flex;
  justify-content: center;
  align-items: center;
  color: var(--text-muted);
}

.btn-ojo:hover {
  background: rgba(255, 255, 255, 0.1);
  color: var(--accent); /* El icono se vuelve amarillo al pasar el mouse */
}

.icon-svg {
  width: 20px;
  height: 20px;
}

/* --- Divisor --- */
.divisor {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 20px 0;
  color: var(--text-muted);
}
.divisor::before, .divisor::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid var(--primary-light);
}
.divisor span {
  padding: 0 10px;
  font-size: 14px;
}
</style>