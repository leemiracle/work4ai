<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Raw Apps and Sessions · fetched 2026-11-13 -->

# Raw Apps and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/migrations/20260929092707_workspace_fork_creation.down.sql](backend/migrations/20260929092707_workspace_fork_creation.down.sql)
- [backend/migrations/20260929092707_workspace_fork_creation.up.sql](backend/migrations/20260929092707_workspace_fork_creation.up.sql)
- [backend/windmill-api-integration-tests/tests/fork_background.rs](backend/windmill-api-integration-tests/tests/fork_background.rs)
- [backend/windmill-api/src/apps_raw_bundler.ts](backend/windmill-api/src/apps_raw_bundler.ts)
- [backend/windmill-api/src/static_assets.rs](backend/windmill-api/src/static_assets.rs)
- [cli/src/commands/app/bundle.ts](cli/src/commands/app/bundle.ts)
- [cli/src/commands/app/bundle_command.ts](cli/src/commands/app/bundle_command.ts)
- [cli/test/raw_app_svelte_compiler_resolution_unit.test.ts](cli/test/raw_app_svelte_compiler_resolution_unit.test.ts)
- [frontend/scripts/ui_builder_artifact.json](frontend/scripts/ui_builder_artifact.json)
- [frontend/scripts/untar_ui_builder.js](frontend/scripts/untar_ui_builder.js)
- [frontend/serve_ui_builder.sh](frontend/serve_ui_builder.sh)
- [frontend/src/lib/components/CenteredModal.svelte](frontend/src/lib/components/CenteredModal.svelte)
- [frontend/src/lib/components/Login.svelte](frontend/src/lib/components/Login.svelte)
- [frontend/src/lib/components/RunButton.svelte](frontend/src/lib/components/RunButton.svelte)
- [frontend/src/lib/components/copilot/chat/HistoryManager.svelte.ts](frontend/src/lib/components/copilot/chat/HistoryManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/HistoryManager.test.ts](frontend/src/lib/components/copilot/chat/HistoryManager.test.ts)
- [frontend/src/lib/components/copilot/chat/WebSearchSourcesDisplay.svelte](frontend/src/lib/components/copilot/chat/WebSearchSourcesDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/app/core.test.ts](frontend/src/lib/components/copilot/chat/app/core.test.ts)
- [frontend/src/lib/components/copilot/chat/app/core.ts](frontend/src/lib/components/copilot/chat/app/core.ts)
- [frontend/src/lib/components/copilot/chat/global/rawAppBundlerBridge.ts](frontend/src/lib/components/copilot/chat/global/rawAppBundlerBridge.ts)
- [frontend/src/lib/components/flow_builder.ts](frontend/src/lib/components/flow_builder.ts)
- [frontend/src/lib/components/raw_apps/RawAppBackgroundRunner.svelte](frontend/src/lib/components/raw_apps/RawAppBackgroundRunner.svelte)
- [frontend/src/lib/components/raw_apps/RawAppEditor.svelte](frontend/src/lib/components/raw_apps/RawAppEditor.svelte)
- [frontend/src/lib/components/raw_apps/RawAppHistoryList.svelte](frontend/src/lib/components/raw_apps/RawAppHistoryList.svelte)
- [frontend/src/lib/components/raw_apps/RawAppHistoryManager.svelte.ts](frontend/src/lib/components/raw_apps/RawAppHistoryManager.svelte.ts)
- [frontend/src/lib/components/raw_apps/RawAppPreview.svelte](frontend/src/lib/components/raw_apps/RawAppPreview.svelte)
- [frontend/src/lib/components/raw_apps/RawAppTemplatePicker.svelte](frontend/src/lib/components/raw_apps/RawAppTemplatePicker.svelte)
- [frontend/src/lib/components/raw_apps/dataTableRefUtils.test.ts](frontend/src/lib/components/raw_apps/dataTableRefUtils.test.ts)
- [frontend/src/lib/components/raw_apps/dataTableRefUtils.ts](frontend/src/lib/components/raw_apps/dataTableRefUtils.ts)
- [frontend/src/lib/components/raw_apps/templates.ts](frontend/src/lib/components/raw_apps/templates.ts)
- [frontend/src/lib/components/raw_apps/utils.test.ts](frontend/src/lib/components/raw_apps/utils.test.ts)
- [frontend/src/lib/components/raw_apps/utils.ts](frontend/src/lib/components/raw_apps/utils.ts)
- [frontend/src/lib/components/script_builder.ts](frontend/src/lib/components/script_builder.ts)
- [frontend/src/lib/components/sessions/FlowEditorView.svelte](frontend/src/lib/components/sessions/FlowEditorView.svelte)
- [frontend/src/lib/components/sessions/PreviewTabHost.svelte](frontend/src/lib/components/sessions/PreviewTabHost.svelte)
- [frontend/src/lib/components/sessions/RawAppEditorView.svelte](frontend/src/lib/components/sessions/RawAppEditorView.svelte)
- [frontend/src/lib/components/sessions/ScriptEditorView.svelte](frontend/src/lib/components/sessions/ScriptEditorView.svelte)
- [frontend/src/lib/components/sessions/SessionEditorTarget.svelte](frontend/src/lib/components/sessions/SessionEditorTarget.svelte)
- [frontend/src/lib/components/sessions/SessionPicker.svelte](frontend/src/lib/components/sessions/SessionPicker.svelte)
- [frontend/src/lib/components/sessions/SessionWrapper.svelte](frontend/src/lib/components/sessions/SessionWrapper.svelte)
- [frontend/src/lib/components/sessions/previewRouter.test.ts](frontend/src/lib/components/sessions/previewRouter.test.ts)
- [frontend/src/lib/components/sessions/previewRouter.ts](frontend/src/lib/components/sessions/previewRouter.ts)
- [frontend/src/lib/components/sessions/sessionPreviewTabs.svelte.ts](frontend/src/lib/components/sessions/sessionPreviewTabs.svelte.ts)
- [frontend/src/lib/components/sessions/sessionPreviewTabs.test.ts](frontend/src/lib/components/sessions/sessionPreviewTabs.test.ts)
- [frontend/src/lib/components/sessions/sessionRuntime.svelte.ts](frontend/src/lib/components/sessions/sessionRuntime.svelte.ts)
- [frontend/src/lib/components/sessions/sessionState.svelte.ts](frontend/src/lib/components/sessions/sessionState.svelte.ts)
- [frontend/src/lib/components/sessions/sessionState.test.ts](frontend/src/lib/components/sessions/sessionState.test.ts)
- [frontend/src/lib/components/sessions/sessionStateIndexedDb.test.ts](frontend/src/lib/components/sessions/sessionStateIndexedDb.test.ts)
- [frontend/src/lib/components/sessions/sessionSwitch.svelte.ts](frontend/src/lib/components/sessions/sessionSwitch.svelte.ts)
- [frontend/src/lib/components/sessions/sessionUnread.svelte.ts](frontend/src/lib/components/sessions/sessionUnread.svelte.ts)
- [frontend/src/lib/components/waitJob.ts](frontend/src/lib/components/waitJob.ts)
- [frontend/src/lib/rawAppWmillTs.ts](frontend/src/lib/rawAppWmillTs.ts)
- [frontend/src/lib/sharedUtils.ts](frontend/src/lib/sharedUtils.ts)
- [frontend/src/lib/userDraft.svelte.ts](frontend/src/lib/userDraft.svelte.ts)
- [frontend/src/lib/utils/forkCreation.ts](frontend/src/lib/utils/forkCreation.ts)
- [frontend/src/routes/(root)/(logged)/sessions/+page.svelte](frontend/src/routes/(root)/(logged)/sessions/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/(user)/login/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/login/+page.svelte)
- [frontend/static/robots.txt](frontend/static/robots.txt)
- [frontend/use_latest_ui_builder.sh](frontend/use_latest_ui_builder.sh)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



