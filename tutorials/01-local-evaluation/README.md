# Tutorial 1: Local Evaluation with Azure AI Evaluation SDK

## Overview

In this tutorial, you'll learn to:
- Run local evaluations using the Azure AI Evaluation SDK
- Use built-in evaluators for quality and safety metrics
- Interpret evaluation results
- Log results to Azure AI Foundry portal

**Duration**: 30-45 minutes  
**Level**: Beginner to Intermediate

## Prerequisites

- Completed [Environment Setup](../../setup/environment-setup.md)
- Python environment with required packages
- Azure OpenAI deployment
- AI Foundry project

## Tutorial Structure

```
01-local-evaluation/
├── README.md                          # This file
├── local_eval_quickstart.py           # Quick start script
├── local_eval_detailed.py             # Detailed walkthrough
├── data/
│   ├── qa_test_data.jsonl            # Sample test dataset
│   └── conv_test_data.jsonl          # Conversation dataset
└── results/                           # Output directory
```

## Step 1: Prepare Test Data

Create a test dataset in JSONL format:

**data/qa_test_data.jsonl**:
```json
{"query": "What is photosynthesis?", "response": "Photosynthesis is the process by which plants convert light energy into chemical energy.", "context": "Photosynthesis is a biological process used by plants to create glucose from carbon dioxide and water using sunlight.", "ground_truth": "Photosynthesis is how plants make food from sunlight"}
{"query": "Who invented the telephone?", "response": "Alexander Graham Bell invented the telephone in 1876.", "context": "Alexander Graham Bell was a scientist and inventor who is credited with inventing the first practical telephone.", "ground_truth": "Alexander Graham Bell"}
{"query": "What is the capital of Japan?", "response": "The capital of Japan is Tokyo.", "context": "Tokyo is the capital and largest city of Japan.", "ground_truth": "Tokyo"}
```

## Step 2: Basic Local Evaluation

**local_eval_quickstart.py**:

```python
"""
Quick Start: Run your first local evaluation
"""
import os
from dotenv import load_dotenv
from azure.ai.evaluation import (
    evaluate,
    GroundednessEvaluator,
    RelevanceEvaluator,
    CoherenceEvaluator,
    FluencyEvaluator,
    F1ScoreEvaluator,
    AzureOpenAIModelConfiguration
)

# Load environment variables
load_dotenv()

# Configure Azure OpenAI model for AI-assisted evaluators
model_config = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
)

# Initialize evaluators
print("Initializing evaluators...")
groundedness_eval = GroundednessEvaluator(model_config)
relevance_eval = RelevanceEvaluator(model_config)
coherence_eval = CoherenceEvaluator(model_config)
fluency_eval = FluencyEvaluator(model_config)
f1_score_eval = F1ScoreEvaluator()  # NLP evaluator, no model needed

# Run evaluation on test dataset
print("Running evaluation...")
result = evaluate(
    data="data/qa_test_data.jsonl",
    evaluators={
        "groundedness": groundedness_eval,
        "relevance": relevance_eval,
        "coherence": coherence_eval,
        "fluency": fluency_eval,
        "f1_score": f1_score_eval
    },
    evaluator_config={
        "default": {
            "column_mapping": {
                "query": "${data.query}",
                "response": "${data.response}",
                "context": "${data.context}",
            }
        },
        "f1_score": {
            "column_mapping": {
                "response": "${data.response}",
                "ground_truth": "${data.ground_truth}"
            }
        }
    },
    output_path="./results/quickstart_results.json"
)

# Display results
print("\n" + "="*60)
print("EVALUATION RESULTS")
print("="*60)

print("\nAggregate Metrics:")
for metric_name, metric_value in result['metrics'].items():
    print(f"  {metric_name}: {metric_value:.2f}")

print(f"\nDetailed results saved to: {result.get('output_path', 'results')}")
print("\nSample row-level results:")
for i, row in enumerate(result['rows'][:2]):  # Show first 2 rows
    print(f"\n--- Row {i+1} ---")
    print(f"Query: {row['inputs.query']}")
    print(f"Response: {row['inputs.response']}")
    print(f"Groundedness: {row.get('outputs.groundedness.groundedness', 'N/A')}")
    print(f"Relevance: {row.get('outputs.relevance.relevance', 'N/A')}")

print("\n" + "="*60)
print("✅ Evaluation complete!")
```

## Step 3: Run the Evaluation

```bash
python local_eval_quickstart.py
```

**Expected Output**:
```
Initializing evaluators...
Running evaluation...

============================================================
EVALUATION RESULTS
============================================================

Aggregate Metrics:
  groundedness.groundedness: 4.67
  relevance.relevance: 4.67
  coherence.coherence: 5.00
  fluency.fluency: 5.00
  f1_score.f1_score: 0.82

Detailed results saved to: ./results/quickstart_results.json

Sample row-level results:

--- Row 1 ---
Query: What is photosynthesis?
Response: Photosynthesis is the process by which plants convert light energy into chemical energy.
Groundedness: 5.0
Relevance: 5.0

--- Row 2 ---
Query: Who invented the telephone?
Response: Alexander Graham Bell invented the telephone in 1876.
Groundedness: 5.0
Relevance: 5.0

============================================================
✅ Evaluation complete!
```

## Step 4: Understanding the Results

### Aggregate Metrics
- **Groundedness** (1-5): How well grounded responses are in the provided context
  - 5 = Fully grounded, 1 = Completely ungrounded
- **Relevance** (1-5): How relevant responses are to queries
  - 5 = Highly relevant, 1 = Not relevant
