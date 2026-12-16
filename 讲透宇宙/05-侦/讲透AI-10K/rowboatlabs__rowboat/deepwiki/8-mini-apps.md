<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 8 Mini Apps · fetched 2026-11-19 -->

# Mini Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/apps/app-detail.tsx](apps/x/apps/renderer/src/components/apps/app-detail.tsx)
- [apps/x/apps/renderer/src/components/apps/app-frame.tsx](apps/x/apps/renderer/src/components/apps/app-frame.tsx)
- [apps/x/apps/renderer/src/components/apps/apps-view.tsx](apps/x/apps/renderer/src/components/apps/apps-view.tsx)
- [apps/x/apps/renderer/src/components/apps/card-theme.ts](apps/x/apps/renderer/src/components/apps/card-theme.ts)
- [apps/x/apps/renderer/src/components/apps/catalog.tsx](apps/x/apps/renderer/src/components/apps/catalog.tsx)
- [apps/x/apps/renderer/src/lib/pinned-apps.ts](apps/x/apps/renderer/src/lib/pinned-apps.ts)
- [apps/x/packages/core/src/analytics/use_case.ts](apps/x/packages/core/src/analytics/use_case.ts)
- [apps/x/packages/core/src/apps/agents.ts](apps/x/packages/core/src/apps/agents.ts)
- [apps/x/packages/core/src/apps/host-api.ts](apps/x/packages/core/src/apps/host-api.ts)
- [apps/x/packages/core/src/apps/server.ts](apps/x/packages/core/src/apps/server.ts)
- [apps/x/packages/core/src/apps/stars.ts](apps/x/packages/core/src/apps/stars.ts)
- [apps/x/packages/core/src/background-tasks/fileops.ts](apps/x/packages/core/src/background-tasks/fileops.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts)
- [apps/x/packages/shared/src/background-task.ts](apps/x/packages/shared/src/background-task.ts)
- [apps/x/packages/shared/src/rowboat-app.ts](apps/x/packages/shared/src/rowboat-app.ts)

</details>



This section provides a high-level overview of the **Rowboat Mini Apps** framework — a powerful feature set enabling app hosting, a centralized app catalog, app packaging, and publishing workflows within Rowboat. The Mini Apps infrastructure lets users seamlessly install, run, and manage lightweight web-based apps in isolated browser contexts, with secure host APIs and flexible background agent integration.

---

## Overview

Rowboat Mini Apps are self-contained, local-first web apps that run inside Rowboat's Electron environment but on isolated origins, providing both security and flexibility. Each Mini App consists of a **manifest** describing its identity, capabilities, agents, and data contracts, plus a static web bundle served by an internal apps HTTP server.

The key components of the Mini Apps framework are:

- **Apps Server:** Serves app bundles from unique origins based on an app slug, enables live-reload on changes, and exposes a versioned host API under a secure subpath (`/_rowboat/*`) for capabilities such as invoking tools, LLMs, voice, and copilot runs.
- **App Runtime and Host API:** A contract allowing Mini Apps to coordinate with Rowboat's core services securely, gate capabilities, and enable interactive tooling.
- **App Agents:** Background tasks bundled with apps that run scheduled or event-driven work, keeping app data fresh or performing computations using user-connected accounts and AI models.
- **App Catalog and Publishing:** A registry-driven catalog UI within Rowboat where users discover, install, pin, and star apps. Publishing uses GitHub-authenticated workflows and manages releases, versions, and updates.

Together, these pieces create a robust platform for creating, distributing, and running extensible AI-powered applications inside Rowboat.

For technical details, see the child pages:

