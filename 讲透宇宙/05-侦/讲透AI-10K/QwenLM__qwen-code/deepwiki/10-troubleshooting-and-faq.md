<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 10 Troubleshooting and FAQ · fetched 2026-11-19 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/design/bun-runtime-boundary.md](docs/design/bun-runtime-boundary.md)
- [docs/design/bun-runtime-boundary.zh-CN.md](docs/design/bun-runtime-boundary.zh-CN.md)
- [docs/developers/roadmap.md](docs/developers/roadmap.md)
- [docs/index.md](docs/index.md)
- [docs/users/common-workflow.md](docs/users/common-workflow.md)
- [docs/users/configuration/_meta.ts](docs/users/configuration/_meta.ts)
- [docs/users/configuration/auth.md](docs/users/configuration/auth.md)
- [docs/users/configuration/model-providers.md](docs/users/configuration/model-providers.md)
- [docs/users/configuration/qwen-ignore.md](docs/users/configuration/qwen-ignore.md)
- [docs/users/configuration/themes.md](docs/users/configuration/themes.md)
- [docs/users/configuration/trusted-folders.md](docs/users/configuration/trusted-folders.md)
- [docs/users/features/headless.md](docs/users/features/headless.md)
- [docs/users/features/sandbox.md](docs/users/features/sandbox.md)
- [docs/users/ide-integration/ide-integration.md](docs/users/ide-integration/ide-integration.md)
- [docs/users/integration-github-action.md](docs/users/integration-github-action.md)
- [docs/users/overview.md](docs/users/overview.md)
- [docs/users/quickstart.md](docs/users/quickstart.md)
- [docs/users/support/Uninstall.md](docs/users/support/Uninstall.md)
- [docs/users/support/tos-privacy.md](docs/users/support/tos-privacy.md)
- [docs/users/support/troubleshooting.md](docs/users/support/troubleshooting.md)
- [packages/cli/src/ui/utils/updateCheck.test.ts](packages/cli/src/ui/utils/updateCheck.test.ts)
- [packages/cli/src/ui/utils/updateCheck.ts](packages/cli/src/ui/utils/updateCheck.ts)
- [packages/cli/src/utils/installationInfo.test.ts](packages/cli/src/utils/installationInfo.test.ts)
- [packages/cli/src/utils/installationInfo.ts](packages/cli/src/utils/installationInfo.ts)
- [packages/cli/src/utils/updateEventEmitter.ts](packages/cli/src/utils/updateEventEmitter.ts)
- [scripts/lib/runtime-archive-cache.js](scripts/lib/runtime-archive-cache.js)
- [scripts/lib/standalone-runtime-pins.js](scripts/lib/standalone-runtime-pins.js)
- [scripts/test-standalone-runtimes.mjs](scripts/test-standalone-runtimes.mjs)
- [scripts/tests/runtime-archive-cache.test.js](scripts/tests/runtime-archive-cache.test.js)

</details>



## Purpose and Scope

This wiki page provides comprehensive technical troubleshooting guidance for common failures, edge cases, and diagnostic workflows encountered when operating `qwen-code`. It covers authentication errors, provider resolution failures, sandbox and container startup issues, Model Context Protocol (MCP) connectivity, daemon/port and origin problems, performance optimization on large repositories, LSP startup failures, update check timeouts, safe-mode isolation, and log collection protocols.

---

## Diagnostic Overview

The system startup sequence processes configuration, initializes sandboxes, validates authentication credentials, and discovers MCP servers before rendering the terminal interface. The following diagram bridges natural language problem descriptions to the underlying code entities and functions responsible for each subsystem.

**Startup Failure Points and Code Entity Mapping**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Config["Malformed settings.json"]
        NL_Sandbox["Docker / sandbox-exec failure"]
        NL_Auth["Invalid authentication or missing key"]
        NL_MCP["MCP server unreachable"]
    end

    subgraph CodeSpace["Code Entity Space"]
        loadSettings["loadSettings()\n(packages/cli/src/config/settings.ts)"]
        startSandbox["start_sandbox()\n(packages/cli/src/utils/sandbox.ts)"]
        validateAuth["validateAuthMethod()\n(packages/cli/src/config/auth.ts)"]
        initMCP["ToolRegistry.discoverAllTools()\n(packages/core/src/tools/tool-registry.ts)"]
    end

    NL_Config --> loadSettings
    NL_Sandbox --> startSandbox
    NL_Auth --> validateAuth
    NL_MCP --> initMCP

    loadSettings -- "Parse Error" --> F1["SettingsCorruptedDialog"]
    startSandbox -- "Fatal Error" --> F2["FatalSandboxError"]
    validateAuth -- "Missing Key" --> F3["AuthDialog"]
    initMCP -- "Transport Error" --> F4["McpClientManager"]
