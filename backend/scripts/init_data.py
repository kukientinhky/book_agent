"""
Script to initialize the database and vector store with sample Vietnamese book data.
Run this before starting the application for the first time.
"""
import sys
import os
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import config first to apply sqlite3 patch before chromadb loads
import config  # noqa: F401

from observability.metrics import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def init_sample_data():
    """Initialize the database and vector store with sample book data."""
    from agent.db_utils import init_database_sync
    from ingestion.ingest import ingest_books_data
    from data.sample_data import SAMPLE_BOOKS, SAMPLE_AUTHORS
    from agent.db_utils import insert_author_sync
    from agent.vector_store import add_author_to_vector_store, get_collection_stats

    logger.info("=" * 60)
    logger.info("Initializing Book Education Information Agent")
    logger.info("=" * 60)

    # 1. Initialize database
    logger.info("Step 1: Initializing database...")
    init_database_sync()
    logger.info("✅ Database initialized")

    # 2. Load sample books
    logger.info(f"Step 2: Loading {len(SAMPLE_BOOKS)} sample Vietnamese books...")
    result = ingest_books_data(SAMPLE_BOOKS)
    logger.info(
        f"✅ Books loaded: {result['books_added']} added, "
        f"{result['chunks_created']} chunks created"
    )
    if result['errors']:
        for err in result['errors']:
            logger.warning(f"  ⚠️ {err}")

    # 3. Load author data into vector store
    logger.info(f"Step 3: Indexing {len(SAMPLE_AUTHORS)} author profiles...")
    for i, author in enumerate(SAMPLE_AUTHORS):
        try:
            author_id = insert_author_sync(author)
            add_author_to_vector_store(author, author_id or i + 1)
        except Exception as e:
            logger.warning(f"  ⚠️ Error indexing author {author['name']}: {e}")
    logger.info("✅ Authors indexed")

    # 4. Verify
    stats = get_collection_stats()
    logger.info(f"\n{'=' * 60}")
    logger.info("📊 Initialization Summary:")
    logger.info(f"  Books in database: {result['books_added']}")
    logger.info(f"  Vector store chunks: {stats.get('total_chunks', 'unknown')}")
    logger.info(f"  Authors indexed: {len(SAMPLE_AUTHORS)}")
    logger.info(f"{'=' * 60}")
    logger.info("🚀 Ready to start the agent!")


if __name__ == "__main__":
    init_sample_data()
