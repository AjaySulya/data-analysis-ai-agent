from pydantic_settings import BaseSettings , SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file= ".env",
        env_file_encoding= "utf-8",
        case_sensitive= False
    )
    
    # Antropic 
    antropics_api_key : str = ""
    llm_model : str = "Qwen/Qwen2.5-Coder-7B-Instruct"
    embedding_model : str = ""
    llm_temparature : float = 0.0
    ll_max_tokens: int = 4096
    
    
    # huggingface 

    repo_id : str = "Qwen/Qwen2.5-Coder-7B-Instruct"
    huggingface_api_key : str = ""
    # app 
    app_name:str = "data-agent"
    debug : bool = False
    log_level : str = "INFO"
    
    # data
    data_dir : str = "data"
    max_file_size_mb:int = 100
    

settings = Settings()