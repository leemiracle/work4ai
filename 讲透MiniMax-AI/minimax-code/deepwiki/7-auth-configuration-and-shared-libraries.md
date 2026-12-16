<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 7 Auth, Configuration and Shared Libraries · fetched 2026-12-14 -->

# Auth, Configuration and Shared Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/config/src/byok-config.ts](packages/config/src/byok-config.ts)
- [packages/config/src/cu-backend-io.ts](packages/config/src/cu-backend-io.ts)
- [packages/config/src/private-config-file.ts](packages/config/src/private-config-file.ts)
- [packages/config/src/tui-status-line-write.ts](packages/config/src/tui-status-line-write.ts)
- [packages/config/test/config-file-permissions.test.ts](packages/config/test/config-file-permissions.test.ts)
- [packages/config/test/config-update-preservation.test.ts](packages/config/test/config-update-preservation.test.ts)
- [packages/config/test/private-config-file.test.ts](packages/config/test/private-config-file.test.ts)
- [packages/local-runtime/src/config/update.ts](packages/local-runtime/src/config/update.ts)
- [packages/tui/src/runtime/lifecycle.ts](packages/tui/src/runtime/lifecycle.ts)

</details>



This section provides a high-level overview of key cross-cutting packages within the MiniMax monorepo essential for authentication management, configuration resolution, and utility sharing. These foundational packages serve to unify the codebase through common protocols, configuration models, credential handling, and reusable helper libraries. This page links to detailed child pages which thoroughly document each area.

---

## Cross-Cutting Packages Overview

The packages covered here collectively support MiniMax's OAuth-driven authentication and credential lifecycle, unified configuration management, shared utility functions, and protocol type definitions.

- **`oauth-core`** — Implements MiniMax OAuth Core for profile credentials management, including refresh and logout flows [packages/tui/src/runtime/lifecycle.ts:14-22]().
- **`oauth-lease-protocol`** — Defines the protocol for credential leasing, enabling short-lived OAuth token brokering.
- **`mcode-tools-host`** — Acts as a local token lease broker supplying short-term credentials to tool subprocesses, supporting secure delegation [packages/tui/src/runtime/lifecycle.ts:23]().
- **`config`** — Provides layered environment, BYOK, and feature flag configuration resolution, alongside secure file-system operations like `writePrivateConfigFileSync` to enforce private storage (`0o600`) for sensitive payloads [packages/config/src/private-config-file.ts:5-14]().
- **`shared`** — Contains common helpers and utilities utilized across multiple packages to avoid duplication and ensure consistency, such as runtime guards and error classifiers.
- **`protocol`** — Offers strongly typed protocol data structures for runtime events, CLI models, and regional service configuration.

The following diagram maps these packages to their core responsibilities:

```mermaid
graph TB
  OAUTH_CORE["oauth-core"]
  OAUTH_LEASE["oauth-lease-protocol"]
  TOOLS_HOST["mcode-tools-host"]
  CONFIG["config"]
  SHARED["shared"]
  PROTOCOL["protocol"]

  OAUTH_CORE --> OAUTH_LEASE
  OAUTH_LEASE --> TOOLS_HOST
  CONFIG --> PROTOCOL
  SHARED --> CONFIG
  SHARED --> PROTOCOL
```

Sources: `packages/config/src/private-config-file.ts:5-14`, `packages/tui/src/runtime/lifecycle.ts:14-23`

---

## Authentication and Credential Leasing

MiniMax relies on an OAuth Core system (`oauth-core`) managing user profile credentials including refreshing tokens and logout processes securely [packages/tui/src/runtime/lifecycle.ts:14-22](). This is extended by the `oauth-lease-protocol`, a specialized protocol that facilitates ephemeral credential leasing to tool subprocesses without exposing long-term secrets.

The `mcode-tools-host` package implements a local broker service that dispenses these short-lived tokens to lower-trust subprocesses, enabling safer delegation of authenticated tool actions [packages/tui/src/runtime/lifecycle.ts:23]().

This design limits permanent credential exposure and supports secure multi-process interactions within the MiniMax agent environment.

