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
  background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%);
  background-size: 400% 400%;
  animation: bg-gradient 20s ease infinite;
  
  .sidebar {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    overflow-y: auto;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 4px 0 20px rgba(0, 0, 0, 0.3);
  }
  
  .header {
    padding: 0;
    background: linear-gradient(90deg, rgba(26, 26, 46, 0.95), rgba(22, 33, 62, 0.95));
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(10px);
  }
  
  .tabs-container {
    background: rgba(26, 26, 46, 0.9);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
  }
  
  .main-content {
    background: linear-gradient(180deg, rgba(22, 33, 62, 0.3) 0%, rgba(15, 52, 96, 0.2) 100%);
    overflow-y: auto;
    position: relative;
    
    /* 内容区域轻微光晕效果 */
    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 100px;
      background: linear-gradient(180deg, rgba(102, 126, 234, 0.03) 0%, transparent 100%);
      pointer-events: none;
    }
  }
  
  .footer {
    padding: 10px 20px;
    background: linear-gradient(90deg, rgba(26, 26, 46, 0.95), rgba(22, 33, 62, 0.95));
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    height: auto;
    backdrop-filter: blur(10px);
  }
}

/* 背景渐变动画 */
@keyframes bg-gradient {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}
</style>
