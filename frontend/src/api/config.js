import api from './index'

export const configApi = {
  getMaintenanceTypes() {
    return api.get('/config/maintenance-types')
  },
  getMaintenanceItems() {
    return api.get('/config/maintenance-items')
  },
  updateMaintenanceTypes(types) {
    return api.put('/config/maintenance-types', types)
  },
  updateMaintenanceItems(items) {
    return api.put('/config/maintenance-items', items)
  },
}
