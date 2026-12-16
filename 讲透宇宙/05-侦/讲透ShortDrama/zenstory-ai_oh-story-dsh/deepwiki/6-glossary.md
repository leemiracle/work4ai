<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- docs/ARCHITECTURE.md
- docs/VALIDATION.md
- packages/dsh-plugin/src/index.ts

</details>



This page defines terms specific to the `@oh-story/dsh` codebase, providing explanations, implementation details, and references to relevant code sections.

## DSH (DeepSeek Harness)

DSH refers to the DeepSeek Harness, the underlying platform into which the `@oh-story/dsh` plugin is loaded. It provides core functionalities such as managing workspaces, sessions, agent loops, models, tools, approvals, and conversation history. The plugin extends DSH's capabilities by embedding creative workbenches.
[docs/ARCHITECTURE.md:7-12]()

## Cordis Context/Fiber

Cordis is the dependency injection framework used by DSH.
*   **Context**: Represents the current execution environment within Cordis. Plugins register their contributions (like skill providers, tools, and routes) into this context.
    [packages/dsh-plugin/src/index.ts:1]()
*   **Fiber**: Refers to the mechanism Cordis uses for managing cross-scope service access and the topology of services. `pnpm test:contract` specifically validates these contracts.
    [docs/VALIDATION.md:10-11]()

## Host Entry / Browser Entry

These terms describe the two main components of the `@oh-story/dsh` plugin, corresponding to where their code executes:

*   **Host Entry**: Code that runs on the server-side (the DSH host). It registers various contributions into the Cordis context, such as skill providers, tools, native hooks, and workspace routes.
    [docs/ARCHITECTURE.md:20-40]()
    [packages/dsh-plugin/src/index.ts:41-56]()
*   **Browser Entry**: Code that runs client-side in the user's web browser. It contributes UI elements like the creative workbenches, which are integrated into the DSH conversation interface.
    [docs/ARCHITECTURE.md:41-53]()

## `shell.overlay`

`shell.overlay` is an official DSH extension slot used by the Browser entry of the plugin. It declares the "creative workbench seat," which is the three-column layout for novel/short-drama or two-column layout for game/video, that takes over the DSH conversation UI when creative work is detected.
[docs/ARCHITECTURE.md:47-48]()

## Creator-first Markdown

This refers to the design principle where creative content is authored directly in Markdown files, which serve as the single source of truth for the project. The plugin's workbenches parse and project these Markdown documents. For short-drama, this includes up to five Markdown documents.
[docs/ARCHITECTURE.md:33]()

## `剪辑单.md`

`剪辑单.md` (Jian Ji Dan.md, or "Editing List.md") is a specific Markdown document introduced in Drama Skills 0.7.0. It records which frames of existing footage should be included in the final cut of a short drama. It is *not* considered a sixth creative truth; instead, it records assembly instructions based on the existing five creator-first Markdown documents.
[CHANGELOG.md:18]()
[docs/ARCHITECTURE.md:33]()

## Reference Gate

The "Reference Gate" refers to the mechanism by which the `oh-story` skill suite selectively loads references based on the current phase of a project. This allows for "de-flavoring" (去味) by only executing specific gates.
[CHANGELOG.md:25]()

## Adapter Config

The Adapter Config is a configuration file that specifies the settings for media generation APIs (e.g., GPT Image 2, Seedance, MiniMax H3, MiniMax Music) used in short-drama production. The plugin registers a default, credential-free adapter configuration in a temporary, user-readable directory. This config includes required environment variables for each adapter, which are then passed to the `short-drama-produce` DSH overlay.
[CHANGELOG.md:53-54]()

## Job States (`awaiting_confirmation`, `dispatched_unknown`)

These are states within the job state machine for production tasks, particularly in short-drama.

*   **`awaiting_confirmation`**: A state where a production job has been requested but is pending user confirmation, typically due to cost implications.
    [packages/dsh-plugin/src/browser/workbench/short-drama/production/production-intents.ts:100-100]()
*   **`dispatched_unknown`**: A state indicating that a production job has been dispatched to an external provider, but its final outcome is not yet known or directly observable by the plugin. The plugin handles reconciliation for these jobs.
    [docs/VALIDATION.md:39]()

## QA States (`PINNED`/`UNBOUND`/`STALE`)

These states are related to the quality assurance (QA) process for game adaptations, specifically concerning the digest binding of project assets.

*   **`PINNED`**: The project's digest (a hash or identifier) is bound to a known, verified state.
*   **`UNBOUND`**: The project's digest is not bound to any known state, possibly indicating a new or unverified project.
*   **`STALE`**: The project's digest is bound to a state that is no longer current or has been modified, suggesting the need for re-verification.
    [packages/dsh-plugin/src/host/game-project.ts:100-100]()

## Workbench Presence

Workbench presence refers to how the plugin determines whether to activate and display its creative workbenches. The plugin only claims the conversation layout if the current workspace contains actual creative work (novel, short-drama, game, or video projects). If no creative work is detected, the DSH native layout is preserved. Users can also explicitly override this behavior.
[CHANGELOG.md:46]()
[docs/ARCHITECTURE.md:50-51]()

