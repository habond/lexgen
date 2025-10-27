"""Tests for lexer generation and tokenization.

This file contains test stubs to guide your implementation.
Uncomment tests as you implement the corresponding functionality.
"""

from pathlib import Path

import pytest

from lexgen.lexer import Lexer, Token, generate_lexer
from lexgen.parser import TokenRule

# Test data directory
EXAMPLES_DIR = Path(__file__).parent.parent.parent / "examples"


def test_token_creation() -> None:
    """Test that Token dataclass can be created."""
    token = Token(type="NUMBER", value="123", line=1, column=1)
    assert token.type == "NUMBER"
    assert token.value == "123"
    assert token.line == 1
    assert token.column == 1


def test_lexer_initialization() -> None:
    """Test that Lexer can be initialized with rules."""
    rules = [
        TokenRule(name="NUMBER", pattern=r"[0-9]+"),
        TokenRule(name="PLUS", pattern=r"\+"),
    ]
    lexer = Lexer(rules)
    assert lexer.rules is not None
    assert len(lexer.rules) == 2


# Uncomment when you implement basic tokenization
def test_tokenize_single_number() -> None:
    """Test tokenizing a single number."""
    rules = [TokenRule(name="NUMBER", pattern=r"[0-9]+")]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("123")

    assert len(tokens) == 1
    assert tokens[0].type == "NUMBER"
    assert tokens[0].value == "123"
    assert tokens[0].line == 1
    assert tokens[0].column == 1


def test_tokenize_multiple_tokens() -> None:
    """Test tokenizing multiple tokens."""
    rules = [
        TokenRule(name="NUMBER", pattern=r"[0-9]+"),
        TokenRule(name="PLUS", pattern=r"\+"),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("1+2")

    assert len(tokens) == 3
    assert tokens[0].type == "NUMBER"
    assert tokens[0].value == "1"
    assert tokens[1].type == "PLUS"
    assert tokens[1].value == "+"
    assert tokens[2].type == "NUMBER"
    assert tokens[2].value == "2"


def test_tokenize_with_whitespace() -> None:
    """Test that whitespace tokens are generated."""
    rules = [
        TokenRule(name="WHITESPACE", pattern=r"\s+"),
        TokenRule(name="NUMBER", pattern=r"[0-9]+"),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("1 2")

    assert len(tokens) == 3
    assert tokens[0].type == "NUMBER"
    assert tokens[1].type == "WHITESPACE"
    assert tokens[1].value == " "
    assert tokens[2].type == "NUMBER"


def test_position_tracking() -> None:
    """Test that line and column numbers are tracked correctly."""
    rules = [
        TokenRule(name="NUMBER", pattern=r"[0-9]+"),
        TokenRule(name="NEWLINE", pattern=r"\n"),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("1\n2")

    assert tokens[0].line == 1
    assert tokens[0].column == 1
    assert tokens[1].line == 1  # newline is on line 1
    assert tokens[1].column == 2
    assert tokens[2].line == 2  # next token is on line 2
    assert tokens[2].column == 1


def test_longest_match() -> None:
    """Test that longest match wins."""
    rules = [
        TokenRule(name="WHILE", pattern=r"while"),
        TokenRule(name="IDENTIFIER", pattern=r"[a-z]+"),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("while")

    assert len(tokens) == 1
    assert tokens[0].type == "WHILE"  # Not IDENTIFIER
    assert tokens[0].value == "while"


def test_priority_order() -> None:
    """Test that earlier rules have higher priority in case of tie."""
    rules = [
        TokenRule(name="KEYWORD", pattern=r"if"),
        TokenRule(name="IDENTIFIER", pattern=r"[a-z]+"),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("if")

    assert len(tokens) == 1
    assert tokens[0].type == "KEYWORD"  # Not IDENTIFIER


def test_invalid_input() -> None:
    """Test that invalid input raises an error."""
    rules = [TokenRule(name="NUMBER", pattern=r"[0-9]+")]
    lexer = Lexer(rules)

    with pytest.raises(ValueError, match="Unexpected character"):
        lexer.tokenize("abc")


def test_generate_lexer_from_file() -> None:
    """Test generating a lexer from a grammar file."""
    lexer = generate_lexer(EXAMPLES_DIR / "simple" / "simple.grammar")
    tokens = lexer.tokenize("123 abc")

    # WHITESPACE has @skip, so should only have: NUMBER, IDENTIFIER
    assert len(tokens) == 2
    assert tokens[0].type == "NUMBER"
    assert tokens[1].type == "IDENTIFIER"


def test_skip_tokens() -> None:
    """Test that tokens with skip=True are filtered out."""
    rules = [
        TokenRule(name="WHITESPACE", pattern=r"\s+", skip=True),
        TokenRule(name="COMMENT", pattern=r"#[^\n]*", skip=True),
        TokenRule(name="NUMBER", pattern=r"[0-9]+", skip=False),
        TokenRule(name="IDENTIFIER", pattern=r"[a-z]+", skip=False),
    ]
    lexer = Lexer(rules)
    tokens = lexer.tokenize("hello 123 # this is a comment")

    # Should only get NUMBER and IDENTIFIER (WHITESPACE and COMMENT skipped)
    assert len(tokens) == 2
    assert tokens[0].type == "IDENTIFIER"
    assert tokens[0].value == "hello"
    assert tokens[1].type == "NUMBER"
    assert tokens[1].value == "123"


def test_calculator_lexer() -> None:
    """Test lexer with calculator grammar."""
    lexer = generate_lexer(EXAMPLES_DIR / "calculator" / "calculator.grammar")
    tokens = lexer.tokenize("x = 1 + 2 * 3")

    # WHITESPACE has @skip, so should be automatically filtered out
    assert len(tokens) == 7
    assert tokens[0].type == "IDENTIFIER"
    assert tokens[1].type == "ASSIGN"
    assert tokens[2].type == "NUMBER"
    assert tokens[3].type == "PLUS"
    assert tokens[4].type == "NUMBER"
    assert tokens[5].type == "MULTIPLY"
    assert tokens[6].type == "NUMBER"
