<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Pull Request Process · fetched 2026-11-22 -->

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/copy-pr-bot.yaml](.github/copy-pr-bot.yaml)

</details>



This document provides detailed guidelines for submitting, reviewing, and merging Pull Requests (PRs) in the TensorRT-Edge-LLM project. It covers PR naming conventions, the structured PR template, review workflows, automated bot synchronization via `.github/copy-pr-bot.yaml`, code ownership routing, and mandatory requirements including Developer Certificate of Origin (DCO) sign-off and CI validation.

For information about setting up your development environment and installing pre-commit hooks, see [Setting Up Development Environment](#6.1). For details about the automated checks that run on commits, see [Pre-commit Hooks](#6.4.1).

## PR Submission Workflow

The Pull Request process follows a structured workflow from initial fork to final merge. All code contributions must go through this process.

### Developer Workflow Stages

```mermaid
graph TB
    FORK["Fork Repository<br/>github.com/nvidia/TensorRT-Edge-LLM"]
    CLONE["Clone Fork<br/>git clone"]
    BRANCH["Create Feature Branch<br/>git checkout -b feature-branch"]
    COMMIT["Commit Changes<br/>git commit -s"]
    PUSH["Push to Fork<br/>git push -u origin"]
    CREATE_PR["Create Pull Request<br/>Target: main branch"]
    REVIEW_START["PR Created<br/>Label: 'Pending Review'"]
    ASSIGN["Reviewer Assigned<br/>TensorRT-Edge-LLM engineer"]
    CI_CHECK["CI/CD Validation<br/>Build + Test"]
    REVIEW["Code Review<br/>By maintainer"]
    CHANGES["Changes Requested?"]
    CHANGES_LABEL["Label: 'Changes Requested'"]
    FIX["Fix Issues<br/>Push updates"]
    APPROVE["Review Approved"]
    CI_PASS["CI Passes"]
    MERGE["Merge to main<br/>Squash + Rebase"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PUSH
    PUSH --> CREATE_PR
    CREATE_PR --> REVIEW_START
    REVIEW_START --> ASSIGN
    ASSIGN --> CI_CHECK
    CI_CHECK --> REVIEW
    REVIEW --> CHANGES
    CHANGES -->|Yes| CHANGES_LABEL
    CHANGES_LABEL --> FIX
    FIX --> CI_CHECK
    CHANGES -->|No| APPROVE
    APPROVE --> CI_PASS
    CI_PASS --> MERGE
```

Sources: [.github/CODEOWNERS:1-18]()

The workflow begins with developers forking the upstream repository. All changes are made on feature branches in the personal fork, then pushed to the fork's remote. Once ready, a PR is opened targeting the `main` branch of the upstream repository.

## Fork and Branch Setup

Developers must work from a personal fork of the TensorRT-Edge-LLM repository:

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/YOUR_FORK.git TensorRT-Edge-LLM
cd TensorRT-Edge-LLM

# Create a feature branch
git checkout -b feature/my-new-feature

# Make changes, then push to your fork
git push -u origin feature/my-new-feature
```

Sources: [.github/CODEOWNERS:1-18]()

## PR Naming Conventions

Pull Request titles must follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification. This standardized format enables automated changelog generation and clear communication of change types.

### PR Title Format

| Type | Usage | Example |
|------|-------|---------|
| `feat:` | New features | `feat: Add support for starcoder-v2 FP8 base + FP16/BF16 LoRA` |
| `fix:` | Bug fixes | `fix https://github.com/NVIDIA/TensorRT-Edge-LLM/issues/700: a Memory leak issue in C++ runtime` |
| `chore:` | Maintenance tasks | `chore: Remove version from plugins .so` |
| `BREAKING CHANGE:` | API breaking changes | `BREAKING CHANGE: Set default max batch size to 2048` |
| `None:` | Minor changes | `None: Stringized enums for better error msgs` |

Sources: [.github/CODEOWNERS:1-18]()

## PR Template Structure

All Pull Requests must use the provided template structure in [.github/PULL_REQUEST_TEMPLATE.md]() to ensure comprehensive documentation of changes.

### Code Entity Association

```mermaid
graph LR
    subgraph "PR Submission Entities"
        TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
        OWNERS[".github/CODEOWNERS"]
        BOT_CFG[".github/copy-pr-bot.yaml"]
    end

    subgraph "Checklist Actions"
        HOOKS["pre-commit run --all-files"]
        UNIT["tests/ & unittests/"]
        DOCS_GEN["docs/"]
    end

    TEMPLATE -- "Mandatory Checklist" --> HOOKS
    TEMPLATE -- "Test Requirement" --> UNIT
    TEMPLATE -- "Documentation Requirement" --> DOCS_GEN
    OWNERS -- "Determines Reviewer" --> REVIEWER["@NVIDIA/tensorrt-edgellm-dev"]
    BOT_CFG -- "Configures Bot Sync" --> BOT_EXEC["copy-pr-bot"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-38](), [.github/CODEOWNERS:1-18](), [.github/copy-pr-bot.yaml:1-18]()

### Required PR Template Sections

#### 1. What does this PR do?

Specify the **Type of change** (Bug fix, new feature, new example, new tests, documentation) and provide a high-level **Overview** of the changes [.github/PULL_REQUEST_TEMPLATE.md:1-5]().

#### 2. Usage

Include a code snippet demonstrating how to use the new feature or changed functionality using the designated code block format [.github/PULL_REQUEST_TEMPLATE.md:7-12]().

#### 3. Pull Request Checklist

Before marking the PR as "Ready for review", verify all checklist items:

| Item | Requirement | File/Line |
|------|-------------|-----------|
| **Pre-commit Checks** | Run `pre-commit run --all-files` and fix issues | [.github/PULL_REQUEST_TEMPLATE.md:19-23]() |
| **Tests** | Added or updated; all passing | [.github/PULL_REQUEST_TEMPLATE.md:25-28]() |
| **Documentation** | Updated necessary documentation | [.github/PULL_REQUEST_TEMPLATE.md:31-32]() |
| **Compatibility** | Verify backward compatibility | [.github/PULL_REQUEST_TEMPLATE.md:34-35]() |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14-35]()

## Code Ownership and Review Assignment

The project uses [.github/CODEOWNERS]() to automatically assign reviewers based on modified paths. The `@NVIDIA/tensorrt-edgellm-dev` team owns all primary scopes.

| Component | Path | Owner |
|-----------|------|-------|
| C++ Core | `cpp/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:1-2]() |
| Python SDK | `tensorrt_edgellm/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:4-5]() |
| Build System | `CMakeLists.txt`, `cmake/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:7-9]() |
| Documentation | `docs/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:11-12]() |
| Examples & CI | `examples/`, `.github/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:14-18]() |

