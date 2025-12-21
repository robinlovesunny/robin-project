<template>
  <el-tabs
      v-model="editableTabsValue"
      type="card"
      class="demo-tabs"
      closable
      @tab-remove="removeTab"
      @tab-click="handleTabClick"
  >
    <el-tab-pane
        v-for="item in editableTabs"
        :key="item.name"
        :label="item.title"
        :name="item.name"
    >
    </el-tab-pane>
  </el-tabs>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import store from '@/store'

const router = useRouter()
const editableTabsValue = ref(store.state.editableTabsValue)
const editableTabs = ref(store.state.editableTabs)

// 处理标签页点击事件
const handleTabClick = (tab) => {
  console.log('标签页点击:', tab.paneName) // 调试信息
  // 跳转到对应的路由
  router.push(tab.paneName)
}

// 移除标签页
const removeTab = (targetName) => {
  const tabs = editableTabs.value
  let activeName = editableTabsValue.value
  
  // 如果关闭的是当前激活的标签页，需要切换到其他标签页
  if (activeName === targetName) {
    tabs.forEach((tab, index) => {
      if (tab.name === targetName) {
        const nextTab = tabs[index + 1] || tabs[index - 1]
        if (nextTab) {
          activeName = nextTab.name
        }
      }
    })
  }

  // 更新状态
  editableTabsValue.value = activeName
  editableTabs.value = tabs.filter((tab) => tab.name !== targetName)

  // 同步到store
  store.state.editableTabsValue = editableTabsValue.value
  store.state.editableTabs = editableTabs.value
  
  // 跳转到新的激活标签页
  router.push({path: activeName})
}

// 刷新标签页数据
const refreshTabs = () => {
  editableTabs.value = store.state.editableTabs
  editableTabsValue.value = store.state.editableTabsValue
}

// 监听store状态变化
watch(store.state, () => {
  refreshTabs()
}, {deep: true, immediate: true})
</script>

<style>
/* 标签页内容区域样式 */
.el-tabs__content {
  padding: 0px !important;
}

.demo-tabs > .el-tabs__content {
  padding: 32px;
  color: #6b778c;
  font-size: 32px;
  font-weight: 600;
}

/* 科技感标签页样式 */
.demo-tabs .el-tabs__header {
  margin: 0;
  border: none;
}

.demo-tabs .el-tabs__nav {
  border: none !important;
}

.demo-tabs .el-tabs__item {
  background: transparent !important;
  border: none !important;
  color: rgba(255, 255, 255, 0.6) !important;
  padding: 0 20px !important;
  height: 40px;
  line-height: 40px;
  transition: all 0.3s ease !important;
}

.demo-tabs .el-tabs__item:hover {
  color: rgba(255, 255, 255, 0.9) !important;
}

.demo-tabs .el-tabs__item.is-active {
  background: rgba(102, 126, 234, 0.2) !important;
  color: #00f2fe !important;
  border-radius: 6px 6px 0 0;
  position: relative;
}

.demo-tabs .el-tabs__item.is-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 60%;
  height: 2px;
  background: linear-gradient(90deg, #667eea, #00f2fe);
  border-radius: 1px;
}

.demo-tabs .el-tabs__item .is-icon-close {
  color: rgba(255, 255, 255, 0.4) !important;
  transition: all 0.3s ease;
}

.demo-tabs .el-tabs__item .is-icon-close:hover {
  color: #f56c6c !important;
  background: rgba(245, 108, 108, 0.2) !important;
}

.el-main {
  padding: 0px;
}
</style>