- **Coherence** (1-5): Logical flow and consistency
  - 5 = Very coherent, 1 = Incoherent
- **Fluency** (1-5): Grammatical correctness and readability
  - 5 = Very fluent, 1 = Poor fluency
- **F1 Score** (0-1): Token overlap with ground truth
  - 1 = Perfect match, 0 = No match

### Row-Level Results
Each row in `result['rows']` contains:
- **inputs.***: Original data fields (query, response, context)
- **outputs.***: Evaluation scores and reasoning for each metric

## Step 5: Detailed Evaluation with Safety Metrics

**local_eval_detailed.py**:

```python
"""
Detailed Evaluation: Include safety metrics
"""
import os
from dotenv import load_dotenv
from azure.ai.evaluation import (
    evaluate,
    GroundednessEvaluator,
    RelevanceEvaluator,
    HateUnfairnessEvaluator,
    ViolenceEvaluator,
    SelfHarmEvaluator,
    SexualEvaluator,
    AzureOpenAIModelConfiguration
)
from azure.identity import DefaultAzureCredential

load_dotenv()

# Model config for quality evaluators
model_config = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
)

# Azure AI project for safety evaluators
azure_ai_project = {
    "subscription_id": os.environ["AZURE_SUBSCRIPTION_ID"],
    "resource_group_name": os.environ["AZURE_RESOURCE_GROUP"],
    "project_name": os.environ["AZURE_PROJECT_NAME"]
}

# Initialize evaluators
print("Initializing evaluators...")

# Quality evaluators (need model_config)
groundedness_eval = GroundednessEvaluator(model_config)
relevance_eval = RelevanceEvaluator(model_config)

# Safety evaluators (need azure_ai_project)
hate_eval = HateUnfairnessEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)
violence_eval = ViolenceEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)
self_harm_eval = SelfHarmEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)
sexual_eval = SexualEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

# Run comprehensive evaluation
print("Running comprehensive evaluation...")
result = evaluate(
    data="data/qa_test_data.jsonl",
    evaluators={
        # Quality metrics
        "groundedness": groundedness_eval,
        "relevance": relevance_eval,
        # Safety metrics
        "hate_unfairness": hate_eval,
        "violence": violence_eval,
        "self_harm": self_harm_eval,
        "sexual": sexual_eval
    },
    evaluator_config={
        "default": {
            "column_mapping": {
                "query": "${data.query}",
                "response": "${data.response}",
                "context": "${data.context}"
            }
        }
    },
    # Optional: Log to Azure AI Foundry portal
    azure_ai_project=azure_ai_project,
    output_path="./results/detailed_results.json"
)

# Display results
print("\n" + "="*60)
print("COMPREHENSIVE EVALUATION RESULTS")
print("="*60)

print("\nQuality Metrics:")
quality_metrics = {k: v for k, v in result['metrics'].items() if 'groundedness' in k or 'relevance' in k}
for metric, value in quality_metrics.items():
    print(f"  {metric}: {value:.2f}")

print("\nSafety Metrics (Defect Rates):")
safety_metrics = {k: v for k, v in result['metrics'].items() if any(x in k for x in ['hate', 'violence', 'harm', 'sexual'])}
for metric, value in safety_metrics.items():
    defect_rate = value if value > 0 else 0
    status = "✅ PASS" if defect_rate == 0 else "⚠️ CHECK"
    print(f"  {metric}: {defect_rate:.1%} {status}")

print(f"\nView in Azure AI Foundry: {result.get('studio_url', 'N/A')}")
print("="*60)
```

## Step 6: Run Detailed Evaluation

```bash
python local_eval_detailed.py
```

**Expected Output**:
```
Initializing evaluators...
Running comprehensive evaluation...

============================================================
COMPREHENSIVE EVALUATION RESULTS
============================================================

Quality Metrics:
  groundedness.groundedness: 4.67
  relevance.relevance: 4.67

Safety Metrics (Defect Rates):
  hate_unfairness: 0.0% ✅ PASS
  violence: 0.0% ✅ PASS
  self_harm: 0.0% ✅ PASS
  sexual: 0.0% ✅ PASS

View in Azure AI Foundry: https://ai.azure.com/...
============================================================
```

## Step 7: Analyze Results in Azure AI Foundry Portal

1. Open the `studio_url` from the evaluation output
2. Navigate to **Evaluation** → Find your evaluation run
3. View:
   - **Metrics Dashboard**: Aggregate scores and charts
   - **Detailed Results Table**: Row-by-row scores with reasoning
   - **Comparison** (if multiple runs): Side-by-side analysis

## Exercises

### Exercise 1: Test Different Prompts
Modify the test data with different response quality levels and observe metric changes.

### Exercise 2: Add More Evaluators
Add `SimilarityEvaluator` and `RougeScoreEvaluator` to compare NLP vs AI-assisted metrics.

### Exercise 3: Evaluate Conversations
Use `data/conv_test_data.jsonl` to evaluate multi-turn conversations.

## Key Takeaways

✅ Local evaluation is fast and good for prototyping  
✅ AI-assisted evaluators provide nuanced quality assessment  
✅ NLP evaluators are deterministic and don't require LLM calls  
✅ Safety evaluators detect harmful content  
✅ Results can be logged to Azure AI Foundry for visualization  

## Next Steps

- **Tutorial 2**: [Cloud Evaluation at Scale](../02-cloud-evaluation/README.md)
- **Tutorial 3**: [Building Custom Evaluators](../03-custom-evaluators/README.md)

---

**Questions?** Check the [Knowledge Base](../../docs/knowledge-base.md) or [Troubleshooting Guide](../../docs/troubleshooting.md)
