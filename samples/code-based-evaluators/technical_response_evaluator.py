"""
Technical Response Evaluator
Evaluates technical documentation and code-related responses
"""
from promptflow.core import tool
import re

@tool
def technical_response_evaluator(
    query: str,
    response: str,
    expected_topics: str = None  # Comma-separated list
) -> dict:
    """
    Evaluates technical responses on multiple criteria
    
    Args:
        query: The user's question
        response: The AI-generated technical response
        expected_topics: Optional comma-separated list of topics that should be covered
        
    Returns:
        dict with technical quality metrics
    """
    results = {}
    
    # 1. Code snippet detection
    code_blocks = len(re.findall(r'```[\s\S]*?```', response))
    inline_code = len(re.findall(r'`[^`]+`', response))
    results["has_code_examples"] = code_blocks > 0
    results["num_code_blocks"] = code_blocks
    results["num_inline_code"] = inline_code
    
    # 2. Technical terminology usage
    tech_terms = [
        "function", "class", "method", "variable", "parameter", 
        "return", "object", "array", "string", "integer", "boolean",
        "algorithm", "data structure", "API", "library", "framework"
    ]
    tech_term_count = sum(1 for term in tech_terms if term.lower() in response.lower())
    results["technical_depth_score"] = min(5.0, tech_term_count / 2)
    
    # 3. Structure and formatting
    has_headings = bool(re.search(r'^#+\s', response, re.MULTILINE))
    has_lists = bool(re.search(r'^\s*[-*\d]+\.\s', response, re.MULTILINE))
    has_numbered_steps = bool(re.search(r'^\s*\d+\.\s', response, re.MULTILINE))
    
    structure_score = 0
    if has_headings:
        structure_score += 2
    if has_lists or has_numbered_steps:
        structure_score += 1
    
    results["well_structured"] = structure_score >= 2
    results["structure_score"] = min(3.0, structure_score)
    
    # 4. Topic coverage (if expected topics provided)
    if expected_topics:
        topics = [t.strip() for t in expected_topics.split(",")]
        covered = sum(1 for topic in topics if topic.lower() in response.lower())
        results["topic_coverage"] = covered / len(topics) if topics else 0
        results["topics_covered"] = covered
        results["topics_expected"] = len(topics)
    else:
        results["topic_coverage"] = None
    
    # 5. Documentation patterns
    has_examples = "example" in response.lower() or "for instance" in response.lower()
    has_warnings = "note:" in response.lower() or "warning:" in response.lower() or "caution:" in response.lower()
    results["has_examples"] = has_examples
    results["has_warnings_or_notes"] = has_warnings
    
    # 6. Overall technical quality score
    score = 0
    
    # Code examples (0-2 points)
    if results["has_code_examples"]:
        score += min(2, code_blocks * 0.5)
    
    # Technical depth (0-2 points)
    score += min(2, results["technical_depth_score"] * 0.4)
    
    # Structure (0-1 point)
    score += results["structure_score"] / 3
    
    # Topic coverage (0-2 points)
    if results.get("topic_coverage") is not None:
        score += results["topic_coverage"] * 2
    
    # Examples and documentation (0-1 point)
    if has_examples:
        score += 0.5
    if has_warnings:
        score += 0.5
    
    results["overall_technical_score"] = min(5.0, score)
    
    return results


if __name__ == "__main__":
    # Test cases
    test_cases = [
        {
            "query": "How do I sort a list in Python?",
            "response": """
# Sorting Lists in Python

You can sort a list using the `sort()` method or `sorted()` function.

## Using sort()

```python
numbers = [3, 1, 4, 1, 5]
numbers.sort()
print(numbers)  # Output: [1, 1, 3, 4, 5]
```

**Note:** The `sort()` method modifies the list in-place.

## Using sorted()

```python
numbers = [3, 1, 4, 1, 5]
sorted_numbers = sorted(numbers)
```

The `sorted()` function returns a new sorted list.
            """,
            "expected_topics": "sort, sorted, method, function"
        },
        {
            "query": "What is a variable?",
            "response": "A variable stores data.",
            "expected_topics": "variable, data, storage"
        }
    ]
    
    print("=== Technical Response Evaluator Tests ===\n")
    for i, test in enumerate(test_cases, 1):
        result = technical_response_evaluator(**test)
        
        print(f"Test Case {i}:")
        print(f"  Query: {test['query']}")
        print(f"  Overall Score: {result['overall_technical_score']:.2f}/5.0")
        print(f"  Has Code Examples: {result['has_code_examples']}")
        print(f"  Code Blocks: {result['num_code_blocks']}")
        print(f"  Technical Depth: {result['technical_depth_score']:.2f}")
        print(f"  Well Structured: {result['well_structured']}")
        if result['topic_coverage'] is not None:
            print(f"  Topic Coverage: {result['topic_coverage']:.0%} ({result['topics_covered']}/{result['topics_expected']})")
        print()
