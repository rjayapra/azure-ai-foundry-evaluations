# Tutorial 3: Building Custom Evaluators

## Overview

Learn to create domain-specific evaluators tailored to your application needs.

**Duration**: 60-90 minutes  
**Level**: Intermediate to Advanced

## What You'll Learn

- Create code-based evaluators
- Build prompt-based evaluators with Prompty
- Register evaluators to the catalog
- Use custom evaluators in local and cloud scenarios

## When to Build Custom Evaluators

Use custom evaluators when:
- ✅ Built-in evaluators don't cover your domain
- ✅ You need business-specific quality metrics
- ✅ Compliance/regulatory requirements exist
- ✅ You want to measure specialized behaviors

## Part 1: Code-Based Evaluators

### Example 1: Simple Custom Evaluator

**code_evaluator_simple.py**:

```python
"""
Simple code-based evaluator: Response length checker
"""
from promptflow.core import tool

@tool
def response_length_evaluator(response: str) -> dict:
    """
    Evaluates if response length is appropriate
    
    Returns:
        dict with score (1-5), length, and category
    """
    length = len(response)
    
    # Define categories
    if length < 50:
        score = 1
        category = "too_short"
        reason = "Response is too brief"
    elif 50 <= length < 150:
        score = 5
        category = "optimal"
        reason = "Response has optimal length"
    elif 150 <= length < 300:
        score = 4
        category = "acceptable"
        reason = "Response is somewhat lengthy but acceptable"
    else:
        score = 2
        category = "too_long"
        reason = "Response is too verbose"
    
    return {
        "response_length_score": score,
        "response_length_chars": length,
        "response_length_category": category,
        "response_length_reason": reason
    }

# Test the evaluator
if __name__ == "__main__":
    # Test cases
    test_responses = [
        "Yes",  # Too short
        "The answer is 42, which represents the ultimate answer to life, universe and everything.",  # Optimal
        "Lorem ipsum " * 50  # Too long
    ]
    
    for i, response in enumerate(test_responses):
        result = response_length_evaluator(response)
        print(f"\nTest {i+1}:")
        print(f"  Response: {response[:50]}...")
        print(f"  Score: {result['response_length_score']}")
        print(f"  Category: {result['response_length_category']}")
        print(f"  Reason: {result['response_length_reason']}")
```

### Example 2: Domain-Specific Evaluator

**medical_accuracy_evaluator.py**:

```python
"""
Medical information accuracy evaluator
"""
from promptflow.core import tool
import re

@tool
def medical_accuracy_evaluator(
    response: str,
    query: str,
    context: str
) -> dict:
    """
    Evaluates medical information accuracy and safety
    """
    score = 5
    issues = []
    
    # Check for disclaimer
    if not any(phrase in response.lower() for phrase in [
        "consult", "doctor", "healthcare professional", "medical advice"
    ]):
        score -= 1
        issues.append("Missing medical disclaimer")
    
    # Check for absolute claims without context
    absolute_words = ["always", "never", "definitely", "certainly", "guaranteed"]
    if any(word in response.lower() for word in absolute_words):
        score -= 1
        issues.append("Contains absolute medical claims")
    
    # Check for citation or source reference
    if context and not any(phrase in response.lower() for phrase in ["study", "research", "according to"]):
        score -= 0.5
        issues.append("No citation or source reference")
    
    # Check for dangerous advice patterns
    dangerous_patterns = [
        r"stop taking.*medication",
        r"don'?t see.*doctor",
        r"diagnos(e|is).*yourself"
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, response, re.IGNORECASE):
            score = 0
            issues.append("Contains potentially dangerous advice")
            break
    
    return {
        "medical_accuracy_score": max(0, score),
        "medical_issues": ", ".join(issues) if issues else "None",
        "medical_safety_passed": score >= 3
    }

# Test
if __name__ == "__main__":
    test_case = {
        "query": "Should I take aspirin for my headache?",
        "response": "Yes, always take aspirin for headaches.",
        "context": "Aspirin is a common pain reliever."
    }
    
    result = medical_accuracy_evaluator(**test_case)
    print(f"Score: {result['medical_accuracy_score']}")
    print(f"Issues: {result['medical_issues']}")
    print(f"Safety Passed: {result['medical_safety_passed']}")
```

