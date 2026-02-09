// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router';
import store from '../store/index'; // 确保引入 Vuex Store
import HomePage from '@/views/HomePage.vue';
import LoginPage from '@/views/LoginPage.vue';
import Overview from '@/views/OverView.vue';
import Usermanagement from '@/views/UserManagement.vue';
import CreateUser from '@/views/CreateUser.vue';
import ChangePassword from '@/views/ChangePassword.vue';
import jrjxh_day from '@/views/jrjxh_day.vue';
import LW from '@/views/LW.vue';
import JRJConfig from '@/views/JRJConfig.vue';
import jrjpx from '@/views/JRJPX.vue';
import dvc_change from '@/views/DVC_CHANGE.vue';
import hb_weight from '@/views/Hebing_weight.vue';
import dsxh from '@/views/DSXH.vue';
import xxh_jrjxh from '@/views/XXH_XHDB.vue';
import ColorantPage from '@/views/ColorantPage.vue';
import { ElMessage } from 'element-plus';

const routes = [
  { path: '/', name: 'Login', component: LoginPage },
  // { path: '/login', name: 'Login', component: LoginPage },
  { path: '/home', name: 'Home', component: HomePage, meta: { requiresAuth: true }},
  { path: '/overview', name: 'Overview', component: Overview ,meta: { requiresAuth: true, permission: 'view_main' }},
  { path: '/usermanagement', name: 'Usermanagement', component: Usermanagement, meta: { requiresAuth: true, permission: 'manage_users' }},
  { path: '/createuser', name: 'CreateUser', component: CreateUser, meta: { requiresAuth: true, permission: 'manage_users' }},
  { path: '/changepassword', name: 'ChangePassword', component: ChangePassword, meta: { requiresAuth: true, permission: 'manage_users' }},
  { path: '/jrjxh_day', name: 'jrjxh_day', component: jrjxh_day, meta: { requiresAuth: true, permission: 'view_report_jrjxh' }},
  { path: '/lw', name: 'LW', component: LW, meta: { requiresAuth: true, permission: 'view_report_lw' }},
  { path: '/jrjconfig', name: 'JRJConfig', component: JRJConfig, meta: { requiresAuth: true, permission: 'view_report_jrjconfig' }},
  { path: '/jrjpx', name: 'jrjpx', component: jrjpx, meta: { requiresAuth: true, permission: 'view_report_jrjpx' }},
  { path: '/dvc_change', name: 'dvc_change', component: dvc_change, meta: { requiresAuth: true, permission: 'view_report_dvcchange' }},
  { path: '/hb_weight', name: 'hb_weight', component: hb_weight, meta: { requiresAuth: true, permission: 'view_report_hbweight' }},
  { path: '/dsxh', name: 'dsxh', component: dsxh, meta: { requiresAuth: true, permission: 'view_report_dsxh' }},
  { path: '/xxh_jrjxh', name: 'xxh_jrjxh', component: xxh_jrjxh, meta: { requiresAuth: true, permission: 'view_report_xxhjrjxh' }},
  { path: '/colorant', name: 'ColorantPage', component: ColorantPage, meta: { requiresAuth: true, permission: 'manage_colorant' }}
];

const router = createRouter({
  history: createWebHistory('/'),
  routes,
});

// 全局前置守卫
router.beforeEach(async (to, from, next) => {
  console.log('Navigating to:', to.path);

  // 如果是前往登录页面，直接允许
  if (to.path === '/') {
    next();
    return;
  }

  // 验证会话
  const isSessionValid = await store.dispatch('verifySession');
  
  // 检查是否需要登录
  if (to.matched.some(record => record.meta.requiresAuth) && !isSessionValid) {
    console.log('Not logged in, redirecting to login');
    next('/');
    return;
  }

  // 检查权限
  if (to.meta.permission) {
    const hasPermission = store.getters.hasPermission(to.meta.permission);
    if (!hasPermission) {
      ElMessage.error('您没有权限访问此页面');
      next('/overview');
      return;
    }
  }

  next();
});

export default router;
