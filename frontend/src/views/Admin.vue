<template>
  <v-container class="pb-16 px-6" fluid>
    <!-- Header -->
    <header class="d-flex justify-space-between align-end mb-12 pt-8">
      <div>
        <div class="d-flex align-center text-caption text-muted mb-2 uppercase tracking-widest font-weight-bold">
          <span>系统</span>
          <v-icon size="10" class="mx-2">mdi-slash-forward</v-icon>
          <span class="text-dark">系统管理</span>
        </div>
        <h1 class="text-h3 font-weight-bold mb-0">系统管理</h1>
      </div>
      <div class="d-flex align-center">
         <div class="d-flex align-center px-3 py-1 border rounded mono text-caption font-weight-bold uppercase">
           <v-icon size="12" color="success" class="mr-2">mdi-circle</v-icon> 系统运行中
         </div>
      </div>
    </header>

    <v-row>
      <v-col cols="12">
        <!-- Vercel Navigation Menu -->
        <div class="d-flex border-b mb-10 gap-8 overflow-x-auto">
          <button
            v-for="tab in ['users', 'config']"
            :key="tab"
            class="pb-3 text-caption font-weight-bold uppercase tracking-widest transition-all"
            :class="activeTab === tab ? 'border-b-2 border-dark text-dark' : 'text-muted hover:text-dark'"
            style="border-bottom-width: 2px"
            @click="activeTab = tab"
          >
            {{ tab === 'users' ? '用户账户' : '基础设施' }}
          </button>
        </div>

        <v-window v-model="activeTab">
          <!-- Users Tab -->
          <v-window-item value="users">
            <div class="d-flex justify-space-between align-center mb-6">
              <h2 class="text-h5 font-weight-bold uppercase tracking-tight">用户账户 <span class="text-muted mono ml-2">[{{ users.length }}]</span></h2>
            </div>
            
            <v-card variant="flat" class="border overflow-hidden">
              <v-table class="admin-table">
                <thead>
                  <tr>
                    <th class="px-6">用户身份</th>
                    <th>权限</th>
                    <th>联系方式</th>
                    <th>创建时间</th>
                    <th class="text-right px-6">操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="u in users" :key="u.id" class="table-row-hover">
                    <td class="px-6 py-5">
                      <div class="d-flex align-center">
                        <div class="border rounded-circle d-flex align-center justify-center mr-3 font-weight-bold mono" style="width: 32px; height: 32px; font-size: 10px">
                          {{ u.username[0].toUpperCase() }}
                        </div>
                        <div>
                          <div class="font-weight-bold text-dark">{{ u.nickname || '-' }}</div>
                          <div class="text-caption text-muted mono">@{{ u.username }}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <v-chip
                        :color="u.is_admin ? 'primary' : 'default'"
                        size="x-small"
                        label
                        class="mono font-weight-bold uppercase"
                        variant="flat"
                      >
                        {{ u.is_admin ? '管理员' : '普通用户' }}
                      </v-chip>
                    </td>
                    <td class="mono text-muted text-caption uppercase">{{ u.notification_email || '未设置' }}</td>
                    <td class="mono text-muted text-caption uppercase">{{ formatDate(u.created_at) }}</td>
                    <td class="text-right px-6">
                       <v-menu location="bottom end">
                        <template v-slot:activator="{ props }">
                          <v-btn icon="mdi-dots-horizontal" variant="text" size="small" v-bind="props"></v-btn>
                        </template>
                        <v-list density="compact" rounded="0" class="border" elevation="1">
                          <v-list-item @click="openResetPwd(u)" class="px-4">
                            <v-list-item-title class="text-caption font-weight-bold uppercase">重置密码</v-list-item-title>
                          </v-list-item>
                          <v-list-item @click="toggleAdmin(u)" class="px-4">
                            <v-list-item-title class="text-caption font-weight-bold uppercase">{{ u.is_admin ? '取消管理员' : '授予管理员' }}</v-list-item-title>
                          </v-list-item>
                          <v-divider />
                          <v-list-item @click="confirmDelete(u)" color="error" class="px-4">
                            <v-list-item-title class="text-caption font-weight-bold uppercase">删除账户</v-list-item-title>
                          </v-list-item>
                        </v-list>
                      </v-menu>
                    </td>
                  </tr>
                </tbody>
              </v-table>
            </v-card>
          </v-window-item>

          <!-- Config Tab -->
          <v-window-item value="config">
            <h2 class="text-h5 font-weight-bold mb-8 uppercase tracking-tight">基础设施配置</h2>
            
            <v-row>
              <v-col cols="12" lg="8">
                <v-card variant="flat" class="border pa-8 mb-6">
                  <div class="text-caption font-weight-bold mb-8 text-dark uppercase tracking-widest border-b pb-2">大语言模型</div>
                  <v-row>
                    <v-col cols="12">
                      <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">接口地址</div>
                      <v-text-field v-model="configs.llm_api_base" variant="outlined" density="compact" class="vercel-input mono" placeholder="https://api.openai.com/v1" hide-details />
                    </v-col>
                    <v-col cols="12" sm="6" class="mt-4">
                      <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">API 密钥</div>
                      <v-text-field v-model="configs.llm_api_key" type="password" variant="outlined" density="compact" class="vercel-input mono" hide-details />
                    </v-col>
                    <v-col cols="12" sm="6" class="mt-4">
                      <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">模型 ID</div>
                      <v-text-field v-model="configs.llm_model" variant="outlined" density="compact" class="vercel-input mono" placeholder="gpt-4" hide-details />
                    </v-col>
                  </v-row>
                </v-card>

                <v-card variant="flat" class="border pa-8">
                  <div class="text-caption font-weight-bold mb-8 text-dark uppercase tracking-widest border-b pb-2">邮件 / SMTP</div>
                  <v-row>
                    <v-col cols="8">
                      <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">主机</div>
                      <v-text-field v-model="configs.smtp_host" variant="outlined" density="compact" class="vercel-input mono" hide-details />
                    </v-col>
                    <v-col cols="4">
                      <div class="text-caption font-weight-bold mb-2 text-muted uppercase tracking-wider">端口</div>
                      <v-text-field v-model="configs.smtp_port" type="number" variant="outlined" density="compact" class="vercel-input mono" hide-details />
                    </v-col>
                  </v-row>
                </v-card>
              </v-col>

              <v-col cols="12" lg="4">
                 <v-card variant="flat" class="border pa-8 h-100 bg-accents-1">
                  <div class="text-caption font-weight-bold mb-6 text-dark uppercase tracking-widest border-b pb-2">分析引擎</div>
                  <p class="text-caption text-muted mb-8 italic">
                    使用本地 PaddleOCR 实例进行图像识别，无需外部 API 配置。
                  </p>
                  
                  <v-spacer />
                  
                  <v-btn
                    block
                    color="primary"
                    variant="flat"
                    size="large"
                    class="font-weight-bold mb-4"
                    :loading="savingConfig"
                    @click="handleSaveConfig"
                  >
                    保存配置
                  </v-btn>
                  
                  <v-alert v-if="configMsg" :type="configMsgType" variant="outlined" class="mt-4 text-caption mono uppercase">
                    {{ configMsg }}
                  </v-alert>
                </v-card>
              </v-col>
            </v-row>
          </v-window-item>
        </v-window>
      </v-col>
    </v-row>

    <!-- Dialogs -->
    <v-dialog v-model="resetDialog" max-width="400">
      <v-card class="pa-4">
        <v-card-title class="font-weight-bold">重置用户密码</v-card-title>
        <v-card-text>
          <div class="text-caption font-weight-bold mb-2 text-dark">为 @{{ resetTarget?.username }} 设置新密码</div>
          <v-text-field v-model="resetNewPwd" type="password" variant="outlined" class="stripe-input" hide-details />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn @click="resetDialog = false" variant="text">取消</v-btn>
          <v-btn color="primary" :loading="resetting" @click="doResetPwd" class="font-weight-bold">确认重置</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="deleteDialog" max-width="400">
      <v-card class="pa-4 text-center">
        <v-icon color="error" size="48" class="mb-4">mdi-alert-circle-outline</v-icon>
        <v-card-title class="font-weight-bold">确认要删除该用户吗？</v-card-title>
        <v-card-text class="text-muted">
          删除账户后，该用户关联的所有车辆、单据记录等将**永久丢失**。
        </v-card-text>
        <v-card-actions class="flex-column">
          <v-btn block color="error" size="large" :loading="deleting" @click="doDelete" class="mb-2 font-weight-bold">危险操作：确认删除</v-btn>
          <v-btn block variant="text" @click="deleteDialog = false">取消</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { adminApi } from '../api/admin'

