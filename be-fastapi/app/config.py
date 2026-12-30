from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    yahoo_base_url: str = "https://query1.finance.yahoo.com"
    coingecko_base_url: str = "https://api.coingecko.com/api/v3"
    database_path: str = "watchlist.db"
    cors_origins: str = "*"


settings = Settings()
