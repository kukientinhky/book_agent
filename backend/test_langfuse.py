import asyncio
import json
import httpx
from config import LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_BASE_URL

async def test():
    auth = httpx.BasicAuth(LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY)
    
    # Get recent generation spans from Langfuse
    async with httpx.AsyncClient() as client:
        r = await client.get(f'{LANGFUSE_BASE_URL}/api/public/traces', auth=auth, params={'limit': 3})
        if r.status_code == 200:
            traces = r.json().get('data', [])
            for t in traces:
                print(f"Trace ID: {t['id']}, Name: {t['name']}")
                
                # get observations for this trace
                r2 = await client.get(f'{LANGFUSE_BASE_URL}/api/public/observations', auth=auth, params={'traceId': t['id']})
                if r2.status_code == 200:
                    obs = r2.json().get('data', [])
                    for o in obs:
                        # Extract tools used
                        input_data = o.get('input', {})
                        print(f"  Observation: {o['name']} (Type: {o['type']})")
                        if isinstance(input_data, dict) and 'prompt' in input_data:
                            # skip full prompt
                            pass
                        elif isinstance(input_data, list):
                            for msg in input_data:
                                if isinstance(msg, dict) and msg.get('role') == 'user':
                                    print(f"    User: {msg.get('content')}")
                        else:
                             print(f"    Input: {json.dumps(input_data)[:200]}")
                             
                        output_data = o.get('output', {})
                        if 'tool_calls' in str(output_data):
                            print(f"    Tool call detected: {json.dumps(output_data)[:300]}")
        else:
            print('Failed to get traces', r.status_code, r.text)

if __name__ == '__main__':
    asyncio.run(test())
