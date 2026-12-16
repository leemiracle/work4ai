<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/readme-deployment.png](assets/readme-deployment.png)
- [assets/readme-experiment.png](assets/readme-experiment.png)
- [assets/readme-gateway.png](assets/readme-gateway.png)
- [assets/readme-integrations.png](assets/readme-integrations.png)
- [assets/readme-llm-eval.png](assets/readme-llm-eval.png)
- [assets/readme-logged-model.png](assets/readme-logged-model.png)
- [assets/readme-model-registry.png](assets/readme-model-registry.png)
- [assets/readme-prompt.png](assets/readme-prompt.png)
- [assets/readme-providers.png](assets/readme-providers.png)
- [assets/readme-tracing.png](assets/readme-tracing.png)
- [dev/pyproject.py](dev/pyproject.py)
- [dev/requirements.txt](dev/requirements.txt)
- [dev/update_ml_package_versions.py](dev/update_ml_package_versions.py)
- [dev/update_requirements.py](dev/update_requirements.py)
- [docs/api_reference/source/conf.py](docs/api_reference/source/conf.py)
- [docs/api_reference/source/testcode_block.py](docs/api_reference/source/testcode_block.py)
- [docs/docs/genai/tracing/quickstart/index.mdx](docs/docs/genai/tracing/quickstart/index.mdx)
- [docs/static/images/deployment/mlflow-deployment-overview.png](docs/static/images/deployment/mlflow-deployment-overview.png)
- [libs/skinny/README_SKINNY.md](libs/skinny/README_SKINNY.md)
- [libs/skinny/pyproject.toml](libs/skinny/pyproject.toml)
- [libs/tracing/pyproject.toml](libs/tracing/pyproject.toml)
- [mlflow/R/mlflow/DESCRIPTION](mlflow/R/mlflow/DESCRIPTION)
- [mlflow/__init__.py](mlflow/__init__.py)
- [mlflow/java/client/pom.xml](mlflow/java/client/pom.xml)
- [mlflow/java/pom.xml](mlflow/java/pom.xml)
- [mlflow/java/spark_2.12/pom.xml](mlflow/java/spark_2.12/pom.xml)
- [mlflow/java/spark_2.13/pom.xml](mlflow/java/spark_2.13/pom.xml)
- [mlflow/ml-package-versions.yml](mlflow/ml-package-versions.yml)
- [mlflow/ml_package_versions.py](mlflow/ml_package_versions.py)
- [mlflow/server/js/src/common/constants.tsx](mlflow/server/js/src/common/constants.tsx)
- [mlflow/tracking/fluent.py](mlflow/tracking/fluent.py)
- [mlflow/version.py](mlflow/version.py)
- [pyproject.release.toml](pyproject.release.toml)
- [pyproject.toml](pyproject.toml)
- [requirements/constraints.txt](requirements/constraints.txt)
- [requirements/core-requirements.yaml](requirements/core-requirements.yaml)
- [requirements/doc-requirements.txt](requirements/doc-requirements.txt)
- [requirements/extra-ml-requirements.txt](requirements/extra-ml-requirements.txt)
- [requirements/gateway-requirements.yaml](requirements/gateway-requirements.yaml)
- [requirements/lint-requirements.txt](requirements/lint-requirements.txt)
- [requirements/skinny-requirements.yaml](requirements/skinny-requirements.yaml)
- [requirements/tracing-requirements.yaml](requirements/tracing-requirements.yaml)
- [tests/autologging/test_autologging_utils.py](tests/autologging/test_autologging_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/tracking/fluent/test_fluent.py](tests/tracking/fluent/test_fluent.py)
- [tests/tracking/fluent/test_fluent_autolog.py](tests/tracking/fluent/test_fluent_autolog.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level introduction to MLflow's architecture, core capabilities, and codebase organization. It describes the platform's purpose as a comprehensive ML lifecycle management system and maps high-level concepts to relevant code entities (classes, modules, files) to aid developers in navigating the repository efficiently.

For detailed information about specific subsystems, see the child pages:
- **System Architecture**: Overview of design and subsystem interactions. See [System Architecture](#1.1).
- **Package Distributions**: Explanation of the `mlflow`, `mlflow-skinny`, and `mlflow-tracing` package variants and their dependency differences. See [Package Distributions](#1.2).
- **Examples and Sample Code**: Guide to the `examples/` directory and test validation. See [Examples and Sample Code](#1.3).

Sources: [README.md:8-15]()

---

## What is MLflow?

MLflow is an open-source platform designed to manage the entire machine learning lifecycle, supporting both classical ML and generative AI/LLM applications. It provides core capabilities that enable teams to build, deploy, monitor, and improve ML models and AI agents efficiently.

### Core Capabilities

- **Tracking**: APIs to log and query experiments, runs, parameters, metrics, and artifacts using either a fluent interface or the lower-level `MlflowClient`. The tracking API enables experiment and run lifecycle management.  
  *(Code entry point: `mlflow/__init__.py`)* [mlflow/__init__.py:1-28]()

- **Models**: Supports saving, packaging, and deploying models from a wide variety of ML libraries through a unified `pyfunc` interface that allows serving models in diverse production environments.  
  *(Relevant code in `mlflow/models/` and flavor implementations)* [mlflow/__init__.py:94-94]()

- **Model Registry**: Provides centralized versioning, lifecycle management, and aliasing of models, enabling controlled promotion and deployment workflows.  
  *(Model registry implemented in `mlflow/server` and client APIs)* [mlflow/tracking/fluent.py:25-35]()

- **Prompt Registry**: Specialized registry for AI prompt templates and their versions, supporting prompt versioning and lineage in generative AI workflows.  
  *(Prompt registry concepts introduced in GenAI extensions)* [README.md:13-13]()

- **Tracing**: Observability framework capturing detailed execution traces for LLMs and agent-based applications. Built on OpenTelemetry, it supports cross-language tracing and deep behavioral insights.  
  *(Tracing related code under `mlflow/tracing` and OpenTelemetry integrations)* [mlflow/__init__.py:56-56]()

- **Evaluation**: Framework for systematic model performance evaluation, including over 50 built-in metrics and advanced GenAI-specific judges to measure quality, correctness, and safety.  
  *(Core evaluators and metric definitions under `mlflow/genai/evaluate`)* [README.md:12-12]()

- **AI Gateway/GenAI Integration**: Unified API and governance layer for LLM providers and AI models to manage access, control costs, and enforce policies in production AI systems.  
  *(Gateway components under `mlflow/gateway` and GenAI modules)* [README.md:13-13]()

MLflow is primarily implemented in Python but also includes Java and R clients for broader ecosystem integration.

Sources: [README.md:6-15](), [mlflow/__init__.py:1-28](), [mlflow/__init__.py:94-94](), [mlflow/tracking/fluent.py:25-35]()

---

## Package Architecture

MLflow is distributed as three related Python packages, which share core infrastructure but cater to different user needs:

```mermaid
graph TB
    subgraph PackageDistribution ["PackageDistribution"]
        FULL["FULL: mlflow"]
        SKINNY["SKINNY: mlflow-skinny"]
        TRACING["TRACING: mlflow-tracing"]
    end
    
    subgraph CoreDependencies ["CoreDependencies"]
        TRACKING["TRACKING: mlflow/tracking"]
        VERSION_FLAGS["VERSION_FLAGS: mlflow/version.py"]
        OTEL["OTEL: opentelemetry-api"]
    end
    
    subgraph OptionalComponents ["OptionalComponents"]
        FLAVORS["FLAVORS: mlflow/sklearn, mlflow/pytorch, etc."]
        GENAI["GENAI: mlflow/genai"]
        HEAVY["HEAVY LIBS: numpy, scipy, pandas"]
    end
    
    FULL --> TRACKING
    FULL --> VERSION_FLAGS
    FULL --> FLAVORS
    FULL --> GENAI
    FULL --> HEAVY
    
    SKINNY --> TRACKING
    SKINNY --> VERSION_FLAGS
    SKINNY --> OTEL
    
    TRACING --> OTEL
    TRACING --> VERSION_FLAGS
```
Sources: [mlflow/version.py:29](), [libs/skinny/README_SKINNY.md:3-79](), [requirements/core-requirements.yaml:1-87](), [requirements/skinny-requirements.yaml:1-118](), [requirements/tracing-requirements.yaml:1-10]()

| Package | Purpose | Key Characteristics |
|---|---|---|
| `mlflow` | Full-featured MLflow platform | Includes all flavors, server, UI, SQL storage backend, and heavy dependencies. |
| `mlflow-skinny` | Lightweight core tracking only | Omits server, UI, SQL storage, and large data science dependencies for minimal installs. |
| `mlflow-tracing` | Tracing SDK for observability | Focuses on LLM tracing and OpenTelemetry SDK components. |

Feature flags such as `IS_TRACING_SDK_ONLY` [mlflow/version.py:29](), `IS_MLFLOW_SKINNY`, and `IS_FULL_MLFLOW` [mlflow/version.py:29]() control runtime behavior and package composition.

For more details on packages and dependency management, see [Package Distributions](#1.2).

Sources: [mlflow/version.py:29](), [libs/skinny/README_SKINNY.md:3-79](), [requirements/core-requirements.yaml:1-87](), [requirements/skinny-requirements.yaml:1-118](), [requirements/tracing-requirements.yaml:1-10]()

---

## System Architecture Overview

MLflow's architecture is modular and layered, allowing flexible usage through clients, servers, and SDKs.

### Client and Fluent API Interaction

```mermaid
graph TB
    subgraph ClientLayer ["ClientLayer"]
        FluentAPI["Fluent API (mlflow/tracking/fluent.py)"]
        MlflowClient["MlflowClient (mlflow/tracking/client.py)"]
        CLI["CLI Entry Point (mlflow/cli.py:cli)"]
    end

    subgraph ServiceLayer ["ServiceLayer"]
        TrackingServiceClient["TrackingServiceClient (mlflow/tracking/_tracking_service/client.py)"]
        ModelRegistryClient["ModelRegistryClient (mlflow/tracking/_model_registry/client.py)"]
    end

    subgraph Utilities ["Utilities"]
        EnvVars["Environment Variables Manager (mlflow/environment_variables.py)"]
        TracingProvider["TracingProvider (mlflow/tracing/provider.py)"]
    end
    
    FluentAPI --> MlflowClient
    MlflowClient --> TrackingServiceClient
    MlflowClient --> ModelRegistryClient
    FluentAPI --> TracingProvider
    CLI --> MlflowClient
```
Sources: [mlflow/tracking/fluent.py:1-201](), [mlflow/environment_variables.py:1-100]()

- The **Fluent API** provides a developer-friendly way to start runs and log artifacts, parameters, and metrics with minimal ceremony. It manages an active run context and offers convenience methods for run lifecycle and metadata management. Implemented in `mlflow/tracking/fluent.py`.  
  [mlflow/tracking/fluent.py:1-201]()

- The **`MlflowClient`** exposes the underlying programmatic interface for managing experiments, runs, and registered models via service clients. Location: `mlflow/tracking/client.py`.

- Communication with backend services is abstracted via the `TrackingServiceClient` and `ModelRegistryClient` components.

- Environment variables and runtime configuration flags (`mlflow/environment_variables.py`) govern the behavior of MLflow features and facilitate flexible deployment.

- The CLI entry point (`mlflow.cli:cli`) uses the client API internally for command execution.

This layered architecture supports extensibility, multi-language clients, and integrations with external serving and storage backends.

For a detailed system-wide description, see [System Architecture](#1.1).

Sources: [mlflow/tracking/fluent.py:1-201](), [mlflow/environment_variables.py:1-100]()

---

## ML Framework Integrations

MLflow integrates with a wide array of ML and AI frameworks using a unified **flavor system**. This system manages model saving and loading, autologging, and compatibility checks across framework versions.

```mermaid
graph LR
    subgraph ConfigurationSpace ["ConfigurationSpace"]
        VersionsYAML["Configuration: mlflow/ml-package-versions.yml"]
        AutoPy["Version metadata: mlflow/ml_package_versions.py"]
    end
    
    subgraph CodeEntitySpace ["CodeEntitySpace"]
        Sklearn["sklearn flavor (mlflow/sklearn)"]
        PyTorch["pytorch flavor (mlflow/pytorch)"]
        LangChain["langchain flavor (mlflow/langchain)"]
        OpenAI["openai flavor (mlflow/openai)"]
    end
    
    VersionsYAML --> AutoPy
    AutoPy --> Sklearn
    AutoPy --> PyTorch
    AutoPy --> LangChain
    AutoPy --> OpenAI
```
Sources: [mlflow/ml-package-versions.yml:1-222](), [mlflow/ml_package_versions.py:1-262]()

- Framework version compatibility and installation metadata are specified declaratively in `mlflow/ml-package-versions.yml`.  
  [mlflow/ml-package-versions.yml:1-222]()

- This configuration is compiled into a Python dictionary in `mlflow/ml_package_versions.py` for runtime checks and to manage autologging and model version constraints.  
  [mlflow/ml_package_versions.py:1-262]()

- Each framework flavor implements methods for model saving, loading, and autologging hooks to automatically capture relevant training information.

- Autologging facilities allow instrumenting training runs with minimal manual code, improving metadata completeness and reproducibility.

See [ML Framework Integration](#3) for detailed integration descriptions and version management.

Sources: [mlflow/ml-package-versions.yml:1-222](), [mlflow/ml_package_versions.py:1-262](), [requirements/extra-ml-requirements.txt:1-102]()

---

## Child Pages

For additional details, refer to the following pages:
- [System Architecture](#1.1) — Describe the overall system architecture, showing how tracking, model management, evaluation, and tracing subsystems interact. Cover package variants and key design patterns.
- [Package Distributions](#1.2) — Explain the three MLflow package variants (`mlflow`, `mlflow-skinny`, `mlflow-tracing`), their purposes, dependency differences, and version flags.
- [Examples and Sample Code](#1.3) — Guide to the `examples/` directory: flavor examples, gateway configs, LLM/RAG demos, docker and virtualenv projects, and how tests validate them.

Sources: [mlflow/version.py:29]()

---

