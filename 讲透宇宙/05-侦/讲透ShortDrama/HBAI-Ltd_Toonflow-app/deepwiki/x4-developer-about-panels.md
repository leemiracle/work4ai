<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · extra page Developer & About Panels · fetched 2026-11-12 -->

# Developer & About Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/prompt.ts
- apps/server/src/agent/runtime/resources.ts
- apps/server/src/routes/settings/systemPrompt.ts
- apps/server/src/utils/desktop/index.ts
- apps/web/src/components/settings/panels/about.vue
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/components/settings/panels/developer/systemPromptDialog.vue
- apps/web/src/main.ts
- apps/web/src/stores/desktopUpdate.ts
- apps/web/src/types/components.d.ts
- packages/nodes/director3dNode/src/sceneEditor.vue

</details>



## Purpose & Scope
This page documents the technical implementation of the **Developer Panel** and **About Panel** within the Toonflow web frontend (`apps/web/src/components/settings/panels/`) [apps/web/src/types/components.d.ts:14-20](). 

The Developer Panel provides administrative and debugging tools—protected behind a user-acknowledgment lock—including a `localStorage` state manager, a manual plugin installer, desktop DevTools triggers, custom update source configuration, an agent system prompt editor, and a local provider debugging interface. The About Panel exposes version metadata, build hash signatures, update source switching, update status observation via the desktop runtime store, and community/sponsor integrations.

---

## 1. Developer Panel Architecture & Security

The Developer Panel is encapsulated within `apps/web/src/components/settings/panels/developer/index.vue` [apps/web/src/types/components.d.ts:20-20](). By default, access to developer tools is locked behind a confirmation screen (`developerLocked`) to protect ordinary users from data corruption or accidental execution of native/plugin payloads.

When locked, the panel applies a CSS blur filter and sets the HTML `inert` attribute on the container div:
```html
<div class="developer" :class="{ blurred: developerLocked }" :inert="developerLocked">
```
[apps/web/src/components/settings/panels/developer/index.vue:3-3]()

Once the user clicks "确认并继续" (Confirm and Continue), `developerLocked` is set to `false`, persisting the selection in local preferences so that subsequent visits bypass the confirmation barrier.

```mermaid
graph TD
    A["developer/index.vue"] --> B{{"developerLocked ? "}}
    B -->|Yes| C["Display developerConfirm Overlay"]
    B -->|No| D["Render DeveloperToolsUI"]
    C -->|UserClicksConfirm| E["SetDeveloperUnlockedState"]
    E --> D
```
*Sources: `apps/web/src/components/settings/panels/developer/index.vue` [apps/web/src/components/settings/panels/developer/index.vue:3-120]()*

---

## 2. Developer Panel Sub-Systems & Operations

### LocalStorage Manager
The localStorage manager inspects, imports, exports, and mutates browser-local storage items (`storageEntries`). 
* **Import/Export**: Reads/writes `.json` files via hidden file input elements (`storageFileInput`), selectively overwriting matching keys while preserving unrelated cache entries.
* **Modification/Deletion**: Allows inline textarea editing (`editingKey`) or item deletion (`writeStorage(entry, null)`).

### Manual Plugin Installer
Enables manual seeding of extensions, nodes, tools, and skills.
* **`installType`**: Selects between target plugin categories (excluding raw agents).
* **Force Install (`forceInstall`)**: Bypasses version equality checks to permit overrides or downgrades.
* **Methods**: Supports local file selection (`fileInput`) or direct URL downloads (`installUrl`).

### Custom Update Source Configuration
Allows developers to specify a custom directory URL (`desktopUpdateCustomUrl`) pointing to update manifests and binary packages. Inputs are validated via `isValidUpdateUrl` in the backend to ensure correct protocol structure (`http:`/`https:`) without credentials or search queries.

```typescript
export function isValidUpdateUrl(value: unknown): value is string {
  if (typeof value !== "string" || !value || value.length > 2048 || value.trim() !== value || !URL.canParse(value)) return false;
  const url = new URL(value);
  return (url.protocol === "http:" || url.protocol === "https:") && !url.username && !url.password && !url.search && !url.hash;
}
```
*Sources: `apps/server/src/utils/desktop/index.ts` [apps/server/src/utils/desktop/index.ts:77-81]()*

### System Prompt Editor (`systemPromptDialog.vue`)
Managed by `systemPromptDialog.vue`, this dialog fetches the server's default agent instructions and maximum length bounds from `/api/settings/systemPrompt` [apps/server/src/routes/settings/systemPrompt.ts:8-12](). 

