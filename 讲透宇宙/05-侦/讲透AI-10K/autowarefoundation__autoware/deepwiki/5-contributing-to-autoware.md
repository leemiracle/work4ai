<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 5 Contributing to Autoware · fetched 2026-11-19 -->

# Contributing to Autoware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/simple-issue.yaml](.github/ISSUE_TEMPLATE/simple-issue.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DISCLAIMER.md](DISCLAIMER.md)
- [NOTICE](NOTICE)

</details>



This page provides an overview of the contribution process for the Autoware project, including the quality gates that contributions must pass and the automated tools that enforce code standards. It covers the general workflow from initial contribution to merge, and explains the tooling infrastructure that maintains code quality across all Autoware repositories.

For detailed information about the pull request process and automated checks, see [Pull Request Workflow](#5.1). For specifics on code formatting, linting tools, and pre-commit hook configuration, see [Code Style and Pre-commit Hooks](#5.2).

## Contribution Process Overview

Autoware follows an open contribution model. Any developer can contribute by commenting on existing issues, opening new issues, or submitting pull requests to any Autoware repository. The project maintains code quality through automated validation and community-led reviews.

The primary repositories accepting contributions include:
- `autowarefoundation/autoware_core` - Stable, production-ready packages.
- `autowarefoundation/autoware_universe` - Experimental and research packages.
- `autowarefoundation/autoware_launch` - Launch configurations and parameters.
- `autowarefoundation/autoware` - Meta-repository and workspace configuration.

Before starting work on significant changes, contributors are encouraged to search existing issues to avoid duplication [[.github/ISSUE_TEMPLATE/simple-issue.yaml:11-12]()] and use the Q&A discussion forum to validate technical approaches.

Sources: [.github/ISSUE_TEMPLATE/simple-issue.yaml:1-20]()

## Contribution Workflow

```mermaid
graph TB
    DEV["Developer<br/>Fork Repository"]
    ISSUE["Create/Comment<br/>on Issue"]
    QA["Q&A Discussion<br/>(Optional)"]
    LOCAL["Local Development<br/>Pre-commit Hooks"]
    PR["Open Pull Request<br/>(PR Template)"]
    
    subgraph "Automated Quality Gates"
        PRECOMMIT_CI["pre-commit.ci<br/>Auto-fix"]
        SEMANTIC["Semantic PR Title<br/>Validation"]
        SPELL_DIFF["Differential Spell<br/>Check"]
        BUILD["Docker Build<br/>amd64 + arm64"]
        HEALTH["Health Check<br/>Validation"]
    end
    
    REVIEW["Code Review<br/>(CODEOWNERS)"]
    MERGE["Merge to main"]
    
    subgraph "Post-merge Workflows"
        REGISTRY["Push to<br/>ghcr.io"]
        SCENARIO["Scenario<br/>Tests"]
    end
    
    DEV --> ISSUE
    DEV --> QA
    ISSUE --> LOCAL
    QA --> LOCAL
    LOCAL --> PR
    
    PR --> PRECOMMIT_CI
    PR --> SEMANTIC
    PR --> SPELL_DIFF
    PR --> BUILD
    PR --> HEALTH
    
    PRECOMMIT_CI --> REVIEW
    SEMANTIC --> REVIEW
    SPELL_DIFF --> REVIEW
    BUILD --> REVIEW
    HEALTH --> REVIEW
    
    REVIEW --> MERGE
    MERGE --> REGISTRY
    MERGE --> SCENARIO
```

**Contribution Workflow and Quality Gates**

This diagram shows the path from development to merge. Contributors interact with GitHub Issues and Discussions before creating pull requests using the standard template [[.github/pull_request_template.md:1-4]()]. All PRs trigger automated quality gates. Human review is guided by the `CODEOWNERS` file, which assigns specific maintainers to components like `docker/`, `ansible/`, and `.github/` workflows [[.github/CODEOWNERS:1-7]()].

Sources: [.github/pull_request_template.md:1-4](), [.github/CODEOWNERS:1-7](), [.github/ISSUE_TEMPLATE/simple-issue.yaml:1-20]()

## Community Standards and Legal

Contributors must adhere to the **Contributor Covenant Code of Conduct**, which pledges a harassment-free experience and outlines standards for positive behavior, such as demonstrating empathy and accepting constructive feedback [[CODE_OF_CONDUCT.md:1-27]()]. Unacceptable behaviors, including trolling or harassment, are subject to enforcement actions ranging from warnings to permanent bans [[CODE_OF_CONDUCT.md:28-113]()].

All contributions are provided under the **Apache License 2.0** [[DISCLAIMER.md:3-7]()]. By contributing, users acknowledge the project disclaimer, which states that the Autoware Foundation makes no warranties regarding fitness for purpose or non-infringement [[DISCLAIMER.md:9-21]()].

Sources: [CODE_OF_CONDUCT.md:1-133](), [DISCLAIMER.md:1-47](), [NOTICE:1-9]()

## Automated Quality Enforcement

Autoware enforces code quality through multiple layers of automated checks. These checks execute both locally (via pre-commit hooks) and remotely (via GitHub Actions).

### Quality Gate Categories

| Category | Tools | Trigger | Auto-fix |
|----------|-------|---------|----------|
| **File Format Validation** | `check-json`, `check-yaml`, `check-xml` | Local + CI | No |
| **Security Checks** | `detect-private-key` | Local + CI | No |
| **Code Formatting** | `prettier`, `black`, `clang-format` | Local + CI | Yes |
| **Code Linting** | `flake8-ros`, `cpplint`, `shellcheck` | Local + CI | No |
| **ROS-Specific** | `ros-include-guard`, `sort-package-xml` | Local + CI | Partial |
| **Container Quality** | `hadolint` | Local + CI | No |

For details on configuring these tools, see [Code Style and Pre-commit Hooks](#5.2).

## Language-Specific Tooling Overview

### Python and C++ Quality
Python files are validated using `black` for formatting and `flake8-ros` for ROS-specific linting. C++ and CUDA files use `clang-format` to maintain consistent style and `cpplint` to validate compliance with the Google C++ Style Guide.

### ROS Package Validation
Specialized hooks ensure that ROS `package.xml` files are correctly sorted and that C++ header guards follow project conventions. These tools help maintain the modular architecture required for a large-scale ROS 2 system.

## Getting Started with Contributions

### Initial Setup
1. Fork the target repository.
2. Clone your fork locally.
3. Install pre-commit hooks to ensure local validation before pushing code.
4. Review the `CONTRIBUTING.md` file in the repository root for the latest links to documentation [[CONTRIBUTING.md:1-4]()].

### Submitting Pull Requests
1. Create a feature branch.
2. Use the provided PR template to describe changes and testing procedures [[.github/pull_request_template.md:1-4]()].
3. Monitor automated checks. If formatting issues are found, the `pre-commit.ci` service may automatically push fixes to your branch.
4. Address feedback from the assigned `CODEOWNERS` [[.github/CODEOWNERS:1-7]()].

Sources: [CONTRIBUTING.md:1-4](), [.github/pull_request_template.md:1-4](), [.github/CODEOWNERS:1-7]()

---

