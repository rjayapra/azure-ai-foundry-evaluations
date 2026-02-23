# Azure AI Foundry Evaluations - Complete Guide & Hands-On Repository

## 🎯 Overview

This repository provides a comprehensive knowledge base and hands-on materials for **medium to advanced users** working with Azure AI Foundry evaluations. Learn to systematically evaluate generative AI applications using built-in and custom evaluators, simulators, and cloud-scale evaluation pipelines.

## 📚 Repository Structure

```
azure-ai-foundry-evaluations/
├── README.md                          # This file
├── docs/
│   ├── knowledge-base.md              # Comprehensive evaluation guide
│   ├── best-practices.md              # Advanced tips and patterns
│   └── troubleshooting.md             # Common issues and solutions
├── setup/
│   ├── environment-setup.md           # Environment configuration
│   ├── requirements.txt               # Python dependencies
│   └── config.yaml                    # Sample configuration
├── tutorials/
│   ├── 01-local-evaluation/           # Hands-on: Local SDK evaluation
│   ├── 02-cloud-evaluation/           # Hands-on: Cloud evaluation
│   ├── 03-custom-evaluators/          # Hands-on: Build custom evaluators
│   ├── 04-simulator-data/             # Hands-on: Generate synthetic data
│   ├── 05-advanced-scenarios/         # Complex evaluation scenarios
│   └── README.md                      # Tutorial guide
├── samples/
│   ├── code-based-evaluators/         # Custom evaluator examples
│   ├── prompt-based-evaluators/       # Prompt-based evaluator samples
│   ├── datasets/                      # Sample evaluation datasets
│   └── notebooks/                     # Jupyter notebooks
└── templates/
    ├── evaluation-pipeline.py         # Template for evaluation workflows
    ├── custom-evaluator-template.py   # Evaluator boilerplate
    └── data-preparation.py            # Data formatting templates
```

## 🚀 Quick Start

### Prerequisites

- **Azure Subscription** with AI Foundry project
- **Python 3.8+**
- **Azure CLI** installed and configured
- **Azure OpenAI** deployment (GPT-4 or GPT-4o recommended)
- **Intermediate to Advanced** understanding of:
  - Python programming
  - Azure services
  - Machine learning evaluation concepts
  - Generative AI applications

### Installation

```bash
# Clone this repository
cd projects/azure-ai-foundry-evaluations

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r setup/requirements.txt

# Configure Azure credentials
az login
az account set --subscription <your-subscription-id>
```

### Run Your First Evaluation

```bash
# Navigate to tutorial 1
cd tutorials/01-local-evaluation

# Run the local evaluation sample
python local_eval_quickstart.py
```

## 📖 Learning Path

### Level 1: Foundation (2-3 hours)
1. ✅ Read [Knowledge Base](docs/knowledge-base.md) - Sections 1-3
2. ✅ Complete [Tutorial 1: Local Evaluation](tutorials/01-local-evaluation/README.md)
3. ✅ Review built-in evaluators

### Level 2: Intermediate (4-6 hours)
1. ✅ Read Knowledge Base - Sections 4-6
2. ✅ Complete [Tutorial 2: Cloud Evaluation](tutorials/02-cloud-evaluation/README.md)
3. ✅ Complete [Tutorial 3: Custom Evaluators](tutorials/03-custom-evaluators/README.md)
4. ✅ Experiment with [Simulator Data Generation](tutorials/04-simulator-data/README.md)

### Level 3: Advanced (8-12 hours)
1. ✅ Read Knowledge Base - Sections 7-9
2. ✅ Complete [Tutorial 5: Advanced Scenarios](tutorials/05-advanced-scenarios/README.md)
3. ✅ Build production evaluation pipelines
4. ✅ Integrate with CI/CD

## 🎓 Key Features

### Comprehensive Knowledge Base
- **Evaluation fundamentals** - Metrics, evaluators, data requirements
- **Local vs Cloud evaluation** - When to use each approach
- **Built-in evaluators** - Quality, safety, NLP metrics
- **Custom evaluators** - Code-based and prompt-based
- **Adversarial simulation** - Red-teaming and jailbreak testing
- **Production patterns** - CI/CD integration, monitoring

### Hands-On Tutorials
- **Step-by-step guidance** with code samples
- **Real-world scenarios** for RAG, chatbots, agents
- **Best practices** from production deployments
- **Common pitfalls** and how to avoid them

### Ready-to-Use Templates
- Evaluation pipeline templates
- Custom evaluator boilerplates
- Data preparation scripts
- Configuration files

## 📊 What You'll Learn

### Evaluation Mastery
- Run local and cloud evaluations at scale
- Choose appropriate metrics for your use case
- Interpret evaluation results effectively
- Compare and benchmark model versions

### Custom Evaluators
- Build code-based evaluators with Python
- Create prompt-based evaluators using Prompty
- Register evaluators to the evaluator catalog
- Version and manage custom evaluators

### Synthetic Data & Simulation
- Generate synthetic test datasets
- Simulate user conversations
- Create adversarial test cases
- Red-team your applications

### Production Deployment
- Integrate evaluations into CI/CD pipelines
- Monitor applications post-deployment
- Set up continuous evaluation
- Handle evaluation at scale

## 🔗 Official Resources

- [Azure AI Evaluation SDK Documentation](https://aka.ms/azureaieval-python-ref)
- [Microsoft Learn: Foundry Evaluations](https://learn.microsoft.com/azure/ai-foundry/)
- [Evaluation Samples on GitHub](https://aka.ms/aistudio/eval-samples)
- [Azure-Samples: Evaluation Scenarios](https://github.com/Azure-Samples/azureai-samples/tree/main/scenarios/evaluate)

## 💡 Use Cases

This repository helps you:

✅ **Evaluate RAG applications** - Groundedness, relevance, context quality  
✅ **Test chatbot quality** - Coherence, fluency, conversation flow  
✅ **Assess AI safety** - Content risks, jailbreak vulnerability  
✅ **Measure agent performance** - Tool use accuracy, task adherence  
✅ **Benchmark models** - Compare different models or versions  
✅ **Production monitoring** - Continuous quality assurance  
✅ **Red-team applications** - Adversarial testing and safety evaluation

## 🤝 Contributing

Found an issue or have suggestions? Please open an issue or submit a pull request.

## 📜 License

This project follows Microsoft Open Source Code of Conduct.

## 🆘 Support

- **Issues**: Check [troubleshooting.md](docs/troubleshooting.md)
- **Questions**: Review the [knowledge base](docs/knowledge-base.md)
- **Community**: Join Azure AI community on Discord
- **SDK Issues**: [Azure AI Evaluation SDK Troubleshooting](https://aka.ms/azureaieval-tsg)

---

**Ready to master Azure AI Foundry evaluations?** Start with the [Knowledge Base](docs/knowledge-base.md) or jump into [Tutorial 1](tutorials/01-local-evaluation/README.md)!
