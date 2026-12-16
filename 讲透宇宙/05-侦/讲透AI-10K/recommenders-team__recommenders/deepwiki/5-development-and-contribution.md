<!-- source: DeepWiki mcp.deepwiki.com · repo recommenders-team/recommenders · page 5 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-ask.md](.github/ISSUE_TEMPLATE/general-ask.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AUTHORS.md](AUTHORS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



This document provides information for developers who want to contribute to the Recommenders library. It covers how to set up a development environment, understanding the repository structure, the contribution process, pull request guidelines, and project governance. For specific details on testing mechanisms, see [Testing Infrastructure](#5.1), for information about continuous integration and deployment, see [CI/CD Pipeline](#5.2), and for detailed contribution rules and expectations, see [Contribution Guidelines](#5.3).

## Development Environment Setup

There are multiple ways to set up your development environment to contribute to the Recommenders library. This section covers the main approaches.

### Local Development

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Checkout staging Branch"]
    C --> D["Create Feature Branch"]
    D --> E["Install in Dev Mode"]
    E --> F["pip install -e .[dev]"]
    E --> G["pip install -e .[gpu]"]
    E --> H["pip install -e .[spark]"]
    E --> I["pip install -e .[all]"]
    F & G & H & I --> J["Make Changes"]
    J --> K["Run Tests"]
    K --> L["Sign Commits"]
    L --> M["Create PR to staging"]
```

To set up a local development environment:

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/recommenders.git
   cd recommenders
   ```
3. Create a branch from the `staging` branch (NOT from `main`):
   ```bash
   git checkout staging
   git pull origin staging
   git checkout -b username/feature-name
   ```
4. Install the package in development mode with the appropriate extras:
   ```bash
   # For basic development
   pip install -e .[dev]
   
   # For GPU development
   pip install -e .[dev,gpu]
   
   # For Spark development
   pip install -e .[dev,spark]
   
   # For all options
   pip install -e .[all]
   ```

Sources: [SETUP.md:131-146](), [CONTRIBUTING.md:23-38]()

### Container-Based Development

The repository supports development using VS Code Dev Containers and GitHub Codespaces.

```mermaid
flowchart TD
    subgraph "Dev Container Options"
        A["devcontainer.json"] --> B["VS Code Dev Containers"]
        A --> C["GitHub Codespaces"]
    end
    
    B --> D["Local Container Development"]
    C --> E["Cloud Development Environment"]
    
    D --> F["Docker"]
    D --> G["VS Code with Remote Extension"]
    E --> H["Web-based VS Code"]
    
    F & G --> I["Local Repository Clone"]
    I --> J["Automatic Container Build"]
    J --> K["Development in Container"]
    
    H --> L["Automatic Repository Clone"]
    L --> M["Automatic Container Build"]
    M --> N["Development in Browser"]
```

#### VS Code Dev Containers

Requirements:
- [Docker](https://docs.docker.com/get-started/get-docker/)
- [VS Code Remote Development Extension Pack](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.vscode-remote-extensionpack)

Steps:
1. Open the repository folder in VS Code
2. VS Code will detect the `.devcontainer/devcontainer.json` file and prompt to reopen in container
3. The container will be built with all required dependencies

#### GitHub Codespaces

1. Go to the [Recommenders repository](https://github.com/recommenders-team/recommenders)
2. Switch to the branch of interest
3. Click "Code" > "Codespaces" > "Create codespace on the branch"

Sources: [SETUP.md:147-231](), [.devcontainer/devcontainer.json]()

## Repository Structure

Understanding the repository structure is essential for effective contribution.

```mermaid
flowchart TD
    A["recommenders Repository"] --> B["recommenders/"]
    A --> C["examples/"]
    A --> D["tests/"]
    A --> E["contrib/"]
    A --> F["tools/"]
    
    B --> B1["__init__.py: Version Info"]
    B --> B2["models/: Algorithm Implementations"]
    B --> B3["datasets/: Data Loading Utilities"]
    B --> B4["evaluation/: Metrics Functions"]
    B --> B5["utils/: Helper Functions"]
    
    C --> C1["00_quick_start/: Basic Examples"]
    C --> C2["01_prepare_data/: Data Preparation"]
    C --> C3["02_model/: Model Implementation"]
    C --> C4["03_evaluate/: Evaluation Examples"]
    C --> C5["04_model_select_and_optimize/: Tuning"]
    C --> C6["05_operationalize/: Deployment"]
    
    D --> D1["unit/: Component Tests"]
    D --> D2["integration/: System Tests"]
    D --> D3["smoke/: Basic Functionality"]
```

| Directory | Purpose |
| --- | --- |
| `recommenders/` | Core package source code |
| `examples/` | Jupyter notebooks demonstrating usage |
| `tests/` | Unit, integration, and smoke tests |
| `contrib/` | Independent or incubating algorithms |
| `tools/` | Utility scripts for development and deployment |
| `.github/` | GitHub templates and workflow definitions |

Sources: [README.md:30-36](), [README.md:122-126]()

## Contribution Process

### Finding an Issue

```mermaid
flowchart TD
    A["Browse Issues"] --> B["existing-issue"]
    A --> C["Create New Issue"]
    C --> D["Issue Templates"]
    D --> E["Bug Report"]
    D --> F["Feature Request"]
    D --> G["General Ask"]
    E & F & G --> H["Issue Created"]
    H --> I["Self-Assign"]
    B --> I
    I --> J["Begin Development"]
```

Begin by finding an issue to work on or creating a new one if needed:
- Browse [open issues](https://github.com/recommenders-team/recommenders/issues)
- Create a new issue using the appropriate template for bugs, features, or questions
- For first-time contributors, look for issues labeled "good first issue"

Sources: [CONTRIBUTING.md:28-28](), [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-ask.md]()

### Making Changes

1. Make your code changes following the project's coding guidelines
2. Add tests for new functionality
3. Update documentation as needed
4. Run tests locally:
   ```bash
   pytest
   ```
5. Sign your commits:
   ```bash
   git commit -s -m "Your commit message"
   ```

Sources: [CONTRIBUTING.md:32-34](), [README.md:143-147]()

### Pull Request Process

```mermaid
flowchart TD
    A["Developer Fork"] --> B["Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Sign Commits"]
    D --> E["Push to Fork"]
    E --> F["Create PR to staging"]
    F --> G["PR Template"]
    G --> H["CI Checks Run"]
    H --> I["Maintainer Review"]
    I --> J["Address Feedback"]
    J --> K["Merge to staging"]
    K --> L["Eventually Merge to main"]
    L --> M["New Release"]
```

1. Push your changes to your fork
2. Create a pull request to the `staging` branch (NOT to `main`)
3. Fill out the pull request template with a description, related issues, and references
4. Ensure all CI checks pass
5. Address feedback from reviewers
6. Once approved, a maintainer will merge your PR

Key requirements for PRs:
- Target the `staging` branch, not `main`
- Include tests for new functionality
- Follow code style guidelines
- Sign all commits with `git commit -s`
- Include documentation updates if needed

Sources: [CONTRIBUTING.md:36-36](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

## Testing Infrastructure

The Recommenders library uses a comprehensive testing framework to ensure code quality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        A["pytest"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Smoke Tests"]
    end
    
    B --> E["tests/unit/"]
    C --> F["tests/integration/"]
    D --> G["tests/smoke/"]
    
    H["Local Testing"] --> I["Run All Tests: pytest"]
    H --> J["Run Unit Tests: pytest tests/unit"]
    H --> K["Run Integration Tests: pytest -m 'integration'"]
    H --> L["Run Smoke Tests: pytest -m 'smoke'"]
    
    M["CI Testing"] --> N["GitHub Actions"]
    N --> O["PR Gate Tests"]
    N --> P["Nightly Builds"]
    O --> Q["CPU Tests"]
    O --> R["GPU Tests"]
    O --> S["Spark Tests"]
```

For a detailed explanation of the testing infrastructure, see [Testing Infrastructure](#5.1).

Sources: [README.md:151-153](), [README.md:155-163]()

## Project Governance

The Recommenders library is governed by a community of maintainers and contributors.

```mermaid
flowchart TD
    A["Community"] --> B["Contributors"]
    B --> C["Issues"]
    B --> D["Pull Requests"]
    D --> E["Maintainers"]
    E --> F["Code Review"]
    F --> G["Merge Decision"]
    G --> H["staging Branch"]
    H --> I["Release Process"]
    I --> J["main Branch"]
    J --> K["PyPI Package"]
    K --> L["recommenders.__version__"]
```

### Roles and Responsibilities

| Role | Responsibilities |
| --- | --- |
| Contributors | Submit code, documentation, or other artifacts |
| Maintainers | Review PRs, make release decisions, guide project direction |

The maintainers team includes:
- Andreas Argyriou
- Jianxun Lian
- Jun Ki Min
- Miguel González-Fierro
- Scott Graham
- Simon Zhao
- Tao Wu

Sources: [AUTHORS.md:14-43](), [.github/CODEOWNERS:1-5](), [recommenders/__init__.py:1-9]()

## Release Process

The process for making a new release:

1. Ensure code in main passes all tests
2. Create a tag with the version number: `git tag -a x.y.z -m "Recommenders x.y.z"`
3. Push the tag: `git push origin x.y.z`
4. Release pipeline runs tests, generates wheel and tar.gz for GitHub release
5. Complete the draft release with changes
6. Publish to PyPI

Sources: [SETUP.md:241-255]()

## Code of Conduct

The Recommenders project adheres to a [Code of Conduct](CODE_OF_CONDUCT.md) to ensure a welcoming community:

- Be friendly and patient
- Be welcoming to all backgrounds
- Be respectful
- Understand disagreements constructively
- Remember that we're different

Additionally, the team adopts these behaviors:
- Do not point fingers
- Provide code feedback based on evidence
- Ask questions, don't give answers

Sources: [CODE_OF_CONDUCT.md:6-42](), [CONTRIBUTING.md:85-120]()

## Contribution Checklist

Before submitting a PR, ensure you've completed these steps:

| Step | Description |
| --- | --- |
| ✅ Branch | Created branch from `staging` (not `main`) |
| ✅ Code | Follows project style guidelines |
| ✅ Tests | Added tests for new functionality |
| ✅ Documentation | Updated relevant documentation |
| ✅ Signed Commits | Used `git commit -s` for all commits |
| ✅ PR Target | Targeting `staging` branch, not `main` |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:15-22](), [CONTRIBUTING.md:32-36]()

## Getting Help

If you need assistance with the contribution process:
- Open an issue using the [general ask template](https://github.com/recommenders-team/recommenders/issues/new?template=general-ask.md)
- Join the [Recommenders Slack channel](https://join.slack.com/t/lfaifoundation/shared_invite/zt-2iyl7zyya-g5rOO5K518CBoevyi28W6w)
- Reach out to maintainers through GitHub discussions

Sources: [README.md:14-16](), [.github/ISSUE_TEMPLATE/general-ask.md]()

---

