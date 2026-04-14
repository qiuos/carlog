<template>
  <v-container class="pb-16 px-6" fluid>
    <div v-if="!car" class="text-center py-16">
      <v-progress-circular indeterminate color="primary" />
    </div>

    <template v-else>
      <!-- Header -->
      <header class="d-flex justify-space-between align-end mb-12 pt-8">
        <div>
          <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
            <v-btn icon="mdi-arrow-left" variant="text" size="small" @click="$router.back()" class="mr-2" />
            <span>车辆</span>
            <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
            <span class="text-dark">车辆档案</span>
          </div>
          <h1 class="text-h3 font-weight-bold mb-0">{{ car.brand }} {{ car.model }}</h1>
        </div>
        <div class="d-flex gap-2">
          <v-btn variant="outlined" :to="`/cars/${car.id}/edit`" prepend-icon="mdi-pencil">编辑信息</v-btn>
          <v-chip v-if="car.is_default" variant="flat" color="primary" class="font-weight-bold uppercase mono ml-2" size="small">默认</v-chip>
        </div>
      </header>

      <v-row>
        <!-- Specs Section -->
        <v-col cols="12" lg="4">
          <v-card variant="flat" class="border pa-8 mb-6 h-100">
            <div class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-6 border-b pb-2">车辆信息</div>
            <div class="d-flex justify-space-between py-3 border-b">
              <span class="text-caption text-muted font-weight-medium uppercase">车牌号</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ car.plate_number || '未设置' }}</span>
            </div>
            <div class="d-flex justify-space-between py-3 border-b">
              <span class="text-caption text-muted font-weight-medium uppercase">登记年份</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ car.purchase_year || '-' }}</span>
            </div>
            <div class="d-flex justify-space-between py-3 border-b">
              <span class="text-caption text-muted font-weight-medium uppercase">总里程</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ car.current_mileage?.toLocaleString() || 0 }} KM</span>
            </div>
          </v-card>
        </v-col>

        <!-- Active Alerts / Reminders -->
        <v-col cols="12" lg="8">
          <v-card variant="flat" class="border pa-8 h-100">
            <div class="d-flex justify-space-between align-center mb-6 border-b pb-2">
              <div class="text-caption font-weight-bold text-muted uppercase tracking-widest">活跃提醒</div>
              <v-btn variant="text" size="small" class="font-weight-bold mono uppercase" to="/reminders/add">+ 新建提醒</v-btn>
            </div>
            
            <div v-if="reminders.length === 0" class="text-center py-10 text-muted italic bg-accents-1 rounded border border-dashed">
               <p class="mb-0 text-caption font-weight-bold uppercase">暂无活跃的提醒任务</p>
            </div>
            
            <v-table v-else class="admin-table">
              <thead>
                <tr>
                  <th class="px-0">类型</th>
                  <th>目标阈值</th>
                  <th class="text-right px-0">状态</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="r in reminders" :key="r.id">
                  <td class="px-0 font-weight-bold uppercase text-caption">
                    {{ r.reminder_type === 'time' ? '按时间' : r.reminder_type === 'km' ? '按里程' : '混合' }}
                  </td>
                  <td class="mono text-muted text-caption">
                    <span v-if="r.target_date">{{ r.target_date }}</span>
                    <span v-if="r.target_mileage"> ({{ r.target_mileage.toLocaleString() }}km)</span>
                  </td>
                  <td class="text-right px-0">
                    <v-chip :color="r.is_active ? 'success' : 'accents-3'" size="x-small" label class="mono font-weight-bold uppercase">
                      {{ r.is_active ? '活跃' : '暂停' }}
                    </v-chip>
                  </td>
                </tr>
              </tbody>
            </v-table>
          </v-card>
        </v-col>
      </v-row>

      <!-- History Audit Table -->
      <section class="mt-12">
        <h2 class="text-h5 font-weight-bold mb-6">历史维护档案</h2>
        <v-card variant="flat" class="border overflow-hidden">
          <v-table class="admin-table">
            <thead>
              <tr>
                <th class="px-6">记录日期</th>
                <th>保养类型</th>
                <th>里程</th>
                <th class="text-right px-6">费用</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="records.length === 0">
                <td colspan="4" class="text-center py-10 text-muted italic mono uppercase">暂无记录</td>
              </tr>
              <tr v-for="r in records" :key="r.id" class="table-row-hover cursor-pointer" @click="$router.push(`/records/${r.id}`)">
                <td class="px-6 py-4 mono font-weight-bold">{{ r.date }}</td>
                <td><span class="text-dark font-weight-medium">{{ r.maintenance_type || '常规保养' }}</span></td>
                <td class="mono text-muted">{{ r.mileage?.toLocaleString() || '-' }} KM</td>
                <td class="text-right px-6 font-weight-bold mono">¥{{ r.cost?.toLocaleString() }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </section>
    </template>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { carApi } from '../api/car'
import { recordApi } from '../api/record'
import { reminderApi } from '../api/reminder'

const route = useRoute()
const car = ref(null)
const records = ref([])
const reminders = ref([])

onMounted(async () => {
  try {
    const id = Number(route.params.id)
    const [carRes, recRes, remRes] = await Promise.all([
      carApi.get(id),
      recordApi.list({ car_id: id, page: 1, page_size: 50 }),
      reminderApi.list(),
    ])
    car.value = carRes.data
    records.value = recRes.data.items || []
    reminders.value = (remRes.data || []).filter(r => r.car_id === id)
  } catch {}
})
</script>