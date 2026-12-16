<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd-docs.yml](.github/workflows/cd-docs.yml)
- [.github/workflows/cd-post-release-tests.yml](.github/workflows/cd-post-release-tests.yml)
- [.github/workflows/cd-syft-dev.yml](.github/workflows/cd-syft-dev.yml)
- [.github/workflows/cd-syft.yml](.github/workflows/cd-syft.yml)
- [.github/workflows/cd-syftcli.yml](.github/workflows/cd-syftcli.yml)
- [.github/workflows/e2e-tests-notebook.yml](.github/workflows/e2e-tests-notebook.yml)
- [.github/workflows/post-merge-tasks.yml](.github/workflows/post-merge-tasks.yml)
- [.github/workflows/pr-tests-frontend.yml](.github/workflows/pr-tests-frontend.yml)
- [.github/workflows/pr-tests-helm-lint.yml](.github/workflows/pr-tests-helm-lint.yml)
- [.github/workflows/pr-tests-helm-upgrade.yml](.github/workflows/pr-tests-helm-upgrade.yml)
- [.github/workflows/pr-tests-linting.yml](.github/workflows/pr-tests-linting.yml)
- [.github/workflows/pr-tests-stack.yml](.github/workflows/pr-tests-stack.yml)
- [.github/workflows/pr-tests-syft.yml](.github/workflows/pr-tests-syft.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/grid/scripts/helm_upgrade.sh](packages/grid/scripts/helm_upgrade.sh)
- [releases.md](releases.md)
- [tox.ini](tox.ini)

</details>



