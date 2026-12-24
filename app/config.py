from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str = ""
    grok_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    grok_model: str = "grok-4.7"
    app_api_key: str = ""
    mcp_access_token: str = ""
    mcp_server_url: str = ""
    database_path: str = "./data/agents.db"
    knowledge_dir: str = "./knowledge"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
