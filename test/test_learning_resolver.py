import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.automation.resolver import resolve_command


tests = [
    "remember that my favorite browser is Chrome",
    "remember my project as EVI",
    "what do you remember about my favorite browser",
    "do you remember my project",
    "forget my favorite browser",
]


for text in tests:
    result = resolve_command(text)

    print(f"\nInput: {text}")
    print(f"Result: {result}")