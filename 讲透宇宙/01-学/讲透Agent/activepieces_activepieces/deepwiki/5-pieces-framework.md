<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 5 Pieces Framework · fetched 2026-11-13 -->

# Pieces Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [packages/pieces/community/aiprise/package.json](packages/pieces/community/aiprise/package.json)
- [packages/pieces/community/aiprise/src/index.ts](packages/pieces/community/aiprise/src/index.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts](packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts)
- [packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts](packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/pieces/framework/package.json](packages/pieces/framework/package.json)
- [packages/pieces/framework/src/lib/action/action.ts](packages/pieces/framework/src/lib/action/action.ts)
- [packages/pieces/framework/src/lib/context/versioning.ts](packages/pieces/framework/src/lib/context/versioning.ts)
- [packages/pieces/framework/src/lib/piece-metadata.ts](packages/pieces/framework/src/lib/piece-metadata.ts)
- [packages/pieces/framework/src/lib/piece.ts](packages/pieces/framework/src/lib/piece.ts)
- [packages/pieces/framework/src/lib/trigger/trigger.ts](packages/pieces/framework/src/lib/trigger/trigger.ts)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)

</details>



The Pieces Framework is Activepieces' type-safe TypeScript plugin system that enables extensible integrations with external services. It provides a standardized API for defining authentication schemes, actions (steps that execute operations), and triggers (events that start flows). The framework supports hundreds of community-contributed pieces published as independent npm packages, allowing them to be versioned, distributed, and updated independently of the core platform [README.md:63-65]().

**Scope**: This page provides a high-level overview of the pieces plugin architecture, core APIs (`createPiece`, `createAction`, `createTrigger`), metadata, and installation/sync services. For deep technical details, see the child pages below:
- **Creating Custom Pieces** ([Creating Custom Pieces](#5.1)) — CLI commands, TypeScript implementation, building, publishing, and validation scripts.
- **Authentication and Connection Management** ([Authentication and Connection Management](#5.2)) — `PieceAuth` types (`SecretText`, `OAuth2`, `CustomAuth`), validation, and credential storage.
- **Action and Trigger Types** ([Action and Trigger Types](#5.3)) — Property types, action execution context, and trigger hooks (`onEnable`, `onDisable`, `run`).
- **AI Integration** ([AI Integration](#5.4)) — AI SDK integration, provider strategies, model tiers, and MCP support.
- **Notable Community Pieces** ([Notable Community Pieces](#5.5)) — Real-world patterns from Slack, Google Sheets, Stripe, and other core integrations.

---

## Architecture Overview

The pieces framework acts as an abstraction layer between the flow execution engine and external APIs. Pieces are structured TypeScript packages that declare metadata, authentication requirements, input properties, and execution handlers.

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual integration components to their corresponding TypeScript class and function implementations within the framework codebase.

```mermaid
graph TB
    subgraph "Piece Definition Space"
        PieceDef["createPiece()<br/>(packages/pieces/framework/src/lib/piece.ts)"]
        Auth["PieceAuthProperty<br/>(packages/pieces/framework/src/lib/property/authentication.ts)"]
        Actions["createAction()<br/>(packages/pieces/framework/src/lib/action/action.ts)"]
        Triggers["createTrigger()<br/>(packages/pieces/framework/src/lib/trigger/trigger.ts)"]
    end
    
    subgraph "Framework Package"
        Framework["@activepieces/pieces-framework<br/>(packages/pieces/framework/package.json)"]
        Types["PieceMetadataModel<br/>(packages/pieces/framework/src/lib/piece-metadata.ts)"]
    end
    
    subgraph "Runtime & Installation Services"
        InstallService["pieceInstallService<br/>(packages/server/api/src/app/pieces/piece-install-service.ts)"]
        ExecutionContext["ActionContext / TriggerContext"]
    end
    
    PieceDef --> Framework
    Auth --> Framework
    Actions --> Framework
    Triggers --> Framework
    
    Framework --> Types
    InstallService --> ExecutionContext
```

**Sources**: [packages/pieces/framework/src/lib/piece.ts:78-103](), [packages/pieces/framework/src/lib/piece-metadata.ts:13-29](), [packages/pieces/framework/src/lib/action/action.ts:71-100](), [packages/pieces/framework/src/lib/trigger/trigger.ts:122-151](), [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]()

---

## Core APIs and Abstractions

The framework exposes a set of core builder functions to define pieces in a type-safe manner:

1. **`createPiece`**: Initializes a piece container specifying display metadata, authentication schemas, categories, authors, and arrays of actions and triggers [packages/pieces/framework/src/lib/piece.ts:78-103]().
2. **`createAction`**: Defines an executable unit of work with input properties, error-handling configurations, and a `run` handler [packages/pieces/framework/src/lib/action/action.ts:71-100]().
3. **`createTrigger`**: Defines event-driven or polling triggers, registering lifecycle hooks such as `onEnable`, `onDisable`, and `run` [packages/pieces/framework/src/lib/trigger/trigger.ts:122-151]().

---

## Piece Installation and Synchronization

Pieces can be loaded from official registries or installed dynamically as custom archives via the backend service layer [packages/server/api/src/app/pieces/piece-install-service.ts:13-62](). The `pieceInstallService` manages uploading piece archives, extracting metadata via isolated worker job executions (`WorkerJobType.EXECUTE_EXTRACT_PIECE_INFORMATION`), and registering metadata into the database [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]().

**Sources**: [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]()

---

## Child Pages & Detailed Topics

- **[Creating Custom Pieces](#5.1)**: Step-by-step guide for piece development, CLI commands, building, and publishing workflows.
- **[Authentication and Connection Management](#5.2)**: Details on `PieceAuth` types (`SecretText`, `OAuth2`, `CustomAuth`) and credential storage.
- **[Action and Trigger Types](#5.3)**: Property types, action execution context, and trigger strategies (`POLLING` vs `WEBHOOK`).
- **[AI Integration](#5.4)**: AI SDK integration, model tiers, and Model Context Protocol (MCP) support.
- **[Notable Community Pieces](#5.5)**: Survey of heavily-maintained community pieces illustrating real-world integration patterns.

**Sources**: [README.md:51-67]()

---

