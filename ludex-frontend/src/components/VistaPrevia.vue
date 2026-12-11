<script setup>
defineProps({ 
  juego: Object 
})
defineEmits(['cerrar'])
</script>

<template>
  <div class="modal-overlay" @click.self="$emit('cerrar')">
    <div class="modal-content">
      <button class="btn-cerrar" @click="$emit('cerrar')">×</button>
      
      <div class="modal-body">
        <!-- Imagen de Portada -->
        <div class="modal-img">
          <img 
            v-if="juego.portada" 
            :src="juego.portada.startsWith('http') ? juego.portada : `https://ludex-vj0i.onrender.com${juego.portada}`" 
            :alt="juego.titulo" 
          />
          <div v-else class="sin-imagen">Sin Portada</div>
        </div>
        
        <!-- Información del Juego -->
        <div class="modal-info">
          <h2>{{ juego.titulo }}</h2>
          
          <!-- NUEVA SECCIÓN: Descripción -->
          <div v-if="juego.descripcion" class="descripcion-container">
            <p class="descripcion">{{ juego.descripcion }}</p>
          </div>
          
          <div class="info-group">
            <p><strong>Año:</strong> {{ juego.anio_lanzamiento }}</p>
            <p><strong>Desarrolladora:</strong> {{ juego.desarrolladora || 'No especificada' }}</p>
            <p><strong>Plataforma:</strong> {{ juego.plataforma || 'No especificada' }}</p>
            <p><strong>Géneros:</strong> {{ juego.genero || 'No especificados' }}</p>
          </div>
          
          <h3 class="precio">${{ juego.precio }} MXN</h3>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed; 
  top: 0; 
  left: 0; 
  width: 100vw; 
  height: 100vh;
  background: rgba(5, 0, 13, 0.85);
  display: flex; 
  justify-content: center; 
  align-items: center; 
  z-index: 1000;
  backdrop-filter: blur(5px);
}

.modal-content {
  background: var(--bg-panel); 
  border-radius: 12px; 
  width: 90%; 
  max-width: 800px;
  position: relative; 
  overflow: hidden; 
  box-shadow: 0 10px 30px rgba(0,0,0,0.8), 0 0 20px rgba(242, 204, 15, 0.2);
  border: 1px solid var(--primary);
  animation: aparecer 0.3s ease-out;
}

@keyframes aparecer {
  from { opacity: 0; transform: scale(0.95); }
  to { opacity: 1; transform: scale(1); }
}

.btn-cerrar {
  position: absolute; 
  top: 15px; 
  right: 15px; 
  background: var(--primary); 
  color: white;
  border: 1px solid var(--primary-light);
  border-radius: 50%; 
  width: 35px; 
  height: 35px; 
  padding: 0; 
  font-size: 20px; 
  line-height: 1;
  z-index: 10; 
  cursor: pointer;
  transition: 0.2s;
  display: flex;
  justify-content: center;
  align-items: center;
}

.btn-cerrar:hover { 
  background: #d32f2f; 
  transform: scale(1.1); 
}

.modal-body { 
  display: flex; 
  flex-direction: column; 
}

@media (min-width: 650px) { 
  .modal-body { flex-direction: row; } 
}

.modal-img { 
  width: 100%; 
  max-height: 400px; 
  background: var(--bg-main); 
}

@media (min-width: 650px) { 
  .modal-img { 
    width: 45%; 
    max-height: 550px; 
  } 
}

.modal-img img { 
  width: 100%; 
  height: 100%; 
  object-fit: cover; 
}

.sin-imagen { 
  display: flex; 
  height: 100%; 
  min-height: 300px; 
  align-items: center; 
  justify-content: center; 
  color: var(--text-muted); 
  font-style: italic;
}

.modal-info { 
  padding: 35px; 
  width: 100%; 
  display: flex; 
  flex-direction: column; 
  justify-content: center; 
}

@media (min-width: 650px) { 
  .modal-info { width: 55%; } 
}

.modal-info h2 { 
  color: var(--accent); 
  margin-top: 0; 
  font-size: 1.8rem; 
  line-height: 1.2;
  margin-bottom: 15px;
}

/* --- Estilos para la nueva Descripción --- */
.descripcion-container {
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid var(--primary-light);
}

.descripcion {
  color: var(--text-muted);
  font-size: 0.95rem;
  line-height: 1.5;
  font-style: italic;
  margin: 0;
}

.info-group p { 
  margin: 12px 0; 
  color: var(--text-main); 
  font-size: 1.05rem; 
}

.info-group p strong { 
  color: var(--text-muted); 
  font-weight: normal; 
  display: inline-block;
  width: 130px;
}

.precio {
  color: var(--accent);
  font-size: 2rem;
  margin-top: 25px;
  border-top: 1px solid var(--primary-light);
  padding-top: 15px;
}
</style>