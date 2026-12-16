<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Secondary Views & UI Server · fetched 2026-11-13 -->

# Secondary Views & UI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/inbox-composer-actions.png](docs/images/inbox-composer-actions.png)
- [docs/screenshots/inbox-latest-message.png](docs/screenshots/inbox-latest-message.png)
- [docs/screenshots/prompt-resize-after.png](docs/screenshots/prompt-resize-after.png)
- [docs/screenshots/prompt-resize-before.png](docs/screenshots/prompt-resize-before.png)
- [plugins/web-ui/package-lock.json](plugins/web-ui/package-lock.json)
- [plugins/web-ui/package.json](plugins/web-ui/package.json)
- [plugins/web-ui/server/index.ts](plugins/web-ui/server/index.ts)
- [plugins/web-ui/src/connectors.ts](plugins/web-ui/src/connectors.ts)
- [plugins/web-ui/src/context-model.ts](plugins/web-ui/src/context-model.ts)
- [plugins/web-ui/src/deploys.ts](plugins/web-ui/src/deploys.ts)
- [plugins/web-ui/src/draft-review.ts](plugins/web-ui/src/draft-review.ts)
- [plugins/web-ui/src/inbox.ts](plugins/web-ui/src/inbox.ts)
- [plugins/web-ui/src/markdown-sanitize.ts](plugins/web-ui/src/markdown-sanitize.ts)
- [plugins/web-ui/src/model-options.ts](plugins/web-ui/src/model-options.ts)
- [plugins/web-ui/src/pi-models.ts](plugins/web-ui/src/pi-models.ts)
- [plugins/web-ui/src/session-scope.ts](plugins/web-ui/src/session-scope.ts)
- [plugins/web-ui/src/skills.ts](plugins/web-ui/src/skills.ts)
- [plugins/web-ui/src/ui.ts](plugins/web-ui/src/ui.ts)
- [plugins/web-ui/test/composer-source.test.ts](plugins/web-ui/test/composer-source.test.ts)
- [plugins/web-ui/test/context-model-source.test.ts](plugins/web-ui/test/context-model-source.test.ts)
- [plugins/web-ui/test/field-select-source.test.ts](plugins/web-ui/test/field-select-source.test.ts)
- [plugins/web-ui/test/inbox-context.test.ts](plugins/web-ui/test/inbox-context.test.ts)
- [plugins/web-ui/test/inbox-followup-draft.test.ts](plugins/web-ui/test/inbox-followup-draft.test.ts)
- [plugins/web-ui/test/inbox-source.test.ts](plugins/web-ui/test/inbox-source.test.ts)
- [plugins/web-ui/test/markdown-sanitize.test.ts](plugins/web-ui/test/markdown-sanitize.test.ts)
- [plugins/web-ui/test/model-options.test.ts](plugins/web-ui/test/model-options.test.ts)
- [plugins/web-ui/test/pi-models.test.ts](plugins/web-ui/test/pi-models.test.ts)
- [plugins/web-ui/test/renderable-image-source.test.ts](plugins/web-ui/test/renderable-image-source.test.ts)
- [plugins/web-ui/test/sandbox-link-download.test.ts](plugins/web-ui/test/sandbox-link-download.test.ts)
- [src/api/routes/keychain.ts](src/api/routes/keychain.ts)
- [src/credentials/keychain.ts](src/credentials/keychain.ts)
- [src/slack/delivery.ts](src/slack/delivery.ts)
- [test/custom-provider-boot-wiring.test.ts](test/custom-provider-boot-wiring.test.ts)
- [test/keychain.test.ts](test/keychain.test.ts)
- [test/model-registry.test.ts](test/model-registry.test.ts)

</details>



## Purpose and Scope
This page covers the implementation details of the Web UI plugin's secondary views, management interfaces, model catalog options, static web server, and markdown sanitization subsystem located in `plugins/web-ui/`. This includes the Node.js HTTP static server and proxy bridge (`plugins/web-ui/server/index.ts`), the realtime inbox and draft review engine (`plugins/web-ui/src/inbox.ts`), project contexts, skills management (`plugins/web-ui/src/skills.ts`), scoped session tool counters (`plugins/web-ui/src/session-scope.ts`), model resolution options (`plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`), and the markdown sanitization pipeline.

---

## 1. Web UI Static Server & Core Bridge Proxy

The Web UI server is implemented as a standalone Node.js HTTP server (`plugins/web-ui/server/index.ts`) that serves the compiled Single Page Application (SPA) assets from `dist-web/`, proxies API requests to the headless core, manages auth sessions, and enforces strict security headers.

### Static Asset Routing & Core Proxy
The server handles static asset delivery for files such as JavaScript, CSS, Web Manifests, and icons (`plugins/web-ui/server/index.ts`), while wrapping backend operations with source-auth signing headers (`plugins/web-ui/server/index.ts`). Authentication operates in two modes: `dev` mode (cookie-based or unsigned test identity) and `portal` mode (verified portal identity headers) (`plugins/web-ui/server/index.ts`).

```mermaid
graph TD
  Client["Browser Client"] -->|"HTTP Request / GET /api/*"| Server["node:http Server (plugins/web-ui/server/index.ts)"]
  Server -->|"Static Files"| Static["dist-web/ Asset Store"]
  Server -->|"Proxy + Source Auth"| Core["Headless Core (CORE_API_URL)"]
  Server -->|"Branding Cache"| Surface["GET /v1/surface-config"]

  subCode1["plugins/web-ui/server/index.ts"] -->|createServer| Server
  subCode2["plugins/web-ui/server/index.ts"] -->|createBrandingCache| Surface
```
*Sources: `plugins/web-ui/server/index.ts`*

