<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 14 Mobile Application (iOS) · fetched 2026-11-19 -->

# Mobile Application (iOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/docs/content/docs/developers/contributing.ja.mdx](apps/docs/content/docs/developers/contributing.ja.mdx)
- [apps/docs/content/docs/developers/contributing.ko.mdx](apps/docs/content/docs/developers/contributing.ko.mdx)
- [apps/docs/content/docs/developers/contributing.mdx](apps/docs/content/docs/developers/contributing.mdx)
- [apps/docs/content/docs/developers/contributing.zh.mdx](apps/docs/content/docs/developers/contributing.zh.mdx)
- [apps/docs/content/docs/developers/conventions.ja.mdx](apps/docs/content/docs/developers/conventions.ja.mdx)
- [apps/docs/content/docs/developers/conventions.ko.mdx](apps/docs/content/docs/developers/conventions.ko.mdx)
- [apps/docs/content/docs/developers/conventions.mdx](apps/docs/content/docs/developers/conventions.mdx)
- [apps/docs/content/docs/developers/conventions.zh.mdx](apps/docs/content/docs/developers/conventions.zh.mdx)
- [apps/mobile/CLAUDE.md](apps/mobile/CLAUDE.md)
- [apps/mobile/data/realtime/chat-ws-updaters.ts](apps/mobile/data/realtime/chat-ws-updaters.ts)
- [apps/mobile/data/schemas.ts](apps/mobile/data/schemas.ts)
- [apps/mobile/docs/markdown-rendering-adr.md](apps/mobile/docs/markdown-rendering-adr.md)
- [apps/mobile/lib/markdown/code-block.tsx](apps/mobile/lib/markdown/code-block.tsx)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/ios-run.sh](apps/mobile/scripts/ios-run.sh)
- [apps/mobile/scripts/ios-run.test.sh](apps/mobile/scripts/ios-run.test.sh)
- [apps/mobile/vitest.config.ts](apps/mobile/vitest.config.ts)
- [packages/core/chat/queries.test.ts](packages/core/chat/queries.test.ts)
- [packages/core/chat/queries.ts](packages/core/chat/queries.ts)
- [packages/core/realtime/use-realtime-sync-task-messages.test.tsx](packages/core/realtime/use-realtime-sync-task-messages.test.tsx)
- [packages/views/common/task-transcript/transcript-button.test.tsx](packages/views/common/task-transcript/transcript-button.test.tsx)
- [packages/views/common/task-transcript/transcript-button.tsx](packages/views/common/task-transcript/transcript-button.tsx)
- [packages/views/issues/components/inline-comment-run.focus.test.tsx](packages/views/issues/components/inline-comment-run.focus.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.focus.test.tsx](packages/views/issues/components/issue-agent-header-chip.focus.test.tsx)

</details>



The Multica mobile application for iOS provides a native experience for managing projects and interacting with AI agents on the go. Built with **Expo** and **React Native**, it offers a dedicated client that prioritizes mobile-specific interactions while maintaining functional parity with its web and desktop counterparts [apps/mobile/package.json:46-72]().

This page provides a high-level overview of the iOS application's architecture, its relationship to other Multica clients, and how it leverages shared types while maintaining an independent data layer and UI.

