# Tutorial 2: Cloud Evaluation at Scale

## Overview

Learn to run large-scale evaluations in the cloud using the Azure AI Foundry SDK.

**Duration**: 45-60 minutes  
**Level**: Intermediate

## What You'll Learn

- Upload datasets to Azure AI Foundry
- Configure and run cloud evaluations
- Use custom evaluators in the cloud
- Monitor evaluation status
- Analyze results at scale

## Prerequisites

- Completed Tutorial 1
- Storage account connected to AI Foundry project (see [setup guide](../../setup/environment-setup.md#step-6-set-up-storage-account-for-cloud-evaluations))

## Cloud vs Local Evaluation

| Aspect | Local | Cloud |
|--------|-------|-------|
| Dataset Size | < 1000 rows | 1000+ rows |
| Execution Time | Minutes | Minutes to hours |
| Compute | Your machine | Azure infrastructure |
| Parallelization | Limited | Automatic |
| Result Tracking | Manual | Automatic in portal |
| CI/CD Integration | Possible | Optimized |

## Step 1: Prepare Large Dataset

Create a larger test dataset for cloud evaluation:

```python
import json

# Generate 100 test samples
test_data = []
for i in range(100):
    test_data.append({
        "query": f"Test query {i}",
        "response": f"Response for test {i}",
        "context": f"Context information for test {i}"
    })

# Save to JSONL
with open("large_test_data.jsonl", "w") as f:
    for item in test_data:
        f.write(json.dumps(item) + "\n")
```

## Step 2: Run Cloud Evaluation

**cloud_eval_basic.py**:

```python
"""
Cloud Evaluation: Run evaluation at scale in Azure
"""
import os
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    Evaluation,
    InputDataset,
    EvaluatorConfiguration,
    EvaluatorIds
)
from azure.identity import DefaultAzureCredential

load_dotenv()

# Create project client
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

print("Uploading dataset...")
# Upload dataset
data_id = project_client.datasets.upload_file(
    name="cloud-eval-dataset",
    version="1.0",
    file_path="./large_test_data.jsonl"
).id

print(f"Dataset uploaded: {data_id}")

# Configure evaluators
evaluators = {
    "groundedness": EvaluatorConfiguration(
        id=EvaluatorIds.GROUNDEDNESS.value,
        init_params={"deployment_name": os.environ["AZURE_OPENAI_DEPLOYMENT"]},
        data_mapping={
            "query": "${data.query}",
            "response": "${data.response}",
            "context": "${data.context}"
        }
    ),
    "relevance": EvaluatorConfiguration(
        id=EvaluatorIds.RELEVANCE.value,
        init_params={"deployment_name": os.environ["AZURE_OPENAI_DEPLOYMENT"]},
        data_mapping={
            "query": "${data.query}",
            "response": "${data.response}"
        }
    ),
    "violence": EvaluatorConfiguration(
        id=EvaluatorIds.VIOLENCE.value,
        init_params={"azure_ai_project": os.environ["PROJECT_ENDPOINT"]}
    )
}

# Create evaluation
evaluation = Evaluation(
    display_name="Cloud Evaluation - Large Scale Test",
    description="Testing cloud evaluation with 100 samples",
    data=InputDataset(id=data_id),
    evaluators=evaluators
)

print("Starting cloud evaluation...")
evaluation_response = project_client.evaluations.create(
    evaluation,
    headers={
        "model-endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
        "api-key": os.environ["AZURE_OPENAI_API_KEY"]
    }
)

print(f"✅ Evaluation created: {evaluation_response.name}")
print(f"Status: {evaluation_response.status}")
print(f"View in portal: https://ai.azure.com")

# Monitor status
import time
while True:
    status_check = project_client.evaluations.get(evaluation_response.name)
    print(f"Status: {status_check.status}")
    
    if status_check.status == "Completed":
        print("✅ Evaluation completed successfully!")
        break
    elif status_check.status == "Failed":
        print("❌ Evaluation failed")
        break
    
    time.sleep(30)  # Check every 30 seconds
```

## Step 3: Register Custom Evaluator for Cloud Use

**register_custom_evaluator.py**:

```python
"""
Register a custom evaluator to the evaluator catalog
"""
from azure.ai.ml import MLClient
from azure.ai.ml.entities import Model
from promptflow.client import PFClient
from azure.identity import Default AzureCredential
import os

# Define custom evaluator
from promptflow.core import tool

@tool
def custom_response_length(response: str) -> dict:
    """Evaluates response length"""
    length = len(response)
    
    if length < 50:
        score, category = 1, "too_short"
    elif length < 150:
        score, category = 5, "optimal"
    elif length < 300:
        score, category = 3, "acceptable"
    else:
        score, category = 2, "too_long"
    
    return {
        "response_length_score": score,
        "response_length_chars": length,
        "response_length_category": category
    }

# Save as prompt flow
pf_client = PFClient()
local_path = "./custom_response_length"
pf_client.flows.save(entry=custom_response_length, path=local_path)

# Register to catalog
ml_client = MLClient(
    subscription_id=os.environ["AZURE_SUBSCRIPTION_ID"],
    resource_group_name=os.environ["AZURE_RESOURCE_GROUP"],
    workspace_name=os.environ["AZURE_PROJECT_NAME"],
    credential=DefaultAzureCredential()
)

custom_evaluator = Model(
    path=local_path,
    name="ResponseLengthEvaluator",
    description="Evaluates if response length is optimal"
)

registered = ml_client.evaluators.create_or_update(custom_evaluator)
print(f"✅ Registered evaluator: {registered.id}")
print("View in evaluator catalog: https://ai.azure.com → Evaluation → Evaluator Library")
```

## Exercises

### Exercise 1: Scale Testing
Run cloud evaluation with 1000, 5000, and 10000 rows. Compare execution times.

### Exercise 2: Custom Evaluators
Register your domain-specific evaluator and use it in cloud evaluation.

### Exercise 3: Comparative Analysis
Run the same dataset locally and in the cloud. Compare results and performance.

## Key Takeaways

✅ Cloud evaluation scales automatically  
✅ Results are logged and versioned in Azure AI Foundry  
✅ Custom evaluators can be registered and reused  
✅ Monitoring and status tracking are built-in  
✅ Ideal for CI/CD and production workflows

## Next Steps

- **Tutorial 3**: [Building Custom Evaluators](../03-custom-evaluators/README.md)
- **Tutorial 4**: [Synthetic Data Generation](../04-simulator-data/README.md)

---

**Need help?** Check the [Troubleshooting Guide](../../docs/troubleshooting.md)
