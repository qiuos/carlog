<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <v-btn icon="mdi-arrow-left" variant="text" size="small" @click="$router.back()" class="mr-2" />
          <span>车辆</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">{{ isEdit ? '编辑' : '新增' }}</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">{{ isEdit ? '编辑车辆信息' : '新增车辆档案' }}</h1>
      </div>
    </header>

    <div style="max-width: 800px; margin: 0 auto">
      <v-card variant="flat" class="border pa-8 bg-accents-1">
        <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">车辆信息</h2>
        <v-form @submit.prevent="handleSubmit" ref="vf">
          <v-row>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">品牌</div>
              <v-text-field v-model="form.brand" variant="outlined" density="compact" class="vercel-input bg-white" placeholder="如：丰田" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">型号</div>
              <v-text-field v-model="form.model" variant="outlined" density="compact" class="vercel-input bg-white" placeholder="如：凯美瑞 2021款" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">车牌号</div>
              <v-text-field v-model="form.plate_number" variant="outlined" density="compact" class="vercel-input mono uppercase bg-white" placeholder="如：京A12345" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">购车年份</div>
              <v-text-field v-model="form.purchase_year" type="number" variant="outlined" density="compact" class="vercel-input mono bg-white" placeholder="2021" hide-details />
            </v-col>
            <v-col cols="12">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">当前里程 (KM)</div>
              <v-text-field v-model="form.current_mileage" type="number" variant="outlined" density="compact" class="vercel-input mono bg-white" hide-details />
            </v-col>
          </v-row>
        </v-form>
      </v-card>

      <div class="d-flex gap-4 mt-8">
        <v-btn
          size="x-large"
          color="primary"
          variant="flat"
          class="font-weight-bold py-8 flex-grow-1"
          :loading="loading"
          @click="handleSubmit"
        >
          {{ isEdit ? '更新车辆信息' : '创建车辆档案' }}
        </v-btn>
        <v-btn variant="outlined" size="x-large" class="font-weight-bold py-8 px-10" @click="$router.back()">取消</v-btn>
      </div>
    </div>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCarStore } from '../stores/car'

const route = useRoute()
const router = useRouter()
const carStore = useCarStore()

const isEdit = computed(() => !!route.params.id)
const loading = ref(false)
const form = ref({
  brand: '',
  model: '',
  plate_number: '',
  purchase_year: null,
  current_mileage: 0,
})
const vf = ref(null)

onMounted(async () => {
  if (isEdit.value) {
    await carStore.fetchCars()
    const car = carStore.cars.find(c => c.id === Number(route.params.id))
    if (car) {
      form.value = {
        brand: car.brand || '',
        model: car.model || '',
        plate_number: car.plate_number || '',
        purchase_year: car.purchase_year,
        current_mileage: car.current_mileage,
      }
    }
  }
})

async function handleSubmit() {
  loading.value = true
  try {
    const data = { ...form.value }
    if (!data.brand) delete data.brand
    if (!data.model) delete data.model
    if (!data.plate_number) delete data.plate_number
    if (!data.purchase_year) delete data.purchase_year

    if (isEdit.value) {
      await carStore.updateCar(Number(route.params.id), data)
    } else {
      await carStore.addCar(data)
    }
    router.push('/cars')
  } catch {
  } finally {
    loading.value = false
  }
}
</script>