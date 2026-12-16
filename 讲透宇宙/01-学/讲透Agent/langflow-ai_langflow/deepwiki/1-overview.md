<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/docs/Deployment/deployment-block-custom-components.mdx](docs/docs/Deployment/deployment-block-custom-components.mdx)
- [docs/docs/Deployment/deployment-multi-worker.mdx](docs/docs/Deployment/deployment-multi-worker.mdx)
- [docs/docs/Deployment/security.mdx](docs/docs/Deployment/security.mdx)
- [docs/docs/Develop/api-keys-and-authentication.mdx](docs/docs/Develop/api-keys-and-authentication.mdx)
- [docs/docs/Develop/authentication-overview.mdx](docs/docs/Develop/authentication-overview.mdx)
- [docs/docs/Develop/environment-variables.mdx](docs/docs/Develop/environment-variables.mdx)
- [docs/docs/Get-Started/get-started-installation.mdx](docs/docs/Get-Started/get-started-installation.mdx)
- [docs/docs/Support/release-notes.mdx](docs/docs/Support/release-notes.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [pyproject.toml](pyproject.toml)
- [scripts/ci/bundle_profile_locks/enterprise-hardened.lock.json](scripts/ci/bundle_profile_locks/enterprise-hardened.lock.json)
- [scripts/ci/bundle_profiles.json](scripts/ci/bundle_profiles.json)
- [scripts/migrate/consolidate_bundles.py](scripts/migrate/consolidate_bundles.py)
- [src/backend/base/langflow/locales/en.json](src/backend/base/langflow/locales/en.json)
- [src/backend/base/langflow/utils/security_posture.py](src/backend/base/langflow/utils/security_posture.py)
- [src/backend/base/pyproject.toml](src/backend/base/pyproject.toml)
- [src/backend/tests/unit/background_execution/test_execution_timeout_scope.py](src/backend/tests/unit/background_execution/test_execution_timeout_scope.py)
- [src/backend/tests/unit/test_lfx_bundles_extras.py](src/backend/tests/unit/test_lfx_bundles_extras.py)
- [src/backend/tests/unit/test_litellm_proxy_extra.py](src/backend/tests/unit/test_litellm_proxy_extra.py)
- [src/backend/tests/unit/test_security_cors.py](src/backend/tests/unit/test_security_cors.py)
- [src/backend/tests/unit/test_security_dependency_floors.py](src/backend/tests/unit/test_security_dependency_floors.py)
- [src/backend/tests/unit/utils/test_security_posture.py](src/backend/tests/unit/utils/test_security_posture.py)
- [src/bundles/amazon/pyproject.toml](src/bundles/amazon/pyproject.toml)
- [src/bundles/amazon/src/lfx_amazon/components/amazon/s3_bucket_uploader.py](src/bundles/amazon/src/lfx_amazon/components/amazon/s3_bucket_uploader.py)
- [src/bundles/amazon/src/lfx_amazon/extension.json](src/bundles/amazon/src/lfx_amazon/extension.json)
- [src/bundles/amazon/tests/test_s3_bucket_uploader_strategy.py](src/bundles/amazon/tests/test_s3_bucket_uploader_strategy.py)
- [src/bundles/docling/src/lfx_docling/extension.json](src/bundles/docling/src/lfx_docling/extension.json)
- [src/bundles/google/pyproject.toml](src/bundles/google/pyproject.toml)
- [src/bundles/google/src/lfx_google/extension.json](src/bundles/google/src/lfx_google/extension.json)
- [src/bundles/lfx-bundles/pyproject.toml](src/bundles/lfx-bundles/pyproject.toml)
- [src/frontend/package-lock.json](src/frontend/package-lock.json)
- [src/frontend/package.json](src/frontend/package.json)
- [src/frontend/src/constants/__tests__/auth-token-expiration.test.ts](src/frontend/src/constants/__tests__/auth-token-expiration.test.ts)
- [src/frontend/vite-env-definitions.ts](src/frontend/vite-env-definitions.ts)
- [src/lfx/pyproject.toml](src/lfx/pyproject.toml)
- [src/lfx/src/lfx/services/settings/auth.py](src/lfx/src/lfx/services/settings/auth.py)
- [src/lfx/src/lfx/services/settings/base.py](src/lfx/src/lfx/services/settings/base.py)
- [src/lfx/src/lfx/services/settings/groups/runtime.py](src/lfx/src/lfx/services/settings/groups/runtime.py)
- [src/lfx/src/lfx/services/settings/groups/security.py](src/lfx/src/lfx/services/settings/groups/security.py)
- [src/lfx/src/lfx/services/settings/groups/variables.py](src/lfx/src/lfx/services/settings/groups/variables.py)
- [src/lfx/tests/unit/services/settings/test_allow_components_paths_override.py](src/lfx/tests/unit/services/settings/test_allow_components_paths_override.py)
- [src/lfx/tests/unit/services/settings/test_multi_worker_bypass_setting.py](src/lfx/tests/unit/services/settings/test_multi_worker_bypass_setting.py)
- [src/lfx/tests/unit/services/settings/test_runtime_port.py](src/lfx/tests/unit/services/settings/test_runtime_port.py)
- [src/lfx/tests/unit/services/settings/test_settings_composition.py](src/lfx/tests/unit/services/settings/test_settings_composition.py)
- [src/sdk/pyproject.toml](src/sdk/pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Langflow is an open-source platform for building and deploying AI-powered agents and workflows. It combines visual authoring with programmatic integration options. This page introduces the platform, its deployment choices, and how its main packages fit together; the child pages cover those topics in more detail. [README.md:16-27]()

Sources: [README.md:16-27]()

## What is Langflow

Langflow provides a visual builder, access to component source code for Python customization, an interactive playground, and capabilities for multi-agent orchestration and retrieval. Workflows can be deployed as APIs or MCP servers, and the project describes integrations for observability. [README.md:16-27]()

At a high level, the repository combines a browser-based frontend, a Python application package, a backend foundation package, and the LFX execution and component package. Provider integrations are distributed as `lfx-*` bundles. The frontend is built with React and includes `@xyflow/react` for flow-oriented UI; the backend foundation declares FastAPI and Uvicorn dependencies. [src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()[pyproject.toml:32-48]()

| Area | Role at a glance | Codebase pointers |
|---|---|---|
| Frontend | Visual application and flow-authoring UI | `src/frontend/package.json` |
| Backend foundation | Python application dependencies, including FastAPI and Uvicorn | `src/backend/base/pyproject.toml` |
| LFX | Executor package, with CLI entry points | `src/lfx/pyproject.toml` |
| Provider extensions | Optional or curated provider-specific packages | `pyproject.toml` |

Langflow is version `1.13.0` in the supplied project metadata. The Python packages declare support for Python `>=3.10,<3.15`. [pyproject.toml:1-5]()[src/backend/base/pyproject.toml:1-5]()[src/lfx/pyproject.toml:1-9]()

Sources: [README.md:16-27]()[src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:1-34]()[src/lfx/pyproject.toml:1-9]()[pyproject.toml:1-5]()[pyproject.toml:32-48]()

## System Architecture Overview

At a high level, people author and test workflows through the visual application, while the Python packages provide the application and execution foundations. The frontend dependency manifest identifies React and `@xyflow/react`; the backend foundation declares FastAPI and Uvicorn; and LFX describes itself as an executor package for executing and serving flows. [src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()

**Diagram: Langflow package roles**

```mermaid
graph LR
    Browser["Visual authoring"]
    Frontend["src/frontend/package.json"]
    Backend["src/backend/base/pyproject.toml"]
    LFX["src/lfx/pyproject.toml"]
    Bundles["lfx-* provider bundles"]
    Browser --> Frontend
    Frontend --> Backend
    Backend --> LFX
    LFX --> Bundles
```

The package relationships shown here are a high-level orientation, not a complete runtime call graph. For details on how the frontend, backend, component system, and infrastructure interact, see [System Architecture](#1.1). [pyproject.toml:19-48]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()

Sources: [src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()[pyproject.toml:19-48]()

## Three-Tier Package Structure

The repository is configured as a `uv` workspace. Its members include the root `langflow` project, `langflow-base`, `lfx`, the SDK, Stepflow integration, and provider bundle projects. The root project declares `langflow-base` as a dependency; `langflow-base` declares `lfx[sqlite]` as a dependency. [pyproject.toml:19-20]()[pyproject.toml:100-104]()[pyproject.toml:138-175]()[src/backend/base/pyproject.toml:19-21]()

**Diagram: Workspace packages and dependency direction**

```mermaid
graph LR
    Langflow["langflow"]
    Base["langflow-base"]
    LFX["lfx"]
    SDK["langflow-sdk"]
    Stepflow["langflow-stepflow"]
    Bundles["src/bundles/*"]
    Langflow --> Base
    Base --> LFX
    Langflow -. "workspace member" .-> SDK
    Langflow -. "workspace member" .-> Stepflow
    LFX -. "extension ecosystem" .-> Bundles
```

The workspace also includes provider-specific bundles, while the root project declares a curated set of `lfx-*` dependencies and keeps the `lfx-bundles` metapackage opt-in. The SDK and Stepflow packages are workspace members; the available metadata does not establish their complete dependency or runtime relationships here. For package-level details, see [Package Structure](#1.3). [pyproject.toml:22-48]()[pyproject.toml:100-134]()[pyproject.toml:138-175]()[pyproject.toml:184-198]()

Sources: [pyproject.toml:19-48]()[pyproject.toml:100-175]()[pyproject.toml:184-198]()[src/backend/base/pyproject.toml:19-21]()

## Installation and Getting Started

The repository describes four ways to get started: Langflow Desktop for Windows and macOS, the Python package, Docker, and running from source. The README gives `uv pip install langflow -U` as a Python-package installation command, documents Docker as a container option, and points contributors to the repository’s `make run_cli` command. [README.md:29-32]()[README.md:38-50]()[README.md:65-83]()

Official Python packages and Docker images require authentication by default according to the README; set `LANGFLOW_SUPERUSER_PASSWORD` before starting them. For exact setup instructions and initial configuration, see [Installation and Getting Started](#1.2). [README.md:54-63]()[README.md:74-83]()

Sources: [README.md:29-32]()[README.md:38-50]()[README.md:54-63]()[README.md:65-83]()

## Key Capabilities

Langflow’s documented capabilities include visual workflow authoring, Python customization of components, interactive testing in a playground, multi-agent orchestration, and retrieval. Workflows can be deployed as APIs or MCP servers, and the README lists observability integrations such as LangSmith and LangFuse. [README.md:18-27]()

Provider support is organized across `lfx-*` packages: the root project declares a curated set of provider dependencies, while an optional `bundles` extra provides additional bundle packages. This gives the project a package-level way to separate core application dependencies from extended provider coverage. [pyproject.toml:19-48]()[pyproject.toml:184-198]()

Sources: [README.md:18-27]()[pyproject.toml:19-48]()[pyproject.toml:184-198]()

## Bridging Natural Language Space to Code Entity Space

The user-facing concepts—authoring a flow, customizing a component, and testing an agent—map to concrete project areas: the frontend package, the backend foundation package, the LFX executor package, and provider bundles. The repository metadata supports this orientation at a package level; it does not specify the full internal flow from user input to execution. [README.md:16-25]()[src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()[pyproject.toml:32-48]()

**Diagram: From workflow authoring to package entities**

```mermaid
graph LR
    Intent["Build an AI workflow"]
    VisualBuilder["Visual builder interface"]
    Frontend["src/frontend/package.json"]
    Application["langflow"]
    Backend["src/backend/base/pyproject.toml"]
    Executor["lfx"]
    LFX["src/lfx/pyproject.toml"]
    Intent --> VisualBuilder
    VisualBuilder --> Frontend
    Frontend --> Application
    Application --> Backend
    Backend --> Executor
    Executor --> LFX
```

Sources: [README.md:16-25]()[src/frontend/package.json:65-103]()[src/backend/base/pyproject.toml:19-34]()[src/lfx/pyproject.toml:1-4]()[pyproject.toml:19-20]()

Provider integrations are likewise reflected in package names: the root project declares dependencies such as `lfx-openai`, `lfx-ibm`, and `lfx-google`, and the workspace lists corresponding bundle directories. The bundle manifest describes `lfx-bundles` as a provider-bundle metapackage. [pyproject.toml:32-48]()[pyproject.toml:105-134]()[pyproject.toml:138-175]()[src/bundles/lfx-bundles/pyproject.toml:1-21]()

**Diagram: Provider capability names mapped to bundle entities**

```mermaid
graph LR
    ModelProviders["Connect model providers"]
    OpenAI["lfx-openai"]
    IBM["lfx-ibm"]
    Google["lfx-google"]
    OpenAIBundle["src/bundles/openai"]
    IBMBundle["src/bundles/ibm"]
    GoogleBundle["src/bundles/google"]
    ModelProviders --> OpenAI
    ModelProviders --> IBM
    ModelProviders --> Google
    OpenAI --> OpenAIBundle
    IBM --> IBMBundle
    Google --> GoogleBundle
```

Sources: [pyproject.toml:32-48]()[pyproject.toml:105-134]()[pyproject.toml:138-175]()

## Next Steps

- [System Architecture](#1.1): How the frontend, backend, component system, and infrastructure fit together.
- [Installation and Getting Started](#1.2): Installation options and initial setup.
- [Package Structure](#1.3): Workspace packages and their dependencies.

Sources: [pyproject.toml:138-175]()[README.md:29-83]()

---

