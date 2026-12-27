"""Recursive-descent parser that builds the PipeGuard abstract syntax tree."""
from .ast_nodes import Pipeline, Stage
from .errors import ParseError
from .tokens import Token
from .lexer import tokenize


class Parser:
    """Parse tokens according to the PipeGuard EBNF grammar."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def current(self) -> Token:
        return self.tokens[self.position]

    def advance(self) -> Token:
        token = self.current()
        if token.kind != "EOF":
            self.position += 1
        return token

    def expect(self, kind: str, description: str) -> Token:
        token = self.current()
        if token.kind != kind:
            raise ParseError(
                f"Expected {description}, found {token.kind or 'end of input'}",
                token.line, token.column
            )
        return self.advance()

    def parse(self) -> Pipeline:
        self.expect("PIPELINE", "'pipeline'")
        name = self.expect("STRING", "pipeline name").value
        self.expect("LBRACE", "'{' after pipeline name")
        stages: list[Stage] = []
        while self.current().kind == "STAGE":
            stages.append(self.parse_stage())
        self.expect("RBRACE", "'}' after pipeline stages")
        self.expect("EOF", "end of input")
        if not stages:
            token = self.current()
            raise ParseError("Pipeline must contain at least one stage",
                             token.line, token.column)
        return Pipeline(name=name, stages=tuple(stages))

    def parse_stage(self) -> Stage:
        self.expect("STAGE", "'stage'")
        name = self.expect("STRING", "stage name").value
        self.expect("LBRACE", "'{' after stage name")
        commands: list[str] = []
        dependencies: list[str] = []
        target: str | None = None

        while self.current().kind in {"RUN", "REQUIRES", "TARGET"}:
            directive = self.advance()
            value = self.expect("STRING", "quoted directive value").value
            if directive.kind == "RUN":
                commands.append(value)
            elif directive.kind == "REQUIRES":
                dependencies.append(value)
            else:
                if target is not None:
                    raise ParseError("A stage may declare only one target",
                                     directive.line, directive.column)
                target = value

        self.expect("RBRACE", "'}' after stage directives")
        return Stage(name, tuple(commands), tuple(dependencies), target)


def parse(source: str) -> Pipeline:
    """Tokenize and parse source into an immutable AST.

    Preconditions: source is non-empty text within the configured size limit.
    Postconditions: returns a Pipeline or raises a documented PipeGuardError.
    """
    return Parser(tokenize(source)).parse()
