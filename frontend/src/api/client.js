import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Videos API
export const videosApi = {
  list: (params) => api.get('/videos', { params }),
  get: (id) => api.get(`/videos/${id}`),
  upload: (formData, onProgress) => 
    api.post('/videos/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onProgress,
    }),
  delete: (id) => api.delete(`/videos/${id}`),
  getViolations: (id, params) => api.get(`/videos/${id}/violations`, { params }),
}

// Violations API
export const violationsApi = {
  list: (params) => api.get('/violations', { params }),
  get: (id) => api.get(`/violations/${id}`),
  update: (id, data) => api.patch(`/violations/${id}`, data),
  confirm: (id) => api.post(`/violations/${id}/confirm`),
  markFalsePositive: (id) => api.post(`/violations/${id}/false-positive`),
  delete: (id) => api.delete(`/violations/${id}`),
  getStats: () => api.get('/violations/stats'),
  getEvidence: (id, frameIndex) => 
    api.get(`/violations/${id}/evidence/${frameIndex}`, { responseType: 'blob' }),
}

export default api