This page provides a comprehensive guide for developers who want to contribute to PySyft. It covers the development environment setup, workflow, build system, testing framework, CI/CD pipeline, and versioning strategy. For information about deploying PySyft in various environments, see [Deployment](#7).

## Development Environment Setup

PySyft development supports multiple platforms and requires several tools to be installed.

### Prerequisites

- **Python:** 3.10, 3.11, or 3.12 (3.12 recommended)
- **Package Management:** pip/uv for Python dependencies
- **Containerization:** Docker for building and testing containers
- **Kubernetes:** k3d for local Kubernetes development
- **Version Control:** Git for source code management
- **PNPM:** For frontend development

### Setting Up Local Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OpenMined/PySyft.git
   cd PySyft
   ```

2. **Install development dependencies:**
   ```bash
   pip install uv tox tox-uv
   ```

3. **Install pre-commit hooks:**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

Sources: [.pre-commit-config.yaml:1-178](), [tox.ini:58-64]()

## Development Workflow

```mermaid
graph LR
    subgraph "Development Flow"
        Dev["Developer"] --> Clone["Clone Repository"]
        Clone --> Setup["Setup Environment"]
        Setup --> Branch["Create Branch"]
        Branch --> Code["Make Code Changes"]
        Code --> Lint["Run Pre-commit Hooks"]
        Lint --> Test["Run Tests Locally"]
        Test --> PR["Create Pull Request"]
        PR --> CI["CI/CD Validation"]
        CI --> Review["Code Review"]
        Review --> Merge["Merge to dev/main"]
    end
```

Sources: [.github/workflows/pr-tests-linting.yml:1-60](), [.github/workflows/pr-tests-syft.yml:1-590](), [.github/workflows/pr-tests-stack.yml:1-1085]()

### Code Organization

PySyft is organized into multiple packages under the `packages/` directory:

- **syft:** The core PySyft library
- **grid:** Server components including backend, frontend, and Kubernetes deployments
- **syftcli:** Command-line interface for PySyft

### Making Changes

1. Create a new branch for your changes
2. Make your changes following the code style guidelines
3. Run the appropriate tests for your changes
4. Submit a pull request

### Commit Guidelines

- Use descriptive commit messages
- Reference issue numbers when applicable
- Keep commits focused on a single change

## Build System

PySyft uses tox as its primary build system, which provides a standardized way to run tests, build packages, and perform other development tasks.

```mermaid
graph TD
    subgraph "Tox Environments"
        tox["tox"] --> dev["Development\ndev.*"]
        tox --> lint["Linting\nlint"]
        tox --> test["Testing\n*.test.*"]
        tox --> docs["Documentation\nsyft.docs"]
        tox --> publish["Publishing\n*.publish"]
        tox --> build["Building\n*.build.*"]
    end
    
    dev --> k8s["Kubernetes\ndev.k8s.*"]
    dev --> container["Container\nsingle_container.*"]
    
    test --> unit["Unit Tests\n*.test.unit"]
    test --> integration["Integration Tests\n*.test.integration"]
    test --> scenario["Scenario Tests\n*.test.scenario"]
    test --> notebook["Notebook Tests\n*.test.notebook"]
```

Sources: [tox.ini:1-56](), [tox.ini:163-174]()

### Commonly Used Tox Environments

| Environment | Description |
|-------------|-------------|
| `lint` | Run linting on the codebase |
| `syft.test.unit` | Run unit tests for syft package |
| `syft.test.integration` | Run integration tests |
| `syft.test.scenario` | Run scenario tests |
| `syft.test.notebook` | Run notebook tests |
| `syft.docs` | Build documentation |
| `dev.k8s.start` | Start Kubernetes development environment |
| `dev.k8s.deploy` | Deploy to Kubernetes development environment |

Sources: [tox.ini:1-56](), [tox.ini:270-296](), [tox.ini:163-174]()

### Frontend Development

For frontend development, the project uses a Docker-based setup defined in `frontend.dockerfile`. The frontend workflow includes:

1. Development environment with hot reloading
2. Unit tests using PNPM
3. Production build and deployment

Sources: [packages/grid/frontend/frontend.dockerfile:1-51](), [.github/workflows/pr-tests-frontend.yml:1-88]()

## CI/CD Pipeline

PySyft employs an extensive CI/CD pipeline using GitHub Actions to automate testing, building, and releasing.

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> Tests["Tests"]
        Tests --> Build["Build"]
        Tests --> Deploy["Deploy"]
        
        Build --> PostTests["Post-Release Tests"]
        
        subgraph "Testing Layers"
            unit["Unit Tests"]
            integration["Integration Tests"]
            scenario["Scenario Tests"]
            notebook["Notebook Tests"]
            helm["Helm Chart Tests"]
        end
        
        subgraph "Release Process"
            Version["Version Bump"]
            Protocol["Protocol Version Check"]
            PyPI["PyPI Release"]
            DockerHub["Docker Images Push"]
            HelmChart["Helm Chart Deploy"]
        end
        
        Tests --> unit
        Tests --> integration
        Tests --> scenario
        Tests --> notebook
        Tests --> helm
        
        Deploy --> Version
        Deploy --> Protocol
        Deploy --> PyPI
        Deploy --> DockerHub
        Deploy --> HelmChart
    end
```

Sources: [.github/workflows/cd-syft.yml:1-594](), [.github/workflows/pr-tests-stack.yml:1-1085](), [.github/workflows/pr-tests-syft.yml:1-590]()

### PR Validation Workflows

PRs to the PySyft repository trigger several validation workflows:

1. **Linting:** Checks code style and formatting
2. **Unit Tests:** Tests individual components
3. **Integration Tests:** Tests component interactions
4. **Scenario Tests:** Tests real-world scenarios
5. **Notebook Tests:** Validates Jupyter notebooks

These tests run across multiple platforms (Ubuntu, macOS, Windows) and Python versions (3.10, 3.11, 3.12).

Sources: [.github/workflows/pr-tests-linting.yml:1-60](), [.github/workflows/pr-tests-syft.yml:1-590](), [.github/workflows/pr-tests-stack.yml:1-1085]()

### Release Workflows

The release process is automated through GitHub Actions:

1. **Syft Release (`cd-syft.yml`):**
   - Builds and publishes Docker images
   - Publishes PyPI package
   - Deploys Helm charts
   - Runs post-release tests

2. **SyftCLI Release (`cd-syftcli.yml`):**
   - Builds and publishes PyPI package
   - Creates binaries for multiple platforms
   - Creates GitHub release

3. **Development Deployment (`cd-syft-dev.yml`):**
   - Builds and pushes Docker images
   - Deploys to development environment

Sources: [.github/workflows/cd-syft.yml:1-594](), [.github/workflows/cd-syftcli.yml:1-190](), [.github/workflows/cd-syft-dev.yml:1-190]()

## Testing Framework

PySyft has a comprehensive testing framework that helps ensure code quality and reliability.

```mermaid
graph TD
    subgraph "Testing Framework"
        Tests["Tests"] --> Unit["Unit Tests"]
        Tests --> Integration["Integration Tests"]
        Tests --> Scenario["Scenario Tests"]
        Tests --> Notebook["Notebook Tests"]
        
        Unit --> UnitPython["Python Processes"]
        Integration --> IntegrationPython["Python Processes"]
        Integration --> IntegrationK8s["Kubernetes"]
        
        Scenario --> ScenarioPython["Python Processes"]
        Scenario --> ScenarioK8s["Kubernetes"]
        
        Notebook --> NotebookPython["Python Processes"]
        Notebook --> NotebookK8s["Kubernetes"]
        
        ScenarioPython --> ScenarioSync["Sync Tests"]
        ScenarioK8s --> ScenarioSyncK8s["Sync Tests K8s"]
        
        NotebookPython --> NotebookScenario["Scenario Tests"]
        NotebookK8s --> NotebookScenarioK8s["Scenario Tests K8s"]
    end
```

Sources: [tox.ini:270-296](), [tox.ini:376-502](), [tox.ini:559-557]()

### Unit Tests

Unit tests focus on testing individual components in isolation. Run them with:

```bash
tox -e syft.test.unit
```

Unit tests are executed across multiple platforms and Python versions during CI.

Sources: [tox.ini:270-296](), [.github/workflows/pr-tests-syft.yml:23-99]()

### Integration Tests

Integration tests verify that different components work together correctly. Run them with:

```bash
tox -e syft.test.integration
```

For Kubernetes integration tests:

```bash
tox -e stack.test.integration.k8s
```

Sources: [tox.ini:707-736](), [tox.ini:737-836](), [.github/workflows/pr-tests-stack.yml:67-127](), [.github/workflows/pr-tests-stack.yml:128-277]()

### Scenario Tests

Scenario tests validate more complex, real-world scenarios. They come in two forms:

1. **Regular Scenario Tests:**
   ```bash
   tox -e syft.test.scenario
   ```

2. **Sync Scenario Tests:** Test data synchronization
   ```bash
   tox -e syft.test.scenario.sync
   ```

There are also Kubernetes variants of these tests.

Sources: [tox.ini:297-332](), [tox.ini:334-373](), [.github/workflows/pr-tests-syft.yml:191-293](), [.github/workflows/pr-tests-syft.yml:293-394]()

### Notebook Tests

Notebook tests run Jupyter notebooks to ensure examples are working. Run them with:

```bash
tox -e syft.test.notebook
```

For scenario notebook tests:

```bash
tox -e syft.test.notebook.scenario
```

There are also Kubernetes variants of these tests.

Sources: [tox.ini:376-413](), [tox.ini:414-470](), [.github/workflows/pr-tests-syft.yml:100-190](), [.github/workflows/pr-tests-syft.yml:395-505]()

## Versioning

PySyft follows a versioning strategy that includes both regular releases and beta releases.

```mermaid
graph LR
    subgraph "Versioning System"
        Version["Version Number\ne.g., 0.9.5"] --> Major["Major\nBreaking Changes"]
        Version --> Minor["Minor\nNew Features"]
        Version --> Patch["Patch\nBugfixes"]
        Version --> Beta["Beta\ne.g., -beta.1"]
        
        Protocol["Protocol Version"] --> ProtoMajor["Major\nIncompatible Changes"]
        Protocol --> ProtoMinor["Minor\nBackward Compatible"]
        
        Release["Release Process"] --> Stable["Stable Release"]
        Release --> BetaRelease["Beta Release"]
        
        Stable --> Tag["Git Tag"]
        Stable --> PyPI["PyPI Release"]
        Stable --> DockerHub["Docker Image"]
        
        BetaRelease --> BetaTag["Git Beta Tag"]
        BetaRelease --> BetaPyPI["PyPI Beta Release"]
        BetaRelease --> BetaDockerHub["Docker Beta Image"]
    end
```

Sources: [.github/workflows/cd-syft.yml:1-594](), [releases.md:1-32]()

### Version Numbering

PySyft follows semantic versioning:

- **Major version:** Breaking changes
- **Minor version:** New features, backward compatible
- **Patch version:** Bug fixes
- **Beta suffix:** Pre-release versions (e.g., `0.9.6-beta.1`)

The current stable version is tracked in the repository, and beta versions are created during the development cycle.

Sources: [.github/workflows/cd-syft.yml:132-137](), [releases.md:1-32]()

### Protocol Versioning

PySyft maintains protocol versioning to ensure compatibility between client and server components. The protocol version is checked and potentially bumped during the release process.

```bash
tox -e syft.protocol.check
```

Sources: [.github/workflows/cd-syft.yml:150-156](), [.github/workflows/cd-syft.yml:447-452](), [tox.ini:236-250]()

### API Snapshots

PySyft maintains API snapshots to track changes to the public API. This helps ensure backward compatibility and provides documentation for API changes.

```bash
tox -e syft.api.snapshot
```

Sources: [tox.ini:252-268](), [.github/workflows/cd-syft.yml:458-464]()

## Development Tools

### Pre-commit Hooks

PySyft uses pre-commit hooks to automate code quality checks before committing. The configuration is in `.pre-commit-config.yaml` and includes:

- Code formatting with black and isort
- Linting with ruff
- Type checking with mypy
- Other quality checks

Sources: [.pre-commit-config.yaml:1-178]()

### Docker Development

Docker is used extensively in PySyft development for testing and deployment:

- **Backend container:** `openmined/syft-backend`
- **Frontend container:** `openmined/syft-frontend`
- **SeaweedFS container:** `openmined/syft-seaweedfs`
- **Client container:** `openmined/syft-client`

These containers are built and tested as part of the CI/CD pipeline.

Sources: [.github/workflows/cd-syft.yml:167-202](), [packages/grid/frontend/frontend.dockerfile:1-51]()

### Kubernetes Development

PySyft supports Kubernetes deployments through Helm charts. The development workflow includes:

1. Starting a Kubernetes cluster with k3d
2. Building and deploying Helm charts
3. Testing the deployment

Tox environments are provided for these tasks:

```bash
tox -e dev.k8s.start
tox -e dev.k8s.deploy
```

Sources: [tox.ini:957-998](), [packages/grid/scripts/helm_upgrade.sh:1-54](), [.github/workflows/pr-tests-helm-upgrade.yml:1-67]()

## Documentation

The documentation for PySyft is built using Sphinx and deployed to GitHub Pages. To build the documentation locally:

```bash
tox -e syft.docs
```

The documentation is automatically deployed when changes are pushed to the `dev` branch.

Sources: [.github/workflows/cd-docs.yml:1-45](), [tox.ini:200-219]()

---

