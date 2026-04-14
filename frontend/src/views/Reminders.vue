<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>个人</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">全局提醒</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">保养提醒</h1>
      </div>
      <v-btn color="primary" variant="flat" size="large" to="/reminders/add" class="font-weight-bold">创建任务提醒</v-btn>
    </header>

    <v-row v-if="reminders.length === 0">
      <v-col cols="12" class="text-center py-16">
        <v-card variant="flat" class="border dashed bg-accents-1 pa-16">
          <v-icon size="48" class="mb-4 opacity-10">mdi-bell-outline</v-icon>
          <p class="text-caption font-weight-bold uppercase tracking-widest text-muted">暂无活跃的提醒任务</p>
        </v-card>
      </v-col>
    </v-row>

    <v-row v-else>
      <v-col v-for="r in reminders" :key="r.id" cols="12" sm="6" lg="4">
        <v-card variant="flat" class="border pa-6 h-100 d-flex flex-column" :class="{ 'opacity-50 grayscale': !r.is_active }">
          <div class="d-flex justify-space-between align-start mb-6">
            <div>
              <h3 class="text-h6 font-weight-bold tracking-tight mb-1">{{ r.car_brand }} {{ r.car_model }}</h3>
              <div class="text-caption font-weight-bold mono uppercase text-muted tracking-widest">
                {{ r.reminder_type === 'time' ? '按时间触发' : r.reminder_type === 'km' ? '按里程触发' : '混合触发' }}
              </div>
            </div>
            <v-chip :color="r.is_active ? 'warning' : 'default'" size="x-small" label class="mono font-weight-bold uppercase">
              {{ r.is_active ? '活跃' : '已暂停' }}
            </v-chip>
          </div>

          <div class="mb-8">
            <div v-if="r.target_date" class="d-flex justify-space-between py-2 border-b">
              <span class="text-caption text-muted font-weight-medium uppercase">目标日期</span>
              <span class="text-body-2 font-weight-bold mono" :class="isOverdue(r.target_date) ? 'text-error' : 'text-dark'">
                {{ r.target_date }}
                <span v-if="isOverdue(r.target_date)" class="ml-1">[!]</span>
              </span>
            </div>
            <div v-if="r.target_mileage" class="d-flex justify-space-between py-2 border-b">
              <span class="text-caption text-muted font-weight-medium uppercase">目标里程</span>
              <span class="text-body-2 font-weight-bold mono text-dark">{{ r.target_mileage?.toLocaleString() }} KM</span>
            </div>
          </div>

          <v-spacer />
          
          <div class="d-flex gap-2">
            <v-btn variant="outlined" size="small" class="font-weight-bold px-4 mono uppercase" @click="toggleReminder(r)">
              {{ r.is_active ? '暂停' : '启用' }}
            </v-btn>
            <v-spacer />
            <v-btn icon="mdi-delete-outline" variant="text" size="small" color="error" @click="deleteReminder(r.id)" />
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { reminderApi } from '../api/reminder'

const reminders = ref([])

async function fetchReminders() {
  try {
    const res = await reminderApi.list()
    reminders.value = res.data || []
  } catch {}
}

async function toggleReminder(r) {
  try {
    await reminderApi.toggle(r.id)
    await fetchReminders()
  } catch {}
}

async function deleteReminder(id) {
  if (confirm('确认删除该提醒？')) {
    await reminderApi.delete(id)
    await fetchReminders()
  }
}

function isOverdue(date) {
  return new Date(date) <= new Date()
}

onMounted(fetchReminders)
</script>