The backend route loads `defaultSystemPrompt` and `maxSystemPromptLength` from `apps/server/src/agent/runtime/prompt.ts` [apps/server/src/agent/runtime/prompt.ts:3-54]():
```typescript
export default router.get("/", (req, res) => {
  u.mcpControl.assertAppRequest(req);
  res.set("Cache-Control", "no-store");
  res.json(success({ defaultSystemPrompt, maxLength: maxSystemPromptLength }));
});
```
[apps/server/src/routes/settings/systemPrompt.ts:8-12]()

When saved, overrides are written to the persistent configuration store via `saveSettings(() => ({ agentSystemPrompt }))`.

### Provider Debug Tool (`providerDebugDialog.vue`)
Invokes local TypeScript provider files for testing generation routines. It relies on backend endpoints in `apps/server/src/utils/desktop/index.ts`:
* `selectProviderFile(req)`: Opens a native file dialog to pick a `.ts` provider script, validating the extension and assigning a secure temporary token (`selectedProviderFile`) [apps/server/src/utils/desktop/index.ts:119-126]().
* `readProviderFile(req, token)`: Validates the session token and reads file contents up to 2 MB for live evaluation [apps/server/src/utils/desktop/index.ts:128-135]().

```mermaid
sequenceDiagram
    participant User as "Web UI Developer"
    participant DevComp as "systemPromptDialog.vue"
    participant Server as "Express /api/settings/systemPrompt"
    participant Conf as "conf (JSON Store)"

    User->>DevComp: "Click Edit System Prompt"
    DevComp->>Server: "GET /api/settings/systemPrompt"
    Server-->>DevComp: "Return defaultSystemPrompt & maxLength"
    User->>DevComp: "Modify prompt draft & Save"
    DevComp->>Server: "POST /api/settings (agentSystemPrompt)"
    Server->>Conf: "Persist settings.agentSystemPrompt"
    Conf-->>Server: "Save Success"
    Server-->>DevComp: "200 OK"
```
*Sources: `apps/web/src/components/settings/panels/developer/systemPromptDialog.vue`, `apps/server/src/routes/settings/systemPrompt.ts`, `apps/server/src/utils/desktop/index.ts` [apps/web/src/components/settings/panels/developer/systemPromptDialog.vue:46-79](), [apps/server/src/routes/settings/systemPrompt.ts:8-12]()*

---

## 3. About Panel & Update Architecture

The About Panel (`apps/web/src/components/settings/panels/about.vue`) displays product branding, current version metadata (`currentVersion`), channel tags, and build hashes (`snapshot.hash`) [apps/web/src/components/settings/panels/about.vue:3-42]().

### Update Source Control
Users can select between update channels (`official`, `github`, `custom`) using an `el-select` component bound to `updateSource` [apps/web/src/components/settings/panels/about.vue:23-31](). Changing the source invokes `saveUpdateSource`, updating configuration state.

### Desktop Update State Store (`desktopUpdate.ts`)
The frontend reactive store `apps/web/src/stores/desktopUpdate.ts` manages update actions (`check`, `download`, `apply`, `read`) and monitors update installation progress [apps/web/src/stores/desktopUpdate.ts:11-16]().

```mermaid
graph LR
    A["checkDesktopUpdate()"] --> B["runDesktopUpdate('check')"]
    B --> C["POST /api/desktop/update/check"]
    C --> D["updateSnapshot Response"]
    D --> E{{"snapshot.updateAvailable ? "}}
    E -->|Yes| F["Display Update Ready Badge"]
    E -->|No| G["Up to Date Status"]
    D --> H{{"snapshot.installFailure ? "}}
    H -->|Yes| I["Render Install Failure Notice & Rollback Guide"]
```
*Sources: `apps/web/src/stores/desktopUpdate.ts`, `apps/server/src/utils/desktop/index.ts` [apps/web/src/stores/desktopUpdate.ts:78-131](), [apps/server/src/utils/desktop/index.ts:137-153]()*

### Install Failure Fallback & Diagnostics
When desktop updates fail during post-restart handoffs, the backend routine `getInstallFailure()` inspects `conf.get("desktopUpdateAttempt")` [apps/server/src/utils/desktop/index.ts:14-16](). If the current runtime version and hash do not match the target version after an update attempt, a failure record is persisted, exposing `installFailure` metadata to the About panel UI so it can render recovery troubleshooting instructions and manual download links [apps/server/src/utils/desktop/index.ts:40-64]().

---

## Sources
- `apps/web/src/types/components.d.ts`
- `apps/server/src/utils/desktop/index.ts`
- `apps/web/src/components/settings/panels/about.vue`
- `apps/web/src/components/settings/panels/developer/index.vue`
- `apps/web/src/stores/desktopUpdate.ts`
- `apps/web/src/main.ts`
- `apps/server/src/agent/runtime/prompt.ts`
- `apps/web/src/components/settings/panels/developer/systemPromptDialog.vue`
- `apps/server/src/routes/settings/systemPrompt.ts`

---

