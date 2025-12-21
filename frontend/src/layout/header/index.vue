<template>
    <div class="navbar">
      <Breadcrumb/>
      <div class="navbar-right">
        <Avatar/>
      </div>
    </div>
  </template>
  
  <script setup>
  import Breadcrumb from './components/breadcrumb'
  import Avatar from './components/avatar'
  
  
  </script>
  
  <style lang="scss" scoped>
  .navbar {
    width: 100%;
    height: 60px;
    overflow: hidden;
    background: transparent;
    padding: 0 20px;
    display: flex;
    align-items: center;
    box-sizing: border-box;
    position: relative;
  
    .navbar-right {
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: flex-end;
  
      ::v-deep .navbar-item {
        display: inline-block;
        margin-left: 18px;
        font-size: 22px;
        color: rgba(255, 255, 255, 0.75);
        box-sizing: border-box;
        cursor: pointer;
        transition: all 0.3s ease;
        
        &:hover {
          color: #00f2fe;
        }
      }
    }
    
    /* 面包屑文字颜色 */
    :deep(.el-breadcrumb__inner),
    :deep(.el-breadcrumb__separator) {
      color: rgba(255, 255, 255, 0.6) !important;
    }
    
    :deep(.el-breadcrumb__inner.is-link) {
      color: rgba(255, 255, 255, 0.8) !important;
      transition: color 0.3s ease;
      
      &:hover {
        color: #00f2fe !important;
      }
    }
  }
  </style>
  