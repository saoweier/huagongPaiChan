<template>
  <div class="home-page">
    <NavBar />
    <div class="content">
      <router-view>
        <div class="overview">
          <h1>首页</h1>
        </div>
      </router-view>
    </div>
  </div>
</template>

<script>
import NavBar from '@/components/NavBar.vue';
import axios from '@/axios';

export default {
  name: 'Overview',
  components: {
    NavBar,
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

.overview {
  padding: 0px;
}

.grid-container {
  display: grid;
  grid-template-columns: repeat(12, 1fr); /* 27列 */
  grid-template-rows: repeat(9, 1fr); /* 4行 */
  gap: 10px;
  justify-items: center;
  align-items: center;
}

.grid-item {
  border: 1px solid #ddd; /* 调整边框颜色 */
  padding: 10px;
  text-align: center;
  width: 80px; /* 设置固定宽度 */
  height: 40px; /* 设置固定高度 */
  border-radius: 8px; /* 添加圆角 */
  background: linear-gradient(to bottom, #ffffff, #f0f0f0); /* 渐变底色 */
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.15); /* 添加阴影 */
  transition: transform 0.2s; /* 添加过渡效果 */
}
.grid-item:hover {
  transform: translateY(-5px); /* 悬停效果 */
}

.grid-item p {
  margin: 0; /* 移除段落的默认外边距 */
  line-height: 1.6; /* 设置 p 标签的行高 */
  font-size: 10px;
}
.status-alert {
  background: linear-gradient(to bottom, #fff8e1, #ffe082); /* 渐变底色 (警报状态) */
}
.label-time {
  font-size: 6px;
}
</style>
