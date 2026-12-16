<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Tools, Sandbox and Workspace · fetched 2026-11-13 -->

# Tools, Sandbox and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



This page details the implementation of file operations, multimodal reading mechanisms, process execution, workspace windowing, and the sandbox lifecycle within the Long Horizon Harness (`core/python/long-horizon-harness`).

---

## 1. File Operations and the Read Tool Surface

File interactions are mediated through an active `BaseEnvironment` abstraction (`horizon/environment/base.py`), dispatching calls between the local host filesystem (`LocalEnvironment`) and isolated containers (`SandboxEnvironment`). The core file manipulation interface (`horizon/tools/file_ops.py`) implements pagination, security deny-lists, search filtering, and MIME detection.

```mermaid
graph TD
    UserRequest[""User or Agent Prompt""] -->|"Calls Tool"| ReadToolCls[""horizon/tools/read.py:ReadTool""]
    ReadToolCls -->|"Checks MIME Type"| MimeCheck[""horizon/tools/read.py:_default_as_media""]
    MimeCheck -->|"Media Allowed"| MediaBranch[""Multimodal Part Injection""]
    MimeCheck -->|"Text Content"| TextBranch[""horizon/tools/file_ops.py:read_file""]
    TextBranch -->|"Resolves Path"| PathCheck[""horizon/tools/_paths.py:path_under_root""]
    PathCheck -->|"Validates Deny-List"| SecurityCheck[""horizon/tools/file_ops.py:_is_write_denied""]
    SecurityCheck -->|"Executes Read"| FileResult[""Paginated Line-Numbered Output""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for file reading and validation paths.*

Sources: `core/python/long-horizon-harness/horizon/tools/file_ops.py:15-62`, `core/python/long-horizon-harness/horizon/tools/read.py:114-183` [core/python/long-horizon-harness/horizon/tools/file_ops.py:15-62](), [core/python/long-horizon-harness/horizon/tools/read.py:114-183]()

### Implementation Details

- **`file_ops.py`**: Provides foundational functions (`read_file`, `write`, `edit`, `search_files`). All file modifications and retrievals operate against `active_environment().working_dir.resolve()` [core/python/long-horizon-harness/horizon/tools/file_ops.py:60-61]. Security boundaries enforce explicit exclusion of sensitive host files via `_denied_exact_paths()` and `_denied_prefixes()` (such as `.ssh/` and `/etc/shadow`) [core/python/long-horizon-harness/horizon/tools/file_ops.py:196-234]. Source caps are enforced via `tools/_output_overflow.py` and `tools/file_ops.py` (`_MAX_READ_CHARS`), spilling remainder content when limits are exceeded [core/python/long-horizon-harness/docs/context-budget.md:65-65].
- **`ReadTool`**: Inherits from `BaseTool` (`google.adk.tools.base_tool.BaseTool`) [core/python/long-horizon-harness/horizon/tools/read.py:36-114]. Unlike standard functional tools, it implements `process_llm_request` to inject multimodal payloads (images, PDFs, audio, video) as inline `Part` objects directly into the next turn's request context based on `_MEDIA_MIME_ALLOWLIST` [core/python/long-horizon-harness/horizon/tools/read.py:18-70].

Sources: `core/python/long-horizon-harness/horizon/tools/file_ops.py:196-243`, `core/python/long-horizon-harness/horizon/tools/read.py:114-185`, `core/python/long-horizon-harness/docs/context-budget.md:65-65` [core/python/long-horizon-harness/horizon/tools/file_ops.py:196-243](), [core/python/long-horizon-harness/horizon/tools/read.py:114-185](), [core/python/long-horizon-harness/docs/context-budget.md:65-65]()

---

## 2. Process Tools and Terminal Execution

Command-line and shell execution routines are handled via process utilities (`horizon/tools/processes/process.py` and associated terminal handlers). These tools spawn subprocesses within the active execution environment while enforcing environment-level constraints, output stream truncation, and timeout boundaries. Output overflow and truncation are governed by `tools/_output_overflow.py` (`TERMINAL_OUTPUT_LIMIT`, `TERMINAL_OUTPUT_MAX_LINES`), routing long outputs into spill paths under `lha/tool-output/` [core/python/long-horizon-harness/docs/context-budget.md:65-65].

```mermaid
graph TD
    CommandTrigger[""Model Tool Call: terminal()""] -->|"Resolves Environment"| ActiveEnv[""horizon/environment_context.py:active_environment""]
    ActiveEnv -->|"Spawns Process"| ProcSpawn[""horizon/environment/base.py:spawn_process""]
    ProcSpawn -->|"Returns Handle"| ProcHandle[""horizon/environment/process.py:ProcessHandle""]
    ProcHandle -->|"Monitors / Captures"| OutputLimit[""horizon/tools/_output_overflow.py:make_preview""]
    OutputLimit -->|"Truncates or Spills"| FinalResult[""Tool Response Dict""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Process execution pipeline mapping tool invocations to sandbox/host process primitives.*

Sources: `core/python/long-horizon-harness/horizon/tools/processes/process.py:1-50`, `core/python/long-horizon-harness/docs/context-budget.md:65-65` [core/python/long-horizon-harness/horizon/tools/processes/process.py:1-50](), [core/python/long-horizon-harness/docs/context-budget.md:65-65]()

---

## 3. Workspace Windowing and Scoping

The workspace window module (`horizon/workspace_window.py`) supplies a context-aware focus lens for operations inside the working directory. 

### Key Functions and Protocols
- **`resolve_in_window()`**: Resolves a given target path against the active environment root while constraining operations to valid session window directories (`window_dirs()`) [core/python/long-horizon-harness/horizon/workspace_window.py:20-75]. 
- **Design Intent**: Workspace windowing functions as a productivity lens rather than an absolute security boundary. Hard security enforcement is delegated to the environment-level path checks and the tool guardrail chain (`horizon/guardrails/`) [core/python/long-horizon-harness/horizon/workspace_window.py:1-40].

Sources: `core/python/long-horizon-harness/horizon/workspace_window.py:1-80` [core/python/long-horizon-harness/horizon/workspace_window.py:1-80]()

---

## 4. Sandbox Lifecycle and Environment Management

The harness supports dual environment backends configured via `LHA_ENVIRONMENT_BACKEND` (`local` vs `sandbox`), alongside controls for internet access (`LHA_SANDBOX_INTERNET_ACCESS`) which defaults to enabled in local development and default-deny in deployed Cloud Run environments [core/python/long-horizon-harness/docs/configuration.md:64-65].

```mermaid
sequenceDiagram
    autonumber
    participant Client as "Client"
    participant FastAPI as "horizon/fast_api_app.py"
    participant Provider as "horizon/sandbox/provider.py"
    participant SandboxEnv as "horizon/environment/sandbox.py"

    Client->>FastAPI: "POST /lha/sessions (Message)"
    FastAPI->>Provider: "build_environment(user_id, session_id)"
    Provider->>SandboxEnv: "Connect / JWT Route (BYOC Sandbox)"
    SandboxEnv-->>Provider: "Environment Instance Active"
    Provider-->>FastAPI: "Active Environment ContextVar Set"
    FastAPI->>Client: "Stream Response (Isolated Execution)"
```
*Figure 3: Sandbox initialization and JWT-routed reattachment sequence.*

Sources: `core/python/long-horizon-harness/horizon/environment/sandbox.py:1-60`, `core/python/long-horizon-harness/horizon/sandbox/provider.py:1-50`, `core/python/long-horizon-harness/docs/configuration.md:64-65` [core/python/long-horizon-harness/horizon/environment/sandbox.py:1-60](), [core/python/long-horizon-harness/horizon/sandbox/provider.py:1-50](), [core/python/long-horizon-harness/docs/configuration.md:64-65]()

### Lifecycle Stages
1. **Provisioning**: `SandboxProvider` checks runtime image parameters (`LHA_RUNTIME_IMAGE`) and caller service accounts (`LHA_SANDBOX_CALLER_SA`) [core/python/long-horizon-harness/docs/quickstart.md:57-65].
2. **Reattachment**: Warm containers persist between conversation turns via JWT-routed connections, opting into snapshot survival where configured [core/python/long-horizon-harness/README.md:31-32].
3. **Graceful Fallback**: Outside of deployed cloud targets, missing sandbox configurations emit warnings and gracefully fall back to `LocalEnvironment` when explicitly forced [core/python/long-horizon-harness/docs/quickstart.md:57-65].

Sources: `core/python/long-horizon-harness/docs/quickstart.md:57-105`, `core/python/long-horizon-harness/README.md:31-59`, `core/python/long-horizon-harness/docs/configuration.md:64-70` [core/python/long-horizon-harness/docs/quickstart.md:57-105](), [core/python/long-horizon-harness/README.md:31-59](), [core/python/long-horizon-harness/docs/configuration.md:64-70]()

---

