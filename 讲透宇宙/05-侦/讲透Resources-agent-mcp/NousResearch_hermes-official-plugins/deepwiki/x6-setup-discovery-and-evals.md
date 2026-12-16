<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · extra page Setup, Discovery and Evals · fetched 2026-11-16 -->

# Setup, Discovery and Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/.gitignore](claude-subscription-directsdk/.gitignore)
- [claude-subscription-directsdk/LICENSE](claude-subscription-directsdk/LICENSE)
- [claude-subscription-directsdk/__init__.py](claude-subscription-directsdk/__init__.py)
- [claude-subscription-directsdk/conftest.py](claude-subscription-directsdk/conftest.py)
- [claude-subscription-directsdk/directsdk_setup.py](claude-subscription-directsdk/directsdk_setup.py)
- [claude-subscription-directsdk/evals/directsdk_cache_wire.py](claude-subscription-directsdk/evals/directsdk_cache_wire.py)
- [claude-subscription-directsdk/inert_mcp.py](claude-subscription-directsdk/inert_mcp.py)
- [claude-subscription-directsdk/tests/test_admission_one_shot.py](claude-subscription-directsdk/tests/test_admission_one_shot.py)
- [claude-subscription-directsdk/tests/test_directsdk_account_usage.py](claude-subscription-directsdk/tests/test_directsdk_account_usage.py)
- [claude-subscription-directsdk/tests/test_directsdk_config_dir.py](claude-subscription-directsdk/tests/test_directsdk_config_dir.py)
- [claude-subscription-directsdk/tests/test_directsdk_discovery.py](claude-subscription-directsdk/tests/test_directsdk_discovery.py)
- [claude-subscription-directsdk/tests/test_directsdk_identity.py](claude-subscription-directsdk/tests/test_directsdk_identity.py)
- [claude-subscription-directsdk/tests/test_directsdk_setup.py](claude-subscription-directsdk/tests/test_directsdk_setup.py)
- [claude-subscription-directsdk/tests/test_directsdk_telemetry.py](claude-subscription-directsdk/tests/test_directsdk_telemetry.py)
- [claude-subscription-directsdk/tests/test_directsdk_vision.py](claude-subscription-directsdk/tests/test_directsdk_vision.py)
- [claude-subscription-directsdk/tests/test_host_streaming.py](claude-subscription-directsdk/tests/test_host_streaming.py)

</details>



## Purpose and Scope
This page documents the initialization, setup probes, CLI discovery, configuration directory handling, telemetry policies, vision routing declarations, and account usage calculations for the `claude-subscription-directsdk` plugin. It also covers the offline evaluation harnesses (`evals/`) and the inert Model Context Protocol (MCP) shim.

---

## 1. CLI Resolution and Setup-Time Probes
The setup layer relies on probing the local `claude` executable without initiating a live Messages inference request. Authentication status checks (`auth status`) inspect the local credential store, and the initialization handshake (`initialize`) enumerates available models [claude-subscription-directsdk/directsdk_setup.py:1-8].

### Binary Resolution Architecture
When determining the path to the `claude` executable, `_resolve` evaluates explicit user settings, the active environment's `PATH`, and well-known installation prefixes for GUI or service-launched environments (where standard shell profiles are omitted) [claude-subscription-directsdk/directsdk_setup.py:32-52].

```mermaid
graph TD
    Start["_resolve(command, env)"] --> CheckExplicit["Check explicit command or CLAUDE_SUBSCRIPTION_DIRECTSDK_COMMAND"]
    CheckExplicit --> FoundExplicit{Found & Executable?}
    FoundExplicit -- Yes --> ReturnPath["Return absolute command list"]
    FoundExplicit -- No --> CheckPath["Check shutil.which('claude') with env PATH"]
    CheckPath --> FoundPath{Found?}
    FoundPath -- Yes --> ReturnPath
    FoundPath -- No --> CheckDefault{Head == 'claude'?}
    CheckDefault -- No --> ReturnNone["Return None"]
    CheckDefault -- Yes --> ScanPrefixes["Scan _HOME_PREFIXES and _SYSTEM_PREFIXES via _install_prefixes(env)"]
    ScanPrefixes --> FoundPrefix{Found in Prefixes?}
    FoundPrefix -- Yes --> ReturnPath
    FoundPrefix -- No --> ReturnNone

    sub5["Sources: claude-subscription-directsdk/directsdk_setup.py:38-52"]
    style Start fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/directsdk_setup.py:38-52]()

---

## 2. Profile Registration and Model Capabilities
The provider is registered via `ClaudeOAuthDirectSDKProfile`, which extends `ProviderProfile` to provide custom context length calculations, cost estimations using native list-price structures, and tool discovery [claude-subscription-directsdk/__init__.py:81-124].

```mermaid
graph TD
    Init["__init__.py register_provider"] --> Profile["ClaudeOAuthDirectSDKProfile"]
    Profile --> GetContext["get_model_context_length(model)"]
    Profile --> GetCost["get_usage_cost(model, usage)"]
    Profile --> CreateClient["create_client(**kwargs) -> Client"]
    Profile --> FetchModels["fetch_models() -> discover_models()"]
    Profile --> SetupStat["setup_status() -> directsdk_setup.setup_status()"]

    sub6["Sources: claude-subscription-directsdk/__init__.py:81-138"]
    style Init fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/__init__.py:81-138]()

