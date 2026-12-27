"""Lexer for the PipeGuard pipeline policy language."""
from .errors import InputValidationError, LexError
from .tokens import Token

KEYWORDS = {"pipeline": "PIPELINE", "stage": "STAGE", "run": "RUN",
            "requires": "REQUIRES", "target": "TARGET"}
PUNCTUATION = {"{": "LBRACE", "}": "RBRACE"}
MAX_SOURCE_LENGTH = 50_000
MAX_TOKENS = 10_000


def tokenize(source: str) -> list[Token]:
    """Convert source text into positioned tokens.

    Preconditions: source is a string and contains at most MAX_SOURCE_LENGTH chars.
    Postconditions: returned tokens preserve source order and end with EOF.
    Invariant: each token has a 1-based line and column.
    """
    if not isinstance(source, str):
        raise InputValidationError("Source must be text.")
    if not source.strip():
        raise InputValidationError("Source is empty.")
    if len(source) > MAX_SOURCE_LENGTH:
        raise InputValidationError(
            f"Source exceeds the {MAX_SOURCE_LENGTH:,}-character limit."
        )

    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    length = len(source)

    while i < length:
        ch = source[i]
        if ch in " \t\r":
            i += 1
            col += 1
            continue
        if ch == "\n":
            i += 1
            line += 1
            col = 1
            continue
        if ch == "#":
            while i < length and source[i] != "\n":
                i += 1
                col += 1
            continue
        if ch in PUNCTUATION:
            tokens.append(Token(PUNCTUATION[ch], ch, line, col))
            i += 1
            col += 1
        elif ch == '"':
            start_line, start_col = line, col
            i += 1
            col += 1
            chars: list[str] = []
            while i < length and source[i] != '"':
                if source[i] == "\n":
                    raise LexError("Unterminated string literal", start_line, start_col)
                if source[i] == "\\":
                    i += 1
                    col += 1
                    if i >= length or source[i] not in ('"', "\\"):
                        raise LexError("Unsupported string escape", line, col)
                    chars.append(source[i])
                else:
                    chars.append(source[i])
                i += 1
                col += 1
            if i >= length:
                raise LexError("Unterminated string literal", start_line, start_col)
            i += 1
            col += 1
            value = "".join(chars)
            if not value.strip():
                raise LexError("String literal cannot be empty", start_line, start_col)
            tokens.append(Token("STRING", value, start_line, start_col))
        elif ch.isalpha() or ch == "_":
            start, start_col = i, col
            while i < length and (source[i].isalnum() or source[i] in "_-"):
                i += 1
                col += 1
            word = source[start:i]
            tokens.append(Token(KEYWORDS.get(word, "IDENT"), word, line, start_col))
        else:
            raise LexError(f"Illegal character {ch!r}", line, col)

        if len(tokens) > MAX_TOKENS:
            raise InputValidationError(f"Token count exceeds {MAX_TOKENS:,}.")
    tokens.append(Token("EOF", "", line, col))
    return tokens
