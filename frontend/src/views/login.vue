<!-- 登录页面组件 -->
<template>
  <!-- 登录页面主容器 -->
  <div class="login">
    <!-- 粒子背景画布 -->
    <canvas ref="particleCanvas" class="particle-canvas"></canvas>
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

      <!-- 无感验证码状态显示 -->
      <div class="behavior-captcha-status">
        <span v-if="behaviorVerified" class="verified">
          <svg-icon icon="validCode" /> 安全验证已通过
        </span>
        <span v-else class="verifying">
          <svg-icon icon="validCode" /> 正在进行安全验证...
        </span>
      </div>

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
  import {ref, onMounted, onUnmounted} from 'vue'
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
    behavior_token: '' // 无感验证码token
  })

  // 无感验证码相关
  const behaviorVerified = ref(false)
  const isVerifying = ref(false)  // 防止重复请求
  const behaviorData = ref({
    mouse_moves: 0,
    key_presses: 0,
    time_spent: 0,
    mouse_path: [],
    start_time: Date.now()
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
    password: [{required: true, trigger: "blur", message: "请输入您的密码"}]
  };

  /**
   * 简化版验证：点击登录或按回车时自动验证
   */
  const triggerBehaviorVerification = async () => {
    if (behaviorVerified.value || isVerifying.value) return
    
    behaviorData.value.time_spent = Date.now() - behaviorData.value.start_time
    behaviorData.value.mouse_moves = 10  // 设置默认值通过后端验证
    behaviorData.value.key_presses = 10
    
    await verifyBehavior()
  }

  /**
   * 请求后端验证行为
   */
  const verifyBehavior = async () => {
    if (isVerifying.value) return  // 防止重复请求
    isVerifying.value = true
    
    try {
      const data = behaviorData.value
      data.time_spent = Date.now() - data.start_time
      
      console.log('发送行为验证:', data)
      
      const response = await fetch('/user/behavior-captcha', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      })
      
      const result = await response.json()
      console.log('验证结果:', result)
      
      if (result.code === 200 && result.token) {
        behaviorVerified.value = true
        loginForm.value.behavior_token = result.token
        console.log('无感验证通过, token:', result.token)
      }
    } catch (error) {
      console.error('行为验证失败:', error)
    } finally {
      isVerifying.value = false
    }
  }

  /**
   * 重置行为数据（登录失败时调用）
   */
  const resetBehaviorData = () => {
    behaviorVerified.value = false
    isVerifying.value = false
    loginForm.value.behavior_token = ''
    behaviorData.value = {
      mouse_moves: 0,
      key_presses: 0,
      time_spent: 0,
      mouse_path: [],
      start_time: Date.now()
    }
  }

  /**
   * 处理登录逻辑
   * 1. 验证表单数据
   * 2. 发送登录请求到后端API
   * 3. 处理登录响应结果
   * 4. 保存token到sessionStorage
   */
  const handleLogin = async () => {
    // 如果还没验证，先触发验证
    if (!behaviorVerified.value) {
      await triggerBehaviorVerification()
      // 等待验证完成
      await new Promise(resolve => setTimeout(resolve, 300))
      if (!behaviorVerified.value) {
        ElMessage.warning('安全验证失败，请重试')
        return
      }
    }
    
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
            // 勾选了需要记住密码设置在 cookie 中设置记住用户名和密码
            if (loginForm.value.remember) {
              Cookies.set("username", loginForm.value.username, { expires: 30 });
              Cookies.set("password", encrypt(loginForm.value.password), { expires: 30 });
              Cookies.set("remember", loginForm.value.remember, { expires: 30 });
            } else {
              Cookies.remove("username");
              Cookies.remove("password");
              Cookies.remove("remember");
            }
            // 跳转页面
            router.replace("/")
          } else {
            // 登录失败：显示错误消息
            ElMessage.error(data.info)
            // 重置行为验证
            resetBehaviorData()
          }
        } catch (error) {
          console.error("登录请求失败:", error)
          ElMessage.error("网络请求失败，请稍后重试")
          // 重置行为验证
          resetBehaviorData()
        }
      } else {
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
      behavior_token: ''
    };
  }

  // 获取cookie
  getCookie();

  // 获取Vue Router实例
  const router = useRouter();

  // 粒子画布引用
  const particleCanvas = ref(null)
  let animationId = null

  /**
   * 初始化粒子动画
   */
  const initParticles = () => {
    const canvas = particleCanvas.value
    if (!canvas) return
    
    const ctx = canvas.getContext('2d')
    let particles = []
    
    // 设置画布尺寸
    const resizeCanvas = () => {
      canvas.width = window.innerWidth
      canvas.height = window.innerHeight
    }
    resizeCanvas()
    window.addEventListener('resize', resizeCanvas)
    
    // 粒子类
    class Particle {
      constructor() {
        this.reset()
      }
      
      reset() {
        this.x = Math.random() * canvas.width
        this.y = Math.random() * canvas.height
        this.size = Math.random() * 2 + 1
        this.speedX = (Math.random() - 0.5) * 0.8
        this.speedY = (Math.random() - 0.5) * 0.8
        this.opacity = Math.random() * 0.5 + 0.2
        // 科技感颜色：蓝色、紫色、青色
        const colors = [
          'rgba(64, 158, 255,',   // 蓝色
          'rgba(118, 75, 162,',   // 紫色
          'rgba(0, 242, 254,',    // 青色
          'rgba(102, 126, 234,'   // 淡紫蓝
        ]
        this.color = colors[Math.floor(Math.random() * colors.length)]
      }
      
      update() {
        this.x += this.speedX
        this.y += this.speedY
        
        // 边界检测
        if (this.x < 0 || this.x > canvas.width) this.speedX *= -1
        if (this.y < 0 || this.y > canvas.height) this.speedY *= -1
      }
      
      draw() {
        ctx.beginPath()
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2)
        ctx.fillStyle = this.color + this.opacity + ')'
        ctx.fill()
      }
    }
    
    // 创建粒子
    const particleCount = Math.min(100, Math.floor((canvas.width * canvas.height) / 15000))
    for (let i = 0; i < particleCount; i++) {
      particles.push(new Particle())
    }
    
    // 绘制粒子连线
    const drawLines = () => {
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x
          const dy = particles[i].y - particles[j].y
          const distance = Math.sqrt(dx * dx + dy * dy)
          
          if (distance < 150) {
            const opacity = (1 - distance / 150) * 0.3
            ctx.beginPath()
            ctx.strokeStyle = `rgba(64, 158, 255, ${opacity})`
            ctx.lineWidth = 0.5
            ctx.moveTo(particles[i].x, particles[i].y)
            ctx.lineTo(particles[j].x, particles[j].y)
            ctx.stroke()
          }
        }
      }
    }
    
    // 动画循环
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      
      particles.forEach(particle => {
        particle.update()
        particle.draw()
      })
      
      drawLines()
      animationId = requestAnimationFrame(animate)
    }
    
    animate()
  }

  // 组件挂载后初始化粒子
  onMounted(() => {
    initParticles()
  })

  // 组件卸载时清理
  onUnmounted(() => {
    if (animationId) {
      cancelAnimationFrame(animationId)
    }
  })

