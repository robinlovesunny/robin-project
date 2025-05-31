<template>
  <el-dropdown>
    <span class="el-dropdown-link">
      <el-avatar shape="square" :size="40" :src="squareUrl" />
      &nbsp;&nbsp;{{currentUser.username}}
      <el-icon class="el-icon--right">
        <arrow-down />
      </el-icon>
    </span>
    <template #dropdown>
      <el-dropdown-menu>
        <el-dropdown-item @click="openUserCenter">
          个人中心
        </el-dropdown-item>
        <el-dropdown-item @click="logout">安全退出</el-dropdown-item>
      </el-dropdown-menu>
    </template>
  </el-dropdown>
</template>

<script setup>
import { ArrowDown } from '@element-plus/icons-vue'
import requestUtil,{getServerUrl} from '@/util/request'
import router from '@/router'
import store from '@/store'

const currentUser=JSON.parse(sessionStorage.getItem("currentUser"))

// 处理头像URL，如果avatar为null或undefined，使用默认头像
const avatarFileName = currentUser.avatar || 'default.jpg'
const squareUrl = getServerUrl() + 'media/userAvatar/' + avatarFileName

// 打开个人中心页面并添加到标签页
const openUserCenter = () => {
  const userCenterTab = {
    name: '个人中心',
    path: '/userCenter'
  }
  // 添加到标签页
  store.commit('ADD_TABS', userCenterTab)
  // 跳转到个人中心页面
  router.push('/userCenter')
}

const logout=()=>{
  window.sessionStorage.clear()
  store.commit('RESET_TAB')
  router.replace("/login")
}
</script>

<style lang="scss" scoped>
.el-dropdown-link {
  cursor: pointer;
  color: var(--el-color-primary);
  display: flex;
  align-items: center;
}

.el-dropdown-menu .el-dropdown-menu__item a {
  text-decoration: none;
  color: inherit;
  display: block;
  width: 100%;
  height: 100%;
}

.el-dropdown-menu .el-dropdown-menu__item a:hover {
  color: var(--el-color-primary);
}
</style>
