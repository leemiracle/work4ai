<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 7 Configuration · fetched 2026-11-19 -->

# Configuration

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
- [src/backend/base/langflow/utils/security_posture.py](src/backend/base/langflow/utils/security_posture.py)
- [src/backend/tests/unit/background_execution/test_execution_timeout_scope.py](src/backend/tests/unit/background_execution/test_execution_timeout_scope.py)
- [src/backend/tests/unit/test_security_cors.py](src/backend/tests/unit/test_security_cors.py)
- [src/backend/tests/unit/utils/test_security_posture.py](src/backend/tests/unit/utils/test_security_posture.py)
- [src/frontend/src/constants/__tests__/auth-token-expiration.test.ts](src/frontend/src/constants/__tests__/auth-token-expiration.test.ts)
- [src/frontend/vite-env-definitions.ts](src/frontend/vite-env-definitions.ts)
- [src/lfx/src/lfx/services/settings/auth.py](src/lfx/src/lfx/services/settings/auth.py)
- [src/lfx/src/lfx/services/settings/base.py](src/lfx/src/lfx/services/settings/base.py)
- [src/lfx/src/lfx/services/settings/groups/runtime.py](src/lfx/src/lfx/services/settings/groups/runtime.py)
- [src/lfx/src/lfx/services/settings/groups/security.py](src/lfx/src/lfx/services/settings/groups/security.py)
- [src/lfx/src/lfx/services/settings/groups/variables.py](src/lfx/src/lfx/services/settings/groups/variables.py)
- [src/lfx/tests/unit/services/settings/test_allow_components_paths_override.py](src/lfx/tests/unit/services/settings/test_allow_components_paths_override.py)
- [src/lfx/tests/unit/services/settings/test_multi_worker_bypass_setting.py](src/lfx/tests/unit/services/settings/test_multi_worker_bypass_setting.py)
- [src/lfx/tests/unit/services/settings/test_runtime_port.py](src/lfx/tests/unit/services/settings/test_runtime_port.py)
- [src/lfx/tests/unit/services/settings/test_settings_composition.py](src/lfx/tests/unit/services/settings/test_settings_composition.py)

</details>



## Purpose and Scope

Configuration determines how a Langflow deployment starts and behaves. This parent page summarizes the relationship between environment variables, backend settings, security-related options, and frontend configuration; it links to child pages for the detailed inventories and implementation patterns. The backend `Settings` model is composed from settings groups, loads configuration using the `LANGFLOW_` prefix, and includes helpers for updating settings and reading or writing YAML configuration [src/lfx/src/lfx/services/settings/base.py:89-124]()[src/lfx/src/lfx/services/settings/base.py:157-190]().

