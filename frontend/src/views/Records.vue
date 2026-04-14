<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex flex-column flex-sm-row justify-space-between align-start align-sm-end mb-12 pt-8 gap-4">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>个人</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">保养记录</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">保养报告</h1>
      </div>
      
      <div class="d-flex flex-column flex-sm-row gap-4 w-100 w-sm-auto">
        <v-select
          v-model="filterCar"
          :items="[{ title: '全部车辆', value: null }, ...carOptions]"
          variant="outlined"
          density="compact"
          class="vercel-input"
          style="min-width: 200px"
          hide-details
          placeholder="按车辆筛选"
          @update:model-value="fetchRecords"
        />
        <v-btn color="primary" variant="flat" to="/records/upload" prepend-icon="mdi-plus" class="font-weight-bold">录入报告</v-btn>
      </div>
    </header>

    <div v-if="loading" class="text-center py-16">
      <v-progress-circular indeterminate color="primary"></v-progress-circular>
    </div>

    <template v-else-if="records.length === 0">
      <div class="text-center py-16 text-muted border rounded-lg dashed bg-accents-1">
        <p class="text-h6 font-weight-bold">暂无记录</p>
        <v-btn variant="outlined" size="small" @click="filterCar = null; fetchRecords()" class="mt-2 text-dark font-weight-bold">清除筛选</v-btn>
      </div>
    </template>

    <div v-else>
      <!-- Desktop Table View -->
      <v-card variant="flat" class="border overflow-hidden d-none d-md-block">
        <v-table class="admin-table">
          <thead>
            <tr>
              <th class="px-6">保养日期</th>
              <th>项目</th>
              <th>车辆档案</th>
              <th>行驶里程</th>
              <th class="text-right px-6">费用</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in records" :key="r.id" class="table-row-hover cursor-pointer" @click="$router.push(`/records/${r.id}`)">
              <td class="px-6 py-5 font-weight-bold mono">{{ r.date }}</td>
              <td>
                <span class="font-weight-bold text-dark">{{ r.maintenance_type || '常规保养' }}</span>
              </td>
              <td>
                <span class="text-muted">{{ getCarName(r.car_id) }}</span>
              </td>
              <td>
                <span class="mono text-muted">{{ r.mileage?.toLocaleString() || '-' }} km</span>
              </td>
              <td class="text-right px-6 font-weight-bold mono text-dark">
                ¥ {{ r.cost?.toLocaleString(undefined, { minimumFractionDigits: 2 }) }}
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card>

      <!-- Mobile Card View -->
      <div class="d-md-none">
        <v-card
          v-for="r in records"
          :key="r.id"
          variant="flat"
          class="border mb-4 pa-6"
          @click="$router.push(`/records/${r.id}`)"
        >
          <div class="d-flex justify-space-between align-start mb-4">
            <div>
              <div class="text-caption font-weight-bold mono text-muted uppercase tracking-widest">{{ r.date }}</div>
              <h3 class="text-h6 font-weight-bold tracking-tight">{{ r.maintenance_type || '常规保养' }}</h3>
            </div>
            <div class="text-h6 font-weight-bold mono">¥{{ r.cost?.toLocaleString() }}</div>
          </div>
          <div class="d-flex justify-space-between text-caption text-muted font-weight-bold uppercase border-t pt-3">
             <span>{{ getCarName(r.car_id) }}</span>
             <span class="mono">{{ r.mileage?.toLocaleString() }} KM</span>
          </div>
        </v-card>
      </div>
      
      <!-- Pagination -->
      <div v-if="total > pageSize" class="d-flex justify-center mt-8">
        <v-pagination
          v-model="page"
          :length="Math.ceil(total / pageSize)"
          :total-visible="5"
          rounded="md"
          size="small"
          @update:model-value="fetchRecords"
        />
      </div>
    </div>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCarStore } from '../stores/car'
import { recordApi } from '../api/record'

const carStore = useCarStore()
const records = ref([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const pageSize = 20
const filterCar = ref(null)

const carOptions = computed(() =>
  carStore.cars.map(c => ({
    title: `${c.brand} ${c.model}`,
    value: c.id,
  }))
)

function getCarName(id) {
  const car = carStore.cars.find(c => c.id === id)
  return car ? `${car.brand} ${car.model}` : '未知车辆'
}

async function fetchRecords() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (filterCar.value) params.car_id = filterCar.value
    const res = await recordApi.list(params)
    records.value = res.data.items || []
    total.value = res.data.total || 0
  } catch {} finally {
    loading.value = false
  }
}

onMounted(async () => {
  await carStore.fetchCars()
  await fetchRecords()
})
</script>