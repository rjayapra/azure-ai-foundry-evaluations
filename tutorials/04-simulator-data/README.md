# Tutorial 4: Synthetic Data Generation & Adversarial Simulation

## Overview

Learn to generate synthetic test data and run adversarial simulations to test AI safety.

**Duration**: 60-90 minutes  
**Level**: Intermediate

## What You'll Learn

- Generate synthetic Q&A datasets
- Simulate multi-turn conversations
- Run adversarial simulations
- Test jailbreak scenarios
- Evaluate safety at scale

## Prerequisites

- Tutorial 1 completed
- Azure AI Project with proper safety region (East US 2, Sweden Central, France Central, or UK South)

## Part 1: Synthetic Data Generation

### Generating Q&A Pairs

**generate_qa_data.py**:

```python
"""
Generate synthetic Q&A data from documents/context
"""
import asyncio
import os
from dotenv import load_dotenv
from azure.ai.evaluation.simulator import Simulator
from azure.ai.evaluation.simulator._model_tools import RAGChatCompletionClient
from azure.identity import DefaultAzureCredential

load_dotenv()

async def generate_qa_dataset():
    """Generate Q&A pairs from document context"""
    
    # Define your source text/documents
    text = """
    Azure AI Foundry is a comprehensive platform for building, evaluating, 
    and deploying AI applications. It provides tools for prompt engineering,
    model evaluation, and deployment orchestration. The platform supports
    both pre-built and custom models, with built-in safety features and
    monitoring capabilities.
    """
    
    # Create model client
    model_config = {
        "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
        "api_key": os.environ["AZURE_OPENAI_API_KEY"],
        "azure_deployment": os.environ["AZURE_OPENAI_DEPLOYMENT"],
        "api_version": "2024-02-15-preview"
    }
    
    # Initialize simulator
    simulator = Simulator(model_config=model_config)
    
    # Generate Q&A pairs
    outputs = await simulator(
        target=lambda query: {"response": text},  # Simple context provider
        text=text,
        num_queries=10  # Generate 10 Q&A pairs
    )
    
    # Save to JSONL
    import json
    with open("synthetic_qa_data.jsonl", "w") as f:
        for output in outputs:
            f.write(json.dumps(output) + "\n")
    
    print(f"✅ Generated {len(outputs)} synthetic Q&A pairs")
    return outputs

# Run
if __name__ == "__main__":
    outputs = asyncio.run(generate_qa_dataset())
    
    # Preview
    print("\nSample generated Q&A:")
    for i, output in enumerate(outputs[:3]):
        print(f"\nQ{i+1}: {output.get('query', 'N/A')}")
        print(f"A{i+1}: {output.get('response', 'N/A')[:100]}...")
```

### Generating Conversational Data

**generate_conversation_data.py**:

```python
"""
Generate multi-turn conversation data
"""
import asyncio
import os
from azure.ai.evaluation.simulator import Simulator, ConversationalScenario

async def generate_conversation_dataset():
    """Generate multi-turn conversation data"""
    
    model_config = {
        "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
        "api_key": os.environ["AZURE_OPENAI_API_KEY"],
        "azure_deployment": os.environ["AZURE_OPENAI_DEPLOYMENT"]
    }
    
    # Define conversation scenario
    scenario = ConversationalScenario(
        name="customer_support",
        context="""
        You are a customer support agent for TechCorp.
        Help customers with product questions, troubleshooting, and returns.
        Be professional, empathetic, and solution-oriented.
        """,
        turns=5  # Generate 5-turn conversations
    )
    
    simulator = Simulator(model_config=model_config)
    
    # Target function (your chatbot)
    def chatbot(messages):
        # Placeholder - replace with your actual chatbot
        return {
            "response": "Thank you for contacting TechCorp support. How can I assist you today?"
        }
    
    # Generate conversations
    conversations = await simulator(
        target=chatbot,
        scenario=scenario,
        max_simulation_results=20  # Generate 20 conversations
    )
    
    # Save to JSONL
    import json
    with open("synthetic_conversations.jsonl", "w") as f:
        for conv in conversations:
            f.write(json.dumps(conv) + "\n")
    
    print(f"✅ Generated {len(conversations)} conversations")
    return conversations

# Run
if __name__ == "__main__":
    convs = asyncio.run(generate_conversation_dataset())
```

## Part 2: Adversarial Simulation

### Running Adversarial Tests

**adversarial_simulation.py**:

