<template>
  <div class="dashboard">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-content">
        <h1>欢迎回来，{{ username }}</h1>
        <p>今天是 {{ currentDate }}，系统运行正常</p>
      </div>
      <div class="welcome-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
        </svg>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-cards">
      <div class="stat-card" v-for="(stat, index) in stats" :key="index">
        <div class="stat-icon" :style="{ background: stat.gradient }">
          <span>{{ stat.icon }}</span>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
        <div class="stat-trend" :class="stat.trend > 0 ? 'up' : 'down'">
          {{ stat.trend > 0 ? '+' : '' }}{{ stat.trend }}%
        </div>
      </div>
    </div>

    <!-- 功能快捷入口 -->
    <div class="quick-actions">
      <h3 class="section-title">快捷操作</h3>
      <div class="action-grid">
        <div class="action-item" v-for="(action, index) in quickActions" :key="index" @click="navigateTo(action.path)">
          <div class="action-icon" :style="{ background: action.gradient }">
            {{ action.icon }}
          </div>
          <div class="action-name">{{ action.name }}</div>
        </div>
      </div>
    </div>

    <!-- 系统状态 -->
    <div class="system-status">
      <h3 class="section-title">系统状态</h3>
      <div class="status-grid">
        <div class="status-item" v-for="(item, index) in systemStatus" :key="index">
          <div class="status-indicator" :class="item.status"></div>
          <div class="status-info">
            <span class="status-name">{{ item.name }}</span>
            <span class="status-desc">{{ item.desc }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// 获取用户名
const username = computed(() => {
  return sessionStorage.getItem('username') || 'Admin'
})

// 当前日期
const currentDate = computed(() => {
  const date = new Date()
  const options = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
  return date.toLocaleDateString('zh-CN', options)
})

// 统计数据
const stats = ref([
  { icon: '👥', label: '用户总数', value: '1,234', trend: 12, gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { icon: '📋', label: '菜单数量', value: '56', trend: 5, gradient: 'linear-gradient(135deg, #00f2fe, #4facfe)' },
  { icon: '🛡️', label: '角色数量', value: '8', trend: 0, gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { icon: '📊', label: '今日访问', value: '892', trend: -3, gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)' }
])

// 快捷操作
const quickActions = ref([
  { icon: '👤', name: '用户管理', path: '/sys/user', gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { icon: '🛠️', name: '角色管理', path: '/sys/role', gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { icon: '📝', name: '菜单管理', path: '/sys/menu', gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
  { icon: '🤖', name: 'AI助手', path: '/llm/chat', gradient: 'linear-gradient(135deg, #fa709a, #fee140)' }
])

// 系统状态
const systemStatus = ref([
  { name: '数据库连接', desc: '运行正常', status: 'online' },
  { name: 'API服务', desc: '响应时间 23ms', status: 'online' },
  { name: '缓存服务', desc: 'Redis运行中', status: 'online' },
  { name: 'AI服务', desc: '服务可用', status: 'online' }
])

const navigateTo = (path) => {
  router.push(path)
}
</script>

<style lang="scss" scoped>
.dashboard {
  padding: 24px;
  animation: fadeIn 0.4s ease;
}

/* 欢迎横幅 */
.welcome-banner {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.15));
  border: 1px solid rgba(102, 126, 234, 0.3);
  border-radius: 20px;
  padding: 32px 40px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(102, 126, 234, 0.1) 0%, transparent 70%);
    pointer-events: none;
  }
  
  .welcome-content {
    h1 {
      font-size: 28px;
      font-weight: 700;
      color: #fff;
      margin: 0 0 8px 0;
      background: linear-gradient(90deg, #fff, #a8b4ff);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    
    p {
      color: rgba(255, 255, 255, 0.7);
      margin: 0;
      font-size: 15px;
    }
  }
  
  .welcome-icon {
    svg {
      width: 80px;
      height: 80px;
      color: rgba(102, 126, 234, 0.5);
      animation: float 3s ease-in-out infinite;
    }
  }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

/* 统计卡片 */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 28px;
}

.stat-card {
  background: rgba(26, 26, 46, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: all 0.3s ease;
  cursor: pointer;
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3), 0 0 20px rgba(102, 126, 234, 0.15);
    border-color: rgba(102, 126, 234, 0.3);
  }
  
  .stat-icon {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    flex-shrink: 0;
  }
  
  .stat-info {
    flex: 1;
    
    .stat-value {
      font-size: 26px;
      font-weight: 700;
      color: #fff;
    }
    
    .stat-label {
      font-size: 13px;
      color: rgba(255, 255, 255, 0.6);
      margin-top: 4px;
    }
  }
  
  .stat-trend {
    font-size: 13px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 20px;
    
    &.up {
      background: rgba(103, 194, 58, 0.15);
      color: #67c23a;
    }
    
    &.down {
      background: rgba(245, 108, 108, 0.15);
      color: #f56c6c;
    }
  }
}

/* 快捷操作 */
.quick-actions {
  margin-bottom: 28px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 16px 0;
  display: flex;
  align-items: center;
  gap: 10px;
  
  &::before {
    content: '';
    width: 4px;
    height: 18px;
    background: linear-gradient(180deg, #667eea, #00f2fe);
    border-radius: 2px;
  }
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.action-item {
  background: rgba(26, 26, 46, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(26, 26, 46, 0.9);
    border-color: rgba(102, 126, 234, 0.4);
    transform: translateY(-2px);
    
    .action-icon {
      transform: scale(1.1);
    }
  }
  
  .action-icon {
    width: 56px;
    height: 56px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 26px;
    margin: 0 auto 12px;
    transition: transform 0.3s ease;
  }
  
  .action-name {
    color: rgba(255, 255, 255, 0.85);
    font-size: 14px;
    font-weight: 500;
  }
}

/* 系统状态 */
.status-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.status-item {
  background: rgba(26, 26, 46, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  
  .status-indicator {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
    
    &.online {
      background: #67c23a;
      box-shadow: 0 0 10px rgba(103, 194, 58, 0.5);
      animation: pulse 2s ease-in-out infinite;
    }
    
    &.offline {
      background: #f56c6c;
      box-shadow: 0 0 10px rgba(245, 108, 108, 0.5);
    }
    
    &.warning {
      background: #e6a23c;
      box-shadow: 0 0 10px rgba(230, 162, 60, 0.5);
    }
  }
  
  .status-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
    
    .status-name {
      color: rgba(255, 255, 255, 0.9);
      font-size: 14px;
      font-weight: 500;
    }
    
    .status-desc {
      color: rgba(255, 255, 255, 0.5);
      font-size: 12px;
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 响应式适配 */
@media screen and (max-width: 1200px) {
  .stat-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .action-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media screen and (max-width: 768px) {
  .stat-cards {
    grid-template-columns: 1fr;
  }
  
  .action-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .status-grid {
    grid-template-columns: 1fr;
  }
  
  .welcome-banner {
    padding: 24px;
    
    .welcome-content h1 {
      font-size: 22px;
    }
    
    .welcome-icon svg {
      width: 60px;
      height: 60px;
    }
  }
}
</style>
