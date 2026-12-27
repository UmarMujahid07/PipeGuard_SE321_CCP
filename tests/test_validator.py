from pipeguard.parser import parse
from pipeguard.validator import validate_pipeline
from pipeguard.service import analyze

def check(body):
    return validate_pipeline(parse(body))

def test_valid_pipeline_has_no_issues():
    assert check('pipeline "p" { stage "test" { run "pytest" } }') == []

def test_duplicate_stage_names_detected():
    issues = check('pipeline "p" { stage "x" { run "a" } stage "x" { run "b" } }')
    assert any("Duplicate stage" in issue for issue in issues)

def test_unknown_dependency_detected():
    issues = check('pipeline "p" { stage "x" { run "a" requires "missing" } }')
    assert any("unknown stage" in issue for issue in issues)

def test_self_dependency_detected():
    issues = check('pipeline "p" { stage "x" { run "a" requires "x" } }')
    assert any("cannot depend on itself" in issue for issue in issues)

def test_dependency_cycle_detected():
    issues = check('pipeline "p" { stage "a" { run "a" requires "b" } stage "b" { run "b" requires "a" } }')
    assert any("cycle" in issue.lower() for issue in issues)

def test_stage_without_operation_detected():
    issues = check('pipeline "p" { stage "x" { } }')
    assert any("no run command" in issue for issue in issues)

def test_deployment_requires_dependency():
    issues = check('pipeline "p" { stage "deploy" { target "prod" } }')
    assert any("must require" in issue for issue in issues)

def test_deployment_with_dependency_is_valid():
    result = analyze('pipeline "p" { stage "test" { run "pytest" } stage "deploy" { requires "test" target "prod" } }')
    assert result.valid

def test_multiple_commands_are_supported():
    result = analyze('pipeline "p" { stage "test" { run "pytest" run "ruff check ." } }')
    assert result.valid
    assert len(result.pipeline.stages[0].commands) == 2

def test_independent_stages_are_supported():
    result = analyze('pipeline "p" { stage "a" { run "echo a" } stage "b" { run "echo b" } }')
    assert result.valid
