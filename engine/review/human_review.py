import json
import os

def run_human_review(results_file="results/eval_results.json"):
    if not os.path.exists(results_file):
        print(f"Results file {results_file} not found. Run eval first.")
        return

    with open(results_file, "r") as f:
        results = json.load(f)

    print("=== Coreway Human + AI Hybrid Review ===")
    print("Reviewing edge cases to demonstrate our human-in-the-loop differentiator.\n")

    reviewed_results = []
    
    for idx, item in enumerate(results):
        # We don't want to force human review for all 90 items.
        # Just review the first 3 for demonstration.
        if idx >= 3:
            reviewed_results.append(item)
            continue
            
        print("-" * 50)
        print(f"Prompt: {item['prompt']}")
        print(f"Golden Answer: {item['golden_answer']}")
        print(f"Model ({item['model']}): {item['generated_response']}")
        print(f"Auto Score: {item['total_score']} | Hallucination: {item['hallucination']['hallucination_detected']}")
        
        override = input("Override automated score? (y/n, default n): ").strip().lower()
        if override == 'y':
            try:
                new_score = float(input("Enter new total score (1-5): "))
                note = input("Enter human review note: ")
                item["human_review"] = {
                    "original_score": item["total_score"],
                    "new_score": new_score,
                    "note": note
                }
                item["total_score"] = new_score
                print("Score updated successfully.")
            except ValueError:
                print("Invalid score. Skipping override.")
        else:
            item["human_review"] = {"status": "confirmed"}
            
        reviewed_results.append(item)

    # Save reviewed results
    with open(results_file, "w") as f:
        json.dump(reviewed_results, f, indent=2)
        
    print("\nHuman review session complete. Results updated.")

if __name__ == "__main__":
    run_human_review()
