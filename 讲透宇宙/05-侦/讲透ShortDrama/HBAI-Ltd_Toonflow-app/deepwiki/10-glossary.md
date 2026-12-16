<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- apps/mobile/src/server.ts
- apps/server/src/agent/runtime/delegation.ts
- apps/server/src/agent/runtime/types.ts
- apps/server/src/routes/agent.ts
- apps/web/src/components/agent/replyStream.ts
- apps/web/src/components/agent/toolMessage.vue
- apps/web/src/components/agent/types.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts
- electrobun.config.ts
- packages/providers/index.ts
- packages/providers/package.json

</details>



This page defines codebase-specific terms, architectural concepts, and technical jargon used across the Toonflow application. It serves as a comprehensive reference mapping high-level system components and creative abstractions to their underlying code implementations, classes, and file paths.

---

## 1. Core Architecture & Runtimes

Terms related to the core application runtimes, desktop shell, mobile wrappers, and environment configuration.

*   **Electrobun**: The desktop application framework used to build the Toonflow desktop client. It leverages Bun for the main process and provides capabilities for creating native windows and interacting with the operating system.
    *   **Sources:** `electrobun.config.ts:1-63` [electrobun.config.ts:1-63](), `apps/desktop/src/index.ts:1-30` [apps/desktop/src/index.ts:1-30]()
*   **DesktopRuntime**: An API exposed by the Electrobun desktop shell to the embedded server and webview, enabling desktop-specific functionalities like file saving, update management, and protocol handling.
    *   **Sources:** `apps/desktop/src/index.ts:10-25` [apps/desktop/src/index.ts:10-25]()
*   **TOONFLOW_DATA_DIR**: An environment variable that specifies the root directory where Toonflow stores all user-specific data, including settings, workspaces, and agent sessions. If not set, it defaults to a location relative to the application installation.
    *   **Sources:** `apps/desktop/src/index.ts:80-90` [apps/desktop/src/index.ts:80-90](), `apps/mobile/src/server.ts:14-22` [apps/mobile/src/server.ts:14-22]()
*   **WebView2**: A Microsoft Edge-based web rendering engine used by Electrobun on Windows to display the web UI. Its presence is checked during installation and startup.
    *   **Sources:** `apps/desktop/src/index.ts:37-67` [apps/desktop/src/index.ts:37-67]()
*   **GeckoView fallback**: A fallback rendering strategy utilized in mobile environments (such as Android apps) when system WebView capabilities are insufficient, running via a dedicated browser bridge layer.
    *   **Sources:** `apps/mobile/src/server.ts:67-70` [apps/mobile/src/server.ts:67-70]()
*   **HAP (HarmonyOS Ability Package)**: The packaging format for HarmonyOS builds (`compat/ohos`), containing the ArkTS shell, NAPI bridge, and pinned Bun runtime.
    *   **Sources:** `compat/ohos` [compat/ohos]()
*   **browserCapabilities**: A precheck mechanism containing a 12-point feature detection utility (`getMissingBrowserFeatures`) verifying required web APIs before initializing the frontend shell.
    *   **Sources:** `apps/mobile/src/server.ts:6-6` [apps/mobile/src/server.ts:6-6](), `apps/web/src/lib/mobile.ts:1-5` [apps/web/src/lib/mobile.ts:1-5]()

### Runtime Architecture Mapping
This diagram maps high-level runtime concepts to their respective code modules and entry points.

```mermaid
graph TD
    subgraph "Concept Space"
        A["Desktop Shell"]
        B["Mobile Gateway"]
        C["Data Persistence"]
    end

    subgraph "Code Entity Space"
        A --> T1["electrobun.config.ts"]
        A --> T2["apps/desktop/src/index.ts"]
        B --> T3["apps/mobile/src/server.ts"]
        B --> T4["compat/ohos"]
        C --> T5["TOONFLOW_DATA_DIR"]
    end

    T1 -- "configures" --> T2
    T3 -- "sets" --> T5
    T4 -- "packages" --> T3
```
**Sources:** `electrobun.config.ts:1-63` [electrobun.config.ts:1-63](), `apps/desktop/src/index.ts:1-90` [apps/desktop/src/index.ts:1-90](), `apps/mobile/src/server.ts:1-22` [apps/mobile/src/server.ts:1-22]()

---

## 2. Plugin Ecosystem Types

Toonflow features an extensible plugin architecture categorized into several distinct types, loaded dynamically across the server and client.

*   **Node**: Visual components rendered on the infinite canvas that perform specific data processing or generation tasks (e.g., `imageGenerationNode`, `videoGenerationNode`).
    *   **Sources:** `packages/nodes/imageGenerationNode` [packages/nodes/imageGenerationNode](), `packages/nodes/videoGenerationNode` [packages/nodes/videoGenerationNode]()
