// store.js
import { createStore } from 'vuex';

const store = createStore({
  state: {
    user: {
      token: localStorage.getItem('token') || null,  // 初始化时从localStorage读取
      permissions: JSON.parse(localStorage.getItem('permissions')) || [], // 初始化权限
      username: localStorage.getItem('username') || '' // 初始化用户名
    }
  },
  mutations: {
    setToken(state, token) {
      state.user.token = token;
      localStorage.setItem('token', token); // 更新localStorage
    },
    setUserPermissions(state, permissions) {
      state.user.permissions = permissions;
      localStorage.setItem('permissions', JSON.stringify(permissions)); // 更新localStorage
    },
    setUsername(state, username) {
      state.user.username = username;
      localStorage.setItem('username', username); // 更新localStorage
    },
    logout(state) {
      state.user.token = null;
      state.user.permissions = [];
      state.user.username = '';
      localStorage.removeItem('token'); // 清除localStorage
      localStorage.removeItem('permissions'); // 清除权限
      localStorage.removeItem('username'); // 清除用户名
    }
  },
  actions: {
    login({ commit }, { token, permissions, username }) {
      commit('setToken', token);
      commit('setUserPermissions', permissions);
      commit('setUsername', username);
    },
    logout({ commit }) {
      commit('logout');
    }
  },
  getters: {
    hasPermission: (state) => (permission) => {
      // 管理员拥有所有权限
      if (state.user.permissions.includes('role_admin')) {
        return true;
      }
      // 其他用户根据具体权限判断
      return state.user.permissions.includes(permission);
    }
  }
});

export default store;
