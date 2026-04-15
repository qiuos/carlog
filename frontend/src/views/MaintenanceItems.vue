<template>
  <v-container class="pb-16 px-6" fluid>
    <header class="mb-12 pt-8">
      <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
        <v-btn icon="mdi-arrow-left" variant="text" size="small" @click="$router.push('/settings')" class="mr-2" />
        <span>保养配置</span>
        <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
        <span class="text-dark">保养项目</span>
      </div>
      <h1 class="text-h3 font-weight-bold mb-0">保养项目管理</h1>
    </header>

    <div style="max-width: 600px">
      <!-- 添加 -->
      <div class="d-flex gap-4 mb-8">
        <v-text-field
          v-model="newItem"
          variant="outlined"
          density="compact"
          class="vercel-input"
          placeholder="输入新的保养项目"
          hide-details
          @keyup.enter="addItem"
        />
        <v-btn color="primary" variant="flat" class="font-weight-bold" style="min-width: 80px" @click="addItem">添加</v-btn>
      </div>

      <!-- 列表 -->
      <v-card variant="flat" class="border">
        <div v-for="(item, i) in items" :key="i" class="d-flex align-center justify-space-between px-6 py-4" :class="{ 'border-t': i > 0 }">
          <span class="font-weight-bold">{{ item }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" color="error" @click="removeItem(i)"></v-btn>
        </div>
        <div v-if="items.length === 0" class="text-center py-10 text-muted">
          <p class="mb-0">暂无保养项目</p>
        </div>
      </v-card>
    </div>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { configApi } from '../api/config'

const items = ref([])
const newItem = ref('')

async function fetchItems() {
  try {
    const res = await configApi.getMaintenanceItems()
    items.value = res.data || []
  } catch {}
}

async function saveItems() {
  try {
    const res = await configApi.updateMaintenanceItems(items.value)
    items.value = res.data || []
  } catch (e) {
    alert('保存失败：' + (e.response?.data?.detail || e.message))
  }
}

function addItem() {
  const val = newItem.value.trim()
  if (!val || items.value.includes(val)) return
  items.value.push(val)
  newItem.value = ''
  saveItems()
}

function removeItem(index) {
  items.value.splice(index, 1)
  saveItems()
}

onMounted(fetchItems)
</script>
