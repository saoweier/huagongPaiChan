const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    proxy: {
      '/vue-admin-template': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        pathRewrite: {
          '^/vue-admin-template': '/vue-admin-template'
        }
      },
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        pathRewrite: {
          '^/api': '/api'
        }
      }
    }
  }
}) 