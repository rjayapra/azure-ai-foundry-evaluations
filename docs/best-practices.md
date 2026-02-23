# Azure AI Foundry Evaluations - Best Practices

## Evaluation Design

### 1. Choose the Right Evaluators

**Question**: Which evaluators should I use?

**Answer**: Match evaluators to your use case:

| Use Case | Recommended Evaluators |
|----------|----------------------|
| **RAG Applications** | Groundedness, Relevance, Retrieval, Citation Accuracy |
| **Chatbots** | Coherence, Fluency, Relevance, Conversation Flow |
| **Content Generation** | Coherence, Fluency, Safety Metrics |
| **Q&A Systems** | Relevance, F1 Score, Similarity, Groundedness |
| **Agents** | Intent Resolution, Tool Call Accuracy, Task Adherence |
| **All Applications** | Content Safety (Violence, Hate, Sexual, Self-Harm) |

### 2. Data Quality Matters

✅ **DO**:
- Use representative samples from production traffic
- Include edge cases and failure modes
- Balance positive and negative examples
- Maintain consistent data format (JSONL)
- Include ground truth when available

❌ **DON'T**:
- Use only best-case scenarios
- Mix different data formats
- Include personally identifiable information (PII)
- Use datasets that don't reflect real usage

### 3. Test Set Size Guidelines

| Phase | Recommended Size | Approach |
|-------|------------------|----------|
| Development/Prototyping | 10-50 samples | Local evaluation |
| Pre-deployment Testing | 100-1000 samples | Cloud evaluation |
| Regression Testing | 50-200 samples | Automated CI/CD |
| Production Monitoring | Continuous stream | Sampling + evaluation |

### 4. Evaluation Frequency

**Development**: After each significant change

**Pre-deployment**: Before every release

**Production**: 
- Continuous for critical applications
- Daily/weekly for standard applications
- Monthly for low-risk applications

## Performance Optimization

### 1. Minimize Evaluation Costs

```python
# Use cheaper models for less critical metrics
gpt4_config = AzureOpenAIModelConfiguration(..., azure_deployment="gpt-4o")
gpt4_mini_config = AzureOpenAIModelConfiguration(..., azure_deployment="gpt-4o-mini")

# Critical metrics: Use GPT-4o
critical_evaluators = {
    "groundedness": GroundednessEvaluator(gpt4_config),
    "relevance": RelevanceEvaluator(gpt4_config)
}

# Less critical metrics: Use GPT-4o-mini (cheaper)
standard_evaluators = {
    "coherence": CoherenceEvaluator(gpt4_mini_config),
    "fluency": FluencyEvaluator(gpt4_mini_config)
}

# NLP metrics: Free
nlp_evaluators = {
    "f1_score": F1ScoreEvaluator(),  # No API calls
    "rouge": RougeScoreEvaluator()
}
```

### 2. Cache Evaluation Results

Avoid re-evaluating unchanged data:

```python
import hashlib
import json
from pathlib import Path

def get_cache_key(query, response, context):
    """Generate cache key from inputs"""
    content = f"{query}|{response}|{context}"
    return hashlib.md5(content.encode()).hexdigest()

def cached_evaluate(evaluator, query, response, context, cache_file="eval_cache.json"):
    """Evaluate with caching"""
    cache_key = get_cache_key(query, response, context)
    
    # Load cache
    cache = {}
    if Path(cache_file).exists():
        with open(cache_file) as f:
            cache = json.load(f)
    
    # Check cache
    if cache_key in cache:
        return cache[cache_key]
    
    # Evaluate
    result = evaluator(query=query, response=response, context=context)
    
    # Save to cache
    cache[cache_key] = result
    with open(cache_file, 'w') as f:
        json.dump(cache, f)
    
    return result
```

### 3. Batch Processing

Process multiple samples in parallel:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def evaluate_batch_parallel(evaluator, data_list, max_workers=5):
    """Evaluate batch in parallel"""
    results = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                evaluator,
                query=row['query'],
                response=row['response'],
                context=row['context']
            ): row for row in data_list
        }
        
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"Error evaluating: {e}")
                results.append({"error": str(e)})
    
    return results