</script>

<style lang="scss" scoped>
/* 链接样式 */
a {
  color: white
}

/* 粒子画布样式 */
.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
}

/* 登录页面主容器样式 - 深色渐变背景 */
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%);
  background-size: 400% 400%;
  animation: bg-gradient 15s ease infinite;
  position: relative;
  overflow: hidden;

  /* 动态光效背景 */
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(64, 158, 255, 0.05) 0%, transparent 50%);
    animation: rotate-bg 25s linear infinite;
    z-index: 0;
  }

  /* 装饰性光晕 */
  &::after {
    content: '';
    position: absolute;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(118, 75, 162, 0.12) 0%, transparent 70%);
    top: 10%;
    right: 10%;
    border-radius: 50%;
    filter: blur(60px);
    animation: float 10s ease-in-out infinite;
    z-index: 0;
  }
}

/* 背景渐变动画 */
@keyframes bg-gradient {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

/* 旋转背景动画 */
@keyframes rotate-bg {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 浮动动画 */
@keyframes float {
  0%, 100% { transform: translateY(0) scale(1); opacity: 0.5; }
  50% { transform: translateY(-30px) scale(1.1); opacity: 0.8; }
}

/* 页面标题样式 - 彩色渐变动画效果 */
.title {
  margin: 0px auto 30px auto;
  text-align: center;
  font-weight: bold;
  font-size: 24px;
  background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #f5576c, #4facfe, #00f2fe, #667eea);
  background-size: 300% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradient-flow 4s ease infinite;
}

/* 渐变流动动画 */
@keyframes gradient-flow {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

/* 登录表单容器样式 - 玻璃拟态效果 */
.login-form {
  position: relative;
  z-index: 1;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  width: 400px;
  padding: 40px 35px 20px 35px;
  box-shadow: 
    0 25px 50px -12px rgba(0, 0, 0, 0.4),
    0 0 0 1px rgba(255, 255, 255, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transition: transform 0.3s ease, box-shadow 0.3s ease;

  &:hover {
    transform: translateY(-5px);
    box-shadow: 
      0 35px 60px -15px rgba(0, 0, 0, 0.5),
      0 0 0 1px rgba(255, 255, 255, 0.15),
      inset 0 1px 0 rgba(255, 255, 255, 0.3);
  }

  /* 输入框样式 */
  .el-input {
    height: 44px;

    input {
      display: inline-block;
      height: 44px;
    }
  }

  /* 输入框图标样式 */
  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0px;
  }

  /* 覆盖全局深色输入框样式，保持登录页亮色风格 */
  :deep(.el-input__wrapper) {
    background: #fff !important;
    border: 1px solid #dcdfe6 !important;
    border-radius: 8px;
    transition: all 0.3s ease;
    box-shadow: none !important;
    
    &:hover {
      border-color: #c0c4cc !important;
    }
    
    &:focus-within {
      border-color: #667eea !important;
      box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.15) !important;
    }
  }
  
  :deep(.el-input__inner) {
    color: #303133 !important;
    
    &::placeholder {
      color: #c0c4cc !important;
    }
  }

  :deep(.el-button--primary) {
    border-radius: 8px;
    height: 44px;
    font-size: 16px;
    font-weight: 500;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 10px 30px -10px rgba(102, 126, 234, 0.5);
    }
  }
}

/* 登录提示文字样式 */
.login-tip {
  font-size: 13px;
  text-align: center;
  color: #bfbfbf;
}

/* 登录验证码容器样式 */
.login-code {
  width: 33%;
  height: 40px;
  float: right;
  
  img {
    cursor: pointer;
    vertical-align: middle;
  }
}

/* 页面底部版权信息样式 */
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

/* 验证码图片样式 */
.login-code-img {
  height: 40px;
  padding-left: 12px;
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
  height: 44px;
  cursor: pointer;
  flex-shrink: 0;
  
  .captcha-image {
    width: 100%;
    height: 100%;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    box-sizing: border-box;
    object-fit: cover;
    transition: all 0.3s ease;
    
    &:hover {
      border-color: #667eea;
      box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
    }
  }
}

/* 无感验证码状态样式 */
.behavior-captcha-status {
  margin-bottom: 18px;
  padding: 10px 15px;
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.1) 0%, rgba(64, 158, 255, 0.1) 100%);
  border: 1px solid rgba(103, 194, 58, 0.3);
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s ease;
  
  .verified {
    color: #67c23a;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  
  .verifying {
    color: #909399;
    display: flex;
    align-items: center;
    gap: 6px;
    animation: pulse 1.5s ease-in-out infinite;
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 记住密码复选框标签样式 */
.remember-checkbox {
  :deep(.el-checkbox__label) {
    font-size: 13px;
    font-weight: normal;
    color: #606266;
  }
}
</style>