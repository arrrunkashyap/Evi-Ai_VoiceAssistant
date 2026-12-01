import re


REMEMBER_PATTERNS = (
    r"^remember that (.+?) is (.+)$",
    r"^remember that (.+?) are (.+)$",
    r"^remember (.+?) as (.+)$",
    r"^remember (.+?) = (.+)$",
)

RECALL_PATTERNS = (
    r"^what do you remember about (.+)$",
    r"^what do you know about (.+)$",
    r"^do you remember (.+)$",
)

FORGET_PATTERNS = (
    r"^forget (.+)$",
    r"^forget about (.+)$",
    r"^remove from memory (.+)$",
)


def extract_learning_command(text):
    text = text.lower().strip()

    # LEARN
    for pattern in REMEMBER_PATTERNS:
        match = re.match(pattern, text, re.IGNORECASE)

        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()

            if key and value:
                return {
                    "intent": "learn",
                    "target": key,
                    "key": key,
                    "value": value,
                    "confidence": 0.98,
                }

    # RECALL
    for pattern in RECALL_PATTERNS:
        match = re.match(pattern, text, re.IGNORECASE)

        if match:
            key = match.group(1).strip()

            if key:
                return {
                    "intent": "recall",
                    "target": key,
                    "key": key,
                    "confidence": 0.98,
                }

    # FORGET
    for pattern in FORGET_PATTERNS:
        match = re.match(pattern, text, re.IGNORECASE)

        if match:
            key = match.group(1).strip()

            if key:
                return {
                    "intent": "forget",
                    "target": key,
                    "key": key,
                    "confidence": 0.98,
                }

    return None