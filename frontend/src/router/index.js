import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { public: true },
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
  },
  {
    path: '/cars',
    name: 'Cars',
    component: () => import('../views/Cars.vue'),
  },
  {
    path: '/cars/add',
    name: 'CarAdd',
    component: () => import('../views/CarForm.vue'),
  },
  {
    path: '/cars/:id',
    name: 'CarDetail',
    component: () => import('../views/CarDetail.vue'),
  },
  {
    path: '/cars/:id/edit',
    name: 'CarEdit',
    component: () => import('../views/CarForm.vue'),
  },
  {
    path: '/records',
    name: 'Records',
    component: () => import('../views/Records.vue'),
  },
  {
    path: '/records/upload',
    name: 'RecordUpload',
    component: () => import('../views/RecordUpload.vue'),
  },
  {
    path: '/records/:id',
    name: 'RecordDetail',
    component: () => import('../views/RecordDetail.vue'),
  },
  {
    path: '/records/:id/edit',
    name: 'RecordEdit',
    component: () => import('../views/RecordEdit.vue'),
  },
  {
    path: '/reminders',
    name: 'Reminders',
    component: () => import('../views/Reminders.vue'),
  },
  {
    path: '/reminders/add',
    name: 'ReminderAdd',
    component: () => import('../views/ReminderForm.vue'),
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('../views/Stats.vue'),
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('../views/Settings.vue'),
  },
  {
    path: '/config/maintenance-types',
    name: 'MaintenanceTypes',
    component: () => import('../views/MaintenanceTypes.vue'),
  },
  {
    path: '/config/maintenance-items',
    name: 'MaintenanceItems',
    component: () => import('../views/MaintenanceItems.vue'),
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('../views/Admin.vue'),
  },
  {
    path: '/',
    redirect: '/dashboard',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const authStore = useAuthStore()
  if (!to.meta.public && !authStore.isLoggedIn) {
    return { name: 'Login', query: { redirect: to.fullPath } }
  }
})

export default router