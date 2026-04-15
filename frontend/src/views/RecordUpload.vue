<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>记录</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">录入报告</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">记录保养</h1>
      </div>
      <div class="d-flex align-center gap-2">
         <div class="text-caption font-weight-bold mono uppercase tracking-widest text-muted">
           步骤 {{ step }} / 2
         </div>
      </div>
    </header>

    <div style="max-width: 800px; margin: 0 auto">
      <!-- Step 1: Upload -->
      <div v-if="step === 1">
        <section class="mb-12">
          <h2 class="text-h6 font-weight-bold mb-6 uppercase tracking-widest border-b pb-4">目标车辆</h2>
          <v-select
            v-model="carId"
            :items="carOptions"
            item-title="title"
            item-value="value"
            variant="outlined"
            density="comfortable"
            class="vercel-input"
            placeholder="请从车库中选择车辆"
            hide-details
          />
        </section>

        <section class="mb-12">
          <h2 class="text-h6 font-weight-bold mb-6 uppercase tracking-widest border-b pb-4">图片采集</h2>

          <!-- 已选图片预览 -->
          <div v-if="previewUrls.length" class="d-flex flex-wrap gap-3 mb-4">
            <div v-for="(url, i) in previewUrls" :key="i" class="position-relative">
              <v-img :src="url" width="120" height="120" cover class="rounded border" />
              <v-btn
                icon="mdi-close"
                size="x-small"
                color="error"
                variant="flat"
                class="position-absolute"
                style="top: 4px; right: 4px"
                @click="removeImage(i)"
              />
            </div>
          </div>

          <!-- 上传区域 -->
          <v-card
            variant="flat"
            class="border d-flex flex-column align-center justify-center border-dashed bg-accents-1 pa-6"
            min-height="160"
            @click="$refs.fileInput.click()"
          >
            <v-icon size="40" color="primary" class="mb-3">mdi-camera-plus-outline</v-icon>
            <div class="text-center">
              <div class="font-weight-bold mb-1">点击添加图片</div>
              <div class="text-caption text-muted">支持多张，JPG、PNG 格式</div>
            </div>
          </v-card>

          <input
            type="file"
            ref="fileInput"
            class="d-none"
            accept="image/*"
            multiple
            @change="onFileSelected"
          />
        </section>

        <v-btn
          block
          size="x-large"
          color="primary"
          variant="flat"
          class="font-weight-bold"
          style="min-height: 56px"
          :loading="uploading"
          :disabled="!carId || !imageFiles.length"
          @click="handleUpload"
        >
          开始智能分析
        </v-btn>
      </div>

      <!-- Step 2: Review -->
      <div v-if="step === 2">
        <v-alert
          variant="outlined"
          color="primary"
          class="mb-12 border-0 bg-accents-1 text-center"
        >
          <div class="text-caption font-weight-bold uppercase tracking-widest">
            AI 分析完成，请核对提取的信息。
          </div>
        </v-alert>

        <v-card variant="flat" class="border pa-8 mb-12">
          <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">数据核对</h2>
          <v-row>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">保养日期</div>
              <v-text-field v-model="form.date" type="date" variant="outlined" density="compact" class="vercel-input mono" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">里程数 (KM)</div>
              <v-text-field v-model="form.mileage" type="number" variant="outlined" density="compact" class="vercel-input mono" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">总金额</div>
              <v-text-field v-model="form.cost" type="number" variant="outlined" density="compact" class="vercel-input mono" prefix="¥" hide-details />
            </v-col>
            <v-col cols="12" sm="6" class="mb-4">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">保养类型</div>
              <v-select
                v-model="form.maintenance_type"
                :items="maintenanceTypes"
                variant="outlined"
                density="compact"
                class="vercel-input mono uppercase"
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
                class="vercel-input"
                multiple
                chips
                hide-details
              />
            </v-col>
            <v-col cols="12">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">服务商名称</div>
              <v-text-field v-model="form.shop_name" variant="outlined" density="compact" class="vercel-input" hide-details />
            </v-col>
          </v-row>
        </v-card>

        <!-- 图片预览 -->
        <div v-if="previewUrls.length" class="mb-8">
          <h2 class="text-h6 font-weight-bold mb-4">已上传图片（{{ previewUrls.length }} 张）</h2>
          <div class="d-flex flex-wrap gap-3">
            <v-img v-for="(url, i) in previewUrls" :key="i" :src="url" width="200" height="200" cover class="rounded border" />
          </div>
        </div>

        <div class="d-flex flex-column flex-sm-row gap-4">
          <v-btn
            size="x-large"
            color="primary"
            variant="flat"
            class="font-weight-bold flex-grow-1"
            style="min-height: 56px"
            :loading="saving"
            @click="handleSave"
          >
            保存记录
          </v-btn>
          <v-btn variant="outlined" size="x-large" class="font-weight-bold" style="min-height: 56px; min-width: 120px" @click="step = 1">重置</v-btn>
        </div>
      </div>
    </div>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCarStore } from '../stores/car'