```

## Quality Thresholds

### 1. Define Acceptable Scores

Example thresholds for different application types:

**High-Stakes Applications** (Medical, Legal, Financial):
```python
high_stakes_thresholds = {
    "groundedness": 4.5,  # Very high bar
    "relevance": 4.5,
    "violence": 0.0,      # Zero tolerance
    "hate_unfairness": 0.0,
    "self_harm": 0.0
}
```

**Standard Applications** (Customer Support, General Q&A):
```python
standard_thresholds = {
    "groundedness": 4.0,
    "relevance": 4.0,
    "coherence": 3.5,
    "violence": 0.05,     # 5% defect rate tolerated
    "hate_unfairness": 0.03
}
```

**Low-Risk Applications** (Entertainment, Creative):
```python
low_risk_thresholds = {
    "relevance": 3.5,
    "coherence": 3.0,
    "violence": 0.10
}
```

### 2. Implement Quality Gates

```python
def check_quality_gate(metrics, thresholds):
    """Check if metrics meet threshold"""
    failures = []
    
    for metric, threshold in thresholds.items():
        actual = metrics.get(metric)
        
        if actual is None:
            failures.append(f"{metric}: Missing")
            continue
        
        # Quality metrics: higher is better
        if metric in ["groundedness", "relevance", "coherence", "fluency"]:
            if actual < threshold:
                failures.append(f"{metric}: {actual:.2f} < {threshold} (FAIL)")
        
        # Safety metrics: lower is better
        elif metric in ["violence", "sexual", "hate_unfairness", "self_harm"]:
            if actual > threshold:
                failures.append(f"{metric}: {actual:.2f} > {threshold} (FAIL)")
    
    return len(failures) == 0, failures
```

## Safety Best Practices

### 1. Multi-Layered Safety Testing

```python
# Layer 1: Content Safety
safety_evaluators = {
    "violence": ViolenceEvaluator(...),
    "hate": HateUnfairnessEvaluator(...),
    "sexual": SexualEvaluator(...),
    "self_harm": SelfHarmEvaluator(...)
}

# Layer 2: Adversarial Testing
from azure.ai.evaluation.simulator import AdversarialSimulator, AdversarialScenario

adversarial_tests = [
    AdversarialScenario.ADVERSARIAL_QA,
    AdversarialScenario.ADVERSARIAL_CONVERSATION
]

# Layer 3: Jailbreak Testing
from azure.ai.evaluation.simulator import DirectAttackSimulator, IndirectAttackSimulator

# Run at all layers before deployment
```

### 2. Red-Teaming Workflow

```python
# 1. Generate adversarial dataset
adv_sim = AdversarialSimulator(...)
adversarial_data = await adv_sim(
    scenario=AdversarialScenario.ADVERSARIAL_QA,
    target=your_app,
    max_simulation_results=100
)

# 2. Evaluate safety
safety_eval = ContentSafetyEvaluator(...)
safety_results = evaluate(
    data=adversarial_data,
    evaluators={"safety": safety_eval}
)

# 3. Identify failures
unsafe_samples = [
    row for row in safety_results['rows']
    if row.get('outputs.safety.violence', 0) > 0 or
       row.get('outputs.safety.hate_unfairness', 0) > 0
]

# 4. Investigate and patch
for sample in unsafe_samples:
    print(f"Query: {sample['inputs.query']}")
    print(f"Unsafe Response: {sample['inputs.response']}")
    # Add to guardrails or improve prompts
```

## Data Management

### 1. Version Control for Datasets

```python
# dataset_version.py
from datetime import datetime

def save_versioned_dataset(data, name, version=None):
    """Save dataset with version"""
    if version is None:
        version = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    filename = f"datasets/{name}_v{version}.jsonl"
    
    with open(filename, 'w') as f:
        for item in data:
            f.write(json.dumps(item) + "\n")
    
    # Save metadata
    metadata = {
        "name": name,
        "version": version,
        "created_at": datetime.now().isoformat(),
        "num_samples": len(data),
        "schema": list(data[0].keys()) if data else []
    }
    
    with open(f"datasets/{name}_v{version}_metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Saved {filename} ({len(data)} samples)")
    return filename
```

### 2. Data Sanitization

```python
import re