const authStore = useAuthStore()
const activeTab = ref('users')

// --- 用户管理 ---
const users = ref([])

async function fetchUsers() {
  try {
    const res = await adminApi.listUsers()
    users.value = res.data || []
  } catch {}
}

function formatDate(dt) {
  if (!dt) return '-'
  return new Date(dt).toLocaleDateString('zh-CN')
}

// 重置密码
const resetDialog = ref(false)
const resetTarget = ref(null)
const resetNewPwd = ref('')
const resetting = ref(false)

function openResetPwd(user) {
  resetTarget.value = user
  resetNewPwd.value = ''
  resetDialog.value = true
}

async function doResetPwd() {
  if (resetNewPwd.value.length < 6) return
  resetting.value = true
  try {
    await adminApi.resetPassword(resetTarget.value.id, resetNewPwd.value)
    resetDialog.value = false
  } catch (e) {
    alert(e.response?.data?.detail || '重置失败')
  } finally {
    resetting.value = false
  }
}

async function toggleAdmin(user) {
  try {
    await adminApi.toggleAdmin(user.id)
    await fetchUsers()
  } catch (e) {
    alert(e.response?.data?.detail || '操作失败')
  }
}

// 删除用户
const deleteDialog = ref(false)
const deleteTarget = ref(null)
const deleting = ref(false)