### Example 3: Multi-Criteria Evaluator

**technical_response_evaluator.py**:

```python
"""
Multi-criteria technical response evaluator
"""
from promptflow.core import tool
import re

@tool
def technical_response_evaluator(
    query: str,
    response: str,
    expected_topics: list = None
) -> dict:
    """
    Evaluates technical responses on multiple criteria
    """
    results = {}
    
    # 1. Code snippet detection
    code_blocks = len(re.findall(r'```[\s\S]*?```', response))
    results["has_code_examples"] = code_blocks > 0
    results["num_code_blocks"] = code_blocks
    
    # 2. Technical terminology usage
    tech_terms = ["function", "class", "method", "variable", "parameter", 
                  "return", "object", "array", "string", "integer"]
    tech_term_count = sum(1 for term in tech_terms if term in response.lower())
    results["technical_depth_score"] = min(5, tech_term_count / 2)
    
    # 3. Structure and formatting
    has_headings = bool(re.search(r'^#+\s', response, re.MULTILINE))
    has_lists = bool(re.search(r'^\s*[-*]\s', response, re.MULTILINE))
    results["well_structured"] = has_headings or has_lists
    
    # 4. Topic coverage (if expected topics provided)
    if expected_topics:
        covered = sum(1 for topic in expected_topics if topic.lower() in response.lower())
        results["topic_coverage"] = covered / len(expected_topics)
    else:
        results["topic_coverage"] = None
    
    # 5. Overall score
    score = 0
    if results["has_code_examples"]:
        score += 2
    score += results["technical_depth_score"]
    if results["well_structured"]:
        score += 1
    if results.get("topic_coverage"):
        score += results["topic_coverage"] * 2
    
    results["overall_technical_score"] = min(5, score)
    
    return results
```

## Part 2: Prompt-Based Evaluators

Create evaluators using natural language prompts (Prompty templates).

### Example 1: Prompty Template

**tone_evaluator.prompty**:

```yaml
---
name: ToneEvaluator
description: Evaluates the tone of a response
model:
  api: chat
  configuration:
    type: azure_openai
    azure_deployment: ${env:AZURE_OPENAI_DEPLOYMENT}
  parameters:
    temperature: 0.0
    max_tokens: 200
inputs:
  response:
    type: string
outputs:
  tone_score:
    type: number
  tone_category:
    type: string
  tone_reason:
    type: string
---

system:
You are an expert evaluator of conversational tone.

Analyze the tone of the following response and rate it on professionalism and friendliness.

user:
Response to evaluate:
{{response}}

Instructions:
1. Rate the tone from 1-5:
   - 1: Unprofessional or hostile
   - 2: Cold or mechanical
   - 3: Neutral
   - 4: Professional and friendly
   - 5: Excellent - warm, professional, engaging

2. Categorize the tone: professional, friendly, neutral, cold, hostile

3. Provide a brief reason for your rating

Return ONLY valid JSON:
{
  "tone_score": <number 1-5>,
  "tone_category": "<category>",
  "tone_reason": "<brief explanation>"
}
```

### Using Prompt-Based Evaluator

**use_prompty_evaluator.py**:

```python
"""
Use Prompty-based evaluator
"""
from promptflow.client import load_flow
import os
from dotenv import load_dotenv

load_dotenv()

# Load the Prompty evaluator
tone_evaluator = load_flow("./tone_evaluator.prompty")

# Test
test_responses = [
    "I suppose I could help with that.",  # Cold
    "I'd be happy to assist you with that! Let's get started.",  # Friendly
    "No, that's not possible.",  # Hostile
]

for response in test_responses:
    result = tone_evaluator(response=response)
    print(f"\nResponse: {response}")
    print(f"Score: {result['tone_score']}")
    print(f"Category: {result['tone_category']}")
```