This page documents Windmill’s code-based raw application editor, the bundled UI builder architecture, raw app runnables with dependency resolution, and the sessions runtime handling preview routing, multi-tab layout, and state persistence.

---

## 1. Raw App Editor and UI Builder Integration

The raw app editor provides an integrated environment for building code-based custom applications using a bundled frontend UI builder. Rather than legacy drag-and-drop models, raw apps combine a front-end UI bundle (`ui_builder/app-preview.html`) with server-side runnables and data binding configurations [frontend/src/lib/components/raw_apps/RawAppEditor.svelte:1-165](), [frontend/vite.config.js:15-21]().

The UI builder artifact is fetched and unpacked during setup via post-install tooling defined in `frontend/scripts/untar_ui_builder.js:1-51` using descriptors pinned in `frontend/scripts/ui_builder_artifact.json:1-5`(). 

The backend serves the UI builder preview asset via `backend/windmill-api/src/static_assets.rs:29-46`(), applying strict Content Security Policy (CSP) sandboxing headers to guarantee execution isolation [backend/windmill-api/src/static_assets.rs:109-116]().

```mermaid
graph TD
  A["StaticFile Router\n(backend/windmill-api/src/static_assets.rs:29)"] --> B["Asset::get\n(ui_builder/app-preview.html)"]
  B --> C["Response Header Injection\n(static_assets.rs:109)"]
  C --> D["Sandbox Policy\n(allow-scripts allow-forms allow-popups)"]
  D --> E["RawAppEditor.svelte\n(IFrame Host)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Code-to-System Mapping for Raw App Static Asset Delivery and Sandboxed Iframe Embedding.*

Sources: `frontend/src/lib/components/raw_apps/RawAppEditor.svelte:1-165`, `frontend/scripts/untar_ui_builder.js:1-51`, `backend/windmill-api/src/static_assets.rs:29-116`

---

## 2. Raw App Runnables and Module Bundling

Raw apps support backend runnables and inline scripts written in Python (`python3`) or TypeScript (`bun`, `bunnative`) [frontend/src/lib/components/raw_apps/utils.ts:1-25](). 

### Module Resolution and Sibling Imports

The frontend parses sibling imports inside inline scripts (`utils.ts`) to bundle dependent modules for the UI preview environment [frontend/src/lib/components/raw_apps/utils.ts:27-62](). The function `rawAppPreviewModules` recursively resolves dependencies (e.g. `./<id>` in TypeScript or `from .<id> import` in Python) into a dictionary of `ScriptModule` entries:

```typescript
export function rawAppPreviewModules(
	runnables: Record<string, Runnable>,
	id: string
): Record<string, ScriptModule> | undefined
```
*(Cited from `frontend/src/lib/components/raw_apps/utils.ts:41-44`)*

### Diff Noise Stripping

When comparing current editor state against deployed baseline values, metadata and build lock properties are normalized via `stripRawAppDiffNoise` to prevent false positive diff indicators [frontend/src/lib/components/raw_apps/utils.ts:89-109]().

```mermaid
graph TD
  A["RawAppEditor.svelte\n(Editor State Change)"] --> B["stripRawAppDiffNoise\n(utils.ts:89)"]
  B --> C["Remove RAW_APP_DEPLOYED_METADATA_KEYS\n(utils.ts:66)"]
  B --> D["Clear InlineScript.lock\n(utils.ts:101)"]
  B --> E["Normalize RawAppData\n(utils.ts:107)"]
  C --> F["DiffDrawer.svelte\n(Clean Diff View)"]
  D --> F
  E --> F

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data Flow for Diff Normalization in Raw App Editing.*

