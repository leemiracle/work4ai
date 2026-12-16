<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 8 Arena Platform (agilerl-arena) · fetched 2026-11-13 -->

# Arena Platform (agilerl-arena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/auth.py](agilerl-arena/agilerl/arena/auth.py)
- [agilerl-arena/agilerl/arena/cli.py](agilerl-arena/agilerl/arena/cli.py)
- [agilerl-arena/agilerl/arena/client.py](agilerl-arena/agilerl/arena/client.py)
- [agilerl-arena/agilerl/arena/config.py](agilerl-arena/agilerl/arena/config.py)
- [agilerl-arena/agilerl/arena/output.py](agilerl-arena/agilerl/arena/output.py)
- [agilerl-arena/pyproject.toml](agilerl-arena/pyproject.toml)
- [agilerl-arena/tests/test_cli.py](agilerl-arena/tests/test_cli.py)
- [agilerl-arena/tests/test_client.py](agilerl-arena/tests/test_client.py)
- [agilerl-arena/tests/test_datasets.py](agilerl-arena/tests/test_datasets.py)
- [agilerl-arena/tests/test_output.py](agilerl-arena/tests/test_output.py)
- [docs/arena/index.rst](docs/arena/index.rst)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The Arena Platform provides a robust RLOps solution, streamlining the reinforcement learning development process through managed cluster training and evolutionary hyperparameter optimization. It offers cloud infrastructure specifically designed for RL workloads, allowing researchers and engineers to concentrate on algorithms and environments rather than infrastructure management.

The `agilerl-arena` package serves as the client-side interface to this platform, offering both a Command Line Interface (CLI) and a Python SDK. This allows users to interact with Arena directly from their development environments, enabling tasks such as validating custom environments, submitting training experiments, monitoring progress, and deploying trained agents for inference.

The `agilerl-arena` package is a core dependency of the main `agilerl` library [pyproject.toml:12](). It can also be installed standalone for users who only need the client functionalities [docs/arena/index.rst:29-31]().

## Arena CLI and Client

The Arena CLI, accessible via the `arena` command, and the Python SDK, provided by the `ArenaClient` class, are the primary interfaces for interacting with the Arena Platform. These tools handle authentication, environment management, training job submission, and inference deployment.

The `ArenaClient` [agilerl-arena/agilerl/arena/client.py:132-135]() manages communication with the Arena backend, including authentication, request handling, and error management. It supports various authentication methods, including API keys, organization keys with external user IDs, and interactive OAuth device login [agilerl-arena/agilerl/arena/client.py:137-151](). The `arena` CLI leverages this client to expose platform functionalities through command-line commands like `arena login`, `arena env validate`, and `arena experiment submit` [agilerl-arena/agilerl/arena/cli.py:131-154]().

