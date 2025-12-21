<!-- 登录页面组件 -->
<template>
  <!-- 登录页面主容器 -->
  <div class="login">
    <!-- 登录表单容器，使用Element Plus的表单组件 -->
    <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form">
      <!-- 页面标题 -->
      <h3 class="title">Robin Agent System</h3>

      <!-- 用户名输入框 -->
      <el-form-item prop="username">
        <el-input
            v-model="loginForm.username"
            type="text"
            size="large"
            auto-complete="off"
            placeholder="账号"
        >
          <!-- 用户名输入框前缀图标 -->
          <template #prefix><svg-icon icon="user" /></template>
        </el-input>
      </el-form-item>

      <!-- 密码输入框 -->
      <el-form-item prop="password">
        <el-input
            v-model="loginForm.password"
            type="password"
            size="large"
            auto-complete="off"
            placeholder="密码"
            @keyup.enter="handleLogin"
        >
          <!-- 密码输入框前缀图标 -->
          <template #prefix><svg-icon icon="password" /></template>
        </el-input>
      </el-form-item>

      <!-- 验证码输入框和图片 -->
      <el-form-item prop="captcha">
        <div class="captcha-row">
          <el-input
              v-model="loginForm.captcha"
              type="text"
              size="large"
              auto-complete="off"
              placeholder="验证码"
              @keyup.enter="handleLogin"
              class="captcha-input"
          >
            <!-- 验证码输入框前缀图标 -->
            <template #prefix><svg-icon icon="validCode" /></template>
          </el-input>
          <div class="captcha-container">
            <img 
              :src="captchaUrl" 
              alt="验证码" 
              class="captcha-image" 
              @click="refreshCaptcha"
              title="点击刷新验证码"
            >
          </div>
        </div>
      </el-form-item>

      <!-- 记住密码复选框 -->
      <el-checkbox v-model="loginForm.remember" class="remember-checkbox" style="margin:0px 0px 25px 0px;">记住密码</el-checkbox>

      <!-- 登录按钮 -->
      <el-form-item style="width:100%;">
        <el-button
            size="large"
            type="primary"
            style="width:100%;"
            @click.prevent="handleLogin"
        >
          <span>登 录</span>
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
  // 导入Vue 3 Composition API
  import {ref, onMounted} from 'vue'
  // 导入Vue Router
  import { useRouter } from 'vue-router'
  // 导入自定义的HTTP请求工具
  import requestUtil from '@/util/request'
  // 导入查询字符串处理库
  import qs from 'qs'
  // 导入Element Plus消息提示组件
  import {ElMessage} from 'element-plus'
  // 导入js-cookie库
  import Cookies from "js-cookie";
  // 导入jsencrypt库
  import { encrypt, decrypt } from "@/util/jsencrypt";

  /**
   * 登录表单数据
   * 使用ref创建响应式数据对象
   */
  const loginForm = ref({
    username: '',  // 用户名
    password: '',   // 密码
    remember: false, // 记住密码
    captcha: '', // 验证码
    captcha_id: '' // 验证码ID
  })

  /**
   * 登录表单引用
   * 用于调用表单验证方法
   */
  const loginRef = ref(null)

  /**
   * 验证码URL
   */
  const captchaUrl = ref('')

  /**
   * 登录表单验证规则
   * 定义用户名和密码的验证规则
   */
  const loginRules = {
    username: [{required: true, trigger: "blur", message: "请输入您的账号"}],
    password: [{required: true, trigger: "blur", message: "请输入您的密码"}],
    captcha: [{required: true, trigger: "blur", message: "请输入验证码"}]
  };

  /**
   * 刷新验证码
   */
  const refreshCaptcha = async () => {
    try {
      // 获取验证码ID和图片URL（使用代理路径，避免跨域问题）
      const response = await fetch("/user/captcha?get_id=1&t=" + Date.now())
      if (response.ok) {
        const data = await response.json()
        const captchaId = data.captcha_id
        
        if (captchaId) {
          loginForm.value.captcha_id = captchaId
          console.log('获取到验证码ID:', captchaId)
          
          // 使用代理路径获取图片
          captchaUrl.value = data.image_url + "&t=" + Date.now()
        } else {
          console.warn('未能获取到验证码ID')
          ElMessage.error('获取验证码ID失败')
        }
      } else {
        console.error('获取验证码请求失败')
        ElMessage.error('获取验证码失败')
      }
    } catch (error) {
      console.error('获取验证码失败:', error)
      ElMessage.error('获取验证码失败')
    }
  }

  /**
   * 处理登录逻辑
   * 1. 验证表单数据
   * 2. 发送登录请求到后端API
   * 3. 处理登录响应结果
   * 4. 保存token到sessionStorage
   */
  const handleLogin = () => {
    // 调用表单验证方法
    loginRef.value.validate(async (valid) => {
      if (valid) {
        try {
          // 发送POST请求到后端登录接口
          // 使用qs.stringify将表单数据转换为查询字符串格式
          let result = await requestUtil.post("user/login?" + qs.stringify(loginForm.value))
          console.log(result)
          
          let data = result.data
          
          // 判断登录是否成功
          if (data.code == 200) {
            // 登录成功：显示成功消息并保存token
            ElMessage.success(data.info)
            window.sessionStorage.setItem("token", data.token)
            window.sessionStorage.setItem("currentUser", JSON.stringify(data.user))
            window.sessionStorage.setItem("menuList", JSON.stringify(data.menuList))
            // TODO: 这里可以添加页面跳转逻辑
            // 勾选了需要记住密码设置在 cookie 中设置记住用户名和密码
            if (loginForm.value.remember) {
              Cookies.set("username", loginForm.value.username, { expires: 30 });
              Cookies.set("password", encrypt(loginForm.value.password), { expires: 30 });
              Cookies.set("remember", loginForm.value.remember, { expires: 30 });
            } else {
              // 否则移除
              Cookies.remove("username");
              Cookies.remove("password");
              Cookies.remove("remember");
            }
            // 跳转页面
            router.replace("/")
          } else {
            // 登录失败：显示错误消息
            ElMessage.error(data.info)
            // 刷新验证码
            refreshCaptcha()
            // 清空验证码输入
            loginForm.value.captcha = ''
          }
        } catch (error) {
          // 处理网络请求异常
          console.error("登录请求失败:", error)
          ElMessage.error("网络请求失败，请稍后重试")
          // 刷新验证码
          refreshCaptcha()
          // 清空验证码输入
          loginForm.value.captcha = ''
        }
      } else {
        // 表单验证失败
        console.log("验证失败")
      }
    })
  }

  /**
   * 获取cookie
   */
  function getCookie() {
    const username = Cookies.get("username");
    const password = Cookies.get("password");
    const remember = Cookies.get("remember");
    loginForm.value = {
      username: username === undefined ? loginForm.value.username : username,
      password: password === undefined ? loginForm.value.password : decrypt(password),
      remember: remember === undefined ? false : Boolean(remember),
      captcha: '',
      captcha_id: '' // 重置验证码ID
    };
  }

  // 获取cookie
  getCookie();

  // 获取Vue Router实例
  const router = useRouter();

  // 组件挂载后刷新验证码
  onMounted(() => {
    refreshCaptcha()
  })

