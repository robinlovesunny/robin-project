<template>
  <!-- 主应用路由视图 -->
  <router-view />
</template>

<script setup>
// 移除不必要的路由监听逻辑，因为个人中心现在是主布局的子路由
// 标签页的添加将通过点击菜单或链接时的openTab方法来处理
</script>

<style>
/* 全局样式设置 */
html,
body,
#app {
  height: 100%;
}

/* 应用容器样式 */
.app-container {
  padding: 20px;
}
</style>