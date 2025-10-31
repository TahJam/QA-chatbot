import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for error handling
client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 404) {
      throw new Error('Session not found or has expired')
    }
    if (error.response?.status === 400) {
      throw new Error(error.response.data?.detail || 'Invalid request')
    }
    if (error.response?.status === 500) {
      throw new Error('Server error. Please try again.')
    }
    throw error
  }
)

export const uploadDocument = async (url) => {
  const response = await client.post('/api/upload', { url })
  return response.data
}

export const sendChat = async (sessionId, query) => {
  const response = await client.post('/api/chat', {
    session_id: sessionId,
    query,
  })
  return response.data
}

export const getSessionStatus = async (sessionId) => {
  const response = await client.get(`/api/session/${sessionId}`)
  return response.data
}

export const deleteSession = async (sessionId) => {
  const response = await client.delete(`/api/session/${sessionId}`)
  return response.data
}

export const healthCheck = async () => {
  const response = await client.get('/health')
  return response.data
}

export default client
