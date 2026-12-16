<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 2 Projects & Workspaces · fetched 2026-11-12 -->

# Projects & Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README.md
- docs/runtime.md
- src/daemon/asset-metadata.ts
- src/daemon/plugin-values.ts
- src/daemon/projects.ts
- src/daemon/workspace.ts
- src/renderer/playtest.tsx
- test/project-plugins.test.ts
- test/projects.test.ts
- test/workspace.test.ts

</details>



## Purpose and Scope

This page provides a high-level overview of the project lifecycle, metadata storage, workspace path resolutions, file browsing capabilities, and archive management within OhMyGame. Projects serve as the core containers for coding agents, asset canvases, playable web stories, and local game runtimes. 

As a parent page, this document outlines the overarching architecture of project management and workspace organization. For detailed technical specifications, implementation internals, and API routes, refer to the child pages:
- [ProjectManager & Workspace Storage](#2.1) — ProjectManager persistence, `.ohmygame` layout, settings sources, workspace file APIs, asset metadata, and git integration.
- [Project Creation, Types & Templates](#2.2) — Create dialog, prompt creator, project types, bundled examples, archive import/export, and covers.
- [Checkpoints, Undo & Turn Changes](#2.3) — Checkpoint store, object storage, routes, restore flows, and turn-change diff UI.

---

## Big Picture: Project Lifecycles & Workspace Layouts

OhMyGame stores projects locally within the daemon's data directory or user-selected custom locations [src/daemon/projects.ts:106-126](). Each project instance contains an isolated filesystem workspace augmented by internal configuration files and metadata stores.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserProjectCreation"] --> B["WorkspaceFolderSelection"]
    B --> C["AssetGenerationAndStorage"]
  end
  subgraph "CodeEntitySpace"
    D["ProjectManager"] --> E["projects.ts"]
    E --> F["WorkspaceStorage"]
    F --> G["workspace.ts"]
    F --> H["asset-metadata.ts"]
  end
  A --> D
  B --> F
  C --> H
```
*Sources: [src/daemon/projects.ts:106-126](), [src/daemon/workspace.ts:16-38](), [src/daemon/asset-metadata.ts:19-21]()*

---

## Sub-Topics Overview

### 1. ProjectManager & Workspace Storage
The `ProjectManager` class orchestrates project persistence, state tracking, and workspace operations [src/daemon/projects.ts:106-126](). Workspaces maintain structured directories containing project manifests (`ohmygame.json`), local assets, and an `.ohmygame` hidden directory for internal state, asset previews, and prompt records [src/daemon/asset-metadata.ts:19-21](). Workspace file APIs safely list, read, and inspect project directories while filtering out excluded system folders like `.git` and `node_modules` [src/daemon/workspace.ts:16-38]().

For deep technical details on persistence queues, layout migration, and file API mechanics, see [ProjectManager & Workspace Storage](#2.1).

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    I["ProjectFilesystemInspection"] --> J["AssetMetadataSync"]
  end
  subgraph "CodeEntitySpace"
    K["listWorkspaceFiles"] --> L["workspace.ts"]
    M["readAssetMetadata"] --> N["asset-metadata.ts"]
    O["ProjectManager"] --> P["projects.ts"]
  end
  I --> K
  J --> M
  K --> O
```
*Sources: [src/daemon/workspace.ts:16-38](), [src/daemon/asset-metadata.ts:19-21](), [src/daemon/projects.ts:106-126]()*

### 2. Project Creation, Types & Templates
Projects support multiple structural archetypes ranging from general-purpose game directories to specialized engine integrations (e.g., Godot, Web Stories, Asset Canvases). The creation flow manages automatic title generation, custom template instantiation, and bundled example cloning [src/daemon/projects.ts:106-126](). Project files define engine types and pinned plugin constraints [src/daemon/project-plugins.ts:140-178]().

For comprehensive documentation on project dialogs, import/export archives, and template structures, see [Project Creation, Types & Templates](#2.2).

*Sources: [src/daemon/projects.ts:106-126](), [src/daemon/project-plugins.ts:140-178]()*

### 3. Checkpoints, Undo & Turn Changes
To support iterative game design and agentic coding workflows, OhMyGame incorporates versioned checkpointing within workspaces. This allows users to review turn-by-turn modifications, revert unwanted changes, inspect object storage differentials, and manage state rollback flows cleanly.

For information on checkpoint stores, object storage routes, and the turn-change diff UI, see [Checkpoints, Undo & Turn Changes](#2.3).

---

