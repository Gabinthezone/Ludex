import axios from 'axios'

const api = axios.create({
  // Si estamos en producción, usa la URL de Render. Si estamos en local, usa el proxy /api
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Interceptor de respuesta para manejar tokens expirados
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (!refreshToken) throw new Error('No refresh token')
        
        const res = await axios.post('/api/token/refresh/', { refresh: refreshToken })
        localStorage.setItem('access_token', res.data.access)
        
        originalRequest.headers.Authorization = `Bearer ${res.data.access}`
        return axios(originalRequest)
      } catch (err) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.reload() // Forzar recarga para que pida login de nuevo
      }
    }
    return Promise.reject(error)
  }
)

export default api