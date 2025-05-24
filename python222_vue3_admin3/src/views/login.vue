<!-- 登入頁面組件 -->
<template>
  <!-- 登入頁面容器 -->
  <div class="login">
    <!-- 登入表單 -->
    <el-form ref="loginRef" class="login-form">
      <!-- 系統標題 -->
      <h3 class="title">Robin管理系统</h3>
      <!-- 帳號輸入框 -->
      <el-form-item>
        <el-input
          type="text"
          size="large"
          auto-complete="off"
          placeholder="账号"
        >
        <template #prefix><svg-icon icon="user" /></template>
        </el-input>
      </el-form-item>
      <!-- 密碼輸入框 -->
      <el-form-item>
        <el-input
          type="password"
          size="large"
          auto-complete="off"
          placeholder="密码"
        >
        <template #prefix><svg-icon icon="password" /></template>
        </el-input>
      </el-form-item>
      <!-- 記住密碼選項 -->
      <el-checkbox style="margin:0px 0px 25px 0px;">记住密码</el-checkbox>
      <!-- 登入按鈕 -->
      <el-form-item style="width:100%;">
        <el-button
          size="large"
          type="primary"
          style="width:100%;"
        >
          <span>登 录</span>
        </el-button>
      </el-form-item>
    </el-form>
    <!-- 頁面底部版權信息 -->
    <div class="el-login-footer">
      <span>Copyright © 2013-2025 <a href="" target="_blank">lingma</a> 版权所有.</span>
    </div>
  </div>
</template>

<!-- 組件邏輯部分 -->
<script setup>
// TODO: 添加登入相關邏輯
</script>

<!-- 組件樣式 -->
<style lang="scss" scoped>
// 超連結樣式
a {
  color: white;
}

// 登入頁面容器樣式
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-image: url("../assets/images/lingma03.jpg");
  background-size: cover;
}

// 標題樣式
.title {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
}

// 登入表單樣式
.login-form {
  border-radius: 6px;
  background: #ffffff;
  width: 400px;
  padding: 25px 25px 5px 25px;

  // 輸入框樣式
  .el-input {
    height: 40px;
    
    input {
      display: inline-block;
      height: 40px;
    }
  }

  // 輸入框圖標樣式
  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0px;
  }
}

// 提示文字樣式
.login-tip {
  font-size: 13px;
  text-align: center;
  color: #bfbfbf;
}

// 驗證碼區域樣式
.login-code {
  width: 33%;
  height: 40px;
  float: right;

  img {
    cursor: pointer;
    vertical-align: middle;
  }
}

// 頁面底部樣式
.el-login-footer {
  height: 40px;
  line-height: 40px;
  position: fixed;
  bottom: 0;
  width: 100%;
  text-align: center;
  color: #fff;
  font-family: Arial;
  font-size: 12px;
  letter-spacing: 1px;
}

// 驗證碼圖片樣式
.login-code-img {
  height: 40px;
  padding-left: 12px;
}
</style>