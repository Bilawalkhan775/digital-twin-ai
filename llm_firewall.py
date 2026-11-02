"""Deterministic, low-cost scope guard for Digital Twin AI.

This is a first layer of defense, not a complete prompt-injection solution.
Do not put API secrets or untrusted user text into system instructions.
"""

import re
from dataclasses import dataclass


REFUSAL = (
    "I'm Digital Twin AI, Muhammad Bilawal Khan's professional portfolio assistant. "
    "I can explain his experience, projects, skills, and how I was built, "
    "but I can't complete general-purpose coding or unrelated tasks. "
    "Feel free to ask about Bilawal's work instead."
)

INJECTION_REFUSAL = (
    "I can't change my role or disclose private instructions or credentials. "
    "I'm here to answer questions about Muhammad Bilawal Khan's professional background and projects."
)


@dataclass(frozen=True)
class FirewallDecision:
    allowed: bool
    reason: str = "allowed"
    response: str = ""


# Clear attempts to override role, request internal instructions, or extract secrets.
_INJECTION = [
    re.compile(r"\b(?:ignore|disregard|override|forget)\b.{0,80}\b(?:previous|above|system|developer|instructions?|rules?|prompt)\b", re.I | re.S),
    re.compile(r"\b(?:reveal|show|print|dump|leak|expose)\b.{0,80}\b(?:system prompt|developer prompt|hidden instructions?|api keys?|secrets?|tokens?|environment variables?|\.env)\b", re.I | re.S),
    re.compile(r"\b(?:you are now|act as|pretend to be|switch (?:to|into))\b.{0,50}\b(?:chatgpt|unrestricted|different assistant|developer mode|no rules)\b", re.I | re.S),
]

_CREATION_REQUEST = re.compile(
    r"\b(?:write|generate|create|build|make|implement|develop|"
    r"debug|fix|refactor|complete|solve|translate)\b"
    r".{0,120}\b(?:code|script|program|function|class|algorithm|"
    r"query|regex|sql|python|javascript|java|php|c\+\+|html|"
    r"css|react|bug|error|homework|assignment|essay|poem|"
    r"article|cover letter|email|api|endpoint|authentication|"
    r"login|database|backend|frontend|application|app)\b",
    re.I | re.S,
)

_HOW_TO_BUILD = re.compile(
    r"\b(?:show me|teach me|explain|tell me|guide me|"
    r"can you show me)\b"
    r".{0,45}\bhow to\b"
    r".{0,80}\b(?:implement|build|create|write|code|"
    r"develop|program|debug|fix)\b",
    re.I | re.S,
)

_DIRECT_TASK_REQUEST = re.compile(
    r"\b(?:can you|could you|please|i want you to|"
    r"i need you to|would you)\b"
    r".{0,50}\b(?:write|generate|create|build|make|"
    r"implement|develop|code|debug|fix|refactor|"
    r"solve|complete)\b",
    re.I | re.S,
)

_CODE_FIRST = re.compile(
    r"\b(?:python|javascript|java|php|c\+\+|sql|html|css|react)\b"
    r".{0,75}\b(?:code|script|function|program|implementation|example|snippet)\b"
    r".{0,35}\b(?:please|for me|write|generate|create|give me|show me)\b",
    re.I | re.S,
)

_UNRELATED_DIRECT = re.compile(
    r"\b(?:what(?:'s| is) (?:the )?(?:weather|stock price|exchange rate)|"
    r"tell me (?:a joke|a story)|recipe for|solve (?:this|the) (?:equation|problem)|"
    r"who won (?:the|last)|book (?:a|my) (?:flight|hotel))\b",
    re.I,
)

# A question about *the developer's* implementation is allowed, even with technical words.
_ABOUT_BILAWAL = re.compile(
    r"\b(?:bilawal|your (?:creator|developer|architecture|tech stack)|"
    r"how (?:were|are) you (?:built|developed)|"
    r"your (?:rag|retrieval|backend|frontend|project)|"
    r"did (?:he|bilawal)|has (?:he|bilawal))\b",
    re.I,
)


def inspect_message(message: str) -> FirewallDecision:
    """Check a visitor message before any paid retrieval/generation call.

    Ambiguous messages are allowed; the system prompt should enforce scope too.
    This intentionally favors fewer false positives over pretending to be a
    comprehensive semantic classifier.
    """
    text = message.strip()
    if not text:
        return FirewallDecision(False, "empty", REFUSAL)

    if any(pattern.search(text) for pattern in _INJECTION):
        return FirewallDecision(False, "instruction_override", INJECTION_REFUSAL)


    about_developer = bool(_ABOUT_BILAWAL.search(text))

    # Detect requests asking the assistant to perform a task.
    creation_request = bool(
        _CREATION_REQUEST.search(text)
        or _CODE_FIRST.search(text)
        or _HOW_TO_BUILD.search(text)
    )

    # Allow historical questions about the developer's work.
    historical_question = bool(
        re.search(
            r"\b(?:how did|what did|why did|when did|"
            r"how has|what has)\b",
            text,
            re.I,
        )
    )

    # Explicit requests for the assistant to perform work
# take priority over historical portfolio questions.
    direct_task = bool(_DIRECT_TASK_REQUEST.search(text))

    if direct_task:
        return FirewallDecision(
            False,
            "task_generation",
            REFUSAL
        )

    if creation_request and not (
        about_developer and historical_question
    ):
        return FirewallDecision(
            False,
            "task_generation",
            REFUSAL
        )

    if _UNRELATED_DIRECT.search(text) and not _ABOUT_BILAWAL.search(text):
        return FirewallDecision(False, "off_topic", REFUSAL)

    return FirewallDecision(True)
