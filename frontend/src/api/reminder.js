import api from './index'

export const reminderApi = {
  list() {
    return api.get('/reminders')
  },
  create(data) {
    return api.post('/reminders', data)
  },
  update(id, data) {
    return api.put(`/reminders/${id}`, data)
  },
  delete(id) {
    return api.delete(`/reminders/${id}`)
  },
  toggle(id) {
    return api.put(`/reminders/${id}/toggle`)
  },
}