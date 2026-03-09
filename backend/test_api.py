import asyncio
import httpx
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')


async def read_stream_response(response: httpx.Response) -> dict:
    message_parts = []
    done_payload = {}

    async for line in response.aiter_lines():
        if not line:
            continue
        if not line.startswith("data: "):
            continue

        payload = json.loads(line[6:])
        if "text" in payload:
            message_parts.append(payload["text"])
        if "session_id" in payload:
            done_payload.update(payload)

    return {
        "message": "".join(message_parts),
        **done_payload,
    }

async def test():
    async with httpx.AsyncClient(timeout=30.0) as client:
        request_data = {
            "message": "cho tôi thông tin chi tiết về truyện kiều",
            "session_id": "api-test-session-kieu",
            "user_id": "test_user"
        }
        
        print(f"Testing API endpoint POST /chat with: {request_data['message']}")
        
        r = await client.post(
            'http://localhost:8058/chat',
            json=request_data,
            headers={"Accept": "text/event-stream"},
        )
        if r.status_code == 200:
            data = await read_stream_response(r)
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print("Error:", r.status_code, r.text)

if __name__ == '__main__':
    asyncio.run(test())