For details on CLI commands, SDK usage, authentication flows, and streaming output, see [Arena CLI and Client](#8.1).

### Arena Client Architecture

```mermaid
graph TD
    User["User (CLI/SDK)"] --> ArenaCLI["agilerl.arena.cli:main()"]
    User --> ArenaClientSDK["agilerl.arena.client:ArenaClient()"]

    ArenaCLI -- "Parses CLI args" --> CommandConfig["agilerl.arena.config:CommandConfig"]
    ArenaClientSDK -- "Initializes with args" --> CommandConfig

    CommandConfig -- "Builds client" --> BuildClient["agilerl.arena.config:build_client()"]
    BuildClient --> ArenaClient["agilerl.arena.client:ArenaClient"]

    ArenaClient -- "Handles Auth" --> ArenaOAuth2["agilerl.arena.auth:ArenaOAuth2"]
    ArenaClient -- "Makes HTTP requests" --> HTTPX["httpx"]

    ArenaClient -- "Processes streams" --> NDJsonStream["agilerl.arena.stream:NDJsonStream"]
    ArenaClient -- "Renders output" --> StreamRichRenderer["agilerl.arena.output:StreamRichRenderer"]

    ArenaClient -- "Manages inference agents" --> Agent["agilerl.arena.inference:Agent"]
    ArenaClient -- "Caches bindings" --> Cache["agilerl.arena.inference.cache"]

    ArenaClient -- "Validates manifests" --> TrainingManifest["agilerl.arena.models:TrainingManifest"]

    ArenaClient --> ArenaPlatformAPI["Arena Platform API"]

    ArenaOAuth2 -- "Interacts with" --> KeycloakOpenID["keycloak.KeycloakOpenID"]
    KeycloakOpenID --> ArenaPlatformAPI

    subgraph Authentication
        ArenaOAuth2
        KeycloakOpenID
    end

    subgraph Data Flow
        NDJsonStream
        StreamRichRenderer
    end

    subgraph Local Storage
        Cache
    end

    style ArenaCLI fill:#ace,stroke:#333,stroke-width:2px
    style ArenaClientSDK fill:#ace,stroke:#333,stroke-width:2px
    style CommandConfig fill:#f9f,stroke:#333,stroke-width:2px
    style BuildClient fill:#f9f,stroke:#333,stroke-width:2px
    style ArenaClient fill:#ace,stroke:#333,stroke-width:2px
    style ArenaOAuth2 fill:#afa,stroke:#333,stroke-width:2px
    style KeycloakOpenID fill:#afa,stroke:#333,stroke-width:2px
    style HTTPX fill:#ccc,stroke:#333,stroke-width:2px
    style NDJsonStream fill:#fcc,stroke:#333,stroke-width:2px
    style StreamRichRenderer fill:#fcc,stroke:#333,stroke-width:2px
    style Agent fill:#cfa,stroke:#333,stroke-width:2px
    style Cache fill:#cfa,stroke:#333,stroke-width:2px
    style TrainingManifest fill:#acf,stroke:#333,stroke-width:2px
    style ArenaPlatformAPI fill:#eee,stroke:#333,stroke-width:2px
```
Sources:
- [agilerl-arena/agilerl/arena/cli.py:50-128]()
- [agilerl-arena/agilerl/arena/client.py:132-193]()
- [agilerl-arena/agilerl/arena/auth.py:140-152]()
- [agilerl-arena/agilerl/arena/config.py:18-30]()
- [agilerl-arena/agilerl/arena/config.py:61-81]()
- [agilerl-arena/agilerl/arena/output.py]()
- [agilerl-arena/agilerl/arena/stream.py]()
- [agilerl-arena/agilerl/arena/inference/cache.py]()
- [agilerl-arena/agilerl/arena/inference.py]()
- [agilerl-arena/agilerl/arena/models.py]()

## Arena Manifest Schema and Models

The Arena Platform relies on Pydantic models to define the schema for training manifests. These manifests describe the configuration for algorithms, neural networks, and environments used in training runs. The `agilerl-arena` package includes `TrainingManifest` [agilerl-arena/agilerl/arena/client.py:40]() and related models that enforce validation rules, ensuring that submitted configurations adhere to the platform's requirements.

The CLI provides commands like `arena manifest validate` [agilerl-arena/agilerl/arena/cli.py:171-204]() to check a manifest file against the defined schema and `arena manifest schema` [agilerl-arena/agilerl/arena/cli.py:206-209]() to print the JSON Schema itself. This allows users to pre-validate their configurations locally before submission, reducing errors and speeding up the development cycle.

For a detailed breakdown of the Pydantic models, schema definitions, and validation processes, see [Arena Manifest Schema and Models](#8.2).

### Manifest Validation Flow

```mermaid
graph TD
    ManifestFile["Manifest File (YAML/JSON)"] --> ReadManifest["agilerl.arena.cli:read_manifest()"]
    ReadManifest --> Document["Parsed Document"]
    Document --> ValidateManifest["agilerl.arena.models.verdict:verdict()"]
    ValidateManifest -- "Uses" --> ManifestSchema["agilerl.arena.models.schema:manifest_schema()"]
    ValidateManifest --> ValidationResult["Validation Result (ok, errors, payload)"]

    ValidationResult -- "If not ok" --> ErrorOutput["CLI Error Messages"]
    ValidationResult -- "If ok and --payload" --> PayloadOutput["Resolved Manifest Payload (JSON)"]
    ValidationResult -- "If ok and no --payload" --> SuccessMessage["CLI Success Message"]

    style ManifestFile fill:#f9f,stroke:#333,stroke-width:2px
    style ReadManifest fill:#ace,stroke:#333,stroke-width:2px
    style Document fill:#ccc,stroke:#333,stroke-width:2px
    style ValidateManifest fill:#ace,stroke:#333,stroke-width:2px
    style ManifestSchema fill:#acf,stroke:#333,stroke-width:2px
    style ValidationResult fill:#ccc,stroke:#333,stroke-width:2px
    style ErrorOutput fill:#f00,stroke:#333,stroke-width:2px
    style PayloadOutput fill:#0f0,stroke:#333,stroke-width:2px
    style SuccessMessage fill:#0f0,stroke:#333,stroke-width:2px
```
Sources:
- [agilerl-arena/agilerl/arena/cli.py:185-209]()
- [agilerl-arena/agilerl/arena/models/schema.py]()
- [agilerl-arena/agilerl/arena/models/verdict.py]()

## Arena Inference and Deployment

After training, agents can be deployed on the Arena Platform for inference. The `agilerl-arena` package facilitates this by providing functionalities to deploy agents, manage deployed instances, and perform inference. The `ArenaClient` includes methods for deploying agents and interacting with them once they are live [agilerl-arena/agilerl/arena/client.py:132-135]().

The client also handles caching of deployment bindings to optimize repeated inference calls and supports on-premise deployments for users with specific infrastructure requirements. This allows for seamless integration of trained models into various applications, whether hosted on the Arena cloud or within a private environment.

For detailed information on deploying agents, managing inference endpoints, caching mechanisms, and on-premise deployment options, see [Arena Inference and Deployment](#8.3).

Sources:
- [agilerl-arena/agilerl/arena/client.py:35-39]()
- [agilerl-arena/agilerl/arena/inference/cache.py]()
- [agilerl-arena/agilerl/arena/inference.py]()

---

