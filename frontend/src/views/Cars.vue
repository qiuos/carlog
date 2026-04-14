<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>个人</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">车辆</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">所有车辆</h1>
      </div>
      <v-btn color="primary" variant="flat" size="large" to="/cars/add" class="font-weight-bold">新增车辆</v-btn>
    </header>

    <!-- Project-like Grid -->
    <v-row v-if="cars.length">
      <v-col v-for="car in cars" :key="car.id" cols="12" sm="6" lg="4">
        <v-card variant="flat" class="border pa-6 h-100 d-flex flex-column v-card--link" @click="$router.push(`/cars/${car.id}`)">
          <div class="d-flex justify-space-between align-start mb-6">
            <div>
              <h3 class="text-h5 font-weight-bold tracking-tight mb-1">{{ car.brand }} {{ car.model }}</h3>
              <div class="text-caption font-weight-bold mono uppercase text-muted tracking-wider">
                {{ car.plate_number || '无车牌' }}
              </div>
            </div>
            <v-chip v-if="car.is_default" color="primary" size="x-small" label class="font-weight-bold uppercase mono">默认</v-chip>
          </div>

          <div class="mb-8">
            <div class="d-flex justify-space-between py-2 border-b">
              <span class="text-caption text-muted font-weight-medium">登记年份</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ car.purchase_year || '-' }}</span>
            </div>
            <div class="d-flex justify-space-between py-2 border-b">
              <span class="text-caption text-muted font-weight-medium">累计里程</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ car.current_mileage?.toLocaleString() || 0 }} KM</span>
            </div>
          </div>

          <v-spacer />
          
          <div class="d-flex gap-2">
            <v-btn variant="outlined" size="small" class="font-weight-bold px-4" @click.stop="$router.push(`/cars/${car.id}`)">详情</v-btn>
            <v-btn v-if="!car.is_default" variant="text" size="small" class="font-weight-bold text-muted" @click.stop="setDefault(car.id)">设为默认</v-btn>
            <v-spacer />
            <v-btn icon="mdi-delete-outline" variant="text" size="small" color="error" @click.stop="confirmDelete(car)"></v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <div v-else class="text-center py-16 border rounded-lg dashed bg-accents-1">
      <h3 class="text-h6 font-weight-bold mb-2">库中无车</h3>
      <p class="text-muted mb-6">添加车辆后即可开始数字化保养报告管理</p>
      <v-btn color="primary" variant="flat" size="large" to="/cars/add">立即添加第一辆</v-btn>
    </div>

    <!-- Delete Confirmation -->
    <v-dialog v-model="deleteDialog" max-width="400">
      <v-card class="pa-4">
        <v-card-title class="px-0 pt-0 font-weight-bold">彻底删除车辆？</v-card-title>
        <v-card-text class="px-0 text-muted">
          确定要删除 <strong>{{ deleteTarget?.brand }} {{ deleteTarget?.model }}</strong> 吗？
          此操作将同步删除所有相关的保养记录和提醒，且不可恢复。
        </v-card-text>
        <v-card-actions class="px-0 pb-0 mt-4">
          <v-btn block color="error" size="large" @click="doDelete">确认删除</v-btn>
        </v-card-actions>
        <v-btn block variant="text" class="mt-2" @click="deleteDialog = false">我再想想</v-btn>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useCarStore } from '../stores/car'

const carStore = useCarStore()
const cars = ref([])
const deleteDialog = ref(false)
const deleteTarget = ref(null)

onMounted(async () => {
  await carStore.fetchCars()
  cars.value = carStore.cars
})

async function setDefault(id) {
  await carStore.setDefault(id)
  cars.value = carStore.cars
}

function confirmDelete(car) {
  deleteTarget.value = car
  deleteDialog.value = true
}

async function doDelete() {
  await carStore.deleteCar(deleteTarget.value.id)
  cars.value = carStore.cars
  deleteDialog.value = false
}
</script>