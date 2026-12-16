<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 6 Output Modes · fetched 2026-11-19 -->

# Output Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/HomeHero.tsx](apps/web/src/components/HomeHero.tsx)
- [apps/web/src/components/HomeView.tsx](apps/web/src/components/HomeView.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/PluginsHomeSection.tsx](apps/web/src/components/PluginsHomeSection.tsx)
- [apps/web/src/components/PluginsView.tsx](apps/web/src/components/PluginsView.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/components/plugins-home/facets.ts](apps/web/src/components/plugins-home/facets.ts)
- [apps/web/src/components/plugins-home/usePluginFacets.ts](apps/web/src/components/plugins-home/usePluginFacets.ts)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/src/styles/home/home-hero.css](apps/web/src/styles/home/home-hero.css)
- [apps/web/src/styles/home/plugins-home.css](apps/web/src/styles/home/plugins-home.css)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/HomeHero.plugin-picker.test.tsx](apps/web/tests/components/HomeHero.plugin-picker.test.tsx)
- [apps/web/tests/components/HomeHero.rail.test.tsx](apps/web/tests/components/HomeHero.rail.test.tsx)
- [apps/web/tests/components/HomeView.community-filter-decouple.test.tsx](apps/web/tests/components/HomeView.community-filter-decouple.test.tsx)
- [apps/web/tests/components/HomeView.media-options.test.tsx](apps/web/tests/components/HomeView.media-options.test.tsx)
- [apps/web/tests/components/HomeView.prefill.test.tsx](apps/web/tests/components/HomeView.prefill.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/PluginsView.test.tsx](apps/web/tests/components/PluginsView.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/components/plugins-home-facets.test.ts](apps/web/tests/components/plugins-home-facets.test.ts)
- [apps/web/tests/components/plugins-home-section.test.tsx](apps/web/tests/components/plugins-home-section.test.tsx)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)

</details>



Open Design (OD) provides distinct user-facing output modes that define the user's experience, the type of inputs requested, and the artifact generation and export pipeline involved. Each skill in the system explicitly declares its mode in the `od.mode` field within its `SKILL.md` frontmatter, which is parsed into the `SkillSummary` type [apps/web/src/types.ts:92-92]().

These modes operate as a bridge from the user's broad natural language intent (Natural Language Space) to precise system behavior, comprising structured prompt stacks, skill execution, and preview rendering (Code Entity Space).

---

## Mode Mapping and Inference

When a user selects a skill or inputs a prompt, OD infers the appropriate mode to configure the workspace accordingly. The `HomeView` component orchestrates this by managing the `ActivePlugin` state, which includes the `projectKind` and `mediaSurface` [apps/web/src/components/HomeView.tsx:155-176]().

- **Explicit Selection:** If a skill is explicitly selected via the `SkillPicker` or `HomeHero` chips, its `mode` metadata is used to drive UI logic [apps/web/src/components/HomeHero.tsx:162-179]().
- **Tab-Based Inference:** The `NewProjectPanel` uses tabs (`prototype`, `live-artifact`, `deck`, `template`, `media`, `other`) to map user intent to specific `ProjectMetadata` kinds [apps/web/src/components/NewProjectPanel.tsx:126-126]().
- **Analytics Mapping:** The system uses the `projectKindFromMetadataToTracking` utility to map generated outputs to specific mode categories for telemetry [apps/web/src/App.tsx:25-25]().

### Mode Overview Table

| Mode | Purpose | Typical Output Artifacts | Preview / Rendering Pipeline |
|---|---|---|---|
| **Prototype** | Interactive web/mobile app prototypes | `index.html`, React `App.tsx` | Sandboxed `srcdoc` iframe (HTML/JSX) [apps/web/src/App.tsx:87-89]() |
| **Deck** | Presentation slides and decks | Single/multi-page HTML decks, PDF, PPTX | Deck bridge injected in iframe; slide nav logic [apps/web/src/components/HomeHero.tsx:90-90]() |
| **Template** | Document/work product templates | Template HTML (`base.html`), preview images | Template picker and gallery preview [apps/web/src/components/HomeHero.tsx:90-90]() |
| **Design System**| Visual language / style system definitions | `DESIGN.md`, `tokens.css`, `components.html` | Design system preview and showcase [apps/web/src/App.tsx:83-85]() |
| **Media** | Generative images, videos, and audio | PNG, MP4, MP3 assets | Unified media dispatch [apps/web/src/components/NewProjectPanel.tsx:127-127]() |

### High-Level Mode Routing Diagram

```mermaid
graph TD
  UserIntent["User Prompt or HomeHero Chip"] --> ModeInference["HomeView.tsx"]

  ModeInference -->|"tab=prototype"| Prototype["Prototype Mode"]
  ModeInference -->|"tab=deck"| Deck["Deck Mode"]
  ModeInference -->|"tab=template"| Template["Template Mode"]
  ModeInference -->|"tab=media"| Media["Media Mode"]
  ModeInference -->|"tab=design-system"| DesignSystem["Design System Mode"]

  Prototype --> ProtoEngine["srcdoc.ts"]
  Deck --> DeckEngine["deck-framework.ts"]
  Template --> TemplateEngine["projects.ts"]
  DesignSystem --> DesignSystemFlow["DesignSystemFlow.tsx"]
  Media --> MediaEngine["media/models.ts"]
```

Sources: [apps/web/src/components/HomeView.tsx:155-176](), [apps/web/src/components/NewProjectPanel.tsx:126-126](), [apps/web/src/App.tsx:25-25](), [apps/web/src/App.tsx:87-89](), [apps/web/src/components/HomeHero.tsx:90-90](), [apps/web/src/App.tsx:83-85]()

