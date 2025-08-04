import re
import difflib
from typing import List, Tuple, Dict, Optional
from llm_suggester import LLMTagSuggester


class AlphaTagValidator:
    def __init__(self, llm_provider: str = "anthropic", llm_api_key: Optional[str] = None, llm_model: Optional[str] = None):
        self.min_tag_length = 2
        self.max_tag_length = 20
        self.min_relevance_score = 0.3
        self.llm_suggester = None
        
        if llm_api_key:
            try:
                self.llm_suggester = LLMTagSuggester(llm_provider, llm_api_key, llm_model)
            except Exception as e:
                print(f"Warning: LLM suggester initialization failed: {e}")
                self.llm_suggester = None
    
    def is_valid_alphatag(self, tag: str) -> Tuple[bool, str]:
        if not tag:
            return False, "Tag cannot be empty"
        
        if not re.match(r'^[a-zA-Z0-9]+$', tag):
            return False, "Tag must contain only alphanumeric characters"
        
        if len(tag) < self.min_tag_length:
            return False, f"Tag must be at least {self.min_tag_length} characters long"
        
        if len(tag) > self.max_tag_length:
            return False, f"Tag must be no more than {self.max_tag_length} characters long"
        
        return True, "Valid alphatag format"
    
    def calculate_relevance_score(self, tag: str, business_name: str) -> float:
        tag_lower = tag.lower()
        business_lower = business_name.lower()
        
        business_words = re.findall(r'\b\w+\b', business_lower)
        
        if tag_lower in business_lower:
            return 1.0
        
        max_score = 0.0
        for word in business_words:
            if tag_lower in word or word in tag_lower:
                score = min(len(tag_lower), len(word)) / max(len(tag_lower), len(word))
                max_score = max(max_score, score)
        
        for word in business_words:
            similarity = difflib.SequenceMatcher(None, tag_lower, word).ratio()
            max_score = max(max_score, similarity)
        
        business_initials = ''.join([word[0] for word in business_words if word])
        if tag_lower == business_initials:
            max_score = max(max_score, 0.8)
        
        return max_score
    
    def validate_tag_for_business(self, tag: str, business_name: str, include_llm_suggestions: bool = True) -> Dict:
        is_valid, format_message = self.is_valid_alphatag(tag)
        
        if not is_valid:
            result = {
                'valid': False,
                'relevant': False,
                'message': format_message,
                'relevance_score': 0.0,
                'suggestions': [],
                'llm_suggestions': []
            }
            
            if include_llm_suggestions:
                result['suggestions'] = self.suggest_tags(business_name)
                if self.llm_suggester and self.llm_suggester.is_available():
                    result['llm_suggestions'] = self.llm_suggester.generate_suggestions(business_name, tag)
            
            return result
        
        relevance_score = self.calculate_relevance_score(tag, business_name)
        is_relevant = relevance_score >= self.min_relevance_score
        
        if is_relevant:
            message = f"Tag '{tag}' is valid and relevant to '{business_name}' (score: {relevance_score:.2f})"
            suggestions = []
            llm_suggestions = []
        else:
            message = f"Tag '{tag}' is valid but not relevant enough to '{business_name}' (score: {relevance_score:.2f}, minimum: {self.min_relevance_score})"
            suggestions = self.suggest_tags(business_name) if include_llm_suggestions else []
            llm_suggestions = []
            
            if include_llm_suggestions and self.llm_suggester and self.llm_suggester.is_available():
                llm_suggestions = self.llm_suggester.generate_suggestions(business_name, tag)
        
        return {
            'valid': True,
            'relevant': is_relevant,
            'message': message,
            'relevance_score': relevance_score,
            'suggestions': suggestions,
            'llm_suggestions': llm_suggestions
        }
    
    def suggest_tags(self, business_name: str) -> List[str]:
        business_lower = business_name.lower()
        words = re.findall(r'\b\w+\b', business_lower)
        
        suggestions = []
        
        for word in words:
            if len(word) >= self.min_tag_length:
                suggestions.append(word)
        
        if len(words) > 1:
            initials = ''.join([word[0] for word in words])
            if len(initials) >= self.min_tag_length:
                suggestions.append(initials)
        
        for i, word in enumerate(words):
            if len(word) > 4:
                suggestions.append(word[:4])
            if i < len(words) - 1:
                combo = word[:3] + words[i+1][:3]
                if len(combo) <= self.max_tag_length:
                    suggestions.append(combo)
        
        return list(set(suggestions))[:5]