import json
import re
from typing import List, Optional
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class LLMTagSuggester:
    def __init__(self, provider: str = "anthropic", api_key: Optional[str] = None, model: Optional[str] = None):
        self.provider = provider.lower()
        self.api_key = api_key
        
        if self.provider == "anthropic":
            self.model = model or "claude-3-haiku-20240307"
            if ANTHROPIC_AVAILABLE and api_key:
                self.client = anthropic.Anthropic(api_key=api_key)
            else:
                self.client = None
        elif self.provider == "openai":
            self.model = model or "gpt-3.5-turbo"
            if OPENAI_AVAILABLE and api_key:
                openai.api_key = api_key
                self.client = openai.OpenAI(api_key=api_key)
            else:
                self.client = None
        else:
            raise ValueError("Unsupported provider. Use 'openai' or 'anthropic'")
    
    def is_available(self) -> bool:
        return self.client is not None
    
    def _clean_alphatag(self, tag: str) -> str:
        cleaned = re.sub(r'[^a-zA-Z0-9]', '', tag)
        return cleaned[:20] if len(cleaned) > 20 else cleaned
    
    def _create_prompt(self, business_name: str, failed_tag: Optional[str] = None, num_suggestions: int = 5) -> str:
        base_prompt = f"""Generate {num_suggestions} relevant alphanumeric tags for the business "{business_name}".

Requirements:
- Tags must be 2-20 characters long
- Only letters and numbers (no spaces, symbols, or special characters)
- Tags should be highly relevant to the business name, industry, or services
- Consider abbreviations, initials, key words, and creative combinations
- Make them memorable and brandable

Business: {business_name}"""

        if failed_tag:
            base_prompt += f"""
            
The user tried "{failed_tag}" but it wasn't relevant enough. Provide better alternatives that are more closely related to "{business_name}"."""

        base_prompt += """

Return only a JSON array of strings, like: ["tag1", "tag2", "tag3", "tag4", "tag5"]"""

        return base_prompt
    
    def generate_suggestions(self, business_name: str, failed_tag: Optional[str] = None, num_suggestions: int = 5) -> List[str]:
        if not self.is_available():
            return self._fallback_suggestions(business_name, failed_tag, num_suggestions)
        
        prompt = self._create_prompt(business_name, failed_tag, num_suggestions)
        
        try:
            if self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=200,
                    messages=[
                        {"role": "user", "content": f"You are a branding expert that creates relevant alphanumeric tags for businesses. Return only valid JSON arrays.\n\n{prompt}"}
                    ],
                    temperature=0.7
                )
                content = response.content[0].text.strip()
            
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a branding expert that creates relevant alphanumeric tags for businesses. Return only valid JSON arrays."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=200,
                    temperature=0.7
                )
                content = response.choices[0].message.content.strip()
            
            suggestions = self._parse_response(content)
            if suggestions:
                return [self._clean_alphatag(tag) for tag in suggestions if self._clean_alphatag(tag)]
            
        except Exception as e:
            print(f"LLM API error: {e}")
        
        return self._fallback_suggestions(business_name, failed_tag, num_suggestions)
    
    def _parse_response(self, content: str) -> List[str]:
        try:
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            # Try parsing the entire content as JSON first
            data = json.loads(content)
            if isinstance(data, list):
                return [str(item) for item in data]
        except (json.JSONDecodeError, KeyError):
            # Look for JSON array in the response text
            import re
            json_match = re.search(r'\[.*?\]', content, re.DOTALL)
            if json_match:
                try:
                    json_str = json_match.group(0)
                    data = json.loads(json_str)
                    if isinstance(data, list):
                        return [str(item) for item in data]
                except json.JSONDecodeError:
                    pass
            
            # Fallback to line parsing
            lines = content.strip().split('\n')
            suggestions = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('[') and not line.startswith(']'):
                    clean_line = re.sub(r'^[-*•]\s*', '', line)
                    clean_line = re.sub(r'^"\s*|\s*"$', '', clean_line)
                    clean_line = re.sub(r'^[\d.]+\s*', '', clean_line)
                    if clean_line and not clean_line.lower().startswith('here are'):
                        suggestions.append(clean_line)
            return suggestions[:5]
        
        return []
    
    def _fallback_suggestions(self, business_name: str, failed_tag: Optional[str], num_suggestions: int) -> List[str]:
        business_lower = business_name.lower()
        words = re.findall(r'\b\w+\b', business_lower)
        
        suggestions = []
        
        for word in words[:3]:
            if len(word) >= 2:
                suggestions.append(word)
        
        if len(words) > 1:
            initials = ''.join([word[0] for word in words[:4]])
            if len(initials) >= 2:
                suggestions.append(initials)
        
        for word in words:
            if len(word) > 4:
                suggestions.append(word[:4])
                suggestions.append(word[-4:])
        
        if len(words) >= 2:
            combo1 = words[0][:3] + words[1][:3]
            if len(combo1) <= 20:
                suggestions.append(combo1)
        
        common_tech_suffixes = ['tech', 'pro', 'hub', 'lab', 'sys', 'net', 'dev']
        for word in words[:2]:
            for suffix in common_tech_suffixes:
                combo = word[:4] + suffix
                if len(combo) <= 20:
                    suggestions.append(combo)
        
        unique_suggestions = []
        seen = set()
        for suggestion in suggestions:
            clean_suggestion = self._clean_alphatag(suggestion)
            if clean_suggestion and clean_suggestion not in seen and len(clean_suggestion) >= 2:
                unique_suggestions.append(clean_suggestion)
                seen.add(clean_suggestion)
                if len(unique_suggestions) >= num_suggestions:
                    break
        
        return unique_suggestions[:num_suggestions]