---

## 1. Prototype Mode

Prototype Mode is the default mode optimized for UI/UX design workflows focused on web and mobile prototypes. It is triggered when the `prototype` chip is active in the `HomeHero` [apps/web/src/components/HomeHero.tsx:53-56]().

- **Inputs:** Active `SKILL.md`, interactive inputs, and the active `DESIGN.md` [apps/web/src/components/HomeView.tsx:155-163]().
- **Outputs:** Single-page or multi-screen applications rendered as `index.html` or React components.
- **Preview:** Managed via `IframeKeepAliveProvider` for sandboxed rendering [apps/web/src/App.tsx:87-89]().

For in-depth details, see [Prototype Mode](#6.1).

Sources: [apps/web/src/components/HomeHero.tsx:53-56](), [apps/web/src/components/HomeView.tsx:155-163](), [apps/web/src/App.tsx:87-89]()

---

## 2. Deck Mode

Deck Mode targets the creation of presentation slide decks, enforcing structured layouts via prompt directives and slide-navigation runtime bridges.

- **Framework:** Injects a deck framework directive in the system prompt.
- **Navigation & Preview:** Utilizes `useDeckPreviewScale` and sandboxed iframe bridges for slide swiping and thumbnail navigation [apps/web/src/components/HomeHero.tsx:90-90]().
- **Export:** Converts slide trees into PDF and PPTX export pipelines.

For full coverage, see [Deck Mode](#6.2).

Sources: [apps/web/src/components/HomeHero.tsx:90-90]()

---

## 3. Template Mode

Template Mode focuses on reusable document structures where structured content inputs and layout consistency are paramount.

- **Gallery:** Users pick templates using the `TemplatePicker` [apps/web/src/components/HomeHero.tsx:90-90]().
- **Persistence:** Managed through `projects.ts` APIs [apps/web/src/state/projects.ts:56-57]().

Details on this mode reside in [Template & Design System Modes](#6.3).

Sources: [apps/web/src/components/HomeHero.tsx:90-90](), [apps/web/src/state/projects.ts:56-57]()

---

## 4. Design System Mode

Design System Mode produces visual language specifications serving as reusable style guides and component libraries.

- **Core Output:** Generates and edits `DESIGN.md`, `tokens.css`, and `components.html`.
- **Flow:** Handled through `DesignSystemCreationFlow` and `DesignSystemDetailView` [apps/web/src/App.tsx:83-85]().

See [Template & Design System Modes](#6.3) for details.

Sources: [apps/web/src/App.tsx:83-85]()

---

## 5. Media Mode

Media Mode handles generation tasks for standalone images, videos, and audio assets directly from prompt parameters and provider models.

- **Surfaces:** Supports `image`, `video`, and `audio` media surfaces via `NewProjectPanel` [apps/web/src/components/NewProjectPanel.tsx:127-127]().
- **Integration:** Dispatches generation to external providers using definitions in `media/models.ts` [apps/web/src/media/models.ts:42-52]().

Sources: [apps/web/src/components/NewProjectPanel.tsx:127-127](), [apps/web/src/media/models.ts:42-52]()

---

## Bridging Natural Language Space to Code Entities

This diagram maps user prompt inputs and skill declarations (Natural Language Space) directly to the corresponding React components and state modules (Code Entity Space).

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    UserBrief["User Prompt or Brief"]
    SkillSummary["SkillSummary (SKILL.md)"]
    ProjectKind["ProjectKind (e.g., 'prototype', 'deck')"]
    MediaSurface["MediaSurface (e.g., 'image', 'video')"]
  end

  subgraph "Code_Entity_Space"
    HomeHero["HomeHero.tsx"]
    HomeView["HomeView.tsx"]
    NewProjectPanel["NewProjectPanel.tsx"]
    ProjectsState["state/projects.ts"]
    ProjectView["ProjectView.tsx"]
    MediaModels["media/models.ts"]
    DesignSystemFlow["DesignSystemFlow.tsx"]
  end

  UserBrief --> HomeHero
  SkillSummary --> HomeView
  ProjectKind --> NewProjectPanel
  MediaSurface --> NewProjectPanel
  HomeHero --> HomeView
  HomeView --> NewProjectPanel
  NewProjectPanel --> ProjectsState
  ProjectsState --> ProjectView
  NewProjectPanel --> MediaModels
  NewProjectPanel --> DesignSystemFlow
```

Sources: [apps/web/src/components/HomeHero.tsx:125-183](), [apps/web/src/components/HomeView.tsx:155-182](), [apps/web/src/state/projects.ts:151-166](), [apps/web/src/components/NewProjectPanel.tsx:126-127](), [apps/web/src/media/models.ts:42-52](), [apps/web/src/App.tsx:83-85]()

---

## Summary

Open Design's output modes bridge user intent and code infrastructure. Review the child pages for implementation specifics:

- [Prototype Mode](#6.1)
- [Deck Mode](#6.2)
- [Template & Design System Modes](#6.3)

---

Sources:
[apps/web/src/types.ts:92-92]()
[apps/web/src/components/HomeView.tsx:155-176]()
[apps/web/src/components/NewProjectPanel.tsx:126-126]()
[apps/web/src/state/projects.ts:56-57]()
[apps/web/src/components/HomeHero.tsx:90-90]()
[apps/web/src/App.tsx:25-25]()
[apps/web/src/App.tsx:87-89]()
[apps/web/src/App.tsx:83-85]()
[apps/web/src/media/models.ts:42-52]()

---

