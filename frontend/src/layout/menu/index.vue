<template>
    <el-menu
        active-text-color="#00f2fe"
        background-color="transparent"
        class="el-menu-vertical-demo tech-menu"
        text-color="rgba(255, 255, 255, 0.75)"
        router
  
        :default-active="'/index'"
    >
      <el-menu-item index="/index" @click="openTab({name:'首页',path:'/index'})">
        <el-icon>
          <home-filled/>
        </el-icon>
        <span>首页</span>
      </el-menu-item>
  
      <el-sub-menu :index="menu.path" v-for="menu in menuList">
        <template #title>
          <el-icon>
            <svg-icon :icon="menu.icon"/>
          </el-icon>
          <span>{{menu.name}}</span>
        </template>
        <el-menu-item :index="item.path" v-for="item in menu.children" @click="openTab(item)">
          <el-icon>
            <svg-icon :icon="item.icon"/>
          </el-icon>
          <span>{{item.name}}</span>
        </el-menu-item>
      </el-sub-menu>
  
  
    </el-menu>
  </template>
  
  <script setup>
  import store from '@/store'
  import {
    HomeFilled
  } from '@element-plus/icons-vue'
  
  
  const menuList=JSON.parse(sessionStorage.getItem("menuList"))
  
  const openTab=(item)=>{
    store.commit('ADD_TABS',item)
  }
  </script>
  
  <style lang="scss" scoped>
  /* 科技感菜单样式 */
  .tech-menu {
    border-right: none !important;
    padding: 10px 8px;
    
    /* Logo区域 */
    &::before {
      content: 'Robin';
      display: block;
      text-align: center;
      padding: 20px 0 30px 0;
      font-size: 22px;
      font-weight: bold;
      background: linear-gradient(90deg, #667eea, #764ba2, #00f2fe);
      background-size: 200% 100%;
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: gradient-flow 3s ease infinite;
      letter-spacing: 2px;
    }
    
    /* 菜单项通用样式 */
    :deep(.el-menu-item),
    :deep(.el-sub-menu__title) {
      border-radius: 8px;
      margin: 4px 0;
      transition: all 0.3s ease;
      
      &:hover {
        background: rgba(102, 126, 234, 0.15) !important;
        color: #fff !important;
      }
    }
    
    /* 激活状态 */
    :deep(.el-menu-item.is-active) {
      background: linear-gradient(135deg, rgba(102, 126, 234, 0.25), rgba(118, 75, 162, 0.2)) !important;
      color: #00f2fe !important;
      position: relative;
      
      &::before {
        content: '';
        position: absolute;
        left: 0;
        top: 50%;
        transform: translateY(-50%);
        width: 3px;
        height: 60%;
        background: linear-gradient(180deg, #667eea, #00f2fe);
        border-radius: 0 2px 2px 0;
      }
    }
    
    /* 子菜单背景 */
    :deep(.el-sub-menu .el-menu) {
      background: rgba(0, 0, 0, 0.2) !important;
      border-radius: 8px;
      margin-top: 4px;
    }
    
    /* 图标样式 */
    :deep(.el-icon) {
      color: inherit;
    }
  }
  
  /* 渐变动画 */
  @keyframes gradient-flow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
  }
  </style>
  