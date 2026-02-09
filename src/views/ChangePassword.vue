<template>
  <div class="home-page">
    <NavBar />
    <div class="content">

      <!-- 修改用户密码 -->
      <h1>修改用户密码</h1>
      <el-form :model="passwordForm" ref="passwordForm" label-width="120px" class="password-form">
        <el-form-item label="用户名" required>
          <el-input v-model="passwordForm.username" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item label="新密码" required>
          <el-input type="password" v-model="passwordForm.newPassword" placeholder="请输入新密码"></el-input>
        </el-form-item>
        <el-form-item label="确认密码" required>
          <el-input type="password" v-model="passwordForm.confirmPassword" placeholder="请确认新密码"></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="changePassword">修改密码</el-button>
        </el-form-item>
      </el-form>

    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus';
import axios from '@/axios';
import NavBar from '@/components/NavBar.vue';
import dayjs from 'dayjs';

export default {
  name: 'ManagePage',
  components: {
    NavBar,
  },
  data() {
    return {
      passwordForm: {
        username: '',
        newPassword: '',
        confirmPassword: ''
      },
      rotationForm: {
        startTime: '',
        rotationPattern: '', // 用于显示班组顺序
        shiftType: '12' // 默认为12小时制
      },
      selectedGroup: '', // 选择的班组选项
      groupOptions: ['甲', '乙', '丙'],  // 班组选项
      rotationPatterns: [] // 用于存储从服务器获取的班组规则
    };
  },
  created() {
    this.checkLogin();
  },
  methods: {
    // 新增登录检查方法
    checkLogin() {
        // 这里可以根据实际情况修改，比如从Vuex中获取登录状态或者从Cookie/LocalStorage中获取session_id
        const isLoggedIn = !!localStorage.getItem('session_id'); // 简单示例，检查localStorage中是否有session_id
        if (!isLoggedIn) {
          this.$router.push('/'); // 未登录，跳转到登录页面
        }
      },
    async changePassword() {
      console.log("改密码")
      if (this.passwordForm.newPassword !== this.passwordForm.confirmPassword) {
        ElMessage.error('密码不一致');
        return;
      }

      try {
        const response = await axios.get(`/users?username=${this.passwordForm.username}`);
        console.log(response)
        const user = response.data.users.find(user => user.username === this.passwordForm.username);
        console.log(user)
        
        if (!user) {
          ElMessage.error('用户不存在');
          return;
        }

        const userId = user.id;
        console.log(userId)
        
        await axios.post(`/users/${userId}/password`, {
          password: this.passwordForm.newPassword
        });
        
        ElMessage.success('密码修改成功');
        this.$router.push('/usermanagement');
        
      } catch (error) {
        ElMessage.error('密码修改失败');
      }
    },
    calculateEndTime(startTime, pattern, shiftType) {
      const shifts = pattern; // 班组顺序已经是数组格式，如 ["甲", "乙", "丙"]
      let endTime = dayjs(startTime);

      shifts.forEach(() => {
        endTime = endTime.add(shiftType, 'hour'); // 每个班次增加工作时长（8小时或12小时）
      });

      return endTime.format('YYYY-MM-DD HH:mm');
    },
    resetForm() {
      this.rotationForm.startTime = '';
      this.rotationForm.rotationPattern = '';
      this.rotationForm.shiftType = '12';
    }
  }
};
</script>

<style scoped>
.home-page {
  display: flex;
}

.content {
  flex-grow: 1;
  padding: 20px;
  background-color: #f5f5f5;
}

.rotation-form,
.password-form {
  max-width: 600px;
  margin: auto;
  margin-bottom: 30px;
}

.rotation-input-container {
  display: flex;
  align-items: center;
  position: relative;
}

.rotation-textarea {
  width: calc(100% - 30px); /* 除去选择器的宽度 */
  margin-right: 5px;
  border-radius: 4px;
  padding: 5px;
  height: 38px; /* 与选择器高度保持一致 */
}

.rotation-select {
  width: 45px; /* 最小宽度，仅显示下拉箭头 */
  position: relative;
  right: 0;
  top: 0;
  height: 38px; /* 与textarea高度保持一致 */
  overflow: hidden; /* 隐藏超出部分 */
}
</style>