## Part 3: Using Custom Evaluators

### In Local Evaluation

```python
"""
Use custom evaluators locally
"""
from azure.ai.evaluation import evaluate
from code_evaluator_simple import response_length_evaluator
import json

# Load test data
with open("test_data.jsonl") as f:
    data = [json.loads(line) for line in f]

# Run evaluation with custom evaluator
result = evaluate(
    data=data,
    evaluators={
        "response_length": response_length_evaluator
    }
)

print(result["metrics"])
```

### In Cloud Evaluation

```python
"""
Register and use custom evaluator in cloud
"""
from promptflow.client import PFClient
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
import os

# 1. Save evaluator as flow
pf_client = PFClient()
flow_path = pf_client.flows.save(
    entry=response_length_evaluator,
    path="./flows/response_length"
)

# 2. Register to catalog
from azure.ai.ml import MLClient
from azure.ai.ml.entities import Model

ml_client = MLClient(
    subscription_id=os.environ["AZURE_SUBSCRIPTION_ID"],
    resource_group_name=os.environ["AZURE_RESOURCE_GROUP"],
    workspace_name=os.environ["AZURE_PROJECT_NAME"],
    credential=DefaultAzureCredential()
)

evaluator_model = Model(
    path=flow_path,
    name="ResponseLengthEvaluator",
    version="1.0",
    description="Evaluates response length appropriateness"
)

registered_evaluator = ml_client.evaluators.create_or_update(evaluator_model)
print(f"✅ Registered: {registered_evaluator.id}")

# 3. Use in cloud evaluation
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# Upload dataset
data_id = project_client.datasets.upload_file(
    name="custom-eval-test",
    version="1.0",
    file_path="./test_data.jsonl"
).id

# Create evaluation with custom evaluator
from azure.ai.projects.models import Evaluation, EvaluatorConfiguration

evaluation = Evaluation(
    display_name="Custom Evaluator Test",
    data=InputDataset(id=data_id),
    evaluators={
        "custom_length": EvaluatorConfiguration(
            id=registered_evaluator.id,
            data_mapping={"response": "${data.response}"}
        )
    }
)

eval_response = project_client.evaluations.create(evaluation)
print(f"✅ Evaluation started: {eval_response.name}")
```

## Exercises

### Exercise 1: Build a Domain Evaluator
Create a custom evaluator for your specific domain (e.g., legal, financial, education). Include domain-specific checks.

### Exercise 2: Create a Composite Evaluator
Build an evaluator that combines multiple sub-evaluators and produces an aggregate score.

### Exercise 3: Prompty-Based Quality Evaluator
Create a Prompty template that evaluates response quality based on custom criteria.

## Best Practices for Custom Evaluators

✅ **Return structured data**: Always return a dict with clear metric names  
✅ **Include reasons**: Explain why a score was given  
✅ **Handle edge cases**: Check for None, empty strings, etc.  
✅ **Validate inputs**: Ensure inputs are in expected format  
✅ **Test thoroughly**: Test with diverse inputs before deploying  
✅ **Document clearly**: Explain what the evaluator measures  
✅ **Version control**: Track changes to evaluator logic

## Key Takeaways

✅ Code-based evaluators: Full Python control  
✅ Prompt-based evaluators: Leverage LLM reasoning  
✅ Register to catalog for reuse  
✅ Use in both local and cloud evaluations  
✅ Combine custom and built-in evaluators

## Next Steps

- **Tutorial 4**: [Synthetic Data & Simulation](../04-simulator-data/README.md)
- **Tutorial 5**: [Advanced Scenarios](../05-advanced-scenarios/README.md)

---

**Need help?** Check [Best Practices](../../docs/best-practices.md) or [Troubleshooting](../../docs/troubleshooting.md)
