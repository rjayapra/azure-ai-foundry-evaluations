# Tutorials Overview

This directory contains hands-on tutorials for Azure AI Foundry evaluations, progressing from beginner to advanced topics.

## Tutorial Progression

### 🟢 Beginner
**[Tutorial 1: Local Evaluation](01-local-evaluation/README.md)** (30-45 min)
- Run first evaluation locally
- Use built-in evaluators
- Understand metrics and results
- Log to Azure AI Foundry portal

**Prerequisites**: Environment setup completed

---

### 🟡 Intermediate
**[Tutorial 2: Cloud Evaluation at Scale](02-cloud-evaluation/README.md)** (45-60 min)
- Upload datasets to Azure
- Run large-scale cloud evaluations
- Monitor evaluation status
- Register custom evaluators

**Prerequisites**: Tutorial 1 completed, storage account configured

---

**[Tutorial 3: Building Custom Evaluators](03-custom-evaluators/README.md)** (60-90 min)
- Create code-based evaluators
- Build prompt-based evaluators
- Register to evaluator catalog
- Use in local and cloud evaluations

**Prerequisites**: Tutorial 1 & 2 completed

---

**[Tutorial 4: Synthetic Data & Simulation](04-simulator-data/README.md)** (60-90 min)
- Generate synthetic Q&A datasets
- Simulate conversations
- Run adversarial simulations
- Test jailbreak scenarios

**Prerequisites**: Tutorial 1 completed

---

### 🔴 Advanced
**[Tutorial 5: Advanced Scenarios](05-advanced-scenarios/README.md)** (90-120 min)
- RAG application evaluation
- Agent evaluation
- A/B testing frameworks
- CI/CD integration
- Production monitoring

**Prerequisites**: Tutorials 1-4 completed

---

## Quick Start

If you're new to Azure AI Foundry evaluations:

1. **Start**: [Tutorial 1](01-local-evaluation/README.md)
2. **Then**: [Tutorial 2](02-cloud-evaluation/README.md)
3. **Next**: Choose based on your needs:
   - Need domain-specific metrics? → [Tutorial 3](03-custom-evaluators/README.md)
   - Need test data? → [Tutorial 4](04-simulator-data/README.md)
   - Production deployment? → [Tutorial 5](05-advanced-scenarios/README.md)

## Learning Paths

### Path 1: Quality Engineer
Focus on evaluation fundamentals and quality metrics
- Tutorial 1 → Tutorial 2 → Tutorial 4 → Tutorial 5 (RAG/Chatbot sections)

### Path 2: ML Engineer
Focus on custom metrics and automation
- Tutorial 1 → Tutorial 3 → Tutorial 2 → Tutorial 5 (CI/CD section)

### Path 3: Security Researcher
Focus on safety and adversarial testing
- Tutorial 1 → Tutorial 4 (Adversarial sections) → Tutorial 5 (Red-teaming)

## Tutorial Structure

Each tutorial contains:
- **README.md**: Step-by-step instructions
- **Code samples**: Runnable Python scripts
- **Data**: Sample datasets
- **Exercises**: Hands-on practice
- **Solutions** (where applicable)

## Getting Help

- 📚 [Knowledge Base](../docs/knowledge-base.md) - Comprehensive reference
- 🔧 [Troubleshooting](../docs/troubleshooting.md) - Common issues
- 💬 [GitHub Discussions](../../issues) - Ask questions

## Estimated Time

- **All Beginner Tutorials**: 1 hour
- **All Intermediate Tutorials**: 4-5 hours
- **All Advanced Tutorials**: 2-3 hours
- **Complete Learning Path**: 7-9 hours

## Next Steps

**Ready to start?** Begin with [Tutorial 1: Local Evaluation](01-local-evaluation/README.md)

---

**Progress Tracker**: Mark completed tutorials ✅

- [ ] Tutorial 1: Local Evaluation
- [ ] Tutorial 2: Cloud Evaluation
- [ ] Tutorial 3: Custom Evaluators
- [ ] Tutorial 4: Synthetic Data & Simulation
- [ ] Tutorial 5: Advanced Scenarios

**Completed all tutorials?** Explore [sample projects](../samples/) or build your own evaluation pipeline!
