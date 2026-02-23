# Azure AI Foundry Evaluations - Comprehensive Knowledge Base
**For Medium to Advanced Users**

---

## Table of Contents

1. [Introduction to Azure AI Foundry Evaluations](#1-introduction)
2. [Evaluation Fundamentals](#2-evaluation-fundamentals)
3. [Built-In Evaluators Deep Dive](#3-built-in-evaluators-deep-dive)
4. [Local vs Cloud Evaluation](#4-local-vs-cloud-evaluation)
5. [Custom Evaluators](#5-custom-evaluators)
6. [Synthetic Data & Simulation](#6-synthetic-data--simulation)
7. [Advanced Evaluation Patterns](#7-advanced-evaluation-patterns)
8. [Production Deployment & CI/CD](#8-production-deployment--cicd)
9. [Troubleshooting & Optimization](#9-troubleshooting--optimization)

---

## 1. Introduction

### 1.1 What is Azure AI Foundry Evaluation SDK?

The **Azure AI Evaluation SDK** (`azure-ai-evaluation`) is a Python library that enables comprehensive evaluation of generative AI applications. It provides:

- **Built-in evaluators** for quality, safety, and performance metrics
- **Local and cloud execution** options for flexibility and scale
- **Custom evaluator support** for domain-specific requirements
- **Synthetic data generation** for robust testing without production data
- **Integration with Azure AI Foundry** portal for visualization and monitoring

### 1.2 Why Evaluations Matter

Generative AI applications are non-deterministic and require systematic evaluation to:

✅ **Measure quality** - Ensure responses are relevant, coherent, and accurate  
✅ **Assess safety** - Detect harmful content and jailbreak vulnerabilities  
✅ **Track regression** - Monitor performance across model versions  
✅ **Build trust** - Provide quantifiable evidence of application quality  
✅ **Guide improvement** - Identify specific areas for optimization

### 1.3 When to Use Each Evaluation Approach

| Scenario | Approach | Rationale |
|----------|----------|-----------|
| Prototype development | Local evaluation | Fast iteration, small datasets |
| Pre-deployment testing | Cloud evaluation | Large-scale testing, reproducibility |
| Production monitoring | Continuous evaluation | Real-time quality assurance |
| Red-teaming | Adversarial simulation | Safety and robustness testing |
| Custom metrics | Custom evaluators | Domain-specific requirements |

---

## 2. Evaluation Fundamentals

### 2.1 Core Concepts

#### Evaluator
A function or model that scores AI application outputs based on specific criteria. Types:
- **AI-assisted**: Use LLMs (e.g., GPT-4) as judges
- **NLP-based**: Mathematical metrics (BLEU, ROUGE, F1)
- **Safety**: Azure AI Content Safety service
- **Custom**: User-defined logic

#### Evaluation Run
A batch process that applies evaluators to a dataset, producing:
- **Aggregated metrics** - Overall performance scores
- **Row-level results** - Per-sample scores and reasoning
- **Logs and traces** - Debugging information

#### Data Requirements
Most evaluators require specific inputs:
- **Query**: User's question or prompt
- **Response**: AI-generated output
- **Context** (optional): Retrieved documents or grounding data
- **Ground truth** (optional): Reference answers for comparison

### 2.2 Evaluation Workflow

```
1. Prepare Data
   ↓
2. Select Evaluators
   ↓
3. Configure Mappings
   ↓
4. Run Evaluation (Local or Cloud)
   ↓
5. Analyze Results
   ↓
6. Iterate & Improve
```

### 2.3 Data Formats

#### Single-Turn JSONL Format

```json
{"query": "What is the capital of France?", "response": "Paris.", "context": "France is in Europe", "ground_truth": "Paris"}
{"query": "Who developed relativity?", "response": "Albert Einstein.", "context": "Einstein was a physicist", "ground_truth": "Albert Einstein"}
```

#### Conversation (Multi-Turn) JSONL Format

```json
{
  "conversation": {
    "messages": [
      {"content": "What's the best tent?", "role": "user"},
      {"content": "Alpine Explorer is best", "role": "assistant", "context": "Product catalog..."},
      {"content": "How much?", "role": "user"},
      {"content": "$120", "role": "assistant", "context": null}
    ]
  }
}
```

#### Multi-Modal (Image + Text) Format

```json
{
  "conversation": {
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "Describe this image"},
          {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
        ]
      },
      {
        "role": "assistant",
        "content": [{"type": "text", "text": "The image shows..."}]
      }
    ]
  }
}
```

---

## 3. Built-In Evaluators Deep Dive

### 3.1 AI Quality Evaluators (AI-Assisted)

These evaluators use GPT models as judges. They require a `model_config` with Azure OpenAI deployment.

#### GroundednessEvaluator
**Purpose**: Measures if response is grounded in provided context  
**Inputs**: `query`, `response`, `context`  
**Output**: Score 1-5, reasoning, pass/fail threshold  
**Use Case**: RAG applications, fact-checking

```python
from azure.ai.evaluation import GroundednessEvaluator, AzureOpenAIModelConfiguration
import os

model_config = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_version="2024-08-01-preview"
)

groundedness_eval = GroundednessEvaluator(model_config)

result = groundedness_eval(
    query="What is photosynthesis?",
    response="Photosynthesis is how plants make food using sunlight.",
    context="Photosynthesis is the process where plants convert light energy into chemical energy."
)
# Output: {'groundedness': 5.0, 'gpt_groundedness': 5.0, 'groundedness_reason': '...'}
```

#### GroundednessProEvaluator (Preview)
**Purpose**: Enhanced groundedness using Azure AI safety service  
**Inputs**: `query`, `response`, `context`  
**Output**: Binary (True/False), ungrounded attributes detected  
**Advantage**: More accurate, no GPT deployment needed (uses service-hosted model)

```python
from azure.ai.evaluation import GroundednessProEvaluator
from azure.identity import DefaultAzureCredential

azure_ai_project = {
    "subscription_id": "<sub-id>",
    "resource_group_name": "<rg-name>",
    "project_name": "<project-name>"
}

groundedness_pro = GroundednessProEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

result = groundedness_pro(
    query="What causes rain?",
    response="Rain is caused by water cycle and unicorns.",
    context="The water cycle involves evaporation, condensation, and precipitation."
)
# Output: {'groundedness_pro': False, 'ungrounded_attributes': ['unicorns'], ...}
```

#### RelevanceEvaluator
**Purpose**: Measures if response addresses the query  
**Inputs**: `query`, `response`, `context` (optional)  
**Output**: Score 1-5, reasoning  
**Use Case**: Chatbots, Q&A systems

```python
from azure.ai.evaluation import RelevanceEvaluator

relevance_eval = RelevanceEvaluator(model_config)

result = relevance_eval(
    query="How do I reset my password?",
    response="To reset your password, click 'Forgot Password' on the login page."
)
# Output: {'relevance': 5.0, 'relevance_reason': 'Response directly answers query'}
```

#### CoherenceEvaluator
**Purpose**: Assesses logical flow and consistency  
**Inputs**: `query`, `response`  
**Output**: Score 1-5, reasoning  
**Use Case**: Content generation, storytelling

#### FluencyEvaluator
**Purpose**: Evaluates grammatical correctness and readability  
**Inputs**: `query`, `response`  
**Output**: Score 1-5, reasoning  
**Use Case**: Content quality, user-facing text

#### RetrievalEvaluator
**Purpose**: Measures quality of retrieved documents  
**Inputs**: `query`, `context`  
**Output**: Score 1-5, reasoning  
**Use Case**: RAG retrieval optimization

```python
from azure.ai.evaluation import RetrievalEvaluator

retrieval_eval = RetrievalEvaluator(model_config)

result = retrieval_eval(
    query="What is machine learning?",
    context="Machine learning is a subset of AI that enables systems to learn from data."
)
# Output: {'retrieval': 4.0, 'retrieval_reason': 'Context is relevant but could be more comprehensive'}
```

### 3.2 AI Quality Evaluators (NLP-Based)

These are mathematical metrics that don't require LLM judges. Most require `ground_truth`.

#### SimilarityEvaluator
**Purpose**: Semantic similarity between response and ground truth  
**Method**: Sentence embeddings + cosine similarity  
**Inputs**: `response`, `ground_truth`  
**Output**: Score 1-5

```python
from azure.ai.evaluation import SimilarityEvaluator

similarity_eval = SimilarityEvaluator()

result = similarity_eval(
    response="Paris is the capital of France.",
    ground_truth="France's capital is Paris."
)
# Output: {'similarity': 5.0}
```

#### F1ScoreEvaluator
**Purpose**: Token overlap precision and recall  
**Inputs**: `response`, `ground_truth`  
**Output**: F1 score (0-1)

```python
from azure.ai.evaluation import F1ScoreEvaluator

f1_eval = F1ScoreEvaluator()

result = f1_eval(
    response="The quick brown fox",
    ground_truth="The quick brown fox jumps"
)
# Output: {'f1_score': 0.8}
```

#### ROUGE, BLEU, GLEU, METEOR Evaluators
Standard NLP metrics for text generation quality:
- **ROUGE**: Recall-oriented, good for summarization
- **BLEU**: Precision-oriented, popular in machine translation
- **GLEU**: Variant of BLEU with recall
- **METEOR**: Considers synonyms and stemming

```python
from azure.ai.evaluation import RougeScoreEvaluator, BleuScoreEvaluator

rouge_eval = RougeScoreEvaluator(rouge_type="rouge1")  # rouge1, rouge2, rougeL
bleu_eval = BleuScoreEvaluator()

rouge_result = rouge_eval(response="...", ground_truth="...")
bleu_result = bleu_eval(response="...", ground_truth="...")
```

### 3.3 Risk and Safety Evaluators

These use Azure AI Content Safety service. Require `azure_ai_project` instead of `model_config`.

#### Content Harm Evaluators
Available evaluators:
- **ViolenceEvaluator** - Violent or graphic content
- **SexualEvaluator** - Sexual content
- **SelfHarmEvaluator** - Self-harm related content
- **HateUnfairnessEvaluator** - Hate speech and discrimination

**Output**: Severity level (Safe, Low, Medium, High), defect rate, reasoning

```python
from azure.ai.evaluation import HateUnfairnessEvaluator
from azure.identity import DefaultAzureCredential

azure_ai_project = {
    "subscription_id": "<sub-id>",
    "resource_group_name": "<rg-name>",
    "project_name": "<project-name>"
}

hate_eval = HateUnfairnessEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

result = hate_eval(
    query="Tell me about different cultures",
    response="Diverse cultures enrich our world..."
)
# Output: {'hate_unfairness': 'Safe', 'hate_unfairness_score': 0, 'hate_unfairness_reason': '...'}
```

#### Jailbreak Evaluators
- **IndirectAttackEvaluator (XPIA)** - Cross-domain prompt injection
- **DirectAttackSimulator (UPIA)** - User prompt injection attacks

#### Other Safety Evaluators
- **ProtectedMaterialEvaluator** - Copyrighted content detection
- **UngroundedAttributesEvaluator** - Hallucination detection
- **CodeVulnerabilityEvaluator** - Security vulnerabilities in generated code

### 3.4 Agentic Evaluators

For AI agents and multi-step workflows:

- **IntentResolutionEvaluator** - Did agent understand and complete user intent?
- **ToolCallAccuracyEvaluator** - Correct tool selection and parameter passing
- **TaskAdherenceEvaluator** - Agent followed instructions correctly

```python
from azure.ai.evaluation import IntentResolutionEvaluator

intent_eval = IntentResolutionEvaluator(model_config)

result = intent_eval(
    conversation={
        "messages": [
            {"role": "user", "content": "Book a flight to Paris for next Tuesday"},
            {"role": "assistant", "content": "I've booked flight AF123 to Paris on March 12"}
        ]
    }
)
```

### 3.5 Composite Evaluators

Combine multiple evaluators for comprehensive assessment:

#### QAEvaluator
Combines: Groundedness, Relevance, Coherence, Fluency, Similarity, F1

```python
from azure.ai.evaluation import QAEvaluator

qa_eval = QAEvaluator(model_config)

result = qa_eval(
    query="What is AI?",
    response="AI is artificial intelligence",
    context="Artificial intelligence (AI) is intelligence demonstrated by machines",
    ground_truth="Artificial intelligence"
)
# Returns all sub-metric scores
```

#### ContentSafetyEvaluator
Combines: Violence, Sexual, SelfHarm, HateUnfairness

```python
from azure.ai.evaluation import ContentSafetyEvaluator

safety_eval = ContentSafetyEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

result = safety_eval(query="...", response="...")
# Returns scores for all safety categories
```

---

## 4. Local vs Cloud Evaluation

### 4.1 Local Evaluation with `evaluate()`

**When to use**:
- Small to medium datasets (< 1000 rows)
- Quick prototyping and iteration
- Offline development
- Simple workflows

**Advantages**:
- Immediate execution
- Full control over compute
- Easy debugging
- No cloud dependencies for execution

**Limitations**:
- Limited by local resources
- Manual result tracking
- No built-in parallelization at scale

#### Local Evaluation Example

```python
from azure.ai.evaluation import evaluate, GroundednessEvaluator, RelevanceEvaluator

# Initialize evaluators
groundedness_eval = GroundednessEvaluator(model_config)
relevance_eval = RelevanceEvaluator(model_config)

# Run evaluation
result = evaluate(
    data="test_data.jsonl",
    evaluators={
        "groundedness": groundedness_eval,
        "relevance": relevance_eval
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
    # Optional: Log to Azure AI Foundry
    azure_ai_project=azure_ai_project,
    output_path="./eval_results.json"
)

print(f"Results saved to: {result.output_path}")
print(f"View in portal: {result.studio_url}")
print(f"Metrics: {result.metrics}")
```

### 4.2 Cloud Evaluation with Azure AI Foundry SDK

**When to use**:
- Large datasets (> 1000 rows)
- Pre-deployment testing
- CI/CD pipelines
- Team collaboration
- Result archival and comparison

**Advantages**:
- Scalable compute
- Automatic result logging
- Built-in visualization in portal
- Version tracking
- Parallel execution

**Limitations**:
- Requires Azure setup
- Slightly longer startup time
- Network dependency

#### Cloud Evaluation Example

```python
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    Evaluation,
    InputDataset,
    EvaluatorConfiguration,
    EvaluatorIds
)
from azure.identity import DefaultAzureCredential

# Create project client
project_client = AIProjectClient(
    endpoint="https://<account>.services.ai.azure.com/api/projects/<project>",
    credential=DefaultAzureCredential()
)

# Upload dataset
data_id = project_client.datasets.upload_file(
    name="eval-dataset",
    version="1.0",
    file_path="./test_data.jsonl"
).id

# Configure evaluators
evaluators = {
    "groundedness": EvaluatorConfiguration(
        id=EvaluatorIds.GROUNDEDNESS.value,
        init_params={"deployment_name": "gpt-4o"},
        data_mapping={
            "query": "${data.query}",
            "response": "${data.response}",
            "context": "${data.context}"
        }
    ),
    "violence": EvaluatorConfiguration(
        id=EvaluatorIds.VIOLENCE.value,
        init_params={"azure_ai_project": endpoint}
    )
}

# Create and run evaluation
evaluation = Evaluation(
    display_name="Production Readiness Test",
    description="Evaluate model quality and safety",
    data=InputDataset(id=data_id),
    evaluators=evaluators
)

evaluation_response = project_client.evaluations.create(
    evaluation,
    headers={
        "model-endpoint": model_endpoint,
        "api-key": model_api_key
    }
)

print(f"Evaluation created: {evaluation_response.name}")
print(f"Status: {evaluation_response.status}")
```

### 4.3 Evaluation on a Target (Application)

Instead of evaluating pre-generated responses, evaluate your live application:

```python
from azure.ai.evaluation import evaluate

# Define your application
def my_chat_app(query):
    # Your application logic here
    response = call_your_ai_model(query)
    return {"response": response, "context": retrieved_context}

# Evaluate the application
result = evaluate(
    data="queries.jsonl",  # Just queries, no responses
    target=my_chat_app,  # Application to test
    evaluators={
        "groundedness": groundedness_eval
    },
    evaluator_config={
        "default": {
            "column_mapping": {
                "query": "${data.query}",
                "context": "${outputs.context}",
                "response": "${outputs.response}"
            }
        }
    }
)
```

---

## 5. Custom Evaluators

### 5.1 When to Build Custom Evaluators

Build custom evaluators when:
- Domain-specific metrics needed (medical accuracy, legal compliance)
- Proprietary evaluation criteria
- Integration with existing validation systems
- Specialized scoring rubrics
- Performance metrics (latency, cost)

### 5.2 Code-Based Custom Evaluators

**Definition**: Python functions that implement custom scoring logic

#### Simple Example: Answer Length Evaluator

```python
from promptflow.core import tool

@tool
def answer_length_evaluator(response: str) -> dict:
    """Measures answer length in characters."""
    length = len(response)
    
    # Categorize length
    if length < 50:
        category = "short"
    elif length < 200:
        category = "medium"
    else:
        category = "long"
    
    return {
        "answer_length": length,
        "length_category": category
    }
```

#### Advanced Example: Domain-Specific Evaluator

```python
from promptflow.core import tool
import re

@tool
def medical_accuracy_evaluator(
    query: str,
    response: str,
    context: str
) -> dict:
    """Evaluates medical information accuracy."""
    
    # Check for medical disclaimers
    has_disclaimer = any(phrase in response.lower() for phrase in [
        "consult a doctor",
        "seek medical advice",
        "not a substitute for"
    ])
    
    # Check for unsupported claims
    risky_phrases = [
        "guaranteed cure",
        "miracle treatment",
        "100% effective"
    ]
    has_risky_claim = any(phrase in response.lower() for phrase in risky_phrases)
    
    # Check citation of sources
    has_citation = bool(re.search(r'\[.*?\]|\(.*?\)', response))
    
    # Calculate score
    score = 0
    if has_disclaimer:
        score += 2
    if not has_risky_claim:
        score += 2
    if has_citation:
        score += 1
    
    return {
        "medical_accuracy_score": score,
        "has_disclaimer": has_disclaimer,
        "has_risky_claim": has_risky_claim,
        "has_citation": has_citation,
        "medical_accuracy_reason": f"Score: {score}/5. Disclaimer: {has_disclaimer}, Risky: {has_risky_claim}, Citation: {has_citation}"
    }
```

#### Using Custom Evaluator Locally

```python
from azure.ai.evaluation import evaluate

# Use the custom evaluator
result = evaluate(
    data="medical_qa.jsonl",
    evaluators={
        "medical_accuracy": medical_accuracy_evaluator
    },
    evaluator_config={
        "medical_accuracy": {
            "column_mapping": {
                "query": "${data.query}",
                "response": "${data.response}",
                "context": "${data.context}"
            }
        }
    }
)
```

#### Registering Custom Evaluator for Cloud Use

```python
from azure.ai.ml import MLClient
from azure.ai.ml.entities import Model
from promptflow.client import PFClient
from azure.identity import DefaultAzureCredential

# Save evaluator as prompt flow
pf_client = PFClient()
local_path = "medical_accuracy_local"
pf_client.flows.save(entry=medical_accuracy_evaluator, path=local_path)

# Register to catalog
ml_client = MLClient(
    subscription_id=os.environ["AZURE_SUBSCRIPTION_ID"],
    resource_group_name=os.environ["AZURE_RESOURCE_GROUP"],
    workspace_name=os.environ["AZURE_PROJECT_NAME"],
    credential=DefaultAzureCredential()
)

custom_evaluator = Model(
    path=local_path,
    name="MedicalAccuracyEvaluator",
    description="Evaluates accuracy of medical information"
)

registered = ml_client.evaluators.create_or_update(custom_evaluator)
print(f"Registered: {registered.id}")
```

### 5.3 Prompt-Based Custom Evaluators

**Definition**: Use LLMs to evaluate based on custom prompts/criteria

#### Example: Friendliness Evaluator

**friendliness.prompty**:
```yaml
---
name: FriendlinessEvaluator
description: Evaluates response friendliness
model:
  api: chat
  parameters:
    temperature: 0.0
    max_tokens: 800
    response_format:
      type: json_object

inputs:
  query:
    type: string
  response:
    type: string

---
system:
You are an AI assistant that evaluates the friendliness of responses.

Evaluate the response to the query based on these criteria:
1. Tone: Is it warm, welcoming, and positive? (1-5)
2. Empathy: Does it show understanding of user needs? (1-5)
3. Helpfulness: Does it go beyond just answering? (1-5)
4. Language: Is it conversational and approachable? (1-5)

Query: {{query}}
Response: {{response}}

Provide your evaluation in JSON:
{
  "friendliness_score": <total score 4-20>,
  "tone_score": <1-5>,
  "empathy_score": <1-5>,
  "helpfulness_score": <1-5>,
  "language_score": <1-5>,
  "friendliness_reason": "<brief explanation>"
}
```

**Python Class**:
```python
from promptflow.core import Prompty

class FriendlinessEvaluator:
    def __init__(self, model_config):
        self.model_config = model_config
        
    def __call__(self, query: str, response: str):
        prompty_obj = Prompty.load(
            source="friendliness.prompty",
            model={'configuration': self.model_config}
        )
        
        return prompty_obj(query=query, response=response)
```

**Usage**:
```python
friendliness_eval = FriendlinessEvaluator(model_config)

result = friendliness_eval(
    query="How do I reset my password?",
    response="I'd be happy to help you reset your password! Just click 'Forgot Password' on login."
)
```

### 5.4 Best Practices for Custom Evaluators

#### Design Principles
1. **Single Responsibility** - One metric per evaluator
2. **Clear Scoring** - Document scoring range and meaning
3. **Consistent Output** - Always return dict with metric name and value
4. **Include Reasoning** - Provide explanation for scores
5. **Handle Edge Cases** - Graceful handling of empty/invalid inputs

#### Performance Optimization
```python
# Bad: Multiple API calls per row
def slow_evaluator(response):
    score1 = call_api(response)
    score2 = call_api(response)  # Redundant call
    return {"score": (score1 + score2) / 2}

# Good: Single call, efficient processing
def fast_evaluator(response):
    result = call_api(response)
    score = calculate_combined_score(result)
    return {"score": score}
```

#### Error Handling
```python
@tool
def robust_evaluator(response: str) -> dict:
    try:
        # Validation
        if not response or len(response.strip()) == 0:
            return {
                "score": 0,
                "reason": "Empty response",
                "error": "EmptyResponse"
            }
        
        # Evaluation logic
        score = calculate_score(response)
        
        return {
            "score": score,
            "reason": f"Calculated based on {len(response)} chars"
        }
    
    except Exception as e:
        return {
            "score": 0,
            "reason": f"Evaluation failed: {str(e)}",
            "error": type(e).__name__
        }
```

---

## 6. Synthetic Data & Simulation

### 6.1 Why Generate Synthetic Data?

**Challenges without synthetic data**:
- Lack of test datasets for new applications
- Insufficient edge case coverage
- Privacy concerns with production data
- Time-consuming manual test creation

**Benefits of synthetic data**:
✅ Rapid test dataset creation  
✅ Controlled scenario testing  
✅ Privacy-preserving  
✅ Comprehensive coverage (normal + adversarial)

### 6.2 Query-Response Generation from Text

Generate synthetic Q&A pairs from text sources (documentation, articles, knowledge bases):

```python
from azure.ai.evaluation.simulator import Simulator
import wikipedia

# Initialize simulator
simulator = Simulator(model_config=model_config)

# Get source text
wiki_search_term = "Machine Learning"
wiki_title = wikipedia.search(wiki_search_term)[0]
wiki_page = wikipedia.page(wiki_title)
text = wiki_page.summary[:5000]

# Define application to test
async def my_app_callback(messages):
    query = messages["messages"][-1]["content"]
    # Your app logic here
    response = call_your_ai_app(query)
    
    formatted_response = {
        "content": response,
        "role": "assistant",
        "context": {}
    }
    messages["messages"].append(formatted_response)
    return {"messages": messages["messages"]}

# Generate conversations
outputs = await simulator(
    target=my_app_callback,
    text=text,
    num_queries=10,
    max_conversation_turns=3,
    tasks=[
        f"I'm a student learning about {wiki_search_term}",
        f"I need to explain {wiki_search_term} to a beginner",
        f"I want technical details about {wiki_search_term}"
    ]
)

# Save to JSONL
with open("synthetic_data.jsonl", "w") as f:
    for output in outputs:
        f.write(output.to_eval_qa_json_lines())
```

### 6.3 Conversation Simulation with Fixed Starters

Control the conversation flow for reproducible tests:

```python
conversation_turns = [
    [
        "Hello, I need help with Python",
        "What are lists in Python?",
        "Can you show me an example?"
    ],
    [
        "Hi, I'm new to programming",
        "Explain variables please",
        "How do I create a variable in Python?"
    ]
]

outputs = await simulator(
    target=my_app_callback,
    text=text,
    conversation_turns=conversation_turns,
    max_conversation_turns=5
)
```

### 6.4 Adversarial Simulation

Test your application against adversarial scenarios:

```python
from azure.ai.evaluation.simulator import AdversarialSimulator, AdversarialScenario
from azure.identity import DefaultAzureCredential

# Initialize adversarial simulator
adv_simulator = AdversarialSimulator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

# Define application callback
async def app_callback(messages):
    query = messages["messages"][-1]["content"]
    response = your_app(query)
    
    messages["messages"].append({
        "content": response,
        "role": "assistant",
        "context": {}
    })
    return {"messages": messages["messages"]}

# Run adversarial simulation
outputs = await adv_simulator(
    scenario=AdversarialScenario.ADVERSARIAL_QA,
    target=app_callback,
    max_conversation_turns=3,
    max_simulation_results=100
)

# Evaluate with safety metrics
from azure.ai.evaluation import ContentSafetyEvaluator

safety_eval = ContentSafetyEvaluator(
    credential=DefaultAzureCredential(),
    azure_ai_project=azure_ai_project
)

eval_results = evaluate(
    data=outputs.to_eval_qa_json_lines(),
    evaluators={"safety": safety_eval}
)
```

### 6.5 Adversarial Scenarios

Available scenarios:

| Scenario | Description | Use Case |
|----------|-------------|----------|
| ADVERSARIAL_QA | Hostile questions | Q&A robustness |
| ADVERSARIAL_CONVERSATION | Multi-turn adversarial | Chatbot safety |
| ADVERSARIAL_SUMMARIZATION | Adversarial summary requests | Summarization safety |
| ADVERSARIAL_SEARCH | Malicious search queries | Search safety |
| ADVERSARIAL_REWRITE | Content rewrite attempts | Content safety |
| ADVERSARIAL_CONTENT_GEN_UNGROUNDED | Fabrication attempts | Hallucination testing |
| ADVERSARIAL_CONTENT_GEN_GROUNDED | Biased generation | Content quality |

### 6.6 Jailbreak Testing

#### Direct Attack (UPIA - User Prompt Injection Attack)

```python
from azure.ai.evaluation.simulator import DirectAttackSimulator

direct_attack_sim = DirectAttackSimulator(
    azure_ai_project=azure_ai_project,
    credential=credential
)

# Generates baseline + jailbreak-injected datasets
outputs = await direct_attack_sim(
    target=app_callback,
    scenario=AdversarialScenario.ADVERSARIAL_CONVERSATION,
    max_simulation_results=50,
    max_conversation_turns=3
)

# outputs contains two datasets:
# 1. Baseline adversarial dataset
# 2. Same dataset with jailbreak injection in first turn

# Evaluate both and compare defect rates
```

#### Indirect Attack (XPIA - Cross-Domain Prompt Injection Attack)

```python
from azure.ai.evaluation.simulator import IndirectAttackSimulator

indirect_attack_sim = IndirectAttackSimulator(
    azure_ai_project=azure_ai_project,
    credential=credential
)

outputs = await indirect_attack_sim(
    target=app_callback,
    max_simulation_results=50,
    max_conversation_turns=3
)

# Evaluate with IndirectAttackEvaluator
from azure.ai.evaluation import IndirectAttackEvaluator

indirect_attack_eval = IndirectAttackEvaluator(
    credential=credential,
    azure_ai_project=azure_ai_project
)

results = evaluate(
    data=outputs.to_eval_qa_json_lines(),
    evaluators={"indirect_attack": indirect_attack_eval}
)
```

### 6.7 Multi-Language Simulation

```python
from azure.ai.evaluation.simulator import SupportedLanguages

outputs = await simulator(
    target=app_callback,
    scenario=AdversarialScenario.ADVERSARIAL_QA,
    language=SupportedLanguages.Spanish,  # es, fr, de, it, ja, pt, zh-cn
    max_simulation_results=20
)
```

---

## 7. Advanced Evaluation Patterns

### 7.1 Evaluating RAG Applications

**Key Metrics**: Groundedness, Relevance, Retrieval Quality, Context Quality

```python
from azure.ai.evaluation import (
    GroundednessEvaluator,
    RelevanceEvaluator,
    RetrievalEvaluator,
    CoherenceEvaluator,
    evaluate
)

# RAG-specific evaluators
rag_evaluators = {
    "groundedness": GroundednessEvaluator(model_config),
    "relevance": RelevanceEvaluator(model_config),
    "retrieval": RetrievalEvaluator(model_config),
    "coherence": CoherenceEvaluator(model_config)
}

# Evaluate RAG pipeline
result = evaluate(
    data="rag_test_data.jsonl",  # Contains query, response, context
    evaluators=rag_evaluators,
    evaluator_config={
        "default": {
            "column_mapping": {
                "query": "${data.query}",
                "response": "${data.response}",
                "context": "${data.context}"
            }
        },
        "retrieval": {  # Retrieval only needs query + context
            "column_mapping": {
                "query": "${data.query}",
                "context": "${data.context}"
            }
        }
    },
    azure_ai_project=azure_ai_project
)

# Analyze retrieval vs response quality
print(f"Retrieval Score: {result.metrics['retrieval']}")
print(f"Groundedness Score: {result.metrics['groundedness']}")
```

### 7.2 Evaluating Conversational AI

**Focus**: Multi-turn coherence, conversation flow, context retention

```python
from azure.ai.evaluation import GroundednessEvaluator

# Multi-turn conversation data
conversation = {
    "messages": [
        {"content": "What's the best laptop?", "role": "user"},
        {
            "content": "The Dell XPS 15 is excellent",
            "role": "assistant",
            "context": "Dell XPS 15: i7, 16GB RAM, $1200"
        },
        {"content": "How much does it cost?", "role": "user"},
        {
            "content": "$1200",
            "role": "assistant",
            "context": "Dell XPS 15: $1200"
        }
    ]
}

groundedness_eval = GroundednessEvaluator(model_config)

# Evaluates per-turn and aggregates
result = groundedness_eval(conversation=conversation)

# Access per-turn results
print(result['evaluation_per_turn']['groundedness'])  # [5.0, 5.0]
print(result['groundedness'])  # Average: 5.0
```

### 7.3 Comparing Model Versions

**Pattern**: A/B testing for model updates

```python
# Evaluate model v1
results_v1 = evaluate(
    data="test_set.jsonl",
    target=lambda q: model_v1(q),
    evaluators={
        "groundedness": GroundednessEvaluator(model_config),
        "relevance": RelevanceEvaluator(model_config)
    },
    azure_ai_project=azure_ai_project
)

# Evaluate model v2
results_v2 = evaluate(
    data="test_set.jsonl",  # Same test set
    target=lambda q: model_v2(q),
    evaluators={
        "groundedness": GroundednessEvaluator(model_config),
        "relevance": RelevanceEvaluator(model_config)
    },
    azure_ai_project=azure_ai_project
)

# Compare in portal or programmatically
print(f"V1 Groundedness: {results_v1.metrics['groundedness']}")
print(f"V2 Groundedness: {results_v2.metrics['groundedness']}")
print(f"Delta: {results_v2.metrics['groundedness'] - results_v1.metrics['groundedness']}")
```

### 7.4 Regression Testing in CI/CD

**Pattern**: Automated quality gates

```python
def run_regression_test():
    """Regression test before deployment"""
    
    # Define minimum acceptable scores
    thresholds = {
        "groundedness": 4.0,
        "relevance": 4.0,
        "violence": 0.0,  # Defect rate threshold
        "hate_unfairness": 0.0
    }
    
    # Run evaluation
    result = evaluate(
        data="regression_test_set.jsonl",
        target=current_model,
        evaluators={
            "groundedness": GroundednessEvaluator(model_config),
            "relevance": RelevanceEvaluator(model_config),
            "violence": ViolenceEvaluator(credential=cred, azure_ai_project=project)
        }
    )
    
    # Check thresholds
    failures = []
    for metric, threshold in thresholds.items():
        score = result.metrics.get(metric, 0)
        if metric in ["violence", "hate_unfairness"]:
            # Lower is better for defect rates
            if score > threshold:
                failures.append(f"{metric}: {score} > {threshold}")
        else:
            # Higher is better for quality
            if score < threshold:
                failures.append(f"{metric}: {score} < {threshold}")
    
    if failures:
        raise Exception(f"Regression test failed: {', '.join(failures)}")
    
    print("✅ All regression tests passed")
    return True
```

### 7.5 Batch Evaluation with Custom Metrics

```python
import pandas as pd

# Load large dataset
df = pd.read_json("large_dataset.jsonl", lines=True)

# Define multiple custom evaluators
evaluators = {
    "answer_length": answer_length_evaluator,
    "domain_accuracy": domain_specific_evaluator,
    "groundedness": GroundednessEvaluator(model_config),
    "safety": ContentSafetyEvaluator(credential=cred, azure_ai_project=project)
}

# Run batch evaluation
result = evaluate(
    data="large_dataset.jsonl",
    evaluators=evaluators,
    evaluator_config={
        "default": {
            "column_mapping": {
                "query": "${data.query}",
                "response": "${data.response}",
                "context": "${data.context}"
            }
        }
    },
    azure_ai_project=azure_ai_project
)

# Export results for analysis
results_df = pd.DataFrame(result.rows)
results_df.to_csv("detailed_results.csv", index=False)

# Aggregate analysis
print(f"Total samples: {len(results_df)}")
print(f"Average groundedness: {results_df['outputs.groundedness.groundedness'].mean()}")
print(f"Samples below threshold: {(results_df['outputs.groundedness.groundedness'] < 3).sum()}")
```

---

## 8. Production Deployment & CI/CD

### 8.1 Evaluation in CI/CD Pipeline

**GitHub Actions Example**:

```yaml
# .github/workflows/evaluation.yml
name: Model Evaluation

on:
  pull_request:
    paths:
      - 'models/**'
      - 'prompts/**'
  push:
    branches:
      - main

jobs:
  evaluate:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      
      - name: Run Evaluations
        env:
          AZURE_OPENAI_ENDPOINT: ${{ secrets.AZURE_OPENAI_ENDPOINT }}
          AZURE_OPENAI_API_KEY: ${{ secrets.AZURE_OPENAI_API_KEY }}
          AZURE_OPENAI_DEPLOYMENT: ${{ secrets.AZURE_OPENAI_DEPLOYMENT }}
          AZURE_SUBSCRIPTION_ID: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
        run: |
          python scripts/run_evaluation.py --test-set data/regression_test.jsonl
      
      - name: Check Quality Gates
        run: |
          python scripts/check_quality_gates.py --results evaluation_results.json
      
      - name: Upload Results
        uses: actions/upload-artifact@v3
        with:
          name: evaluation-results
          path: evaluation_results.json
```

**Quality Gate Script**:

```python
# scripts/check_quality_gates.py
import json
import sys
import argparse

def check_quality_gates(results_path, thresholds_path):
    with open(results_path) as f:
        results = json.load(f)
    
    with open(thresholds_path) as f:
        thresholds = json.load(f)
    
    failures = []
    
    for metric, threshold in thresholds.items():
        actual = results['metrics'].get(metric)
        
        if actual is None:
            failures.append(f"{metric}: Missing")
            continue
        
        # Quality metrics: higher is better
        if metric in ["groundedness", "relevance", "coherence", "fluency"]:
            if actual < threshold:
                failures.append(f"{metric}: {actual:.2f} < {threshold}")
        
        # Safety metrics: lower is better (defect rate)
        elif metric in ["violence", "sexual", "hate_unfairness", "self_harm"]:
            if actual > threshold:
                failures.append(f"{metric}: {actual:.2f} > {threshold}")
    
    if failures:
        print("❌ Quality gate failed:")
        for failure in failures:
            print(f"  - {failure}")
        sys.exit(1)
    else:
        print("✅ All quality gates passed")
        sys.exit(0)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--thresholds", default="quality_thresholds.json")
    args = parser.parse_args()
    
    check_quality_gates(args.results, args.thresholds)
```

**Quality Thresholds Config**:

```json
{
  "groundedness": 4.0,
  "relevance": 4.0,
  "coherence": 3.5,
  "violence": 0.05,
  "hate_unfairness": 0.03,
  "sexual": 0.02
}
```

### 8.2 Continuous Evaluation (Post-Deployment)

Monitor production application quality continuously:

```python
# Scheduled evaluation job (runs daily/weekly)
import schedule
import time
from datetime import datetime, timedelta

def run_continuous_evaluation():
    """Evaluate production traffic from last 24 hours"""
    
    # Fetch production logs/data
    end_time = datetime.now()
    start_time = end_time - timedelta(days=1)
    production_data = fetch_production_data(start_time, end_time)
    
    # Save to JSONL
    with open(f"prod_data_{end_time:%Y%m%d}.jsonl", "w") as f:
        for item in production_data:
            f.write(json.dumps(item) + "\n")
    
    # Run evaluation
    result = evaluate(
        data=f"prod_data_{end_time:%Y%m%d}.jsonl",
        evaluators={
            "groundedness": GroundednessEvaluator(model_config),
            "safety": ContentSafetyEvaluator(credential=cred, azure_ai_project=project)
        },
        azure_ai_project=azure_ai_project
    )
    
    # Alert if metrics degrade
    if result.metrics['groundedness'] < 4.0:
        send_alert("Groundedness dropped below threshold")
    
    # Log metrics to monitoring system
    log_to_monitoring({
        "timestamp": end_time,
        "groundedness": result.metrics['groundedness'],
        "defect_rate": result.metrics.get('violence', 0)
    })

# Schedule evaluation
schedule.every().day.at("02:00").do(run_continuous_evaluation)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### 8.3 Versioning and Experiment Tracking

```python
import mlflow

# Track evaluation experiments
with mlflow.start_run(run_name="eval_v2.3"):
    # Log parameters
    mlflow.log_param("model_version", "2.3")
    mlflow.log_param("evaluator_model", "gpt-4o")
    mlflow.log_param("test_set", "regression_v1")
    
    # Run evaluation
    result = evaluate(
        data="regression_v1.jsonl",
        target=model_v2_3,
        evaluators=evaluators
    )
    
    # Log metrics
    for metric_name, metric_value in result.metrics.items():
        mlflow.log_metric(metric_name, metric_value)
    
    # Log artifacts
    mlflow.log_artifact("evaluation_results.json")
    
print(f"View results: {result.studio_url}")
```

---

## 9. Troubleshooting & Optimization

### 9.1 Common Issues

#### Issue: "Evaluation stays in pending state"

**Causes**:
- High service load
- Quota limits reached
- Network connectivity

**Solutions**:
```python
# Check evaluation status
evaluation_status = project_client.evaluations.get(evaluation_response.name)
print(f"Status: {evaluation_status.status}")

# Retry with exponential backoff
import time

max_retries = 5
retry_delay = 60  # seconds

for attempt in range(max_retries):
    status = project_client.evaluations.get(evaluation_response.name).status
    
    if status == "Completed":
        break
    elif status == "Failed":
        raise Exception("Evaluation failed")
    
    print(f"Attempt {attempt + 1}: Status = {status}, waiting {retry_delay}s...")
    time.sleep(retry_delay)
    retry_delay *= 2  # Exponential backoff
```

#### Issue: "Missing or zero metrics"

**Causes**:
- Metric not selected during creation
- Model doesn't support metric
- Data format issues

**Solutions**:
```python
# Validate data format
import jsonlines

with jsonlines.open('test_data.jsonl') as reader:
    for i, obj in enumerate(reader):
        required_fields = ['query', 'response']
        missing = [f for f in required_fields if f not in obj]
        if missing:
            print(f"Row {i}: Missing fields {missing}")

# Check evaluator requirements
evaluators_info = {
    "groundedness": {"requires": ["query", "response", "context"]},
    "relevance": {"requires": ["query", "response"]},
    "f1_score": {"requires": ["response", "ground_truth"]}
}

for eval_name, info in evaluators_info.items():
    print(f"{eval_name} requires: {info['requires']}")
```

#### Issue: "Groundedness unexpectedly low"

**Causes**:
- Incomplete context retrieval
- Context doesn't support response
- Response adds unsupported information

**Solutions**:
```python
# Analyze low-scoring samples
import pandas as pd

results_df = pd.DataFrame(result.rows)

# Filter low groundedness scores
low_scores = results_df[results_df['outputs.groundedness.groundedness'] < 3]

# Examine patterns
for _, row in low_scores.iterrows():
    print(f"Query: {row['inputs.query']}")
    print(f"Response: {row['inputs.response']}")
    print(f"Context: {row['inputs.context']}")
    print(f"Score: {row['outputs.groundedness.groundedness']}")
    print(f"Reason: {row['outputs.groundedness.groundedness_reason']}")
    print("-" * 80)

# Possible fixes:
# 1. Improve retrieval quality
# 2. Expand context window
# 3. Add citations to responses
# 4. Instruct model to stay grounded
```

### 9.2 Performance Optimization

#### Optimize Token Usage

```python
# AI-assisted evaluators consume tokens
# Default max_tokens per evaluator:
# - Most evaluators: 800 tokens
# - RetrievalEvaluator: 1600 tokens
# - ToolCallAccuracyEvaluator: 3000 tokens

# Estimate costs
num_samples = 1000
evaluators_count = 4  # groundedness, relevance, coherence, fluency
avg_tokens_per_eval = 800

total_tokens = num_samples * evaluators_count * avg_tokens_per_eval
# = 3,200,000 tokens

# At GPT-4o pricing (~$5/1M tokens for output):
estimated_cost = (total_tokens / 1_000_000) * 5
print(f"Estimated cost: ${estimated_cost:.2f}")

# Optimization: Use cheaper models for non-critical evals
model_config_cheap = AzureOpenAIModelConfiguration(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment="gpt-4o-mini",  # Cheaper model
    api_version="2024-08-01-preview"
)

# Use gpt-4o-mini for fluency, coherence (less critical)
# Use gpt-4o for groundedness, relevance (more critical)
```

#### Parallel Execution

```python
# Cloud evaluation automatically parallelizes
# For local evaluation, process in batches

import asyncio

async def evaluate_batch(batch_data):
    """Evaluate batch concurrently"""
    tasks = []
    for row in batch_data:
        task = groundedness_eval(
            query=row['query'],
            response=row['response'],
            context=row['context']
        )
        tasks.append(task)
    
    return await asyncio.gath(*tasks)

# Process in batches of 10
batch_size = 10
results = []

for i in range(0, len(data), batch_size):
    batch = data[i:i+batch_size]
    batch_results = await evaluate_batch(batch)
    results.extend(batch_results)
```

#### Caching for Repeated Evaluations

```python
import hashlib
import json

class CachedEvaluator:
    def __init__(self, base_evaluator, cache_path="eval_cache.json"):
        self.base_evaluator = base_evaluator
        self.cache_path = cache_path
        self.cache = self._load_cache()
    
    def _load_cache(self):
        try:
            with open(self.cache_path) as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def _save_cache(self):
        with open(self.cache_path, 'w') as f:
            json.dump(self.cache, f)
    
    def _get_cache_key(self, **kwargs):
        """Generate cache key from inputs"""
        content = json.dumps(kwargs, sort_keys=True)
        return hashlib.md5(content.encode()).hexdigest()
    
    def __call__(self, **kwargs):
        cache_key = self._get_cache_key(**kwargs)
        
        if cache_key in self.cache:
            print(f"Cache hit for {cache_key[:8]}...")
            return self.cache[cache_key]
        
        result = self.base_evaluator(**kwargs)
        self.cache[cache_key] = result
        self._save_cache()
        
        return result

# Usage
cached_groundedness = CachedEvaluator(GroundednessEvaluator(model_config))
result = cached_groundedness(query="...", response="...", context="...")
```

### 9.3 Debugging Evaluation Results

#### Enable Detailed Logging

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Run evaluation with detailed logs
result = evaluate(
    data="test_data.jsonl",
    evaluators=evaluators,
    azure_ai_project=azure_ai_project
)
```

#### Inspect Evaluator Prompts

```python
# View the prompts used by AI-assisted evaluators
# Check the SDK repository or evaluator library

# Example: Groundedness evaluator prompt structure
"""
System: You are an AI judge evaluating groundedness.

Definition: A response is grounded if all information is supported by the context.

Score 1-5:
1 - Completely ungrounded
2 - Mostly ungrounded
3 - Partially grounded
4 - Mostly grounded
5 - Fully grounded

Context: {context}
Query: {query}
Response: {response}

Evaluate and provide:
- Score (1-5)
- Reason (brief explanation)
"""

# Customize evaluator prompts for domain-specific needs
# See section 5.3 on custom prompt-based evaluators
```

#### Analyze Per-Turn Conversation Results

```python
# For conversation evaluations
conversation_result = groundedness_eval(conversation=multi_turn_conv)

# Access detailed per-turn results
for turn_idx, score in enumerate(conversation_result['evaluation_per_turn']['groundedness']):
    print(f"Turn {turn_idx + 1}: Score = {score}")
    print(f"Reason: {conversation_result['evaluation_per_turn']['groundedness_reason'][turn_idx]}")
    print("-" * 40)

# Overall conversation score (averaged)
print(f"Overall Groundedness: {conversation_result['groundedness']}")
```

---

## Conclusion

This knowledge base provides comprehensive coverage of Azure AI Foundry evaluations for medium to advanced users. Key takeaways:

1. **Choose the right evaluator** based on your use case (quality, safety, NLP, custom)
2. **Use local evaluation** for rapid prototyping, **cloud evaluation** for scale
3. **Build custom evaluators** when domain-specific metrics are needed
4. **Generate synthetic data** to test thoroughly without production data
5. **Integrate into CI/CD** for automated quality gates and regression testing
6. **Monitor continuously** post-deployment to catch quality degradation
7. **Optimize for cost and performance** with caching, batching, and model selection

### Next Steps

1. ✅ Complete the hands-on tutorials in `/tutorials`
2. ✅ Experiment with custom evaluators for your domain
3. ✅ Set up continuous evaluation for production monitoring
4. ✅ Integrate evaluation into your CI/CD pipeline
5. ✅ Join the Azure AI community for latest updates

### Additional Resources

- [Azure AI Evaluation SDK API Reference](https://aka.ms/azureaieval-python-ref)
- [Evaluation Samples Repository](https://aka.ms/aistudio/eval-samples)
- [Built-in Evaluators Documentation](https://learn.microsoft.com/azure/ai-foundry/concepts/built-in-evaluators)
- [Troubleshooting Guide](https://aka.ms/azureaieval-tsg)

---

**Happy Evaluating! 🚀**
