import api from './index'

export const auth = {
  login(data) {
    return api.post('/auth/login', data)
  },
  logout() {
    return api.post('/auth/logout')
  },
  changePassword(data) {
    return api.put('/auth/change-password', data)
  },
  updateProfile(data) {
    return api.put('/auth/profile', data)
  },
}