function confirmDelete(user) {
  deleteTarget.value = user
  deleteDialog.value = true
}

async function doDelete() {
  deleting.value = true
  try {
    await adminApi.deleteUser(deleteTarget.value.id)
    deleteDialog.value = false
    await fetchUsers()
  } catch (e) {
    alert(e.response?.data?.detail || '删除失败')
  } finally {
    deleting.value = false
  }
}

// 系统配置
const configs = ref({
  llm_api_base: '', llm_api_key: '', llm_model: '',
  smtp_host: '', smtp_port: '587', smtp_user: '', smtp_password: '', smtp_from: '',
})
const savingConfig = ref(false)
const configMsg = ref('')
const configMsgType = ref('success')

async function fetchConfigs() {
  try {
    const res = await adminApi.getConfigs()
    const m = {}
    for (const c of res.data) m[c.key] = c.value
    configs.value = {
      llm_api_base: m.llm_api_base || '',
      llm_api_key: m.llm_api_key || '',
      llm_model: m.llm_model || '',
      smtp_host: m.smtp_host || '',
      smtp_port: m.smtp_port || '587',
      smtp_user: m.smtp_user || '',
      smtp_password: m.smtp_password || '',
      smtp_from: m.smtp_from || '',
    }
  } catch {}
}

async function handleSaveConfig() {
  savingConfig.value = true
  configMsg.value = ''
  try {
    const items = Object.entries(configs.value).map(([key, value]) => ({ key, value: String(value) }))
    await adminApi.updateConfigs({ configs: items })
    configMsg.value = '配置已保存'
    configMsgType.value = 'success'
  } catch (e) {
    configMsg.value = '保存失败：' + (e.response?.data?.detail || e.message)
    configMsgType.value = 'error'
  } finally {
    savingConfig.value = false
  }
}

onMounted(() => {
  fetchUsers()
  fetchConfigs()
})
</script>