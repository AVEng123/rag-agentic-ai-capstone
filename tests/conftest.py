"""Shared test configuration."""

import os


os.environ["USE_FAKE_LLM"] = "true"
os.environ["MAX_RETRIES"] = "3"
os.environ["RETRY_BASE_SECONDS"] = "0"
