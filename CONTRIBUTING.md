# Contributing to Azure AI Foundry Evaluations Repository

Thank you for your interest in contributing! This repository aims to be a comprehensive resource for the Azure AI evaluation community.

## Ways to Contribute

### 1. Share Custom Evaluators

Have you built a custom evaluator for your domain? Share it!

**Steps:**
1. Fork the repository
2. Add your evaluator to `samples/code-based-evaluators/` or `samples/prompt-based-evaluators/`
3. Include:
   - Well-documented code
   - Usage examples
   - Test cases
   - README explaining the use case
4. Submit a pull request

**Example Structure:**
```python
"""
[Evaluator Name] - Brief description

Use case: When to use this evaluator
Author: Your name (optional)
"""
from promptflow.core import tool

@tool
def my_evaluator(inputs) -> dict:
    """Docstring explaining what it evaluates"""
    # Implementation
    return {"metric_name": score}

if __name__ == "__main__":
    # Test cases
    pass
```

### 2. Contribute Tutorial Content

Found a gap in the tutorials? Help fill it!

**Tutorial Guidelines:**
- **Clear learning objective**: What will users learn?
- **Estimated duration**: How long will it take?
- **Prerequisites**: What should users know first?
- **Step-by-step instructions**: Clear, numbered steps
- **Code samples**: Complete, runnable code
- **Exercises**: Practice problems with solutions
- **Key takeaways**: Summary of what was learned

### 3. Add Sample Datasets

Share anonymized evaluation datasets:

**Requirements:**
- **JSONL format** (one JSON object per line)
- **No PII**: Remove all personally identifiable information
- **Clear schema**: Document the data format
- **Use case**: Explain when this dataset is useful
- **Minimum 10 samples**: Sufficient for testing

**Example:**
```jsonl
{"query": "...", "response": "...", "context": "...", "ground_truth": "..."}
```

### 4. Improve Documentation

- Fix typos or unclear explanations
- Add missing information
- Improve code comments
- Create diagrams or visualizations
- Translate content (if multilingual support added)

### 5. Report Issues

Found a bug or have a suggestion?

**Bug Reports Should Include:**
- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS, package versions)
- Error messages (full stack trace)

**Feature Requests Should Include:**
- Clear description of the feature
- Use case / motivation
- Proposed implementation (optional)

## Code Standards

### Python Code

- **Style**: Follow PEP 8
- **Docstrings**: Use Google-style docstrings
- **Type hints**: Include where helpful
- **Error handling**: Use try/except appropriately
- **Comments**: Explain "why", not "what"

**Example:**
```python
def evaluate_response(
    query: str,
    response: str,
    context: str = None
) -> dict:
    """
    Evaluates a response for quality metrics.
    
    Args:
        query: The user's question
        response: The AI-generated response
        context: Optional context used for generation
        
    Returns:
        Dictionary containing metric scores
        
    Raises:
        ValueError: If response is empty
    """
    if not response:
        raise ValueError("Response cannot be empty")
    
    # Implementation
    return {"score": 5.0}
```

### Markdown Documentation

- Use clear headings (H1 for title, H2 for sections, H3 for subsections)
- Include code blocks with language specification
- Add links to related content
- Use tables for comparisons
- Include emoji sparingly for visual organization
- Keep paragraphs concise

## File Naming Conventions

- **Python files**: `lowercase_with_underscores.py`
- **Markdown files**: `lowercase-with-hyphens.md`
- **Notebooks**: `descriptive-name.ipynb`
- **Data files**: `descriptive_name.jsonl`

## Testing

Before submitting:

1. **Test your code**: Ensure it runs without errors
2. **Check dependencies**: Document any new packages
3. **Verify documentation**: Links work, code samples are correct
4. **Test on sample data**: Include test data if needed

## Pull Request Process

1. **Fork** the repository
2. **Create a branch**: `git checkout -b feature/your-feature-name`
3. **Make changes**: Follow the guidelines above
4. **Commit**: Use clear, descriptive commit messages
5. **Push**: `git push origin feature/your-feature-name`
6. **Create PR**: Describe what you changed and why

### Good Commit Messages

✅ **Good:**
- "Add medical domain evaluator for clinical accuracy"
- "Fix bug in response length calculation"
- "Update tutorial 3 with additional examples"

❌ **Avoid:**
- "Update"
- "Fix stuff"
- "WIP"

## Code of Conduct

- **Be respectful**: Treat all contributors with respect
- **Be collaborative**: Help others learn and grow
- **Be constructive**: Provide helpful feedback
- **Be inclusive**: Welcome diverse perspectives

## Questions?

- **Documentation questions**: Open a GitHub Discussion
- **Bug reports**: Open a GitHub Issue
- **General questions**: Check existing issues/discussions first

## Recognition

Contributors will be acknowledged in:
- The README (Contributors section)
- Release notes (for significant contributions)
- The specific files you contribute to (optional attribution in comments)

---

**Thank you for contributing!** 🎉 Your contributions help the entire Azure AI community build better evaluation practices.
