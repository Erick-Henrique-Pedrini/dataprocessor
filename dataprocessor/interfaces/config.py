import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    log_level: str = "INFO"


def obter_settings() -> Settings:
    return Settings(
        data_dir=Path(os.environ.get("DATAPROCESSOR_DATA_DIR", "data")),
        log_level=os.environ.get("DATAPROCESSOR_LOG_LEVEL", "INFO"),
    )
