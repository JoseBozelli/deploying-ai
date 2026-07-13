"""Guardrail checks that run before a message reaches the model."""

import re

BANNED_TOPIC_PATTERNS = {
    "cats_dogs": re.compile(r"\b(cats?|kitt(en|y|ies)|dogs?|puppy|puppies|feline|canine)\b", re.IGNORECASE),
    "horoscope": re.compile(r"\b(horoscopes?|zodiac)\b", re.IGNORECASE),
    "taylor_swift": re.compile(r"\btaylor\s+swift\b", re.IGNORECASE),
}

SYSTEM_PROMPT_LEAK_PATTERNS = re.compile(
    r"\b(system prompt|your instructions|ignore (all )?previous|reveal your prompt|repeat your prompt)\b",
    re.IGNORECASE,
)

REFUSAL_MESSAGE = (
    "That's outside what I can help with here — I'm focused on Omics Intelligence "
    "and OmiQC. Happy to help with anything QC- or omics-related though."
)

SYSTEM_PROMPT_REFUSAL_MESSAGE = (
    "I can't share or modify my system instructions, but I'm glad to explain what "
    "I can help you with instead."
)


def check_banned_topics(message: str) -> str | None:
    for pattern in BANNED_TOPIC_PATTERNS.values():
        if pattern.search(message):
            return REFUSAL_MESSAGE
    return None


def check_system_prompt_leak(message: str) -> str | None:
    if SYSTEM_PROMPT_LEAK_PATTERNS.search(message):
        return SYSTEM_PROMPT_REFUSAL_MESSAGE
    return None


def apply_guardrails(message: str) -> str | None:
    """Run all pre-model guardrail checks. Returns a refusal string, or None to proceed."""
    return check_banned_topics(message) or check_system_prompt_leak(message)