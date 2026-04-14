<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <v-btn icon="mdi-arrow-left" variant="text" size="small" @click="$router.back()" class="mr-2" />
          <span>提醒</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">新建</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">设置保养提醒</h1>
      </div>
    </header>

    <div style="max-width: 800px; margin: 0 auto">
      <v-card variant="flat" class="border pa-8 bg-accents-1">
        <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">任务提醒</h2>
        <v-form @submit.prevent="handleSubmit">
          <v-row>
            <v-col cols="12" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">目标车辆</div>
              <v-select
                v-model="form.car_id"
                :items="carOptions"
                item-title="title"
                item-value="value"
                variant="outlined"
                density="compact"
                class="vercel-input bg-white"
                placeholder="请选择车辆"
                hide-details
              />
            </v-col>
            <v-col cols="12" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">触发方式</div>
              <v-select
                v-model="form.reminder_type"
                :items="[
                  { title: '按时间间隔', value: 'time' },
                  { title: '按行驶里程', value: 'km' },
                  { title: '混合（时间或里程）', value: 'both' },
                ]"
                item-title="title"
                item-value="value"
                variant="outlined"
                density="compact"
                class="vercel-input bg-white mono uppercase"
                hide-details
              />
            </v-col>
            
            <v-col v-if="form.reminder_type !== 'km'" cols="12" sm="6" class="mb-4">
               <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">目标日期</div>
               <v-text-field v-model="form.target_date" type="date" variant="outlined" density="compact" class="vercel-input bg-white mono" hide-details />
            </v-col>
            
            <v-col v-if="form.reminder_type !== 'time'" cols="12" sm="6" class="mb-4">
               <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">目标里程 (KM)</div>
               <v-text-field v-model="form.target_mileage" type="number" variant="outlined" density="compact" class="vercel-input bg-white mono" hide-details />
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
          :loading="saving"
          @click="handleSubmit"
        >
          创建提醒任务
        </v-btn>
        <v-btn variant="outlined" size="x-large" class="font-weight-bold py-8 px-10" @click="$router.back()">取消</v-btn>
      </div>
    </div>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCarStore } from '../stores/car'
import { reminderApi } from '../api/reminder'

const router = useRouter()
const carStore = useCarStore()
const saving = ref(false)

const form = ref({
  car_id: null,
  reminder_type: 'both',
  target_date: '',
  target_mileage: null,
})

const carOptions = computed(() =>
  carStore.cars.map(c => ({
    title: `${c.brand} ${c.model} (${c.plate_number || '无车牌'})`,
    value: c.id,
  }))
)

onMounted(async () => {
  await carStore.fetchCars()
  if (carStore.defaultCar) {
    form.value.car_id = carStore.defaultCar.id
  }
})

async function handleSubmit() {
  if (!form.value.car_id) return
  saving.value = true
  try {
    const data = { ...form.value }
    if (data.reminder_type !== 'km' && data.target_date) {
      data.target_date = data.target_date || null
    } else {
      data.target_date = null
    }
    if (data.reminder_type === 'time') {
      data.target_mileage = null
    }
    await reminderApi.create(data)
    router.push('/reminders')
  } catch (e) {
    alert('创建提醒任务失败')
  } finally {
    saving.value = false
  }
}
</script>