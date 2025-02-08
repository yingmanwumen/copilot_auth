from openai import OpenAI

from auth import authorize

COPILOT_ENDPOINT = "https://api.githubcopilot.com"

client = OpenAI(
    base_url=COPILOT_ENDPOINT,
    default_headers={
        "Content-Type": "application/json",
        "editor-version": "Neovim/0.10.0",
        "Copilot-Integration-Id": "vscode-chat",
    },
    api_key=authorize(),
)

stream = client.chat.completions.create(
    messages=[
        {
            "role": "user",
            "content": "Hello, this is a test message",
        }
    ],
    model="gpt-4o",
    stream=True,
)
for chunk in stream:
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="")
