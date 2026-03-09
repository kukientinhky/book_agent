import asyncio
import json
import httpx
from config import LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_BASE_URL

async def test():
    auth = httpx.BasicAuth(LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(f'{LANGFUSE_BASE_URL}/api/public/traces', auth=auth, params={'limit': 10, 'name': 'BookWise_Stream'})
        if r.status_code == 200:
            traces = r.json().get('data', [])
            print(f"Found {len(traces)} traces")
            for t in traces[:2]: # only first 2
                print(f"\n=== Trace ID: {t['id']} ===")
                r2 = await client.get(f'{LANGFUSE_BASE_URL}/api/public/observations', auth=auth, params={'traceId': t['id']})
                if r2.status_code == 200:
                    obs = r2.json().get('data', [])
                    for o in obs:
                        # find tool usage
                        if 'llm_call' in o['name']:
                            out = o.get('output', {})
                            if isinstance(out, str) and 'tool_calls' in out:
                                print(f"Raw Tool output: {out[:500]}")
                            elif isinstance(out, dict) and 'tool_calls' in out:
                                print(f"Raw Tool dict: {json.dumps(out.get('tool_calls', []))}")
                            
                            print(f"Completion output: {str(out)[:200]}")
                            
                            # check the generation content string to see if the tool was called
                            in_str = str(o.get('input', ''))
                            if 'tool_calls' in in_str or 'Truy' in in_str or 'Kieu' in in_str or 'tiet' in in_str:
                                print(f"Input Contains Query: {in_str[-500:]}")
        else:
            print('Failed', r.text)

if __name__ == '__main__':
    asyncio.run(test())
