<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const toasts = ref([])
let idCounter = 0

function mostrarToast(event) {
  const { mensaje, tipo = 'error', duracion = 3000 } = event.detail
  const id = idCounter++
  
  toasts.value.push({ id, mensaje, tipo })
  
  setTimeout(() => {
    toasts.value = toasts.value.filter(t => t.id !== id)
  }, duracion)
}

onMounted(() => {
  window.addEventListener('mostrar-toast', mostrarToast)
})

onUnmounted(() => {
  window.removeEventListener('mostrar-toast', mostrarToast)
})
</script>

<template>
  <div class="toast-container">
    <transition-group name="toast">
      <div 
        v-for="toast in toasts" 
        :key="toast.id" 
        class="toast" 
        :class="toast.tipo"
      >
        <span class="icono">{{ toast.tipo === 'exito' ? '✅' : '⚠️' }}</span>
        <p>{{ toast.mensaje }}</p>
      </div>
    </transition-group>
  </div>
</template>

<style scoped>
.toast-container {
  position: fixed;
  top: 80px;
  right: 20px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 10px;
  pointer-events: none; /* Para que no bloqueen los clics */
}

.toast {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 250px;
  max-width: 350px;
  padding: 12px 16px;
  background: var(--bg-panel);
  border: 1px solid var(--primary-light);
  border-left: 4px solid #ff5252; /* Rojo por defecto */
  border-radius: 6px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.6);
  pointer-events: auto;
}

.toast.exito {
  border-left-color: var(--accent); /* Amarillo */
  box-shadow: 0 0 15px rgba(242, 204, 15, 0.2);
}

.toast.error {
  border-left-color: #ff5252; /* Rojo */
  box-shadow: 0 0 15px rgba(255, 82, 82, 0.2);
}

.toast p {
  margin: 0;
  color: var(--text-main);
  font-size: 14px;
}

.icono {
  font-size: 18px;
}

/* Animaciones */
.toast-enter-active, .toast-leave-active {
  transition: all 0.3s ease;
}
.toast-enter-from, .toast-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>