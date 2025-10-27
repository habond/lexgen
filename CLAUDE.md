# Claude Development Guidelines for lexgen

## Project Overview

**lexgen** is a lexer generator that transforms grammar specifications into tokenizers.

### Core Functionality
- **Input**: A formal grammar definition (`.grammar` files)
- **Process**: Transform the grammar into a working lexer
- **Output**: A tokenizer that produces a set of tokens from input text

### Purpose
This tool is designed for building lexical analyzers for compilers, interpreters, DSLs, and text processors.

### Current Implementation Status

**Phase 1 - Grammar Parser (COMPLETE)**:
- ✅ Grammar format defined: `TOKEN_NAME: pattern [@attribute]` syntax
- ✅ Lark-based parser implementation in `src/lexgen/parser.py`
- ✅ `TokenRule` dataclass for representing token definitions
- ✅ Attribute/metadata support: `@skip`, extensible for future attributes
- ✅ Example grammars: simple, calculator, JSON
- ✅ Full test coverage with pytest
- ✅ 100% type-safe (zero `Any` types used)

**Phase 2 - Lexer Generation (COMPLETE)**:
- ✅ Generate actual lexer/tokenizer from `TokenRule` list
- ✅ Implement token matching using regex patterns
- ✅ Handle longest match and priority rules
- ✅ Produce tokens with type, value, and position (line:column)
- ✅ Token skipping: `@skip` attribute filters tokens from output
- ✅ O(n) performance with incremental position tracking
- ✅ CLI tool for showing grammar rules and tokenizing files

### Key Files
- `src/lexgen/parser.py` - Grammar file parser
- `src/lexgen/lexer.py` - Lexer/tokenizer implementation
- `src/lexgen/cli.py` - Command-line interface
- `src/lexgen/grammar.lark` - Lark grammar definition for `.grammar` files
- `examples/*/` - Example grammar files with sample inputs
- `tests/lexgen/test_parser.py` - Parser tests
- `tests/lexgen/test_lexer.py` - Lexer tests

## Python Environment

### Virtual Environment
- **ALWAYS** use the virtual environment for running Python commands
- **ALWAYS** use the virtual environment for pip installations

Activate the virtual environment:
```bash
source venv/bin/activate
```

Run Python:
```bash
./venv/bin/python your_script.py
```

Install packages:
```bash
./venv/bin/pip install package_name
```

## Code Quality Standards

### Type Hints
- **ALWAYS** include type hints for all function parameters and return values
- **NEVER** use the `Any` type
- Use specific types from the `typing` module when needed (e.g., `List`, `Dict`, `Optional`, `Union`)
- For complex types, create TypedDict or use dataclasses

Example:
```python
from typing import Optional, List

def process_data(items: List[str], max_count: Optional[int] = None) -> dict[str, int]:
    result: dict[str, int] = {}
    # implementation
    return result
```

### Linting and Type Checking
- Code must pass `ruff` linting before committing
- Code must pass `mypy` type checking with strict mode
- Run checks before committing:
  ```bash
  ./venv/bin/ruff check .
  ./venv/bin/mypy .
  ```

## Grammar Format

### Basic Syntax

```
TOKEN_NAME: /pattern/ [@attribute ...]
```

Patterns must be wrapped in forward slashes (`/`). To include a literal forward slash in your pattern, escape it with a backslash (`\/`).

### Examples

Basic token definition:
```
NUMBER: /[0-9]+/
IDENTIFIER: /[a-zA-Z_][a-zA-Z0-9_]*/
```

Token with skip attribute (commonly used for whitespace/comments):
```
WHITESPACE: /\s+/ @skip
COMMENT: /#[^\n]*/ @skip
```

Pattern with escaped forward slash:
```
DIVIDE: /\//
URL_SEPARATOR: /https?:\/\//
```

### Attributes

- **`@skip`**: Tokens with this attribute are matched but filtered from the final token list
  - Useful for whitespace, comments, and other tokens not needed for parsing
  - Maintains position tracking while excluding tokens from output

### Future Extensibility

The attribute system is designed to support additional metadata:
- `@caseless` - Case-insensitive matching (not yet implemented)
- `@priority` - Explicit priority values (not yet implemented)
- Custom attributes can be added by extending the parser

## Project Structure
- Keep source code in `src/lexgen/` directory
- Tests go in `tests/lexgen/` directory (mirroring source structure)
- Configuration files at project root
- Example grammars organized in `examples/` directory:
  - `examples/simple/` - Basic numbers and identifiers
  - `examples/calculator/` - Arithmetic expressions
  - `examples/json/` - JSON tokens
  - Each subdirectory contains a `.grammar` file and example input file
- Grammar files use `.grammar` extension

## Dependencies

### Production
- `lark>=1.1.0` - Parser for grammar files

### Development
- `ruff>=0.1.0` - Fast Python linter
- `mypy>=1.7.0` - Static type checker (strict mode)
- `pytest>=7.4.0` - Testing framework
- `pytest-cov>=4.1.0` - Test coverage

## CLI Usage

The CLI supports two modes:

### Show Grammar Rules
Display all token rules from a grammar file:
```bash
./venv/bin/python -m lexgen.cli <grammar_file>
```

Example:
```bash
./venv/bin/python -m lexgen.cli examples/simple/simple.grammar
```

### Tokenize Input
Tokenize an input file using a grammar:
```bash
./venv/bin/python -m lexgen.cli <grammar_file> <input_file>
```

Example:
```bash
./venv/bin/python -m lexgen.cli examples/simple/simple.grammar examples/simple/example.txt
```

Output shows each token with:
- Token number
- Token type
- Token value (repr format)
- Position (line:column)

## Testing

Run all tests:
```bash
./venv/bin/pytest
```

Run specific test file:
```bash
./venv/bin/pytest tests/lexgen/test_parser.py -v
```

Run with verbose output:
```bash
./venv/bin/pytest -v
```

## Lexer Implementation Details

### Token Matching Algorithm
The lexer implements a greedy matching algorithm with the following behavior:
- **Longest match wins**: When multiple rules match, the longest match is selected
- **Priority order**: If multiple rules match the same length, the first rule in the grammar wins
- **Position tracking**: Line and column numbers are tracked incrementally (O(n) performance)
- **Token filtering**: Tokens marked with `@skip` are filtered from the output after matching

### Skip Token Implementation
- All tokens are matched and position is tracked, including skip tokens
- Skip tokens are filtered out before returning the final token list
- This ensures accurate position tracking for non-skipped tokens
- Commonly used for whitespace and comments that affect positions but aren't needed in the AST

### Performance Optimizations
- Uses `str.count()` and `str.rfind()` for efficient newline counting
- Incremental position tracking (not recalculating from start)
- Compiled regex patterns stored at initialization
- Skip filtering happens in O(n) time after tokenization

### Code Quality Practices
- Descriptive variable names: `best_rule`, `matched_token_text` (not `r`, `s`)
- No magic numbers: Use named constants
- Pythonic idioms: Avoid unnecessary parentheses in returns
- Comprehensive docstrings on all public methods

## Type Safety

This project maintains **zero `Any` types**. When working with third-party libraries like Lark:
- Use proper generic type parameters: `Transformer[Token, list[TokenRule]]`
- Import specific types: `Token`, `Tree`, etc.
- Use type assertions or validation when necessary
- Never add mypy ignore rules for missing types - figure out the correct typing instead

## Linting Configuration

### Disabled Rules
- `TRY003`: Long error messages allowed (disabled globally)
- `PLR2004`: Magic numbers allowed in tests only
- `EM101`: String literals in exceptions allowed