For details, see [Environment Variables](#7.1), [Backend Settings Service](#7.2), and [Frontend Configuration](#7.3).

Sources: [src/lfx/src/lfx/services/settings/base.py:89-124](), [src/lfx/src/lfx/services/settings/base.py:157-190]()

---

## Configuration Architecture Overview

Operators can supply configuration through environment variables, `.env` files, and Langflow CLI options. The documented precedence is CLI options first, `.env` values second, and system environment variables as the fallback [docs/docs/Develop/environment-variables.mdx:17-40](). The backend assembles its settings from domain-specific groups, including database, security, runtime, UI, and variable settings [src/lfx/src/lfx/services/settings/base.py:32-47]()[src/lfx/src/lfx/services/settings/base.py:89-117]().

YAML helpers provide another configuration-management seam: settings can be serialized to a YAML file or loaded from one, with loaded keys converted to uppercase before use [src/lfx/src/lfx/services/settings/base.py:170-190](). For the full environment-variable reference, see [Environment Variables](#7.1); for settings composition and runtime behavior, see [Backend Settings Service](#7.2).

Sources: [docs/docs/Develop/environment-variables.mdx:17-40](), [src/lfx/src/lfx/services/settings/base.py:32-47](), [src/lfx/src/lfx/services/settings/base.py:89-117](), [src/lfx/src/lfx/services/settings/base.py:170-190]()

### Operator Inputs and Backend Settings

This diagram maps configuration concepts to the settings implementation. The supported environment-variable sources and precedence are documented in the environment-variable guide; `Settings` and `CustomSource` are defined in `lfx.services.settings.base` [docs/docs/Develop/environment-variables.mdx:17-40]()[src/lfx/src/lfx/services/settings/base.py:74-103]()[src/lfx/src/lfx/services/settings/base.py:157-168]().

Title: "Operator Inputs to Settings Entities"

```mermaid
flowchart LR
    subgraph "OperatorInputs"
        Terminal["Terminal environment"]
        DotEnv[".env file"]
        Cli["Langflow CLI options"]
        Yaml["YAML settings file"]
    end
    subgraph "CodeEntities"
        CustomSource["CustomSource"]
        Settings["Settings"]
        LoadYaml["load_settings_from_yaml"]
        SaveYaml["save_settings_to_yaml"]
    end
    Terminal --> CustomSource
    DotEnv --> CustomSource
    Cli --> CustomSource
    CustomSource --> Settings
    Yaml --> LoadYaml
    LoadYaml --> Settings
    Settings --> SaveYaml
```

Sources: [docs/docs/Develop/environment-variables.mdx:17-40](), [src/lfx/src/lfx/services/settings/base.py:74-103](), [src/lfx/src/lfx/services/settings/base.py:157-190]()

---

## Backend Settings Service

The backend `Settings` class combines settings-group mixins, such as `SecuritySettings`, `DatabaseSettings`, `RuntimeSettings`, and `VariablesSettings`, into a top-level model [src/lfx/src/lfx/services/settings/base.py:32-47]()[src/lfx/src/lfx/services/settings/base.py:89-117](). Settings use the `LANGFLOW_` environment prefix; the model also supports assignment validation, ignores extra fields, and hides input values in validation errors [src/lfx/src/lfx/services/settings/base.py:111-117]().

The groups organize configuration by concern rather than by deployment interface. For example, security settings cover CORS and SSRF-related policy, while runtime and variable settings are separate groups in the composition [src/lfx/src/lfx/services/settings/groups/security.py:7-37]()[src/lfx/src/lfx/services/settings/base.py:32-47](). For the group model, inheritance details, and runtime configuration, see [Backend Settings Service](#7.2).

Sources: [src/lfx/src/lfx/services/settings/base.py:32-47](), [src/lfx/src/lfx/services/settings/base.py:89-117](), [src/lfx/src/lfx/services/settings/groups/security.py:7-37]()

### Settings Composition to Code Entities

This diagram connects settings-group names to their role in the composed `Settings` model. The mixins are imported and listed as bases in `lfx.services.settings.base` [src/lfx/src/lfx/services/settings/base.py:32-47]()[src/lfx/src/lfx/services/settings/base.py:89-103]().

Title: "Settings Groups and Composition"

```mermaid
flowchart TB
    subgraph "ConfigurationConcerns"
        Security["Security settings"]
        Database["Database settings"]
        Runtime["Runtime settings"]
        Variables["Variables settings"]
        UI["UI settings"]
    end
    subgraph "CodeEntities"
        SecuritySettings["SecuritySettings"]
        DatabaseSettings["DatabaseSettings"]
        RuntimeSettings["RuntimeSettings"]
        VariablesSettings["VariablesSettings"]
        UiSettings["UiSettings"]
        Settings["Settings"]
    end
    Security --> SecuritySettings
    Database --> DatabaseSettings
    Runtime --> RuntimeSettings
    Variables --> VariablesSettings
    UI --> UiSettings
    SecuritySettings --> Settings
    DatabaseSettings --> Settings
    RuntimeSettings --> Settings
    VariablesSettings --> Settings
    UiSettings --> Settings
```

Sources: [src/lfx/src/lfx/services/settings/base.py:32-47](), [src/lfx/src/lfx/services/settings/base.py:89-103]()

---

## Environment Variables

Environment variables configure deployment-wide behavior. Langflow documents terminal variables, `.env` files, and CLI options as supported sources, with CLI options taking precedence over `.env` values and system environment variables [docs/docs/Develop/environment-variables.mdx:17-40](). The backend settings model uses the `LANGFLOW_` prefix for its environment configuration [src/lfx/src/lfx/services/settings/base.py:111-117]().

Environment variables should be distinguished from global variables: global variables are user-defined values stored for use in flows, though Langflow can also source global variables from the environment [docs/docs/Develop/environment-variables.mdx:10-15](). For the variable-by-variable list and defaults, see [Environment Variables](#7.1).

Sources: [docs/docs/Develop/environment-variables.mdx:10-15](), [docs/docs/Develop/environment-variables.mdx:17-40](), [src/lfx/src/lfx/services/settings/base.py:111-117]()

---

## Security and Sandbox Configuration

Security-related configuration is represented in the settings model and includes controls for CORS, SSRF protection, and allowed-host policies [src/lfx/src/lfx/services/settings/groups/security.py:7-37](). Custom-component policy is also configurable: `LANGFLOW_ALLOW_CUSTOM_COMPONENTS=false` blocks custom component creation and code editing, while `LANGFLOW_CUSTOM_COMPONENT_ADMIN_ONLY=true` restricts those authoring actions to superusers [docs/docs/Deployment/deployment-block-custom-components.mdx:6-17]()[docs/docs/Deployment/deployment-block-custom-components.mdx:43-52]().

Authentication settings include options such as `LANGFLOW_AUTO_LOGIN`, `LANGFLOW_SECRET_KEY`, and `LANGFLOW_SUPERUSER_PASSWORD`; official packages and Docker images require authentication by default [docs/docs/Develop/api-keys-and-authentication.mdx:14-18]()[README.md:54-61](). These controls are examples of configuration affecting deployment security, not a complete security guide. For detailed settings and operational guidance, see [Backend Settings Service](#7.2) and the relevant authentication and deployment documentation.

Sources: [src/lfx/src/lfx/services/settings/groups/security.py:7-37](), [docs/docs/Deployment/deployment-block-custom-components.mdx:6-17](), [docs/docs/Deployment/deployment-block-custom-components.mdx:43-52](), [docs/docs/Develop/api-keys-and-authentication.mdx:14-18](), [README.md:54-61]()

---

## Frontend Configuration

Frontend configuration is a separate topic from the backend settings model. This parent page does not enumerate frontend build-time variables or customization points; those details belong in [Frontend Configuration](#7.3).

Sources: [src/lfx/src/lfx/services/settings/base.py:89-117]()

---

## Summary

Langflow configuration connects operator-provided values to backend settings organized by functional groups. Environment-variable precedence defines how common deployment inputs are resolved, while YAML helpers support settings file workflows [docs/docs/Develop/environment-variables.mdx:17-40]()[src/lfx/src/lfx/services/settings/base.py:170-190](). Security policy and frontend configuration are related concerns with their own implementation details and child-page coverage [src/lfx/src/lfx/services/settings/groups/security.py:7-37]().

For detailed coverage, see:

- [Environment Variables](#7.1) — Variable purposes, sources, precedence, and defaults.
- [Backend Settings Service](#7.2) — Settings composition, inheritance, feature flags, and runtime configuration.
- [Frontend Configuration](#7.3) — Frontend environment variables, Vite configuration, and customization patterns.

Sources: [docs/docs/Develop/environment-variables.mdx:17-40](), [src/lfx/src/lfx/services/settings/base.py:170-190](), [src/lfx/src/lfx/services/settings/groups/security.py:7-37]()

---

