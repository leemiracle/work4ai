<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 9 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/buildkite-shared/buildkite_shared/context.py](.buildkite/buildkite-shared/buildkite_shared/context.py)
- [.buildkite/buildkite-shared/buildkite_shared/packages.py](.buildkite/buildkite-shared/buildkite_shared/packages.py)
- [.buildkite/buildkite-shared/buildkite_shared/step_builders/command_step_builder.py](.buildkite/buildkite-shared/buildkite_shared/step_builders/command_step_builder.py)
- [.buildkite/buildkite-shared/buildkite_shared/test_utils.py](.buildkite/buildkite-shared/buildkite_shared/test_utils.py)
- [.buildkite/buildkite-shared/buildkite_shared/tox.py](.buildkite/buildkite-shared/buildkite_shared/tox.py)
- [.buildkite/buildkite-shared/buildkite_shared/transform.py](.buildkite/buildkite-shared/buildkite_shared/transform.py)
- [.buildkite/buildkite-shared/buildkite_shared/utils.py](.buildkite/buildkite-shared/buildkite_shared/utils.py)
- [.buildkite/buildkite-shared/buildkite_shared_tests/test_utils.py](.buildkite/buildkite-shared/buildkite_shared_tests/test_utils.py)
- [.buildkite/buildkite-shared/uv.lock](.buildkite/buildkite-shared/uv.lock)
- [.buildkite/dagster-buildkite/dagster_buildkite/cli.py](.buildkite/dagster-buildkite/dagster_buildkite/cli.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/pipelines/dagster_oss_main.py](.buildkite/dagster-buildkite/dagster_buildkite/pipelines/dagster_oss_main.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/pipelines/prerelease_package.py](.buildkite/dagster-buildkite/dagster_buildkite/pipelines/prerelease_package.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster_ui.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster_ui.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/docs.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/docs.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/helm.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/helm.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/integration.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/integration.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/test_project.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/test_project.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/steps/tox.py](.buildkite/dagster-buildkite/dagster_buildkite/steps/tox.py)
- [.buildkite/dagster-buildkite/dagster_buildkite/utils.py](.buildkite/dagster-buildkite/dagster_buildkite/utils.py)
- [.buildkite/dagster-buildkite/dagster_buildkite_tests/helpers.py](.buildkite/dagster-buildkite/dagster_buildkite_tests/helpers.py)
- [.buildkite/dagster-buildkite/dagster_buildkite_tests/test_pipelines/test_dagster.py](.buildkite/dagster-buildkite/dagster_buildkite_tests/test_pipelines/test_dagster.py)
- [.buildkite/dagster-buildkite/dagster_buildkite_tests/test_pipelines/test_prerelease_package.py](.buildkite/dagster-buildkite/dagster_buildkite_tests/test_pipelines/test_prerelease_package.py)
- [.buildkite/dagster-buildkite/uv.lock](.buildkite/dagster-buildkite/uv.lock)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [examples/pyproject.toml](examples/pyproject.toml)
- [examples/with_wandb/pyproject.toml](examples/with_wandb/pyproject.toml)
- [examples/with_wandb/uv.lock](examples/with_wandb/uv.lock)
- [justfile](justfile)
- [pyproject.toml](pyproject.toml)
- [python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_op.py](python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_op.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_composition.py](python_modules/dagster/dagster_tests/definitions_tests/test_composition.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_schedule_invocation.py](python_modules/dagster/dagster_tests/definitions_tests/test_schedule_invocation.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/commands/config.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/commands/config.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/config/jinja_template_loader.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/config/jinja_template_loader.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/entrypoint.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/entrypoint.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/types.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/types.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/utils.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli/utils.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli_tests/config/test_config_loader.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli_tests/config/test_config_loader.py)
- [python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli_tests/test_gql.py](python_modules/libraries/dagster-cloud-cli/dagster_cloud_cli_tests/test_gql.py)
- [scripts/run-ty.py](scripts/run-ty.py)
- [ty/master/pyproject.toml](ty/master/pyproject.toml)

</details>



Development Infrastructure encompasses the tools, processes, and systems used to develop, test, and release Dagster itself. This infrastructure ensures code quality, automates testing across multiple Python versions and environments, and manages the release process for Dagster's core packages and integration libraries.

The development infrastructure consists of four main areas:

1.  **Build and Package Management** (see page [9.1]()) - Monorepo structure, Python packaging, and dependency management using `uv` and `just`.
2.  **CI/CD Pipeline** (see page [9.2]()) - Buildkite-based continuous integration, test orchestration, and release workflows.
3.  **Type Checking and Linting** (see page [9.3]()) - `ty` (Pyright wrapper) configuration, Ruff linting, and code quality enforcement.
4.  **Code Synchronization** (see page [9.4]()) - Workflow for syncing code between internal and OSS repositories.

## System Architecture Overview

The following diagram illustrates how local development tools, the CI pipeline, and the build system interact to move code from a developer's machine to a release.

**Development Infrastructure High-Level Architecture**

