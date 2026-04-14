import api from './index'

export const statsApi = {
  costTrend(params = {}) {
    return api.get('/stats/cost-trend', { params })
  },
  typeDistribution(params = {}) {
    return api.get('/stats/type-distribution', { params })
  },
  mileageTrend(params = {}) {
    return api.get('/stats/mileage-trend', { params })
  },
  summary(params = {}) {
    return api.get('/stats/summary', { params })
  },
}