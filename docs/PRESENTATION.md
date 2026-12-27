# PipeGuard — Viva and PowerPoint Pack

## Slide 1 — Title
- PipeGuard: CI/CD Pipeline Policy Language Parser and Validator
- SE321 Software Construction and Development
- Area 1: Grammar-Driven Parsing and Robust Software Modules
- Student: Muhammad Umar

## Slide 2 — Problem and Motivation
- Pipeline definitions can contain syntax and dependency mistakes.
- Manual review can miss duplicate names, unknown dependencies, and cycles.
- PipeGuard validates a small, readable pipeline DSL before execution.
- Scope: validation only; no commands are executed.

## Slide 3 — Objectives and Rubric Mapping
- Define grammar and lexer/parser rules.
- Generate an AST.
- Validate semantic rules.
- Handle invalid and oversized input safely.
- Provide 15+ tests, Git history, repository and screenshots.

## Slide 4 — Language Design
Show the sample `pipeline "release"` with test, security, and deploy stages.
Explain `run`, `requires`, `target`, comments, strings, and braces.
Show the EBNF grammar from README.md.

## Slide 5 — Architecture
Source → Lexer → Tokens → Recursive-descent Parser → Immutable AST → Semantic Validator → CLI/JSON.
Emphasize that core logic does not depend on the CLI.

## Slide 6 — Algorithms and Data Structures
- Lexer scans characters once and emits positioned tokens.
- Parser consumes tokens in grammar order.
- Validator checks names/dependencies and traverses the dependency graph for cycles.
- AST uses frozen dataclasses and tuples.

## Slide 7 — Testing and Defensive Programming
- Show `python -m pytest` output.
- Show valid example and invalid cycle example.
- Explain empty/oversized input, illegal characters, malformed syntax, and typed errors.
- Mention CI workflow.

## Slide 8 — Demonstration
1. Run the valid release policy.
2. Run the invalid cycle example.
3. Show JSON output.
4. Show GitHub Actions result.
Capture screenshots from the actual machine.

## Slide 9 — Limitations and Future Work
- Does not execute commands or deploy.
- Small grammar; no variables or conditional expressions.
- Future: policy profiles, richer grammar, editor, secure CI integration.
- External execution requires sandboxing and authorization.

## Slide 10 — Conclusion and Questions
- Grammar-driven, modular, locally reproducible validator.
- AST and semantic validation demonstrate Area 1 outcomes.
- 15+ automated tests and CI.
- Questions.

## Architecture viva talking points
- The lexer identifies lexical units and tracks line/column positions.
- The parser checks grammatical structure and builds AST objects.
- The AST separates source syntax from later semantic analysis.
- The validator checks cross-stage relationships that grammar alone cannot decide.
- DFS detects cycles in the dependency graph.
- The CLI is an adapter; core functions can be reused by another interface.
- User-supplied `run` values are data only and never passed to a shell.

## Complexity discussion
Let `n` be source characters, `t` tokens, `v` stages, and `e` dependency edges.
- Lexing: O(n) time and O(t) token storage.
- Parsing: O(t) time and O(v + t) AST/storage, excluding string payload bytes.
- Semantic checks: O(v + e) expected time for hash-based name lookup and DFS.
- Overall: O(n + t + v + e), with O(t + v + e) auxiliary/storage space.
- The implementation has explicit source and token limits to bound resource use.

## Likely examiner questions and concise answers

**Q1. What is a grammar?**  
A formal set of production rules that defines which token sequences belong to a language.

**Q2. What is lexical analysis?**  
The conversion of raw characters into tokens such as keywords, strings, and braces.

**Q3. What is an AST?**  
A structured representation of program meaning that omits irrelevant formatting and comments.

**Q4. Why use recursive descent?**  
The grammar is small and predictable, so direct methods map clearly to grammar productions and are easy to defend.

**Q5. Syntax error vs semantic error?**  
A syntax error violates grammar; a semantic error is grammatically valid but violates policy, such as an unknown dependency.

**Q6. Why immutable dataclasses?**  
They prevent accidental mutation after parsing and make the AST easier to reason about and test.

**Q7. How do you detect circular dependencies?**  
Depth-first search tracks active and completed nodes; reaching an active node means a cycle exists.

**Q8. Does PipeGuard execute commands?**  
No. It stores command strings as data and validates declarations only. This avoids arbitrary command execution.

**Q9. What happens with very large input?**  
The lexer rejects source longer than 50,000 characters and more than 10,000 tokens.

**Q10. Why Area 1 instead of an AI model?**  
Area 1 can be fully tested and demonstrated locally with no external model availability or network dependency.

**Q11. What does CI do?**  
On pushes and pull requests, GitHub Actions installs pytest, runs the tests, and validates the valid example.

**Q12. What would you improve next?**  
Add typed conditions and policy profiles, then integrate through a separately secured CI adapter.
