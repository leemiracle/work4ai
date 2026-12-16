<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 3 Browser Entry (Creative Workbenches) · fetched 2026-11-12 -->

# Browser Entry (Creative Workbenches)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE.md
- packages/dsh-plugin/src/client/index.tsx
- packages/dsh-plugin/src/client/plugin.css
- packages/dsh-plugin/src/client/raw.d.ts
- packages/dsh-plugin/src/client/workbench-ui.ts

</details>



## Purpose and Scope

The Browser Entry component provides the client-side creative workbenches for the `@oh-story/dsh` Cordis plugin [docs/ARCHITECTURE.md:41-47](). It leverages DeepSeek Harness (DSH) client extension slots (`shell.overlay` and `tool.call.toolview`) to render interactive multi-column writing, game production, and video recap surfaces directly within the chat session UI [docs/ARCHITECTURE.md:43-49](). 

This page serves as a high-level overview of the browser architecture, state management, and the four integrated workbenches. For deeper implementation details, refer to the linked child pages.

```mermaid
graph TD
  A["Client Module oh-story"] -->|injects slots| B["DSH Client UI Framework"]
  B -->|registers overlay| C["shell.overlay oh-story.workspace"]
  B -->|registers toolview| D["tool.call.toolview oh_story_role"]
  C --> E["packages/dsh-plugin/src/client/index.tsx"]
  E --> F["workbench-presence.js"]
  E --> G["file-tree.js"]
  E --> H["drama-production-view.js"]
  E --> I["video-studio.js"]
```
Sources: `docs/ARCHITECTURE.md:41-49`, `packages/dsh-plugin/src/client/index.tsx:1-66`

---

## 3.1 Layout Takeover and Workbench Presence

The browser entry does not unconditionally take over the DSH conversation layout. It evaluates whether the current session's workspace contains active creative assets (such as creative files, game projects, or video projects) via `hasCreativeProject()` [packages/dsh-plugin/src/client/index.tsx:49-55](). If no creative work is detected, the plugin remains dormant and DSH renders its standard interface [docs/ARCHITECTURE.md:50-51]().

Creators can override workspace detection or toggle between collapsed and expanded modes using the floating launcher [packages/dsh-plugin/src/client/plugin.css:25-48](). Preferences are persisted per workspace in browser storage (`workbenchPreferenceStorage`) [packages/dsh-plugin/src/client/index.tsx:48-55](). When active, the bridge portals its workbench into the stable `conversation.session` layout seam, transforming the scroll host into a multi-column writing surface or focused studio [docs/ARCHITECTURE.md:52-53]().

For detailed implementation, see [Layout Takeover and Workbench Presence](#3.1).

Sources: `docs/ARCHITECTURE.md:41-53`, `packages/dsh-plugin/src/client/index.tsx:48-55`, `packages/dsh-plugin/src/client/plugin.css:21-48`

---

## 3.2 File Tree, Activity Following and Previews

The workspace file tree is constructed dynamically via `buildFileTree()` [packages/dsh-plugin/src/client/index.tsx:25]() to map project files and directories. The browser entry monitors agent activity streams (`fileMutations`, `latestSettledMutation`, `mutatingCallIds`) to follow file edits made during agent execution [packages/dsh-plugin/src/client/index.tsx:14-24]().

Selected files are rendered through specialized preview components, including `MarkdownPreview` and `JsonlPreview` [packages/dsh-plugin/src/client/index.tsx:26-27](), providing syntax-highlighted views and real-time buffer synchronization against disk state.

For detailed implementation, see [File Tree, Activity Following and Previews](#3.2).

Sources: `packages/dsh-plugin/src/client/index.tsx:14-28`

---

## 3.3 Drama Production Workbench

The drama production workbench provides a specialized projection and production interface for short-drama projects (`short-drama/v1`) [packages/dsh-plugin/src/client/index.tsx:28-35](). It parses creator-first Markdown documents into disposable data structures (`parseEpisodeProduction`) and renders interactive production cards, asset selectors, and timeline tools via `DramaProductionView` [packages/dsh-plugin/src/client/index.tsx:33-36]().

Production intents are dispatched through the official `ConversationController` using the side-effect-free `oh_story_production` tool [packages/dsh-plugin/src/client/index.tsx:37-46](), managing job states (`awaiting_confirmation` to `running`) and queue cancellation.

For detailed implementation, see [Drama Production Workbench](#3.3), which includes:
- [short-drama/v1 Document Projection](#3.3.1)
- [Production Intents, Prompts and Runtime](#3.3.2)

```mermaid
graph TD
  subgraph "Client State Management"
    S["createWorkbenchStore() index.tsx"] -->|manages buffers| B["FileBuffer records"]
    S -->|manages jobs| J["ProductionJob states"]
    S -->|manages workbench mode| W["WorkbenchMode story/game/video"]
  end
  subgraph "Workbench UI Seams"
    W -->|story mode| T["Three-Column Layout plugin.css"]
    W -->|game mode| G["Game Studio plugin.css"]
    W -->|video mode| V["Video Studio plugin.css"]
  end
```
Sources: `packages/dsh-plugin/src/client/index.tsx:114-168`, `packages/dsh-plugin/src/client/plugin.css:52-109`

---

## 3.4 Game Studio and Video Studio

For interactive games and video recaps, the browser entry switches to a focused two-column surface [docs/ARCHITECTURE.md:52-53](). The left region hosts the dedicated studio interface (`VideoStudio` [packages/dsh-plugin/src/client/index.tsx:47]() or game preview iframe), while the right region maintains the official DSH chat session, composer, and tool execution streams.

Previews communicate with host routes via session-scoped endpoints (`endpoint()`) [packages/dsh-plugin/src/client/workbench-ui.ts:23-28](), utilizing digest fingerprinting, explicit version loading, and artifact panels.

For detailed implementation, see [Game Studio and Video Studio](#3.4).

Sources: `docs/ARCHITECTURE.md:52-53`, `packages/dsh-plugin/src/client/index.tsx:47`, `packages/dsh-plugin/src/client/workbench-ui.ts:23-28`

---

