<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 3 Authentication, Encryption & OAuth · fetched 2026-11-16 -->

# Authentication, Encryption & OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/errors/auth-missing.ts](packages/corsair/core/auth/errors/auth-missing.ts)
- [packages/corsair/core/auth/errors/index.ts](packages/corsair/core/auth/errors/index.ts)
- [packages/corsair/core/auth/errors/kek-missing.ts](packages/corsair/core/auth/errors/kek-missing.ts)
- [packages/corsair/core/auth/errors/missing-config.ts](packages/corsair/core/auth/errors/missing-config.ts)
- [packages/corsair/core/auth/index.ts](packages/corsair/core/auth/index.ts)
- [packages/corsair/core/auth/state.ts](packages/corsair/core/auth/state.ts)
- [packages/corsair/tests/connect-link.test.ts](packages/corsair/tests/connect-link.test.ts)
- [packages/corsair/tests/kek-config.test.ts](packages/corsair/tests/kek-config.test.ts)

</details>



## Purpose & Scope
This page provides a high-level overview of credential handling within the Corsair integration framework. It introduces the core security architecture, including envelope encryption using KEK and DEK, key managers, standardized authentication types, HMAC-signed OAuth state management, and connect flows. 

For deep technical specifications, refer to the child pages:
- [Envelope Encryption (KEK & DEK)](#3.1)
- [Key Managers & Auth Types](#3.2)
- [OAuth Flows, Connect Links & Management API](#3.3)

---

## Overview of Credential Handling

Corsair manages service credentials across two distinct scopes:
1. **Integration Level**: Shared secrets common to all tenants of a given plugin (such as OAuth `client_id` and `client_secret`).
2. **Account Level**: Tenant-specific secrets (such as individual user `access_token`, `refresh_token`, or `api_key`).

All secrets are protected via envelope encryption and accessed dynamically through type-safe key managers exported from `core/auth`.

**Diagram: Authentication Initialization Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["UserConfig"]
        SecureStorage["SecureEncryptedStorage"]
    end

    subgraph "CodeEntitySpace"
        CC["createCorsair()"]
        IKM["createIntegrationKeyManager()"]
        AKM["createAccountKeyManager()"]
        Proxy["createMissingConfigProxy()"]
        KEK["CORSAIR_KEK"]
    end

    UserConfig --> CC
    CC --> IKM
    CC --> AKM
    KEK --> IKM
    KEK --> AKM
    IKM --> Proxy
    AKM --> Proxy
    Proxy --> SecureStorage
```
Sources: [packages/corsair/core/auth/index.ts:1-61](), [packages/corsair/core/auth/errors/missing-config.ts:12-35]()

---

## 3.1. Envelope Encryption (KEK & DEK)

Corsair uses an AES-256-GCM envelope encryption model. A master Key Encryption Key (`KEK`), provided via environment variables or configuration (`createCorsair()`), wraps a unique Data Encryption Key (`DEK`) generated for each integration and account record. 

If a database is provisioned without a `KEK`, property accessors throw a `CorsairKekMissingError` via `createMissingConfigProxy()`. For details on `generateDEK`, `encryptDEK`, `decryptDEK`, and `scrypt` derivation parameters, see **[Envelope Encryption (KEK & DEK)](#3.1)**.

Sources: [packages/corsair/core/auth/index.ts:2-11](), [packages/corsair/core/auth/errors/kek-missing.ts:1-11](), [packages/corsair/core/auth/errors/missing-config.ts:12-35]()

---

## 3.2. Key Managers & Auth Types

Credential operations are mediated by `IntegrationKeyManager` and `AccountKeyManager`. Corsair standardizes plugin authentication fields through `BASE_AUTH_FIELDS`, mapping supported authentication types (`api_key`, `oauth_2`, `bot_token`) to generated getter and setter accessors.

When an endpoint is invoked without valid credentials, an `AuthMissingError` is raised containing the associated `pluginId` and `authType`. For details on plugin auth status inspection, field extension via `PluginAuthConfig`, and connection mapping, see **[Key Managers & Auth Types](#3.2)**.

**Diagram: Key Manager Resolution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PluginAuth["PluginAuthenticationConfig"]
    end

    subgraph "CodeEntitySpace"
        BaseFields["BASE_AUTH_FIELDS"]
        IKM["createIntegrationKeyManager()"]
        AKM["createAccountKeyManager()"]
        Err["AuthMissingError"]
    end

    PluginAuth --> BaseFields
    BaseFields --> IKM
    BaseFields --> AKM
    IKM --> Err
    AKM --> Err
```
Sources: [packages/corsair/core/auth/index.ts:13-61](), [packages/corsair/core/auth/errors/auth-missing.ts:5-27]()

---

## 3.3. OAuth Flows, Connect Links & Management API

OAuth handshakes are secured using HMAC-SHA256 state signing (`signState` and `verifyAndDecodeState`) to prevent request forgery across callbacks. When unauthenticated requests occur, connect links can be dynamically minted to prompt tenant authorization via UI overlays or CLI-driven loopback flows.

For full details on `packages/corsair/oauth`, core management handlers, state validation, and React connect clients, see **[OAuth Flows, Connect Links & Management API](#3.3)**.

Sources: [packages/corsair/core/auth/state.ts:11-89](), [packages/corsair/tests/connect-link.test.ts:1-41]()

---

