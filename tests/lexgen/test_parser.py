"""Tests for grammar parser."""

from pathlib import Path

from lexgen.parser import TokenRule, load_grammar

SIMPLE_GRAMMAR_RULE_COUNT = 3
MIN_CALCULATOR_RULES = 10
MIN_JSON_RULES = 5


def test_load_simple_grammar() -> None:
    """Test loading the simple grammar example."""
    grammar_path = Path(__file__).parent.parent.parent / "examples" / "simple" / "simple.grammar"
    rules = load_grammar(grammar_path)

    assert len(rules) == SIMPLE_GRAMMAR_RULE_COUNT
    assert rules[0] == TokenRule(name="WHITESPACE", pattern=r"\s+", skip=True)
    assert rules[1] == TokenRule(name="NUMBER", pattern=r"[0-9]+", skip=False)
    assert rules[2] == TokenRule(name="IDENTIFIER", pattern=r"[a-zA-Z_]+", skip=False)


def test_load_calculator_grammar() -> None:
    """Test loading the calculator grammar example."""
    grammar_path = (
        Path(__file__).parent.parent.parent / "examples" / "calculator" / "calculator.grammar"
    )
    rules = load_grammar(grammar_path)

    # Should have multiple rules
    assert len(rules) > MIN_CALCULATOR_RULES

    # Check first few rules
    assert rules[0] == TokenRule(name="WHITESPACE", pattern=r"\s+", skip=True)
    assert rules[1] == TokenRule(name="NUMBER", pattern=r"[0-9]+(\.[0-9]+)?", skip=False)
    assert rules[2] == TokenRule(name="IDENTIFIER", pattern=r"[a-zA-Z_][a-zA-Z0-9_]*", skip=False)

    # Check that PLUS is present
    plus_rule = next((r for r in rules if r.name == "PLUS"), None)
    assert plus_rule is not None
    assert plus_rule.pattern == r"\+"
    assert plus_rule.skip is False


def test_load_json_grammar() -> None:
    """Test loading the JSON grammar example."""
    grammar_path = Path(__file__).parent.parent.parent / "examples" / "json" / "json.grammar"
    rules = load_grammar(grammar_path)

    # Should have multiple rules
    assert len(rules) > MIN_JSON_RULES

    # Check for specific tokens
    token_names = {rule.name for rule in rules}
    assert "WHITESPACE" in token_names
    assert "TRUE" in token_names
    assert "FALSE" in token_names
    assert "NULL" in token_names
    assert "NUMBER" in token_names
    assert "STRING" in token_names

    # Check that WHITESPACE has skip=True
    whitespace_rule = next((r for r in rules if r.name == "WHITESPACE"), None)
    assert whitespace_rule is not None
    assert whitespace_rule.skip is True

    # Check that other tokens don't have skip
    true_rule = next((r for r in rules if r.name == "TRUE"), None)
    assert true_rule is not None
    assert true_rule.skip is False
