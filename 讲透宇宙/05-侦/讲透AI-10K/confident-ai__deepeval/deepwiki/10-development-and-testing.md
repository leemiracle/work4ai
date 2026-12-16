<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 10 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/full_test_core_for_pr.yml](.github/workflows/full_test_core_for_pr.yml)
- [.github/workflows/test_confident.yml](.github/workflows/test_confident.yml)
- [.github/workflows/test_core.yml](.github/workflows/test_core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [deepeval/simulator/controller/__init__.py](deepeval/simulator/controller/__init__.py)
- [deepeval/simulator/controller/template.py](deepeval/simulator/controller/template.py)
- [deepeval/simulator/controller/types.py](deepeval/simulator/controller/types.py)
- [tests/test_core/test_simulator/__init__.py](tests/test_core/test_simulator/__init__.py)

</details>



This document provides guidance for developers contributing to DeepEval, covering the test infrastructure, test execution patterns, code quality tools, and continuous integration workflows. This page focuses on the development process and testing framework, not on how end users write tests for their LLM applications.

For information about how end users write and run tests using DeepEval, see [Core Evaluation System](#2). For CI/CD integration patterns that users implement in their own projects, see [CI/CD Integration](#10.2).

---

## Development Environment Setup

DeepEval follows a fork-and-pull-request workflow [CONTRIBUTING.md:12](). Contributors are expected to use Poetry for dependency management to ensure environment consistency.

**Environment Initialization**
1. Create a Python virtual environment [CONTRIBUTING.md:16]().
2. Install dependencies using Poetry: `poetry install` [CONTRIBUTING.md:21]().
3. To include development-specific tools (like `pytest` and `black`), use: `poetry install --with dev` [.github/workflows/test_core.yml:62]().

**Sources:** [CONTRIBUTING.md:12-21](), [.github/workflows/test_core.yml:61-62]()

---

## Test Infrastructure

DeepEval uses `pytest` as its primary testing framework. The internal test suite is designed to handle both local development and automated CI environments, with logic to skip tests requiring API keys when they are unavailable.

### Pytest Configuration and Discovery

The testing infrastructure is configured to support asynchronous execution and specific logging requirements. For maintainer-led full test runs, specific environment variables and flags are used to enhance debuggability:

| Configuration / Flag | Value | Purpose |
|:---|:---|:---|
| `DEEPEVAL_TELEMETRY_OPT_OUT` | `1` | Disables telemetry during test execution [.github/workflows/test_core.yml:14]() |
| `DEEPEVAL_DEBUG_ASYNC` | `1` | Enables async debugging for core tests [.github/workflows/full_test_core_for_pr.yml:30]() |
| `PYTHONFAULTHANDLER` | `1` | Enables traceback on segfaults [.github/workflows/full_test_core_for_pr.yml:32]() |
| `faulthandler_timeout` | `300` | Sets timeout for dev tests to prevent hangs [.github/workflows/test_core.yml:91]() |

**Sources:** [.github/workflows/test_core.yml:14, 91](), [.github/workflows/full_test_core_for_pr.yml:30-32]()

### System Mapping: Testing Core Components

The following diagram maps the testing of the `ConversationSimulator` component, showing how test code interacts with simulator controllers and templates.

```mermaid
graph TD
    subgraph "Test Space (tests/test_core/test_simulator/)"
        TestSim["test_conversation_simulator.py"]
    end
    
    subgraph "Code Entity Space (deepeval.simulator.controller)"
        Ctrl["controller.py"]
        Tmpl["SimulatorControllerTemplate<br/>(template.py)"]
        Dec["Decision<br/>(types.py)"]
    end

    TestSim -->|calls| Ctrl
    Ctrl -->|uses| Tmpl
    Tmpl -->|returns prompt for| Dec
    Dec -->|determines| is_complete["is_complete (bool)"]
```

**Sources:** [deepeval/simulator/controller/template.py:4-19](), [deepeval/simulator/controller/types.py:9-12](), [tests/test_core/test_simulator/__init__.py:1-2]()

---

## Running Tests

For a detailed guide on executing the test suite, including integration and core tests, see [Running Tests](#10.1).

### Test Suite Categories

The codebase organizes tests into logical directories to separate core logic from external platform integrations:

1.  **Core Tests**: Located in `tests/test_core/`, validating metrics, datasets, and tracing [.github/workflows/test_core.yml:73]().
2.  **Dev Tests**: Subset of core tests (Synthesizer, Simulator) that often require heavy LLM usage [.github/workflows/test_core.yml:92]().
3.  **Confident Tests**: Located in `tests/test_confident/`, validating features that interact with the Confident AI platform [.github/workflows/test_confident.yml:64]().

**Sources:** [.github/workflows/test_core.yml:71-75, 92](), [.github/workflows/test_confident.yml:64]()

---

## CI/CD Integration

DeepEval uses GitHub Actions for continuous integration. For details on workflow configurations and automated testing, see [CI/CD Integration](#10.2).

### CI Workflow Architecture

The CI pipeline is split into "Core" tests for general PRs and "Full Core" tests for maintainers that include expensive E2E suites.

```mermaid
graph LR
    subgraph "CI/CD Entry Points"
        Push["push / pull_request"]
        Manual["workflow_dispatch"]
    end

    subgraph "Workflows"
        LintWF["Lint (black.yml)"]
        CoreWF["Core Tests (test_core.yml)"]
        ConfWF["Confident Tests (test_confident.yml)"]
        FullWF["Full Core (full_test_core_for_pr.yml)"]
    end

    Push --> LintWF
    Push --> CoreWF
    Push --> ConfWF
    Manual --> FullWF
```

**Sources:** [.github/workflows/black.yml:3-4](), [.github/workflows/test_core.yml:3-6](), [.github/workflows/full_test_core_for_pr.yml:3-4]()

---

## Code Quality and Standards

### Formatting and Linting
DeepEval uses `black` for formatting. A dedicated GitHub Action checks every PR for compliance using `black --check` [.github/workflows/black.yml:13-15](). Contributors are encouraged to run `black` locally before pushing [CONTRIBUTING.md:28]().

### Contribution Expectations
- **Maintain Consistency**: New features (like benchmarks) should follow existing patterns and reuse shared helper functions [CONTRIBUTING.md:26]().
- **Issue Lifecycle**: Issues with no activity for ≥ 12 months are closed as stale [CONTRIBUTING.md:35]().
- **Maintainers**: Core maintainers include `@trevor-cai`, `@A-Vamshi`, `@jeffreyip`, and `@kritinv` [MAINTAINERS.md:5-8]().

**Sources:** [CONTRIBUTING.md:26-35](), [MAINTAINERS.md:5-8](), [.github/workflows/black.yml:1-18]()

---

