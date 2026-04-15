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
            <span class="text-dark">详情</span>
          </div>
          <h1 class="text-h3 font-weight-bold mb-0">{{ record.maintenance_type || '保养记录' }}</h1>
        </div>
        <div class="d-flex gap-2">
          <v-btn variant="outlined" :to="`/records/${record.id}/edit`" prepend-icon="mdi-pencil">编辑</v-btn>
          <v-btn color="error" variant="outlined" @click="confirmDelete" prepend-icon="mdi-delete-outline">删除</v-btn>
        </div>
      </header>

      <v-row>
        <!-- Info Column -->
        <v-col cols="12" lg="7">
          <v-card variant="flat" class="border mb-6">
            <div class="pa-8">
              <div class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-6 border-b pb-2">概览</div>
              <v-row>
                <v-col cols="6" class="mb-4">
                  <div class="text-caption text-muted uppercase font-weight-bold mb-1">总费用</div>
                  <div class="text-h4 font-weight-bold mono">¥{{ record.cost?.toLocaleString() || '0.00' }}</div>
                </v-col>
                <v-col cols="6" class="mb-4">
                  <div class="text-caption text-muted uppercase font-weight-bold mb-1">保养日期</div>
                  <div class="text-h4 font-weight-bold mono">{{ record.date || '-' }}</div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-muted uppercase font-weight-bold mb-1">里程</div>
                  <div class="text-h4 font-weight-bold mono">{{ record.mileage?.toLocaleString() || '-' }} km</div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-muted uppercase font-weight-bold mb-1">服务商家</div>
                  <div class="text-h5 font-weight-bold">{{ record.shop_name || '个人' }}</div>
                </v-col>
              </v-row>
            </div>
            
            <v-divider />
            
            <div class="pa-8">
              <div class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-4">保养项目</div>
              <div v-if="record.items?.length" class="d-flex flex-wrap gap-2">
                <v-chip v-for="item in record.items" :key="item" variant="outlined" label class="mono text-caption uppercase">{{ item }}</v-chip>
              </div>
              <div v-else class="text-caption text-muted italic">暂无具体项目</div>
            </div>

            <v-divider v-if="record.notes" />
            <div v-if="record.notes" class="pa-8">
              <div class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-2">备注</div>
              <p class="text-body-1">{{ record.notes }}</p>
            </div>
          </v-card>
          
          <v-card v-if="record.raw_ocr_text" variant="flat" class="border bg-accents-1">
            <div class="pa-8">
              <div class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-4">原始 OCR 数据</div>
              <pre class="mono text-caption" style="white-space: pre-wrap; opacity: 0.7">{{ record.raw_ocr_text }}</pre>
            </div>
          </v-card>
        </v-col>

        <!-- Sidebar / Media Column -->
        <v-col cols="12" lg="5">
          <v-card v-if="allImageUrls.length" variant="flat" class="border overflow-hidden">
            <div class="pa-6 border-b d-flex justify-space-between align-center">
              <span class="text-caption font-weight-bold uppercase tracking-widest">电子附件（{{ allImageUrls.length }} 张）</span>
              <v-icon size="16">mdi-paperclip</v-icon>
            </div>
            <div>
              <v-img v-for="(url, i) in allImageUrls" :key="i" :src="url" cover max-height="600" class="bg-accents-1" :class="{ 'border-t': i > 0 }" />
            </div>
          </v-card>

          <v-card v-else variant="flat" class="border pa-8 bg-accents-1 text-center border-dashed">
            <v-icon size="48" class="mb-4 opacity-10">mdi-image-off-outline</v-icon>
            <p class="text-caption text-muted mb-0">未上传发票图片</p>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- Termination Confirmation -->
    <v-dialog v-model="deleteDialog" max-width="400">
      <v-card class="pa-6 text-center">
        <h3 class="text-h6 font-weight-bold mb-4 uppercase tracking-tighter">确认删除记录？</h3>
        <p class="text-caption text-muted mb-6">此操作不可撤销，记录将被永久删除。</p>
        <v-btn block color="error" variant="flat" size="large" @click="doDelete" class="mb-2 font-weight-bold">确认删除</v-btn>
        <v-btn block variant="text" size="large" @click="deleteDialog = false" class="text-muted">取消</v-btn>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { recordApi } from '../api/record'

const route = useRoute()
const router = useRouter()
const record = ref(null)
const deleteDialog = ref(false)

const allImageUrls = computed(() => {
  const paths = record.value?.image_paths || []
  if (paths.length) {
    return paths.map(p => {
      const filename = p.split('/').pop()
      return `/uploads/${filename}`
    })
  }
  // Fallback to single image_path
  if (record.value?.image_path) {
    const filename = record.value.image_path.split('/').pop()
    return [`/uploads/${filename}`]
  }
  return []
})

function confirmDelete() {
  deleteDialog.value = true
}

async function doDelete() {
  await recordApi.delete(Number(route.params.id))
  router.push('/records')
}

onMounted(async () => {
  try {
    const res = await recordApi.get(Number(route.params.id))
    record.value = res.data
  } catch {}
})
</script>