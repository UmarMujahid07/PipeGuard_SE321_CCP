# Git, GitHub, CI and Demonstration Runbook

## 1. Local setup (Windows PowerShell)

```powershell
cd path\to\PipeGuard_SE321_CCP
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal only, then activate again.

## 2. Demonstrate the application

```powershell
python -m pipeguard.cli examples/release.pipeguard
python -m pipeguard.cli examples/invalid-cycle.pipeguard
python -m pipeguard.cli examples/release.pipeguard --json
```

Expected behavior:
- Valid example: success message and exit code 0.
- Invalid cycle example: cycle diagnostic and exit code 1.
- Syntax/input failure: diagnostic on stderr and exit code 2.

## 3. Meaningful Git history

Create the repository after reviewing the files:

```powershell
git init
git branch -M main
git add README.md LICENSE pyproject.toml requirements.txt .gitignore
git commit -m "chore: initialize PipeGuard project structure"

git add pipeguard/ast_nodes.py pipeguard/errors.py pipeguard/tokens.py
git commit -m "feat: define immutable AST and typed parser errors"

git add pipeguard/lexer.py
git commit -m "feat: implement positioned lexer with defensive limits"

git add pipeguard/parser.py
git commit -m "feat: parse pipeline DSL into abstract syntax tree"

git add pipeguard/validator.py pipeguard/service.py
git commit -m "feat: validate pipeline dependencies and policy rules"

git add pipeguard/cli.py examples/
git commit -m "feat: add command line analysis and sample policies"

git add tests/
git commit -m "test: cover parser and semantic validation cases"

git add .github/workflows/ci.yml docs/
git commit -m "docs: add CI workflow, report, viva and runbook"
```

Connect a new empty public GitHub repository (create it on GitHub without a README/license/gitignore):

```powershell
git remote add origin https://github.com/YOUR-USERNAME/pipeguard-se321.git
git push -u origin main
```

Replace the example URL with the exact URL of your repository. If `origin` already exists, use `git remote set-url origin YOUR-REPOSITORY-URL`.

## 4. CI verification

- Open the GitHub repository.
- Select Actions.
- Open the latest `PipeGuard CI` run.
- Confirm both test and sample validation steps pass.
- Save a screenshot of the successful run.

## 5. Screenshot checklist

Save actual screenshots under `screenshots/`:
1. `01-project-tree.png` — VS Code project tree.
2. `02-valid-policy.png` — successful validation of release example.
3. `03-invalid-cycle.png` — cycle error diagnostic.
4. `04-json-output.png` — JSON output.
5. `05-pytest.png` — actual pytest summary.
6. `06-github-commits.png` — meaningful commit history.
7. `07-github-actions.png` — successful CI run.

Do not fabricate screenshots or claim tests passed until you run them. Include the GitHub repository URL in the final report and presentation.

## 6. Final pre-submission checklist

- [ ] Replace registration ID placeholder.
- [ ] Run tests and record actual results.
- [ ] Run both examples.
- [ ] Push all commits.
- [ ] Confirm GitHub Actions passes.
- [ ] Capture screenshots from actual execution.
- [ ] Add repository URL to report and slides.
- [ ] Export report and slides to the formats requested by instructor.
