#!/usr/bin/env python3
"""Command-line interface for lexgen.

Provides two modes:
1. Show grammar rules: lexgen <grammar_file>
2. Tokenize input file: lexgen <grammar_file> <input_file>

Example:
    lexgen examples/simple/simple.grammar
    lexgen examples/simple/simple.grammar examples/simple/example.txt
"""

import sys
from pathlib import Path

from lexgen.lexer import generate_lexer
from lexgen.parser import load_grammar

# CLI argument counts
MIN_ARGS = 2
MAX_ARGS = 3
SHOW_GRAMMAR_ARGS = 2


def print_usage() -> None:
    """Print usage information."""
    print("Usage:", file=sys.stderr)
    print("  lexgen <grammar_file>                Show grammar rules", file=sys.stderr)
    print("  lexgen <grammar_file> <input_file>   Tokenize input file", file=sys.stderr)
    print("\nExamples:", file=sys.stderr)
    print("  lexgen examples/simple/simple.grammar", file=sys.stderr)
    print("  lexgen examples/simple/simple.grammar examples/simple/example.txt", file=sys.stderr)


def show_grammar(grammar_file: Path) -> None:
    """Load and display grammar rules.

    Args:
        grammar_file: Path to the .grammar file
    """
    try:
        rules = load_grammar(grammar_file)
    except Exception as e:
        print(f"Error parsing grammar: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Parsed grammar from: {grammar_file}")
    print(f"Found {len(rules)} token rules:\n")

    for i, rule in enumerate(rules, 1):
        print(f"{i:3d}. {rule.name:20s} -> {rule.pattern}")


def tokenize_file(grammar_file: Path, input_file: Path) -> None:
    """Tokenize an input file using the specified grammar.

    Args:
        grammar_file: Path to the .grammar file
        input_file: Path to the input file to tokenize
    """
    # Read input text
    try:
        text = input_file.read_text()
    except Exception as e:
        print(f"Error reading input file: {e}", file=sys.stderr)
        sys.exit(1)

    # Generate lexer and tokenize
    try:
        lexer = generate_lexer(grammar_file)
        tokens = lexer.tokenize(text)
    except Exception as e:
        print(f"Error tokenizing input: {e}", file=sys.stderr)
        sys.exit(1)

    # Print results
    print(f"Tokenized: {input_file}")
    print(f"Using grammar: {grammar_file}")
    print(f"Found {len(tokens)} tokens:\n")

    for i, token in enumerate(tokens, 1):
        value_repr = repr(token.value)
        print(f"{i:4d}. {token.type:20s} {value_repr:30s} at {token.line}:{token.column}")


def main() -> None:
    """Main CLI entry point."""
    argc = len(sys.argv)

    if argc < MIN_ARGS or argc > MAX_ARGS:
        print_usage()
        sys.exit(1)

    grammar_file = Path(sys.argv[1])

    # Validate grammar file
    if not grammar_file.exists():
        print(f"Error: File not found: {grammar_file}", file=sys.stderr)
        sys.exit(1)

    if not grammar_file.is_file():
        print(f"Error: Not a file: {grammar_file}", file=sys.stderr)
        sys.exit(1)

    # Show grammar rules or tokenize input
    if argc == SHOW_GRAMMAR_ARGS:
        show_grammar(grammar_file)
    else:
        input_file = Path(sys.argv[2])

        # Validate input file
        if not input_file.exists():
            print(f"Error: File not found: {input_file}", file=sys.stderr)
            sys.exit(1)

        if not input_file.is_file():
            print(f"Error: Not a file: {input_file}", file=sys.stderr)
            sys.exit(1)

        tokenize_file(grammar_file, input_file)


if __name__ == "__main__":
    main()
