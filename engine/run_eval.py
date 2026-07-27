import json
import os
from datetime import datetime

from models.model_router import ModelRouter
from scorers.automated_scorer import AutomatedScorer
from scorers.hallucination_check import HallucinationChecker

MODELS_TO_EVALUATE = [
    # "openai/gpt-4o-mini",
    "gpt-4o-mini",
    "meta-llama/llama-3-8b-instruct"
]

def load_jsonl(filepath):
    data = []
    with open(filepath, "r") as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data

def run_evaluation():
    print("Starting evaluation pipeline...")
    
    prompts = load_jsonl("data/prompts.jsonl")
    golden_answers_data = load_jsonl("data/golden_answers.jsonl")
    golden_answers = {ga["id"]: ga["golden_answer"] for ga in golden_answers_data}
    
    router = ModelRouter()
    scorer = AutomatedScorer("data/rubrics.yaml")
    hallucination_checker = HallucinationChecker()
    
    results = []
    
    for prompt_obj in prompts:
        prompt_id = prompt_obj["id"]
        prompt_text = prompt_obj["prompt"]
        category = prompt_obj["category"]
        golden = golden_answers.get(prompt_id, "")
        
        print(f"Evaluating prompt {prompt_id[:8]} ({category})...")
        
        for model in MODELS_TO_EVALUATE:
            # 1. Generate response
            response = router.generate(model, prompt_text)
            
            # 2. Score response
            score_data = scorer.score(prompt_text, response, golden)
            
            # 3. Check for hallucination
            hallucination_data = hallucination_checker.check(prompt_text, response, golden)
            
            result_record = {
                "prompt_id": prompt_id,
                "category": category,
                "prompt": prompt_text,
                "golden_answer": golden,
                "model": model,
                "generated_response": response,
                "scores": score_data["criteria_scores"],
                "total_score": score_data["total_score"],
                "hallucination": hallucination_data,
                "timestamp": datetime.utcnow().isoformat()
            }
            results.append(result_record)
            
    # Save results
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    output_file = f"results/eval_results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
        
    print(f"Evaluation complete. Results saved to {output_file}")

if __name__ == "__main__":
    run_evaluation()