```

Sources: [packages/cli/src/gemini.tsx:36-54](), [packages/cli/src/ui/App.tsx:20-86](), [packages/cli/src/utils/sandbox.ts:216-222](), [packages/cli/src/config/config.ts:85-115]()

---

## Authentication Failures

### Symptoms & Implementation

Authentication failures occur when the selected auth type lacks valid credentials or when platform deprecations invalidate cached tokens. 

- **Error: `Qwen OAuth free tier was discontinued on 2026-04-15`** [docs/users/support/troubleshooting.md:12-16]()
- **Error: `No API key provided for auth type 'openai'`**
- **Error: `UNABLE_TO_GET_ISSUER_CERT_LOCALLY` or `unable to get local issuer certificate`** [docs/users/support/troubleshooting.md:18-21]()

### Checklist and Code Mappings

| Check | Code Entity / Location | Description |
|---|---|---|
| Selected Type | `security.auth.selectedType` | Must match a valid auth type enum (`openai`, `gemini`, `anthropic`) [packages/cli/src/config/config.ts:9-10](). |
| Environment Key | `modelProviders[].envKey` | The string in `envKey` must map to an active environment variable [packages/cli/src/config/settingsSchema.ts:42-46](). |
| Env Var Resolution | `resolveEnvVarsInObject` | Resolves `$VAR` references in `settings.json` [packages/cli/src/config/settings.ts:33-33](). |
| Auth Validation | `validateAuthMethod()` | Located in `packages/cli/src/config/auth.ts` to verify credential presence [packages/cli/src/gemini.tsx:36-36](). |

If authentication fails persistently, clear the cached `security.auth.selectedType` in `~/.qwen/settings.json` to trigger the interactive `AuthDialog` on restart [docs/users/support/troubleshooting.md:36-42]().

Sources: [packages/cli/src/config/config.ts:9-10](), [packages/cli/src/config/settings.ts:33-33](), [docs/users/support/troubleshooting.md:10-42]()

---

## Model Not Found Errors

### Symptoms

- `Error: Model 'qwen-max' not found in modelProviders`
- Empty model selection list in the `/model` picker (`ModelDialog`).

### Implementation Details

Model resolution is managed by `ModelRegistry` and `ContentGenerator`. The runtime matches configured model names against the `modelProviders` dictionary.

**Resolution Flow:**
1. `loadCliConfig()` reads the `modelProviders` block from `settings.json` [packages/cli/src/config/config.ts:42-46]().
2. `resolveContentGeneratorConfigWithSources` maps the request to a valid endpoint configuration [packages/core/src/config/config.ts:40-45]().
3. Unmatched models throw a `FatalConfigError` [packages/cli/src/config/settings.ts:11-17]().

Sources: [packages/cli/src/config/config.ts:42-46](), [packages/core/src/config/config.ts:40-45](), [packages/cli/src/config/settings.ts:11-17]()

---

## Sandbox Startup Issues

### Symptoms

- `Error: Docker daemon not running`
- `Operation not permitted` (macOS Seatbelt sandbox execution failure).
- `FatalSandboxError: Failed to pull image`.

### Architecture and Execution

The sandbox subsystem is initialized by `start_sandbox` in `packages/cli/src/utils/sandbox.ts`.

**Sandbox Initialization and Platform Routing**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Docker["Docker daemon stopped"]
        NL_Seatbelt["macOS sandboxing failure"]
    end

    subgraph CodeSpace["Code Entity Space"]
        startSandbox["start_sandbox()\n(packages/cli/src/utils/sandbox.ts)"]
        imageCheck["imageExists()\n(packages/cli/src/utils/sandbox.ts:26)"]
        seatbeltProfile["resolveSeatbeltProfileFile()\n(packages/cli/src/utils/sandbox.ts:89)"]
        dockerSpawn["spawn('docker', ['run', ...])\n(packages/cli/src/utils/sandbox.ts:7)"]
    end

    NL_Docker --> startSandbox
    NL_Seatbelt --> startSandbox
    
    startSandbox --> platformMatch{"process.platform"}
    platformMatch -- "darwin" --> seatbeltProfile
    platformMatch -- "linux/win32" --> imageCheck --> dockerSpawn
```

Sources: [packages/cli/src/utils/sandbox.ts:1-222]()

---

## MCP Server Connection Problems

### Symptoms

- Tool executions against Model Context Protocol (MCP) servers hang or return `Internal Error`.
- `McpClientManager` logs transport initialization failures.

### Troubleshooting Steps

1. **Transport Verification**: MCP supports `stdio`, `sse`, and `StreamableHTTP`. Ensure the server command is executable in the shell path [packages/vscode-ide-companion/schemas/settings.schema.json:6-10]().
2. **Budget Monitoring**: Unresponsive servers exceeding execution budgets trigger budget events via `setOnBudgetEvent` [packages/core/src/config/config.test.ts:156-162]().
3. **Stderr Diagnostics**: Inspect raw transport errors via debug logs stored at `Storage.getDebugLogPath(config.getSessionId())` [packages/cli/src/gemini.tsx:209-209]().

