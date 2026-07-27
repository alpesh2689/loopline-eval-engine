import os
from openai import OpenAI

class HallucinationChecker:
    def __init__(self):
        self.openai_client = None
        self.model = "openai/gpt-4o-mini" # Default cheap OpenRouter model
        if os.getenv("OPENROUTER_API_KEY"):
            self.openai_client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv("OPENROUTER_API_KEY")
            )
            self.model = "openai/gpt-4o-mini"
        elif os.getenv("OPENAI_API_KEY"):
            self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model = "gpt-4o-mini"

    def check(self, prompt: str, generated_response: str, golden_answer: str) -> dict:
        if not self.openai_client:
            return {"hallucination_detected": False, "reasoning": "Mock: No hallucination detected."}
            
        system_prompt = (
            "You are a strict hallucination detector. Your job is to read a prompt, a golden answer (ground truth), "
            "and a generated response. You must determine if the generated response introduces any specific factual claims, "
            "features, or policies that are NOT present in the golden answer.\n"
            "Output JSON format with two keys:\n"
            '{"hallucination_detected": true/false, "reasoning": "Brief explanation"}'
        )

        user_prompt = (
            f"Prompt: {prompt}\n"
            f"Golden Answer: {golden_answer}\n"
            f"Generated Response: {generated_response}\n"
        )

        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={ "type": "json_object" },
                temperature=0.0
            )
            import json
            result = json.loads(response.choices[0].message.content)
            return {
                "hallucination_detected": result.get("hallucination_detected", False),
                "reasoning": result.get("reasoning", "")
            }
        except Exception as e:
            return {"hallucination_detected": False, "reasoning": f"Error during check: {e}"}
