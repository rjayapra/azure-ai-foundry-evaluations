"""
Response Length Evaluator - Code-Based Custom Evaluator
"""
from promptflow.core import tool

@tool
def response_length_evaluator(response: str) -> dict:
    """
    Evaluates if response length is appropriate
    
    Args:
        response: The AI-generated response to evaluate
        
    Returns:
        dict containing:
            - response_length_score: Score from 1-5
            - response_length_chars: Character count
            - response_length_category: Category (too_short, optimal, acceptable, too_long)
            - response_length_reason: Explanation of the score
    """
    length = len(response)
    
    # Define scoring logic
    if length < 50:
        score = 1
        category = "too_short"
        reason = "Response is too brief and lacks sufficient detail"
    elif 50 <= length < 150:
        score = 5
        category = "optimal"
        reason = "Response has optimal length - concise yet informative"
    elif 150 <= length < 300:
        score = 4
        category = "acceptable"
        reason = "Response is somewhat lengthy but still acceptable"
    else:
        score = 2
        category = "too_long"
        reason = "Response is too verbose and may overwhelm users"
    
    return {
        "response_length_score": score,
        "response_length_chars": length,
        "response_length_category": category,
        "response_length_reason": reason
    }


if __name__ == "__main__":
    # Test the evaluator
    test_cases = [
        ("Yes", "Too short test"),
        ("The capital of France is Paris, which is known for its iconic Eiffel Tower and rich cultural history.", "Optimal length test"),
        ("This is a very long response. " * 20, "Too long test")
    ]
    
    print("=== Response Length Evaluator Tests ===\n")
    for response, test_name in test_cases:
        result = response_length_evaluator(response)
        print(f"{test_name}:")
        print(f"  Response: '{response[:60]}...'")
        print(f"  Length: {result['response_length_chars']} chars")
        print(f"  Score: {result['response_length_score']}/5")
        print(f"  Category: {result['response_length_category']}")
        print(f"  Reason: {result['response_length_reason']}\n")