### Security Headers & CSP
Every response from the Web UI server is augmented with strict security headers, including a comprehensive Content Security Policy (CSP), strict transport security, and frame restrictions (`plugins/web-ui/server/index.ts`).

Sources: `plugins/web-ui/server/index.ts`

---

## 2. Inbox, Draft Review & Realtime Ledger

The inbox view (`plugins/web-ui/src/inbox.ts`) presents actionable items sourced from loops and external integrations (such as Gmail and Slack). Rather than relying on a bespoke persistence table, the inbox reads directly from the core ledger items API (`plugins/web-ui/test/inbox-source.test.ts`).

### Ledger Item Lifecycle & Sync
Inbox items map 1:1 to ledger entries containing proposal states (`pending`, `processed`, `held`, `actioned`, `dismissed`, `failed`) (`plugins/web-ui/src/inbox.ts`). The frontend maintains local draft edits (`draftEdits`) and coordinates follow-up agent chats attached to individual items (`plugins/web-ui/src/inbox.ts`).

```mermaid
graph TD
  LoopAPI["GET /api/loops/{loopId}/items"] --> InboxState["inboxState.items (plugins/web-ui/src/inbox.ts)"]
  InboxState --> UI["Inbox View & Draft Review Tpl"]
  UI -->|"User Edits Draft"| LocalEdit["draftEdits Map"]
  LocalEdit -->|"POST /api/loops/.../items/.../send"| CoreLedger["Core Ledger API"]

  subCode1["plugins/web-ui/src/inbox.ts"] -->|inboxState| InboxState
  subCode2["plugins/web-ui/src/inbox.ts"] -->|draftOf| LocalEdit
```
*Sources: `plugins/web-ui/src/inbox.ts`, `plugins/web-ui/test/inbox-source.test.ts`*

Sources: `plugins/web-ui/src/inbox.ts`, `plugins/web-ui/test/inbox-source.test.ts`

---

## 3. Secondary Management Views & Scoped Session Contexts

The Web UI manages secondary resources—including skills, crons, files, memory, and deployments—within a consistent scoped session container (`plugins/web-ui/src/session-scope.ts`).

### Scoped Tool Counters
The `scopeToolCount` function computes cached counts for tool items restricted to specific workspace scopes by invoking corresponding API endpoints (e.g., `/api/crons`, `/api/files`, `/api/deployments`, and `/api/skills`) (`plugins/web-ui/src/session-scope.ts`).

```mermaid
graph TD
  Topbar["sessionTopbarTpl (plugins/web-ui/src/session-scope.ts)"] --> ScopeCheck["scopeToolCount(tool, scope)"]
  ScopeCheck --> CacheLookup["toolCountCache (LRU / Map)"]
  CacheLookup -->|"Cache Miss"| APIFetch["Fetch /api/crons, /api/files, /api/skills"]
  APIFetch --> UpdateCount["Render Badge Count on Tool Button"]

  subCode1["plugins/web-ui/src/session-scope.ts"] -->|scopeToolCount| ScopeCheck
  subCode2["plugins/web-ui/src/session-scope.ts"] -->|TOOL_COUNTERS| APIFetch
```
*Sources: `plugins/web-ui/src/session-scope.ts`*

### Skills Management View
The skills view (`plugins/web-ui/src/skills.ts`) supports listing, searching, editing, and creating skills across scopes (`plugins/web-ui/src/skills.ts`). It handles asynchronous fetching of skill descriptions and bodies via `/api/skills/{id}` and manages edit/create validation flows.

Sources: `plugins/web-ui/src/session-scope.ts`, `plugins/web-ui/src/skills.ts`

---

## 4. Model Options, Capabilities & Harness Metadata

Model configuration and metadata are managed across `plugins/web-ui/src/model-options.ts` and `plugins/web-ui/src/pi-models.ts`. These modules map model identifiers to rich UI options, group models by provider (such as Anthropic, OpenAI, OpenRouter), and determine capability flags (effort levels, fast mode, and steer support) (`plugins/web-ui/src/model-options.ts`).

```mermaid
graph TD
  Catalog["ModelMetadata Catalog"] --> BuildOptions["runtimeModelOptions()"]
  HarnessFilter["Approved Harnesses (pi, claude, codex)"] --> BuildOptions
  BuildOptions --> ModelOptionList["ModelOption[] (plugins/web-ui/src/model-options.ts)"]
  ModelOptionList --> ComposerUI["Composer & Settings Pickers"]
  
  subCode1["plugins/web-ui/src/model-options.ts"] -->|runtimeModelOptions| BuildOptions
  subCode2["plugins/web-ui/src/pi-models.ts"] -->|getBaseModel| ModelOptionList
```
*Sources: `plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`*

Sources: `plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`

---

## 5. Markdown Sanitization & Security Pipeline

The web UI utilizes DOMPurify and marked (`plugins/web-ui/package.json`) to safely render untrusted markdown output generated by agents and external sources. The sanitizer module (`plugins/web-ui/src/markdown-sanitize.ts`) strips dangerous executable elements and attributes while preserving styling, formatting, and code blocks.

Sources: `plugins/web-ui/package.json`, `plugins/web-ui/src/markdown-sanitize.ts`

---