### Vision Declarations
Vision capabilities are declared on a per-model basis rather than provider-wide [claude-subscription-directsdk/tests/test_directsdk_vision.py:8-27]. This ensures that native route execution handles multi-modal inputs appropriately without prematurely routing arbitrary unpinned model screen captures.

Sources: [claude-subscription-directsdk/tests/test_directsdk_vision.py:8-27]()

---

## 3. Configuration Directories, Telemetry, and Traffic Policy
The plugin manages child process environments to enforce active profile configurations, suppress non-essential traffic if requested, and prevent unwanted self-updates or terminal title polling [claude-subscription-directsdk/directsdk_setup.py:54-125].

```mermaid
graph TD
    EnvIn["_child_env(env)"] --> ApplyConfig["apply_config_dir(child)"]
    ApplyConfig --> CheckConfigSetting["Read claude_config_dir setting or CLAUDE_SUBSCRIPTION_DIRECTSDK_CONFIG_DIR"]
    CheckConfigSetting --> SetNativeDir["Set CLAUDE_CONFIG_DIR in env"]
    SetNativeDir --> ApplyTraffic["apply_traffic_policy(child)"]
    ApplyTraffic --> AddAlwaysQuiet["Inject ALWAYS_QUIET flags (DISABLE_AUTOUPDATER, DISABLE_FEEDBACK_COMMAND, CLAUDE_CODE_DISABLE_TERMINAL_TITLE)"]
    AddAlwaysQuiet --> CheckTelemetry{"telemetry_enabled()?"}
    CheckTelemetry -- Yes --> ReturnEnv["Return modified env"]
    CheckTelemetry -- No --> AddQuietTraffic["Inject QUIET_TRAFFIC flags (DISABLE_TELEMETRY, etc.)"]
    AddQuietTraffic --> ReturnEnv

    sub7["Sources: claude-subscription-directsdk/directsdk_setup.py:99-125"]
    style EnvIn fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/directsdk_setup.py:99-125]()

---

## 4. Account Usage and Plan Limits
Plan limits and rate usage are parsed from Claude Code's internal control responses (`get_usage`) via `usage_windows()` [claude-subscription-directsdk/__init__.py:51-78]. 

### Usage Parsing Logic
- Iterates through `limits` entries in the payload, mapping keys (such as `session` or `weekly_all`) to user-facing labels (`LIMIT_LABELS`) [claude-subscription-directsdk/__init__.py:29-66].
- Falls back to `LEGACY_WINDOWS` if top-level window structures are present [claude-subscription-directsdk/init.py:30-32, 68-73].
- Parses ISO 8601 timestamps into UTC-aware `datetime` objects via `_reset_at()` [claude-subscription-directsdk/__init__.py:41-48].
- Gracefully degrades on malformed structures without raising exceptions [claude-subscription-directsdk/__init__.py:52].

Sources: [claude-subscription-directsdk/__init__.py:29-78]()

---

## 5. Evals and Inert MCP Shim
The plugin maintains an offline evaluation harness and a minimal MCP shim to support testing without live Anthropic API keys or credentials.

- **Cache Wire Regressions**: The `evals/directsdk_cache_wire.py` script executes offline native cache-prefix regression tests using a synthetic loopback HTTP server [claude-subscription-directsdk/evals/directsdk_cache_wire.py:1-125]. It validates exact cached-prefix reuse across multi-turn tool loops without retaining raw traces or fixtures [claude-subscription-directsdk/evals/directsdk_cache_wire.py:5-9].
- **Inert MCP Shim**: Provides a fallback zero-operation server stub (`inert_mcp.py`) for environments requiring MCP protocol compliance without backing daemon execution.

Sources: [claude-subscription-directsdk/evals/directsdk_cache_wire.py:1-125]()

---