```mermaid
graph TB
    subgraph "Developer Workflow"
        DevLocal["Local Development"]
        DevLocal --> JustCommands["just ty<br/>just check_ruff<br/>just check_prettier"]
        DevLocal --> GitCommit["git commit & push"]
    end
    
    subgraph "CI/CD Pipeline (9.2)"
        GitCommit --> Buildkite["Buildkite Trigger"]
        Buildkite --> PipelineGen["dagster-buildkite CLI"]
        PipelineGen --> QualityChecks["Repo-wide Checks<br/>ruff, ty, prettier"]
        PipelineGen --> PackageTests["PackageSpec + tox"]
        PipelineGen --> IntegrationTests["Integration Suites<br/>K8s, Backcompat, Daemon"]
    end
    
    subgraph "Build & Release (9.1 & 9.2)"
        QualityChecks --> ReleaseCheck{{"All Checks Pass?"}}
        PackageTests --> ReleaseCheck
        IntegrationTests --> ReleaseCheck
        ReleaseCheck -->|"Yes"| ReleasePipeline["prerelease_package.py"]
        ReleasePipeline --> PyPI["build_and_publish.sh"]
    end
    
    subgraph "Infrastructure Tools"
        Justfile["justfile"]
        TyEnv["ty/master/pyproject.toml"]
        ToxConfig["tox.ini (per package)"]
        Justfile -.-> JustCommands
        TyEnv -.-> QualityChecks
        ToxConfig -.-> PackageTests
    end
```

Sources: [.buildkite/dagster-buildkite/dagster_buildkite/pipelines/dagster_oss_main.py:11-25](), [Makefile:15-44](), [.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster.py:33-40](), [justfile:1-10]()

## Build and Package Management

Dagster is developed as a monorepo containing hundreds of Python and JavaScript packages. The build system manages these dependencies using `uv` for Python and `yarn` workspaces for JavaScript.

### Monorepo Structure
The repository is divided into several logical areas:
*   **Core Packages**: Located in `python_modules/dagster`, `python_modules/dagster-graphql`, and `python_modules/dagster-webserver`. [[.buildkite/dagster-buildkite/dagster_buildkite/steps/dagster.py:43-51]()]
*   **Integration Libraries**: Located in `python_modules/libraries/` (e.g., `dagster-aws`, `dagster-dbt`). [[.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py:66-72]()]
*   **Examples**: Located in `examples/` and `examples/experimental/`. [[.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py:41-51]()]

For details on how the monorepo is structured and how dependencies are managed, see [Build and Package Management](#9.1).

## CI/CD Pipeline

Dagster uses Buildkite for continuous integration. The pipeline is dynamic; it inspects the git diff via `BuildkiteContext` to determine which packages have changed and generates a tailored execution graph. [[.buildkite/buildkite-shared/buildkite_shared/context.py:39-87]()]

### Package Testing with PackageSpec
The core unit of testing is the `PackageSpec` class, which defines how a specific directory should be tested using `tox`. [[.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py:44-55]()]

**CI/CD Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entities"
        ToxIni["tox.ini"]
        PyProject["pyproject.toml"]
    end

    subgraph "Infrastructure Logic"
        PackageSpec["PackageSpec Class"]
        BuildTox["build_tox_step()"]
        BuildkiteCtx["BuildkiteContext"]
    end

    subgraph "CI Execution"
        ToxEnv["tox -e py310-pytest"]
        BKStep["CommandStepBuilder"]
    end

    ToxIni --> PackageSpec
    PackageSpec --> BuildTox
    BuildkiteCtx --> PackageSpec
    BuildTox --> BKStep
    BKStep --> ToxEnv
```

Sources: [.buildkite/dagster-buildkite/dagster_buildkite/steps/tox.py:26-46](), [.buildkite/buildkite-shared/buildkite_shared/context.py:179-196](), [.buildkite/dagster-buildkite/dagster_buildkite/steps/packages.py:80-89]()

The pipeline also includes complex integration suites, such as the `backcompat-test-suite` which tests interoperability between different versions of the Dagster webserver and user code. [[.buildkite/dagster-buildkite/dagster_buildkite/steps/integration.py:60-73]()]

For details on the CI/CD architecture and test orchestration, see [CI/CD Pipeline](#9.2).

## Type Checking and Linting

Code quality is enforced through rigorous static analysis. Dagster uses `ty` (a wrapper around Pyright) for type checking and `ruff` for linting and formatting.

### Ty (Type Checking)
Dagster maintains multiple `ty` environments to manage the scale of the monorepo. Each environment is a directory containing a `pyproject.toml` and `uv.lock`. [[scripts/run-ty.py:21-32]()]. The primary environment is `ty/master`. [[scripts/run-ty.py:202-206]()]

### Ruff and Prettier
*   **Ruff**: Used for high-performance Python linting and formatting, extending a base configuration in `config/ruff.toml`. [[pyproject.toml:58-59]()]
*   **Prettier**: Used for repo-wide formatting of YAML, Markdown, and Helm templates. [[Makefile:44-50]()]

For details on the linting and type-checking configurations, see [Type Checking and Linting](#9.3).

## Code Synchronization

Dagster utilizes a synchronization workflow to manage code between internal development environments and the public Open Source Software (OSS) repository. This process ensures that internal improvements and public contributions are reconciled correctly.

For details on the synchronization workflow and `copy.bara.sky` configurations, see [Code Synchronization](#9.4).

## Developer Interface

While `just` is the primary tool in CI, a `Makefile` provides a familiar local interface.

| Command | Description |
| :--- | :--- |
| `make dev_install` | Performs a development install of Python modules and builds the UI. [[Makefile:85]()] |
| `make ty` | Runs the `ty` type-checker via `just`. [[Makefile:18-19]()] |
| `make ruff` | Runs `ruff check --fix` and `ruff format`. [[Makefile:30-33]()] |
| `make rebuild_ui` | Triggers a UI rebuild via `just`. [[Makefile:77-78]()] |
| `make graphql_codegen` | Generates GraphQL types for both JS and Python. [[Makefile:67-70]()] |

Sources: [Makefile:1-100](), [scripts/run-ty.py:1-32]()

---