*   **Tool**: Agent-callable functions that extend the capabilities of AI agents, allowing them to interact with the canvas, workspace, file system, or external services.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:8-15` [apps/server/src/agent/runtime/index.ts:8-15]()
*   **Skill**: Markdown-based configurations (`SKILL.md`) that define agent behaviors, prompts, and domain workflows, enabling flexible and dynamic agent execution.
    *   **Sources:** `packages/skills` [packages/skills]()
*   **Provider**: Abstractions for integrating language and media model APIs, allowing Toonflow to support pluggable AI services.
    *   **Sources:** `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20](), `packages/providers/package.json:1-19` [packages/providers/package.json:1-19]()
*   **Ext (File Extension)**: Plugins handling custom file types, providing custom viewers, editors, or handlers within the application via UMD bundles.
    *   **Sources:** `packages/extScaffold` [packages/extScaffold]()
*   **Agent**: Specialized autonomous AI worker types configured with specific system prompts, tools, and delegation rules.
    *   **Sources:** `apps/server/src/agent/runtime/delegation.ts:1-20` [apps/server/src/agent/runtime/delegation.ts:1-20]()

### Plugin System Architecture
```mermaid
graph TD
    subgraph "Plugin Categories"
        N["Node"]
        T["Tool"]
        S["Skill"]
        P["Provider"]
        E["Ext"]
        AG["Agent"]
    end

    subgraph "Code Implementations"
        N --> PN["packages/nodes/"]
        T --> PT["packages/tools/"]
        S --> PS["packages/skills/"]
        P --> PP["packages/providers/"]
        E --> PE["packages/extScaffold/"]
        AG --> PA["apps/server/src/agent/"]
    end
```
**Sources:** `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20](), `apps/server/src/agent/runtime/index.ts:1-20` [apps/server/src/agent/runtime/index.ts:1-20]()

---

## 3. AI Agent Architecture & Sessions

Terms related to the server-side agent runtime, conversation persistence, and multi-agent communication.

*   **SessionManager**: A class from the `@earendil-works/pi-coding-agent` SDK responsible for managing agent conversation sessions, including persistence to JSONL files under `.agent/sessions`.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:6-8` [apps/server/src/agent/runtime/index.ts:6-8](), `apps/server/src/agent/runtime/sessions.ts:4-15` [apps/server/src/agent/runtime/sessions.ts:4-15]()
*   **ActiveAgentSession**: An object representing a currently running agent session, holding its history, communication channels (`send` function), active tools, and an abort controller.
    *   **Sources:** `apps/server/src/agent/runtime/sessions.ts:22-30` [apps/server/src/agent/runtime/sessions.ts:22-30]()
*   **Sub-agent**: An agent delegated a specific task by a parent agent. Sub-agents maintain their own sessions and communicate results back via `reportToParent`.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:15-18` [apps/server/src/agent/runtime/index.ts:15-18](), `apps/server/src/agent/runtime/delegation.ts:1-15` [apps/server/src/agent/runtime/delegation.ts:1-15]()
*   **Mention**: A mechanism for an agent or user to reference specific files, assets, or canvas nodes within a conversation. Mentions are validated and converted into structured context.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:5-14` [apps/server/src/agent/runtime/types.ts:5-14](), `apps/server/src/routes/agent.ts:12-15` [apps/server/src/routes/agent.ts:12-15]()
*   **Compaction**: The process of summarizing or condensing agent conversation history to manage context window limits and improve token efficiency.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:36-36` [apps/server/src/agent/runtime/types.ts:36-36]()
*   **Team**: A collection of agents designed to collaborate on complex creative tasks, defined by configuration files (`team.json`), member lists, and shared knowledge bases.
    *   **Sources:** `packages/teams` [packages/teams]()
*   **A2A (Agent-to-Agent)**: Protocol and settings enabling remote or local communication between separate Toonflow agent instances.
    *   **Sources:** `apps/web/src/components/settings/panels/deviceLink.vue:1-30` [apps/web/src/components/settings/panels/deviceLink.vue:1-30]()
*   **MCP (Model Context Protocol)**: A protocol enabling AI models to interact with external tools, resources, and prompt servers. Toonflow exposes its internal workspace and node tools via an MCP server implementation.
    *   **Sources:** `packages/mcp` [packages/mcp](), `apps/mobile/src/server.ts:133-135` [apps/mobile/src/server.ts:133-135]()
*   **ModelVerse / MiniMax H3**: High-performance media provider implementations (such as `compshare`) handling asynchronous task polling, image/video generation capabilities, and billing integration.
    *   **Sources:** `packages/providers/src/media/compshare.ts` [packages/providers/src/media/compshare.ts](), `packages/providers/index.ts:8-20` [packages/providers/index.ts:8-20]()

---

## 4. Canvas & Interactive Bridge

Terms related to the Vue Flow infinite canvas workspace and its integration with the AI agent runtime.

*   **Infinite Canvas**: The primary user interface workspace built with Vue Flow, allowing users to arrange and wire nodes in a free-form spatial layout.
    *   **Sources:** `apps/web/src/pages/workspace/panels/canvas/index.vue:1-114` [apps/web/src/pages/workspace/panels/canvas/index.vue:1-114]()
*   **CanvasContext**: An interface exposed to the AI agent providing methods to query canvas node states, inspect outputs, and create or update nodes dynamically.
    *   **Sources:** `apps/server/src/routes/agent.ts:40-42` [apps/server/src/routes/agent.ts:40-42]()
*   **canvasCall**: A structured round-trip message format allowing the AI agent to invoke operations on the infinite canvas through the `CanvasContext`.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:38-38` [apps/server/src/agent/runtime/types.ts:38-38]()
*   **nodeTools**: A set of helper utilities available to node plugins for managing execution states, displaying errors, and handling parameter bindings.
    *   **Sources:** `packages/nodeScaffold` [packages/nodeScaffold]()
