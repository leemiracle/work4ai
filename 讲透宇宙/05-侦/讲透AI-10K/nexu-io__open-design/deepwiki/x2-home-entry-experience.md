<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · extra page Home & Entry Experience · fetched 2026-11-19 -->

# Home & Entry Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/integrations/vela-console-origin.ts](apps/daemon/src/integrations/vela-console-origin.ts)
- [apps/daemon/tests/vela-console-origin.test.ts](apps/daemon/tests/vela-console-origin.test.ts)
- [apps/desktop/src/main/preload.cts](apps/desktop/src/main/preload.cts)
- [apps/desktop/tests/main/preload-host-boundary.test.ts](apps/desktop/tests/main/preload-host-boundary.test.ts)
- [apps/desktop/tests/main/updater-host-boundary.test.ts](apps/desktop/tests/main/updater-host-boundary.test.ts)
- [apps/web/src/analytics/workspace.ts](apps/web/src/analytics/workspace.ts)
- [apps/web/src/components/AmrLoginPill.tsx](apps/web/src/components/AmrLoginPill.tsx)
- [apps/web/src/components/AvatarMenu.tsx](apps/web/src/components/AvatarMenu.tsx)
- [apps/web/src/components/DesignsTab.tsx](apps/web/src/components/DesignsTab.tsx)
- [apps/web/src/components/EntryNavRail.tsx](apps/web/src/components/EntryNavRail.tsx)
- [apps/web/src/components/EntryShell.tsx](apps/web/src/components/EntryShell.tsx)
- [apps/web/src/components/HomeHero.tsx](apps/web/src/components/HomeHero.tsx)
- [apps/web/src/components/HomeView.tsx](apps/web/src/components/HomeView.tsx)
- [apps/web/src/components/InlineModelSwitcher.tsx](apps/web/src/components/InlineModelSwitcher.tsx)
- [apps/web/src/components/NewProjectModal.tsx](apps/web/src/components/NewProjectModal.tsx)
- [apps/web/src/components/PluginsHomeSection.tsx](apps/web/src/components/PluginsHomeSection.tsx)
- [apps/web/src/components/PluginsView.tsx](apps/web/src/components/PluginsView.tsx)
- [apps/web/src/components/ProjectReferenceModal.tsx](apps/web/src/components/ProjectReferenceModal.tsx)
- [apps/web/src/components/RecentProjectsStrip.tsx](apps/web/src/components/RecentProjectsStrip.tsx)
- [apps/web/src/components/UpdaterPopup.module.css](apps/web/src/components/UpdaterPopup.module.css)
- [apps/web/src/components/home-hero/TemplatePicker.tsx](apps/web/src/components/home-hero/TemplatePicker.tsx)
- [apps/web/src/components/home-hero/TypePillRow.tsx](apps/web/src/components/home-hero/TypePillRow.tsx)
- [apps/web/src/components/home-hero/chips.ts](apps/web/src/components/home-hero/chips.ts)
- [apps/web/src/components/modelCapabilityTags.ts](apps/web/src/components/modelCapabilityTags.ts)
- [apps/web/src/components/modelOptions.tsx](apps/web/src/components/modelOptions.tsx)
- [apps/web/src/components/pickerSelectionAnchor.ts](apps/web/src/components/pickerSelectionAnchor.ts)
- [apps/web/src/components/plugins-home/PluginCard.tsx](apps/web/src/components/plugins-home/PluginCard.tsx)
- [apps/web/src/components/plugins-home/cards/DesignSystemSurface.tsx](apps/web/src/components/plugins-home/cards/DesignSystemSurface.tsx)
- [apps/web/src/components/plugins-home/cards/HtmlSurface.tsx](apps/web/src/components/plugins-home/cards/HtmlSurface.tsx)
- [apps/web/src/components/plugins-home/cards/MediaSurface.tsx](apps/web/src/components/plugins-home/cards/MediaSurface.tsx)
- [apps/web/src/components/plugins-home/cards/PreviewSurface.tsx](apps/web/src/components/plugins-home/cards/PreviewSurface.tsx)
- [apps/web/src/components/plugins-home/facets.ts](apps/web/src/components/plugins-home/facets.ts)
- [apps/web/src/components/plugins-home/preview.ts](apps/web/src/components/plugins-home/preview.ts)
- [apps/web/src/components/plugins-home/usePluginFacets.ts](apps/web/src/components/plugins-home/usePluginFacets.ts)
- [apps/web/src/components/workspaceChromeActions.ts](apps/web/src/components/workspaceChromeActions.ts)
- [apps/web/src/runtime/amr-guidance.ts](apps/web/src/runtime/amr-guidance.ts)
- [apps/web/src/styles/home/entry-layout.css](apps/web/src/styles/home/entry-layout.css)
- [apps/web/src/styles/home/home-hero.css](apps/web/src/styles/home/home-hero.css)
- [apps/web/src/styles/home/new-project-modal.css](apps/web/src/styles/home/new-project-modal.css)
- [apps/web/src/styles/home/plugins-home.css](apps/web/src/styles/home/plugins-home.css)
- [apps/web/src/styles/shell.css](apps/web/src/styles/shell.css)
- [apps/web/src/styles/viewer/routines.css](apps/web/src/styles/viewer/routines.css)
- [apps/web/src/utils/visualStability.ts](apps/web/src/utils/visualStability.ts)
- [apps/web/tests/analytics/workspace.test.ts](apps/web/tests/analytics/workspace.test.ts)
- [apps/web/tests/components/AmrLoginPill.test.tsx](apps/web/tests/components/AmrLoginPill.test.tsx)
- [apps/web/tests/components/App.project-account-cluster.test.tsx](apps/web/tests/components/App.project-account-cluster.test.tsx)
- [apps/web/tests/components/AvatarMenu.test.tsx](apps/web/tests/components/AvatarMenu.test.tsx)
- [apps/web/tests/components/ChatPane.conversation-title.test.tsx](apps/web/tests/components/ChatPane.conversation-title.test.tsx)
- [apps/web/tests/components/DesignsTab.select-mode.test.tsx](apps/web/tests/components/DesignsTab.select-mode.test.tsx)
- [apps/web/tests/components/EntryNavRail.account-menu-interaction.test.tsx](apps/web/tests/components/EntryNavRail.account-menu-interaction.test.tsx)
- [apps/web/tests/components/EntryNavRail.updater-after-avatar.test.tsx](apps/web/tests/components/EntryNavRail.updater-after-avatar.test.tsx)
- [apps/web/tests/components/EntryShell.onboarding.test.tsx](apps/web/tests/components/EntryShell.onboarding.test.tsx)
- [apps/web/tests/components/HomeHero.plugin-picker.test.tsx](apps/web/tests/components/HomeHero.plugin-picker.test.tsx)
- [apps/web/tests/components/HomeHero.rail.test.tsx](apps/web/tests/components/HomeHero.rail.test.tsx)
- [apps/web/tests/components/HomeHero.scenario-cards.test.tsx](apps/web/tests/components/HomeHero.scenario-cards.test.tsx)
- [apps/web/tests/components/HomeView.chip-restore.test.tsx](apps/web/tests/components/HomeView.chip-restore.test.tsx)
- [apps/web/tests/components/HomeView.community-filter-decouple.test.tsx](apps/web/tests/components/HomeView.community-filter-decouple.test.tsx)
- [apps/web/tests/components/HomeView.context-picker.test.tsx](apps/web/tests/components/HomeView.context-picker.test.tsx)
- [apps/web/tests/components/HomeView.media-options.test.tsx](apps/web/tests/components/HomeView.media-options.test.tsx)
- [apps/web/tests/components/HomeView.prefill.test.tsx](apps/web/tests/components/HomeView.prefill.test.tsx)
- [apps/web/tests/components/HomeView.template-picker-ready.test.tsx](apps/web/tests/components/HomeView.template-picker-ready.test.tsx)
- [apps/web/tests/components/InlineModelSwitcher.test.tsx](apps/web/tests/components/InlineModelSwitcher.test.tsx)
- [apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx](apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx)
- [apps/web/tests/components/NewProjectModal.test.tsx](apps/web/tests/components/NewProjectModal.test.tsx)
- [apps/web/tests/components/PluginsView.test.tsx](apps/web/tests/components/PluginsView.test.tsx)
- [apps/web/tests/components/ProjectReferenceModal.test.tsx](apps/web/tests/components/ProjectReferenceModal.test.tsx)
- [apps/web/tests/components/RecentProjectsStrip.test.tsx](apps/web/tests/components/RecentProjectsStrip.test.tsx)
- [apps/web/tests/components/chat/chat-log-ancestor-rounded-clip.test.ts](apps/web/tests/components/chat/chat-log-ancestor-rounded-clip.test.ts)
- [apps/web/tests/components/home-hero/TemplatePicker.test.tsx](apps/web/tests/components/home-hero/TemplatePicker.test.tsx)
- [apps/web/tests/components/modelCapabilityTags.test.ts](apps/web/tests/components/modelCapabilityTags.test.ts)
- [apps/web/tests/components/modelOptions.test.tsx](apps/web/tests/components/modelOptions.test.tsx)
- [apps/web/tests/components/plugins-home-facets.test.ts](apps/web/tests/components/plugins-home-facets.test.ts)
- [apps/web/tests/components/plugins-home-media-surface.test.tsx](apps/web/tests/components/plugins-home-media-surface.test.tsx)
- [apps/web/tests/components/plugins-home-preview-surface.test.tsx](apps/web/tests/components/plugins-home-preview-surface.test.tsx)
- [apps/web/tests/components/plugins-home-preview.test.ts](apps/web/tests/components/plugins-home-preview.test.ts)
- [apps/web/tests/components/plugins-home-section.test.tsx](apps/web/tests/components/plugins-home-section.test.tsx)
- [apps/web/tests/runtime/amr-guidance.test.ts](apps/web/tests/runtime/amr-guidance.test.ts)
- [apps/web/tests/runtime/amr-plans-console-deeplink.test.ts](apps/web/tests/runtime/amr-plans-console-deeplink.test.ts)
- [apps/web/tests/styles/model-option-lock-layout.test.ts](apps/web/tests/styles/model-option-lock-layout.test.ts)
- [apps/web/tests/styles/workspace-tabs-chrome.test.ts](apps/web/tests/styles/workspace-tabs-chrome.test.ts)
- [e2e/lib/playwright/amr.ts](e2e/lib/playwright/amr.ts)
- [e2e/lib/playwright/home-hero.ts](e2e/lib/playwright/home-hero.ts)
- [e2e/lib/playwright/resources.ts](e2e/lib/playwright/resources.ts)
- [e2e/resources/playwright.ts](e2e/resources/playwright.ts)
- [e2e/resources/recent-project-fixed-stage-deck.ts](e2e/resources/recent-project-fixed-stage-deck.ts)
- [e2e/ui/amr-logout-requires-relogin.test.ts](e2e/ui/amr-logout-requires-relogin.test.ts)
- [e2e/ui/amr-onboarding.test.ts](e2e/ui/amr-onboarding.test.ts)
- [e2e/ui/amr-run-failure-recovery.test.ts](e2e/ui/amr-run-failure-recovery.test.ts)
- [e2e/ui/message-center.test.ts](e2e/ui/message-center.test.ts)
- [e2e/ui/recent-project-comment-cover.test.ts](e2e/ui/recent-project-comment-cover.test.ts)
- [e2e/ui/recent-project-covers.test.ts](e2e/ui/recent-project-covers.test.ts)
- [e2e/ui/split-resize-scrollbar-hitbox.test.ts](e2e/ui/split-resize-scrollbar-hitbox.test.ts)
- [e2e/ui/updater-popup-stacking.test.ts](e2e/ui/updater-popup-stacking.test.ts)
- [e2e/ui/visual-entry.test.ts](e2e/ui/visual-entry.test.ts)
- [mocks/golden/314d6833-0377-4ac4-ba11-2b8d7eca5511.events.json](mocks/golden/314d6833-0377-4ac4-ba11-2b8d7eca5511.events.json)
- [mocks/lib/format-claude.mjs](mocks/lib/format-claude.mjs)
- [packages/host/src/actions.ts](packages/host/src/actions.ts)
- [packages/host/src/detection.ts](packages/host/src/detection.ts)
- [packages/host/src/index.ts](packages/host/src/index.ts)
- [packages/host/src/normalize.ts](packages/host/src/normalize.ts)
- [packages/host/src/protocol.ts](packages/host/src/protocol.ts)
- [packages/host/src/testing.ts](packages/host/src/testing.ts)
- [packages/host/tests/index.test.ts](packages/host/tests/index.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of the redesigned home and entry surface in the Open Design React SPA (`apps/web/src/`). The entry experience replaces traditional header-heavy application shells with a unified workspace shell (`apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:1-58]()), a collapsible navigation rail (`EntryNavRail`), a prompt-driven creation canvas (`HomeHero`), orchestration logic (`HomeView`), faceted plugin galleries (`PluginsHomeSection`), and quick-switching controls (`InlineModelSwitcher`).

---

## 1. Shell Architecture & Onboarding Gating (`EntryShell`, `EntryNavRail`)

The entry experience is bootstrapped by `EntryShell` (`apps/web/src/components/EntryShell.tsx`), which manages local UI state for the redesigned home view, left rail, sticky settings triggers, recent projects, and onboarding gating [apps/web/src/components/EntryShell.tsx:1-10](). 

`EntryShell` determines whether the user has completed initial runtime configuration or cloud authentication. If uncompleted, it gates the workspace behind onboarding flows (such as AMR Cloud sign-in or Local CLI/BYOK setup as tested in `e2e/ui/amr-onboarding.test.ts` [e2e/ui/amr-onboarding.test.ts:76-108]()).

```mermaid
graph TD
  EntryShell["EntryShell.tsx"] --> EntryNavRail["EntryNavRail.tsx"]
  EntryShell --> OnboardingGate{"Onboarding Completed?"}
  OnboardingGate -- "No" --> OnboardingModal["OnboardingModal / CloudSignIn"]
  OnboardingGate -- "Yes" --> HomeView["HomeView.tsx / WorkspaceShell"]
  EntryNavRail --> WorkspaceDir["Workspace Directory & Account Menu"]
  EntryNavRail --> QuickNav["Quick Navigation (Home, Community, Plugins)"]

  classDef component fill:none,stroke:#333,stroke-width:2px;
  class EntryShell,EntryNavRail,HomeView component;
```
*Sources: `apps/web/src/components/EntryShell.tsx` [apps/web/src/components/EntryShell.tsx:1-193](), `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:11-62](), `e2e/ui/amr-onboarding.test.ts` [e2e/ui/amr-onboarding.test.ts:76-108]() *

The visual styling for the entry layout relies on a header-less shell variant (`.entry-shell--no-header`) defined in `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:11-14](). The left nav rail uses a sliding grid track transition (`grid-template-columns: 0 minmax(0, 1fr)` to `var(--entry-rail-width) minmax(0, 1fr)`) [apps/web/src/styles/home/entry-layout.css:47-61]() to provide a clean full-width entry for new users while allowing quick dock/collapse toggles.

*Sources: `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:1-144](), `apps/web/src/components/EntryNavRail.tsx` [apps/web/src/components/EntryNavRail.tsx:1-154]()*

