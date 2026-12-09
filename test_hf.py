import os
import requests
from dotenv import load_dotenv

load_dotenv()

prompt = "You are a kind and empathetic chatbot. User: hi i am sad"

response = requests.post(
   "https://api-inference.huggingface.co/models/google/gemma-2b-it",
    headers={"Authorization": f"Bearer {os.getenv('HUGGINGFACE_API_KEY')}"},
    json={"inputs": "User: hi i am sad\nAssistant:"},
    timeout=40
)

print(response.status_code)
print(response.text)
