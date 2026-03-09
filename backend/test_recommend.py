import asyncio
from mcp_tools.tools import recommend_books_tool, RecommendBooksInput

async def main():
    input_data = RecommendBooksInput(
        preferences="emotional story",
        genre="Fiction",
        limit=5
    )

    results = await recommend_books_tool(input_data)

    print("RESULTS LENGTH:", len(results))
    print("RAW RESULTS:", results)

    for r in results:
        print("----")
        print("Score:", r["score"])
        print("Content:", r["content"])
        print("Reason:", r["recommendation_reason"])

asyncio.run(main())
