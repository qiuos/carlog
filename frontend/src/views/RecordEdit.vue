<template>
  <v-container class="pb-16 px-6" fluid>
    <div v-if="!record" class="text-center py-16">
      <v-progress-circular indeterminate color="primary" />
    </div>

    <template v-else>
      <!-- Header -->
      <header class="d-flex justify-space-between align-end mb-12 pt-8">
        <div>
          <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
            <v-btn icon="mdi-arrow-left" variant="text" size="small" @click="$router.back()" class="mr-2" />
            <span>记录</span>
            <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
            <span class="text-dark">编辑</span>
          </div>
          <h1 class="text-h3 font-weight-bold mb-0">编辑记录</h1>
        </div>
      </header>

      <div style="max-width: 800px; margin: 0 auto">
        <v-card variant="flat" class="border pa-8 bg-accents-1">
          <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">数据编辑</h2>
          <v-row>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">保养日期</div>
              <v-text-field v-model="form.date" type="date" variant="outlined" density="compact" class="vercel-input mono bg-white" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">里程数 (KM)</div>
              <v-text-field v-model="form.mileage" type="number" variant="outlined" density="compact" class="vercel-input mono bg-white" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">总金额</div>
              <v-text-field v-model="form.cost" type="number" variant="outlined" density="compact" class="vercel-input mono bg-white" prefix="¥" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">保养类型</div>
              <v-select
                v-model="form.maintenance_type"
                :items="maintenanceTypes"
                variant="outlined"
                density="compact"
                class="vercel-input mono uppercase bg-white"
                hide-details
              />
            </v-col>
            <v-col cols="12" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">保养项目</div>
              <v-combobox
                v-model="form.items"
                :items="maintenanceItems"
                variant="outlined"
                density="compact"
                class="vercel-input bg-white"
                multiple
                chips
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
               <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">商家名称</div>
               <v-text-field v-model="form.shop_name" variant="outlined" density="compact" class="vercel-input bg-white" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
               <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">商家类型</div>
               <v-select v-model="form.shop_type" :items="['4S店', '连锁店', '路边店', '其他']" variant="outlined" density="compact" class="vercel-input bg-white" hide-details />
            </v-col>
            <v-col cols="12">
               <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">备注</div>
               <v-textarea v-model="form.notes" variant="outlined" density="compact" class="vercel-input bg-white" rows="2" hide-details />
            </v-col>
          </v-row>
        </v-card>

        <div class="d-flex gap-4 mt-8">
          <v-btn
            size="x-large"
            color="primary"
            variant="flat"
            class="font-weight-bold py-8 flex-grow-1"
            :loading="saving"
            @click="handleSave"
          >
            保存修改
          </v-btn>
          <v-btn variant="outlined" size="x-large" class="font-weight-bold py-8 px-10" @click="$router.back()">取消</v-btn>
        </div>
      </div>
    </template>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { recordApi } from '../api/record'
import { configApi } from '../api/config'

const route = useRoute()
const router = useRouter()
const record = ref(null)
const saving = ref(false)
const maintenanceTypes = ref(['大保养', '小保养', '维修', '其他'])
const maintenanceItems = ref(['机油', '机滤', '空滤', '空调滤', '刹车油', '防冻液', '火花塞', '轮胎', '刹车片', '雨刮器'])

const form = ref({
  date: '',
  mileage: null,
  maintenance_type: '',
  items: [],
  cost: null,
  shop_name: '',
  shop_type: '',
  notes: '',
})

onMounted(async () => {
  // Load config
  try {
    const [typesRes, itemsRes] = await Promise.all([
      configApi.getMaintenanceTypes(),
      configApi.getMaintenanceItems(),
    ])
    if (typesRes.data?.length) maintenanceTypes.value = typesRes.data
    if (itemsRes.data?.length) maintenanceItems.value = itemsRes.data
  } catch {}
  try {
    const res = await recordApi.get(Number(route.params.id))
    record.value = res.data
    form.value = {
      date: res.data.date || '',
      mileage: res.data.mileage,
      maintenance_type: res.data.maintenance_type || '',
      items: res.data.items || [],
      cost: res.data.cost,
      shop_name: res.data.shop_name || '',
      shop_type: res.data.shop_type || '',
      notes: res.data.notes || '',
    }
  } catch {}
})

async function handleSave() {
  saving.value = true
  try {
    const data = { ...form.value }
    Object.keys(data).forEach(k => {
      if (data[k] === '' || data[k] === null) delete data[k]
    })
    await recordApi.update(Number(route.params.id), data)
    router.push(`/records/${route.params.id}`)
  } catch (e) {
    alert('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saving.value = false
  }
}
</script>