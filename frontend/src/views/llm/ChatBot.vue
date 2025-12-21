<template>
  <div class="chat-container">
    <!-- 顶部工具栏 -->
    <div class="chat-toolbar">
      <el-button 
        type="primary" 
        size="small" 
        icon="el-icon-plus"
        @click="startNewChat"
      >
        新对话
      </el-button>
    </div>

    <!-- 消息列表区域 -->
    <div class="messages-area" ref="messagesArea">
      <!-- 欢迎界面 -->
      <div v-if="messages.length === 0" class="welcome-section">
        <div class="ai-avatar-large">
          <div class="ai-icon">🤖</div>
        </div>
        <h1 class="welcome-title">你好，我是 Robin</h1>
        <p class="welcome-subtitle">我是你的智能助手，有什么可以帮助你的？</p>
        
        <!-- 示例问题 -->
        <div class="suggestion-cards">
          <div 
            class="suggestion-card" 
            v-for="(item, index) in suggestions" 
            :key="index"
            @click="askSuggestion(item.question)"
          >
            <i :class="item.icon"></i>
            <span>{{ item.title }}</span>
          </div>
        </div>
      </div>

      <!-- 消息列表 -->
      <div v-for="(msg, index) in messages" :key="index" class="message-item" :class="msg.role">
        <div class="message-content">
          <!-- 头像 -->
          <div class="message-avatar">
            <div v-if="msg.role === 'user'" class="avatar-user">👤</div>
            <div v-else class="avatar-ai">🤖</div>
          </div>
          
          <!-- 消息气泡 -->
          <div class="message-bubble">
            <div class="message-header">
              <span class="message-name">{{ msg.role === 'user' ? '我' : 'Robin' }}</span>
              <span class="message-time">{{ msg.time || '' }}</span>
            </div>
            
            <!-- 如果是正在生成的AI消息且内容为空，显示“正在思考” -->
            <div v-if="msg.role === 'assistant' && !msg.content && isLoading" class="message-text loading">
              <span class="typing-indicator">
                <span></span><span></span><span></span>
              </span>
              <span class="typing-text">正在思考...</span>
            </div>
            <!-- 正常显示内容 -->
            <div 
              v-else
              class="message-text" 
              v-html="msg.role === 'user' ? escapeHtml(msg.content) : formatMarkdown(msg.content)"
            ></div>
            
            <!-- 消息操作按钮 -->
            <div class="message-actions" v-if="msg.role === 'assistant' && msg.content && !isLoading">
              <el-tooltip content="复制" placement="top">
                <el-button 
                  type="text" 
                  size="mini" 
                  icon="el-icon-document-copy"
                  @click="copyMessage(msg.content)"
                ></el-button>
              </el-tooltip>
              <el-tooltip content="重新生成" placement="top" v-if="index === messages.length - 1">
                <el-button 
                  type="text" 
                  size="mini" 
                  icon="el-icon-refresh"
                  @click="regenerateMessage"
                  :disabled="isLoading"
                ></el-button>
              </el-tooltip>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 停止生成按钮 -->
    <div class="stop-btn-wrapper" v-if="isLoading">
      <el-button 
        type="danger" 
        size="small" 
        round
        icon="el-icon-video-pause"
        @click="stopGeneration"
      >
        停止生成
      </el-button>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <div class="input-wrapper">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="1"
          :autosize="{ minRows: 1, maxRows: 4 }"
          placeholder="输入消息，Enter 发送，Shift+Enter 换行"
          @keydown.enter.native="handleEnter"
          :disabled="isLoading"
          ref="inputRef"
        ></el-input>
        
        <!-- 发送按钮 -->
        <el-button 
          class="send-btn" 
          :class="{ 'active': inputMessage.trim() }"
          circle
          @click="sendMessage"
          :disabled="isLoading || !inputMessage.trim()"
        >
          <i class="el-icon-s-promotion"></i>
        </el-button>
      </div>
      <div class="input-tips">
        Robin 可能会出错，请核实重要信息
      </div>
    </div>
  </div>
