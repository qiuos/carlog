import api from './index'

export const carApi = {
  list() {
    return api.get('/cars')
  },
  get(id) {
    return api.get(`/cars/${id}`)
  },
  create(data) {
    return api.post('/cars', data)
  },
  update(id, data) {
    return api.put(`/cars/${id}`, data)
  },
  delete(id) {
    return api.delete(`/cars/${id}`)
  },
  setDefault(id) {
    return api.post(`/cars/${id}/set-default`)
  },
}