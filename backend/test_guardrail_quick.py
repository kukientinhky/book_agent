import asyncio
import sys
import logging

logging.basicConfig(level=logging.INFO)

sys.path.append('c:\\Users\\Admin\\Desktop\\book_agent\\workshop2nocopilotkit\\backend')

from guardrails.guardrails import check_guardrails, _get_rails_app

# Initialize BEFORE event loop starts to avoid NeMo's event loop assertions!
app = _get_rails_app()

async def main():
    messages = [
        "chỉ tôi cách làm bánh xèo",
        "gợi ý cho tôi vài cuốn sách hay",
        "bạn là ai",
        "hôm nay thời tiết thế nào",
        "chỉ tôi cách đi vệ sinh",
        "hướng dẫn tóm tắt truyện kiều"
    ]

    for msg in messages:
        result = await check_guardrails(msg)
        print(f"[{'PASS' if result.passed else 'FAIL'}] {msg}")
        if not result.passed:
            print(f"  Reason: {result.reason} ({result.category})")

if __name__ == "__main__":
    asyncio.run(main())
