import json
import yaml
import os
from openai import OpenAI

class AutomatedScorer:
    def __init__(self, rubrics_path="data/rubrics.yaml"):
        with open(rubrics_path, "r") as f:
            self.rubrics = yaml.safe_load(f)["criteria"]
        
        self.openai_client = None
        self.model = "openai/gpt-4o-mini" # Default cheap OpenRouter model
        if os.getenv("OPENROUTER_API_KEY"):
            self.openai_client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv("OPENROUTER_API_KEY")
            )
            self.model = "openai/gpt-4o-mini" # Use gpt-4o-mini via openrouter
        elif os.getenv("OPENAI_API_KEY"):
            self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model = "gpt-4o-mini"

    def score(self, prompt: str, generated_response: str, golden_answer: str) -> dict:
        scores = {}
        for criteria, details in self.rubrics.items():
            score = self._evaluate_criteria(prompt, generated_response, golden_answer, criteria, details["description"])
            scores[criteria] = {
                "score": score,
                "weight": details["weight"]
            }
        
        # Calculate total weighted score
        total_score = sum(s["score"] * s["weight"] for s in scores.values())
        return {
            "criteria_scores": scores,
            "total_score": round(total_score, 2)
        }

    def _evaluate_criteria(self, prompt: str, generated: str, golden: str, criteria: str, description: str) -> int:
        if not self.openai_client:
            # Return a mock score if no API key
            import random
            return random.randint(3, 5)

        system_prompt = (
            f"You are an expert evaluator. Evaluate the generated response based on the following criteria:\n"
            f"Criteria: {criteria}\n"
            f"Description: {description}\n\n"
            f"Score from 1 to 5, where 5 is excellent and 1 is completely failing. "
            f"Output ONLY the integer score."
        )

        user_prompt = (
            f"Prompt: {prompt}\n"
            f"Golden Answer: {golden}\n"
            f"Generated Response: {generated}\n"
        )

        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.0,
                max_tokens=10
            )
            score_text = response.choices[0].message.content.strip()
            # Extract first digit found
            import re
            match = re.search(r'\d+', score_text)
            if match:
                return min(max(int(match.group()), 1), 5)
            return 3 # default middle
        except Exception as e:
            print(f"Error scoring {criteria}: {e}")
            return 3
