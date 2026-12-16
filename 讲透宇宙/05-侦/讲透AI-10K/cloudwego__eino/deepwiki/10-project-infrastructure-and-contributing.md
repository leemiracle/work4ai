<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 10 Project Infrastructure and Contributing · fetched 2026-11-19 -->

# Project Infrastructure and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.commit-rules.json](.github/.commit-rules.json)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yaml](.golangci.yaml)
- [.licenserc.yaml](.licenserc.yaml)
- [_typos.toml](_typos.toml)
- [compose/branch.go](compose/branch.go)

</details>



This section provides an overview of the repository's tooling, continuous integration (CI) pipelines, linting configurations, testing infrastructure, and project contribution standards for the Eino framework. 

As a PARENT page, this document summarizes the high-level architecture of the project's infrastructure and links to detailed child pages:
- For CI, automated testing, and linting rules, see [CI, Linting, and Testing Infrastructure](#10.1).
- For contribution guidelines, licensing, and commit rules, see [Contributing and Project Conventions](#10.2).

---

## 10.1. CI, Linting, and Testing Infrastructure

The Eino repository uses GitHub Actions for automated unit testing, benchmark evaluations, cross-version compatibility checks, API stability analysis, and pull request compliance validation [.github/workflows/tests.yml:1-110](), [.github/workflows/pr-check.yml:1-42](). Static analysis is enforced using `golangci-lint` [.golangci.yaml:1-148](), license header verification (`skywalking-eyes`) [.github/workflows/pr-check.yml:11-15](), and typo checks (`typos`) [_typos.toml:1-14]().

```mermaid
title "CI Workflow Pipeline and Validation Components"
graph TD
    PR["Pull Request Event"] --> TestWorkflow["GitHub Action: Eino Tests\n.github/workflows/tests.yml"]
    PR --> CheckWorkflow["GitHub Action: Pull Request Check\n.github/workflows/pr-check.yml"]
    
    TestWorkflow --> UnitJob["unit-test\ngo test -race"]
    TestWorkflow --> BenchJob["benchmark-test\ngo test -bench"]
    TestWorkflow --> CompatJob["compatibility-test\nGo 1.19-1.24"]
    TestWorkflow --> ApiDiff["api-compatibility\ngo-apidiff"]

    CheckWorkflow --> LicenseJob["Check License Header\n.licenserc.yaml"]
    CheckWorkflow --> SpellJob["Check Spell\n_typos.toml"]
    CheckWorkflow --> LintJob["Golang CI Lint\n.golangci.yaml"]
    CheckWorkflow --> CommitJob["Commit Message Check\n.commit-rules.json"]
```
*Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/pr-check.yml:1-42](), [.golangci.yaml:1-148](), [_typos.toml:1-14](), [.licenserc.yaml:1-27]()*

For detailed documentation on coverage thresholds, mock structures under `internal/mock`, and script utilities, refer to [CI, Linting, and Testing Infrastructure](#10.1).

---

## 10.2. Contributing and Project Conventions

Contributions to Eino must adhere to structured commit message conventions, semantic PR titles, and licensing headers [.github/workflows/pr-check.yml:43-156](). The project maintains a strict commit ruleset defining allowed types (`feat`, `fix`, `docs`, `refactor`, etc.) and allowed scopes (`adk`, `compose`, `schema`, `callbacks`, etc.) via `.github/.commit-rules.json` [.github/.commit-rules.json:1-41]().

```mermaid
title "Contribution Governance to Code Subsystems"
graph TD
    Contributor["Developer Contribution"] --> CommitMsg["Commit Message Validation\n.github/.commit-rules.json"]
    CommitMsg --> TypeCheck["Allowed Types:\nfeat, fix, refactor, test, docs"]
    CommitMsg --> ScopeCheck["Allowed Scopes:\nadk, compose, schema, tools"]
    
    Contributor --> PRValidation["PR Title & Semantic Check\naction-semantic-pull-request"]
    Contributor --> LicenseCheck["Apache 2.0 Header Check\n.licenserc.yaml"]
```
*Sources: [.github/workflows/pr-check.yml:43-156](), [.github/.commit-rules.json:1-41](), [.licenserc.yaml:1-27]()*

For detailed instructions on submitting issues, setting up Go module workspaces, and code-of-conduct policies, refer to [Contributing and Project Conventions](#10.2).

---

