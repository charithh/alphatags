#!/usr/bin/env python3

import os
from llm_suggester import LLMTagSuggester

def debug_anthropic_response():
    suggester = LLMTagSuggester('anthropic', os.getenv('ANTHROPIC_API_KEY'))
    
    if not suggester.is_available():
        print("Anthropic API not available")
        return
    
    # Create the prompt
    prompt = suggester._create_prompt("infineIT Solutions Pvt", "foodtech", 5)
    print("=== PROMPT ===")
    print(prompt)
    print("\n" + "="*50 + "\n")
    
    try:
        # Make the API call
        response = suggester.client.messages.create(
            model=suggester.model,
            max_tokens=200,
            messages=[
                {"role": "user", "content": f"You are a branding expert that creates relevant alphanumeric tags for businesses. Return only valid JSON arrays.\n\n{prompt}"}
            ],
            temperature=0.7
        )
        
        raw_content = response.content[0].text
        print("=== RAW API RESPONSE ===")
        print(f"Response type: {type(raw_content)}")
        print(f"Response length: {len(raw_content)}")
        print(f"Response: '{raw_content}'")
        print("\n" + "="*50 + "\n")
        
        # Test the parsing
        print("=== PARSING DEBUG ===")
        content = raw_content.strip()
        print(f"After strip: '{content}'")
        
        if content.startswith('```json'):
            print("Found ```json prefix")
            content = content[7:]
        if content.endswith('```'):
            print("Found ``` suffix")
            content = content[:-3]
        content = content.strip()
        print(f"After markdown cleanup: '{content}'")
        
        try:
            import json
            data = json.loads(content)
            print(f"JSON parse successful! Type: {type(data)}")
            print(f"Data: {data}")
            if isinstance(data, list):
                print("Is list - success!")
                return [str(item) for item in data]
            else:
                print("Not a list!")
        except json.JSONDecodeError as e:
            print(f"JSON parse failed: {e}")
            print("Falling back to line parsing...")
            
            lines = content.strip().split('\n')
            print(f"Lines: {lines}")
            suggestions = []
            for i, line in enumerate(lines):
                print(f"Line {i}: '{line}'")
                line = line.strip()
                if line and not line.startswith('[') and not line.startswith(']'):
                    import re
                    clean_line = re.sub(r'^[-*•]\s*', '', line)
                    clean_line = re.sub(r'^"\s*|\s*"$', '', clean_line)
                    clean_line = re.sub(r'^[\d.]+\s*', '', clean_line)
                    print(f"  Cleaned: '{clean_line}'")
                    if clean_line:
                        suggestions.append(clean_line)
            print(f"Final suggestions: {suggestions[:5]}")
            return suggestions[:5]
            
    except Exception as e:
        print(f"API Error: {e}")
        return []

if __name__ == '__main__':
    debug_anthropic_response()