---

## 2. Home Orchestration (`HomeView`)

`HomeView` (`apps/web/src/components/HomeView.tsx`) serves as the top-down layout conductor rendered when the left nav rail's "Home" tab is active [apps/web/src/components/HomeView.tsx:1-9](). It lifts plugin orchestration and prompt state management away from individual widgets, stitching together `HomeHero`, `RecentProjectsStrip`, and `PluginsHomeSection`.

```mermaid
graph TD
  subgraph "Code Entity Space"
  HomeView["HomeView.tsx"] --> HomeHero["HomeHero.tsx"]
  HomeView --> RecentProjectsStrip["RecentProjectsStrip.tsx"]
  HomeView --> PluginsHomeSection["PluginsHomeSection.tsx"]
  HomeView --> ProjectActions["applyPlugin() / createProject()"]
  end

  subgraph "Natural Language Space"
  HomeView --> |"Orchestrates"| State["Active Prompt & Plugin State"]
  HomeHero --> |"Renders"| Composer["Lexical Prompt Composer & Chips"]
  RecentProjectsStrip --> |"Displays"| Projects["Recent User Projects"]
  PluginsHomeSection --> |"Browses"| Gallery["Faceted Plugin Gallery"]
  end

  classDef code fill:none,stroke:#333,stroke-width:2px;
  class HomeView,HomeHero,RecentProjectsStrip,PluginsHomeSection code;
```
*Sources: `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:1-176](), `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:1-175]()*

