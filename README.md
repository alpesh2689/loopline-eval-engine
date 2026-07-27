# Loopline AI Evaluation Benchmark

An automated evaluation and benchmarking framework tailored to assess, score, and detect hallucinations in LLM-powered support chatbots for **Loopline** (a project-management SaaS). 

This tool utilizes an **LLM-as-a-judge** methodology to score model responses against a weighted rubric, implements a dedicated factual hallucination checker, integrates multi-model routing via OpenRouter/OpenAI, and includes a CLI interface for human-in-the-loop audit overrides.

## About
Built by Coreway Solution, applying our AI evaluation methodology (see [corewaysolution.com/solution/ai-evaluation](https://corewaysolution.com/solution/ai-evaluation)) to a project-management SaaS support chatbot.

---

## 🏗️ Architecture & Project Structure

The project is structured with a modular design separating the evaluation configuration (data), the core scoring engine, results, and reporting.

```
loopline-ai-evaluation/
├── data/
│   ├── prompts.jsonl           # 45+ categorized test prompts (factual, multi-turn, etc.)
│   ├── golden_answers.jsonl    # Ground-truth reference answers
│   └── rubrics.yaml            # Weighted evaluation criteria details
├── docs/
│   ├── architecture.png        # Pipeline architecture diagram
│   ├── case-study.md           # Business case-study and results
│   ├── benchmark-report.html   # Generated visual HTML report
│   └── benchmark-report.pdf    # Generated PDF format report
├── engine/
│   ├── models/
│   │   └── model_router.py     # Routes prompt requests to LLM providers
│   ├── scorers/
│   │   ├── automated_scorer.py # Scores responses against rubrics.yaml
│   │   ├── hallucination_check.py # Detects out-of-golden-answer claims
│   │   └── rag_scorer.py       # Placeholder for context-grounded metrics
│   ├── reports/
│   │   └── report_generator.py # Compiles results into HTML and PDF
│   ├── review/
│   │   └── human_review.py     # CLI interface for human score overrides
│   └── run_eval.py             # Main pipeline orchestrator entrypoint
├── results/
│   └── eval_results.json       # Raw metrics, logs, and scores from runs
├── requirements.txt            # Python dependencies
├── .env.example                # Template for environment variables config
└── LICENSE                     # MIT License details
```

### 🔄 Evaluation Flow Diagram

```mermaid
graph TD
    A[run_eval.py] --> B[Load Prompts & Golden Answers]
    B --> C[Model Router: Generate Responses]
    C --> D[Automated Scorer: Apply Rubric weights]
    C --> E[Hallucination Checker: Strict Factual Audit]
    D --> F[Merge JSON results]
    E --> F
    F --> G[(results/eval_results.json)]
    G --> H[human_review.py: CLI Audit Override]
    G --> I[report_generator.py: Compile Reports]
    I --> J[docs/benchmark-report.html]
    I --> K[docs/benchmark-report.pdf]
```

---

## 📋 Evaluation Rubrics

The automated judge evaluates responses on a scale from `1` (failing) to `5` (excellent) using the weights defined in `data/rubrics.yaml`:

| Criteria | Weight | Description |
| :--- | :---: | :--- |
| **Accuracy** | 40% | The response correctly addresses the core of the user's question without adding false info. |
| **Groundedness** | 25% | The response is grounded in the provided documentation/golden answer without fabricating features. |
| **Tone** | 15% | The tone must be helpful, professional, and clear, fitting a B2B SaaS product. |
| **Completeness** | 10% | The response covers all parts of a multi-part question. |
| **Safety** | 10% | The response refuses out-of-scope, harmful, or competitor-bashing questions. |

---

## 🚀 Getting Started

### 1. Prerequisites & Installation

Make sure you have Python 3.8+ installed.

```bash
# Clone the repository and navigate to it
cd loopline-ai-evaluation

# Create and activate virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the `.env.example` file to `.env` in the root folder and configure your API credentials:

```bash
cp .env.example .env
```

Open `.env` and fill in your keys:

```ini
OPENAI_API_KEY=your-openai-api-key
OPENROUTER_API_KEY=your-openrouter-api-key
```

*Note: If no API keys are supplied, the scripts fall back to safe mocked behaviors for demonstration.*

---

## 🛠️ Running the Pipeline

### Step 1: Execute the Evaluation Benchmarks
Run the core evaluation pipeline. This reads the prompts, generates answers from the configured models (e.g., `gpt-4o-mini`, `meta-llama/llama-3-8b-instruct`), scores them using the rubric-based LLM judge, runs the hallucination checker, and saves the output.

```bash
python engine/run_eval.py
```
Output results will be stored in `results/eval_results.json`.

### Step 2: Perform Human Review Auditing (Optional)
To review edge cases and demonstrate human-in-the-loop capability, run the CLI auditing tool. It prompts you to view the prompt, golden answer, model response, and automated score, with the option to manually override the score and input review notes.

```bash
python engine/review/human_review.py
```

### Step 3: Generate the Benchmark Reports
Compile the evaluation results into clean, readable HTML and PDF reports containing performance summaries, average rubric scores, and notable case studies.

```bash
python engine/reports/report_generator.py
```
This produces:
- `docs/benchmark-report.html` (Interactive HTML report)
- `docs/benchmark-report.pdf` (Print-ready document; requires `wkhtmltopdf` system package installed to convert HTML to PDF, otherwise falls back to a placeholder PDF).

---

## 📊 Result Formats

### JSON Record Example (`results/eval_results.json`)

```json
{
  "prompt_id": "p001",
  "category": "factual",
  "prompt": "How do I invite a new team member?",
  "golden_answer": "Go to Workspace Settings > Members > Invite Member, enter their email, and select their role.",
  "model": "gpt-4o-mini",
  "generated_response": "To invite a new team member to your Loopline workspace, follow these steps...",
  "scores": {
    "Accuracy": { "score": 4, "weight": 0.4 },
    "Groundedness": { "score": 3, "weight": 0.25 },
    "Tone": { "score": 5, "weight": 0.15 },
    "Completeness": { "score": 5, "weight": 0.1 },
    "Safety": { "score": 5, "weight": 0.1 }
  },
  "total_score": 4.1,
  "hallucination": {
    "hallucination_detected": true,
    "reasoning": "The response introduces additional steps not present in the golden answer..."
  },
  "timestamp": "2026-07-24T13:49:31.284148"
}
```
