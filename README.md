# AlphaTag Validator

An intelligent alphanumeric tag validation tool that checks tag relevance against business names using both rule-based algorithms and optional LLM-powered suggestions.

## Features

- **Format Validation**: Ensures tags are 2-20 characters, alphanumeric only
- **Relevance Scoring**: Multi-algorithm approach including:
  - Direct substring matching
  - Word similarity comparison  
  - Initial letter matching
  - Fuzzy string matching
- **LLM-Powered Suggestions**: Smart tag suggestions using OpenAI or Anthropic APIs
- **Flexible Interface**: Command-line with single-command and interactive modes

## Installation

```bash
# Install optional LLM dependencies
pip install -r requirements.txt
```

## Usage

### Basic Validation
```bash
python3 cli.py -t "tech" -b "Tech Solutions Inc"
```

### With LLM Suggestions (requires API key)
```bash
# Using OpenAI
python3 cli.py -t "foodtech" -b "infineIT Solutions Pvt" --openai-key YOUR_KEY

# Using Anthropic
python3 cli.py -t "foodtech" -b "infineIT Solutions Pvt" --anthropic-key YOUR_KEY

# Using environment variables
export OPENAI_API_KEY=your_key
python3 cli.py -t "foodtech" -b "infineIT Solutions Pvt"
```

### Interactive Mode
```bash
python3 cli.py --interactive
```

### Examples
```bash
# Run test examples
python3 test_examples.py
```

## API Key Setup

Set environment variables:
```bash
export OPENAI_API_KEY=your_openai_key
# OR
export ANTHROPIC_API_KEY=your_anthropic_key
```

## Validation Logic

The app uses 4 scoring algorithms:

1. **Exact Substring Match** (1.0): Tag appears in business name
2. **Word Overlap** (ratio): Tag overlaps with business words  
3. **Fuzzy Similarity** (0.0-1.0): Character-level similarity using difflib
4. **Initials Match** (0.8): Tag matches business name initials

Default minimum relevance score: 0.3 (configurable with `--min-score`)

## Files

- `alphatag_validator.py` - Core validation logic
- `llm_suggester.py` - LLM integration for smart suggestions
- `cli.py` - Command-line interface
- `test_examples.py` - Example usage and test cases