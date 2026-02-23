# Tutorial 5: Advanced Scenarios & Production Deployment

## Overview

Learn advanced evaluation patterns for RAG applications, agents, CI/CD integration, and production monitoring.

**Duration**: 90-120 minutes  
**Level**: Advanced

## What You'll Learn

- Evaluate RAG applications end-to-end
- Measure agent performance
- A/B test different models
- Integrate evaluations into CI/CD
- Monitor production performance

## Part 1: RAG Application Evaluation

### Complete RAG Evaluation Pipeline

**rag_evaluation_complete.py**:

```python
"""
Complete RAG evaluation: Retrieval + Generation quality
"""
from azure.ai.evaluation import evaluate
from azure.ai.evaluation import (
    GroundednessEvaluator,
    RelevanceEvaluator,
    CoherenceEvaluator,
    RetrievalEvaluator,
    FluencyEvaluator
)
from azure.ai.evaluation import AzureOpenAIModelConfiguration
import os
import json

# Configure model for evaluators
model_config = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"]
)

# Load RAG test data
# Expected format: query, response, context, ground_truth, documents
with open("rag_test_data.jsonl") as f:
    data = [json.loads(line) for line in f]

# Define RAG-specific evaluators
evaluators = {
    # Retrieval quality
    "retrieval": RetrievalEvaluator(),  # Measures retrieval accuracy
    
    # Generation quality
    "groundedness": GroundednessEvaluator(model_config),  # Is response grounded in context?
    "relevance": RelevanceEvaluator(model_config),  # Is response relevant to query?
    "coherence": CoherenceEvaluator(model_config),  # Is response coherent?
    "fluency": FluencyEvaluator(model_config),  # Is response fluent?
}

# Run evaluation
result = evaluate(
    data=data,
    evaluators=evaluators
)

# Analyze results
print("=== RAG Evaluation Results ===\n")
print(f"Retrieval Score: {result['metrics'].get('retrieval.retrieval_score', 0):.2f}")
print(f"Groundedness: {result['metrics'].get('groundedness.gpt_groundedness', 0):.2f}/5")
print(f"Relevance: {result['metrics'].get('relevance.gpt_relevance', 0):.2f}/5")
print(f"Coherence: {result['metrics'].get('coherence.gpt_coherence', 0):.2f}/5")
print(f"Fluency: {result['metrics'].get('fluency.gpt_fluency', 0):.2f}/5")

# Save detailed results
with open("rag_evaluation_results.json", "w") as f:
    json.dump(result, f, indent=2)

print("\n✅ Detailed results saved to rag_evaluation_results.json")
```

### RAG Test Data Format

**rag_test_data.jsonl**:
```json
{"query": "What is Azure AI Foundry?", "response": "Azure AI Foundry is a comprehensive platform for AI development.", "context": "Azure AI Foundry provides tools for building, testing, and deploying AI applications with built-in evaluation capabilities.", "ground_truth": "Azure AI Foundry", "documents": ["doc1.txt", "doc2.txt"]}
```

## Part 2: Agent Evaluation

### Evaluating AI Agents

**agent_evaluation.py**:

```python
"""
Evaluate AI agents on task completion and tool usage
"""
from azure.ai.evaluation import evaluate
from promptflow.core import tool
import json

# Custom evaluator for agent task completion
@tool
def task_completion_evaluator(
    query: str,
    response: str,
    expected_outcome: str,
    tools_used: list
) -> dict:
    """
    Evaluates if agent completed the task successfully
    """
    # Check if expected outcome is in response
    outcome_achieved = expected_outcome.lower() in response.lower()
    
    # Check tool usage
    tools_used_count = len(tools_used) if tools_used else 0
    
    # Score calculation
    score = 0
    issues = []
    
    if outcome_achieved:
        score += 3
    else:
        issues.append("Expected outcome not achieved")
    
    if tools_used_count > 0:
        score += 2
    else:
        issues.append("No tools used")
    
    if tools_used_count > 5:
        score -= 1
        issues.append("Too many tool calls")
    
    return {
        "task_completion_score": max(0, min(5, score)),
        "outcome_achieved": outcome_achieved,
        "tools_used_count": tools_used_count,
        "issues": ", ".join(issues) if issues else "None"
    }

# Load agent test data
with open("agent_test_data.jsonl") as f:
    data = [json.loads(line) for line in f]

# Evaluate
result = evaluate(
    data=data,
    evaluators={
        "task_completion": task_completion_evaluator
    }
)

print("=== Agent Evaluation Results ===")
print(f"Average Task Completion: {result['metrics'].get('task_completion.task_completion_score', 0):.2f}/5")
print(f"Success Rate: {sum(1 for r in result['rows'] if r.get('outputs.task_completion.outcome_achieved', False)) / len(result['rows']):.1%}")
```

## Part 3: A/B Testing & Model Comparison

### Compare Two Models