## Projection

In the context of the short-drama workbench, "projection" refers to the process of parsing the five creator-first Markdown documents and transforming them into a disposable, structured data model. This model includes visual IDs, shot/asset cards, diagnostics for issues like duplicate or unresolved IDs, and supports cross-document navigation and media library indexing.
[docs/ARCHITECTURE.md:17]()
[docs/VALIDATION.md:39]()

## `trustedHosts`

`trustedHosts` is a configuration option for the plugin that specifies a list of hostnames considered trustworthy for media streaming and content serving. This is part of the Host, Origin, and Fetch Metadata trust boundary, ensuring that only approved sources can serve content.
[packages/dsh-plugin/src/index.ts:33]()
[docs/ARCHITECTURE.md:37]()

## Manifest Parity

Manifest parity refers to the integrity check performed on the pinned knowledge assets. Each knowledge package (Oh Story, Drama Skills, NovelToGame, video-recap-skills) includes a `manifest.json` file that lists all bundled files and their SHA256 hashes. "Manifest parity" means that the hashes of the actual files match those recorded in the manifest, ensuring that the assets have not been tampered with or drifted from their upstream sources. The `pnpm assets:check` command verifies this.
[CONTRIBUTING.md:49-50]()
[docs/VALIDATION.md:25]()

## Real Provider Outcomes

These are the possible outcomes observed during the "Real Provider" CI workflow, which tests compatibility with the official DeepSeek model using actual API calls. This workflow is separate from deterministic tests due to its reliance on external services.

*   **`EXECUTED_AND_PASSED`**: The real provider test ran successfully.
*   **`EXECUTED_AND_FAILED`**: The real provider test ran but failed.
*   **`SKIPPED_NO_CREDENTIAL`**: The test was skipped because API credentials (e.g., `DEEPSEEK_API_KEY`) were not configured.
*   **`PREFLIGHT_FAILED`**: Initial checks before running the test failed.
*   **`PROVIDER_JOB_NOT_COMPLETED`**: The provider job was initiated but did not complete.

Only `EXECUTED_AND_PASSED` indicates a successful compatibility observation.
[CONTRIBUTING.md:57-58]()
[docs/VALIDATION.md:13]()

---

### Diagram: Host Entry Contributions

```mermaid
graph TD
    subgraph "DSH Host (Cordis Context)"
        A[oh-story Skill Provider] --> C(skills.registerProvider)
        B[short-drama Skill Provider] --> C
        D[novel-to-game Skill Provider] --> C
        E[video-recap Skill Provider] --> C
        F[oh_story_role Tool] --> G(tools.registerTool)
        H[oh_story_production Tool] --> G
        I[Native Hooks] --> J(registerOhStoryHooks)
        K[Workspace Route] --> L(webServer.registerRoute)
        M[dramaAdapterConfig] --> N(ensureDramaAdapterConfig)
    end

    C -- "packages/dsh-plugin/src/skill-provider.ts" --> P[Skill Providers]
    G -- "packages/dsh-plugin/src/role-tool.ts" --> Q[Role Tooling]
    G -- "packages/dsh-plugin/src/production-tool.ts" --> R[Production Intent Tool]
    J -- "packages/dsh-plugin/src/native-hooks.ts" --> S[Native Hooks]
    L -- "packages/dsh-plugin/src/workspace-route.ts" --> T[Workspace Routes]
    N -- "packages/dsh-plugin/src/drama-adapters.ts" --> U[Drama Adapter Config]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:1px
    style G fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#eee,stroke:#333,stroke-width:1px
    style N fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
[packages/dsh-plugin/src/index.ts:41-56]()
[docs/ARCHITECTURE.md:20-31]()

---

### Diagram: Browser Entry and Workbench Activation

```mermaid
graph TD
    subgraph "DSH Browser UI"
        A[User Interaction] --> B{Workspace Contains Creative Work?}
        B -- "Yes" --> C[shell.overlay]
        B -- "No" --> D[DSH Native Layout]
        C --> E[Creative Workbenches]
        E -- "Novel/Short-drama" --> F[Three-Column Layout]
        E -- "Game/Video" --> G[Two-Column Layout]
        F --> H[File Tree]
        F --> I[Editor]
        F --> J[DSH Chat]
        G --> K[Preview Surface]
        G --> J
        L[Creator Override] --> B
        M[tool.call.toolview] --> N[oh_story_role Invocation View]
    end

    subgraph "Plugin Logic"
        O[detectCreativeProject]
        P[getWorkbenchPreference]
    end

    B -- "packages/dsh-plugin/src/browser/workbench/workbench-presence.ts" --> O
    B -- "packages/dsh-plugin/src/browser/workbench/workbench-presence.ts" --> P
    C -- "packages/dsh-plugin/src/browser/index.ts" --> Q[Browser Entry Point]
    M -- "packages/dsh-plugin/src/browser/tool-view.ts" --> Q

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#eee,stroke:#333,stroke-width:1px
    style P fill:#eee,stroke:#333,stroke-width:1px
    style Q fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
[docs/ARCHITECTURE.md:46-53]()
[CHANGELOG.md:46]()