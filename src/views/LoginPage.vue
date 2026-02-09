<template>
  <div class="login-page">
    <div class="header">
      <img src="@/assets/logo_black.png" alt="Logo" class="logo">
    </div>
    <div class="login-container">
      <div class="login-box">
        <h2 class="login-title">登录系统</h2>
        <el-form :model="loginForm" ref="loginForm" @submit.native.prevent="handleLogin" class="login-form">
          <el-form-item prop="username">
            <el-input v-model="loginForm.username" placeholder="用户名" prefix-icon="el-icon-user"></el-input>
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="loginForm.password" type="password" placeholder="密码" prefix-icon="el-icon-lock"></el-input>
          </el-form-item>
          <el-form-item>
            <el-checkbox v-model="loginForm.remember">记住我</el-checkbox>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleLogin" class="login-button">登录</el-button>
          </el-form-item>
        </el-form>
        <div class="login-links">
          <el-link type="primary" @click="showResetPasswordDialog">忘记密码</el-link>
          <el-link type="primary" @click="signInAttention">注册</el-link>
        </div>
      </div>
    </div>
    <!-- 重置密码弹窗 -->
    <el-dialog title="重置密码" v-model="resetPasswordDialogVisible" width="400px">
      <el-form :model="resetForm">
        <el-form-item label="用户名">
          <el-input v-model="resetForm.username" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="resetForm.newPassword" type="password" placeholder="请输入新密码"></el-input>
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button @click="resetPasswordDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleResetPassword">重置密码</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus';
import { mapActions } from 'vuex';
import axios from '@/axios';

export default {
  data() {
    return {
      loginForm: {
        username: '',
        password: '',
        remember: false,
      },
      resetPasswordDialogVisible: false, // 控制弹窗的显示
      resetForm: {
        username: '',
        newPassword: '',
      },
    };
  },
  methods: {
    ...mapActions(['login']),
    async handleLogin() {
      try {
        console.log('开始登录请求，用户名:', this.loginForm.username);
        
        const apiUrl = `/api/login`;
        console.log('请求URL:', apiUrl);
        
        const response = await axios.post(apiUrl, this.loginForm);
        console.log('登录响应:', response.data);

        if (response.data.success) {
          const { session_id, user } = response.data;
          
          // 使用 Vuex Store 来设置用户会话信息
          await this.$store.dispatch('login', {
            session_id,
            username: user.username,
            permissions: user.permissions
          });

          ElMessage.success('登录成功');
          
          // 根据权限选择默认跳转页面
          this.redirectAfterLogin(user.permissions);
        } else {
          ElMessage.error(response.data.message || '登录失败，请检查用户名和密码');
        }
      } catch (error) {
        console.error('登录请求失败:', error);
        ElMessage.error('登录失败，请检查用户名和密码');
      }
    },
    // 根据用户权限跳转到合适的页面
    redirectAfterLogin(permissions) {
      // console.log('用户权限:', permissions);
      this.$router.push('/home');
    },
    showResetPasswordDialog() {
      this.resetForm.username = this.loginForm.username; // 默认使用登录框中的用户名
      this.resetPasswordDialogVisible = true;
    },
    signInAttention(){
      ElMessage.error('请联系系统管理员添加账户');
    },
    async handleResetPassword() {
      try {
        const response = await axios.post('/api/reset-password', this.resetForm);
        if (response.data.success) {
          ElMessage.success('密码重置成功，请使用新密码登录');
          this.resetPasswordDialogVisible = false; // 关闭弹窗
        } else {
          ElMessage.error(response.data.message || '密码重置失败，请重试');
        }
      } catch (error) {
        ElMessage.error('请求失败，请稍后再试');
      }
    },
    handleDialogClose() {
      // 当弹窗关闭时，清空表单数据
      this.resetForm.username = '';
      this.resetForm.newPassword = '';
    },
  },
};
</script>

<style scoped>
.login-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f0f2f5;
}

.header {
  display: flex;
  align-items: center;
  padding: 20px;
}

.logo {
  width: auto;
  height: 50px;
  margin-right: 10px;
}

.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  flex-grow: 1;
}

.login-box {
  width: 400px;
  padding: 40px;
  background: #fff;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  border-radius: 8px;
}

.login-title {
  text-align: center;
  font-size: 24px;
  color: #333;
  margin-bottom: 30px;
}

.login-form {
  margin-bottom: 20px;
}

.login-button {
  width: 100%;
}

.login-links {
  display: flex;
  justify-content: space-between;
}
</style>
