<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 2 Configuration Management · fetched 2026-11-17 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.example.toml](config/config.example.toml)
- [config/deployments/env_specific.toml](config/deployments/env_specific.toml)
- [config/deployments/integration_test.toml](config/deployments/integration_test.toml)
- [config/deployments/production.toml](config/deployments/production.toml)
- [config/deployments/sandbox.toml](config/deployments/sandbox.toml)
- [config/development.toml](config/development.toml)
- [config/docker_compose.toml](config/docker_compose.toml)
- [crates/common_enums/src/connector_enums.rs](crates/common_enums/src/connector_enums.rs)
- [crates/connector_configs/src/connector.rs](crates/connector_configs/src/connector.rs)
- [crates/connector_configs/toml/development.toml](crates/connector_configs/toml/development.toml)
- [crates/connector_configs/toml/production.toml](crates/connector_configs/toml/production.toml)
- [crates/connector_configs/toml/sandbox.toml](crates/connector_configs/toml/sandbox.toml)
- [crates/router/src/configs/defaults.rs](crates/router/src/configs/defaults.rs)
- [crates/router/src/configs/secrets_transformers.rs](crates/router/src/configs/secrets_transformers.rs)
- [crates/router/src/configs/settings.rs](crates/router/src/configs/settings.rs)
- [loadtest/config/development.toml](loadtest/config/development.toml)

</details>



## Overview

The Configuration Management system in Hyperswitch centralizes all runtime parameters into a cohesive, layered configuration model primarily driven by TOML files. This system governs environment-specific settings, connector integration parameters, payment method filtering rules, secret lifecycle management, and various other application-wide configurations.

At runtime, the aggregated configuration data is parsed into a strongly typed `Settings<S: SecretState>` struct located in `crates/router/src/configs/settings.rs`. This struct organizes the entire configuration surface while encapsulating secret states for safe handling of sensitive data. Secrets like API keys, database credentials, and encryption keys are loaded encrypted or encoded and are decrypted securely during runtime to avoid accidental exposure [crates/router/src/configs/settings.rs:78-174](), [config/development.toml:1-208]().

This page outlines the architecture and relationships of the configuration subsystems. For detailed configuration descriptions, see the linked child pages:

