import os
from groq import Groq

class LLMService:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = os.getenv("MODEL_NAME", "llama-3.1-8b-instant")

    def generate(self, prompt: str):
        if not self.client:
            return "GROQ_API_KEY is missing."
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        # Groq Python SDK returns a .message.content field
        return res.choices[0].message.content
