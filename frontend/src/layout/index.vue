<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="200px" class="sidebar">
      <Menu />
    </el-aside>
    
    <!-- 主要内容区域 -->
    <el-container>
      <!-- 头部 -->
      <el-header class="header">
        <Header />
      </el-header>
      
      <!-- 标签页 -->
      <div class="tabs-container">
        <Tabs />
      </div>
      
      <!-- 主内容区域 -->
      <el-main class="main-content">
        <router-view />
      </el-main>
      
      <!-- 底部 -->
      <el-footer class="footer">
        <Footer />
      </el-footer>
    </el-container>
  </el-container>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import Header from './header/index.vue'
import Menu from './menu/index.vue'
import Tabs from './tabs/index.vue'
import Footer from './footer/index.vue'

const router = useRouter()

// 检查用户是否已登录
onMounted(() => {
  const token = window.sessionStorage.getItem("token")
  if (!token) {
    // 如果没有token，跳转到登录页
    router.replace("/login")
  }
})
</script>

<style lang="scss" scoped>
.layout-container {
  height: 100vh;
  
  .sidebar {
    background-color: #2d3a4b;
    overflow-y: auto;
  }
  
  .header {
    padding: 0;
    background-color: #F5F5F5;
    border-bottom: 1px solid #e6e6e6;
  }
  
  .tabs-container {
    background-color: #fff;
    border-bottom: 1px solid #e6e6e6;
  }
  
  .main-content {
    background-color: #f0f2f5;
    overflow-y: auto;
  }
  
  .footer {
    padding: 10px 20px;
    background-color: #fff;
    border-top: 1px solid #e6e6e6;
    height: auto;
  }
}
</style>
