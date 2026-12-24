from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str = ""
    grok_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    grok_model: str = "grok-4"
    app_api_key: str = "change-this-before-exposing"
    database_path: str = "./data/agents.db"
    knowledge_dir: str = "./knowledge"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