- [App Runtime and Host API](#8.1) — Apps server internals, host API endpoints, app agent management, app frame sandboxing, and app navigation skills.
- [App Catalog and Publishing](#8.2) — Apps home view, catalog UI, cards, starring/pinning apps, the packager, registry records, and the GitHub publishing flow.

---

## 8.1 App Runtime and Host API

Mini Apps run in a dedicated Express server in the Rowboat main process, listening on localhost and routing requests by the hostname pattern `<slug>.apps.localhost` to the matching app's bundle and APIs. The server securely serves static assets from each app's `dist/` folder, enforcing path and symlink confinement to prevent escapes.

The app server also implements:

- **Server-Sent Events (SSE)** for live reload triggered by file changes in apps, queued and debounced per app slug and area.
- A comprehensive **host API** under the path `/_rowboat/*` that exposes rowboat core capabilities selectively filtered by the app manifest's declared capabilities.
- Strong validation and capability gating before routing requests to LLM generation, voice synthesis and transcription, copilot agent runs, Composio tools, and fetch proxying.

Apps run inside isolated iframes without sandboxing attributes because the per-app unique origin provides the security boundary.

Mini Apps can host bundled **background agents** defined via YAML files under `agents/`. These agents materialize as disabled background tasks linked to the app lifecycle and can be enabled to perform scheduled or triggered work with AI models and connected accounts. Background agents update their configuration on app updates without losing runtime state or history.

The internal app server lifecycle, request handling, path confinement, and SSE-based reloading mechanism are implemented in `apps/x/packages/core/src/apps/server.ts`.

**Diagram: Mini Apps Runtime - Mapping Natural Language to Code Entities**

```mermaid
flowchart TD
    NL1["Mini Apps Server"] -->|Serves apps via| CE1[server: Server (apps/server.ts)]
    CE1 -->|Uses| CE2[Express app routing by Host header]
    CE2 -->|Serves static files from| CE3[<slug>/dist/ folder]
    CE2 -->|Host API under| CE4["/_rowboat/*" routes]
    CE4 -->|Handles| CE5[LLM Generation, Voice TTS/ASR, Copilot runs, Composio Tools, Proxy]
    CE1 -->|Watches filesystem with| CE6[chokidar FSWatcher for reload]
    CE7["Background Agents"] -->|Materialized as bg-tasks| CE8[AppAgents sync in agents.ts]
    CE8 --> CE9[Disabled by default; activated by user]
    CE4 -->|Capability gate| CE10[checkCapability(manifest, capability)]
```

Sources: `apps/x/packages/core/src/apps/server.ts:1-173`, `apps/x/packages/core/src/apps/agents.ts:1-168`, `apps/x/packages/core/src/apps/host-api.ts:1-150`

---

## 8.2 App Catalog and Publishing

Within the Rowboat Electron renderer process, the **Apps view** shows a user-facing interface for managing Mini Apps:

- Displays **My Apps** grid with installed or pinned apps.
- Provides a **Catalog tab** that searches the central registry of published apps and supports installing from URL or the official catalog.
- Cards present the app's name, description, icon, version, and details such as capabilities and bundled agents.
- Allows users to **pin** favorite apps and star apps (which stars the corresponding GitHub repo) to influence catalog ranking.
- Supports live updates, rollbacks, uninstall/delete operations, and enabling/disabling background agents from the app detail panel.
- Publishing flows authenticated with GitHub let users publish their apps as releases into the central registry, with multi-step resumable workflows and version validation.

The main renderer components:

- `AppsView` manages tabs and navigation between the apps grid and catalog.
- `CatalogTab` facilitates catalog search, app install flow with disclosure dialogs listing capabilities and bundled agents, and legacy compatibility warnings.
- `AppFrame` hosts the full-height iframe of the running app on its unique origin and provides navigation controls like reload and open-in-browser.
- `AppDetail` shows manifest info, publishing state, bundled agent toggles, update/rollback actions, and uninstall/delete buttons.
  
User actions in the UI invoke main process IPC handlers for app lifecycle and publishing commands.

**Diagram: Mini Apps Catalog - UI Components to Code Entities**

```mermaid
flowchart TD
    UI1["Apps View (My Apps + Catalog)"] --> CE1[AppsView & CatalogTab (renderer)]
    CE1 -->|Installs apps| CE2[apps:x core IPC handlers (apps/get, apps:list, apps:update)]
    UI1 -->|Opens app| CE3[AppFrame (iframe @ app.origin)]
    UI1 -->|Views details| CE4[AppDetail panel]
    CE4 -->|Toggle agents| CE5[bg-task:patch & bg-task:get]
    CE4 -->|Publish| CE6[PublishDialog & GitHub-auth workflows]
    CE1 -->|Star/unstar apps| CE7[apps/core/stars.ts GitHub API integration]
```

Sources:  
`apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-99`  
`apps/x/apps/renderer/src/components/apps/catalog.tsx:1-145`  
`apps/x/apps/renderer/src/components/apps/app-frame.tsx:1-159`  
`apps/x/apps/renderer/src/components/apps/app-detail.tsx:1-165`  
`apps/x/packages/core/src/apps/stars.ts:1-108`

---

## Mini Apps Framework Architecture

To understand the relations between Mini Apps conceptual spaces and critical code entities:

**Diagram: Natural Language "Mini Apps" Concepts to Code Modules**

```mermaid
graph LR
    NL_Bundle["App bundle (rowboat-app.json, dist/, agents/)"] --> CM_Manifest["RowboatAppManifestSchema\n(@x/shared/src/rowboat-app.ts)"]
    NL_Server["Internal HTTP apps server"] --> CM_Server["apps/core/src/apps/server.ts"]
    NL_HostAPI["/_rowboat host API"] --> CM_HostAPI["apps/core/src/apps/host-api.ts"]
    NL_Agents["Background agents (bundled)"] --> CM_Agents["apps/core/src/apps/agents.ts"]
    NL_Catalog["App catalog UI"] --> CM_CatalogUI["apps/renderer/src/components/apps/*.tsx"]
    NL_Publish["Publishing workflow"] --> CM_Stars["apps/core/src/apps/stars.ts"]
```

---

## Summary

The Mini Apps subsystem:

- Runs web apps locally on isolated origins using a dedicated apps server.
- Protects host APIs via capability entitlements declared in each app's manifest.
- Supports bundled background agents to automate tasks, with safe lifecycle management.
- Provides a rich user experience for discovering, installing, launching, and managing apps and their bundled bots.
- Integrates GitHub for publishing and starring, fostering an ecosystem of community-contributed AI assistants and tools.

For implementation details, refer to the following child pages:

- [App Runtime and Host API](#8.1)
- [App Catalog and Publishing](#8.2)

---

# References

- Apps server and routing: `apps/x/packages/core/src/apps/server.ts:1-173`
- Bundled background agents lifecycle: `apps/x/packages/core/src/apps/agents.ts:1-168`
- Host API capability gates and endpoints: `apps/x/packages/core/src/apps/host-api.ts:1-150`
- Renderer apps UI components:  
  `apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-99`  
  `apps/x/apps/renderer/src/components/apps/catalog.tsx:1-145`  
  `apps/x/apps/renderer/src/components/apps/app-frame.tsx:1-159`  
  `apps/x/apps/renderer/src/components/apps/app-detail.tsx:1-165`
- GitHub stars integration for publishing: `apps/x/packages/core/src/apps/stars.ts:1-108`
- App manifest schemas: `apps/x/packages/shared/src/rowboat-app.ts:1-114`

---

