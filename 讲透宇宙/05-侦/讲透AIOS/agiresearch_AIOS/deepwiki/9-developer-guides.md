<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 9 Developer Guides · fetched 2026-11-16 -->

# Developer Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/001-bug-report.yml](.github/ISSUE_TEMPLATE/001-bug-report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aios/__init__.py](aios/__init__.py)
- [aios/context/__init__.py](aios/context/__init__.py)
- [aios/context/base.py](aios/context/base.py)

</details>



This section covers everything needed to contribute to the AIOS codebase: the pull request workflow, code quality standards, and local development environment setup.

- **[Contributing Guidelines](#9.1)** — PR title conventions, documentation requirements, and the review process
- **[Development Environment](#9.2)** — pre-commit hooks, Ruff linter setup, `pyproject.toml`, and the pytest configuration

For deployment configuration see [Configuration and Deployment](#4). For building agents that run on AIOS see [Agent Development](#5).

## Contribution Workflow

The AIOS project follows a standard fork-and-pull-request workflow. All contributions go through a review process before being merged into the main codebase.

```mermaid
graph TD
    Fork["Fork agiresearch/AIOS<br/>to your-username/AIOS"]
    Clone["Clone your fork<br/>git clone"]
    Branch["Create feature branch<br/>git checkout -b feat/your-feature"]
    Code["Write code + tests"]
    PreCommit["Pre-commit hooks run<br/>Ruff linter<br/>Trailing whitespace check<br/>YAML validation"]
    Commit["git commit -m 'feat: description'"]
    Push["git push origin feat/your-feature"]
    PR["Open Pull Request<br/>Fill PR template"]
    Review["Code Review Process<br/>Assigned to reviewer"]
    Updates["Address review comments<br/>Push additional commits"]
    Merge["PR merged to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit -->|Pass| Commit
    PreCommit -->|Fail| Code
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes requested| Updates
    Updates --> Review
    Review -->|Approved| Merge
```

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

## Pull Request Requirements

All pull requests must meet specific requirements to be reviewed and merged. The PR template enforces these standards.

### PR Title Format

PR titles must follow a specific prefix convention to indicate the type of change. The format is `prefix: description`.

| Prefix | Purpose | Example |
|--------|---------|---------|
| `feat` | Add new features | `feat: add Anthropic backend support` |
| `fix` | Fix bugs | `fix: resolve memory leak in scheduler` |
| `docs` | Modify documents | `docs: update LLM backend configuration guide` |
| `style` | Format changes without logic changes | `style: apply black formatting to storage module` |
| `refactor` | Restructure code without new features | `refactor: extract syscall validation logic` |
| `perf` | Performance improvements | `perf: optimize batch processing in FIFO scheduler` |
| `test` | Add or modify tests | `test: add integration tests for Qdrant backend` |
| `chore` | Build changes or dependencies | `chore: update litellm to v1.50.0` |
| `revert` | Revert previous changes | `revert: rollback scheduler time-slice change` |

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:7-17]()

### Documentation Updates

When adding new features or updating existing functions, documentation must be reviewed and updated. The source code for documentation is located in the `docs` directory.

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:4-5]()

### Review Process

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub
    participant Reviewer
    participant CI
    
    Contributor->>GitHub: Submit PR with proper title format
    GitHub->>CI: Trigger automated checks
    CI->>CI: Run pre-commit hooks
    CI->>CI: Run test suite
    CI-->>GitHub: Report status
    
    alt CI checks pass
        GitHub->>Reviewer: Auto-assign based on expertise
        Reviewer->>Reviewer: Review code quality
        Reviewer->>Reviewer: Check documentation
        Reviewer->>Reviewer: Verify tests
        
        alt Changes needed
            Reviewer->>Contributor: Request changes
            Contributor->>GitHub: Push updates
            GitHub->>CI: Re-run checks
        else Approved
            Reviewer->>GitHub: Approve PR
            Reviewer->>GitHub: Merge to main
        end
    else CI checks fail
        GitHub->>Contributor: Request fixes
        Contributor->>GitHub: Fix and push
    end
```

If no one reviews your PR within a few days, mention one of the core maintainers: `dongyuanjushi`, `evison`, `BRama10`, `JHSUYU`, `WujiangXu`, `MingyuJ666`, or `xizhu1022`.

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:19-21]()

## Development Environment Setup

See [Development Environment](#9.2) for the full setup guide, which covers:

- Installing and configuring `pre-commit` hooks: `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, and `ruff`.
- `pyproject.toml` and `requirements-dev.txt` structure.
- Running the `pytest` suite locally.

### Extending Base Classes

AIOS components follow a consistent base-class pattern. When adding new functionality, you will often subclass existing base managers.

| Component Type | Base Class | Location |
|---|---|---|
| Context Manager | `BaseContextManager` | [aios/context/base.py:6-22]() |

**Sources**: [aios/context/base.py:6-22]()

## Code Quality and Linting

The project uses `ruff` for linting and `pre-commit` to ensure code quality before commits are finalized.

```mermaid
graph LR
    subgraph "Pre-commit Hooks (.pre-commit-config.yaml)"
        WS["trailing-whitespace"]
        EOF["end-of-file-fixer"]
        YAML["check-yaml"]
        Large["check-added-large-files"]
        Ruff["ruff-pre-commit"]
    end
    
    Code["Developer Code"] --> WS
    WS --> EOF
    EOF --> YAML
    YAML --> Large
    Large --> Ruff
    Ruff --> Result["Commit Success/Fail"]
```

**Sources**: [.pre-commit-config.yaml:1-16]()

## Troubleshooting and Bug Reports

If you encounter issues during development, search existing issues before opening a new one. Bug reports should include:
- A descriptive title.
- Environment information (OS, GPU, CUDA version).
- A clear description and minimal reproduction example.

**Sources**: [.github/ISSUE_TEMPLATE/001-bug-report.yml:1-32]()

---

