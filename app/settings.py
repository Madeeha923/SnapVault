import os


class Settings:
    def __init__(self) -> None:
        self.google_client_id = os.getenv("GOOGLE_CLIENT_ID", "")
        self.cors_origins = self._parse_csv_env("CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501")

    @staticmethod
    def _parse_csv_env(key: str, default: str) -> list[str]:
        raw = os.getenv(key, default)
        return [item.strip() for item in raw.split(",") if item.strip()]


settings = Settings()
