import math
import asyncio
from typing import List, Optional, Dict, Any, Union

from nemoguardrails.embeddings.index import EmbeddingsIndex, IndexItem
from nemoguardrails.embeddings.providers import init_embedding_model
from nemoguardrails.rails.llm.config import EmbeddingsCacheConfig

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

class SimpleEmbeddingsIndex(EmbeddingsIndex):
    def __init__(self,
        embedding_model: str = "text-embedding-3-small",
        embedding_engine: str = "openai",
        embedding_params: Optional[Dict[str, Any]] = None,
        cache_config: Optional[Union[EmbeddingsCacheConfig, Dict[str, Any]]] = None,
        **kwargs
    ):
        self._model = None
        self._items: List[IndexItem] = []
        self._embeddings: List[List[float]] = []
        self.embedding_model = embedding_model
        self.embedding_engine = embedding_engine
        self.embedding_params = embedding_params or {}
        self._embedding_size = 0
        if isinstance(cache_config, Dict):
            self._cache_config = EmbeddingsCacheConfig(**cache_config)
        else:
            self._cache_config = cache_config or EmbeddingsCacheConfig()

    @property
    def embedding_size(self):
        return self._embedding_size

    @property
    def cache_config(self):
        return self._cache_config
        
    def _init_model(self):
        self._model = init_embedding_model(
            embedding_model=self.embedding_model,
            embedding_engine=self.embedding_engine,
            embedding_params=self.embedding_params,
        )

    async def _get_embeddings(self, texts: List[str]) -> List[List[float]]:
        if self._model is None:
            self._init_model()
        return await self._model.encode_async(texts)

    async def add_item(self, item: IndexItem):
        self._items.append(item)
        emb = await self._get_embeddings([item.text])
        self._embeddings.append(emb[0])
        self._embedding_size = len(emb[0])

    async def add_items(self, items: List[IndexItem]):
        self._items.extend(items)
        if not items: return
        emb = await self._get_embeddings([item.text for item in items])
        self._embeddings.extend(emb)
        self._embedding_size = len(emb[0])

    async def build(self):
        pass

    async def search(self, text: str, max_results: int = 20, threshold: Optional[float] = None) -> List[IndexItem]:
        emb = await self._get_embeddings([text])
        target_emb = emb[0]
        
        scores = []
        for i, vec in enumerate(self._embeddings):
            sim = cosine_similarity(target_emb, vec)
            scores.append((sim, i))
            
        scores.sort(reverse=True, key=lambda x: x[0])
        
        results = []
        # Fallback default threshold if none is supplied but we still want to filter noise
        if threshold == float('inf'):
            threshold = None
        
        for sim, idx in scores[:max_results]:
            if threshold is None or sim >= threshold:
                results.append(self._items[idx])
            
        return results

def init(app):
    app.register_embedding_search_provider("simple", SimpleEmbeddingsIndex)
