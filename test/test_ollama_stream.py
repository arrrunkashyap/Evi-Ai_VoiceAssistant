import json
import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "llama3.2",
    "messages": [
        {
            "role": "user",
            "content": "Reply with only: Hello Boss"
        }
    ],
    "stream": True
}

response = requests.post(
    url,
    json=payload,
    stream=True,
    timeout=120
)

print("HTTP:", response.status_code)

response.raise_for_status()

for line in response.iter_lines():
    if not line:
        continue

    data = json.loads(line.decode("utf-8"))

    print("RAW:", data)

    if "message" in data:
        content = data["message"].get("content", "")

        if content:
            print("CONTENT:", content, end="", flush=True)

    if data.get("done", False):
        print("\nDONE")
        break