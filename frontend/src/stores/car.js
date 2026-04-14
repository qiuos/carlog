import { defineStore } from 'pinia'
import { ref } from 'vue'
import { carApi } from '../api/car'

export const useCarStore = defineStore('car', () => {
  const cars = ref([])
  const defaultCar = ref(null)

  async function fetchCars() {
    const res = await carApi.list()
    cars.value = res.data
    defaultCar.value = cars.value.find(c => c.is_default) || cars.value[0] || null
  }

  async function addCar(data) {
    await carApi.create(data)
    await fetchCars()
  }

  async function updateCar(id, data) {
    await carApi.update(id, data)
    await fetchCars()
  }

  async function deleteCar(id) {
    await carApi.delete(id)
    await fetchCars()
  }

  async function setDefault(id) {
    await carApi.setDefault(id)
    await fetchCars()
  }

  return { cars, defaultCar, fetchCars, addCar, updateCar, deleteCar, setDefault }
})