Sources: [packages/core/src/config/config.test.ts:156-162](), [packages/cli/src/gemini.tsx:209-209]()

---

## Daemon, Port, and Origin Issues

### Symptoms

- Attachment uploads return `HTTP 413 Payload Too Large` when running behind a reverse proxy connected to `qwen serve`.
- Origin mismatch or CORS rejections when embedding Web Shell instances.

### Resolution

Proxies frequently enforce strict request body limits before traffic reaches `qwen serve`. To bypass strict limits without altering proxy configurations, ensure the TypeScript SDK and daemon support `session_attachment_chunk_upload`. Attachments larger than 512 KiB are transmitted in 512 KiB chunks [docs/users/support/troubleshooting.md:65-71](). For proxies enforcing limits below 512 KiB, raise the proxy request-body ceiling [docs/users/support/troubleshooting.md:65-71]().

Sources: [docs/users/support/troubleshooting.md:65-71]()

---

## Large Repository Performance

### Symptoms

- Terminal UI rendering becomes sluggish during agent execution.
- LLM context window limits are reached rapidly.

### Optimization Strategies

1. **`.qwenignore` Configuration**: Exclude build artifacts, dependency directories (`node_modules`), and version control metadata (`.git`) from agent traversal [packages/core/src/config/config.ts:183-183]().
2. **Context Compression**: `ChatCompressionService` monitors token accumulation and triggers `findCompressSplitPoint` to summarize historical turns [packages/core/src/config/config.ts:124-126]().
3. **Memory Pressure Monitoring**: `MemoryPressureMonitor` observes V8 heap utilization. High memory pressure triggers automatic heap limit adjustments via `getNodeMemoryArgs` [packages/cli/src/gemini.tsx:148-177]().

Sources: [packages/core/src/config/config.ts:124-183](), [packages/cli/src/gemini.tsx:148-177]()

---

## LSP Server Startup Failures

### Symptoms

- Code intelligence tools (go-to-definition, symbol search) fail.
- `NativeLspService` registers `failedServers`.

### Diagnostic Steps

- **Configuration File**: Verify `.lsp.json` server definitions and binary paths [packages/cli/src/config/config.test.ts:33-33]().
- **Workspace Trust**: LSP services require workspace trust validation (`isWorkspaceTrusted`) [packages/cli/src/config/config.ts:81-81]().
- **Status Inspection**: Query the status snapshot via daemon telemetry or log inspection [packages/cli/src/config/config.test.ts:74-90]().

Sources: [packages/cli/src/config/config.test.ts:33-90](), [packages/cli/src/config/config.ts:81-81]()

---

## Update Check Timeouts and Network Failures

### Implementation

Version checking via `fetchGlobalNpmUpdateInfo` and `runGlobalNpm` is bounded by `FETCH_TIMEOUT_MS` (5000ms) to prevent slow npm registries or corporate proxies from hanging startup [packages/cli/src/ui/utils/updateCheck.ts:35-38](). 

Network errors are classified by `classifyUpdateCheckError()` into `timeout`, `offline`, or `registry` failure reasons [packages/cli/src/ui/utils/updateCheck.ts:63-106](). If the registry stalls, `UpdateCheckTimeoutError` is raised, allowing commands like `/update` to report a non-blocking warning rather than hanging [packages/cli/src/ui/utils/updateCheck.ts:46-51]().

Sources: [packages/cli/src/ui/utils/updateCheck.ts:28-126]()

---

## Safe Mode Isolation for Customizations

### Usage

When a customization (extension, hook, skill, MCP server, or custom subagent) disrupts operation, start the CLI in safe mode [docs/users/support/troubleshooting.md:58-63]():

```bash
qwen --safe-mode
```

Alternatively, set the environment variable `QWEN_CODE_SAFE_MODE=true` [docs/users/support/troubleshooting.md:61-61](). Safe mode suppresses ambient settings, custom MCP servers, hooks, and extensions while preserving CLI flags like `--yolo` and `--approval-mode` [docs/users/support/troubleshooting.md:58-63]().

Sources: [docs/users/support/troubleshooting.md:58-63]()

---

## Filing a Bug Report

When persistent failures occur, generate a complete diagnostic report:

1. **Capture Debug Logs**: Run with verbose debugging enabled (`DEBUG=* qwen`). Logs are persisted under `~/.qwen/debug/` [docs/users/support/troubleshooting.md:1-72]().
2. **Execute `/bug`**: Invoke the built-in slash command inside the interactive session. This triggers `bugCommand.ts`, which compiles sanitized system metadata and environment details.
3. **Submit**: Open an issue on the [GitHub Issues tracker](https://github.com/QwenLM/qwen-code/issues) with the generated report [docs/users/support/troubleshooting.md:1-72]().

Sources: [packages/cli/src/gemini.tsx:209-209](), [docs/users/support/troubleshooting.md:1-72]()

---