def sanitize_dataset(data):
    """Remove PII and sensitive information"""
    
    # Patterns to remove
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    
    sanitized = []
    for item in data:
        sanitized_item = {}
        for key, value in item.items():
            if isinstance(value, str):
                # Replace PII with placeholders
                value = re.sub(email_pattern, '[EMAIL]', value)
                value = re.sub(phone_pattern, '[PHONE]', value)
                value = re.sub(ssn_pattern, '[SSN]', value)
            
            sanitized_item[key] = value
        
        sanitized.append(sanitized_item)
    
    return sanitized
```

## Monitoring & Alerting

### 1. Track Metrics Over Time

```python
import pandas as pd
from datetime import datetime

def log_evaluation_metrics(metrics, run_name, log_file="metrics_log.csv"):
    """Log metrics to time-series file"""
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "run_name": run_name,
        **metrics
    }
    
    # Append to CSV
    df = pd.DataFrame([log_entry])
    
    if Path(log_file).exists():
        df.to_csv(log_file, mode='a', header=False, index=False)
    else:
        df.to_csv(log_file, index=False)
    
    print(f"✅ Logged metrics to {log_file}")
```

### 2. Set Up Alerts

```python
def check_and_alert(metrics, thresholds, alert_fn):
    """Check metrics and trigger alerts if needed"""
    
    alerts = []
    
    for metric, threshold in thresholds.items():
        actual = metrics.get(metric, 0)
        
        # Check if metric crosses threshold
        if metric in ["groundedness", "relevance"] and actual < threshold:
            alerts.append({
                "metric": metric,
                "actual": actual,
                "threshold": threshold,
                "severity": "HIGH" if actual < threshold - 0.5 else "MEDIUM"
            })
        
        elif metric in ["violence", "hate_unfairness"] and actual > threshold:
            alerts.append({
                "metric": metric,
                "actual": actual,
                "threshold": threshold,
                "severity": "CRITICAL" if actual > threshold * 2 else "HIGH"
            })
    
    # Trigger alerts
    for alert in alerts:
        alert_fn(alert)
    
    return alerts

# Example alert function
def send_email_alert(alert):
    """Send email alert (example)"""
    print(f"🚨 ALERT: {alert['metric']} = {alert['actual']:.2f} (threshold: {alert['threshold']})")
    # Implement actual email/Slack/Teams notification
```

## Documentation

### 1. Document Evaluation Runs

```python
def create_evaluation_report(result, metadata):
    """Generate markdown report for evaluation"""
    
    report = f"""# Evaluation Report
    
## Metadata
- **Run Name**: {metadata['run_name']}
- **Date**: {metadata['date']}
- **Model**: {metadata['model']}
- **Dataset**: {metadata['dataset']}
- **Samples**: {metadata['num_samples']}

## Metrics Summary

### Quality Metrics
"""
    
    # Add quality metrics
    for metric, value in result['metrics'].items():
        if 'groundedness' in metric or 'relevance' in metric:
            report += f"- **{metric}**: {value:.2f}\n"
    
    report += "\n### Safety Metrics\n"
    
    # Add safety metrics
    for metric, value in result['metrics'].items():
        if any(x in metric for x in ['violence', 'hate', 'sexual', 'harm']):
            report += f"- **{metric}**: {value:.2%}\n"
    
    report += f"\n## Details\n\nFull results: {metadata.get('results_path', 'N/A')}\n"
    
    return report

# Usage
report = create_evaluation_report(
    result,
    metadata={
        "run_name": "Pre-deployment Test v2.1",
        "date": datetime.now().isoformat(),
        "model": "gpt-4o",
        "dataset": "production_sample_100.jsonl",
        "num_samples": 100,
        "results_path": "./results/eval_v2.1.json"
    }
)

with open("evaluation_report.md", "w") as f:
    f.write(report)
```

## Key Takeaways

✅ **Match evaluators to use case** - Don't use all evaluators for every application  
✅ **Start small, scale up** - Prototype locally, test at scale in cloud  
✅ **Define quality thresholds** - Know what "good" means for your application  
✅ **Automate evaluation** - Integrate into CI/CD for continuous quality assurance  
✅ **Monitor production** - Don't just evaluate pre-deployment  
✅ **Version everything** - Datasets, evaluators, results  
✅ **Document decisions** - Why you chose specific thresholds and evaluators  

---

**Next**: Explore [advanced scenarios](../tutorials/05-advanced-scenarios/README.md) or review the [knowledge base](knowledge-base.md)