</template>

<script>
import request from '@/util/request'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'

// 配置 marked
marked.setOptions({
  highlight: function(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return hljs.highlight(code, { language: lang }).value
      } catch (e) {
        console.error(e)
      }
    }
    return hljs.highlightAuto(code).value
  },
  breaks: true,
  gfm: true
})

export default {
  name: 'ChatBot',
  data() {
    return {
      inputMessage: '',
      messages: [],
      isLoading: false,
      conversationId: null,
      abortController: null,
      lastUserMessage: '',
      suggestions: [
        { icon: 'el-icon-edit', title: '帮我写一段代码', question: '帮我写一个Python快速排序的代码' },
        { icon: 'el-icon-document', title: '解释一个概念', question: '用简单的语言解释什么是人工智能' },
        { icon: 'el-icon-chat-dot-round', title: '日常对话', question: '今天天气真不错，你觉得呢？' },
        { icon: 'el-icon-s-opportunity', title: '给我一些建议', question: '如何提高工作效率？' }
      ]
    }
  },
  methods: {
    handleEnter(e) {
      if (!e.shiftKey) {
        e.preventDefault()
        this.sendMessage()
      }
    },

    // 获取当前时间
    getCurrentTime() {
      const now = new Date()
      return now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    },

    // 开始新对话
    startNewChat() {
      this.$confirm('确定要开始新对话吗？当前对话将被清空', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.messages = []
        this.conversationId = null
        this.inputMessage = ''
        this.$message.success('已开始新对话')
      }).catch(() => {})
    },

    // 点击示例问题
    askSuggestion(question) {
      this.inputMessage = question
      this.sendMessage()
    },
    
    async sendMessage() {
      const message = this.inputMessage.trim()
      if (!message || this.isLoading) return
      
      this.lastUserMessage = message
      
      // 添加用户消息到列表
      this.messages.push({
        role: 'user',
        content: message,
        time: this.getCurrentTime()
      })
      this.inputMessage = ''
      this.isLoading = true
      
      // 滚动到底部
      this.$nextTick(() => {
        this.scrollToBottom()
      })
      
      try {
        await this.streamChat(message)
      } catch (error) {
        if (error.name !== 'AbortError') {
          console.error('发送消息失败:', error)
          this.$message.error('发送失败，请重试')
        }
      } finally {
        this.isLoading = false
        this.abortController = null
      }
    },

    // 重新生成回复
    async regenerateMessage() {
      if (!this.lastUserMessage || this.isLoading) return
      
      // 移除最后一条AI回复
      if (this.messages.length > 0 && this.messages[this.messages.length - 1].role === 'assistant') {
        this.messages.pop()
      }
      
      this.isLoading = true
      
      try {
        await this.streamChat(this.lastUserMessage)
      } catch (error) {
        if (error.name !== 'AbortError') {
          console.error('重新生成失败:', error)
          this.$message.error('重新生成失败，请重试')
        }
      } finally {
        this.isLoading = false
        this.abortController = null
      }
    },

    // 停止生成
    stopGeneration() {
      if (this.abortController) {
        this.abortController.abort()
        this.isLoading = false
        this.$message.info('已停止生成')
      }
    },
    
    async streamChat(message) {
      // 创建 AbortController
      this.abortController = new AbortController()
      
      // 创建一个空的助手消息
      const assistantMessage = {
        role: 'assistant',
        content: '',
        time: this.getCurrentTime()
      }
      this.messages.push(assistantMessage)
      
      // 获取消息索引用于响应式更新
      const messageIndex = this.messages.length - 1
      
      try {
        const token = window.sessionStorage.getItem('token')
        console.log('发送聊天请求, token:', token ? '已获取' : '无')
        
        const response = await fetch('/llm/chat/stream/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'AUTHORIZATION': token || ''
          },
          body: JSON.stringify({
            message: message,
            conversation_id: this.conversationId
          }),
          signal: this.abortController.signal
        })
        
        console.log('响应状态:', response.status, response.ok)
        
        if (!response.ok) {
                  const errorText = await response.text()
                  console.error('请求失败:', errorText)
                  throw new Error(`请求失败: ${response.status}`)
                }
                
                const reader = response.body.getReader()
        const decoder = new TextDecoder()
        
        let buffer = ''
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          
          const text = decoder.decode(value, { stream: true })
          buffer += text
          console.log('收到数据块:', text)
          
          // 按行分割并处理完整的行
          const lines = buffer.split('\n')
          buffer = lines.pop() || '' // 保留不完整的最后一行
          
          for (const line of lines) {
            const trimmedLine = line.trim()
            if (trimmedLine.startsWith('data: ')) {
              try {
                const jsonStr = trimmedLine.slice(6)
                console.log('解析JSON:', jsonStr)
                const data = JSON.parse(jsonStr)
                if (data.content) {
                  // 直接修改数组元素属性（Vue 3 响应式）
                  this.messages[messageIndex].content += data.content
                  console.log('更新消息内容:', this.messages[messageIndex].content)
                  this.scrollToBottom()
                }
                if (data.conversation_id) {
                  this.conversationId = data.conversation_id
                }
                if (data.done) {
                  this.isLoading = false
                }
                if (data.error) {
                  this.$message.error(data.error)
                }
              } catch (e) {
                console.warn('JSON解析失败:', e.message, '原始数据:', trimmedLine)
              }
            }
          }
        }
      } catch (error) {
        if (error.name === 'AbortError') {
          throw error
        }
        // 回退到同步请求
        console.warn('流式请求失败，使用同步模式:', error)
        await this.syncChat(message, messageIndex)
      }
    },
    
    async syncChat(message, messageIndex) {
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
          this.messages[messageIndex].content = res.data.content
          if (res.data.conversation_id) {
            this.conversationId = res.data.conversation_id
          }
        }
      } catch (error) {
        this.messages.splice(messageIndex, 1)
        throw error
      }
    },

    // 格式化 Markdown
    formatMarkdown(content) {
      if (!content) return ''
      try {
        let html = marked.parse(content)
        // 为代码块添加复制按钮
        html = html.replace(
          /<pre><code([^>]*)>/g, 
          '<pre class="code-block"><button class="copy-code-btn" onclick="window.copyCodeBlock(this)">复制</button><code$1>'
        )
        return html
      } catch (e) {
        return this.escapeHtml(content)
      }
    },

    // HTML 转义
    escapeHtml(text) {
      if (!text) return ''
      return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;')
        .replace(/\n/g, '<br>')
    },

    // 复制消息
    copyMessage(content) {
      navigator.clipboard.writeText(content).then(() => {
        this.$message.success('已复制到剪贴板')
      }).catch(() => {
        this.$message.error('复制失败')
      })
    },
    
    scrollToBottom() {
      this.$nextTick(() => {
        const area = this.$refs.messagesArea
        if (area) {
          area.scrollTop = area.scrollHeight
        }
      })
    }
  },
  mounted() {
    // 全局复制代码块函数
    window.copyCodeBlock = (btn) => {
      const code = btn.nextElementSibling.textContent
      navigator.clipboard.writeText(code).then(() => {
        btn.textContent = '已复制'
        setTimeout(() => {
          btn.textContent = '复制'
        }, 2000)
      })
    }
  },
  beforeDestroy() {
    delete window.copyCodeBlock
  }
}
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
}

