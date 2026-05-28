const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  lintOnSave: false,

  devServer: {
    host: '0.0.0.0',
    port: 8082,
    // 仅允许本地和 Docker 容器访问，拒绝任意 Host 头
    allowedHosts: [
      'localhost',
      '127.0.0.1',
      '.local',
      'dmp_frontend',
      'frontend'
    ],
    proxy: {
      '/api': {
        // 优先读环境变量；本地开发指向 127.0.0.1:8000；Docker 内指向 backend:8000
        target: process.env.VUE_APP_API_URL || 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        ws: true
      }
    },
    historyApiFallback: {
      index: '/index.html'
    }
  },

  configureWebpack: {
    resolve: {
      alias: {
        '@': require('path').resolve(__dirname, 'src')
      }
    }
  }
})