Sources: [.github/CODEOWNERS:1-18]()

## Copy PR Bot Automation

The repository utilizes an automated synchronization bot configured via [.github/copy-pr-bot.yaml]() to mirror and synchronize pull requests across internal and external mirrors.

```yaml
enabled: true
auto_sync_draft: false
auto_sync_ready: true
```

### Bot Configuration Parameters
- `enabled`: Activates or deactivates the synchronization service [.github/copy-pr-bot.yaml:16]()
- `auto_sync_draft`: Controls whether draft pull requests are automatically mirrored or synchronized [.github/copy-pr-bot.yaml:17]()
- `auto_sync_ready`: Automatically synchronizes pull requests as soon as they transition to ready status [.github/copy-pr-bot.yaml:18]()

Sources: [.github/copy-pr-bot.yaml:1-18]()

## Developer Certificate of Origin (DCO)

All contributions must be signed-off to certify acceptance of the Developer Certificate of Origin (DCO).

### Signing Commits

Use the `--signoff` or `-s` flag when committing:

```bash
git commit -s -m "Add cool feature."
```

This appends the required sign-off line:
```
Signed-off-by: Your Name <your@email.com>
```

Sources: [.github/CODEOWNERS:1-18]()

## Review Process

The review process involves structured stages, automated CI checks, and status labelling.

```mermaid
stateDiagram-v2
    [*] --> PR_Created: "PR opened"
    PR_Created --> Pending_Review: "Reviewer assigned via CODEOWNERS"
    Pending_Review --> CI_Running: "Trigger CI/CD pipeline"
    CI_Running --> CI_Failed: "Build or test failure"
    CI_Running --> Code_Review: "CI passes successfully"
    CI_Failed --> Changes_Requested: "Notify requester"
    Code_Review --> Changes_Requested: "Issues found"
    Code_Review --> Approved: "No issues found"
    Changes_Requested --> PR_Updated: "Push fixes"
    PR_Updated --> CI_Running: "Re-run CI validation"
    Approved --> Merged: "Merge to main"
    Merged --> [*]
```

Sources: [.github/CODEOWNERS:1-18]()

### Review Stages

1. **PR Creation and Assignment**: Assigned via [.github/CODEOWNERS]() and labeled **"Pending Review"**.
2. **Changes Requested**: Labeled **"Changes Requested"** if reviewer identifies issues requiring fixes.
3. **CI Validation**: Executed automatically on every push; all tests and checks must pass prior to merge.

Sources: [.github/CODEOWNERS:1-18](), [.github/PULL_REQUEST_TEMPLATE.md:1-38]()

## Summary

The Pull Request process guarantees code quality and stability through structured templates [.github/PULL_REQUEST_TEMPLATE.md:1-38](), automated code ownership routing [.github/CODEOWNERS:1-18](), synchronization management [.github/copy-pr-bot.yaml:1-18](), pre-commit hooks, and CI validation.

---

