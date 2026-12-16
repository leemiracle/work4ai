<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 10 Contributing Guide · fetched 2026-11-19 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_pre_commit.py](.github/scripts/generate_pre_commit.py)
- [.github/scripts/pre-commit-override.yaml](.github/scripts/pre-commit-override.yaml)
- [.github/workflows/actions.yml](.github/workflows/actions.yml)
- [.github/workflows/agent-context.yml](.github/workflows/agent-context.yml)
- [.github/workflows/close-stale-issues.yml](.github/workflows/close-stale-issues.yml)
- [.github/workflows/contributor-open-pr-comment.yml](.github/workflows/contributor-open-pr-comment.yml)
- [.github/workflows/quickstart-test.yml](.github/workflows/quickstart-test.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.stories.tsx](datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.stories.tsx)
- [datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.tsx](datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.tsx)
- [datahub-web-react/src/alchemy-components/components/Checkbox/components.ts](datahub-web-react/src/alchemy-components/components/Checkbox/components.ts)
- [datahub-web-react/src/alchemy-components/components/Checkbox/types.ts](datahub-web-react/src/alchemy-components/components/Checkbox/types.ts)
- [datahub-web-react/src/alchemy-components/components/Checkbox/utils.ts](datahub-web-react/src/alchemy-components/components/Checkbox/utils.ts)
- [datahub-web-react/src/app/domainV2/DomainListColumns.tsx](datahub-web-react/src/app/domainV2/DomainListColumns.tsx)
- [datahub-web-react/src/app/domainV2/ManageDomainsPage.tsx](datahub-web-react/src/app/domainV2/ManageDomainsPage.tsx)
- [datahub-web-react/src/app/domainV2/nestedDomains/DomainsSidebarHeader.tsx](datahub-web-react/src/app/domainV2/nestedDomains/DomainsSidebarHeader.tsx)
- [datahub-web-react/src/app/domainV2/nestedDomains/ManageDomainsSidebar.tsx](datahub-web-react/src/app/domainV2/nestedDomains/ManageDomainsSidebar.tsx)
- [datahub-web-react/src/app/entityV2/shared/sidebarSection/SidebarStructuredProperties.tsx](datahub-web-react/src/app/entityV2/shared/sidebarSection/SidebarStructuredProperties.tsx)
- [datahub-web-react/src/app/entityV2/view/builder/ViewBuilderForm.tsx](datahub-web-react/src/app/entityV2/view/builder/ViewBuilderForm.tsx)
- [datahub-web-react/src/app/entityV2/view/select/ViewSelect.tsx](datahub-web-react/src/app/entityV2/view/select/ViewSelect.tsx)
- [datahub-web-react/src/app/entityV2/view/select/ViewSelectDropdown.tsx](datahub-web-react/src/app/entityV2/view/select/ViewSelectDropdown.tsx)
- [datahub-web-react/src/app/entityV2/view/select/components/CreateViewButton.tsx](datahub-web-react/src/app/entityV2/view/select/components/CreateViewButton.tsx)
- [datahub-web-react/src/app/entityV2/view/select/renderSelectedView.tsx](datahub-web-react/src/app/entityV2/view/select/renderSelectedView.tsx)
- [datahub-web-react/src/app/glossaryV2/GlossarySidebar.tsx](datahub-web-react/src/app/glossaryV2/GlossarySidebar.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/DisplayPreferences.tsx](datahub-web-react/src/app/govern/structuredProperties/DisplayPreferences.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/ViewDisplayPreferences.tsx](datahub-web-react/src/app/govern/structuredProperties/ViewDisplayPreferences.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/__tests__/cacheUtils.test.ts](datahub-web-react/src/app/govern/structuredProperties/__tests__/cacheUtils.test.ts)
- [datahub-web-react/src/app/govern/structuredProperties/cacheUtils.ts](datahub-web-react/src/app/govern/structuredProperties/cacheUtils.ts)
- [datahub-web-react/src/app/searchV2/sidebar/BrowseSidebar.tsx](datahub-web-react/src/app/searchV2/sidebar/BrowseSidebar.tsx)
- [docker/mariadb/docker-compose.mariadb.yml](docker/mariadb/docker-compose.mariadb.yml)
- [docker/mysql/docker-compose.mysql.yml](docker/mysql/docker-compose.mysql.yml)
- [docker/quickstart/quickstart_version_mapping.yaml](docker/quickstart/quickstart_version_mapping.yaml)
- [docker/snippets/ingestion/constraints.txt](docker/snippets/ingestion/constraints.txt)
- [docs-website/static/img/logos/companies/adevinta.png](docs-website/static/img/logos/companies/adevinta.png)
- [docs-website/static/img/logos/companies/udemy.png](docs-website/static/img/logos/companies/udemy.png)
- [docs-website/static/img/logos/companies/wikimedia-foundation.png](docs-website/static/img/logos/companies/wikimedia-foundation.png)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/townhall-history.md](docs/townhall-history.md)
- [docs/townhalls.md](docs/townhalls.md)
- [e2e-test/ui/playwright/build.gradle](e2e-test/ui/playwright/build.gradle)
- [e2e-test/ui/playwright/pages/views/manage-views.page.ts](e2e-test/ui/playwright/pages/views/manage-views.page.ts)
- [e2e-test/ui/playwright/pages/views/view-select.page.ts](e2e-test/ui/playwright/pages/views/view-select.page.ts)
- [metadata-ingestion-modules/airflow-plugin/build.gradle](metadata-ingestion-modules/airflow-plugin/build.gradle)
- [metadata-ingestion-modules/dagster-plugin/build.gradle](metadata-ingestion-modules/dagster-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/build.gradle](metadata-ingestion-modules/gx-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/setup.cfg](metadata-ingestion-modules/gx-plugin/setup.cfg)
- [metadata-ingestion-modules/prefect-plugin/build.gradle](metadata-ingestion-modules/prefect-plugin/build.gradle)
- [metadata-ingestion-modules/prefect-plugin/setup.cfg](metadata-ingestion-modules/prefect-plugin/setup.cfg)
- [metadata-ingestion/build.gradle](metadata-ingestion/build.gradle)
- [metadata-ingestion/cli-ingestion.md](metadata-ingestion/cli-ingestion.md)
- [metadata-ingestion/constraints.txt](metadata-ingestion/constraints.txt)
- [metadata-ingestion/datahub-skills.md](metadata-ingestion/datahub-skills.md)
- [metadata-ingestion/developing.md](metadata-ingestion/developing.md)
- [metadata-ingestion/docs/sources/sac/sac_post.md](metadata-ingestion/docs/sources/sac/sac_post.md)
- [metadata-ingestion/pyproject.toml](metadata-ingestion/pyproject.toml)
- [metadata-ingestion/setup.py](metadata-ingestion/setup.py)
- [metadata-ingestion/sink_overview.md](metadata-ingestion/sink_overview.md)
- [metadata-ingestion/src/datahub/cli/docker_check.py](metadata-ingestion/src/datahub/cli/docker_check.py)
- [metadata-ingestion/src/datahub/cli/docker_cli.py](metadata-ingestion/src/datahub/cli/docker_cli.py)
- [metadata-ingestion/src/datahub/cli/quickstart_versioning.py](metadata-ingestion/src/datahub/cli/quickstart_versioning.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py)
- [metadata-ingestion/src/datahub/utilities/logging_manager.py](metadata-ingestion/src/datahub/utilities/logging_manager.py)
- [metadata-ingestion/tests/integration/sac/test_sac.py](metadata-ingestion/tests/integration/sac/test_sac.py)
- [metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py](metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py)
- [metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py](metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py)
- [metadata-ingestion/uv.lock](metadata-ingestion/uv.lock)
- [settings.gradle](settings.gradle)
- [smoke-test/tests/cypress/cypress/e2e/structured_properties/structured_properties.js](smoke-test/tests/cypress/cypress/e2e/structured_properties/structured_properties.js)

