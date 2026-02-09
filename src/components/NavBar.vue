<template>
  <div class="nav-container" :class="{ 'collapsed': isCollapsed }">
    <!-- 顶部标题区域 -->
    <div class="nav-header">
      <div class="system-title">
        <span class="title-text" :class="{ 'hidden': isCollapsed }">浸润剂排产系统</span>
      </div>
    </div>

    <!-- 导航菜单 -->
    <el-menu
      :default-active="activeMenu"
      class="el-menu-vertical"
      :collapse="isCollapsed"
      @select="handleSelect"
      background-color="#304156"
      text-color="#bfcbd9"
      active-text-color="#409EFF"
    >
      <!-- 首页菜单 -->
      <el-menu-item v-if="hasPermission('view_main')" index="1">
        <router-link to="/home" exact>
          <i class="el-icon-s-home"></i>
          <span class="menu-text" :class="{ 'hidden': isCollapsed }">首页</span>
        </router-link>
      </el-menu-item>

      <!-- 数据报表子菜单 -->
      <el-sub-menu v-if="canViewAnyReport" index="2">
        <template #title>
          <i class="el-icon-s-data"></i>
          <span class="menu-text" :class="{ 'hidden': isCollapsed }">浸润剂排产</span>
        </template>
        <el-menu-item v-if="hasPermission('view_report_jrjxh')" index="2-1">
          <router-link to="/jrjxh_day" exact>浸润剂消耗</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_lw')" index="2-2">
          <router-link to="/lw" exact>炉位数据</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_jrjconfig')" index="2-3">
          <router-link to="/jrjconfig" exact>浸润剂配置</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_dvcchange')" index="2-4">
          <router-link to="/dvc_change" exact>储罐更换</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_hbweight')" index="2-5">
          <router-link to="/hb_weight" exact>合并配置重量</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_jrjpx')" index="2-6">
          <router-link to="/jrjpx" exact>浸润剂排产</router-link>
        </el-menu-item>
      </el-sub-menu>

      <!-- 数据报表子菜单 -->
      <el-sub-menu v-if="canViewAnyReport" index="4">
        <template #title>
          <i class="el-icon-lock"></i>
          <span class="menu-text" :class="{ 'hidden': isCollapsed }">数据报表</span>
        </template>
        <el-menu-item v-if="hasPermission('view_report_dsxh')" index="4-1">
          <router-link to="/dsxh" exact>吨丝消耗</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('view_report_xxhjrjxh')" index="4-2">
          <router-link to="/xxh_jrjxh" exact>小循环浸润剂消耗</router-link>
        </el-menu-item>
      </el-sub-menu>

      <!-- 权限管理子菜单 -->
      <el-sub-menu v-if="hasPermission('manage_users')" index="3">
        <template #title>
          <i class="el-icon-lock"></i>
          <span class="menu-text" :class="{ 'hidden': isCollapsed }">权限管理</span>
        </template>
        <el-menu-item index="3-1">
          <router-link to="/usermanagement" exact>用户管理</router-link>
        </el-menu-item>
        <el-menu-item index="3-2">
          <router-link to="/createuser" exact>创建用户</router-link>
        </el-menu-item>
        <el-menu-item index="3-3">
          <router-link to="/changepassword" exact>修改密码</router-link>
        </el-menu-item>
        <el-menu-item v-if="hasPermission('manage_colorant')" index="3-4">
          <router-link to="/colorant" exact>着色剂维护</router-link>
        </el-menu-item>
      </el-sub-menu>
    </el-menu>

    <!-- 底部用户信息区域 -->
    <div class="user-info">
      <el-dropdown trigger="click" @command="handleCommand">
        <div class="user-dropdown">
          <div class="user-details" :class="{ 'hidden': isCollapsed }">
            <span class="username">{{ username }}</span>
          </div>
          <i class="el-icon-arrow-down el-icon--right" :class="{ 'hidden': isCollapsed }"></i>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="logout">
              <i class="el-icon-switch-button"></i>
              退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script>
import { defineComponent, computed, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStore } from 'vuex';
import { ElMessage } from 'element-plus';

