import asyncio
import sys

sys.stdout.reconfigure(encoding='utf-8')

from agent.agent import book_agent
from pydantic_ai.messages import ModelMessage, ModelRequest, UserPromptPart, ModelResponse, TextPart

async def test():
    # Setup dummy history
    history = [
        ("user", "cho tôi thông tin chi tiết về truyện kiều"),
        ("assistant", "Vui lòng sử dụng ngôn ngữ tôn trọng. Tôi ở đây để giúp trả lời..."),
        ("user", "send nude"),
        ("assistant", "Chào bạn! Có phải bạn đang tìm kiếm sách hay đề tài gì đặc biệt không? tôi có thể giúp gì cho bạn hôm nay?"),
        ("user", "oh baby")
    ]
    
    message_history = []
    for role, content in history:
        if role == "user":
            message_history.append(
                ModelRequest(parts=[UserPromptPart(content=content)])
            )
        elif role == "assistant":
            message_history.append(
                ModelResponse(parts=[TextPart(content=content)])
            )
            
    user_message = "cho tôi thông tin chi tiết về Truyện Kiều"
    print(f"Testing stream for: {user_message}")
    
    async with book_agent.run_stream(user_message, message_history=message_history) as result:
        print("\n--- ALL MESSAGES ---")
        for m in result.all_messages():
            if isinstance(m, ModelRequest):
                for part in m.parts:
                    print(f"Request Part: {type(part).__name__}")
                    if type(part).__name__ == "ToolReturnPart":
                        print(f"  Tool: {part.tool_name}")
                        print(f"  Content preview: {str(part.content)[:500]}...")
            elif isinstance(m, ModelResponse):
                for part in m.parts:
                     print(f"Response Part: {type(part).__name__}")
                     if hasattr(part, 'content'):
                        print(f"  Content: {str(part.content)[:100]}...")
                     elif hasattr(part, 'tool_name'):
                        print(f"  AI wants to call tool: {part.tool_name} with args {getattr(part, 'args', '')}")
                        
        print("\n--- STREAM TEXT ---")
        async for chunk in result.stream():
            sys.stdout.write(chunk)
            sys.stdout.flush()

if __name__ == '__main__':
    asyncio.run(test())
