<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>个人</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">统计分析</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">数据分析</h1>
      </div>
      
      <div style="width: 250px">
        <v-select
          v-model="selectedCar"
          :items="[{ title: '全部车辆', value: null }, ...carOptions]"
          item-title="title"
          item-value="value"
          variant="outlined"
          density="compact"
          class="vercel-input"
          @update:model-value="fetchData"
          hide-details
          placeholder="按车辆筛选"
        />
      </div>
    </header>

    <!-- Metrics Grid -->
    <v-row class="mb-12">
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border pa-8 h-100">
          <div class="text-caption font-weight-bold text-muted uppercase mb-2 tracking-wider">总花费</div>
          <div class="text-h4 font-weight-bold text-dark mb-1 mono">¥{{ summary.total_cost?.toLocaleString() || '0' }}</div>
          <div class="text-caption text-success font-weight-bold">
            <v-icon size="14">mdi-trending-up</v-icon> 较上月 + 12.5%
          </div>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border pa-8 h-100">
          <div class="text-caption font-weight-bold text-muted uppercase mb-2 tracking-wider">总记录数</div>
          <div class="text-h4 font-weight-bold text-dark mb-1 mono">{{ summary.total_records || 0 }}</div>
          <div class="text-caption text-muted font-weight-bold uppercase" style="font-size: 10px">有效记录</div>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card variant="flat" class="border pa-8 h-100">
          <div class="text-caption font-weight-bold text-muted uppercase mb-2 tracking-wider">单次平均</div>
          <div class="text-h4 font-weight-bold text-dark mb-1 mono">¥{{ summary.average_cost?.toFixed(0) || '0' }}</div>
          <div class="text-caption text-muted font-weight-bold uppercase" style="font-size: 10px">性价比</div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Charts Grid -->
    <v-row>
      <v-col cols="12" lg="8">
        <v-card variant="flat" class="border pa-8 mb-6">
          <div class="text-subtitle-1 font-weight-bold mb-8 text-dark uppercase tracking-wide">费用趋势</div>
          <div v-if="costTrend.length" style="height: 380px; width: 100%" ref="costChart"></div>
          <div v-else class="text-center py-16 text-muted border rounded bg-accents-1 border-dashed">
             <p class="mono">数据不足</p>
          </div>
        </v-card>

        <v-card variant="flat" class="border pa-8">
          <div class="text-subtitle-1 font-weight-bold mb-8 text-dark uppercase tracking-wide">里程变化</div>
          <div v-if="mileageTrend.length" style="height: 300px; width: 100%" ref="mileageChart"></div>
          <div v-else class="text-center py-10 text-muted">
             <p class="mono text-caption">数据采集中...</p>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" lg="4">
        <v-card variant="flat" class="border pa-8 h-100">
          <div class="text-subtitle-1 font-weight-bold mb-10 text-dark uppercase tracking-wide">类型分布</div>
          <div v-if="typeDist.length" style="height: 400px; width: 100%" ref="typeChart"></div>
          <div v-else class="text-center py-16 text-muted">
            <p class="mono">暂无数据</p>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useCarStore } from '../stores/car'
import { statsApi } from '../api/stats'

const carStore = useCarStore()
const selectedCar = ref(null)
const summary = ref({})
const costTrend = ref([])
const typeDist = ref([])
const mileageTrend = ref([])

const costChart = ref(null)
const typeChart = ref(null)
const mileageChart = ref(null)

const carOptions = computed(() =>
  carStore.cars.map(c => ({
    title: `${c.brand} ${c.model}`,
    value: c.id,
  }))
)

const vercelColors = ['#000', '#666', '#888', '#999', '#eaeaea']

let charts = []

function renderCostChart() {
  if (!costChart.value || !costTrend.value.length) return
  const chart = echarts.init(costChart.value)
  chart.setOption({
    color: vercelColors,
    grid: { left: '0', right: '0', bottom: '0', top: '20', containLabel: true },
    tooltip: { trigger: 'axis', backgroundColor: '#000', textStyle: { color: '#fff' } },
    xAxis: { 
      type: 'category', 
      data: costTrend.value.map(i => i.period),
      axisLine: { lineStyle: { color: '#eaeaea' } },
      axisTick: { show: false }
    },
    yAxis: { 
      type: 'value', 
      splitLine: { lineStyle: { type: 'solid', color: '#fafafa' } },
      axisLine: { show: false }
    },
    series: [{ 
      data: costTrend.value.map(i => i.total_cost), 
      type: 'line', 
      smooth: true, 
      lineStyle: { width: 3, color: '#000' },
      showSymbol: false,
      areaStyle: { color: '#fafafa' }
    }],
  })
  charts.push(chart)
}

function renderTypeChart() {
  if (!typeChart.value || !typeDist.value.length) return
  const chart = echarts.init(typeChart.value)
  chart.setOption({
    color: ['#000', '#444', '#888', '#eaeaea'],
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['60%', '85%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 0, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      data: typeDist.value.map(i => ({ name: i.maintenance_type, value: i.count })),
    }],
  })
  charts.push(chart)
}

function renderMileageChart() {
  if (!mileageChart.value || !mileageTrend.value.length) return
  const chart = echarts.init(mileageChart.value)
  chart.setOption({
    color: ['#0a2540'],
    grid: { left: '0', right: '0', bottom: '0', top: '10', containLabel: true },
    xAxis: { type: 'category', data: mileageTrend.value.map(i => i.date), axisLine: { lineStyle: { color: '#eaeaea' } } },
    yAxis: { type: 'value', splitLine: { show: false } },
    series: [{ 
      data: mileageTrend.value.map(i => i.mileage), 
      type: 'bar',
      barWidth: '20%',
      itemStyle: { color: '#000' }
    }],
  })
  charts.push(chart)
}

async function fetchData() {
  try {
    const params = {}
    if (selectedCar.value) params.car_id = selectedCar.value
    const [s, c, t, m] = await Promise.all([
      statsApi.summary(params),
      statsApi.costTrend(params),
      statsApi.typeDistribution(params),
      statsApi.mileageTrend(params),
    ])
    summary.value = s.data
    costTrend.value = c.data.items || []
    typeDist.value = t.data.items || []
    mileageTrend.value = m.data.items || []
    await nextTick()
    charts.forEach(c => c.dispose())
    charts = []
    renderCostChart()
    renderTypeChart()
    renderMileageChart()
  } catch {}
}

import { onUnmounted } from 'vue'

const handleResize = () => {
  charts.forEach(c => c.resize())
}

onMounted(async () => {
  await carStore.fetchCars()
  await fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
})
</script>