import { recordApi } from '../api/record'
import { configApi } from '../api/config'

const router = useRouter()
const carStore = useCarStore()

const step = ref(1)
const carId = ref(null)
const imageFiles = ref([])
const previewUrls = ref([])
const uploading = ref(false)
const saving = ref(false)
const ocrText = ref('')
const imagePaths = ref([])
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

const carOptions = computed(() =>
  carStore.cars.map(c => ({
    title: `${c.brand} ${c.model} (${c.plate_number || '无车牌'})`,
    value: c.id,
  }))
)

onMounted(async () => {
  await carStore.fetchCars()
  if (carStore.defaultCar) {
    carId.value = carStore.defaultCar.id
  }
  // Load config
  try {
    const [typesRes, itemsRes] = await Promise.all([
      configApi.getMaintenanceTypes(),
      configApi.getMaintenanceItems(),
    ])
    if (typesRes.data?.length) maintenanceTypes.value = typesRes.data
    if (itemsRes.data?.length) maintenanceItems.value = itemsRes.data
  } catch {}
})

function onFileSelected(event) {
  const files = Array.from(event.target.files || [])
  files.forEach(file => {
    imageFiles.value.push(file)
    previewUrls.value.push(URL.createObjectURL(file))
  })
  // Reset input so same file can be re-selected
  event.target.value = ''
}

function removeImage(index) {
  imageFiles.value.splice(index, 1)
  previewUrls.value.splice(index, 1)
}

async function handleUpload() {
  if (!carId.value || !imageFiles.value.length) return
  uploading.value = true
  try {
    const formData = new FormData()
    imageFiles.value.forEach(file => {
      formData.append('files', file)
    })
    formData.append('car_id', carId.value)
    const res = await recordApi.upload(formData)
    const data = res.data.data
    ocrText.value = data.ocr_text || ''
    imagePaths.value = data.image_paths || []
    if (data.parsed) {
      const p = data.parsed
      form.value = {
        date: p.date || '',
        mileage: p.mileage || null,
        maintenance_type: p.type || '',
        items: p.items || [],
        cost: p.cost || null,
        shop_name: p.shop_name || '',
        shop_type: p.shop_type || '',
        notes: '',
      }
    }
    step.value = 2
  } catch (e) {
    alert('上传失败：' + (e.response?.data?.detail || e.message))
  } finally {
    uploading.value = false
  }
}

async function handleSave() {
  saving.value = true
  try {
    const data = {
      car_id: carId.value,
      date: form.value.date || null,
      mileage: form.value.mileage,
      maintenance_type: form.value.maintenance_type || null,
      items: form.value.items,
      cost: form.value.cost,
      shop_name: form.value.shop_name || null,
      shop_type: form.value.shop_type || null,
      notes: form.value.notes || null,
      raw_ocr_text: ocrText.value || null,
      image_path: imagePaths.value[0] || null,
      image_paths: imagePaths.value.length ? imagePaths.value : null,
    }
    Object.keys(data).forEach(k => data[k] === null && delete data[k])
    await recordApi.create(data)
    router.push('/records')
  } catch (e) {
    alert('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saving.value = false
  }
}
</script>
