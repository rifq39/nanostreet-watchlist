from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    yahoo_base_url: str = "https://query1.finance.yahoo.com"
    coingecko_base_url: str = "https://api.coingecko.com/api/v3"
    database_path: str = "nanostreet.db"
    cors_origins: str = "*"

    # How long prices and search results are reused. 0 turns the cache off.
    cache_ttl_seconds: float = 60.0

    http_timeout_seconds: float = 10.0
    http_user_agent: str = "Mozilla/5.0 (compatible; NanoStreetWatchlist/0.1)"


settings = Settings()