Sources: `frontend/src/lib/components/raw_apps/utils.ts:1-109`

---

## 3. Sessions Runtime and Preview Routing

The sessions subsystem (`frontend/src/lib/components/sessions/`) manages multi-tab editing environments, isolated preview routing, and asynchronous synchronization across workspace forks.

### Session State and Target Management

Sessions are tracked via reactive state structures (`sessionState.svelte.ts`), associating session identifiers with `SessionTarget` definitions (scripts, flows, raw apps, or data pipelines) [frontend/src/lib/components/sessions/sessionState.svelte.ts:52-56](). 

```typescript
export type SessionTarget = { kind: 'flow' | 'script' | 'raw_app' | 'pipeline'; path: string }
```
*(Cited from `frontend/src/lib/components/sessions/sessionState.svelte.ts:56`)*

### Preview Router and Slot Resolution

The preview router (`previewRouter.ts`) maps preview targets (`PreviewTarget`) to internal iframe URLs or specialized editor hosts [frontend/src/lib/components/sessions/previewRouter.ts:85-107](). It handles item modes (`edit` vs `view`), version pinning (`ArtifactVersionTarget`), and context parameters like `pendingRunId` for interactive chat run forms [frontend/src/lib/components/sessions/previewRouter.ts:74-107]().

```typescript
export type PreviewTarget =
	| { type: 'page'; href: string; label: string }
	| {
			type: 'item'
			item: WorkspaceItem
			mode?: PreviewItemMode
			version?: string
			pendingRunId?: string
	  }
	| { type: 'artifact'; id: string; name: string; version?: ArtifactVersionTarget }
	| { type: 'runform'; toolCallId: string; label: string }
	| { type: 'pageitem'; ref: PageItemRef }
```
*(Cited from `frontend/src/lib/components/sessions/previewRouter.ts:85-107`)*

Sources: `frontend/src/lib/components/sessions/sessionState.svelte.ts:1-145`, `frontend/src/lib/components/sessions/previewRouter.ts:1-168`, `frontend/src/lib/components/sessions/sessionRuntime.svelte.ts:1-179`

---

## 4. State Persistence and Fork Management

Sessions maintain persistence across browser restarts utilizing local IndexedDB stores (`userScopedDb`) backed by session mirroring signals [frontend/src/lib/components/sessions/sessionState.svelte.ts:25-36]().

Workspace operations within sessions support pre-send draft workspaces (`pending_workspace_id`) and deferred fork creation (`PendingFork`), preventing orphan workspaces when users cancel uncommitted edits [frontend/src/lib/components/sessions/sessionState.svelte.ts:73-103]().

```typescript
export type PendingFork = {
	parent_workspace_id: string
	id: string
	name: string
	creation_id?: string
}
```
*(Cited from `frontend/src/lib/components/sessions/sessionState.svelte.ts:73-83`)*

Sources: `frontend/src/lib/components/sessions/sessionState.svelte.ts:25-103`

---