</script>

<style lang="scss" scoped>
/* 链接样式 */
a {
  color: white
}

/* 登录页面主容器样式 */
.login {
  display: flex;              /* 使用弹性布局 */
  justify-content: center;    /* 水平居中 */
  align-items: center;        /* 垂直居中 */
  height: 100%;              /* 占满整个视口高度 */
  background-image: url("../assets/images/lingma.jpg");  /* 背景图片 */
  background-size: cover;     /* 背景图片覆盖整个容器 */
}

/* 页面标题样式 - 彩色渐变动画效果 */
.title {
  margin: 0px auto 30px auto;  /* 外边距设置 */
  text-align: center;          /* 文字居中 */
  font-weight: bold;           /* 字体加粗 */
  font-size: 24px;             /* 字体大小 */
  background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #f5576c, #4facfe, #00f2fe, #667eea);
  background-size: 300% 100%;  /* 背景放大用于动画 */
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradient-flow 4s ease infinite;  /* 渐变动画 */
}

/* 渐变流动动画 */
@keyframes gradient-flow {
  0% {
    background-position: 0% 50%;
  }
  50% {
    background-position: 100% 50%;
  }
  100% {
    background-position: 0% 50%;
  }
}

/* 登录表单容器样式 */
.login-form {
  border-radius: 6px;         /* 圆角边框 */
  background: #ffffff;        /* 白色背景 */
  width: 400px;              /* 固定宽度 */
  padding: 25px 25px 5px 25px; /* 内边距 */

  /* 输入框样式 */
  .el-input {
    height: 40px;             /* 输入框高度 */

    /* 输入框内部input元素样式 */
    input {
      display: inline-block;   /* 行内块元素 */
      height: 40px;           /* 高度 */
    }
  }

  /* 输入框图标样式 */
  .input-icon {
    height: 39px;             /* 图标高度 */
    width: 14px;              /* 图标宽度 */
    margin-left: 0px;         /* 左边距 */
  }
}

/* 登录提示文字样式 */
.login-tip {
  font-size: 13px;            /* 字体大小 */
  text-align: center;         /* 文字居中 */
  color: #bfbfbf;            /* 文字颜色 */
}

/* 登录验证码容器样式 */
.login-code {
  width: 33%;                 /* 宽度占比 */
  height: 40px;              /* 高度 */
  float: right;              /* 右浮动 */
  
  /* 验证码图片样式 */
  img {
    cursor: pointer;          /* 鼠标指针样式 */
    vertical-align: middle;   /* 垂直对齐方式 */
  }
}

/* 页面底部版权信息样式 */
.el-login-footer {
  height: 40px;              /* 高度 */
  line-height: 40px;         /* 行高，用于垂直居中文字 */
  position: fixed;           /* 固定定位 */
  bottom: 0;                 /* 底部对齐 */
  width: 100%;               /* 占满宽度 */
  text-align: center;        /* 文字居中 */
  color: #fff;               /* 白色文字 */
  font-family: Arial;        /* 字体 */
  font-size: 12px;           /* 字体大小 */
  letter-spacing: 1px;       /* 字母间距 */
}

/* 验证码图片样式 */
.login-code-img {
  height: 40px;              /* 高度 */
  padding-left: 12px;        /* 左内边距 */
}

/* 验证码行样式 */
.captcha-row {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

/* 验证码输入框样式 */
.captcha-input {
  flex: 1;
}

/* 验证码容器样式 */
.captcha-container {
  width: 100px;
  height: 40px;
  cursor: pointer;
  flex-shrink: 0;
  
  .captcha-image {
    width: 100%;
    height: 100%;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    box-sizing: border-box;
    object-fit: cover;
    
    &:hover {
      border-color: #409eff;
    }
  }
}

/* 记住密码复选框标签样式 */
.remember-checkbox {
  :deep(.el-checkbox__label) {
    font-size: 12px;  /* 字体调小 */
    font-weight: normal;  /* 不加粗 */
  }
}
</style>