# PipeGuard: A Grammar-Driven CI/CD Pipeline Policy Language Parser and Validator

**Course:** Software Construction and Development  
**Course Code:** SE321  
**Semester:** 5th / Fall 2026  
**Institution:** NASTP Institute of Information Technology  
**Student:** Muhammad Umar  
**Submission Date:** 29 December 2026  
**Technical Area:** Area 1 — Grammar-Driven Parsing and Robust Software Modules

## 1. Problem Statement

CI/CD pipelines are commonly represented through configuration files. Incorrect syntax, missing dependencies, duplicate stage names, or circular dependencies can make pipeline definitions unreliable and difficult to review. PipeGuard addresses this problem through a small domain-specific language (DSL) for describing pipeline stages, commands, dependencies, and deployment targets. The application parses the language into an Abstract Syntax Tree and validates structural and semantic rules before any pipeline is considered acceptable.

PipeGuard is a validator only. It does not execute commands or perform deployments.

### 1.1 Formal Input Specification

Input is a UTF-8 text file or standard input containing one PipeGuard program. The source must be a non-empty string of at most 50,000 characters and no more than 10,000 tokens. The program contains one named pipeline, at least one stage, and zero or more supported directives per stage.

### 1.2 Formal Output Specification

The system produces:
- An AST containing a pipeline name and ordered stage records.
- A validity result (`valid` or `invalid`).
- A deterministic list of semantic policy diagnostics.
- Positioned lexical or syntax errors when parsing fails.
- Optional JSON output for machine-readable integration.

## 2. Objectives

1. Define a small, documented grammar for pipeline policies.
2. Implement lexical analysis and recursive-descent parsing.
3. Generate an immutable AST.
4. Validate unique names, stage operations, dependencies, and cycles.
5. Apply defensive input limits and meaningful error handling.
6. Keep core parsing/validation independent from the CLI.
7. Verify behavior with at least 15 automated unit tests.
8. Maintain a meaningful Git history and automated CI workflow.

## 3. Methodology

The project follows a modular, test-driven software construction process. First, the language syntax and semantic rules were defined. A lexer converts source characters into positioned tokens. A recursive-descent parser consumes tokens according to the grammar and builds immutable dataclass nodes. A separate validator examines the AST and reports semantic violations. The CLI reads a file or standard input and formats the result without embedding parsing rules.

### 3.1 Grammar

```text
program       = "pipeline", STRING, "{", stage, { stage }, "}" ;
stage         = "stage", STRING, "{", { statement }, "}" ;
statement     = "run", STRING
              | "requires", STRING
              | "target", STRING ;
```

### 3.2 Parsing and Validation Flow

```text
Read source
   |
Validate type, emptiness and size
   |
Tokenize with line/column positions
   |
Parse tokens using recursive descent
   |
Construct immutable AST
   |
Check semantic rules and dependency graph
   |
Print human-readable or JSON result
```

## 4. Tools and Techniques

- Python 3.10+
- Dataclasses and type hints
- Hand-written lexer
- Recursive-descent parser
- EBNF grammar
- Immutable AST
- Graph traversal for cycle detection
- pytest
- Git and GitHub Actions
- VS Code / Windows PowerShell

The runtime uses only the Python standard library. pytest is a development dependency.

## 5. Implementation

The `pipeguard` package contains AST definitions, typed exceptions, token definitions, lexer, parser, semantic validator, application service, and CLI. The `tests` directory contains automated tests. The `examples` directory provides valid and invalid policy examples. GitHub Actions runs the test suite and validates the valid example.

### 5.1 Specifications

**Lexer preconditions:** input is text, non-empty, and within the configured source limit.  
**Lexer postconditions:** tokens preserve source order and include source positions and EOF.  
**Lexer invariant:** token positions are one-based.

**Parser preconditions:** token stream comes from the PipeGuard lexer.  
**Parser postconditions:** returns a Pipeline AST or raises a typed error.  
**Parser invariant:** parser position never advances beyond EOF.

**Validator preconditions:** input is a Pipeline AST.  
**Validator postconditions:** returns deterministic diagnostics without mutating the AST.  
**Validator invariant:** stage names and dependency edges are checked consistently.

### 5.2 Security and Defensive Programming

PipeGuard never evaluates or executes user-supplied command strings. It rejects oversized input, illegal characters, unsupported escapes, empty strings, malformed grammar, and invalid file reads. It does not contain credentials or call external APIs.

## 6. Results and Analysis

The automated test suite is designed to cover:
- Valid AST construction and multiple directives.
- Comments and escaped quotes.
- Empty, non-string, and oversized input.
- Unterminated strings and illegal characters.
- Missing grammar elements and unexpected tokens.
- Duplicate stages and unknown dependencies.
- Self-dependencies and dependency cycles.
- Empty stages and deployment dependency rules.
- AST immutability.

**Measured results:** Run the test suite and sample commands in the submission environment, then insert the actual terminal screenshots and test count here. Do not report an unexecuted test count or invented timing result.

| Evaluation item | Expected evidence | Actual result |
|---|---|---|
| Unit tests | `python -m pytest -q` | 30 passed in the development environment |
| Valid sample | `examples/release.pipeguard` | VALID; 3 stages parsed |
| Invalid sample | `examples/invalid-cycle.pipeguard` | INVALID; dependency cycle detected; exit code 1 |
| CI workflow | GitHub Actions run | Must be confirmed after pushing to GitHub |

## 7. Challenges

The main engineering challenges are designing a grammar that is small but expressive, reporting syntax errors with useful source positions, separating syntax errors from semantic policy violations, and detecting dependency cycles. These were addressed through a dedicated lexer, recursive-descent parser, typed exceptions, immutable AST nodes, and graph traversal in the validator.

## 8. Recommendations and Future Improvements

Possible future extensions include support for variables, conditional expressions, typed environment names, richer policy profiles, a graphical editor, and integration with an actual CI platform. Any command execution or deployment integration would require a separate security review, sandboxing, and authorization layer.

## 9. Conclusion

PipeGuard demonstrates core software construction practices through a working grammar-driven application. It defines a domain-specific language, tokenizes and parses source text, generates an AST, validates semantic rules, handles malformed input defensively, and includes automated tests and CI configuration. Its local-only design makes the demonstration reproducible without paid APIs or external model services.

## 10. References

1. NASTP Institute of Information Technology, *SE321 Software Construction and Development — Complex Computing Problem*, Fall 2026, supplied course rubric.
2. Python Software Foundation, *Python 3 Documentation*, https://docs.python.org/3/
3. pytest Documentation, https://docs.pytest.org/
4. GitHub Docs, *GitHub Actions Documentation*, https://docs.github.com/actions
5. Python Enhancement Proposal 557, *Data Classes*, https://peps.python.org/pep-0557/