For deep technical details, see the child pages:
- [Mobile Architecture and Data Layer](#14.1) — Expo Router `app/` structure, `apps/mobile/data` (schemas, queries, realtime updaters), API client, auth/workspace stores, secure storage, and import rules.
- [Mobile Screens and Components](#14.2) — Mobile screens (workspace selection, issues, projects, chat, inbox, settings), iOS-native components, tab navigation, and parity rules.

---

## Relationship to Web and Desktop Applications

The iOS application is a distinct React Native codebase rather than a wrapper around the web frontend. This separation allows for platform-specific optimizations and UI patterns suitable for touch interfaces.

The monorepo enforces strict package boundaries where mobile owns its UI, state, hooks, providers, i18n, build, and release processes [AGENTS.md:21](). It shares only types and pure functions from `@multica/core` [apps/docs/content/docs/developers/conventions.mdx:38-41](). The main repository manages mobile development through specific scripts in `apps/mobile/package.json` [apps/mobile/package.json:6-21]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MobileClient["Mobile Client (iOS)"]
        IndependentDataLayer["Independent Data Layer"]
        TypeSharingRules["Type Sharing Rules"]
        SharedCore["Shared Core Logic"]

        MobileClient --> IndependentDataLayer
        MobileClient --> TypeSharingRules
        TypeSharingRules --> SharedCore
    end

    subgraph "Code Entity Space"
        subgraph "apps/mobile"
            MobilePackageJson["apps/mobile/package.json"]
            ExpoRouterEntry["expo-router/entry"]
            MobileSchemasFile["apps/mobile/data/schemas.ts"]
            MobileApiHelpers["Mobile API Client/Queries"]
            MobileRealtimeUpdaters["apps/mobile/data/realtime/chat-ws-updaters.ts"]
        end
        subgraph "packages/core"
            CoreTypes["@multica/core/types"]
            CoreApiSchemas["@multica/core/api/schemas"]
            CoreChatQueries["@multica/core/chat/queries"]
        end

        MobilePackageJson -- "Entry Point" --> ExpoRouterEntry
        MobileSchemasFile -- "Defines Schemas" --> MobileApiHelpers
        MobileApiHelpers -- "Uses" --> MobileSchemasFile
        MobileRealtimeUpdaters -- "Patches Cache" --> MobileApiHelpers
        MobileSchemasFile -- "Imports Types From" --> CoreTypes
        CoreApiSchemas -- "Defines Shared Schemas" --> CoreTypes
        CoreChatQueries -- "Defines Query Keys" --> CoreTypes
        CoreTypes -- "Shared Types" --> MobileSchemasFile
    end

    classDef default stroke:#333,stroke-width:2px;
```
Sources:
- [apps/mobile/package.json:5-21]()
- [apps/mobile/data/schemas.ts:1-67]()
- [AGENTS.md:21]()
- [apps/docs/content/docs/developers/conventions.mdx:38-41]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]()

---

## Independent Data Layer and Schemas

To ensure optimal performance and responsiveness on mobile, the iOS application implements its own data layer in `apps/mobile/data/`. This layer handles API requests, local state management, and backend synchronization using lenient Zod schemas to protect against wire drift [apps/mobile/data/schemas.ts:1-11]().

For example, `AttachmentSchema` [apps/mobile/data/schemas.ts:51-67]() and `CommentSchema` [apps/mobile/data/schemas.ts:79-97]() define localized validation rules with graceful fallback defaults, ensuring that malformed payloads do not crash mobile screens. This approach aligns with the "Parse, don't cast" rule for API response compatibility [AGENTS.md:67-67]().

Sources:
- [apps/mobile/data/schemas.ts:1-97]()
- [AGENTS.md:67-67]()

---

## Sharing Only Types from `@multica/core`

The `@multica/core` package serves as a central repository for shared business logic, but mobile selectively imports only types and pure functions [apps/docs/content/docs/developers/conventions.mdx:38-41](). Mobile code must not import web/desktop React pages, stores, or platform implementations [apps/docs/content/docs/developers/conventions.mdx:38-41]().

### Entity Type Consistency
Mobile utilizes TypeScript interfaces for core entities defined in `@multica/core/types`:
- **Issue Schema**: `IssueSchema` [apps/mobile/data/schemas.ts:42]()
- **AgentTask**: `AgentTask` [apps/mobile/data/schemas.ts:18]()
- **Chat Query Options**: `chatKeys` [packages/core/chat/queries.ts:33-69]()

Sources:
- [apps/mobile/data/schemas.ts:18]()
- [apps/mobile/data/schemas.ts:42]()
- [packages/core/chat/queries.ts:33-69]()
- [apps/docs/content/docs/developers/conventions.mdx:38-41]()

---

## Data Synchronization and Real-time Updaters

The mobile application handles real-time updates through dedicated WebSocket updaters that reconcile incoming events with local client caches, matching patterns established in core query managers [packages/core/chat/queries.ts:33-69]() and mobile data handlers [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]().

```mermaid
graph TD
    subgraph "Backend Realtime Hub"
        RealtimeHub["server/pkg/protocol/events.go"] --> WSEventStream[WebSocket Event Stream]
    end

    subgraph "Mobile Client Tier"
        MobileWSClient[Mobile WebSocket Client]
        MobileWSUpdaters["apps/mobile/data/realtime/chat-ws-updaters.ts"]
        MobileQueryClient["@tanstack/react-query"]
        NativeScreens["Mobile UI Components"]

        WSEventStream --> MobileWSClient
        MobileWSClient --> MobileWSUpdaters
        MobileWSUpdaters -- "Patches Cache" --> MobileQueryClient
        MobileQueryClient -- "Provides Data To" --> NativeScreens
    end

    classDef default stroke:#333,stroke-width:2px;
```
Sources:
- [packages/core/chat/queries.ts:33-69]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]()

---

## Child Pages

For detailed architectural specifications, implementation guides, and component inventories, refer to the child pages:
1. **[Mobile Architecture and Data Layer](#14.1)** — Expo Router structure, data layer schemas, API integration, auth stores, and secure storage rules.
2. **[Mobile Screens and Components](#14.2)** — Mobile views, navigation, editor/markdown rendering, and platform parity guidelines.

Sources:
- [apps/mobile/package.json:1-93]()
- [apps/mobile/data/schemas.ts:1-50]()

---

