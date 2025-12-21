import json
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

# 延迟导入，避免启动时报错
try:
    from .services.chat_service import ChatService, DEFAULT_SYSTEM_PROMPT
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    DEFAULT_SYSTEM_PROMPT = "你好，我是千问"
    
from .models import Conversation, Message


@csrf_exempt
@require_http_methods(["POST"])
def chat(request):
    """
    同步聊天接口
    
    Request Body:
    {
        "message": "用户消息",
        "conversation_id": 1,  // 可选，对话ID
        "system_prompt": "..."  // 可选，系统提示词
    }
    """
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
        conversation_id = data.get("conversation_id")
        system_prompt = data.get("system_prompt", DEFAULT_SYSTEM_PROMPT)
        
        if not user_message:
            return JsonResponse({"code": 400, "message": "消息不能为空"}, status=400)
        
        # 获取或创建对话
        conversation = None
        messages_history = []
        
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id)
                # 加载历史消息
                for msg in conversation.messages.all():
                    messages_history.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            except Conversation.DoesNotExist:
                pass
        
        # 添加当前用户消息
        messages_history.append({"role": "user", "content": user_message})
        
        # 检查 LangChain 是否可用
        if not LANGCHAIN_AVAILABLE:
            return JsonResponse({
                "code": 503,
                "message": "LangChain 未安装，请运行: pip install langchain langchain-openai"
            }, status=503)
        
        # 调用聊天服务
        chat_service = ChatService()
        response_content = chat_service.chat(messages_history, system_prompt)
        
        # 保存消息到数据库（如果有对话）
        if conversation:
            Message.objects.create(conversation=conversation, role="user", content=user_message)
            Message.objects.create(conversation=conversation, role="assistant", content=response_content)
        
        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": {
                "content": response_content,
                "conversation_id": conversation.id if conversation else None
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({"code": 400, "message": "无效的 JSON 数据"}, status=400)
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def chat_stream(request):
    """
    流式聊天接口 - 使用 Server-Sent Events (SSE)
    
    Request Body:
    {
        "message": "用户消息",
        "conversation_id": 1,  // 可选
        "system_prompt": "..."  // 可选
    }
    """
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
        conversation_id = data.get("conversation_id")
        system_prompt = data.get("system_prompt", DEFAULT_SYSTEM_PROMPT)
        
        if not user_message:
            return JsonResponse({"code": 400, "message": "消息不能为空"}, status=400)
        
        # 获取历史消息
        messages_history = []
        conversation = None
        
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id)
                for msg in conversation.messages.all():
                    messages_history.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            except Conversation.DoesNotExist:
                pass
        
        # 添加当前用户消息
        messages_history.append({"role": "user", "content": user_message})
        
        # 保存用户消息
        if conversation:
            Message.objects.create(conversation=conversation, role="user", content=user_message)
        
        def event_stream():
            """生成 SSE 事件流"""
            chat_service = ChatService()
            full_response = ""
            
            try:
                for chunk in chat_service.chat_stream(messages_history, system_prompt):
                    full_response += chunk
                    # SSE 格式
                    yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
                
                # 发送完成信号
                yield f"data: {json.dumps({'done': True, 'full_content': full_response}, ensure_ascii=False)}\n\n"
                
                # 保存助手回复
                if conversation:
                    Message.objects.create(
                        conversation=conversation, 
                        role="assistant", 
                        content=full_response
                    )
                    
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
        
        response = StreamingHttpResponse(
            event_stream(),
            content_type='text/event-stream'
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response
        
    except json.JSONDecodeError:
        return JsonResponse({"code": 400, "message": "无效的 JSON 数据"}, status=400)
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_conversation(request):
    """创建新对话"""
    try:
        data = json.loads(request.body)
        title = data.get("title", "新对话")
        
        # 获取当前用户（如果已登录）
        user = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
        
        conversation = Conversation.objects.create(
            user=user,
            title=title
        )
        
        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": {
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at.isoformat()
            }
        })
        
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def list_conversations(request):
    """获取对话列表"""
    try:
        conversations = Conversation.objects.filter(is_active=True)[:20]
        
        data = [{
            "id": conv.id,
            "title": conv.title,
            "created_at": conv.created_at.isoformat(),
            "updated_at": conv.updated_at.isoformat()
        } for conv in conversations]
        
        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": data
        })
        
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_conversation(request, conversation_id):
    """获取单个对话及其消息"""
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        messages = [{
            "id": msg.id,
            "role": msg.role,
            "content": msg.content,
            "created_at": msg.created_at.isoformat()
        } for msg in conversation.messages.all()]
        
        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": {
                "id": conversation.id,
                "title": conversation.title,
                "messages": messages
            }
        })
        
    except Conversation.DoesNotExist:
        return JsonResponse({"code": 404, "message": "对话不存在"}, status=404)
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_conversation(request, conversation_id):
    """删除对话"""
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        conversation.is_active = False
        conversation.save()
        
        return JsonResponse({
            "code": 200,
            "message": "删除成功"
        })
        
    except Conversation.DoesNotExist:
        return JsonResponse({"code": 404, "message": "对话不存在"}, status=404)
    except Exception as e:
        return JsonResponse({"code": 500, "message": f"服务器错误: {str(e)}"}, status=500)