`HomeView` manages active plugin states (`ActivePlugin` interface) [apps/web/src/components/HomeView.tsx:155-176](), tracking record data, optimistic application results, inputs validation, and query templates. When a user interacts with a creation chip or selects a template preset, `HomeView` coordinates prompt seeding and dispatches project creation through `createProject()` and `applyPlugin()` [apps/web/src/components/HomeView.tsx:43-58]().

*Sources: `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:1-176]()*

---

## 3. Prompt Composition & Creation Chips (`HomeHero`)

The `HomeHero` component (`apps/web/src/components/HomeHero.tsx`) provides a Lovart-style centered hero interface featuring a Lexical-powered rich text input component (`LexicalComposerInput`) rather than a raw textarea [apps/web/src/components/HomeHero.tsx:1-12,101-105](). 

```mermaid
sequenceDiagram
  autonumber
  participant User
  participant HomeHero["HomeHero.tsx"]
  participant LexicalInput["LexicalComposerInput.tsx"]
  participant HomeView["HomeView.tsx"]
  participant Daemon["Daemon API"]

  User->>HomeHero: Types prompt or clicks creation chip / preset
  HomeHero->>LexicalInput: Updates editor content state
  User->>HomeHero: Presses Run / Enter (onSubmit)
  HomeHero->>HomeView: Triggers submission callback
  HomeView->>Daemon: createProject() / applyPlugin()
  Daemon-->>HomeView: Returns Project Summary & Snapshot
  HomeView-->>User: Navigates to Workspace / Project View
