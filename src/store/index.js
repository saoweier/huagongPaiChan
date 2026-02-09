// store.js
import { createStore } from 'vuex';
import axios from 'axios';

const store = createStore({
  state: {
    user: {
      session_id: localStorage.getItem('session_id') || null,
      username: localStorage.getItem('username') || '',
      permissions: JSON.parse(localStorage.getItem('permissions')) || []
    }
  },
  mutations: {
    setSession(state, { session_id, username, permissions }) {
      state.user.session_id = session_id;
      state.user.username = username;
      state.user.permissions = permissions;
      
      localStorage.setItem('session_id', session_id);
      localStorage.setItem('username', username);
      localStorage.setItem('permissions', JSON.stringify(permissions));
    },
    clearSession(state) {
      state.user.session_id = null;
      state.user.username = '';
      state.user.permissions = [];
      
      localStorage.removeItem('session_id');
      localStorage.removeItem('username');
      localStorage.removeItem('permissions');
    }
  },
  actions: {
    async login({ commit }, { session_id, username, permissions }) {
      commit('setSession', { session_id, username, permissions });
    },
    async logout({ commit, state }) {
      try {
        await axios.post('/api/logout', { session_id: state.user.session_id });
      } catch (error) {
        console.error('登出时发生错误:', error);
      } finally {
        commit('clearSession');
      }
    },
    async verifySession({ commit, state }) {
      if (!state.user.session_id) return false;
      
      try {
        const response = await axios.post('/api/verify-session', {
          session_id: state.user.session_id
        });
        
        if (response.data.success) {
          const { username, permissions } = response.data.user;
          commit('setSession', {
            session_id: state.user.session_id,
            username,
            permissions
          });
          return true;
        }
      } catch (error) {
        console.error('验证会话时发生错误:', error);
      }
      
      commit('clearSession');
      return false;
    }
  },
  getters: {
    isLoggedIn: state => !!state.user.session_id,
    hasPermission: state => permission => {
      if (state.user.permissions.includes('role_admin')) {
        return true;
      }
      return state.user.permissions.includes(permission);
    }
  }
});

export default store;
