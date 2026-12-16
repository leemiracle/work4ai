<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 4 Secret Management · fetched 2026-11-16 -->

# Secret Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [packages/api/src/services/secret-service.ts](packages/api/src/services/secret-service.ts)
- [packages/api/src/validations/secret.test.ts](packages/api/src/validations/secret.test.ts)
- [packages/api/src/validations/secret.ts](packages/api/src/validations/secret.ts)

</details>



This page provides a high-level overview of the secret management system in OneCLI, covering how credentials (API keys, tokens) are created, stored securely, encrypted at rest, and injected into matching outbound HTTP requests by the proxy gateway. 

Secrets are organized within workspaces and can be scoped to specific provider types (such as Anthropic and OpenAI) or configured as generic secrets for arbitrary third-party APIs. 

As a parent page, this overview outlines the core concepts. For detailed implementation specifics, refer to the following child pages:
- **Creating Secrets:** For secret creation through the UI and server actions, secret types, API key validation, and scoping, see [Creating Secrets](#4.1).
- **Secret Encryption:** For AES-256-GCM at-rest encryption details, `SECRET_ENCRYPTION_KEY`, and the KMS envelope contract, see [Secret Encryption](#4.2).
- **Injection Configuration:** For host/path patterns, header names, value formats, and request matching rules, see [Injection Configuration](#4.3).

---

## Architecture and Code Entity Mapping

The secret management subsystem bridges user-facing dashboard actions, API control plane validation services, encryption routines, and Rust gateway interception layers.

Title: Secret Management Architecture and Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Secret"]
        IC["Injection Configuration"]
        ENC["Encryption & KMS"]
        VS["Value Source"]
    end

    subgraph "Code Entity Space"
        DB_S["db.secret (Prisma Model)"]
        SVC_S["secret-service.ts"]
        ACT_S["lib/actions/secrets.ts"]
        VAL_S["validations/secret.ts"]
        G_INJ["secret_inject.rs"]
    end

    S --> DB_S
    S --> ACT_S
    IC --> VAL_S
    IC --> G_INJ
    VS --> SVC_S
    ENC --> SVC_S
    ACT_S --> SVC_S
    SVC_S --> DB_S
```

Sources: [packages/api/src/services/secret-service.ts:1-20](), [apps/web/src/lib/actions/secrets.ts:28-45](), [packages/api/src/validations/secret.ts:66-74]()

---

## Creating and Managing Secrets

Secrets are scoped to a `workspaceId` [packages/api/src/services/secret-service.ts:142-159]() and managed via Next.js server actions [apps/web/src/lib/actions/secrets.ts:28-45]() that wrap underlying API services. The UI supports creating Anthropic, OpenAI, and generic secret entries, performing real-time validation checks against provider endpoints where applicable [apps/web/src/lib/actions/secrets.ts:106-181]().

For detailed workflows on secret creation, validation logic, provider-specific handling, and workspace vs. organization scoping, see [Creating Secrets](#4.1).

Sources: [apps/web/src/lib/actions/secrets.ts:28-181](), [packages/api/src/services/secret-service.ts:142-159]()

---

## Secret Encryption and Storage

Inline secret values are encrypted at rest using `AES-256-GCM` governed by the `SECRET_ENCRYPTION_KEY` configuration. Alternatively, secrets can reference external vaults via `opRef` strings where values are resolved dynamically.

Title: Secret Encryption and Storage Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Dashboard Input"]
        VAL["Validation & Scope"]
        ENC["AES-256-GCM Encryption"]
        STORE["Database Storage"]
    end

    subgraph "Code Entity Space"
        ACT["apps/web/src/lib/actions/secrets.ts"]
        SVC["packages/api/src/services/secret-service.ts"]
        CRYPTO["CryptoService / KMS"]
        PRISMA["db.secret (Prisma)"]
    end

    UI --> ACT
    ACT --> SVC
    SVC --> VAL
    VAL --> CRYPTO
    CRYPTO --> ENC
    ENC --> PRISMA
    PRISMA --> STORE
```

For comprehensive details on encryption keys, envelope contracts, and decryption handling across TypeScript and Rust components, see [Secret Encryption](#4.2).

Sources: [packages/api/src/services/secret-service.ts:41-44](), [apps/web/src/lib/actions/secrets.ts:28-45]()

---

## Injection Configuration and Gateway Matching

Once stored, secrets are matched against outbound HTTP traffic by the Rust gateway using host patterns (`hostPattern`), optional path filters (`pathPattern`), and custom injection configuration (`injectionConfig`) [packages/api/src/services/secret-service.ts:142-159](). Secrets can be injected via HTTP headers, query parameters, or URL path templates/regexes [packages/api/src/validations/secret.ts:66-74]().

For deep dives into host/path wildcard rules, header formatting, and request interception mechanics, see [Injection Configuration](#4.3).

Sources: [packages/api/src/services/secret-service.ts:142-159](), [packages/api/src/validations/secret.ts:66-74]()

---

