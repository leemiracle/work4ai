<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/camofox.jpg](assets/camofox.jpg)
- [bubblewrap/README.md](bubblewrap/README.md)
- [bubblewrap/home.py](bubblewrap/home.py)
- [bubblewrap/tests/test_bubblewrap_home.py](bubblewrap/tests/test_bubblewrap_home.py)
- [bubblewrap/tests/test_bubblewrap_home_sandbox.py](bubblewrap/tests/test_bubblewrap_home_sandbox.py)
- [bubblewrap/tests/test_bubblewrap_secrets.py](bubblewrap/tests/test_bubblewrap_secrets.py)
- [camofox/camofox_client.py](camofox/camofox_client.py)
- [camofox/camofox_policy.py](camofox/camofox_policy.py)
- [camofox/camofox_tools.py](camofox/camofox_tools.py)
- [camofox/tests/test_camofox_cookies.py](camofox/tests/test_camofox_cookies.py)
- [camofox/tests/test_camofox_sessions.py](camofox/tests/test_camofox_sessions.py)
- [camofox/tests/test_camofox_tools.py](camofox/tests/test_camofox_tools.py)
- [claude-subscription-directsdk/README.md](claude-subscription-directsdk/README.md)
- [claude-subscription-directsdk/admission.py](claude-subscription-directsdk/admission.py)
- [claude-subscription-directsdk/tests/test_admission_breakpoint.py](claude-subscription-directsdk/tests/test_admission_breakpoint.py)
- [claude-subscription-directsdk/tests/test_admission_gzip.py](claude-subscription-directsdk/tests/test_admission_gzip.py)
- [claude-subscription-directsdk/tests/test_admission_proxy.py](claude-subscription-directsdk/tests/test_admission_proxy.py)
- [claude-subscription-directsdk/tests/test_admission_restoration.py](claude-subscription-directsdk/tests/test_admission_restoration.py)
- [claude-subscription-directsdk/tests/test_admission_stable_context.py](claude-subscription-directsdk/tests/test_admission_stable_context.py)
- [claude-subscription-directsdk/tests/test_admission_turn_start.py](claude-subscription-directsdk/tests/test_admission_turn_start.py)
- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)
- [meshy/dashboard/plugin_api.py](meshy/dashboard/plugin_api.py)
- [meshy/desktop/plugin.js](meshy/desktop/plugin.js)
- [meshy/src/active.ts](meshy/src/active.ts)
- [meshy/src/plugin.tsx](meshy/src/plugin.tsx)
- [meshy/src/scope.ts](meshy/src/scope.ts)
- [meshy/src/views.tsx](meshy/src/views.tsx)
- [meshy/tests/active.test.mjs](meshy/tests/active.test.mjs)
- [meshy/tests/desktop.test.mjs](meshy/tests/desktop.test.mjs)
- [meshy/tests/test_plugin_api_tasks.py](meshy/tests/test_plugin_api_tasks.py)

</details>



This page provides full technical definitions for repo-specific terms, architectural concepts, and internal configuration keys used across the `hermes-official-plugins` monorepo. Each entry includes implementation details, data flow mechanisms, and code pointers.

---

## Terminology Reference

### Plugin Catalog Pin
* **Definition**: A specific, reviewed git commit hash in the Hermes plugin catalog index pointing to a tested version of an official or community plugin. 
* **Implementation & Usage**: Hermes avoids floating branches for plugins. When a user runs `hermes plugins install <name>`, the package manager fetches the commit referenced by the catalog entry. Updates occur explicitly via `hermes plugins update` which evaluates the next reviewed pin [README.md:40-50]().
* **Sources**: `README.md`

### `plugin.yaml` / `plugin.json`
* **Definition**: The structural manifest files that define a plugin's identity, entry points, config schemas, and external dependencies.
* **Implementation & Usage**: Located at the root of every plugin directory. `plugin.json` typically specifies JSON schemas for settings under `extensions.com.nousresearch.hermes.config_schema` [meshy/dashboard/plugin_api.py:103-106](), while `plugin.yaml` enumerates runtime metadata, plugin category (e.g., `model-provider`), and external requirements like CLI binaries [claude-subscription-directsdk/README.md:24-37]().
* **Sources**: `meshy/dashboard/plugin_api.py`, `claude-subscription-directsdk/README.md`

### Skill
* **Definition**: A markdown-based capability definition (`SKILL.md`) paired with local execution assets that guides Hermes Agent on how and when to invoke specialized tool routines or workflows.
* **Implementation & Usage**: Placed under a plugin's `skills/` directory (e.g., `meshy-3d SKILL.md`) [README.md](), instructing the model on parameter formatting, cost gating, and post-processing expectations.
* **Sources**: `README.md`, `meshy/dashboard/plugin_api.py`

