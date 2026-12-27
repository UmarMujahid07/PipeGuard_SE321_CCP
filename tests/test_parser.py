import pytest
from pipeguard.parser import parse
from pipeguard.errors import InputValidationError, LexError, ParseError
from pipeguard.service import analyze

VALID = '''
pipeline "release" {
    stage "test" { run "pytest" }
    stage "deploy" { requires "test" target "production" }
}
'''

def test_parse_pipeline_name():
    assert parse(VALID).name == "release"

def test_parse_stage_count():
    assert len(parse(VALID).stages) == 2

def test_parse_run_command():
    assert parse(VALID).stages[0].commands == ("pytest",)

def test_parse_dependency():
    assert parse(VALID).stages[1].dependencies == ("test",)

def test_parse_deployment_target():
    assert parse(VALID).stages[1].target == "production"

def test_comments_are_ignored():
    source = '# header\n' + VALID
    assert parse(source).name == "release"

def test_escaped_quote_in_string():
    source = 'pipeline "say \\"hi\\"" { stage "s" { run "echo ok" } }'
    assert parse(source).name == 'say "hi"'

def test_empty_source_rejected():
    with pytest.raises(InputValidationError):
        parse("   ")

def test_non_string_source_rejected():
    with pytest.raises(InputValidationError):
        parse(None)

def test_oversized_source_rejected():
    with pytest.raises(InputValidationError):
        parse(" " * 50_001)

def test_unterminated_string_rejected():
    with pytest.raises(LexError):
        parse('pipeline "x { }')

def test_illegal_character_rejected():
    with pytest.raises(LexError):
        parse('pipeline "x" { stage "s" { run "ok" @ } }')

def test_missing_open_brace_rejected():
    with pytest.raises(ParseError):
        parse('pipeline "x" stage "s" { run "ok" }')

def test_missing_stage_name_rejected():
    with pytest.raises(ParseError):
        parse('pipeline "x" { stage { run "ok" } }')

def test_missing_directive_value_rejected():
    with pytest.raises(ParseError):
        parse('pipeline "x" { stage "s" { run } }')

def test_empty_pipeline_rejected():
    with pytest.raises(ParseError):
        parse('pipeline "x" { }')

def test_duplicate_target_rejected():
    with pytest.raises(ParseError):
        parse('pipeline "x" { stage "s" { target "a" target "b" } }')

def test_trailing_tokens_rejected():
    with pytest.raises(ParseError):
        parse(VALID + ' pipeline "extra" { stage "s" { run "x" } }')

def test_unknown_keyword_is_not_silently_accepted():
    with pytest.raises(ParseError):
        parse('pipeline "x" { stage "s" { deploy "prod" } }')

def test_result_ast_is_immutable():
    result = analyze(VALID)
    with pytest.raises((AttributeError, TypeError)):
        result.pipeline.name = "changed"
