# PipeGuard

**A grammar-driven CI/CD pipeline policy language parser and validator**

PipeGuard is a small, fully local Python application that parses a purpose-built pipeline DSL, generates an immutable Abstract Syntax Tree (AST), and checks semantic policy rules. It does **not** execute shell commands or deploy software.

## Why this project

The project directly addresses SE321 Area 1: grammar definition, lexical analysis, parsing, AST generation, validation, meaningful syntax errors, defensive programming, specifications, and at least 15 unit tests.

## Requirements

- Python 3.10 or newer
- No runtime third-party dependencies
- pytest only for development/testing
- No API keys, tokens, paid services, or network inference

## Quick start (Windows PowerShell)

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python -m pipeguard.cli examples/release.pipeguard
python -m pipeguard.cli examples/invalid-cycle.pipeguard --json
```

The valid example exits with code `0`. A semantic policy violation exits with code `1`. Invalid syntax/input exits with code `2`.

## DSL example

```text
pipeline "release" {
    stage "test" {
        run "python -m pytest"
    }
    stage "security" {
        run "bandit -r src"
        requires "test"
    }
    stage "deploy" {
        requires "security"
        target "production"
    }
}
```

Supported directives:
- `run "command"` — records a command string; it is never executed.
- `requires "stage-name"` — declares a dependency on another stage.
- `target "environment"` — declares a deployment target; deployment stages must depend on another stage.
- `# comment` — line comment.

## Grammar (EBNF)

```text
program       = "pipeline", STRING, "{", stage, { stage }, "}" ;
stage         = "stage", STRING, "{", { statement }, "}" ;
statement     = "run", STRING
              | "requires", STRING
              | "target", STRING ;
STRING        = '"', { character | escape }, '"' ;
escape        = '\\"' | '\\\\' ;
```

Whitespace is insignificant between tokens. Keywords are case-sensitive. Comments begin with `#` and continue to end of line.

## Architecture

```text
Source text
    |
    v
Lexer (tokens + source positions)
    |
    v
Recursive-descent parser
    |
    v
Immutable AST (Pipeline -> Stage)
    |
    v
Semantic validator
    |
    v
CLI report / JSON result
```

Core logic lives in `pipeguard/`; CLI presentation lives in `pipeguard/cli.py`. The parser and validator do not depend on terminal UI code.

## Semantic rules

1. Pipeline must contain at least one stage.
2. Stage names must be unique.
3. Every stage must contain at least one `run` command or `target`.
4. Every dependency must reference an existing stage.
5. A stage cannot depend on itself.
6. Dependency graph must be acyclic.
7. A deployment target must declare at least one dependency.
8. Each stage may declare at most one target.

## Defensive limits and behavior

- Source must be non-empty text.
- Maximum source length: 50,000 characters.
- Maximum token count: 10,000.
- Illegal characters, unsupported escapes, unterminated strings, malformed grammar, and file errors are reported safely.
- No shell execution, network access, credentials, or secrets are used.

## Tests

Run `python -m pytest`. The suite covers lexer/parser correctness, AST structure, malformed syntax, size/type validation, semantic errors, dependency cycles, and valid pipelines.

## CI

GitHub Actions runs pytest and validates the valid sample on pushes and pull requests to `main`.

## Limitations

This is an educational policy validator, not a production CI engine. It records command strings but does not run them, inspect repository files, authenticate users, or enforce policies in an external deployment system. Its grammar intentionally supports a small, auditable language.

## License

MIT. See `LICENSE`.
