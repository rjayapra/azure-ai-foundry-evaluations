# Samples Directory

This directory contains ready-to-use code samples demonstrating various evaluation patterns and techniques.

## Directory Structure

```
samples/
├── code-based-evaluators/     # Custom code-based evaluator examples
│   ├── response_length_evaluator.py
│   └── technical_response_evaluator.py
├── prompt-based-evaluators/   # Prompty template examples
│   └── tone_evaluator.prompty
├── datasets/                  # Sample test datasets
│   ├── qa_samples.jsonl
│   ├── conversation_samples.jsonl
│   └── rag_samples.jsonl
└── notebooks/                 # Jupyter notebooks for interactive exploration
    └── evaluation_walkthrough.ipynb
```

## Code-Based Evaluators

### response_length_evaluator.py
Simple custom evaluator that checks if responses are an appropriate length.

**Use case**: Ensure responses aren't too brief or too verbose

**How to use**:
```python
from response_length_evaluator import response_length_evaluator

result = response_length_evaluator(response="Your AI response here")
print(f"Score: {result['response_length_score']}/5")
```

### technical_response_evaluator.py
Multi-criteria evaluator for technical documentation and code-related responses.

**Use case**: Evaluate technical content quality

**Features**:
- Code snippet detection
- Technical terminology usage
- Structure and formatting
- Topic coverage

**How to use**:
```python
from technical_response_evaluator import technical_response_evaluator

result = technical_response_evaluator(
    query="How do I sort a list?",
    response="...",
    expected_topics="sort,list,python"
)
print(f"Technical Score: {result['overall_technical_score']}/5")
```

## Prompt-Based Evaluators

### tone_evaluator.prompty
LLM-based evaluator that assesses conversation tone and professionalism.

**Use case**: Ensure AI responses maintain appropriate tone

**How to use**:
```python
from promptflow.client import load_flow

tone_evaluator = load_flow("samples/prompt-based-evaluators/tone_evaluator.prompty")
result = tone_evaluator(response="Your AI response here")
print(f"Tone: {result['tone_category']} ({result['tone_score']}/5)")
```

## Datasets

### qa_samples.jsonl
Sample Q&A test data for basic evaluation.

**Format**:
```json
{"query": "...", "response": "...", "context": "...", "ground_truth": "..."}
```

### conversation_samples.jsonl
Multi-turn conversation data for chatbot evaluation.

**Format**:
```json
{"messages": [...], "expected_outcome": "..."}
```

### rag_samples.jsonl
RAG-specific test data with retrieval context.

**Format**:
```json
{"query": "...", "response": "...", "context": "...", "documents": [...], "ground_truth": "..."}
```

## Getting Started

### 1. Quick Test of Custom Evaluator

```bash
cd samples/code-based-evaluators
python response_length_evaluator.py
```

### 2. Use in Your Evaluation

```python
from azure.ai.evaluation import evaluate
from samples.code_based_evaluators.response_length_evaluator import response_length_evaluator
import json

# Load your data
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

### 3. Combine Multiple Evaluators

```python
from azure.ai.evaluation import evaluate, GroundednessEvaluator
from samples.code_based_evaluators.response_length_evaluator import response_length_evaluator
from samples.code_based_evaluators.technical_response_evaluator import technical_response_evaluator

# Combine built-in and custom evaluators
result = evaluate(
    data=data,
    evaluators={
        "groundedness": GroundednessEvaluator(model_config),
        "response_length": response_length_evaluator,
        "technical_quality": technical_response_evaluator
    }
)
```

## Customization Tips

### Modify Existing Evaluators

1. **Change scoring logic**: Edit the score calculation in the evaluator function
2. **Add new criteria**: Add additional checks and include in return dict
3. **Adjust thresholds**: Modify the threshold values to match your requirements

### Create New Evaluators

1. Copy an existing evaluator as a template
2. Define your evaluation logic
3. Return a dict with metric names and values
4. Test with diverse inputs
5. Document the purpose and usage

## Best Practices

✅ **Test evaluators independently**: Run `python evaluator.py` to test before using in pipeline  
✅ **Use descriptive metric names**: Make results easy to understand  
✅ **Include explanations**: Add `_reason` fields to explain scores  
✅ **Handle edge cases**: Check for None, empty strings, etc.  
✅ **Version your evaluators**: Track changes to evaluation logic

## Next Steps

- **Learn more**: Check the [tutorials](../tutorials/) for detailed walkthroughs
- **Production ready**: Use [templates](../templates/) for deployment-ready code
- **Contribute**: Share your custom evaluators with the community!

---

**Need help?** See the [Knowledge Base](../docs/knowledge-base.md) or [Best Practices](../docs/best-practices.md)