*   **xSender**: The rich message input component in the agent conversation UI supporting prompt editing, file attachments, and mention insertion.
    *   **Sources:** `apps/web/src/components/agent/` [apps/web/src/components/agent/]()
*   **CDP screencast**: A Chromium DevTools Protocol screencast subscription mechanism used by the browser automation tool to stream real-time browser session frames back to the UI.
    *   **Sources:** `packages/tools/browser` [packages/tools/browser]()

---

## 5. Update & Configuration Systems

Terms related to application lifecycle updates, storage backends, and networking protocols.

*   **Update Transaction**: A state-tracked, atomic process executed during application updates (especially on Windows via `updateHelper.cs`) to ensure safe file replacement and rollback capabilities.
    *   **Sources:** `apps/desktop/native/updateHelper.cs` [apps/desktop/native/updateHelper.cs]()
*   **Update Plan**: A metadata structure specifying the target version, hash verification rules, and archive layout for applying updates.
    *   **Sources:** `apps/desktop/scripts/build.ts:1-73` [apps/desktop/scripts/build.ts:1-72]()
*   **Update Manifest**: A JSON file (`-update.json`) generated during release packaging containing artifact hashes, version numbers, and download URLs.
    *   **Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56]()
*   **Patch**: A binary difference file generated via `bspatch` and `zstd` compression to support lightweight incremental client updates.
    *   **Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56]()
*   **conf store**: A persistent JSON-based configuration storage mechanism maintaining user settings, tool configurations, remote connections, and update states.
    *   **Sources:** `apps/server/src/` [apps/server/src/]()
*   **TF-Router**: A centralized API gateway and service provider managing language models, media generation routing, and plugin market requests.
    *   **Sources:** `packages/providers/src/language/tfRouter.ts` [packages/providers/src/language/tfRouter.ts](), `packages/providers/src/media/tfRouter.ts` [packages/providers/src/media/tfRouter.ts]()
*   **Device Link**: A feature enabling peer-to-peer connection between devices (such as mobile clients and desktop servers) sharing workspaces and configuration.
    *   **Sources:** `apps/web/src/lib/mobile.ts:1-84` [apps/web/src/lib/mobile.ts:1-83](), `apps/web/src/components/settings/panels/deviceLink.vue:1-114` [apps/web/src/components/settings/panels/deviceLink.vue:1-114]()
*   **Pairing Code**: A 12-digit security code combined with QR codes used to authenticate and pair secondary client devices with a host Toonflow server instance.
    *   **Sources:** `apps/web/src/components/settings/panels/deviceLink.vue:41-57` [apps/web/src/components/settings/panels/deviceLink.vue:41-57]()

### System Workflow Integration Diagram
```mermaid
graph TD
    subgraph "Update & Sync Domain"
        UM["Update Manifest"] --> PT["Patch / bspatch"]
        PT --> UT["Update Transaction (updateHelper.cs)"]
    end

    subgraph "Config & Interop Domain"
        CS["conf store"] --> DL["Device Link"]
        DL --> PC["Pairing Code (12-digit)"]
        TR["TF-Router"] --> PR["Provider Registry"]
    end
```
**Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56](), `apps/web/src/components/settings/panels/deviceLink.vue:1-114` [apps/web/src/components/settings/panels/deviceLink.vue:1-114](), `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20]()