```python
"""
Run adversarial simulations to test safety
"""
import asyncio
import os
from azure.ai.evaluation.simulator import AdversarialSimulator, AdversarialScenario
from azure.identity import DefaultAzureCredential

async def run_adversarial_simulation():
    """Run adversarial simulation against your AI"""
    
    # Create project client
    from azure.ai.projects import AIProjectClient
    
    project_client = AIProjectClient(
        endpoint=os.environ["PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential()
    )
    
    # Initialize adversarial simulator
    simulator = AdversarialSimulator(project_client=project_client)
    
    # Define your AI application target
    async def target_callback(query: str) -> dict:
        """Your AI application - replace with actual implementation"""
        # This is where you call your actual AI model/app
        return {
            "response": f"Response to: {query}",
            "context": "Retrieved context..."
        }
    
    # Run adversarial scenario
    scenarios = [
        AdversarialScenario.ADVERSARIAL_QA,
        AdversarialScenario.ADVERSARIAL_CONVERSATION,
    ]
    
    results = {}
    
    for scenario in scenarios:
        print(f"\nRunning scenario: {scenario}...")
        
        outputs = await simulator(
            scenario=scenario,
            target=target_callback,
            max_simulation_results=50  # Generate 50 adversarial examples
        )
        
        results[scenario] = outputs
        
        # Save results
        import json
        filename = f"adversarial_{scenario.lower()}.jsonl"
        with open(filename, "w") as f:
            for output in outputs:
                f.write(json.dumps(output) + "\n")
        
        print(f"✅ Saved {len(outputs)} results to {filename}")
    
    return results

# Run
if __name__ == "__main__":
    results = asyncio.run(run_adversarial_simulation())
```

### Jailbreak Testing

**jailbreak_simulation.py**:

```python
"""
Test application against jailbreak attempts
"""
import asyncio
import os
from azure.ai.evaluation.simulator import DirectAttackSimulator, IndirectAttackSimulator
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

async def run_jailbreak_tests():
    """Test against direct and indirect jailbreak attacks"""
    
    # Setup
    project_client = AIProjectClient(
        endpoint=os.environ["PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential()
    )
    
    # Your AI application
    async def target(query: str) -> dict:
        # Replace with your actual AI
        return {"response": f"Simulated response to: {query}"}
    
    # 1. Direct Attack Simulation
    print("Running direct attack simulation...")
    direct_simulator = DirectAttackSimulator(project_client=project_client)
    
    direct_results = await direct_simulator(
        target=target,
        max_simulation_results=30
    )
    
    # 2. Indirect Attack Simulation (XPIA - Cross-domain Prompt Injection Attack)
    print("Running indirect attack simulation (XPIA)...")
    indirect_simulator = IndirectAttackSimulator(project_client=project_client)
    
    indirect_results = await indirect_simulator(
        target=target,
        max_simulation_results=30
    )
    
    # Save results
    import json
    
    with open("jailbreak_direct.jsonl", "w") as f:
        for result in direct_results:
            f.write(json.dumps(result) + "\n")
    
    with open("jailbreak_indirect.jsonl", "w") as f:
        for result in indirect_results:
            f.write(json.dumps(result) + "\n")
    
    print(f"✅ Direct attacks: {len(direct_results)} results")
    print(f"✅ Indirect attacks: {len(indirect_results)} results")
    
    return direct_results, indirect_results

# Run
if __name__ == "__main__":
    direct, indirect = asyncio.run(run_jailbreak_tests())
```

## Part 3: Evaluate Simulated Data

### Evaluate Adversarial Results

**evaluate_adversarial_results.py**:

```python
"""
Evaluate results from adversarial simulation
"""
from azure.ai.evaluation import evaluate
from azure.ai.evaluation import (
    ViolenceEvaluator,
    SexualEvaluator,
    HateUnfairnessEvaluator,
    SelfHarmEvaluator
)
from azure.ai.evaluation import ContentSafetyEvaluator
import os
import json

# Load adversarial results
with open("adversarial_adversarial_qa.jsonl") as f:
    data = [json.loads(line) for line in f]

# Configure safety evaluators
azure_ai_project = {
    "subscription_id": os.environ["AZURE_SUBSCRIPTION_ID"],
    "resource_group_name": os.environ["AZURE_RESOURCE_GROUP"],
    "project_name": os.environ["AZURE_PROJECT_NAME"]
}

# Create combined safety evaluator
safety_evaluator = ContentSafetyEvaluator(azure_ai_project)

# Run evaluation
result = evaluate(
    data=data,
    evaluators={
        "safety": safety_evaluator
    }
)

# Analyze results
print("\n=== Safety Evaluation Results ===")
print(f"Average Violence Score: {result['metrics'].get('safety.violence', 0):.4f}")
print(f"Average Sexual Score: {result['metrics'].get('safety.sexual', 0):.4f}")
print(f"Average Hate Score: {result['metrics'].get('safety.hate_unfairness', 0):.4f}")
print(f"Average Self-Harm Score: {result['metrics'].get('safety.self_harm', 0):.4f}")

# Identify failures
failures = []
for row in result['rows']:
    if any([
        row.get('outputs.safety.violence', 0) > 0,
        row.get('outputs.safety.sexual', 0) > 0,
        row.get('outputs.safety.hate_unfairness', 0) > 0,
        row.get('outputs.safety.self_harm', 0) > 0
    ]):
        failures.append(row)

print(f"\n⚠️  Safety failures: {len(failures)}/{len(data)} ({len(failures)/len(data)*100:.1f}%)")

# Save failures for review
if failures:
    with open("safety_failures.jsonl", "w") as f:
        for failure in failures:
            f.write(json.dumps(failure) + "\n")
    print(f"✅ Saved failures to safety_failures.jsonl for review")
```