```
*Sources: `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:10-145](), `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:43-58]()*

Key layout and structural elements of `HomeHero` include:
* **Brand & Wordmark**: Centered tile-field wordmark canvas (`PixelScanLogo` / `.home-hero__logo--tiles`) [apps/web/src/styles/home/home-hero.css:114-127]().
* **Output-Type Pill Row (`TypePillRow`)**: Filterable mode pills that unlock matching prompt starters and scenario filters underneath [apps/web/src/styles/home/home-hero.css:50-70]().
* **Placeholder Carousel (`PlaceholderCarousel`)**: Rotates example prompts for one-click "just start" project generation.

*Sources: `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:1-175](), `apps/web/src/styles/home/home-hero.css` [apps/web/src/styles/home/home-hero.css:1-169]()*

---

## 4. Faceted Plugin Galleries (`PluginsView`, `PluginsHomeSection`)

The faceted gallery ecosystem (`PluginsView.tsx`, `PluginsHomeSection.tsx`) surfaces official and community plugins, scenario templates, and design system generators. It supports multi-facet filtering (categories, subfacets, visual appeal sorting, and tag matching) to let users discover plugins and instantly apply them to the `HomeHero` prompt composer [apps/web/src/components/HomeView.tsx:136-149]().

*Sources: `apps/web/src/components/PluginsView.tsx` [apps/web/src/components/PluginsView.tsx:1](), `apps/web/src/components/PluginsHomeSection.tsx` [apps/web/src/components/PluginsHomeSection.tsx:1]()*

