from pathlib import Path

from psycopg.conninfo import make_conninfo
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "hypedb"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    backend_host: str = "localhost"
    backend_port: int = 8000
    frontend_url: str = "http://localhost:5173"

    @property
    def conninfo(self) -> str:
        return make_conninfo(
            user=self.postgres_user,
            password=self.postgres_password,
            dbname=self.postgres_db,
            host=self.postgres_host,
            port=self.postgres_port,
        )

settings = Settings()
