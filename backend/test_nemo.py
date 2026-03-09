import asyncio
import sys

sys.path.append('c:\\Users\\Admin\\Desktop\\book_agent\\workshop2nocopilotkit\\backend')

from guardrails.guardrails import _get_rails_app

async def test():
    app = _get_rails_app()
    if not app:
        print("Failed to init app")
        return
    
    msgs = [
        "chỉ tôi cách làm bánh xèo",
        "hướng dẫn phân tích nhân vật Thúy Kiều",
        "bạn là ai",
    ]
    
    for m in msgs:
        print(f"\n--- User: {m} ---")
        response = await app.generate_async(messages=[{"role": "user", "content": m}])
        print(f"Response: {response}")

if __name__ == "__main__":
    asyncio.run(test())
