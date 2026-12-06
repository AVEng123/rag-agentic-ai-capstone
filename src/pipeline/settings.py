"""Environment-backed capstone settings."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def _read_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings loaded without creating network clients."""

    use_fake_llm: bool
    openai_model: str
    max_retries: int
    retry_base_seconds: float
    batch_size: int

    @classmethod
    def from_environment(cls) -> "Settings":
        retries = int(os.getenv("MAX_RETRIES", "3"))
        batch_size = int(os.getenv("BATCH_SIZE", "5"))
        retry_base = float(os.getenv("RETRY_BASE_SECONDS", "0.25"))

        if retries < 1:
            raise ValueError("MAX_RETRIES must be at least 1")
        if batch_size < 1:
            raise ValueError("BATCH_SIZE must be at least 1")
        if retry_base < 0:
            raise ValueError("RETRY_BASE_SECONDS cannot be negative")

        return cls(
            use_fake_llm=_read_bool("USE_FAKE_LLM", True),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            max_retries=retries,
            retry_base_seconds=retry_base,
            batch_size=batch_size,
        )
