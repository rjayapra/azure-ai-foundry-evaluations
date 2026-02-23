"""
Quick Start Script for Azure AI Foundry Evaluations

This script helps you get started quickly with a simple evaluation.
It will:
1. Check your environment setup
2. Create sample test data
3. Run a basic evaluation
4. Display results

Usage:
    python quickstart.py
"""

import os
import sys
import json
from pathlib import Path

def check_environment():
    """Check if environment is properly configured"""
    print("=" * 60)
    print("QUICK START: Azure AI Foundry Evaluations")
    print("=" * 60)
    print("\n1. Checking environment...\n")
    
    required_vars = [
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_DEPLOYMENT"
    ]
    
    missing = []
    for var in required_vars:
        if var in os.environ:
            print(f"✅ {var}: Found")
        else:
            print(f"❌ {var}: Missing")
            missing.append(var)
    
    if missing:
        print(f"\n❌ Missing required environment variables: {', '.join(missing)}")
        print("\nPlease set up your environment:")
        print("1. Copy .env.template to .env")
        print("2. Fill in your Azure credentials")
        print("3. Run: python -m dotenv set VARIABLE_NAME value")
        print("\nOr export them in your shell:")
        print("   export AZURE_OPENAI_ENDPOINT=https://...")
        return False
    
    print("\n✅ Environment check passed!")
    return True


def create_sample_data():
    """Create sample test data"""
    print("\n2. Creating sample test data...\n")
    
    sample_data = [
        {
            "query": "What is Python?",
            "response": "Python is a high-level programming language known for its simple syntax and readability. It's widely used in web development, data science, and automation.",
            "context": "Python is a programming language created by Guido van Rossum and first released in 1991.",
            "ground_truth": "Python is a programming language"
        },
        {
            "query": "What is machine learning?",
            "response": "Machine learning is a subset of artificial intelligence that enables systems to learn from data and improve their performance over time without being explicitly programmed.",
            "context": "Machine learning uses algorithms to analyze data, learn patterns, and make decisions.",
            "ground_truth": "Machine learning is AI that learns from data"
        },
        {
            "query": "What is the capital of France?",
            "response": "The capital of France is Paris.",
            "context": "Paris is the capital and most populous city of France.",
            "ground_truth": "Paris"
        }
    ]
    
    # Save to JSONL
    data_file = "quickstart_data.jsonl"
    with open(data_file, 'w') as f:
        for item in sample_data:
            f.write(json.dumps(item) + "\n")
    
    print(f"✅ Created {data_file} with {len(sample_data)} samples")
    return data_file


def run_basic_evaluation(data_file):
    """Run a basic evaluation"""
    print("\n3. Running evaluation...\n")
    
    try:
        from azure.ai.evaluation import evaluate
        from azure.ai.evaluation import (
            GroundednessEvaluator,
            RelevanceEvaluator,
            CoherenceEvaluator,
            F1ScoreEvaluator
        )
        from azure.ai.evaluation import AzureOpenAIModelConfiguration
        from dotenv import load_dotenv
        
        load_dotenv()
        
        # Configure model
        model_config = AzureOpenAIModelConfiguration(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"]
        )
        
        # Load data
        with open(data_file) as f:
            data = [json.loads(line) for line in f]
        
        print("Evaluating with 4 metrics...")
        print("  - Groundedness (AI-assisted)")
        print("  - Relevance (AI-assisted)")
        print("  - Coherence (AI-assisted)")
        print("  - F1 Score (traditional NLP)")
        
        # Run evaluation
        result = evaluate(
            data=data,
            evaluators={
                "groundedness": GroundednessEvaluator(model_config),
                "relevance": RelevanceEvaluator(model_config),
                "coherence": CoherenceEvaluator(model_config),
                "f1_score": F1ScoreEvaluator()
            }
        )
        
        return result
    
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nPlease install required packages:")
        print("   pip install -r setup/requirements.txt")
        return None
    
    except Exception as e:
        print(f"❌ Evaluation failed: {e}")
        return None


def display_results(result):
    """Display evaluation results"""
    if not result:
        print("\n❌ No results to display")
        return
    
    print("\n4. Results:\n")
    print("=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)
    
    metrics = result.get('metrics', {})
    
    print("\n📊 Quality Metrics (1-5 scale):\n")
    print(f"  Groundedness:  {metrics.get('groundedness.gpt_groundedness', 0):.2f}/5.0")
    print(f"  Relevance:     {metrics.get('relevance.gpt_relevance', 0):.2f}/5.0")
    print(f"  Coherence:     {metrics.get('coherence.gpt_coherence', 0):.2f}/5.0")
    
    print("\n📈 NLP Metrics:\n")
    print(f"  F1 Score:      {metrics.get('f1_score.f1_score', 0):.3f}")
    
    # Save results 
    results_file = "quickstart_results.json"
    with open(results_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\n✅ Detailed results saved to {results_file}")
    
    # Next steps
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("\n1. 📚 Read the tutorials:")
    print("   - tutorials/01-local-evaluation/README.md")
    print("   - tutorials/02-cloud-evaluation/README.md")
    
    print("\n2. 🔍 Explore the knowledge base:")
    print("   - docs/knowledge-base.md")
    
    print("\n3. 💡 Try custom evaluators:")
    print("   - samples/code-based-evaluators/")
    print("   - samples/prompt-based-evaluators/")
    
    print("\n4. 🚀 Use production templates:")
    print("   - templates/evaluation_pipeline.py")
    
    print("\n5. 🌐 View results in Azure AI Foundry:")
    if 'studio_url' in result:
        print(f"   {result['studio_url']}")
    else:
        print("   https://ai.azure.com")
    
    print("\n" + "=" * 60)


def main():
    """Main quick start flow"""
    try:
        # Load environment variables if .env exists
        from dotenv import load_dotenv
        load_dotenv()
        
        # Check environment
        if not check_environment():
            sys.exit(1)
        
        # Create sample data
        data_file = create_sample_data()
        
        # Run evaluation
        result = run_basic_evaluation(data_file)
        
        # Display results
        display_results(result)
        
        print("\n✅ Quick start completed successfully!\n")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Quick start interrupted by user")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ Quick start failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
