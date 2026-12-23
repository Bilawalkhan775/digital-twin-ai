"""Bound the prior conversation supplied to LLM providers."""


def recent_prompt_history(messages, max_chars):
    """Select newest valid complete turns within a content character budget.

    History responses can still display the stored recent messages. This
    budget applies only to model context, excluding system/retrieved text.
    """
    if max_chars <= 0:
        raise ValueError("History character budget must be positive.")
    turns = []
    pending = None
    for message in messages:
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            continue
        role = message.get("role")
        if role == "user":
            pending = {"role": "user", "content": message["content"]}
        elif role == "assistant" and pending is not None:
            turns.append((pending, {"role": "assistant", "content": message["content"]}))
            pending = None
        else:
            pending = None

    selected = []
    remaining = max_chars
    for user, assistant in reversed(turns):
        size = len(user["content"]) + len(assistant["content"])
        if size > remaining:
            break
        selected.append((user, assistant))
        remaining -= size
    return [message for turn in reversed(selected) for message in turn]
