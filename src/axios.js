import axios from 'axios';
import { ElLoading, ElMessage } from 'element-plus';

// 创建一个 axios 实例
const instance = axios.create({
  baseURL: '', // 移除baseURL，使用完整的URL路径
  timeout: 15000, // 设置请求超时时间
});

let loadingInstance = null;

// 添加请求拦截器
instance.interceptors.request.use(
  function (config) {
    // 打印请求信息
    console.log('发送请求:', {
      url: config.url,
      method: config.method,
      data: config.data,
      headers: config.headers
    });
    
    // 判断是否需要显示加载动画
    if (config.showLoading !== false) {
      loadingInstance = ElLoading.service({
        lock: true,
        text: '加载中...',
        spinner: 'el-icon-loading',
        background: 'rgba(0, 0, 0, 0.7)',
      });
    }
    return config;
  },
  function (error) {
    // 请求错误时关闭加载动画
    if (loadingInstance) {
      loadingInstance.close();
    }
    console.error('请求错误:', error);
    return Promise.reject(error);
  }
);

// 添加响应拦截器
instance.interceptors.response.use(
  function (response) {
    // 打印响应信息
    console.log('收到响应:', {
      url: response.config.url,
      status: response.status,
      data: response.data
    });
    
    // 响应成功时关闭加载动画
    if (loadingInstance) {
      loadingInstance.close();
    }
    return response;
  },
  function (error) {
    // 响应错误时关闭加载动画
    if (loadingInstance) {
      loadingInstance.close();
    }
    
    // 打印错误信息
    console.error('响应错误:', {
      url: error.config?.url,
      status: error.response?.status,
      message: error.message,
      response: error.response?.data
    });
    
    // 显示错误消息
    if (error.response) {
      ElMessage.error(error.response.data.message || '请求失败');
    } else {
      ElMessage.error('网络错误，请检查网络连接');
    }
    
    return Promise.reject(error);
  }
);

export default instance;
