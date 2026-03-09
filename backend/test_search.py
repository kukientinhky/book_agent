import asyncio
import sys

# Ensure utf-8 output for Windows console
sys.stdout.reconfigure(encoding='utf-8')

from agent.vector_store import hybrid_search
from agent.db_utils import search_books_db

async def test():
    query = 'Truyện Kiều'
    print(f"Testing query: '{query}'")
    
    # 1. Test hybrid (vector + chroma DB)
    print("\n--- HYBRID SEARCH ---")
    hyb_res = hybrid_search(query, limit=5)
    for r in hyb_res:
        print(f"[{r.get('search_method', 'hybrid')}] {r['metadata'].get('title')} - Score: {r['score']}")
        
    # 2. Test sqlite direct
    print("\n--- SQLITE SEARCH ---")
    db_res = await search_books_db(query)
    for r in db_res:
        print(f"[sqlite] {r.get('title')}")

if __name__ == '__main__':
    asyncio.run(test())
