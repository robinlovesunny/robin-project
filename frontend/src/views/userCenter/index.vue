<template>
  <div class="app-container">
    <!-- 如果用户数据不存在，显示加载提示 -->
    <div v-if="!currentUser" class="loading-container">
      <el-alert
        title="用户信息加载中..."
        type="info"
        :closable="false">
      </el-alert>
    </div>
    
    <!-- 用户数据存在时显示个人中心内容 -->
    <el-row :gutter="20" v-else>
      <el-col :span="6">
        <el-card class="box-card">
          <template v-slot:header>
            <div class="clearfix">
              <span>个人信息</span>
            </div>
          </template>
          <div>
            <div class="text-center">
              <!-- 用户头像组件 -->
              <avatar :user="currentUser"/>
            </div>
            <!-- 用户基本信息列表 -->
            <ul class="list-group list-group-striped">
              <li class="list-group-item">
                <svg-icon icon="user"/>&nbsp;&nbsp;用户名称
                <div class="pull-right">{{ currentUser.username || '未设置' }}</div>
              </li>
              <li class="list-group-item">
                <svg-icon icon="phone"/>&nbsp;&nbsp;手机号码
                <div class="pull-right">{{ currentUser.phonenumber || '未设置' }}</div>
              </li>
              <li class="list-group-item">
                <svg-icon icon="email"/>&nbsp;&nbsp;用户邮箱
                <div class="pull-right">{{ currentUser.email || '未设置' }}</div>
              </li>
              <li class="list-group-item">
                <svg-icon icon="peoples"/>&nbsp;&nbsp;所属角色
                <div class="pull-right">{{ currentUser.roles || '未设置' }}</div>
              </li>
              <li class="list-group-item">
                <svg-icon icon="date"/>&nbsp;&nbsp;创建日期
                <div class="pull-right">{{ currentUser.login_date || '未设置' }}</div>
              </li>
            </ul>
          </div>
        </el-card>
      </el-col>
      <el-col :span="18">
        <el-card>
          <template v-slot:header>
            <div class="clearfix">
              <span>基本资料</span>
            </div>
          </template>
          <!-- 标签页组件，包含基本资料和修改密码 -->
          <el-tabs v-model="activeTab">
            <el-tab-pane label="基本资料" name="userinfo">
              <userInfo :user="currentUser"/>
            </el-tab-pane>
            <el-tab-pane label="修改密码" name="resetPwd">
              <resetPwd :user="currentUser"/>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import {ref, onMounted} from "vue";
import avatar from './components/avatar'
import userInfo from './components/userInfo'
import resetPwd from './components/resetPwd'

// 从sessionStorage获取当前用户信息
let currentUser = null
try {
  const userStr = sessionStorage.getItem("currentUser")
  if (userStr) {
    currentUser = JSON.parse(userStr)
    console.log('个人中心 - 用户数据:', currentUser) // 调试信息
  } else {
    console.warn('个人中心 - 未找到用户数据')
  }
} catch (error) {
  console.error('个人中心 - 解析用户数据失败:', error)
}

// 当前激活的标签页
const activeTab = ref("userinfo")

// 组件挂载时的处理
onMounted(() => {
  console.log('个人中心页面已挂载，用户数据:', currentUser)
})
</script>

<style lang="scss" scoped>
/* 加载容器样式 */
.loading-container {
  padding: 20px;
  text-align: center;
}

/* 列表组样式 */
.list-group-striped > .list-group-item {
  border-left: 0;
  border-right: 0;
  border-radius: 0;
  padding-left: 0;
  padding-right: 0;
}

.list-group-item {
  border-bottom: 1px solid #e7eaec;
  border-top: 1px solid #e7eaec;
  margin-bottom: -1px;
  padding: 11px 0;
  font-size: 13px;
}

.pull-right {
  float: right !important;
}

/* 卡片样式 */
::v-deep .el-card__body {
  height: 230px;
}

::v-deep .box-card {
  height: 450px;
}
</style>
