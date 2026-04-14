<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="mb-12 pt-8">
      <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
        <span>账户</span>
        <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
        <span class="text-dark">设置</span>
      </div>
      <h1 class="text-h3 font-weight-bold mb-0">个人设置</h1>
    </header>

    <div style="max-width: 700px">
      <!-- Section: User Profile -->
      <section class="mb-16">
        <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">个人信息</h2>
        <v-row class="mb-6">
          <v-col cols="12">
            <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">显示名称</div>
            <v-text-field
              v-model="form.nickname"
              variant="outlined"
              density="compact"
              class="vercel-input"
              placeholder="请输入您的姓名"
              hide-details
            />
          </v-col>
          <v-col cols="12" class="mt-4">
            <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">联系邮箱</div>
            <v-text-field
              v-model="form.notification_email"
              variant="outlined"
              density="compact"
              class="vercel-input mono"
              placeholder="name@example.com"
              hide-details
            />
          </v-col>
        </v-row>
        
        <v-alert v-if="profileMsg" :type="profileMsgType" variant="outlined" density="compact" class="mb-6 mono uppercase text-caption">
          {{ profileMsg }}
        </v-alert>

        <v-btn color="primary" variant="flat" size="large" class="font-weight-bold" :loading="savingProfile" @click="handleSaveProfile">
          保存修改
        </v-btn>
      </section>

      <!-- Section: Security -->
      <section class="mb-16">
        <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">安全设置</h2>
        <v-card variant="flat" class="border pa-8 bg-accents-1">
          <v-form @submit.prevent>
            <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">当前密码</div>
            <v-text-field v-model="oldPassword" type="password" variant="outlined" density="compact" class="vercel-input mb-6 bg-white" hide-details />
            
            <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">新密码</div>
            <v-text-field v-model="newPassword" type="password" variant="outlined" density="compact" class="vercel-input mb-6 bg-white" hide-details />
            
            <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">确认新密码</div>
            <v-text-field v-model="confirmPassword" type="password" variant="outlined" density="compact" class="vercel-input mb-8 bg-white" hide-details />
          </v-form>

          <v-alert v-if="pwdMsg" :type="pwdMsgType" variant="outlined" density="compact" class="mb-6 mono uppercase text-caption bg-white">
            {{ pwdMsg }}
          </v-alert>

          <v-btn variant="flat" color="primary" block size="large" class="font-weight-bold" :loading="savingPwd" @click="handleChangePassword">
            修改密码
          </v-btn>
        </v-card>
      </section>

      <!-- Admin Section -->
      <section v-if="user.is_admin" class="mb-16">
        <h2 class="text-h6 font-weight-bold mb-8 uppercase tracking-widest border-b pb-4">系统管理</h2>
        
        <!-- Desktop: Show linked list item -->
        <v-card class="border d-none d-lg-block" variant="flat">
          <v-list class="pa-0">
            <v-list-item to="/admin">
              <template v-slot:prepend>
                <v-avatar color="warning-lighten-4" class="mr-3">
                  <v-icon color="warning">mdi-shield-crown-outline</v-icon>
                </v-avatar>
              </template>
              <v-list-item-title class="font-weight-bold">管理后台</v-list-item-title>
              <v-list-item-subtitle>用户管理 · 系统配置</v-list-item-subtitle>
              <template v-slot:append>
                <v-icon>mdi-chevron-right</v-icon>
              </template>
            </v-list-item>
          </v-list>
        </v-card>

        <!-- Mobile: Show hint only -->
        <div class="d-lg-none text-center py-6 border rounded dashed bg-accents-1">
          <v-icon color="warning" class="mb-2">mdi-laptop</v-icon>
          <p class="text-caption font-weight-bold text-muted uppercase tracking-widest mb-0">管理功能请使用PC端查看</p>
        </div>
      </section>

      <!-- Danger Zone -->
      <v-btn
        block
        variant="tonal"
        color="error"
        class="mt-10 font-weight-bold"
        size="large"
        @click="handleLogout"
      >
        <v-icon start>mdi-logout</v-icon>
        退出登录
      </v-btn>
    </div>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { auth as authApi } from '../api/auth'

const router = useRouter()
const authStore = useAuthStore()

const user = computed(() => authStore.user || {})

const form = ref({ nickname: '', notification_email: '' })
const savingProfile = ref(false)
const profileMsg = ref('')
const profileMsgType = ref('success')

const oldPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const savingPwd = ref(false)
const pwdMsg = ref('')
const pwdMsgType = ref('success')

onMounted(() => {
  form.value.nickname = user.value?.nickname || ''
  form.value.notification_email = user.value?.notification_email || ''
})

async function handleSaveProfile() {
  savingProfile.value = true
  profileMsg.value = ''
  try {
    const res = await authApi.updateProfile({
      nickname: form.value.nickname || null,
      notification_email: form.value.notification_email || null,
    })
    authStore.user = res.data
    localStorage.setItem('user', JSON.stringify(res.data))
    profileMsg.value = '保存成功'
    profileMsgType.value = 'success'
  } catch (e) {
    profileMsg.value = '保存失败：' + (e.response?.data?.detail || e.message)
    profileMsgType.value = 'error'
  } finally {
    savingProfile.value = false
  }
}

async function handleChangePassword() {
  if (newPassword.value !== confirmPassword.value) {
    pwdMsg.value = '两次密码输入不一致'
    pwdMsgType.value = 'error'
    return
  }
  if (newPassword.value.length < 6) {
    pwdMsg.value = '新密码至少6位'
    pwdMsgType.value = 'error'
    return
  }

  savingPwd.value = true
  pwdMsg.value = ''
  try {
    await authApi.changePassword({
      old_password: oldPassword.value,
      new_password: newPassword.value,
    })
    pwdMsg.value = '密码修改成功'
    pwdMsgType.value = 'success'
    oldPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
  } catch (e) {
    pwdMsg.value = e.response?.data?.detail || '密码修改失败'
    pwdMsgType.value = 'error'
  } finally {
    savingPwd.value = false
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>