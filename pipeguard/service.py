"""Application service coordinating parsing and semantic validation."""
from dataclasses import dataclass
from .ast_nodes import Pipeline
from .errors import SemanticError
from .parser import parse
from .validator import validate_pipeline


@dataclass(frozen=True)
class AnalysisResult:
    pipeline: Pipeline
    valid: bool
    issues: tuple[str, ...]


def analyze(source: str) -> AnalysisResult:
    """Parse and validate source without executing any pipeline commands.

    Preconditions: source is user-provided DSL text.
    Postconditions: returns AST and diagnostics; never executes shell commands.
    """
    pipeline = parse(source)
    issues = tuple(validate_pipeline(pipeline))
    return AnalysisResult(pipeline, not issues, issues)


def require_valid(source: str) -> AnalysisResult:
    """Analyze source and raise SemanticError when policy violations exist."""
    result = analyze(source)
    if not result.valid:
        raise SemanticError("Pipeline policy validation failed: " + " ".join(result.issues))
    return result
