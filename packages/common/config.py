from pathlib import Path

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class PathSettings(BaseModel):
    data_dir: Path = Path("data")
    artifacts_dir: Path = Path("artifacts")
    runs_dir: Path = Path("runs")


class ModelSettings(BaseModel):
    primary_reasoner: str = "qwen3.5:35b-a3b-coding-nvfp4"
    router: str = "qwen3.5:4b"


class BrokerSettings(BaseModel):
    autonomy_tier: str = "ACT-2"
    deny_network_by_default: bool = True
    cost_ceiling_tokens: int = 250_000


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SFAG_", env_nested_delimiter="__")

    project_name: str = "SignalForge Aegis"
    paths: PathSettings = PathSettings()
    models: ModelSettings = ModelSettings()
    broker: BrokerSettings = BrokerSettings()


def load_settings() -> Settings:
    return Settings()
