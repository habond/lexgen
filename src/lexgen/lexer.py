"""Lexer generation and tokenization.

This module provides functionality to generate lexers from grammar rules
and tokenize input text.

Features:
- Longest match wins: When multiple rules match, the longest match is selected
- Priority order: Earlier rules have higher priority for same-length matches
- Position tracking: Line and column numbers tracked incrementally (O(n))
- Token skipping: Rules with skip=True are filtered from output
"""

import re
from dataclasses import dataclass
from pathlib import Path

from lexgen.parser import TokenRule, load_grammar


@dataclass
class Rule:
    """Internal representation of a compiled token rule.

    Attributes:
        name: The token type name
        pattern: Compiled regex pattern
        skip: Whether to skip this token in output
    """

    name: str
    pattern: re.Pattern[str]
    skip: bool


@dataclass
class Token:
    """Represents a token produced by the lexer.

    Attributes:
        type: The token type (from TokenRule.name)
        value: The matched text
        line: Line number (1-indexed)
        column: Column number (1-indexed)
    """

    type: str
    value: str
    line: int
    column: int


class Lexer:
    """A lexer that tokenizes input text based on grammar rules.

    The lexer compiles TokenRule objects into a regex-based tokenizer.
    It follows these rules:
    - First match wins (rules are matched in order)
    - Longest match is preferred
    - Earlier rules have higher priority
    """

    def __init__(self, rules: list[TokenRule]) -> None:
        """Initialize the lexer with grammar rules.

        Args:
            rules: List of TokenRule objects defining the grammar
        """
        self.rules = {
            rule.name: Rule(rule.name, re.compile(rule.pattern), rule.skip) for rule in rules
        }

    def _get_location(
        self, text: str, start: int, end: int, line: int, column: int
    ) -> tuple[int, int]:
        """Update line and column position after processing a token."""
        matched_token_text = text[start:end]

        # Count newlines to update line number
        newline_count = matched_token_text.count("\n")
        line += newline_count

        # If there are newlines, column is distance from last newline
        # Otherwise, add token length to current column
        if newline_count > 0:
            column = len(matched_token_text) - matched_token_text.rfind("\n")
        else:
            column += len(matched_token_text)

        return line, column

    def _match_rules(self, text: str, pos: int) -> tuple[Rule, str, int, int]:
        best_rule = None
        best_value = None
        best_start = 0
        best_end = 0

        for rule in self.rules.values():
            match = rule.pattern.search(text, pos)
            if match is None or match.start() != pos:
                continue
            if match.end() > best_end:
                best_rule = rule
                best_value = match.group()
                best_start = match.start()
                best_end = match.end()

        if best_rule is None or best_value is None:
            raise ValueError("Unexpected character")

        return best_rule, best_value, best_start, best_end

    def tokenize(self, text: str) -> list[Token]:
        """Tokenize input text into a list of tokens.

        Args:
            text: The input text to tokenize

        Returns:
            List of Token objects

        Raises:
            ValueError: If the input contains invalid characters
        """
        pos = 0
        line = 1
        column = 1
        tokens = []

        while pos < len(text):
            rule, value, start, end = self._match_rules(text, pos)
            if not rule.skip:
                tokens.append(Token(rule.name, value, line, column))
            line, column = self._get_location(text, start, end, line, column)
            pos = end

        return tokens


def generate_lexer(grammar_file: Path | str) -> Lexer:
    """Generate a lexer from a grammar file.

    Args:
        grammar_file: Path to the .grammar file

    Returns:
        A Lexer instance ready to tokenize input
    """
    rules = load_grammar(grammar_file)
    return Lexer(rules)
