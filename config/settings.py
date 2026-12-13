"""
GenderLens-NLP Configuration Settings

Centralised configuration management using Pydantic Settings.
"""

from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data")
    raw_data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data" / "raw")
    processed_data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data" / "processed")
    models_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "models")
    reports_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "reports")
    logs_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "logs")
    
    discord_bot_token: Optional[str] = Field(default=None, alias="DISCORD_BOT_TOKEN")
    model_path: str = Field(default="models/transformers/best_model", alias="MODEL_PATH")
    model_version: str = Field(default="1.0.0", alias="MODEL_VERSION")
    confidence_threshold: float = Field(default=0.7, alias="CONFIDENCE_THRESHOLD")
    
    api_host: str = Field(default="127.0.0.1", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: Optional[str] = Field(default="logs/genderlens.log", alias="LOG_FILE")
    
    use_gpu: bool = Field(default=True, alias="USE_GPU")
    batch_size: int = Field(default=16, alias="BATCH_SIZE")
    max_seq_length: int = Field(default=512, alias="MAX_SEQ_LENGTH")
    
    random_seed: int = 42
    num_workers: int = 4
    test_size: float = 0.2
    val_size: float = 0.1
    cv_folds: int = 5
    
    @property
    def device(self) -> str:
        import torch
        if self.use_gpu and torch.cuda.is_available():
            return "cuda"
        return "cpu"
    
    def ensure_directories(self):
        for path in [
            self.data_dir, self.raw_data_dir, self.processed_data_dir,
            self.models_dir, self.reports_dir, self.logs_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
