<template>
  <v-app class="bg-white">
    <v-main class="d-flex align-center justify-center">
      <v-container style="max-width: 420px" class="pa-8">
        <!-- Logo -->
        <div class="text-center mb-12">
          <svg width="60" height="60" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" class="mb-4 mx-auto d-block">
            <path d="M3 11L5 6H19L21 11H3Z" fill="black"/>
            <path d="M4 11V18H6V11H4Z" fill="black"/>
            <path d="M18 11V18H20V11H18Z" fill="black"/>
            <circle cx="7" cy="18" r="2" fill="black"/>
            <circle cx="17" cy="18" r="2" fill="black"/>
          </svg>
          <h1 class="text-h4 font-weight-bold tracking-tighter uppercase">CarLog 车辆保养档案</h1>
        </div>

        <v-card variant="flat" class="border pa-8">
          <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest text-center">用户登录</h2>
          
          <v-form @submit.prevent="handleLogin" ref="form">
            <div class="mb-6">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">用户名</div>
              <v-text-field
                v-model="username"
                variant="outlined"
                density="compact"
                class="vercel-input mono"
                placeholder="请输入用户名"
                hide-details
                @keyup.enter="handleLogin"
              />
            </div>

            <div class="mb-8">
              <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">密码</div>
              <v-text-field
                v-model="password"
                type="password"
                variant="outlined"
                density="compact"
                class="vercel-input mono"
                placeholder="••••••••"
                hide-details
                @keyup.enter="handleLogin"
              />
            </div>

            <v-btn
              block
              color="primary"
              variant="flat"
              size="x-large"
              class="font-weight-bold py-8"
              :loading="loading"
              @click="handleLogin"
            >
              登 录
            </v-btn>

            <v-alert v-if="error" type="error" variant="outlined" class="mt-8 text-caption mono uppercase">
              {{ error }}
            </v-alert>
          </v-form>
        </v-card>

        <div class="mt-12 text-center">
          <p class="text-caption text-muted mono uppercase tracking-widest">数字化保养档案 // v1.0.4</p>
        </div>
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const form = ref(null)

async function handleLogin() {
  loading.value = true
  error.value = ''
  try {
    await authStore.login(username.value, password.value)
    const redirect = route.query.redirect || '/dashboard'
    router.push(redirect)
  } catch (e) {
    error.value = e.response?.data?.detail || '用户名或密码错误'
  } finally {
    loading.value = false
  }
}
</script>