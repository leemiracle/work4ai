<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 9 Development and Contributing · fetched 2026-11-13 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/CONTRIBUTION.md](OSWorld-main/CONTRIBUTION.md)

</details>



This document provides an overview of the development workflow and contribution process for OSWorld. It covers how to set up a development environment, maintain code quality, and contribute to the project through bug reports, feature implementations, new tasks, or agent baselines.

For detailed information on specific aspects of development:
- For environment setup and tooling, see [Development Environment](#9.1)
- For code quality standards and test execution, see [Code Quality and Testing](#9.2)
- For the contribution process and guidelines, see [Contributing Guidelines](#9.3)
- For documentation building and updates, see [Documentation](#9.4)

## Contribution Philosophy

OSWorld welcomes contributions from developers of all experience levels. Contributions can include:
- **Bug Reports**: Identifying and documenting unexpected behaviors or errors
- **Feature Implementations**: Adding new capabilities to the core framework
- **Task Contributions**: Expanding the benchmark with new evaluation tasks
- **Agent Baselines**: Implementing new agent models for comparison
- **Documentation**: Improving clarity and completeness of technical documentation
- **Code Reviews**: Reviewing pull requests from other contributors

**Sources**: Diagram 6 from high-level system architecture

## Repository Structure

The OSWorld codebase is organized into distinct functional areas, each serving a specific purpose in the system architecture.

### Core Repository Layout

```mermaid
graph TB
    Root["OSWorld Repository Root"]
    
    DesktopEnv["desktop_env/<br/>Core Framework"]
    Evaluators["desktop_env/evaluators/<br/>Evaluation System"]
    Controllers["desktop_env/controllers/<br/>VM Command Execution"]
    Providers["desktop_env/providers/<br/>VM Provider Implementations"]
    
    EvalExamples["evaluation_examples/<br/>Task Definitions"]
    MMAgents["mm_agents/<br/>Agent Implementations"]
    
    Config[".mise.toml, .envrc<br/>Environment Configuration"]
    PreCommit[".pre-commit-config.yaml<br/>Code Quality Hooks"]
    CI[".github/workflows/<br/>CI Test Suites"]
    
    Docs["docs/<br/>Documentation"]
    
    Root --> DesktopEnv
    Root --> EvalExamples
    Root --> MMAgents
    Root --> Config
    Root --> PreCommit
    Root --> CI
    Root --> Docs
    
    DesktopEnv --> Evaluators
    DesktopEnv --> Controllers
    DesktopEnv --> Providers
    
    Evaluators --> Getters["getters/<br/>State Retrieval Functions"]
    Evaluators --> Metrics["metrics/<br/>Comparison Functions"]
    
    Controllers --> PythonController["python.py<br/>PythonController"]
    Controllers --> SetupController["setup.py<br/>SetupController"]
    
    Providers --> VMware["vmware.py"]
    Providers --> VirtualBox["virtualbox.py"]
    Providers --> Docker["docker.py"]
    Providers --> AWS["aws.py"]
```

**Sources**: Diagram 1 (Overall OSWorld System Architecture), Diagram 6 (Development and Contribution Workflow)

### Key Directories and Components

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `desktop_env/` | Core framework implementing gym interface | `desktop_env.py`, `actions.py` |
| `desktop_env/controllers/` | VM command execution and setup | `python.py`, `setup.py` |
| `desktop_env/providers/` | VM provider implementations | `vmware.py`, `virtualbox.py`, `docker.py`, `aws.py` |
| `desktop_env/evaluators/` | Evaluation metrics and getters | `getters/__init__.py`, various getter modules |
| `evaluation_examples/` | Benchmark task definitions | JSON files with task configurations |
| `mm_agents/` | Agent implementation baselines | Agent classes implementing the agent interface |
| `.github/workflows/` | CI/CD pipeline definitions | `gpu_unit_tests.yml`, `cpu_unit_tests.yml`, `vllm.yml`, `sglang.yml` |

**Sources**: Diagram 1 (Overall OSWorld System Architecture), CONTRIBUTING.md (from verl example)

## Development Workflow Overview

The standard development workflow follows these stages:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repository"
    participant Local as "Local Environment"
    participant PreCommit as "Pre-commit Hooks"
    participant CI as "GitHub Actions CI"
    participant Main as "Main Repository"
    
    Dev->>Fork: Fork repository
    Dev->>Local: Clone fork locally
    Dev->>Local: Install mise + direnv
    Local->>Local: Setup Python 3.12 venv
    Dev->>Local: pip install -e .[test,vllm]
    Dev->>PreCommit: Install pre-commit hooks
    
    loop Development Cycle
        Dev->>Local: Make code changes
        Dev->>Local: Run tests locally
        Dev->>PreCommit: Run pre-commit checks
        PreCommit->>PreCommit: ruff linting
        PreCommit->>PreCommit: autogen-trainer-cfg
        PreCommit-->>Dev: Pass/Fail
    end
    
    Dev->>Fork: Push changes to branch
    Dev->>Main: Create Pull Request
    Main->>CI: Trigger test workflows
    CI->>CI: GPU unit tests
    CI->>CI: CPU unit tests
    CI->>CI: vLLM tests
    CI->>CI: SGLang tests
    CI-->>Main: Test results
    Main->>Main: Code review
    Main->>Main: Merge PR
```

**Sources**: CONTRIBUTING.md (verl example structure), Diagram 6 (Development and Contribution Workflow)

## Issue Labels and Navigation

OSWorld uses GitHub issue labels to categorize and prioritize work. These labels help contributors find appropriate issues based on their experience level and interest areas.

### Issue Label System

| Label | Purpose | Target Audience |
|-------|---------|-----------------|
| `good first issue` | Beginner-friendly issues with limited scope | New contributors |
| `call for contribution` | Community-requested features or tasks | All contributors |
| `RFC` | Request for Comments on architectural decisions | Experienced developers |
| `roadmap` | Future development plans and strategic initiatives | Project maintainers and stakeholders |
| `bug` | Confirmed bugs requiring fixes | Bug fixers |
| `enhancement` | New features or improvements | Feature developers |
| `documentation` | Documentation improvements needed | Technical writers |

**Finding Issues to Contribute**:
- Browse [good first issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22good+first+issue%22) for entry-level contributions
- Check [call for contribution](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22call+for+contribution%22) for community-requested work
- Review [RFC issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3ARFC) for architectural discussions
- Examine [roadmap issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=state%3Aopen+label%3A%22roadmap%22) for long-term planning

**Sources**: CONTRIBUTING.md (verl example), Diagram 6 (Development and Contribution Workflow)

## Contribution Types

### Code Contributions

Code contributions can target different areas of the system:

```mermaid
graph LR
    ContribTypes["Contribution<br/>Types"]
    
    CoreFramework["Core Framework<br/>desktop_env/"]
    Evaluators["Evaluation System<br/>evaluators/"]
    Providers["VM Providers<br/>providers/"]
    Agents["Agent Baselines<br/>mm_agents/"]
    Tasks["Benchmark Tasks<br/>evaluation_examples/"]
    
    ContribTypes --> CoreFramework
    ContribTypes --> Evaluators
    ContribTypes --> Providers
    ContribTypes --> Agents
    ContribTypes --> Tasks
    
    CoreFramework --> DesktopEnvPy["desktop_env.py<br/>DesktopEnv class"]
    CoreFramework --> ActionsPy["actions.py<br/>Action definitions"]
    
    Evaluators --> NewGetters["New getter functions<br/>getters/"]
    Evaluators --> NewMetrics["New metric functions<br/>metrics/"]
    
    Providers --> ProviderImpl["New provider class<br/>Implements provider API"]
    
    Agents --> AgentImpl["New agent class<br/>Implements agent interface"]
    
    Tasks --> TaskJSON["New task JSON<br/>Config + evaluator"]
```

**Sources**: Diagram 6 (Development and Contribution Workflow), Diagram 1 (Overall OSWorld System Architecture)

#### Core Framework Contributions

Contributions to `desktop_env/` involve:
- Enhancing `DesktopEnv` class functionality [desktop_env/desktop_env.py]()
- Adding new action types to `actions.py` [desktop_env/actions.py]()
- Improving controller implementations in `desktop_env/controllers/` [desktop_env/controllers/python.py](), [desktop_env/controllers/setup.py]()

#### Evaluation System Contributions

Contributions to `desktop_env/evaluators/` include:
- New getter functions for retrieving VM state [desktop_env/evaluators/getters/]()
- New metric functions for comparing expected vs actual state [desktop_env/evaluators/metrics/]()
- Application-specific evaluators [desktop_env/evaluators/getters/chrome.py](), [desktop_env/evaluators/getters/vlc.py]()

See [Metrics and Getters](#5.2) for detailed information on implementing evaluation components.

#### VM Provider Contributions

Adding support for new VM providers requires implementing the provider API in `desktop_env/providers/`:
- `start()`: Launch VM instance
- `stop()`: Shutdown VM instance
- `revert_snapshot()`: Restore VM to clean state
- Configuration management for provider-specific settings

See [VM Providers](#6) for existing provider implementations.

#### Agent Implementation Contributions

New agent baselines in `mm_agents/` must:
- Implement the agent interface documented in [Agent Interface](#8.1)
- Support at least one action space format ([Action Spaces](#8.3))
- Include configuration for model parameters and inference settings

See [Baseline Agents](#8.2) for reference implementations.

#### Benchmark Task Contributions

New tasks in `evaluation_examples/` require:
- Task configuration JSON with setup instructions
- Evaluator specification with metric and getter functions
- Expected state definition for result comparison
- Documentation of task requirements and assumptions

See [Task Configuration](#4.1) for task definition format.

**Sources**: Diagram 4 (Evaluation System Architecture), Diagram 1 (Overall OSWorld System Architecture)

### Non-Code Contributions

Non-code contributions are equally valuable:

- **Bug Reports**: Detailed issue reports with reproduction steps, expected vs actual behavior, environment details
- **Feature Requests**: Proposals for new capabilities with use cases and rationale
- **Documentation**: Improvements to README files, wiki pages, API documentation, tutorials
- **Code Reviews**: Feedback on pull requests, testing of proposed changes
- **Community Support**: Answering questions, helping other users troubleshoot issues

**Sources**: CONTRIBUTING.md (verl example)

## Development Toolchain

OSWorld uses a standardized toolchain to ensure consistency across development environments:

### Environment Management

- **mise**: Version management for Python and other dependencies [.mise.toml]()
- **direnv**: Automatic environment activation [.envrc]()
- **Python 3.12**: Required Python version
- **Virtual environment**: Isolated dependency installation

### Code Quality Tools

- **pre-commit**: Git hook framework for automated checks [.pre-commit-config.yaml]()
- **ruff**: Fast Python linter and formatter
- **autogen-trainer-cfg**: Automatic configuration file generation

### Testing Infrastructure

- **pytest**: Test framework
- **GitHub Actions**: CI/CD platform running:
  - GPU unit tests [.github/workflows/gpu_unit_tests.yml]()
  - CPU unit tests [.github/workflows/cpu_unit_tests.yml]()
  - vLLM integration tests [.github/workflows/vllm.yml]()
  - SGLang integration tests [.github/workflows/sgl.yml]()

See [Development Environment](#9.1) for detailed setup instructions and [Code Quality and Testing](#9.2) for usage guidelines.

**Sources**: Diagram 6 (Development and Contribution Workflow), CONTRIBUTING.md (verl example)

## Quick Start for Contributors

### Initial Setup

1. **Fork and Clone**:
   ```bash
   # Fork repository on GitHub
   git clone https://github.com/YOUR_USERNAME/Open-AgentRL.git
   cd Open-AgentRL
   ```

2. **Environment Setup**:
   ```bash
   # Install mise and direnv
   # Follow instructions in Development Environment section
   
   # Install dependencies
   pip install -e .[test,vllm]
   # or
   pip install -e .[test,sglang]
   ```

3. **Pre-commit Installation**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

4. **Verify Setup**:
   ```bash
   # Run pre-commit on all files
   pre-commit run --all-files
   
   # Run tests (requires VM provider configured)
   pytest tests/
   ```

### Making Changes

1. **Create Feature Branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement Changes**:
   - Edit relevant files in `desktop_env/`, `mm_agents/`, or `evaluation_examples/`
   - Follow code style guidelines
   - Add or update tests

3. **Run Quality Checks**:
   ```bash
   # Run pre-commit hooks
   pre-commit run
   
   # Run specific hook
   pre-commit run --all-files ruff
   ```

4. **Commit and Push**:
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request**:
   - Navigate to GitHub and create PR from your branch
   - Fill out PR template
   - Wait for CI checks to pass
   - Address code review feedback

**Sources**: CONTRIBUTING.md (verl example), Diagram 6 (Development and Contribution Workflow)

## Pull Request Guidelines

### PR Title Format

Follow conventional commit format:
- `feat: add new getter for Firefox bookmarks`
- `fix: resolve snapshot revert issue in VMware provider`
- `docs: update installation instructions`
- `test: add integration test for parallel execution`
- `refactor: simplify action space conversion`

### PR Checklist

Before submitting a pull request:

- [ ] Code follows pre-commit lint rules (ruff passes)
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated for user-facing changes
- [ ] CHANGELOG.md updated (if applicable)
- [ ] PR description explains motivation and changes
- [ ] Related issues linked in PR description

### Review Process

1. **Automated Checks**: GitHub Actions CI runs all test suites
2. **Maintainer Review**: Core maintainers review code quality, architecture, and functionality
3. **Community Feedback**: Other contributors may provide feedback
4. **Revisions**: Address feedback and push updates
5. **Approval**: Maintainer approves PR
6. **Merge**: PR merged into main branch

**Sources**: CONTRIBUTING.md (verl example)

## Getting Help

Resources for contributors:

- **Issues**: Search existing issues or create new ones for questions
- **Discussions**: Use GitHub Discussions for general questions and design discussions
- **Pull Requests**: Review existing PRs to understand code review standards
- **Documentation**: Read the complete wiki for technical details
- **Code**: Browse the codebase to understand implementation patterns

## License and Copyright

All contributions are subject to the Apache License 2.0. By submitting a pull request, you agree that your contributions will be licensed under the same license as the project.

See [License and Copyright](#10.4) for complete license details.

**Sources**: CONTRIBUTING.md (verl example)

---

