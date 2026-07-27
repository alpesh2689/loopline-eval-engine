import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class ModelRouter:
    def __init__(self):
        # We use OpenAI library to talk to OpenRouter
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        if self.openrouter_api_key:
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.openrouter_api_key,
            )
        else:
            self.client = None
            
        self.openai_client = None
        if os.getenv("OPENAI_API_KEY"):
            self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def generate(self, model_name: str, prompt: str, system_prompt: str = "You are a helpful support assistant for Loopline, a project-management SaaS.") -> str:
        if not self.client and not self.openai_client:
            # Fallback for demonstration if no keys are provided
            return f"[Mocked response from {model_name}] - Please configure API keys."

        try:
            # Prefer OpenRouter
            if self.client:
                response = self.client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3
                )
                return response.choices[0].message.content
                
            return f"[Mocked response from {model_name}] - OpenRouter key missing."
        except Exception as e:
            return f"Error calling {model_name}: {str(e)}"