### MCP Server
* **Definition**: Model Context Protocol server implementation exposing standardized tools and resources over stdio or HTTP.
* **Implementation & Usage**: Many plugins (such as Meshy, Blender, and TouchDesigner) bundle an MCP server process that translates high-level agent tool declarations into low-level API calls or TCP socket bridges (e.g., Blender TCP bridge on `127.0.0.1:9876`) [README.md]().
* **Sources**: `README.md`, `meshy/dashboard/plugin_api.py`

### Admission Relay
* **Definition**: A request-scoped, local HTTP loopback relay intercepting outbound API calls from a managed subprocess (such as the official `claude` CLI) to upstream endpoints (`api.anthropic.com`) [claude-subscription-directsdk/README.md:41-43]().
* **Implementation & Usage**: Implemented in `claude-subscription-directsdk/admission.py`, it inspects payloads, enforces single-request turns, handles response scrubbing, and manages stream chunk serialization.
* **Sources**: `claude-subscription-directsdk/README.md`, `claude-subscription-directsdk/admission.py`

### Cache Breakpoint
* **Definition**: An explicit cache control marker (`cache_control`) embedded within prompt structural blocks (system prompt, tool definitions, or message turns) to maximize prompt caching efficiency.
* **Implementation & Usage**: Managed by `admission.py`, which validates the constraint of a maximum of 4 breakpoints (`MAX_BREAKPOINTS`) and a lookback window (`LOOKBACK`) to prevent upstream caching rejection [claude-subscription-directsdk/admission.py:22-26]().
* **Sources**: `claude-subscription-directsdk/admission.py`

### Carrier
* **Definition**: An external-process or transport abstraction layer inside Hermes core that facilitates wrapper execution around native subprocess providers.
* **Implementation & Usage**: Connects Hermes agent execution loops with process-isolated model CLIs while handling transport streams (`stream-json`) [claude-subscription-directsdk/README.md:7, 47]().
* **Sources**: `claude-subscription-directsdk/README.md`

### Shared Workdir
* **Definition**: A scoped temporary or persistent working directory configured per request or session to support large file staging, prompt caching persistence, and asset handoffs.
* **Implementation & Usage**: Used extensively by the Claude DirectSDK to anchor subprocess executions and by Meshy/Blender plugins for asset generation staging.
* **Sources**: `claude-subscription-directsdk/README.md`, `meshy/dashboard/plugin_api.py`

### Mandatory Thinking
* **Definition**: Architectural policy enforcement ensuring that specific model families or route profiles engage internal chain-of-thought generation before returning tool selections or text responses.
* **Implementation & Usage**: Configured within model catalogs to handle reasoning tokens (`output_reasoning_tokens`) cleanly separated from standard output tokens [langfuse/__init__.py:102-121]().
* **Sources**: `langfuse/__init__.py`

### Asset Index
* **Definition**: A local database or manifest tracking generated artifacts (such as GLB, FBX, or OBJ files) associated with user projects.
* **Implementation & Usage**: Maintained by `meshy/dashboard/plugin_api.py`, recording file paths, sizes, SHA-256 hashes, and upstream task IDs for quick retrieval in Desktop galleries [meshy/dashboard/plugin_api.py:10-16]().
* **Sources**: `meshy/dashboard/plugin_api.py`

### Provenance
* **Definition**: The complete generation history and metadata tracking tree linking a finalized creative asset (e.g., a 3D model) back to its original prompt, source image, settings chain, and tool session ID.
* **Implementation & Usage**: Recorded via `POST /provenance` endpoints in `meshy/dashboard/plugin_api.py` and visualized in Hermes Desktop UI components [meshy/dashboard/plugin_api.py:28-31]().
* **Sources**: `meshy/dashboard/plugin_api.py`

### Locality Tracking
* **Definition**: Runtime awareness mechanisms determining whether a plugin backend and its files reside on the local host machine or a remote compute node.
* **Implementation & Usage**: Implemented in `meshy/src/scope.ts` via `createLocalityTracker` to control whether actions like "Show in folder" execute locally or display remote path warnings [meshy/src/plugin.tsx:46-49]().
* **Sources**: `meshy/src/plugin.tsx`, `meshy/src/scope.ts`

### Element Ref
* **Definition**: Transient identifier tags generated during browser DOM snapshots (e.g., via Camofox) pointing to interactive elements.
* **Implementation & Usage**: Used in `camofox/camofox_tools.py` to interact with page components; element refs become invalid upon navigation or page reloads, triggering refresh assertions (`_TAB_CHANGED_ERROR`) [camofox/camofox_tools.py:78-81]().
* **Sources**: `camofox/camofox_tools.py`

### Snapshot Threshold
* **Definition**: A configured character limit (`browser.snapshot_threshold`) applied to browser accessibility trees before agent consumption.
* **Implementation & Usage**: Enforced in `camofox/camofox_tools.py` via `policy.truncate_snapshot()` to prevent unbounded DOM trees from saturating the model context window [camofox/camofox_tools.py:53-56]().
* **Sources**: `camofox/camofox_tools.py`

