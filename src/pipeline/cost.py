"""Token-based USD estimates; rates must be checked against current pricing."""
RATES = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o": {"in": 2.50, "out": 10.00},
}

def cost_from_usage(model: str, usage) -> float:
    if usage is None:
        raise ValueError("Token usage unavailable; cannot calculate real cost")
    if model not in RATES:
        raise ValueError(f"No verified pricing configured for {model}")
    rate = RATES[model]
    return round((usage.prompt_tokens * rate["in"] + usage.completion_tokens * rate["out"]) / 1_000_000, 8)