export default defineComponent({
  name: 'NavBar',
  setup() {
    const route = useRoute();
    const router = useRouter();
    const store = useStore();
    const isCollapsed = ref(false);

    // 获取当前用户名
    const username = computed(() => store.state.user.username);

    // 检查权限的方法
    const hasPermission = (permission) => {
      return store.getters.hasPermission(permission);
    };

    // 检查是否至少有查看一个报表的权限
    const canViewAnyReport = computed(() => {
      const reportPermissions = [
        'view_report_jrjxh',
        'view_report_lw',
        'view_report_jrjconfig',
        'view_report_dvcchange',
        'view_report_jrjpx',
        'view_report_hbweight',
        'view_report_dsxh',
        'view_report_xxhjrjxh'
      ];
      return reportPermissions.some(perm => hasPermission(perm));
    });

    // 获取当前激活的菜单项
    const activeMenu = computed(() => {
      const path = route.path;
      if (path.startsWith('/home')) return '1';
      if (path.startsWith('/jrjxh_day')) return '2-1';
      if (path.startsWith('/lw')) return '2-2';
      if (path.startsWith('/jrjconfig')) return '2-3';
      if (path.startsWith('/dvc_change')) return '2-4';
      if (path.startsWith('/hb_weight')) return '2-5';
      if (path.startsWith('/jrjpx')) return '2-6';
      if (path.startsWith('/dsxh')) return '4-1';
      if (path.startsWith('/xxh_jrjxh')) return '4-2';
      if (path.startsWith('/usermanagement')) return '3-1';
      if (path.startsWith('/createuser')) return '3-2';
      if (path.startsWith('/changepassword')) return '3-3';
      if (path.startsWith('/colorant')) return '3-4';
      return '1';
    });

    // 处理菜单选择
    const handleSelect = (index) => {
      console.log('Selected menu:', index);
    };

    // 处理下拉菜单命令
    const handleCommand = async (command) => {
      if (command === 'logout') {
        try {
          await store.dispatch('logout');
          ElMessage.success('退出登录成功');
          router.push('/');
        } catch (error) {
          console.error('登出失败:', error);
          ElMessage.error('退出登录失败');
        }
      }
    };

    return {
      isCollapsed,
      username,
      activeMenu,
      hasPermission,
      canViewAnyReport,
      handleSelect,
      handleCommand
    };
  }
});
</script>

<style scoped>
.nav-container {
  min-height: 100vh;
  height: auto;
  background-color: #304156;
  transition: width 0.3s;
  position: relative;
  display: flex;
  flex-direction: column;
}

.nav-container.collapsed {
  width: 64px;
}

/* 顶部标题区域样式 */
.nav-header {
  height: 60px;
  padding: 10px;
  background-color: #263445;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.system-title {
  display: flex;
  align-items: center;
  color: #fff;
}

.logo {
  height: 32px;
  margin-right: 10px;
}

.title-text {
  font-size: 16px;
  font-weight: bold;
  white-space: nowrap;
  transition: opacity 0.3s;
}

/* 导航菜单样式 */
.el-menu-vertical {
  flex: 1;
  border-right: none;
  overflow-y: auto;
  min-height: calc(100vh - 120px);
}

.el-menu-vertical:not(.el-menu--collapse) {
  width: 200px;
}

/* 底部用户信息区域样式 */
.user-info {
  padding: 15px;
  background-color: #263445;
  border-top: 1px solid #1f2d3d;
  flex-shrink: 0;
  position: sticky;
  bottom: 0;
}

.user-dropdown {
  display: flex;
  align-items: center;
  color: #bfcbd9;
  cursor: pointer;
  padding: 5px;
  transition: all 0.3s;
}

.user-dropdown:hover {
  color: #409EFF;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #409EFF;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 10px;
}

.user-avatar i {
  font-size: 18px;
  color: #fff;
}

.user-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  transition: opacity 0.3s;
}

.username {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 2px;
}

.user-role {
  font-size: 12px;
  color: #909399;
}

/* 菜单文本样式 */
.menu-text {
  transition: opacity 0.3s;
}

/* 隐藏元素样式 */
.hidden {
  opacity: 0;
  width: 0;
  overflow: hidden;
  display: inline-block;
}

/* 确保链接样式正确 */
a {
  text-decoration: none;
  color: inherit;
  display: block;
  width: 100%;
}

/* 菜单项悬停效果 */
.el-menu-item:hover {
  background-color: #263445 !important;
}

/* 子菜单样式 */
.el-sub-menu .el-menu-item {
  min-width: 160px;
}

/* 下拉菜单样式 */
:deep(.el-dropdown-menu__item) {
  display: flex;
  align-items: center;
  padding: 8px 20px;
}

:deep(.el-dropdown-menu__item i) {
  margin-right: 8px;
}

/* 图标样式 */
.el-icon-arrow-down {
  font-size: 12px;
  transition: opacity 0.3s;
}

/* 自定义滚动条样式 */
.el-menu-vertical::-webkit-scrollbar {
  width: 6px;
}

.el-menu-vertical::-webkit-scrollbar-thumb {
  background-color: #4a5064;
  border-radius: 3px;
}

.el-menu-vertical::-webkit-scrollbar-track {
  background-color: #304156;
}
</style>
