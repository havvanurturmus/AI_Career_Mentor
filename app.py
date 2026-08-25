from config import client

response = client.chat.completions.create(
    model="Phi-4-mini-instruct-cuda-gpu",
    messages=[
        {
            "role": "user",
            "content": "Merhaba! Kendini tanıtır mısın?"
        }
    ],
    max_tokens=50,
    temperature=0.2
)

print(response.choices[0].message.content)