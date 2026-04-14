import api from './index'

export const recordApi = {
  list(params = {}) {
    return api.get('/records', { params })
  },
  get(id) {
    return api.get(`/records/${id}`)
  },
  upload(formData) {
    return api.post('/records/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
    })
  },
  create(data) {
    return api.post('/records', data)
  },
  update(id, data) {
    return api.put(`/records/${id}`, data)
  },
  delete(id) {
    return api.delete(`/records/${id}`)
  },
}