For a detailed technical description of the authentication system and credential leasing, see the child page: [OAuth and Credential Leasing](#7.1).

Sources: `packages/tui/src/runtime/lifecycle.ts:14-23`

---

## Configuration and Shared Utilities

MiniMax’s configuration system (`config`) provides a layered mechanism to resolve environment-specific settings, feature flags, and regional service endpoints. It includes robust file-locking and permission-restricting primitives (such as `PRIVATE_CONFIG_FILE_MODE` set to `0o600`) to guarantee that credential-bearing files remain secure against unauthorized read access [packages/config/src/private-config-file.ts:5-14](). Runtime updaters like `updateLocalConfigFile` govern safe modification of allowed mutable fields [packages/local-runtime/src/config/update.ts:15-30]().

The `shared` package contains cross-package helpers and utilities used throughout the codebase to enforce coding standards, common validations, and reusable logic patterns.

The `protocol` package defines consistent data and event structures for the agent runtime and CLI interfaces, promoting uniformity across multiple runtime layers and tooling components.

For in-depth explanations of configuration layers, shared helpers, and the protocol type system, see the child page: [Configuration and Shared Utilities](#7.2).

Sources: `packages/config/src/private-config-file.ts:5-14`, `packages/local-runtime/src/config/update.ts:15-30`

---

## How These Packages Relate

The authentication packages (`oauth-core`, `oauth-lease-protocol`, and `mcode-tools-host`) focus on securely managing user credentials and token lifecycles across process boundaries. Meanwhile, `config`, `shared`, and `protocol` provide foundational infrastructure and data models that all runtime and tool components consume.

The following diagrams bridge the *Natural Language* concepts users often use — such as "credential refresh" or "configuration flags" — to their concrete *Code Entity Space* representations:

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_CredentialRefresh["CredentialRefresh"]
    NL_TokenLease["TokenLeasing"]
    NL_ConfigFlags["ConfigurationFlags"]
  end

  subgraph "CodeEntitySpace"
    CE_OAuthCore["oauth-core"]
    CE_OAuthLease["oauth-lease-protocol"]
    CE_ToolsHost["mcode-tools-host"]
    CE_Config["config"]
  end

  NL_CredentialRefresh --> CE_OAuthCore
  NL_TokenLease --> CE_OAuthLease
  CE_OAuthLease --> CE_ToolsHost
  NL_ConfigFlags --> CE_Config
```

Sources: `packages/tui/src/runtime/lifecycle.ts:14-23`, `packages/config/src/private-config-file.ts:5-14`

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_RegionalConfig["RegionalServiceConfiguration"]
    NL_HelperFunctions["SharedHelperFunctions"]
  end

  subgraph "CodeEntitySpace"
    CE_Protocol["protocol"]
    CE_Shared["shared"]
  end

  NL_RegionalConfig --> CE_Protocol
  NL_HelperFunctions --> CE_Shared
```

Sources: `packages/config/src/private-config-file.ts:5-14`

---

## Summary

Section 7 serves as the parent layer to explain these six critical cross-package components enabling MiniMax's secure authentication, robust configuration, and shared helper library environments. Their cooperative interaction supports MiniMax’s operational reliability, security posture, and developer efficiency.

- Authentication packages manage OAuth credentials and ephemeral token leasing.
- Configuration packages and protocol types enforce environment correctness and standard data models.
- Shared utilities reduce duplication and standardize common operations.

For detailed architecture, interfaces, and workflows of each package, consult their dedicated child pages:

- [OAuth and Credential Leasing](#7.1)
- [Configuration and Shared Utilities](#7.2)

---

### Sources

- `packages/config/src/private-config-file.ts:5-14`
- `packages/local-runtime/src/config/update.ts:15-30`
- `packages/tui/src/runtime/lifecycle.ts:14-23`
- See individual package source files (`packages/oauth-core/`, `packages/oauth-lease-protocol/`, `packages/mcode-tools-host/`, `packages/config/`, `packages/shared/`, `packages/protocol/`) for full implementation details.

---

