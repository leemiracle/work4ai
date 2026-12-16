<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



This wiki page defines the high-level codebase-specific terms, domain concepts, and architectural vocabulary used across the ArtCraft repository. ArtCraft is organized as a multi-crate Rust workspace paired with an Nx/React frontend and a pure-Rust native app, communicating with a hosted backend.

Sources: [.claude/rules/api-conventions.md:1-56](), [.claude/rules/code-style.md:1-92]()

---

## Product & Platform Concepts

Product and platform concepts describe user-facing capabilities, asset generation pipelines, and external model integrations. Key terms include the crafting workflow (guiding AI generation via 3D scene blocking and 2D composition rather than raw text alone), media classes (categorizing generated images, videos, and audio), provider priority, and bring-your-own (BYO) account configurations.

For a detailed breakdown of user-visible features, model lists, and the omni API, see [Glossary: Product & Platform Concepts](#7.1).

"Product Concept Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database-Backed Enums"]
        B["API Type Definitions"]
    end

    subgraph "Code Entity Space"
        A --> C["impl_mysql_enum_coders!"]
        B --> D["artcraft_api_defs"]
    end
```
Sources: [.claude/rules/api-conventions.md:41-50]()

---

## API, Data, and Tooling

The API, data, and tooling layer encompasses database-backed enums, Stripe-like prefixed primary key tokens, offline data compilation (`SQLX_OFFLINE`), workspace build optimization (`workspace-hack`), and shared API contract definitions (`artcraft_api_defs`). These components ensure type safety, efficient compilation, and consistent wire formats across Tauri desktop clients, pure-Rust native apps, and web endpoints.

For details on data layers, token structures, and build tooling, see [Glossary: API, Data, and Tooling](#7.2).

"API and Data Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Primary Key Tokens"]
        B["MySQL Queries"]
    end

    subgraph "Code Entity Space"
        A --> C["impl_string_token!"]
        B --> D["mysql_queries"]
    end
```
Sources: [.claude/rules/api-conventions.md:52-56](), [.claude/rules/code-style.md:10-14]()

---

## Editors and Frontend Architecture

Frontend architecture terms cover the Tauri desktop shell (`crates/desktop/artcraft`), the Nx/React frontend (`frontend/`), and the pure-Rust egui native client (`artcraft-native/`). Core concepts include 3D scene blocking (`pagescene`), 2D canvas composition (`pagedraw`), moodboards, promptbox decks, lightboxes, gallery caches, feed stores, and IPC bridges via Tauri commands and events.

For a deep dive into the frontend state management, editor components, and egui shell, see [Glossary: Editors and Frontend Architecture](#7.3).

Sources: [.claude/rules/code-style.md:87-92]()

---

## Glossary Index

| Sub-Glossary | Focus Areas | Implementation / Reference |
|:---|:---|:---|
| **[Glossary: Product & Platform Concepts](#7.1)** | Crafting workflows, media classes, model lists, BYO accounts, omni API. | [.claude/rules/api-conventions.md:41-50]() |
| **[Glossary: API, Data, and Tooling](#7.2)** | Prefixed tokens, database-backed enums, `SQLX_OFFLINE`, `artcraft_api_defs`. | [.claude/rules/api-conventions.md:41-56]() |
| **[Glossary: Editors and Frontend Architecture](#7.3)** | Tauri IPC, `pagescene`, `pagedraw`, promptbox deck, egui shell. | [.claude/rules/code-style.md:87-92]() |

Sources: [.claude/rules/api-conventions.md:41-56](), [.claude/rules/code-style.md:87-92]()

---

