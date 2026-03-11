from functools import lru_cache
from langchain_anthropic import AnthropicEmbeddings
from src.core.settings import settings


class EmbeddingProvider:
    def __init__(self):
        self.model = settings.embedding_model
        self.api_key = settings.antropics_api_key
        
    @lru_cache(maxsize=1)
    def get_embedding(self) -> AnthropicEmbeddings:
        """ Return the caches embedding instances."""
        if not self.api_key:
            raise ValueError("Anthropic embedding api key is missing. ")
        
        return AnthropicEmbeddings(
            model = self.model,
            api_key = self.api_key, 
        )
            