</details>



This page is a practical reference for developers contributing to the DataHub codebase. It covers local environment setup, how to run tests, code style tooling, and the CI/CD pipeline. For information about deploying DataHub in production, see [Deployment](#4). For information about writing new ingestion connectors, see [Developing Custom Connectors](#3.6).

---

## Prerequisites

The following tools are required for full-stack development:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Java JDK | 17 (exact) | All Java/Gradle builds |
| Python | 3.10+ | Metadata ingestion, CLI |
| Docker + Docker Compose | Compose V2 | Local stack, integration tests |
| Node.js | 22.x | Frontend build |
| Yarn | ≥ 1.22 | Frontend package management, docs |

> Gradle will fail with Java versions other than 17. Use `java -version` to confirm before building.

Sources: [docs/quickstart.md:12-23](), [metadata-ingestion/developing.md:10-15]()

---

## Repository Structure

The monorepo contains multiple independently-buildable subsystems managed by Gradle:

```mermaid
graph TD
  root["datahub/ (root)"]
  root --> gms["metadata-service:war\n(GMS Spring Boot WAR)"]
  root --> fe["datahub-web-react\n(React Frontend)"]
  root --> fe_play["datahub-frontend\n(Play reverse proxy)"]
  root --> ing["metadata-ingestion\n(Python CLI + sources)"]
  root --> ing_mods["metadata-ingestion-modules/\n(airflow-plugin, gx-plugin, etc.)"]
  root --> upgrade["datahub-upgrade\n(migration runner)"]
  root --> models["metadata-models\n(PDL schemas)"]
  root --> docker["docker/\n(Compose profiles, Dockerfiles)"]
```

Sources: [settings.gradle:61-140]()

---

## Local Development Setup

### Backend (Java/Gradle)

Run a targeted build to avoid building everything:

```shell
# Build GMS only
./gradlew :metadata-service:war:build

# Build the upgrade service
./gradlew :datahub-upgrade:build
```

The full `./gradlew build` also runs all tests and validations.

Sources: [settings.gradle:64-102]()

### Python Ingestion Environment

The `metadata-ingestion/build.gradle` file defines all Python Gradle tasks. The setup uses `uv` for high-performance dependency management and `pyproject.toml` (synced from `setup.py`) as the source of truth.

**Gradle task dependency chain for Python environment:**

```mermaid
flowchart LR
  A["checkPythonVersion"]
  B["environmentSetup\n(creates venv, installs uv)"]
  C["installPackageOnly\n(uv pip install -e .)"]
  D["installPackage\n(+ extra_pip_requirements)"]
  E["codegen\n(./scripts/codegen.sh)"]
  F["install\n(installPackage + codegen)"]
  G["installDev\n(uv pip install -e .[dev])"]
  H["installAll\n(uv pip install -e .[all])"]

  A --> B
  B --> C
  C --> D
  D --> F
  E --> F
  F --> G
  F --> H
```

To set up a full dev environment for ingestion:

```shell
cd metadata-ingestion
../gradlew :metadata-ingestion:installDev
source venv/bin/activate
datahub version  # prints "DataHub CLI version: unavailable (installed in develop mode)"
```

Sources: [metadata-ingestion/build.gradle:21-106](), [metadata-ingestion/developing.md:17-26]()

#### Plugin-Specific Environments

Each plugin module (Airflow, Dagster, Prefect, GX) has its own independent Gradle subproject under `metadata-ingestion-modules/`:

```shell
# Airflow plugin
cd metadata-ingestion-modules/airflow-plugin
../../gradlew :metadata-ingestion-modules:airflow-plugin:installDev
source venv/bin/activate
```

Sources: [metadata-ingestion/developing.md:28-102](), [settings.gradle:116-119]()

#### Common Setup Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| venv symlink errors | Immutable filesystem | `export DATAHUB_VENV_USE_COPIES=true` |
| `datahub: command not found` | PATH not configured | Use `python3 -m datahub` |
| `Failed building wheel` | Missing `wheel` | `pip install --upgrade pip wheel setuptools` |

Sources: [metadata-ingestion/developing.md:104-155]()

---

## Running Tests

### Java Tests

Standard Gradle test tasks apply to each subproject:

```shell
# Run all Java tests
./gradlew test
```

### Python Tests

The `metadata-ingestion` module uses `pytest`.

```shell
# Run unit tests
./gradlew :metadata-ingestion:testQuick

# Run a specific test file
./gradlew :metadata-ingestion:testSingle -PtestFile=tests/unit/test_mce_builder.py

# Run integration test batches
./gradlew :metadata-ingestion:testIntegrationBatch0
```

Sources: [metadata-ingestion/build.gradle:162-244]()

---

## Code Style and Linting

DataHub uses `pre-commit` to enforce code quality across the monorepo.

### Linting Tools

| Language | Tool | Gradle Task |
|----------|------|-------------|
| **Python** | `ruff`, `mypy` | `:metadata-ingestion:lintFix` |
| **Java** | `Spotless` | `:metadata-service:war:spotlessApply` |
| **Frontend** | `ESLint`, `Prettier` | `:datahub-web-react:lintFix` |

Sources: [.pre-commit-config.yaml:1-163](), [metadata-ingestion/build.gradle:145-158]()

### Pre-commit Configuration

The `.pre-commit-config.yaml` is auto-generated by `.github/scripts/generate_pre_commit.py`. It includes hooks for:
- `spotlessApply` for Java modules [ .pre-commit-config.yaml:44-63 ]()
- `lintFix` for Python modules (ruff/mypy) [ .pre-commit-config.yaml:128-133 ]()
- `mdPrettierWriteChanged` for Markdown [ .pre-commit-config.yaml:7-12 ]()
- `lineageGen` to keep the lineage graph updated [ .github/scripts/pre-commit-override.yaml:10-15 ]()

---

## Dependency Management

### Python (`uv`)

Python dependencies are managed via `setup.py` and `pyproject.toml`.
- `setup.py`: Human-readable source of truth for dependencies [ metadata-ingestion/setup.py:26-91 ]()
- `pyproject.toml`: Generated from `setup.py` for `uv` compatibility [ metadata-ingestion/pyproject.toml:1-9 ]()
- `uv.lock`: Locked dependency versions [ metadata-ingestion/uv.lock:1-62 ]()
- `constraints.txt`: Exported requirements for reproducible builds [ metadata-ingestion/constraints.txt:1-10 ]()

### Java (Gradle)

Java dependencies are managed in `settings.gradle` and individual `build.gradle` files. URL validation is enforced for repository overrides [ settings.gradle:8-38 ]().

---

## Community and Release Process

### Community Channels

- **Slack**: Join the conversation at `https://datahub.com/slack` [ README.md:45-47 ]()
- **Town Hall**: Monthly community meetings. History and notes are maintained in the docs [ docs/townhalls.md:1-30 ]()

### Release Process

DataHub follows a standard release cycle:
1. **Versioning**: Managed in `src/datahub/_version.py` [ metadata-ingestion/setup.py:16-19 ]()
2. **CLI**: Released to PyPI as `acryl-datahub` [ README.md:35-37 ]()
3. **Docker**: Images are published to Docker Hub [ README.md:41-43 ]()
4. **Quickstart**: The `datahub docker quickstart` command manages local deployments and version mapping [ metadata-ingestion/src/datahub/cli/docker_cli.py:51-80 ]()

For details on local setup, see [Local Development Setup](#10.1).
For details on the metadata model, see [Extending the Metadata Model](#10.2).

---

