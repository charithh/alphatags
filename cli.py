#!/usr/bin/env python3

import argparse
import sys
import os
from alphatag_validator import AlphaTagValidator


def main():
    parser = argparse.ArgumentParser(
        description='Validate alphanumeric tags against business names',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py -t "tech" -b "Tech Solutions Inc"
  python cli.py -t "abc123" -b "ABC Company" --suggest
  python cli.py -t "foodtech" -b "infineIT Solutions" --anthropic-key YOUR_KEY
  python cli.py --interactive
        """
    )
    
    parser.add_argument('-t', '--tag', help='The alphatag to validate')
    parser.add_argument('-b', '--business', help='The business name to validate against')
    parser.add_argument('-s', '--suggest', action='store_true', 
                       help='Suggest relevant tags for the business')
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='Run in interactive mode')
    parser.add_argument('--min-score', type=float, default=0.3,
                       help='Minimum relevance score (default: 0.3)')
    parser.add_argument('--anthropic-key', help='Anthropic API key for LLM suggestions (recommended)')
    parser.add_argument('--openai-key', help='OpenAI API key for LLM suggestions')
    parser.add_argument('--llm-model', help='LLM model to use (e.g., gpt-3.5-turbo, claude-3-haiku-20240307)')
    
    args = parser.parse_args()
    
    # Initialize LLM integration
    llm_provider = None
    llm_api_key = None
    llm_model = args.llm_model
    
    if args.anthropic_key:
        llm_provider = "anthropic"
        llm_api_key = args.anthropic_key
    elif args.openai_key:
        llm_provider = "openai"
        llm_api_key = args.openai_key
    elif os.getenv('ANTHROPIC_API_KEY'):
        llm_provider = "anthropic"
        llm_api_key = os.getenv('ANTHROPIC_API_KEY')
    elif os.getenv('OPENAI_API_KEY'):
        llm_provider = "openai"
        llm_api_key = os.getenv('OPENAI_API_KEY')
    
    validator = AlphaTagValidator(llm_provider, llm_api_key, llm_model)
    validator.min_relevance_score = args.min_score
    
    if args.interactive:
        run_interactive_mode(validator)
    elif args.tag and args.business:
        result = validator.validate_tag_for_business(args.tag, args.business)
        print_result(result)
        
        if args.suggest or not result['relevant']:
            print_suggestions(result, args.business)
    else:
        parser.print_help()
        sys.exit(1)


def run_interactive_mode(validator):
    print("=== AlphaTag Validator (Interactive Mode) ===")
    print("Type 'quit' or 'exit' to stop\n")
    
    while True:
        try:
            business_name = input("Enter business name: ").strip()
            if business_name.lower() in ['quit', 'exit']:
                break
                
            if not business_name:
                print("Business name cannot be empty.\n")
                continue
            
            tag = input("Enter alphatag to validate: ").strip()
            if tag.lower() in ['quit', 'exit']:
                break
                
            if not tag:
                print("Tag cannot be empty.\n")
                continue
            
            result = validator.validate_tag_for_business(tag, business_name)
            print_result(result)
            
            if not result['relevant'] or input("Show tag suggestions? (y/n): ").strip().lower() in ['y', 'yes']:
                print_suggestions(result, business_name)
            
            print("-" * 50)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except EOFError:
            print("\nGoodbye!")
            break


def print_result(result):
    print(f"\nValidation Result:")
    print(f"Format Valid: {'✓' if result['valid'] else '✗'}")
    print(f"Relevant: {'✓' if result['relevant'] else '✗'}")
    print(f"Score: {result['relevance_score']:.2f}")
    print(f"Message: {result['message']}")


def print_suggestions(result, business_name):
    """Print both regular and LLM-powered suggestions"""
    suggestions = result.get('suggestions', [])
    llm_suggestions = result.get('llm_suggestions', [])
    
    if llm_suggestions:
        print(f"\n🤖 AI-Powered Suggestions for '{business_name}':")
        for i, suggestion in enumerate(llm_suggestions, 1):
            print(f"  {i}. {suggestion}")
    
    if suggestions:
        print(f"\n💡 Rule-Based Suggestions for '{business_name}':")
        for suggestion in suggestions:
            print(f"  - {suggestion}")
    
    if not suggestions and not llm_suggestions:
        print("\nNo suggestions available. Consider setting up LLM integration with --anthropic-key or --openai-key.")


if __name__ == '__main__':
    main()