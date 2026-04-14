import api from './index'

export const adminApi = {
  getConfigs() {
    return api.get('/admin/config')
  },
  updateConfigs(data) {
    return api.put('/admin/config', data)
  },
  listUsers() {
    return api.get('/admin/users')
  },
  createUser(data) {
    return api.post('/admin/users', data)
  },
  resetPassword(userId, newPassword) {
    return api.put(`/admin/users/${userId}/reset-password`, { new_password: newPassword })
  },
  toggleAdmin(userId) {
    return api.put(`/admin/users/${userId}/toggle-admin`)
  },
  deleteUser(userId) {
    return api.delete(`/admin/users/${userId}`)
  },
}