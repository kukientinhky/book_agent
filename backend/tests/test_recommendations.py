"""
Test script for the book recommendation feature.
Demonstrates various recommendation scenarios.
"""
import asyncio
import json
import sys
sys.path.insert(0, '/app')
from mcp_tools.tools import recommend_books_tool, RecommendBooksInput


async def test_recommendations():
    """Test various book recommendation scenarios."""
    
    print("=" * 80)
    print("BOOK RECOMMENDATION SYSTEM - TEST SCENARIOS")
    print("=" * 80)
    print()
    
    # Test 1: Adventure and historical
    print("📚 Test 1: Adventure and Historical Fiction")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I love adventure stories with historical settings and strong characters",
        limit=3
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')}")
        print(f"   Author: {metadata.get('author', 'Unknown')}")
        print(f"   Genre: {metadata.get('genre', 'Unknown')}")
        print(f"   Score: {book.get('score', 0):.3f}")
        print(f"   Reason: {book.get('recommendation_reason', 'N/A')}")
        if metadata.get('description'):
            desc = metadata['description'][:100] + "..." if len(metadata.get('description', '')) > 100 else metadata.get('description', '')
            print(f"   Description: {desc}")
        print()
    
    # Test 2: Romance genre
    print("\n💕 Test 2: Romance Genre")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I enjoy emotional and romantic stories about love and relationships",
        genre="Romance",
        limit=3
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')}")
        print(f"   Author: {metadata.get('author', 'Unknown')}")
        print(f"   Rating: {metadata.get('rating', 'N/A')}/5")
        if metadata.get('published_year'):
            print(f"   Published: {metadata.get('published_year')}")
        print()
    
    # Test 3: Children's books
    print("\n👶 Test 3: Children's Books")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I'm looking for educational and fun books for children",
        genre="Children",
        limit=3
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')}")
        print(f"   Author: {metadata.get('author', 'Unknown')}")
        print(f"   Pages: {metadata.get('pages', 'N/A')}")
        print(f"   Rating: {metadata.get('rating', 'N/A')}/5")
        print()
    
    # Test 4: Realistic fiction
    print("\n🌍 Test 4: Realistic Fiction")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I prefer realistic fiction about everyday life and social issues",
        limit=4
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')} by {metadata.get('author', 'Unknown')}")
        print(f"   Genre: {metadata.get('genre', 'Unknown')}")
        if metadata.get('price'):
            print(f"   Price: {metadata.get('price'):,} VND")
        print()
    
    # Test 5: War and conflict
    print("\n⚔️ Test 5: War and Conflict Stories")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I'm interested in war stories, military history, and stories about survival",
        limit=3
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')}")
        print(f"   Author: {metadata.get('author', 'Unknown')}")
        print(f"   Genre: {metadata.get('genre', 'Unknown')}")
        score = book.get('score', 0)
        print(f"   Relevance Score: {score:.3f} ({get_score_label(score)})")
        print()
    
    # Test 6: Vietnamese culture
    print("\n🇻🇳 Test 6: Vietnamese Culture & Traditions")
    print("-" * 80)
    result = await recommend_books_tool(RecommendBooksInput(
        preferences="I want to learn about Vietnamese culture, traditions, and rural life",
        limit=4
    ))
    
    for i, book in enumerate(result, 1):
        metadata = book.get('metadata', {})
        print(f"{i}. {metadata.get('title', 'Unknown')}")
        print(f"   Author: {metadata.get('author', 'Unknown')}")
        if metadata.get('tags'):
            print(f"   Tags: {metadata.get('tags')}")
        print()
    
    print("=" * 80)
    print("✅ All recommendation tests completed!")
    print("=" * 80)


def get_score_label(score: float) -> str:
    """Get a human-readable label for relevance score."""
    if score >= 0.7:
        return "Excellent match"
    elif score >= 0.5:
        return "Good match"
    elif score >= 0.3:
        return "Moderate match"
    else:
        return "Fair match"


if __name__ == "__main__":
    asyncio.run(test_recommendations())
