<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 9 Contributing · fetched 2026-12-14 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml](.github/ISSUE_TEMPLATE/Bug Report for MCP.yml)
- [.github/ISSUE_TEMPLATE/Feature request.yml](.github/ISSUE_TEMPLATE/Feature request.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides guidelines for contributing to the `minimax-coding-plan-mcp` project. It covers the process of reporting issues, submitting code changes, and ensuring contributions meet project quality standards.

For information about setting up a development environment and running the server locally, see [Development](#6). For detailed instructions on testing, code quality tools, and deployment, see sections [6.3](#6.3), [6.4](#6.4), and [6.5](#6.5).

---

## Reporting Issues

The project uses GitHub Issue templates to standardize bug reports and feature requests. Issues should be filed at the repository's GitHub Issues page with appropriate templates.

### Bug Reports

Bug reports should use the "Bug Report for MCP&API" template, which requires the following information:

| Field | Required | Purpose |
|-------|----------|---------|
| **Models Used** | Yes | Identify which Minimax model is involved (e.g., MiniMax-M1, speech-02-hd) |
| **Scenario Description** | No | Brief description of the use case and framework |
| **Environment Information** | Yes | OS, Python version, package versions from `pip list` |
| **Trace-ID** | Yes | Request trace ID from the API response headers |
| **Description** | Yes | Detailed bug description with reproduction steps |

Before filing a bug report, contributors must verify:
1. They have followed the README instructions in the repository
2. They have checked official Minimax documentation and existing GitHub issues
3. The issue is reproducible and not already documented

**Bug Report Template Structure:**

The template [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]() includes structured sections:
- **Steps to reproduce** - Numbered list of actions that trigger the bug
- **Expected results** - What should happen
- **Actual behaviors** - What actually happens
- **Error logs** - Full error messages and stack traces
- **Screenshots** - Visual evidence of the problem

Common bug categories include:
- Authentication errors (regional API key mismatches)
- MCP tool invocation failures
- Image processing errors in `understand_image`
- Network connectivity issues with Minimax APIs

**Sources:** [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]()

### Feature Requests

Feature requests should use the "Feature Request" template with the following structure:

| Field | Required | Description |
|-------|----------|-------------|
| **Feature about** | Yes | Brief summary including use case and framework |
| **Proposal - Introduction** | Yes | Detailed description of the proposed feature |
| **Proposal - Rational** | Yes | Use cases and benefits of the feature |
| **Proposal - Anything else** | No | References, examples, or implementation suggestions |

The proposal section [.github/ISSUE_TEMPLATE/Feature request.yml:20-39]() should articulate:
- What functionality is being requested
- Why the feature would be valuable to users
- How similar features are implemented in other projects (if applicable)

**Sources:** [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

## Development Workflow

The following diagram illustrates the complete contribution workflow from initial issue creation through merged pull request:

### Contribution Process Flow

```mermaid
flowchart TD
    Issue["Create GitHub Issue<br/>(Bug or Feature Request)"]
    Triage["Issue Triaged<br/>by Maintainers"]
    Fork["Fork Repository"]
    Clone["git clone"]
    Branch["git checkout -b feature/xyz"]
    
    subgraph "Development Environment"
        Setup["scripts/setup.sh<br/>Create venv with uv"]
        Install["uv pip install -e '.[dev]'"]
        PreCommit["pre-commit install"]
    end
    
    subgraph "Make Changes"
        Code["Implement Changes"]
        Test["pytest with coverage"]
        Lint["ruff check & format"]
        DevRun["scripts/dev.sh<br/>Manual Testing"]
    end
    
    Commit["git commit -m 'message'"]
    PreCommitHook["pre-commit hooks run"]
    Push["git push origin feature/xyz"]
    PR["Create Pull Request"]
    
    subgraph "Review Process"
        CICheck["GitHub Actions CI"]
        CodeReview["Maintainer Code Review"]
        Changes["Request Changes"]
        Approve["Approve PR"]
    end
    
    Merge["Merge to main"]
    
    Issue --> Triage
    Triage --> Fork
    Fork --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Install
    Install --> PreCommit
    PreCommit --> Code
    Code --> Test
    Test --> Lint
    Lint --> DevRun
    DevRun --> Commit
    Commit --> PreCommitHook
    PreCommitHook --> Push
    Push --> PR
    PR --> CICheck
    CICheck --> CodeReview
    CodeReview --> Changes
    CodeReview --> Approve
    Changes --> Code
    Approve --> Merge
```

**Sources:** [pyproject.toml:33-42]()

### Setting Up Your Fork

1. **Fork the repository** on GitHub to create your own copy
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/MiniMax-Coding-Plan-MCP.git
   cd MiniMax-Coding-Plan-MCP
   ```
3. **Add upstream remote** to track the main repository:
   ```bash
   git remote add upstream https://github.com/MiniMax-AI/MiniMax-Coding-Plan-MCP.git
   ```

**Sources:** Repository structure inferred from context

### Development Environment Setup

Contributors must set up a complete development environment with all quality tools. The process is detailed in [Development Environment Setup](#6.1), but the key steps are:

1. Run [scripts/setup.sh]() to create a virtual environment using `uv`
2. Install the package with development dependencies: `uv pip install -e ".[dev]"`
3. Install pre-commit hooks: `pre-commit install`

The development dependencies defined in [pyproject.toml:33-42]() include:

| Package | Purpose |
|---------|---------|
| `pre-commit>=3.6.2` | Git hook framework for quality checks |
| `ruff>=0.3.0` | Fast Python linter and formatter |
| `fastmcp>=0.4.1` | Development server with hot reloading |
| `pytest>=8.0.0` | Testing framework |
| `pytest-cov>=4.1.0` | Code coverage reporting |
| `twine>=6.1.0` | Package publishing to PyPI |
| `build>=1.0.3` | PEP 517 build frontend |

**Sources:** [pyproject.toml:33-42]()

### Making Changes

When implementing changes:

1. **Create a feature branch** with a descriptive name:
   ```bash
   git checkout -b feature/add-new-tool
   # or
   git checkout -b fix/image-processing-bug
   ```

2. **Implement your changes** following the codebase patterns:
   - Tools should follow the pattern in [minimax_mcp/server.py]()
   - Use type hints for all function signatures
   - Add docstrings to public functions and classes

3. **Run tests** to ensure no regressions (see [Testing](#6.3)):
   ```bash
   pytest
   ```

4. **Check code quality** with `ruff` (see [Code Quality Tools](#6.4)):
   ```bash
   ruff check .
   ruff format .
   ```

5. **Test manually** using the development server:
   ```bash
   scripts/dev.sh
   ```

**Sources:** [pyproject.toml:48-51](), [pyproject.toml:34-36]()

---

## Code Quality Requirements

All contributions must pass automated quality checks enforced by pre-commit hooks and CI pipelines.

### Pre-commit Hook Pipeline

```mermaid
flowchart LR
    Commit["git commit"]
    
    subgraph "Pre-commit Hooks"
        TrailingWS["Remove Trailing Whitespace"]
        EndOfFile["Fix End of Files"]
        YAMLCheck["Check YAML Syntax"]
        LargeFiles["Check for Large Files"]
        RuffCheck["ruff check<br/>Linting"]
        RuffFormat["ruff format<br/>Code Formatting"]
    end
    
    Pass["Commit Succeeds"]
    Fail["Commit Blocked<br/>Fix Issues"]
    
    Commit --> TrailingWS
    TrailingWS --> EndOfFile
    EndOfFile --> YAMLCheck
    YAMLCheck --> LargeFiles
    LargeFiles --> RuffCheck
    RuffCheck --> RuffFormat
    RuffFormat --> Pass
    
    RuffCheck -.->|Errors Found| Fail
    RuffFormat -.->|Changes Made| Fail
    Fail -.->|Fix & Retry| Commit
```

**Sources:** [pyproject.toml:34-36]()

### Testing Requirements

Contributions that add or modify functionality must include tests. The project uses `pytest` with coverage requirements configured in [pyproject.toml:48-51]():

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-v --cov=minimax_mcp --cov-report=term-missing"
```

Test files should:
- Be located in the `tests/` directory
- Follow the naming pattern `test_*.py`
- Aim for high coverage of new code paths
- Test both success and error cases

See [Testing](#6.3) for detailed guidance on writing and running tests.

**Sources:** [pyproject.toml:48-51]()

### Code Style Guidelines

The project uses `ruff` for both linting and formatting. The configuration in [pyproject.toml:34-36]() specifies `ruff>=0.3.0`.

Key style requirements:
- **Python version:** Minimum Python 3.10 [pyproject.toml:23]()
- **Type hints:** Required for all public function signatures
- **Docstrings:** Required for public modules, classes, and functions
- **Line length:** Automatically enforced by `ruff format`
- **Import sorting:** Automatically handled by `ruff`

**Sources:** [pyproject.toml:23](), [pyproject.toml:34-36]()

---

## Pull Request Process

### Creating a Pull Request

After pushing your changes to your fork, create a pull request with:

1. **Clear title** describing the change (e.g., "Add support for PDF image analysis")
2. **Description** that includes:
   - Reference to the related issue (e.g., "Fixes #42")
   - Summary of what changed
   - Any breaking changes or migration notes
   - Testing performed

3. **Checklist verification:**
   - [ ] Tests pass locally (`pytest`)
   - [ ] Code passes linting (`ruff check .`)
   - [ ] Code is formatted (`ruff format .`)
   - [ ] Pre-commit hooks pass
   - [ ] Documentation updated (if applicable)

### Review Process

Pull requests will be reviewed by project maintainers. The review process includes:

| Review Aspect | Criteria |
|---------------|----------|
| **Functionality** | Does the code solve the stated problem? |
| **Tests** | Are new features tested? Do tests cover edge cases? |
| **Code Quality** | Does code follow project patterns and style? |
| **Documentation** | Are public APIs documented? Is the README updated if needed? |
| **Breaking Changes** | Are breaking changes justified and documented? |

Reviewers may request changes. Contributors should:
1. Address all feedback
2. Push additional commits to the same branch
3. Re-request review when ready

### Merge Criteria

Pull requests are merged when:
- All automated checks pass (CI, pre-commit hooks)
- At least one maintainer approves the changes
- All review comments are resolved
- The branch is up-to-date with `main`

**Sources:** Development workflow inferred from project structure

---

## Issue Template Reference

### Bug Report Template Structure

The complete bug report template defines the following workflow:

```mermaid
flowchart TD
    Start["Open Bug Report Issue"]
    
    Model["Specify Model Used<br/>e.g., MiniMax-M1"]
    Scenario["Describe Scenario<br/>Framework/Platform"]
    
    subgraph "Validation Checklist"
        ReadREADME["✓ Followed GitHub READMEs"]
        CheckDocs["✓ Checked official docs"]
        CheckIssues["✓ Searched existing issues"]
    end
    
    Environment["Provide Environment Info<br/>OS, Python, Packages"]
    TraceID["Provide Trace-ID<br/>from Request Header"]
    
    subgraph "Detailed Description"
        Steps["Steps to Reproduce"]
        Expected["Expected Results"]
        Actual["Actual Behaviors"]
        Logs["Error Logs"]
        Screenshots["Screenshots"]
    end
    
    Submit["Submit Issue"]
    
    Start --> Model
    Model --> Scenario
    Scenario --> ReadREADME
    ReadREADME --> CheckDocs
    CheckDocs --> CheckIssues
    CheckIssues --> Environment
    Environment --> TraceID
    TraceID --> Steps
    Steps --> Expected
    Expected --> Actual
    Actual --> Logs
    Logs --> Screenshots
    Screenshots --> Submit
```

Key required fields in [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:11-101]():
- **Models Used** (line 13-19): Identifies the Minimax model involved
- **Environment Information** (line 42-54): System details including OS, Python version, and package versions
- **Trace-ID** (line 56-62): The trace ID from the API request header for debugging
- **Description** (line 64-100): Structured bug description with steps to reproduce

**Sources:** [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]()

### Feature Request Template Structure

The feature request template [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]() includes:

- **Feature about** (line 12-18): Brief summary of the feature
- **Proposal** (line 20-39): Detailed description with three subsections:
  - Introduction: What is being requested
  - Rational: Why this feature would be valuable
  - Anything else: References or implementation suggestions

This structured approach ensures feature requests provide sufficient context for maintainers to evaluate feasibility and priority.

**Sources:** [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

## Package Metadata and Contribution Context

Contributors should be aware of the package metadata defined in [pyproject.toml:1-46]():

```toml
[project]
name = "minimax-coding-plan-mcp"
version = "0.0.4"
description = "Specialized MiniMax Model Context Protocol (MCP) server designed for coding-plan users"
authors = [
    { name = "Roy Wu", email = "zhengyu@minimax.chat" },
]
```

Key information:
- **License:** MIT License [pyproject.toml:9]() - permissive open source license
- **Status:** Beta (Development Status :: 4 - Beta) [pyproject.toml:11]()
- **Python version:** Requires Python 3.10+ [pyproject.toml:23]()
- **Entry point:** `minimax-coding-plan-mcp` command maps to `minimax_mcp.server:main` [pyproject.toml:31]()

When contributing, consider:
- The project is in beta, so breaking changes are possible but should be well-documented
- Contributions should support Python 3.10 and newer
- The MIT license allows broad use and modification

**Sources:** [pyproject.toml:1-46]()

---

## Summary

Contributing to `minimax-coding-plan-mcp` follows a standard open source workflow:

1. **Report issues** using structured templates for bugs or feature requests
2. **Set up a development environment** with all quality tools installed
3. **Make changes** following code quality standards and testing requirements
4. **Submit pull requests** with clear descriptions and passing CI checks
5. **Respond to review feedback** and iterate until approval

For detailed development instructions, see the [Development](#6) section and its subsections. For specific guidance on testing, code quality, and deployment, consult sections [6.3](#6.3), [6.4](#6.4), and [6.5](#6.5).

**Sources:** [pyproject.toml:1-52](), [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101](), [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

