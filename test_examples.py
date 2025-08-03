#!/usr/bin/env python3

from alphatag_validator import AlphaTagValidator


def run_examples():
    validator = AlphaTagValidator()
    
    test_cases = [
        # Format validation tests
        ("tech", "Tech Solutions Inc"),
        ("abc123", "ABC Company"),
        ("t", "Tech Corp"),  # Too short
        ("a" * 25, "Long Business Name"),  # Too long
        ("tech-solutions", "Tech Solutions"),  # Invalid characters
        ("", "Any Business"),  # Empty tag
        
        # Relevance tests
        ("pizza", "Mario's Pizza Palace"),
        ("mario", "Mario's Pizza Palace"),
        ("mp", "Mario's Pizza Palace"),  # Initials
        ("palace", "Mario's Pizza Palace"),
        ("burger", "Mario's Pizza Palace"),  # Not relevant
        
        # Edge cases
        ("tech", "TECH SOLUTIONS"),  # Case insensitive
        ("solutions", "Tech Solutions Inc"),
        ("inc", "Tech Solutions Inc"),
        ("xyz", "ABC Corporation"),  # No relevance
        ("abc", "ABC Corporation"),
    ]
    
    print("=== AlphaTag Validator Test Examples ===\n")
    
    for i, (tag, business) in enumerate(test_cases, 1):
        print(f"Test {i}: Tag '{tag}' for business '{business}'")
        result = validator.validate_tag_for_business(tag, business)
        
        print(f"  Valid: {'✓' if result['valid'] else '✗'}")
        print(f"  Relevant: {'✓' if result['relevant'] else '✗'}")
        print(f"  Score: {result['relevance_score']:.2f}")
        print(f"  Message: {result['message']}")
        print()
    
    print("=== Tag Suggestions Examples ===\n")
    
    suggestion_tests = [
        "Tech Solutions Inc",
        "Mario's Pizza Palace", 
        "ABC Corporation",
        "Green Energy Systems",
        "Digital Marketing Pro"
    ]
    
    for business in suggestion_tests:
        suggestions = validator.suggest_tags(business)
        print(f"Business: {business}")
        print(f"Suggested tags: {', '.join(suggestions)}")
        print()


if __name__ == '__main__':
    run_examples()