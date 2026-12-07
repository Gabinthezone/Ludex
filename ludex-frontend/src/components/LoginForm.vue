<script setup>
import { ref } from 'vue'
import api from '../services/api'

const emit = defineEmits(['loginSuccess', 'entrarInvitado'])
const username = ref('')
const password = ref('')
const error = ref('')
const cargando = ref(false)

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
      <!-- Logo o Título llamativo -->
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
        <input 
          v-model="password" 
          type="password" 
          placeholder="••••••••" 
          @keyup.enter="hacerLogin"
        />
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
  min-height: 80vh; /* Ocupa casi toda la pantalla */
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
  animation: flotar 3s ease-in-out infinite; /* Efecto de flotación */
}

/* Animación para que la tarjeta parezca que flota */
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
  text-shadow: 0 0 15px rgba(242, 204, 15, 0.6); /* Brillo Neón */
}

.subtitle {
  color: var(--text-muted);
  margin-top: 5px;
  font-size: 1rem;
  letter-spacing: 1px;
}

/* Inputs específicos de este formulario */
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
}
.form-group input:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 10px rgba(242, 204, 15, 0.2);
}

/* Divisor con la palabra "o" */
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