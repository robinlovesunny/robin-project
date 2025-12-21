<template>
  <div class="chat-container">
    <!-- 标题区域 -->
    <div class="chat-header">
      <h1 class="chat-title">你好，我是千问</h1>
    </div>

    <!-- 消息列表区域 -->
    <div class="messages-area" ref="messagesArea">
      <div v-for="(msg, index) in messages" :key="index" class="message-item" :class="msg.role">
        <div class="message-content">
          <div class="message-avatar">
            <el-avatar v-if="msg.role === 'user'" :size="36" icon="el-icon-user"></el-avatar>
            <el-avatar v-else :size="36" style="background-color: #7c3aed;">AI</el-avatar>
          </div>
          <div class="message-text" v-html="formatMessage(msg.content)"></div>
        </div>
      </div>
      
      <!-- 加载中提示 -->
      <div v-if="isLoading" class="message-item assistant">
        <div class="message-content">
          <div class="message-avatar">
            <el-avatar :size="36" style="background-color: #7c3aed;">AI</el-avatar>
          </div>
          <div class="message-text loading">
            <span class="typing-indicator">
              <span></span><span></span><span></span>
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <div class="input-wrapper">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="1"
          :autosize="{ minRows: 1, maxRows: 4 }"
          placeholder="向千问提问"
          @keydown.enter.native="handleEnter"
          :disabled="isLoading"
        ></el-input>
        
        <!-- 功能按钮组 -->
        <div class="action-buttons">
          <el-button type="text" class="action-btn" title="深度思考">
            <i class="el-icon-aim"></i> 深度思考
          </el-button>
          <el-button type="text" class="action-btn" title="深度研究">
            <i class="el-icon-search"></i> 深度研究
          </el-button>
          <el-button type="text" class="action-btn" title="代码">
            <i class="el-icon-s-platform"></i> 代码
          </el-button>
          <el-button type="text" class="action-btn" title="图像">
            <i class="el-icon-picture-outline"></i> 图像
          </el-button>
          <el-button type="text" class="action-btn" title="翻译">
            <i class="el-icon-document"></i> 翻译
          </el-button>
          <el-button type="text" class="action-btn">
            <i class="el-icon-more"></i>
          </el-button>
        </div>
        
        <!-- 发送按钮 -->
        <el-button 
          class="send-btn" 
          :class="{ 'active': inputMessage.trim() }"
          circle
          @click="sendMessage"
          :disabled="isLoading || !inputMessage.trim()"
        >
          <i class="el-icon-top"></i>
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import request from '@/util/request'

export default {
  name: 'ChatBot',
  data() {
    return {
      inputMessage: '',
      messages: [],
      isLoading: false,
      conversationId: null
    }
  },
  methods: {
    handleEnter(e) {
      if (!e.shiftKey) {
        e.preventDefault()
        this.sendMessage()
      }
    },
    
    async sendMessage() {
      const message = this.inputMessage.trim()
      if (!message || this.isLoading) return
      
      // 添加用户消息到列表
      this.messages.push({
        role: 'user',
        content: message
      })
      this.inputMessage = ''
      this.isLoading = true
      
      // 滚动到底部
      this.$nextTick(() => {
        this.scrollToBottom()
      })
      
      try {
        // 使用流式接口
        await this.streamChat(message)
      } catch (error) {
        console.error('发送消息失败:', error)
        this.$message.error('发送失败，请重试')
      } finally {
        this.isLoading = false
      }
    },
    
    async streamChat(message) {
      // 创建一个空的助手消息
      const assistantMessage = {
        role: 'assistant',
        content: ''
      }
      this.messages.push(assistantMessage)
      
      try {
        // 获取 Token
        const token = window.sessionStorage.getItem('token')
        
        // 使用 fetch 进行 SSE 请求
        const response = await fetch('/llm/chat/stream/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'AUTHORIZATION': token
          },
          body: JSON.stringify({
            message: message,
            conversation_id: this.conversationId
          })
        })
        
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          
          const text = decoder.decode(value)
          const lines = text.split('\n')
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6))
                if (data.content) {
                  assistantMessage.content += data.content
                  // 强制更新视图
                  this.$forceUpdate()
                  this.scrollToBottom()
                }
                if (data.done) {
                  // 流结束
                  this.isLoading = false
                }
                if (data.error) {
                  this.$message.error(data.error)
                }
              } catch (e) {
                // 忽略解析错误
              }
            }
          }
        }
      } catch (error) {
        // 如果流式失败，回退到同步请求
        console.warn('流式请求失败，使用同步模式:', error)
        await this.syncChat(message, assistantMessage)
      }
    },
    
    async syncChat(message, assistantMessage) {
      try {
        const res = await request({
          url: '/llm/chat/',
          method: 'post',
          data: {
            message: message,
            conversation_id: this.conversationId
          }
        })
        
        if (res.code === 200) {
          assistantMessage.content = res.data.content
          if (res.data.conversation_id) {
            this.conversationId = res.data.conversation_id
          }
        }
      } catch (error) {
        this.messages.pop() // 移除空的助手消息
        throw error
      }
    },
    
    formatMessage(content) {
      // 简单的 Markdown 格式化
      if (!content) return ''
      return content
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
    },
    
    scrollToBottom() {
      const area = this.$refs.messagesArea
      if (area) {
        area.scrollTop = area.scrollHeight
      }
    }
  }
}
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background-color: #f9fafb;
}

.chat-header {
  padding: 40px 20px 20px;
  text-align: center;
}

.chat-title {
  font-size: 28px;
  font-weight: 500;
  color: #1f2937;
  margin: 0;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
}

.message-item {
  margin-bottom: 20px;
}

.message-content {
  display: flex;
  gap: 12px;
}

.message-item.user .message-content {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.message-text {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
  word-wrap: break-word;
}

.message-item.user .message-text {
  background-color: #e5e7eb;
  color: #1f2937;
}

.message-item.assistant .message-text {
  background-color: #fff;
  color: #374151;
  border: 1px solid #e5e7eb;
}

.message-text.loading {
  padding: 16px 20px;
}

/* 打字指示器动画 */
.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background-color: #9ca3af;
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-8px);
  }
}

/* 输入区域 */
.input-area {
  padding: 20px;
  background-color: #f9fafb;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  background-color: #fff;
  border-radius: 24px;
  padding: 12px 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  border: 1px solid #e5e7eb;
}

.input-wrapper >>> .el-textarea__inner {
  border: none;
  box-shadow: none;
  resize: none;
  padding: 8px 0;
  font-size: 15px;
}

.input-wrapper >>> .el-textarea__inner:focus {
  box-shadow: none;
}

.action-buttons {
  display: flex;
  gap: 4px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.action-btn {
  color: #6b7280 !important;
  font-size: 13px;
  padding: 6px 12px;
  border-radius: 16px;
  background-color: #f3f4f6;
}

.action-btn:hover {
  background-color: #e5e7eb;
}

.send-btn {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 36px;
  height: 36px;
  background-color: #e5e7eb;
  border: none;
  color: #9ca3af;
}

.send-btn.active {
  background-color: #7c3aed;
  color: #fff;
}

.send-btn:hover.active {
  background-color: #6d28d9;
}

.input-wrapper {
  position: relative;
  padding-right: 60px;
}
</style>