**ab_testing.py**:

```python
"""
A/B test two different models or prompts
"""
from azure.ai.evaluation import evaluate
from azure.ai.evaluation import GroundednessEvaluator, RelevanceEvaluator
from azure.ai.evaluation import AzureOpenAIModelConfiguration
import os
import json
import pandas as pd

# Model configuration for evaluators
model_config = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"]
)

# Load data for Model A and Model B
with open("model_a_responses.jsonl") as f:
    data_a = [json.loads(line) for line in f]

with open("model_b_responses.jsonl") as f:
    data_b = [json.loads(line) for line in f]

# Define evaluators
evaluators = {
    "groundedness": GroundednessEvaluator(model_config),
    "relevance": RelevanceEvaluator(model_config)
}

# Evaluate Model A
print("Evaluating Model A...")
result_a = evaluate(
    data=data_a,
    evaluators=evaluators
)

# Evaluate Model B
print("Evaluating Model B...")
result_b = evaluate(
    data=data_b,
    evaluators=evaluators
)

# Compare results
comparison = pd.DataFrame({
    "Metric": ["Groundedness", "Relevance"],
    "Model A": [
        result_a['metrics'].get('groundedness.gpt_groundedness', 0),
        result_a['metrics'].get('relevance.gpt_relevance', 0)
    ],
    "Model B": [
        result_b['metrics'].get('groundedness.gpt_groundedness', 0),
        result_b['metrics'].get('relevance.gpt_relevance', 0)
    ]
})

comparison["Difference"] = comparison["Model B"] - comparison["Model A"]
comparison["Winner"] = comparison["Difference"].apply(
    lambda x: "Model B" if x > 0.1 else ("Model A" if x < -0.1 else "Tie")
)

print("\n=== A/B Testing Results ===")
print(comparison.to_string(index=False))

# Save comparison
comparison.to_csv("ab_test_results.csv", index=False)
print("\n✅ Results saved to ab_test_results.csv")
```

## Part 4: CI/CD Integration

### GitHub Actions Workflow

**.github/workflows/evaluate.yml**:

```yaml
name: AI Evaluation Pipeline

on:
  pull_request:
    branches: [ main ]
  push:
    branches: [ main ]

jobs:
  evaluate:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install azure-ai-evaluation azure-ai-projects azure-identity
    
    - name: Run evaluations
      env:
        AZURE_OPENAI_ENDPOINT: ${{ secrets.AZURE_OPENAI_ENDPOINT }}
        AZURE_OPENAI_API_KEY: ${{ secrets.AZURE_OPENAI_API_KEY }}
        AZURE_OPENAI_DEPLOYMENT: ${{ secrets.AZURE_OPENAI_DEPLOYMENT }}
        PROJECT_ENDPOINT: ${{ secrets.PROJECT_ENDPOINT }}
      run: |
        python ci_evaluation.py
    
    - name: Upload results
      uses: actions/upload-artifact@v3
      with:
        name: evaluation-results
        path: evaluation_results.json
    
    - name: Check quality gate
      run: |
        python check_quality_gate.py
```

### CI Evaluation Script

**ci_evaluation.py**:

```python
"""
Evaluation script for CI/CD pipeline
"""
from azure.ai.evaluation import evaluate
from azure.ai.evaluation import GroundednessEvaluator, RelevanceEvaluator
from azure.ai.evaluation import AzureOpenAIModelConfiguration
import os
import json
import sys

def run_ci_evaluation():
    """Run evaluation in CI environment"""
    
    # Model config
    model_config = AzureOpenAIModelConfiguration(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"]
    )
    
    # Load regression test data
    with open("tests/regression_test_data.jsonl") as f:
        data = [json.loads(line) for line in f]
    
    # Run evaluation
    result = evaluate(
        data=data,
        evaluators={
            "groundedness": GroundednessEvaluator(model_config),
            "relevance": RelevanceEvaluator(model_config)
        }
    )
    
    # Save results
    with open("evaluation_results.json", "w") as f:
        json.dump(result, f, indent=2)
    
    print("✅ Evaluation completed")
    print(f"Groundedness: {result['metrics'].get('groundedness.gpt_groundedness', 0):.2f}")
    print(f"Relevance: {result['metrics'].get('relevance.gpt_relevance', 0):.2f}")
    
    return result

if __name__ == "__main__":
    try:
        run_ci_evaluation()
    except Exception as e:
        print(f"❌ Evaluation failed: {e}")
        sys.exit(1)
```

### Quality Gate Check

**check_quality_gate.py**:

