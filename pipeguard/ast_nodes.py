"""Immutable abstract syntax tree nodes for the PipeGuard DSL."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Stage:
    """A pipeline stage and its declared operations.

    Invariant: name is non-empty; all collections contain non-empty strings.
    """
    name: str
    commands: tuple[str, ...]
    dependencies: tuple[str, ...]
    target: str | None = None


@dataclass(frozen=True)
class Pipeline:
    """A named pipeline containing ordered stages.

    Invariant: name is non-empty and stages preserve source declaration order.
    """
    name: str
    stages: tuple[Stage, ...]
