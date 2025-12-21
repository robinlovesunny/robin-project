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

// 从 sessionStorage 获取 currentUser，如果没有则用空对象，防止报错
const currentUser = JSON.parse(sessionStorage.getItem("currentUser")) || {}
// 如果 currentUser.avatar 不存在，则使用默认头像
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
  color: rgba(255, 255, 255, 0.85);
  display: flex;
  align-items: center;
  padding: 6px 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(102, 126, 234, 0.15);
    color: #00f2fe;
  }
  
  .el-avatar {
    border: 2px solid rgba(102, 126, 234, 0.5);
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
  }
  
  .el-icon {
    color: rgba(255, 255, 255, 0.6);
    transition: transform 0.3s ease;
  }
  
  &:hover .el-icon {
    transform: rotate(180deg);
  }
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
