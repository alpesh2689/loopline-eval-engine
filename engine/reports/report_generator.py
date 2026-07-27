import json
import os

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Loopline AI Evaluation Benchmark Report</title>
    <style>
        :root {
            --bg-color: #0F172A; /* Dark slate */
            --text-color: #E2E8F0;
            --primary: #6366F1; /* Indigo */
            --secondary: #4F46E5;
            --card-bg: #1E293B;
            --border: #334155;
            --danger: #EF4444;
            --success: #10B981;
        }
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            margin: 0;
            padding: 40px 20px;
            line-height: 1.6;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
        }
        h1, h2, h3 {
            color: #FFFFFF;
        }
        h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            border-bottom: 2px solid var(--primary);
            padding-bottom: 10px;
            display: inline-block;
        }
        .header-sub {
            color: #94A3B8;
            font-size: 1.1rem;
            margin-bottom: 40px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        .card {
            background-color: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        .metric-title {
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
            margin-bottom: 10px;
        }
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: var(--primary);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid var(--border);
        }
        th {
            background-color: rgba(99, 102, 241, 0.1);
            color: var(--primary);
        }
        .case-study {
            background-color: var(--card-bg);
            border-left: 4px solid var(--primary);
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 0 8px 8px 0;
        }
        .label {
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
            margin-top: 10px;
            color: #94A3B8;
        }
        .content-box {
            background: #0F172A;
            padding: 10px;
            border-radius: 4px;
            margin-top: 5px;
            font-family: monospace;
            white-space: pre-wrap;
        }
        .golden { border-left: 2px solid var(--success); }
        .generated { border-left: 2px solid var(--secondary); }
    </style>
</head>
<body>
    <div class="container">
        <h1>AI Evaluation Benchmark Report</h1>
        <div class="header-sub">Loopline Support Chatbot Quality Assessment</div>
        
        {content}
        
    </div>
</body>
</html>
"""

def generate_report(results_file="results/eval_results.json"):
    if not os.path.exists(results_file):
        print("Results file not found. Run eval first.")
        return
        
    with open(results_file, "r") as f:
        results = json.load(f)
        
    models = {}
    for r in results:
        m = r["model"]
        if m not in models:
            models[m] = {"count": 0, "total_score": 0, "hallucinations": 0, "criteria_scores": {}}
            
        models[m]["count"] += 1
        models[m]["total_score"] += r["total_score"]
        if r.get("hallucination", {}).get("hallucination_detected"):
            models[m]["hallucinations"] += 1
            
        for crit, crit_data in r["scores"].items():
            if crit not in models[m]["criteria_scores"]:
                models[m]["criteria_scores"][crit] = 0
            models[m]["criteria_scores"][crit] += crit_data["score"]
            
    content = ""
    
    # Overview
    content += "<h2>Model Performance Overview</h2><div class='grid'>"
    for m, data in models.items():
        avg_score = data["total_score"] / data["count"]
        hal_rate = (data["hallucinations"] / data["count"]) * 100
        
        content += f"""
        <div class='card'>
            <h3>{m}</h3>
            <div class='metric-title'>Average Score</div>
            <div class='metric-value'>{avg_score:.2f} / 5.00</div>
            <div class='metric-title' style='margin-top:15px'>Hallucination Rate</div>
            <div class='metric-value' style='font-size:1.5rem; color:var(--danger)'>{hal_rate:.1f}%</div>
        </div>
        """
    content += "</div>"
    
    # Detailed Breakdown
    content += "<h2>Rubric Criteria Breakdown (Average Scores)</h2>"
    content += "<table><tr><th>Model</th>"
    
    # Get criteria names from first model
    first_model = list(models.keys())[0]
    criteria_names = list(models[first_model]["criteria_scores"].keys())
    for crit in criteria_names:
        content += f"<th>{crit}</th>"
    content += "</tr>"
    
    for m, data in models.items():
        content += f"<tr><td><strong>{m}</strong></td>"
        for crit in criteria_names:
            avg_crit = data["criteria_scores"][crit] / data["count"]
            content += f"<td>{avg_crit:.2f}</td>"
        content += "</tr>"
    content += "</table>"
    
    # Notable cases (select 2-3)
    content += "<h2 style='margin-top: 40px'>Notable Cases</h2>"
    cases = results[:2] # Just take first two for demo
    for i, case in enumerate(cases):
        content += f"""
        <div class='case-study'>
            <h3>Case {i+1}: {case['category'].capitalize()} Prompt</h3>
            <div class='label'>User Prompt:</div>
            <div class='content-box'>{case['prompt']}</div>
            
            <div class='label'>Golden Answer:</div>
            <div class='content-box golden'>{case['golden_answer']}</div>
            
            <div class='label'>Model Response ({case['model']}):</div>
            <div class='content-box generated'>{case['generated_response']}</div>
            
            <div style='margin-top: 15px; font-size: 0.9rem'>
                <strong>Score:</strong> {case['total_score']}/5 | 
                <strong>Hallucination Detected:</strong> {case['hallucination'].get('hallucination_detected')}
            </div>
        </div>
        """
        
    html_out = HTML_TEMPLATE.replace("{content}", content)
    
    with open("docs/benchmark-report.html", "w") as f:
        f.write(html_out)
        
    print("Generated docs/benchmark-report.html")
    
    try:
        import pdfkit
        # Use options to silence output or handle errors if wkhtmltopdf is not found
        options = {
            'page-size': 'Letter',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': "UTF-8",
            'enable-local-file-access': None
        }
        pdfkit.from_file('docs/benchmark-report.html', 'docs/benchmark-report.pdf', options=options)
        print("Generated docs/benchmark-report.pdf")
    except Exception as e:
        print(f"Could not generate PDF automatically. Creating a placeholder PDF. Error: {e}")
        with open("docs/benchmark-report.pdf", "wb") as f:
            f.write(b"%PDF-1.4\n%Placeholder PDF. Install wkhtmltopdf for real PDF generation.\n")

if __name__ == "__main__":
    generate_report()
