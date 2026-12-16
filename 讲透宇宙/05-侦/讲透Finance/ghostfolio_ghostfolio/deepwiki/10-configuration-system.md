<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 10 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/api/src/services/interfaces/interfaces.ts](apps/api/src/services/interfaces/interfaces.ts)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)

</details>



The Configuration System in Ghostfolio manages all environment-based settings, feature flags, and application parameters. The system is built around the `ConfigurationService` which validates, parses, and provides type-safe access to environment variables throughout the application. This centralized approach ensures consistent configuration management across the NestJS backend.

For information about the permissions system that uses configuration to determine feature access, see [Permissions and Feature Flags](#10.2). For deployment-specific configuration, see [Docker Infrastructure](#11.1).

## Overview

The configuration system follows a three-stage pipeline: environment variable definition → validation and parsing → consumption by services. The `ConfigurationService` serves as the single source of truth for all configuration values, using the `envalid` library to enforce type safety and provide default values.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        ProcessEnv["process.env<br/>(Runtime Environment Variables)"]
    end
    
    subgraph "Validation Layer: ConfigurationService"
        CleanEnv["cleanEnv()<br/>envalid validation"]
        EnvConfig["environmentConfiguration<br/>Type: Environment"]
        GetMethod["get<K>(key: K): Environment[K]"]
        
        ProcessEnv -->|"Raw strings"| CleanEnv
        CleanEnv -->|"Validated & typed"| EnvConfig
        EnvConfig --> GetMethod
    end
    
    subgraph "Consumption Layer"
        InfoService["InfoService<br/>Feature flags"]
        AppModule["AppModule<br/>Module factories"]
        Main["main.ts<br/>Bootstrap config"]
    end
    
    GetMethod -->|"Type-safe access"| InfoService
    GetMethod -->|"Async providers"| AppModule
    GetMethod -->|"Port/Host config"| Main
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:19-118](), [apps/api/src/main.ts:25-42](), [apps/api/src/app/app.module.ts:100-107]()

## ConfigurationService Architecture

The `ConfigurationService` is a singleton NestJS service that initializes configuration on application startup. It uses the `envalid` library to perform validation and type coercion of environment variables into a structured `Environment` interface.

### Core Implementation

The service implements a constructor that executes `cleanEnv` and a public `get` method for retrieving values:

[apps/api/src/services/configuration/configuration.service.ts:19-118]()

The `Environment` interface defines the expected keys and their types, ranging from API keys to feature flags:

[apps/api/src/services/interfaces/environment.interface.ts:3-62]()

### Configuration Entity Mapping

This diagram bridges the natural language configuration concepts to the specific code entities used in the validation process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Var["Environment Variable"]
        Type["Data Type"]
        Req["Requirement Rule"]
    end

    subgraph "Code Entity Space"
        EnvKey["Environment Interface Key"]
        Validator["envalid Validator (str, bool, num)"]
        RequiredWhen["requiredWhen Callback"]
    end

    Var --- EnvKey
    Type --- Validator
    Req --- RequiredWhen

    style EnvKey font-family:monospace
    style Validator font-family:monospace
    style RequiredWhen font-family:monospace
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:15-112](), [apps/api/src/services/interfaces/environment.interface.ts:3-62]()

## Feature Flags and Permissions

Ghostfolio uses configuration-driven feature flags to toggle major application capabilities. These are typically prefixed with `ENABLE_FEATURE_` in the environment.

### Feature Flag Integration

The `InfoService` acts as the bridge between the backend configuration and the frontend's awareness of available features. It maps configuration flags to specific permissions that are sent to the client:

[apps/api/src/app/info/info.service.ts:50-96]()

| Configuration Key | Permission Granted | Feature |
|-------------------|-------------------|---------|
| `ENABLE_FEATURE_AUTH_GOOGLE` | `permissions.enableAuthGoogle` | Google OAuth |
| `ENABLE_FEATURE_AUTH_OIDC` | `permissions.enableAuthOidc` | OpenID Connect |
| `ENABLE_FEATURE_SUBSCRIPTION` | `permissions.enableSubscription` | Stripe Payments |
| `ENABLE_FEATURE_STATISTICS` | `permissions.enableStatistics` | Public Stats |

**Sources:** [apps/api/src/app/info/info.service.ts:50-96](), [libs/common/src/lib/permissions.ts:5-66]()

## Environment Configuration

Ghostfolio supports a wide array of variables for infrastructure, data providers, and performance tuning.

### Infrastructure Defaults
The system defines sensible defaults in both the service and a shared config file to allow for zero-config local development where possible.

[libs/common/src/lib/config.ts:80-90]()

| Variable | Default Value | Source |
|----------|---------------|--------|
| `PORT` | `3333` | `DEFAULT_PORT` |
| `HOST` | `0.0.0.0` | `DEFAULT_HOST` |
| `REDIS_PORT` | `6379` | `ConfigurationService` |
| `CACHE_TTL` | `1` (No Cache) | `CACHE_TTL_NO_CACHE` |

**Sources:** [libs/common/src/lib/config.ts:80-90](), [apps/api/src/services/configuration/configuration.service.ts:33-112]()

For a complete list of all environment variables, their purposes, and default values, see [Environment Configuration](#10.1).

## Permissions and Feature Flags

Access control in Ghostfolio is a combination of static roles and dynamic feature flags. While roles like `ADMIN`, `USER`, and `DEMO` define what a user *can* do, feature flags define what the *system* allows.

### Permission Mapping logic
The `getPermissions` function defines the baseline capabilities for each role:

[libs/common/src/lib/permissions.ts:68-155]()

For a deep dive into the permissions system, role-based access control, and feature flag management, see [Permissions and Feature Flags](#10.2).

**Sources:** [libs/common/src/lib/permissions.ts:68-155]()

---