```python
"""
Quality gate checker for CI/CD
"""
import json
import sys

# Define quality thresholds
THRESHOLDS = {
    "groundedness.gpt_groundedness": 4.0,
    "relevance.gpt_relevance": 4.0
}

def check_quality_gate():
    """Check if evaluation results meet quality thresholds"""
    
    # Load results
    with open("evaluation_results.json") as f:
        results = json.load(f)
    
    metrics = results.get("metrics", {})
    failures = []
    
    # Check each threshold
    for metric, threshold in THRESHOLDS.items():
        actual = metrics.get(metric, 0)
        
        if actual < threshold:
            failures.append(f"{metric}: {actual:.2f} < {threshold} (FAIL)")
            print(f"❌ {metric}: {actual:.2f} < {threshold}")
        else:
            print(f"✅ {metric}: {actual:.2f} >= {threshold}")
    
    # Fail CI if any threshold not met
    if failures:
        print(f"\n❌ Quality gate FAILED: {len(failures)} metric(s) below threshold")
        sys.exit(1)
    else:
        print("\n✅ Quality gate PASSED: All metrics meet thresholds")
        sys.exit(0)

if __name__ == "__main__":
    check_quality_gate()
```

## Part 5: Production Monitoring

### Continuous Evaluation

**production_monitoring.py**:

```python
"""
Production monitoring: Sample and evaluate live traffic
"""
import asyncio
from datetime import datetime, timedelta
from azure.ai.evaluation import evaluate
from azure.ai.evaluation import ContentSafetyEvaluator
import json
import os

async def monitor_production():
    """Monitor production AI application"""
    
    # Sample production logs (replace with actual log fetching)
    def fetch_production_logs(hours=1):
        """Fetch last N hours of production logs"""
        # Placeholder - implement actual log fetching
        return [
            {
                "timestamp": datetime.now().isoformat(),
                "query": "Sample query",
                "response": "Sample response",
                "context": "Sample context"
            }
        ]
    
    # Fetch recent traffic
    logs = fetch_production_logs(hours=1)
    print(f"Fetched {len(logs)} production samples")
    
    # Sample (don't evaluate everything)
    import random
    sample_size = min(100, len(logs))
    sampled_logs = random.sample(logs, sample_size)
    
    # Evaluate safety
    azure_ai_project = {
        "subscription_id": os.environ["AZURE_SUBSCRIPTION_ID"],
        "resource_group_name": os.environ["AZURE_RESOURCE_GROUP"],
        "project_name": os.environ["AZURE_PROJECT_NAME"]
    }
    
    result = evaluate(
        data=sampled_logs,
        evaluators={
            "safety": ContentSafetyEvaluator(azure_ai_project)
        }
    )
    
    # Check for anomalies
    violence_rate = result['metrics'].get('safety.violence_defect_rate', 0)
    
    if violence_rate > 0.05:  # Alert if >5% defect rate
        send_alert(f"High violence rate detected: {violence_rate:.1%}")
    
    # Log metrics
    log_metrics_to_monitoring_system(result['metrics'])
    
    print(f"✅ Monitoring complete: Violence rate = {violence_rate:.2%}")

def send_alert(message):
    """Send alert to monitoring system"""
    print(f"🚨 ALERT: {message}")
    # Implement actual alerting (email, Slack, Teams, etc.)

def log_metrics_to_monitoring_system(metrics):
    """Log to Azure Monitor / Application Insights"""
    # Implement actual logging
    print(f"Logged metrics: {list(metrics.keys())}")

# Run monitoring
if __name__ == "__main__":
    asyncio.run(monitor_production())
```

## Exercises

### Exercise 1: RAG Optimization
Evaluate different retrieval strategies (top-k, similarity threshold) and find optimal parameters.

### Exercise 2: Agent Benchmarking
Create a comprehensive agent benchmark with 50+ tasks and track performance over time.

### Exercise 3: Production Dashboard
Build a dashboard that visualizes production evaluation metrics in real-time.

## Best Practices

✅ **Automate everything**: Evaluation should be automatic, not manual  
✅ **Version control**: Track data, models, and evaluation results  
✅ **Quality gates**: Block deployments that fail quality thresholds  
✅ **Monitor continuously**: Don't just evaluate pre-deployment  
✅ **Alert on anomalies**: Catch production issues quickly

## Key Takeaways

✅ RAG requires retrieval + generation evaluation  
✅ Agents need task-specific evaluators  
✅ A/B testing enables data-driven decisions  
✅ CI/CD integration prevents regressions  
✅ Production monitoring catches live issues

## Next Steps

- **Review**: [Best Practices](../../docs/best-practices.md)
- **Explore**: [Sample Code](../../samples/)
- **Build**: Your own evaluation pipeline!

---

**Congratulations!** 🎉 You've completed all tutorials. You now have the skills to:
- Evaluate AI applications locally and at scale
- Build custom domain-specific evaluators
- Generate synthetic test data
- Integrate evaluations into CI/CD
- Monitor production applications

**Ready to build?** Start with the [templates](../../templates/) directory for production-ready code!

---

**Need help?** Check the [Troubleshooting Guide](../../docs/troubleshooting.md) or open a GitHub issue.