/* 工具栏 */
.chat-toolbar {
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.chat-toolbar .el-button {
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: #fff;
}

.chat-toolbar .el-button:hover {
  background: rgba(255, 255, 255, 0.3);
}

/* 消息区域 */
.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 20px 20px 0 0;
  margin-top: 10px;
}

/* 欢迎界面 */
.welcome-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.ai-avatar-large {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 4px;
  margin-bottom: 24px;
  box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
}

.ai-avatar-large .ai-icon {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 60px;
}

.welcome-title {
  font-size: 28px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.welcome-subtitle {
  font-size: 16px;
  color: #6b7280;
  margin: 0 0 40px 0;
}

/* 示例问题卡片 */
.suggestion-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  max-width: 500px;
  width: 100%;
}

.suggestion-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 18px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.suggestion-card:hover {
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
  transform: translateY(-2px);
}

.suggestion-card i {
  font-size: 20px;
  color: #667eea;
}

.suggestion-card span {
  font-size: 14px;
  color: #374151;
}

/* 消息项 */
.message-item {
  margin-bottom: 20px;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.message-content {
  display: flex;
  gap: 12px;
}

.message-item.user .message-content {
  flex-direction: row-reverse;
}

/* 头像 */
.message-avatar {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
}

.message-avatar img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.avatar-user, .avatar-ai {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.avatar-user {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.avatar-ai {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

/* 消息气泡 */
.message-bubble {
  max-width: 75%;
  position: relative;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.message-name {
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
}

.message-time {
  font-size: 12px;
  color: #9ca3af;
}

.message-text {
  padding: 14px 18px;
  border-radius: 16px;
  line-height: 1.6;
  word-wrap: break-word;
  font-size: 15px;
}

.message-item.user .message-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message-item.assistant .message-text {
  background: #fff;
  color: #374151;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

/* 消息操作按钮 */
.message-actions {
  display: flex;
  gap: 4px;
  margin-top: 6px;
  opacity: 0;
  transition: opacity 0.2s;
}

.message-bubble:hover .message-actions {
  opacity: 1;
}

.message-actions .el-button {
  color: #9ca3af;
  padding: 4px 8px;
}

.message-actions .el-button:hover {
  color: #667eea;
}

/* 加载动画 */
.message-text.loading {
  display: flex;
  align-items: center;
  gap: 12px;
}

.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

.typing-text {
  color: #9ca3af;
  font-size: 14px;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-8px);
  }
}

/* 停止生成按钮 */
.stop-btn-wrapper {
  display: flex;
  justify-content: center;
  padding: 10px;
  background: #f5f7fa;
}

/* 输入区域 */
.input-area {
  padding: 16px 20px 20px;
  background: #f5f7fa;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  background: #fff;
  border-radius: 24px;
  padding: 12px 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 2px solid transparent;
  position: relative;
  padding-right: 60px;
  transition: border-color 0.3s;
}

.input-wrapper:focus-within {
  border-color: #667eea;
}

.input-wrapper >>> .el-textarea__inner {
  border: none;
  box-shadow: none;
  resize: none;
  padding: 8px 0;
  font-size: 15px;
  background: transparent;
}

.input-wrapper >>> .el-textarea__inner:focus {
  box-shadow: none;
}

.send-btn {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 40px;
  height: 40px;
  background: #e5e7eb;
  border: none;
  color: #9ca3af;
  transition: all 0.3s ease;
}

.send-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.send-btn:hover.active {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
}

.send-btn i {
  font-size: 18px;
}

.input-tips {
  text-align: center;
  font-size: 12px;
  color: #9ca3af;
  margin-top: 10px;
}

/* 代码块样式 */
.message-text >>> pre.code-block {
  position: relative;
  background: #1e1e1e;
  border-radius: 8px;
  padding: 16px;
  margin: 12px 0;
  overflow-x: auto;
}

.message-text >>> pre.code-block code {
  color: #d4d4d4;
  font-family: 'Fira Code', Consolas, Monaco, monospace;
  font-size: 14px;
  line-height: 1.5;
}

.message-text >>> .copy-code-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 10px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 4px;
  color: #9ca3af;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.message-text >>> .copy-code-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

/* 内联代码 */
.message-text >>> code:not(pre code) {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Fira Code', Consolas, Monaco, monospace;
  font-size: 13px;
  color: #e11d48;
}

/* 滚动条美化 */
.messages-area::-webkit-scrollbar {
  width: 6px;
}

.messages-area::-webkit-scrollbar-track {
  background: transparent;
}

.messages-area::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.messages-area::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>