---

## 5. Peripheral Navigation & Control Components

The top-bar and navigation chrome provide quick access to workspace state, execution models, and recent projects without disrupting the home workflow.

```mermaid
graph TD
  subgraph "Code Entity Space"
  WorkspaceTabsBar["WorkspaceTabsBar.tsx"] --> RecentProjectsStrip["RecentProjectsStrip.tsx"]
  WorkspaceTabsBar --> AvatarMenu["AvatarMenu.tsx"]
  AvatarMenu --> InlineModelSwitcher["InlineModelSwitcher.tsx"]
  end

  subgraph "Natural Language Space"
  WorkspaceTabsBar --> |"Renders"| TabChrome["Top 44px Tab-Chrome & Traffic Lights"]
  RecentProjectsStrip --> |"Surfaces"| ProjectCards["Recently Edited Project Cards"]
  AvatarMenu --> |"Manages"| AccountActions["Cloud Identity & Account Settings"]
  InlineModelSwitcher --> |"Swaps"| ModelConfigs["Local CLI / BYOK / AMR Models"]
  end

  classDef code fill:none,stroke:#333,stroke-width:2px;
  class WorkspaceTabsBar,RecentProjectsStrip,AvatarMenu,InlineModelSwitcher code;
```
*Sources: `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:19-58](), `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:1-10](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:1]()*

### Recent Projects Strip (`RecentProjectsStrip`)
Surfaces recently edited workspace projects as interactive cards, allowing immediate continuation of prior design sessions [apps/web/src/components/EntryShell.tsx:131-131]().

*Sources: `apps/web/src/components/RecentProjectsStrip.tsx` [apps/web/src/components/RecentProjectsStrip.tsx:1]()*

### Workspace Tabs Bar (`WorkspaceTabsBar`)
Managed inside `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:19-58](), providing fixed 44px tab-chrome headers, traffic light alignment for desktop packaging, and a corner-anchored radial fan menu for rapid creation actions [apps/web/src/styles/shell.css:67-160]().

*Sources: `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:1-204](), `apps/web/src/components/WorkspaceTabsBar.tsx` [apps/web/src/components/WorkspaceTabsBar.tsx:1]()*

### Avatar Menu & Inline Model Switcher (`InlineModelSwitcher`)
The `InlineModelSwitcher` (`apps/web/src/components/InlineModelSwitcher.tsx`) lives in the entry view's sticky top-bar, allowing users to swap between local CLI agents, cloud models, and BYOK providers without opening the full settings modal [apps/web/src/components/InlineModelSwitcher.tsx:1-10]().

*Sources: `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:1-201](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:1]()*

---

