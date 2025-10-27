# lexgen

A lexer generator that transforms grammars into tokenizers.

## Overview

**lexgen** is a tool for building lexical analyzers (lexers). Given a formal grammar specification, lexgen generates a tokenizer that can break input text into a sequence of tokens according to the grammar rules.

## Purpose

The primary goal of lexgen is to:
- Accept a grammar definition as input
- Transform the grammar into a working tokenizer
- Output a set of tokens that represent the lexical structure of input text

## Use Cases

Lexgen is useful for:
- Building compilers and interpreters
- Creating domain-specific languages (DSLs)
- Parsing structured text formats
- Syntax highlighting
- Text processing and validation

## Grammar Format

lexgen uses a simple, regex-based grammar format for defining tokens.

### Format

```
TOKEN_NAME: /pattern/ [@attribute ...]
```

- **TOKEN_NAME**: Uppercase identifier for the token type
- **pattern**: Regular expression pattern wrapped in forward slashes
- **@attribute**: Optional attributes (e.g., `@skip` to exclude from output)

### Example Grammar

```
# Simple calculator tokens

# Whitespace (skipped during tokenization)
WHITESPACE: /\s+/ @skip

# Literals
NUMBER: /[0-9]+/
IDENTIFIER: /[a-zA-Z_][a-zA-Z0-9_]*/

# Operators
PLUS: /\+/
MINUS: /-/
MULTIPLY: /\*/
DIVIDE: /\//

# Delimiters
LPAREN: /\(/
RPAREN: /\)/
```

**Note**: Patterns must be wrapped in `/` delimiters. To include a literal `/` in your pattern, escape it with `\/`.

### Features

- **Comments**: Lines starting with `#` are ignored
- **Blank lines**: Ignored for readability
- **Pattern syntax**: Standard regex (character classes, quantifiers, grouping, etc.)
- **Attributes**: `@skip` to exclude tokens from output (useful for whitespace/comments)
- **Matching rules**:
  - Longest match wins (when multiple rules match)
  - Earlier definitions have higher priority for same-length matches
  - Position tracking: Line and column numbers (1-indexed)

### Token Output

The lexer produces tokens with:
- **type**: The TOKEN_NAME
- **value**: The matched text
- **line**: Line number (1-indexed)
- **column**: Column number (1-indexed)

## Usage

### Command Line

The CLI supports two modes:

**Show grammar rules:**
```bash
python -m lexgen.cli examples/simple/simple.grammar
```

Output:
```
Parsed grammar from: examples/simple/simple.grammar
Found 3 token rules:

  1. WHITESPACE           -> /\s+/
  2. NUMBER               -> /[0-9]+/
  3. IDENTIFIER           -> /[a-zA-Z_]+/
```

**Tokenize input file:**
```bash
python -m lexgen.cli examples/simple/simple.grammar examples/simple/example.txt
```

Output:
```
Tokenized: examples/simple/example.txt
Using grammar: examples/simple/simple.grammar
Found 54 tokens:

   1. NUMBER               '123'                          at 1:1
   2. IDENTIFIER           'abc'                          at 1:5
   ...
```

### Python API

**Parse a grammar file:**
```python
from lexgen.parser import load_grammar

# Load a grammar file
rules = load_grammar("examples/simple/simple.grammar")

# Iterate through token rules
for rule in rules:
    print(f"{rule.name}: {rule.pattern} (skip={rule.skip})")
```

**Tokenize text:**
```python
from lexgen.lexer import generate_lexer

# Generate lexer from grammar file
lexer = generate_lexer("examples/simple/simple.grammar")

# Tokenize input text
tokens = lexer.tokenize("123 abc")

# Process tokens
for token in tokens:
    print(f"{token.type}: {token.value} at {token.line}:{token.column}")
```

### Example Grammars

The [examples/](examples/) directory contains sample grammar files with example inputs:
- [simple/](examples/simple/) - Basic tokens (whitespace, numbers, identifiers)
- [calculator/](examples/calculator/) - Arithmetic calculator with operators
- [json/](examples/json/) - JSON tokenizer

Each directory contains:
- `.grammar` file - Token definitions
- Example input file - Sample text to tokenize

## Implementation

### Components

- **Grammar Parser** ([src/lexgen/parser.py](src/lexgen/parser.py)) - Uses Lark to parse `.grammar` files into `TokenRule` objects
- **Lexer** ([src/lexgen/lexer.py](src/lexgen/lexer.py)) - Regex-based tokenizer with longest-match and priority rules
- **CLI** ([src/lexgen/cli.py](src/lexgen/cli.py)) - Command-line interface for grammar inspection and tokenization
- **Grammar Definition** ([src/lexgen/grammar.lark](src/lexgen/grammar.lark)) - Lark grammar for parsing our grammar format

### Architecture

1. Grammar files (`.grammar`) are parsed using Lark
2. Lark's Transformer converts parse tree into `TokenRule` objects
3. Each `TokenRule` contains: token name, regex pattern, and skip flag
4. Lexer compiles patterns and tokenizes input using greedy matching
5. Tokens with `skip=True` are filtered from output

## Project Status

**Current Status**: Feature complete! ✅

**Completed**:
- ✅ Grammar format specification with `/pattern/` syntax
- ✅ Lark-based grammar parser
- ✅ `@skip` attribute support for filtering tokens
- ✅ Regex-based lexer with longest-match algorithm
- ✅ Position tracking (line and column numbers)
- ✅ Command-line interface (show rules and tokenize)
- ✅ Example grammar files with sample inputs
- ✅ Comprehensive test suite (15 tests, 100% passing)
- ✅ Full type safety (zero `Any` types, strict mypy)
- ✅ Code quality (ruff linting, formatted)

## Development

See [CLAUDE.md](CLAUDE.md) for development guidelines.

### Setup

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
./venv/bin/pip install -r requirements-dev.txt
```

### Testing

```bash
./venv/bin/pytest
```

### Code Quality

```bash
# Linting
./venv/bin/ruff check .

# Type checking
./venv/bin/mypy .
```
