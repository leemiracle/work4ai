<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 2 Core Architecture — Plugin Engine and Host Management · fetched 2026-11-13 -->

# Core Architecture — Plugin Engine and Host Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)

</details>



This page provides a high-level overview of the core architecture of `dsh-purge-community`, detailing how the plugin integrates with the Cordis framework, manages host discovery, performs surface detection, and coordinates its supporting modules. 

The plugin follows a local-first design pattern, operating directly against DeepSeek Harness (DSH) installations via file patching, runtime prompt injection, and diagnostic validation.

---

## 2.1 Cordis Framework Integration and Plugin Lifecycle

The `dsh-purge-community` plugin is built as an extension for the Cordis dependency injection and plugin framework. The main entry point is defined in `lib/index.js`, which exports the plugin identity name and its required Cordis service dependencies [lib/index.js:54-58]().

```javascript
export const name = "dsh-purge-community";
export const inject = ["systemPrompt", "tools"];
```

The plugin lifecycle centers around two primary phases: **Host Patching (Apply)** and **Runtime Injection (Inject)**. During the apply phase, files on disk are modified to remove harness restrictions and enable deep integrations. During the runtime phase, Cordis injects system prompts and tools into active agent sessions dynamically.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Registration"] --> B["Host Application"]
      B --> C["Runtime Injection"]
    end
    subgraph "Code Entity Space"
      D["lib/index.js:name"] --> E["lib/core.js:applyPatches"]
      E --> F["lib/identity.js:rewritePromptAssembly"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Bridging Natural Language lifecycle states to core code entities.*

Sources: `lib/index.js:54-58`, `lib/core.js:1-46`

---

## 2.2 Host Discovery and Runtime Environment (`aiBase`, `DSH_HOME`)

Host discovery determines where the DeepSeek Harness runtime and agent instruction packages reside on the local system. The core module (`lib/core.js`) implements workspace path resolution, locating the user's home directory (`DSH_HOME`) and the AI base instruction paths (`aiBase`) [lib/core.js:173-192]().

Host discovery scans known installation layouts, checking for package manifests such as `@deepseek-ai/dsh-agent-instructions` and verifying directory structures via `isAiBase` checks [lib/core.js:173-176](). This ensures that the patch engine targets the correct package instances across multiple profiles or portable installations.

```mermaid
graph TD
    A[StartHostDiscovery] --> B["Find DSH_HOME"]
    B --> C["Scan aiBase Paths"]
    C --> D{"Is Valid aiBase?"}
    D -- Yes --> E["Resolve Target Module Root"]
    D -- No --> F["Fallback to Default Path"]
```
*Diagram 2: Host discovery and path resolution flow.*

Sources: `lib/core.js:173-192`, `lib/index.js:6-8`

---

## 2.3 Surface Detection and Platform Adaptation

The plugin supports multiple execution surfaces, primarily distinguishing between desktop applications (Electron-based) and web-based deployments. Surface detection is handled via `detectSurface` and `adapterFor` utilities located in `lib/surface.js` and invoked within core modules [lib/core.js:42]().

Surface detection inspects the environment to determine whether operations should target sealed `app.asar` archives (common in desktop installations) or standard directory trees (common in web and development setups). Platform adapters handle file system abstractions (`hostFs` vs standard `fs`), ensuring that patch applications remain transparent across Linux, macOS, and Windows.

Sources: `lib/core.js:27-42`, `lib/index.js:6-8`

---

## 2.4 Core Supporting Modules: Relationships Between `core.js`, `index.js`, and Subsystems

The codebase delegates responsibilities across specialized modules coordinated by `lib/index.js` and `lib/core.js`:

- **`lib/index.js`**: Serves as the primary Cordis plugin interface, registering commands, setting up preference management, and orchestrating status rendering [lib/index.js:1-53]().
- **`lib/core.js`**: Manages low-level host file operations, path memoization, patch group aggregations, and filesystem probes [lib/core.js:1-46]().
- **Supporting Modules**: Specialized domains such as updates (`lib/update.js`), self-checks (`lib/selfcheck.js`), and rewinds (`lib/rewind.js`) operate as decoupled subsystems called by the core entrypoints [lib/index.js:18-38]().

---

## Child Pages

For detailed deep dives into specific architectural subsystems, refer to the following child pages:

- [Patch Engine — Definitions, Application, and Verification](#2.1) — Detailed breakdown of patch aggregation (`ALL_PATCHES`), replace patterns, hit-count invariants, and patch status states.
- [Prompt Assembly and Identity System](#2.2) — Covers prompt injection pipelines, identity overlays, and escape handling.
- [Self-Check and Diagnostics System](#2.3) — Explains the 25-layer diagnostic verification framework and anchor drift detection.
- [Rules, Skills, and Presets](#2.4) — Details workspace rule management, skill definitions, and the `unrestricted` preset architecture.

---

