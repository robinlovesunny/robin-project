"""
LangChain 聊天服务
基于阿里云通义千问 (Qwen) 模型，使用 OpenAI 兼容模式
支持流式输出、对话历史记忆，可扩展 RAG 和检索功能
"""
from typing import Generator, List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


class ChatService:
    """聊天服务类 - 封装 LangChain 与通义千问的交互"""
    
    # 阿里云通义千问配置
    API_KEY = "sk-2b88c624bb4748e8b058f49a9d4c33f1"
    BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    DEFAULT_MODEL = "qwen3-max"
    
    def __init__(self, model: str = None, temperature: float = 0.7):
        """
        初始化聊天服务
        
        Args:
            model: 模型名称，默认使用 qwen3-max
            temperature: 温度参数，控制回复的随机性
        """
        self.model = model or self.DEFAULT_MODEL
        self.temperature = temperature
        self._client = None
        
    @property
    def client(self) -> ChatOpenAI:
        """延迟加载聊天模型客户端"""
        if self._client is None:
            self._client = ChatOpenAI(
                model=self.model,
                api_key=self.API_KEY,
                base_url=self.BASE_URL,
                temperature=self.temperature,
                streaming=True,
            )
        return self._client
    
    def _convert_messages(self, messages: List[Dict]) -> List:
        """
        将字典格式的消息转换为 LangChain 消息对象
        
        Args:
            messages: [{"role": "user/assistant/system", "content": "..."}]
        """
        converted = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                converted.append(SystemMessage(content=content))
            elif role == "assistant":
                converted.append(AIMessage(content=content))
            else:  # user
                converted.append(HumanMessage(content=content))
        
        return converted
    
    def chat(self, messages: List[Dict], system_prompt: str = None) -> str:
        """
        同步聊天 - 获取完整回复
        
        Args:
            messages: 对话历史消息列表
            system_prompt: 系统提示词
            
        Returns:
            AI 回复的完整内容
        """
        # 构建消息列表
        all_messages = []
        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})
        all_messages.extend(messages)
        
        # 转换并调用
        langchain_messages = self._convert_messages(all_messages)
        response = self.client.invoke(langchain_messages)
        
        return response.content
    
    def chat_stream(self, messages: List[Dict], system_prompt: str = None) -> Generator[str, None, None]:
        """
        流式聊天 - 逐块返回回复内容
        
        Args:
            messages: 对话历史消息列表
            system_prompt: 系统提示词
            
        Yields:
            AI 回复的内容片段
        """
        # 构建消息列表
        all_messages = []
        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})
        all_messages.extend(messages)
        
        # 转换消息格式
        langchain_messages = self._convert_messages(all_messages)
        
        # 流式调用
        for chunk in self.client.stream(langchain_messages):
            if chunk.content:
                yield chunk.content


# 默认系统提示词
DEFAULT_SYSTEM_PROMPT = """你好，我是千问，一个由阿里云开发的AI助手。
我可以帮助你回答问题、提供信息、进行对话交流。
请随时向我提问，我会尽力为你提供帮助。"""


# 创建默认服务实例
def get_chat_service(model: str = None) -> ChatService:
    """获取聊天服务实例"""
    return ChatService(model=model)
