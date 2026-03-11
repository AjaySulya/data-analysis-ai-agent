from functools import lru_cache
from langchain_anthropic import ChatAnthropic

from src.core.settings import settings


from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

@lru_cache(maxsize=1)
def get_llm() -> ChatHuggingFace:
    llm = HuggingFaceEndpoint(
        repo_id=settings.llm_model,
        huggingfacehub_api_token=settings.huggingface_api_key,
        temperature=settings.llm_temparature,
        max_new_tokens=settings.ll_max_tokens,
    )
    return ChatHuggingFace(llm=llm)










# class LLMProvider:
#     """ 
#     Central provider for all LLM clients.
#     Responsible for creating and managing LLM instances.
#     """
    
#     def __init__(self):
#         self.model_name = settings.model_name
#         self.temparature = settings.llm_temparature
#         self.max_token = settings.ll_max_token
#         self.api_key = settings.antropics_api_key
#         ## huggingface model
#         self.huggingface_api = settings.huggingface_api_key
#         self.repo_id = settings.repo_id
        
    
#     # @lru_cache(maxsize=1)
#     # def get_llm(self) -> ChatAnthropic:
#     #     """Return cache LLM Instance"""
        
#     #     if not self.api_key:
#     #         raise ValueError("ANTHROPIC_API_KEY is not configured")
#     #     logging.info("Initialise the LLM %s ",self.model_name)
        
#     #     return ChatAnthropic(
#     #         self.model_name,
#     #         self.api_key,
#     #         self.temparature,
#     #         self.max_token,
#     #     )
    
    
#     @lru_cache(maxsize=1)
#     def get_llm(self) -> ChatHuggingFace:
#         llm = HuggingFaceEndpoint(
#             repo_id=self.repo_id,
#             huggingfacehub_api_token=settings.huggingface_api_key,
#             temperature= self.temparature,
#             max_new_tokens=self.max_token,
#         )
#         return ChatHuggingFace(llm=llm)