### Managed Persistence
* **Definition**: Profile-isolated storage policies ensuring plugin data, state logs, and credentials remain bound to designated directory structures (`~/.hermes/profiles/<profile>/plugins/`) [claude-subscription-directsdk/README.md:37]().
* **Sources**: `claude-subscription-directsdk/README.md`

### Bwrap Profile
* **Definition**: Bubblewrap containerization argument profiles (`sandbox.py`, `binds.py`, `home.py`) defining restricted host namespace binds, home directory masking, and secret redaction.
* **Sources**: `README.md`

### Overlay
* **Definition**: Writable filesystem overlay layers used in containerized or HPC environments (such as Singularity/Apptainer backends) to isolate temporary write operations from read-only base images.
* **Sources**: `README.md`

### Gateway Platform
* **Definition**: Unified messaging abstraction layer (e.g., Home Assistant adapter, X Chat gateway) allowing Hermes to listen to event buses, dispatch notifications, and manage cross-channel user interactions [README.md]().
* **Sources**: `README.md`

### Capture Mode
* **Definition**: Tracing detail level configured in observability plugins (`HERMES_LANGFUSE_CAPTURE` set to `metadata`, `sanitized`, or `full`) controlling PII redaction and payload truncation [langfuse/__init__.py:1-10, langfuse/README.md:113]().
* **Sources**: `langfuse/__init__.py`, `langfuse/README.md`

### `TraceState`
* **Definition**: A thread-safe data class tracking active trace hierarchies, generations, tool calls, and subagent relationships within the Langfuse tracing plugin.
* **Implementation & Usage**: Defined in `langfuse/__init__.py` as `@dataclass class TraceState`, bounded by `_MAX_TRACE_STATE` with LRU-style eviction to prevent memory leaks [langfuse/__init__.py:37-62]().
* **Sources**: `langfuse/__init__.py`

### Model Route vs Profile Route
* **Definition**: Distinction between direct model endpoint mappings (`model route`) and specialized agent behavior/credential execution profiles (`profile route`) utilized by task delegation commands (`delegate_task`) [README.md]().
* **Sources**: `README.md`

### Directive (`::meshy-model`)
* **Definition**: A custom inline UI rendering directive embedded within agent transcript text streams.
* **Implementation & Usage**: Parsed by Hermes Desktop extensions (`meshy/src/plugin.tsx`) to render interactive three.js 3D model viewer cards directly inside chat transcripts [meshy/src/plugin.tsx:1-5]().
* **Sources**: `meshy/src/plugin.tsx`

### Smart Topology
* **Definition**: Automated mesh optimization and conversion routines executed during asset handoffs.
* **Sources**: `README.md`

### Blender Handoff
* **Definition**: Pipeline scripts (`blender_handoff.py`) handling export normalization, format optimization, and geometry inspection between Meshy/Blender integration workflows [README.md]().
* **Sources**: `README.md`

### Tripwire
* **Definition**: Defensive assertion hooks implemented in test harnesses to catch unmocked network calls or unsafe filesystem escapes [meshy/tests/test_plugin_api_tasks.py:153-155]().
* **Sources**: `meshy/tests/test_plugin_api_tasks.py`

---

## Architectural Mapping: Natural Language Space to Code Entity Space

The following diagram maps high-level conceptual subsystems to their concrete implementation classes and modules across the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Admission Relay"]
        B["Tracing State"]
        C["Asset Index"]
        D["Browser Policy"]
    end

    subgraph CodeSpace["Code Entity Space"]
        A --> E["claude-subscription-directsdk/admission.py"]
        B --> F["langfuse/__init__.py::_STATE_LOCK / TraceState"]
        C --> G["meshy/dashboard/plugin_api.py"]
        D --> H["camofox/camofox_policy.py"]
    end

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```
*Sources: `claude-subscription-directsdk/admission.py`, `langfuse/__init__.py`, `meshy/dashboard/plugin_api.py`, `camofox/camofox_policy.py`*

---

## Plugin Subsystem Execution Flow

The sequence below outlines how requests flow from natural language tool invocation through backend proxies and plugin APIs.

```mermaid
sequenceDiagram
    participant Agent as "HermesAgent"
    participant Tool as "camofox_tools.py"
    participant Client as "camofox_client.py"
    participant Policy as "camofox_policy.py"

    Agent->>Tool: "browser_navigate(url)"
    Tool->>Policy: "navigation_policy_error(url)"
    Policy-->>Tool: "Validated URL or Policy Error"
    Tool->>Client: "ensure_tab(task_id, url)"
    Client-->>Tool: "Session & Tab Data"
    Tool-->>Agent: "JSON Response / Truncated Snapshot"
```
*Sources: `camofox/camofox_tools.py`, `camofox/camofox_client.py`, `camofox/camofox_policy.py`*