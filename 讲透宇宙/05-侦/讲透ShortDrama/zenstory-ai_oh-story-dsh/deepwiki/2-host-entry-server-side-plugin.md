<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 2 Host Entry (Server-side Plugin) · fetched 2026-11-12 -->

# Host Entry (Server-side Plugin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE.md
- packages/dsh-plugin/cordis.patch.yml
- packages/dsh-plugin/package.json
- packages/dsh-plugin/src/index.ts

</details>



The server-side Host plugin for `@oh-story/dsh` integrates into DeepSeek Harness (DSH) through the Cordis framework context. It registers nine distinct domain contributions that bridge creative writing suites, interactive production tools, asset security, and workspace routing into the core DSH architecture.

The entry point of the host plugin is defined in `packages/dsh-plugin/src/index.ts`, where the main `apply` function configures and registers all skill providers, tools, native lifecycle hooks, and HTTP workspace routes [packages/dsh-plugin/src/index.ts:41-56]().

```mermaid
graph TD
    A["Cordis Context"] --> B["createOhStorySkillProvider"]
    A --> C["createDramaSkillProvider"]
    A --> D["createNovelToGameSkillProvider"]
    A --> E["createVideoRecapSkillProvider"]
    A --> F["registerOhStoryRoleTool"]
    A --> G["registerOhStoryProductionTool"]
    A --> H["registerOhStoryHooks"]
    A --> I["registerWorkspaceRoute"]
    
    B --> J["Skill & Role Subsystems (#2.1)"]
    C --> J
    D --> J
    E --> J
    F --> J
    
    G --> K["Production & Hooks (#2.2)"]
    H --> K
    
    I --> L["Workspace Routes & Trust (#2.3)"]
    I --> M["Project Models (#2.4)"]
```
*Sources: [packages/dsh-plugin/src/index.ts:41-56](), [docs/ARCHITECTURE.md:21-38]()*

---

## Overview of Host Contributions

The nine contributions registered in the Cordis context span four primary functional domains, separating craft definitions, execution guards, and resource routing:

| Contribution Index | Domain / Component | Code Entity & Registration Function |
| --- | --- | --- |
| 1–4 | Skill Providers | `createOhStorySkillProvider()`, `createDramaSkillProvider()`, `createNovelToGameSkillProvider()`, `createVideoRecapSkillProvider()` [packages/dsh-plugin/src/index.ts:44-47]() |
| 5 | Role Tooling | `registerOhStoryRoleTool(context)` [packages/dsh-plugin/src/index.ts:50]() |
| 6 | Reference Reader | `bundledReferenceGuard` / `createOhStoryReferenceTool` [packages/dsh-plugin/src/index.ts:21]() |
| 7 | Production Intent Tool | `registerOhStoryProductionTool(context)` [packages/dsh-plugin/src/index.ts:49]() |
| 8 | Native Lifecycle Hooks | `registerOhStoryHooks(context)` [packages/dsh-plugin/src/index.ts:48]() |
| 9 | Workspace & Media Routes | `registerWorkspaceRoute(context, ...)` [packages/dsh-plugin/src/index.ts:51]() |

*Sources: [packages/dsh-plugin/src/index.ts:44-51](), [docs/ARCHITECTURE.md:21-31]()*

---

## 2.1. Skill and Role Providers

The plugin exposes pinned upstream skill packages covering novel writing (`oh-story`), short-drama production (`short-drama`), novel-to-game adaptations (`novel-to-game`), and video recaps (`video-recap`) [docs/ARCHITECTURE.md:23-26](). At load time, each skill provider prepends a lightweight DSH bridge that adapts upstream platforms to the current session, tools, and UI contexts without modifying raw instructional text [docs/ARCHITECTURE.md:33](). 

Role spawning is managed via `oh_story_role`, which interacts with DSH's native spawn providers while binding subagents to the caller's visible toolset [docs/ARCHITECTURE.md:27](). Shared craft references are safely exposed via the read-only `oh_story_bundled_reference` tool, which enforces strict path containment and protects against tool-shadowing exploits [docs/ARCHITECTURE.md:28,35]().

For deep technical details on asset injection, role spawning policies, and reference path validations, see [Skill and Role Providers](#2.1).

*Sources: [docs/ARCHITECTURE.md:23-36](), [packages/dsh-plugin/src/index.ts:44-47]()*

---

## 2.2. Production Intent Tool and Native Hooks

To manage creative execution securely, the plugin registers the side-effect-free `oh_story_production` UI-intent tool [docs/ARCHITECTURE.md:29](). This tool handles semantic production focus and explicit sequence ordering without mutating layout state directly. Concurrently, `tools/pre-execute` and `tools/post-execute` hooks enforce outline validation and tracking checks during agent turns [docs/ARCHITECTURE.md:30]().

Host environment preflight routines check for Python and `ffmpeg` availability [docs/ARCHITECTURE.md:33], ensuring downstream media renderers (such as drama assembly and zero-dependency subtitle pipelines) have valid execution contexts before job state machine transitions occur.

For implementation specifics regarding job state machines, drama media adapters, and execution guards, see [Production Intent Tool and Native Hooks](#2.2).

*Sources: [docs/ARCHITECTURE.md:29-33](), [packages/dsh-plugin/src/index.ts:48-49]()*

---

## 2.3. Workspace Routes, Media Streaming and Trust Boundary

The server exposes session-scoped creative file routes via `registerWorkspaceRoute`, handling Markdown, text, JSON, and JSONL formats alongside atomic `replaceIfVersion` writes [docs/ARCHITECTURE.md:31,37](). Media assets benefit from extension-allowlisted HTTP byte-range streaming for files located inside the host-visible workspace root, falling back to DSH bounded byte APIs otherwise [docs/ARCHITECTURE.md:37]().

Game and video preview content routes apply strict Content Security Policies (CSP) and iframe origin swapping (translating loopback addresses) to isolate generated scripts from the primary DSH application origin [docs/ARCHITECTURE.md:37-39](). All requests are vetted against a robust Host, Origin, and Fetch-Metadata trust boundary configurable via `trustedHosts` [docs/ARCHITECTURE.md:37].

For detailed routing logic, byte-range handling, and security boundary assertions, see [Workspace Routes, Media Streaming and Trust Boundary](#2.3).

*Sources: [docs/ARCHITECTURE.md:31,37-39](), [packages/dsh-plugin/src/index.ts:51]()*

---

## 2.4. Game and Video Project Models

The host provides dedicated discovery and verification mechanisms for complex creative projects. For game adaptations, it validates project structures under `game-adaptations/<project>`, checking build artifacts (`build/app/index.html`) and enforcing a six-check QA compliance protocol governed by `qa/verification.json` [docs/ARCHITECTURE.md:33]. Digest bindings (`PINNED`, `UNBOUND`, or `STALE`) track asset state consistency [docs/ARCHITECTURE.md:33].

For video recaps, the host scans `video-recaps/<project>` workspaces, leveraging upstream work directories (`work/`) and preserving upstream manifests, phases, and timelines without introducing a secondary agent runtime or project database [docs/ARCHITECTURE.md:33].

For complete specifications on project validation, QA schemas, and digest binding rules, see [Game and Video Project Models](#2.4).

*Sources: [docs/ARCHITECTURE.md:33]*

---

