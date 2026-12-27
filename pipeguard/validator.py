"""Semantic validation for parsed pipeline ASTs."""
from collections import defaultdict
from .ast_nodes import Pipeline


def validate_pipeline(pipeline: Pipeline) -> list[str]:
    """Return all semantic policy violations; an empty list means valid.

    Preconditions: pipeline is a Pipeline AST.
    Postconditions: no mutation occurs; diagnostics are deterministic.
    Invariants checked: unique stage names, valid dependencies, acyclic graph,
    and each stage performs at least one operation.
    """
    issues: list[str] = []
    names = [stage.name for stage in pipeline.stages]
    known = set(names)

    if len(known) != len(names):
        seen: set[str] = set()
        for name in names:
            if name in seen:
                issues.append(f"Duplicate stage name: {name!r}.")
            seen.add(name)

    graph: dict[str, list[str]] = defaultdict(list)
    for stage in pipeline.stages:
        if not stage.commands and stage.target is None:
            issues.append(f"Stage {stage.name!r} has no run command or deployment target.")
        if stage.target is not None and not stage.dependencies:
            issues.append(
                f"Deployment stage {stage.name!r} must require at least one prior stage."
            )
        for dependency in stage.dependencies:
            if dependency not in known:
                issues.append(
                    f"Stage {stage.name!r} requires unknown stage {dependency!r}."
                )
            elif dependency == stage.name:
                issues.append(f"Stage {stage.name!r} cannot depend on itself.")
            else:
                graph[stage.name].append(dependency)

    # Iterative three-colour DFS avoids Python recursion-depth failures on
    # long, user-supplied dependency chains.
    state: dict[str, int] = {}  # 0/unseen, 1/active, 2/complete
    cycle_found = False
    for root in names:
        if state.get(root, 0) != 0:
            continue
        stack: list[tuple[str, bool]] = [(root, False)]
        while stack:
            node, exiting = stack.pop()
            if exiting:
                state[node] = 2
                continue
            current_state = state.get(node, 0)
            if current_state == 1:
                cycle_found = True
                continue
            if current_state == 2:
                continue
            state[node] = 1
            stack.append((node, True))
            for child in reversed(graph[node]):
                child_state = state.get(child, 0)
                if child_state == 1:
                    cycle_found = True
                elif child_state == 0:
                    stack.append((child, False))
    if cycle_found:
        issues.append("Dependency cycle detected; pipeline stages must form a DAG.")
    return issues
