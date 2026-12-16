<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 6 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daily_tests.yaml](.github/workflows/daily_tests.yaml)
- [.github/workflows/lint_check.yaml](.github/workflows/lint_check.yaml)
- [.github/workflows/sonar.yaml](.github/workflows/sonar.yaml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [assets/solve_puzzle.png](assets/solve_puzzle.png)
- [tests/bamboo.jpeg](tests/bamboo.jpeg)
- [tests/image.webp](tests/image.webp)
- [tests/panda.jpg](tests/panda.jpg)
- [tests/test_hf_model.py](tests/test_hf_model.py)

</details>



This page provides guidelines and information for those who want to contribute to the InternLM project. It covers the code quality standards, testing requirements, contribution workflows, and repository maintenance procedures. For information about InternLM's development ecosystem and training tools, see [Training Ecosystem](#5.1).

## Code Quality and Standards

InternLM follows Google's Python style guide as indicated by the `.pylintrc` configuration. Contributors are expected to adhere to these standards and use the provided pre-commit hooks to ensure code quality before submitting pull requests.

### Pre-commit Hooks

The project uses pre-commit hooks to automate code quality checks. These hooks are defined in the [.pre-commit-config.yaml]() file. To set up pre-commit:

```bash
pip install pre-commit
pre-commit install
```

The following hooks are configured:

| Hook Type | Tool | Purpose |
|-----------|------|---------|
| Linting | flake8 | Checks for PEP8 compliance and other code quality issues |
| Import Sorting | isort | Ensures imports are properly organized |
| Formatting | yapf | Formats code according to style guidelines |
| Spelling | codespell | Checks for spelling errors in code |
| Markdown | mdformat | Ensures consistent Markdown formatting |
| Documentation | docformatter | Formats docstrings for consistency |
| General | Various pre-commit hooks | Checks for trailing whitespace, YAML validity, etc. |

Sources: [.pre-commit-config.yaml]()

### Linting Requirements

The project uses flake8 with specific configuration as seen in [.github/workflows/lint_check.yaml:18-21]():

- Maximum line length: 120 characters
- Ignored errors: F403, F405, W504, W503, E203

Linting checks run automatically on pull requests to ensure code quality.

Sources: [.github/workflows/lint_check.yaml]()

## Testing Infrastructure and CI/CD

InternLM uses a comprehensive test suite and continuous integration to maintain code quality.

Contribution Process Flow

```mermaid
flowchart TD
    Developer["Developer"] --> CreateIssue["Create Issue or Pick Existing One"]
    CreateIssue --> ForkRepo["Fork Repository"]
    ForkRepo --> CreateBranch["Create Branch"]
    CreateBranch --> MakeChanges["Make Changes"]
    MakeChanges --> RunPrecommit["Run Pre-commit Hooks"]
    RunPrecommit --> RunTests["Run Tests"]
    RunTests --> SubmitPR["Submit Pull Request"]
    SubmitPR --> CodeReview["Code Review"]
    CodeReview --> ChangesRequested{"Changes Requested?"}
    ChangesRequested -- "Yes" --> MakeChanges
    ChangesRequested -- "No" --> MergePR["Merge PR"]
    MergePR --> CloseIssue["Close Issue"]
    
    subgraph PrecommitHooks["Pre-commit Hooks (.pre-commit-config.yaml)"]
        Flake8["flake8"]
        Isort["isort"]
        Yapf["yapf"]
        Codespell["codespell"]
        MDFormat["mdformat"]
    end
    
    RunPrecommit --> Flake8
    RunPrecommit --> Isort
    RunPrecommit --> Yapf
    RunPrecommit --> Codespell
    RunPrecommit --> MDFormat
```

Sources: [.pre-commit-config.yaml](), [.github/workflows/lint_check.yaml]()

### Test Suite Overview

The test suite in the `tests/` directory is organized by model type and functionality. Each test class focuses on a specific model type or capability:

| Test Class | Purpose | File |
|------------|---------|------|
| TestChat | Tests chat model functionality | tests/test_hf_model.py |
| TestBase | Tests base model functionality | tests/test_hf_model.py |
| TestMath | Tests math model capabilities | tests/test_hf_model.py |
| TestReward | Tests reward model scoring | tests/test_hf_model.py |
| TestMMModel | Tests multimodal model functionality | tests/test_hf_model.py |
| TestMMVlModel | Tests vision-language model functionality | tests/test_hf_model.py |
| TestXcomposer2d5Model | Tests Xcomposer2.5 model functionality | tests/test_hf_model.py |
| TestChatAwq | Tests AWQ-quantized chat models | tests/test_hf_model.py |

Testing Infrastructure

```mermaid
flowchart TD
    Tests["Tests"] --> LocalTests["Local Tests"]
    Tests --> CITests["CI Tests"]
    
    LocalTests --> PyTest["pytest Command"]
    PyTest --> TestHFModel["tests/test_hf_model.py"]
    
    CITests --> PRTests["PR Tests (lint_check.yaml)"]
    CITests --> DailyTests["Daily Tests (daily_tests.yaml)"]
    
    PRTests --> LintChecks["Lint Checks (flake8, isort)"]
    PRTests --> ModelTests["Model Tests"]
    
    DailyTests --> TransformersTests["Transformers Compatibility (v4.38.0 & latest)"]
    DailyTests --> ModelPerformanceTests["Model Performance Tests"]
    DailyTests --> FeishuNotification["Feishu Notification on Failure"]
    
    subgraph TestComponents["Test Components in test_hf_model.py"]
        TestChat["TestChat - Chat Model Tests"]
        TestBase["TestBase - Base Model Tests"]
        TestMath["TestMath - Math Model Tests"]
        TestReward["TestReward - Reward Model Tests"]
        TestMMModel["TestMMModel - Multimodal Tests"]
        TestMMVlModel["TestMMVlModel - Vision-Language Tests"]
        TestXcomposer["TestXcomposer2d5Model - Composer Tests"]
        TestChatAwq["TestChatAwq - AWQ Model Tests"]
        AssertModel["assert_model() Function"]
    end
    
    ModelTests --> TestComponents
```

Sources: [tests/test_hf_model.py](), [.github/workflows/daily_tests.yaml]()

### Daily Automated Tests

Daily automated tests run via the [.github/workflows/daily_tests.yaml]() workflow to ensure the model's compatibility with various environments and dependencies. Key aspects include:

- Tests run on a specific SLURM partition (`llm_s`)
- Tests use a conda environment (`internlm-model-base`)
- Tests check model loading with multiple transformers versions (4.38.0 and latest)
- Tests install specific dependencies including:
  - torch 2.2.2
  - flash-attention
  - auto-gptq 0.6.0
  - lmdeploy
- Failed tests trigger notifications to team members via Feishu webhook

The tests verify:
- Model loading and inference on GPU
- Chat functionality with various prompts
- Math capabilities
- Reward model scoring
- Multimodal capabilities

Sources: [.github/workflows/daily_tests.yaml:1-72]()

### Running Tests Locally

To run tests locally, use pytest with the following command:

```bash
pytest -s -v --color=yes ./tests/test_hf_model.py
```

This command runs all the tests in the test_hf_model.py file with verbose output.

Sources: [.github/workflows/daily_tests.yaml:53]()

## Issue and PR Management

InternLM uses GitHub's issue and PR system with automated processes to keep the repository organized.

Issue and PR Lifecycle

```mermaid
flowchart TD
    IssueCreated["Issue or PR Created"] --> ActiveDevelopment["Active Development"]
    ActiveDevelopment --> ActivityCheck{"Activity in 7 days? (stale.yml)"}
    ActivityCheck -- "Yes" --> ActiveDevelopment
    ActivityCheck -- "No" --> MarkedStale["Marked as Stale"]
    MarkedStale --> StaleActivityCheck{"Activity in 7 days?"}
    StaleActivityCheck -- "Yes" --> ActiveDevelopment
    StaleActivityCheck -- "No" --> AutoClosed["Automatically Closed"]
    
    subgraph ExemptFromStaleProcess["Exempt From Stale Process"]
        EnhancementLabel["Issues labeled 'enhancement'"]
        PlannedLabel["Issues labeled 'planned'"]
    end
    
    EnhancementLabel --> ActiveDevelopment
    PlannedLabel --> ActiveDevelopment
```

Sources: [.github/workflows/stale.yml]()

### Handling Stale Issues and PRs

The repository uses an automated process defined in [.github/workflows/stale.yml]() to handle stale issues and PRs:

- The stale check runs daily at 01:30 a.m. UTC
- Issues and PRs without activity for 7 days are marked as stale
- If no activity occurs within another 7 days, they are automatically closed
- Issues labeled as "enhancement" or "planned" are exempt from this process
- The stale label is automatically removed when the issue or PR is updated or commented on
- Custom messages are provided for stale and closed issues/PRs
- A maximum of 50 issues/PRs are processed per run

Sources: [.github/workflows/stale.yml:1-33]()

## Code Quality Tools

InternLM uses a variety of tools to maintain code quality throughout the repository.

Code Quality Toolchain

```mermaid
flowchart TD
    CodeQualityTools["Code Quality Tools"] --> Linting["Linting"]
    CodeQualityTools --> Formatting["Formatting"]
    CodeQualityTools --> StaticAnalysis["Static Analysis"]
    CodeQualityTools --> OtherChecks["Other Checks"]
    
    Linting --> Flake8["flake8 (lint_check.yaml)"]
    Linting --> Pylint["pylint (.pylintrc)"]
    
    Formatting --> Isort["isort (pre-commit-config.yaml)"]
    Formatting --> Yapf["yapf (pre-commit-config.yaml)"]
    Formatting --> Docformatter["docformatter (pre-commit-config.yaml)"]
    
    StaticAnalysis --> SonarQube["SonarQube (sonar.yaml)"]
    
    OtherChecks --> PrecommitHooks["pre-commit hooks"]
    OtherChecks --> Codespell["codespell"]
    OtherChecks --> MDFormat["Markdown formatting"]
    
    subgraph LintingConfig["Linting Configuration"]
        MaxLineLength["Max Line Length: 120"]
        IgnoredErrors["Ignored Errors: F403, F405, W504, W503, E203"]
    end
    
    Flake8 --> MaxLineLength
    Flake8 --> IgnoredErrors
```

Sources: [.pre-commit-config.yaml](), [.github/workflows/lint_check.yaml](), [.github/workflows/sonar.yaml](), [.pylintrc]()

### Static Code Analysis

The project uses SonarQube for static code analysis as defined in [.github/workflows/sonar.yaml]() to identify code smells, bugs, and security vulnerabilities. This workflow can be triggered manually and uses the sonarsource/sonarqube-scan-action to perform the analysis.

Sources: [.github/workflows/sonar.yaml:1-17]()

## Repository Maintenance

InternLM uses several GitHub Actions workflows to maintain the repository:

1. **Lint Checking** ([.github/workflows/lint_check.yaml]()):
   - Triggered on push and pull requests to main and develop branches
   - Runs flake8 and isort checks

2. **Daily Tests** ([.github/workflows/daily_tests.yaml]()):
   - Runs daily at 19:48 UTC
   - Tests model compatibility with different transformers versions
   - Notifies via Feishu on failure

3. **Stale Issue Management** ([.github/workflows/stale.yml]()):
   - Runs daily at 01:30 UTC
   - Marks and closes stale issues and PRs

4. **Static Code Analysis** ([.github/workflows/sonar.yaml]()):
   - Manual trigger workflow
   - Runs SonarQube analysis

These automated workflows help maintain code quality and keep the repository organized.

Sources: [.github/workflows/lint_check.yaml](), [.github/workflows/daily_tests.yaml](), [.github/workflows/stale.yml](), [.github/workflows/sonar.yaml]()

---

