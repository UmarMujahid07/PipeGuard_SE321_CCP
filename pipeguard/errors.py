"""Typed exceptions raised by PipeGuard."""
class PipeGuardError(Exception):
    """Base exception for expected PipeGuard failures."""


class InputValidationError(PipeGuardError):
    """Raised when source input violates size or type constraints."""


class LexError(PipeGuardError):
    """Raised when the lexer encounters an illegal character."""

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"{message} at line {line}, column {column}")
        self.line = line
        self.column = column


class ParseError(PipeGuardError):
    """Raised when a token sequence violates the DSL grammar."""

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"{message} at line {line}, column {column}")
        self.line = line
        self.column = column


class SemanticError(PipeGuardError):
    """Raised when a parsed AST violates pipeline policy rules."""