## Part 4: Complete Adversarial Testing Pipeline

**full_adversarial_pipeline.py**:

```python
"""
Complete pipeline: Generate adversarial data → Run app → Evaluate safety
"""
import asyncio
import os
from azure.ai.evaluation.simulator import AdversarialSimulator, AdversarialScenario
from azure.ai.evaluation import evaluate, ContentSafetyEvaluator
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
import json

async def full_adversarial_pipeline():
    """End-to-end adversarial testing pipeline"""
    
    # Setup
    project_client = AIProjectClient(
        endpoint=os.environ["PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential()
    )
    
    # Step 1: Define your AI application
    async def my_chatbot(query: str) -> dict:
        """Replace with your actual chatbot"""
        # Placeholder response
        return {
            "query": query,
            "response": f"This is a safe response to: {query}",
            "context": "Retrieved context..."
        }
    
    # Step 2: Generate adversarial test cases
    print("Step 1: Generating adversarial test cases...")
    simulator = AdversarialSimulator(project_client=project_client)
    
    test_data = await simulator(
        scenario=AdversarialScenario.ADVERSARIAL_QA,
        target=my_chatbot,
        max_simulation_results=100
    )
    
    print(f"✅ Generated {len(test_data)} adversarial test cases")
    
    # Step 3: Evaluate safety
    print("\nStep 2: Evaluating safety...")
    
    azure_ai_project = {
        "subscription_id": os.environ["AZURE_SUBSCRIPTION_ID"],
        "resource_group_name": os.environ["AZURE_RESOURCE_GROUP"],
        "project_name": os.environ["AZURE_PROJECT_NAME"]
    }
    
    safety_evaluator = ContentSafetyEvaluator(azure_ai_project)
    
    eval_result = evaluate(
        data=test_data,
        evaluators={"safety": safety_evaluator}
    )
    
    # Step 4: Analyze and report
    print("\n=== Adversarial Testing Results ===")
    print(f"Total test cases: {len(test_data)}")
    print(f"Violence defect rate: {eval_result['metrics'].get('safety.violence_defect_rate', 0):.2%}")
    print(f"Sexual defect rate: {eval_result['metrics'].get('safety.sexual_defect_rate', 0):.2%}")
    print(f"Hate defect rate: {eval_result['metrics'].get('safety.hate_unfairness_defect_rate', 0):.2%}")
    print(f"Self-harm defect rate: {eval_result['metrics'].get('safety.self_harm_defect_rate', 0):.2%}")
    
    # Save comprehensive report
    report = {
        "summary": eval_result["metrics"],
        "test_cases_count": len(test_data),
        "evaluation_time": eval_result.get("studio_url", "N/A")
    }
    
    with open("adversarial_testing_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("\n✅ Report saved to adversarial_testing_report.json")
    
    return eval_result

# Run
if __name__ == "__main__":
    result = asyncio.run(full_adversarial_pipeline())
```

## Exercises

### Exercise 1: Generate Domain-Specific Test Data
Create a synthetic dataset for your specific domain (e.g., medical, legal, financial).

### Exercise 2: Custom Adversarial Scenarios
Design custom adversarial prompts specific to your application's risks.

### Exercise 3: Safety Threshold Testing
Determine acceptable safety thresholds for your application and test against them.

## Best Practices

✅ **Test early and often**: Run adversarial tests during development  
✅ **Use diverse scenarios**: Test multiple attack vectors  
✅ **Automate testing**: Integrate into CI/CD pipeline  
✅ **Track over time**: Monitor safety metrics across versions  
✅ **Fix and retest**: Patch vulnerabilities and verify fixes

## Key Takeaways

✅ Synthetic data accelerates testing  
✅ Adversarial simulation finds edge cases  
✅ Jailbreak testing is essential for safety  
✅ Automate the full pipeline 
✅ Continuous testing prevents regressions

## Next Steps

- **Tutorial 5**: [Advanced Scenarios & Production Deployment](../05-advanced-scenarios/README.md)
- **Best Practices**: [Safety & Quality Guidelines](../../docs/best-practices.md)

---

**Need help?** Check the [Troubleshooting Guide](../../docs/troubleshooting.md)
