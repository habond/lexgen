"""Parser for lexgen grammar files.

This module provides functionality to parse .grammar files into TokenRule objects.
The grammar format is: TOKEN_NAME: /pattern/ [@attribute ...]

Example:
    WHITESPACE: /\\s+/ @skip
    NUMBER: /[0-9]+/
"""

from dataclasses import dataclass
from pathlib import Path

from lark import Lark, Token, Transformer

# Rule item indices for transformer (after filtering None values from SLASH tokens)
TOKEN_NAME_INDEX = 0
PATTERN_INDEX = 1
METADATA_INDEX = 2


@dataclass
class TokenRule:
    """Represents a token rule from a grammar file.

    Attributes:
        name: The token name (e.g., "NUMBER", "IDENTIFIER")
        pattern: The regex pattern to match
        skip: Whether to skip this token (not include in output)
    """

    name: str
    pattern: str
    skip: bool = False


class GrammarTransformer(Transformer[Token, list[TokenRule]]):
    """Transforms Lark parse tree into a list of TokenRule objects."""

    def start(self, items: list[TokenRule | None]) -> list[TokenRule]:
        """Process the start rule, filtering out None values from comments/newlines."""
        return [item for item in items if item is not None]

    def rule(self, items: list[str | list[str] | None]) -> TokenRule:
        """Transform a rule into a TokenRule dataclass.

        Args:
            items: List containing [token_name, None, pattern, None, optional_metadata]
                   (None values are from SLASH delimiters)

        Returns:
            TokenRule with name, pattern, and skip flag
        """
        # Filter out None values (from SLASH delimiters)
        filtered_items = [item for item in items if item is not None]

        # Now we have: [token_name, pattern, optional_metadata]
        token_name = str(filtered_items[TOKEN_NAME_INDEX])
        pattern = str(filtered_items[PATTERN_INDEX]).strip()

        # Check if metadata exists (third item)
        skip = False
        if len(filtered_items) > METADATA_INDEX and isinstance(
            filtered_items[METADATA_INDEX], list
        ):
            # filtered_items[METADATA_INDEX] is the list of attributes from metadata
            attributes = filtered_items[METADATA_INDEX]
            skip = "skip" in attributes

        return TokenRule(name=token_name, pattern=pattern, skip=skip)

    def TOKEN_NAME(self, token: Token) -> str:  # noqa: N802
        """Extract token name."""
        return str(token)

    def PATTERN(self, token: Token) -> str:  # noqa: N802
        """Extract pattern."""
        return str(token)

    def SLASH(self, _token: Token) -> None:  # noqa: N802
        """Ignore slash delimiters."""

    def metadata(self, items: list[str]) -> list[str]:
        """Process metadata - returns list of attribute names."""
        return items

    def attribute(self, items: list[str]) -> str:
        """Process a single attribute - returns the attribute name."""
        return items[0]

    def ATTRIBUTE_NAME(self, token: Token) -> str:  # noqa: N802
        """Extract attribute name."""
        return str(token)

    def COMMENT(self, _token: Token) -> None:  # noqa: N802
        """Ignore comments."""

    def NEWLINE(self, _token: Token) -> None:  # noqa: N802
        """Ignore newlines."""


def load_grammar(filepath: Path | str) -> list[TokenRule]:
    """Load and parse a grammar file.

    Args:
        filepath: Path to the .grammar file

    Returns:
        List of TokenRule objects representing the grammar
    """
    # Load the Lark grammar file
    grammar_path = Path(__file__).parent / "grammar.lark"
    with grammar_path.open("r") as f:
        lark_grammar = f.read()

    # Create parser
    parser = Lark(lark_grammar, parser="lalr")

    # Read the grammar file
    filepath = Path(filepath)
    with filepath.open("r") as f:
        content = f.read()

    # Parse and transform
    tree = parser.parse(content)
    transformer = GrammarTransformer()
    result = transformer.transform(tree)
    assert isinstance(result, list)
    return result
