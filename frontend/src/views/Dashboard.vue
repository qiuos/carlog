<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex flex-column flex-sm-row justify-space-between align-start align-sm-end mb-12 pt-8 gap-4">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>个人</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">概览</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">仪表盘</h1>
      </div>
    </header>

    <!-- Project-like Metrics -->
    <v-row class="mb-12">
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border py-4 px-6 h-100">
          <div class="text-caption text-muted uppercase font-weight-bold tracking-wider mb-2">总花费</div>
          <div class="text-h4 font-weight-bold mono tracking-tighter">¥{{ summary.total_cost?.toLocaleString(undefined, { minimumFractionDigits: 2 }) || '0.00' }}</div>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border py-4 px-6 h-100">
          <div class="text-caption text-muted uppercase font-weight-bold tracking-wider mb-2">保养次数</div>
          <div class="text-h4 font-weight-bold mono tracking-tighter">{{ summary.total_records || 0 }}</div>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border py-4 px-6 h-100">
          <div class="text-caption text-muted uppercase font-weight-bold tracking-wider mb-2">单次平均</div>
          <div class="text-h4 font-weight-bold mono tracking-tighter">¥{{ summary.average_cost?.toFixed(2) || '0.00' }}</div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Activity Section -->
    <section>
      <div class="d-flex justify-space-between align-center mb-6">
        <h2 class="text-h5 font-weight-bold">最近活动</h2>
        <v-btn variant="text" size="small" to="/records" class="text-primary font-weight-bold">查看所有记录 <v-icon icon="mdi-arrow-right" class="ml-1" size="14"/></v-btn>
      </div>

      <v-card variant="flat" class="border overflow-hidden">
        <v-table class="admin-table">
          <thead>
            <tr>
              <th class="px-6 py-4">项目名称</th>
              <th>车辆</th>
              <th>里程</th>
              <th>日期</th>
              <th class="text-right px-6">金额</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="recentRecords.length === 0">
              <tr>
                <td colspan="5" class="text-center py-16 text-muted">目前尚无保养记录</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="r in recentRecords" :key="r.id" class="table-row-hover cursor-pointer" @click="$router.push(`/records/${r.id}`)">
                <td class="px-6 py-5">
                  <span class="font-weight-bold text-dark">{{ r.maintenance_type || '常规保养' }}</span>
                </td>
                <td><span class="text-muted">{{ r.car_brand }} {{ r.car_model }}</span></td>
                <td><span class="mono text-muted">{{ r.mileage ? r.mileage.toLocaleString() : '-' }} km</span></td>
                <td><span class="text-muted">{{ r.date }}</span></td>
                <td class="text-right px-6 font-weight-bold mono text-dark">¥{{ r.cost?.toLocaleString() || 0 }}</td>
              </tr>
            </template>
          </tbody>
        </v-table>
      </v-card>
    </section>

    <!-- Reminders Sidebar/Section -->
    <section class="mt-16">
      <h2 class="text-h5 font-weight-bold mb-6">即将到期</h2>
      <v-row v-if="overdueReminders.length">
        <v-col v-for="r in overdueReminders" :key="r.id" cols="12" sm="6" lg="4">
          <v-card variant="flat" class="border pa-6">
            <div class="d-flex justify-space-between align-start mb-4">
              <v-chip size="x-small" color="error" variant="flat" class="font-weight-bold uppercase">已逾期</v-chip>
              <div class="text-caption text-muted mono">{{ r.target_date }}</div>
            </div>
            <div class="text-h6 font-weight-bold mb-1">{{ r.car_brand }} {{ r.car_model }}</div>
            <div class="text-caption text-muted mb-4">建议进行定期常规保养检查</div>
            <v-btn block size="large" variant="flat" color="primary" class="font-weight-bold">立即处理</v-btn>
          </v-card>
        </v-col>
      </v-row>
      <div v-else class="text-center py-16 border rounded bg-accents-1 border-dashed">
        <p class="text-muted mb-0 font-weight-medium">暂时没有需要处理的提醒事项</p>
      </div>
    </section>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { statsApi } from '../api/stats'
import { reminderApi } from '../api/reminder'
import { recordApi } from '../api/record'

const summary = ref({})
const overdueReminders = ref([])
const recentRecords = ref([])

onMounted(async () => {
  try {
    const [s, r] = await Promise.all([
      statsApi.summary(),
      recordApi.list({ page: 1, page_size: 5 }),
    ])
    summary.value = s.data
    recentRecords.value = r.data.items || []
  } catch {}

  try {
    const rem = await reminderApi.list()
    overdueReminders.value = (rem.data || []).filter(r => {
      const dateOverdue = r.target_date && new Date(r.target_date) <= new Date()
      const kmOverdue = r.target_mileage && true // simplified
      return r.is_active && (dateOverdue || kmOverdue)
    })
  } catch {}
})
</script>