- Environment-specific configuration — [Environment Configuration](#2.1)  
- Connector capability and authentication parameters — [Connector Configuration](#2.2)  
- Payment method filters and enablement controls — [Payment Method Filters & Configuration](#2.3)  
- Secrets lifecycle, encryption, and KeyManager integration — [Secrets Management & Encryption](#2.4)  

Sources: [crates/router/src/configs/settings.rs:78-174](), [config/development.toml:1-208]()

---

## Configuration File Hierarchy

Hyperswitch employs a layered approach to configuration, merging multiple TOML files and environment variables into the `Settings` struct at startup. The default config file loaded is `config/config.toml`, but a different path can be specified via the command-line flag `--config-path` parsed through `CmdLineConf` in `crates/router/src/configs/settings.rs` [crates/router/src/configs/settings.rs:69-76]().

### Configuration Files Overview Diagram

```mermaid
graph TB
    Base["config/config.example.toml<br/>(Reference Template)"]

    subgraph "Environment Configurations"
        Dev["config/development.toml<br/>(Development)"]
        Docker["config/docker_compose.toml<br/>(Docker)"]
        Sandbox["config/deployments/sandbox.toml<br/>(Sandbox)"]
        Prod["config/deployments/production.toml<br/>(Production)"]
        IntTest["config/deployments/integration_test.toml<br/>(Integration Test)"]
    end

    subgraph "Connector Configuration Files"
        ConnDev["crates/connector_configs/toml/development.toml<br/>(Connector Dev)"]
        ConnSandbox["crates/connector_configs/toml/sandbox.toml<br/>(Connector Sandbox)"]
        ConnProd["crates/connector_configs/toml/production.toml<br/>(Connector Prod)"]
    end

    subgraph "Runtime Initialization"
        CmdLine["CmdLineConf<br/>(crates/router/src/configs/settings.rs)"]
        EnvVars["Environment Variables<br/>(HYPERSWITCH_*)"]
        Settings["Settings<S: SecretState><br/>(crates/router/src/configs/settings.rs)"]
    end

    Base -.->|"Template for"| Dev
    Base -.->|"Template for"| Docker
    Base -.->|"Template for"| Sandbox
    Base -.->|"Template for"| Prod
    Base -.->|"Template for"| IntTest

    Dev -->|"Load & merge"| Settings
    Docker -->|"Load & merge"| Settings
    Sandbox -->|"Load & merge"| Settings
    Prod -->|"Load & merge"| Settings
    IntTest -->|"Load & merge"| Settings

    ConnDev -->|"Merge Connector Configs"| Settings
    ConnSandbox -->|"Merge Connector Configs"| Settings
    ConnProd -->|"Merge Connector Configs"| Settings

    CmdLine -->|"Override config file"| Settings
    EnvVars -->|"Override config values"| Settings
```

Sources: [crates/router/src/configs/settings.rs:69-76](), [config/config.example.toml:1-23](), [config/development.toml:1-208]()

---

## Settings Structure and Type System

The contents from configuration files and environment variables are parsed into a single root struct `Settings<S: SecretState>`. This struct aggregates all sub-configurations with strong typing and explicit secret state management (`SecuredSecret` vs `RawSecret`) to maintain security during secret handling [crates/router/src/configs/settings.rs:78-174]().

### High-Mapping of TOML Sections to Code Entities Diagram

```mermaid
graph LR
    subgraph "TOML Configuration Files"
        ServerT["[server]"]
        MasterDBT["[master_database]"]
        RedisT["[redis]"]
        KeyManagerT["[key_manager]"]
        ConnectorsT["[connectors]"]
        SecretsT["[secrets]"]
        PMFiltersT["[pm_filters]"]
        BankConfigT["[bank_config]"]
    end

    subgraph "Rust Code Entities (crates/router/src/configs/settings.rs)"
        ServerC["Server struct"]
        MasterDBC["SecretStateContainer<Database, S>"]
        RedisC["RedisSettings struct"]
        KeyManagerC["SecretStateContainer<KeyManagerConfig, S>"]
        ConnectorsC["Connectors struct"]
        SecretsC["SecretStateContainer<Secrets, S>"]
        PMFiltersC["ConnectorFilters struct"]
        BankConfigC["BankRedirectConfig struct"]
    end

    ServerT -->|"Parsed into"| ServerC
    MasterDBT -->|"Parsed into"| MasterDBC
    RedisT -->|"Parsed into"| RedisC
    KeyManagerT -->|"Parsed into"| KeyManagerC
    ConnectorsT -->|"Parsed into"| ConnectorsC
    SecretsT -->|"Parsed into"| SecretsC
    PMFiltersT -->|"Parsed into"| PMFiltersC
    BankConfigT -->|"Parsed into"| BankConfigC
```

Sources: [crates/router/src/configs/settings.rs:78-174](), [config/config.example.toml:11-89]()

---

## Secret Management System

Handling sensitive information securely is a core concern. Hyperswitch achieves this using the `SecretStateContainer<T, S>` wrapper around secret-bearing structs, supporting secret states:

- `SecuredSecret`: encrypted or encoded secrets as initially loaded [crates/router/src/configs/settings.rs:31-33]().
- `RawSecret`: decrypted plaintext secrets used safely at runtime [crates/router/src/configs/settings.rs:31-33]().

### Secret Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> SecuredSecret: "Load from TOML/Env into SecretStateContainer"
    SecuredSecret --> RawSecret: "Decrypt via SecretsManagement / KeyManager"
    RawSecret --> [*]: "Runtime Usage"
```

Sources: [crates/router/src/configs/settings.rs:31-33](), [config/development.toml:188-192]()

---

## Connector Configuration Overview

Connector parameters are configured in two main parts:
1. **Connector Endpoint URLs & Flags**: Declared in environment config files under `[connectors]` [config/development.toml:294-514]().
2. **Connector Capability and Authentication Metadata**: Declared in TOML files under `crates/connector_configs/toml/` [crates/connector_configs/toml/development.toml:1-234]().

Authentication types are implemented as Rust enums with variants like `HeaderKey`, `BodyKey`, `SignatureKey`, and `CertificateAuth` [crates/common_enums/src/connector_enums.rs:10-17]().

Sources: [config/development.toml:294-514](), [crates/connector_configs/toml/development.toml:1-234](), [crates/common_enums/src/connector_enums.rs:10-17]()

---

## Payment Method Filters & Bank Configuration

Hyperswitch configures payment method eligibility and filtering rules using the `ConnectorFilters` struct loaded from the `pm_filters` TOML section [crates/router/src/configs/settings.rs:112](). The `bank_config` section defines permitted banks for bank redirect types using `BankRedirectConfig` [config/deployments/production.toml:1-15]().

Sources: [crates/router/src/configs/settings.rs:112-113](), [config/deployments/production.toml:1-15]()

---

## Defaults and Validation

Hyperswitch defines fallback defaults in code via `crates/router/src/configs/defaults.rs` to guarantee stable operation under missing or partial configuration [crates/router/src/configs/defaults.rs:6-105]().

Sources: [crates/router/src/configs/defaults.rs:6-105]()

---

# Child Pages for Detailed Configuration Subsystems

- **[Environment Configuration](#2.1)** — Environment-specific TOML files (`development.toml`, `docker_compose.toml`, `production.toml`).
- **[Connector Configuration](#2.2)** — Connector TOML files, supported payment methods, and auth mechanism enums.
- **[Payment Method Filters & Configuration](#2.3)** — Enablement filtering, required field specifications, and bank redirect configurations.
- **[Secrets Management & Encryption](#2.4)** — Secrets lifecycle, KeyManager integration, and encryption/decryption processes.

---

# Summary Diagram: Configuration Flow to Code Entity Space

```mermaid
graph LR
    ConfigTOML["Configuration Files<br/>(config/*.toml)"] --> ParseSettings["Settings<S: SecretState><br/>(crates/router/src/configs/settings.rs)"]
    ParseDefaults["defaults.rs<br/>(crates/router/src/configs/defaults.rs)"] --> ParseSettings
    ParseSettings --> AppState["AppState<br/>(crates/router/src/routes/app.rs)"]
```

Sources: [crates/router/src/configs/settings.rs:78-174](), [crates/router/src/configs/defaults.rs:6-105]()

---

