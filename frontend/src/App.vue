<template>
  <v-app>
    <!-- Desktop Sidebar (Vercel Style) -->
    <v-navigation-drawer
      v-if="isLoggedIn"
      v-model="drawer"
      elevation="0"
      class="border-r"
      :permanent="$vuetify.display.lgAndUp"
      :rail="false"
      width="240"
      v-show="$vuetify.display.lgAndUp"
    >
      <div class="pa-6 mb-2 d-flex align-center">
        <!-- Minimalist CarLog Logo -->
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" class="mr-3">
          <path d="M3 11L5 6H19L21 11H3Z" fill="black"/>
          <path d="M4 11V18H6V11H4Z" fill="black"/>
          <path d="M18 11V18H20V11H18Z" fill="black"/>
          <circle cx="7" cy="18" r="2" fill="black"/>
          <circle cx="17" cy="18" r="2" fill="black"/>
        </svg>
        <span class="text-h6 font-weight-bold uppercase tracking-tighter">CarLog</span>
      </div>

      <v-list nav class="px-3" density="compact">
        <v-list-item to="/dashboard" prepend-icon="mdi-view-grid-outline" title="仪表盘预览" class="mb-1" rounded="md" />
        <v-list-item to="/cars" prepend-icon="mdi-car-side" title="车辆档案" class="mb-1" rounded="md" />
        <v-list-item to="/records" prepend-icon="mdi-file-document-outline" title="保养报告" class="mb-1" rounded="md" />
        <v-list-item to="/stats" prepend-icon="mdi-chart-line" title="数据分析" class="mb-1" rounded="md" />

        <div class="text-caption font-weight-bold text-muted mt-6 mb-2 px-4 uppercase tracking-widest" style="font-size: 10px">保养配置</div>
        <v-list-item to="/config/maintenance-types" prepend-icon="mdi-tag-outline" title="保养类型" class="mb-1" rounded="md" />
        <v-list-item to="/config/maintenance-items" prepend-icon="mdi-wrench-outline" title="保养项目" class="mb-1" rounded="md" />

        <div class="text-caption font-weight-bold text-muted mt-6 mb-2 px-4 uppercase tracking-widest" style="font-size: 10px">管理</div>
        <v-list-item to="/settings" prepend-icon="mdi-cog-outline" title="账户设置" class="mb-1" rounded="md" />
        <v-list-item v-if="user.is_admin" to="/admin" prepend-icon="mdi-shield-outline" title="系统管理" class="mb-1" rounded="md" />
      </v-list>

      <template v-slot:append>
        <div class="pa-4 border-t bg-accents-1">
          <v-list-item
            lines="two"
            rounded="md"
            class="mb-2"
          >
            <template v-slot:prepend>
              <div class="border rounded-circle d-flex align-center justify-center font-weight-bold mono bg-white" style="width: 32px; height: 32px; font-size: 10px">
                {{ user.username?.[0].toUpperCase() || 'U' }}
              </div>
            </template>
            <v-list-item-title class="text-caption font-weight-bold">{{ user.nickname || '用户' }}</v-list-item-title>
            <v-list-item-subtitle class="text-caption mono uppercase" style="font-size: 9px">{{ user.is_admin ? '管理员' : '标准用户' }}</v-list-item-subtitle>
            <template v-slot:append>
              <v-btn icon="mdi-logout-variant" variant="text" size="x-small" @click="handleLogout"></v-btn>
            </template>
          </v-list-item>
        </div>
      </template>
    </v-navigation-drawer>

    <v-main class="bg-main" :style="{ paddingLeft: $vuetify.display.lgAndUp ? '240px' : '0' }">
      <div class="mobile-safe-area">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </v-main>

    <!-- Mobile Bottom Navigation (Vercel Refined) -->
    <v-bottom-navigation
      v-if="isLoggedIn"
      v-model="activeNav"
      class="premium-nav d-lg-none"
      grow
      elevation="0"
    >
      <v-btn value="dashboard" to="/dashboard">
        <v-icon size="20">mdi-view-grid-outline</v-icon>
        <span class="text-caption">总览</span>
      </v-btn>
      <v-btn value="cars" to="/cars">
        <v-icon size="20">mdi-car-side</v-icon>
        <span class="text-caption">车辆</span>
      </v-btn>

      <v-btn value="records" to="/records">
        <v-icon size="20">mdi-file-document-outline</v-icon>
        <span class="text-caption">报告</span>
      </v-btn>
      <v-btn value="me" to="/settings">
        <v-icon size="20">mdi-cog-outline</v-icon>
        <span class="text-caption">设置</span>
      </v-btn>
    </v-bottom-navigation>
  </v-app>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const authStore = useAuthStore()
const router = useRouter()
const isLoggedIn = computed(() => authStore.isLoggedIn)
const activeNav = ref('dashboard')
const drawer = ref(true)
const user = computed(() => authStore.user || {})

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style>
body {
  font-family: 'Inter', 'Geist', 'Noto Sans SC', sans-serif !important;
}
</style>