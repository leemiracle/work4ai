<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · extra page Semantic Tracing & Session State · fetched 2026-11-16 -->

# Semantic Tracing & Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [ida_mcp/paths.py](ida_mcp/paths.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



## Purpose and Scope
This section details the semantic tracing architecture and session state management of the `ida_mcp` package. It covers the implementation of the thread-safe `_TraceLogger` class, the schema-1 JSONL trace format, lazy trace creation and record buffering, call ID correlation, agent session-path metadata handling, and filesystem state directory resolution handled by `ida_mcp/paths.py` with support for legacy Nexus sessions.

---

## 1. State Directory Resolution (`ida_mcp/paths.py`)
State persistence for `ida-mcp` is decoupled from `ida-nexus` to allow independent versioning and relocation. Filesystem path resolution is encapsulated in `ida_mcp/paths.py`.

The primary state directory defaults to IDA's user directory (`.idapro` on POSIX or `APPDATA/Hex-Rays/IDA Pro` on Windows), overridden by the `IDAUSR` environment variable, appending a `mcp/` subdirectory. This can be completely overridden by setting `IDA_MCP_STATE_DIR` (`STATE_DIR_ENVIRONMENT_VARIABLE`) [ida_mcp/paths.py:10-37]().

```mermaid
graph TD
    Env[EnvironmentVariable] -->|Check IDA_MCP_STATE_DIR| CustomState[Path: custom state dir]
    Env -->|Fallback to IDAUSR| IdaUsr[Path: get_idausr_dir]
    IdaUsr -->|POSIX| DefaultPosix[Path: home/.idapro/mcp]
    IdaUsr -->|Windows| DefaultWin[Path: APPDATA/Hex-Rays/IDA Pro/mcp]
    
    sub:Code["ida_mcp/paths.py"]
    CustomState -->|get_mcp_state_dir| StateDir[Path: MCP State Directory]
    DefaultPosix -->|get_mcp_state_dir| StateDir
    DefaultWin -->|get_mcp_state_dir| StateDir
    
    NexusEnv[EnvironmentVariable: IDA_NEXUS_STATE_DIR] -->|get_legacy_sessions_dir| LegacyDir[Path: nexus_state/sessions]
    StateDir -->|sessions subpath| PrimarySessions[Path: mcp/sessions]
    
    PrimarySessions -->|default_sessions_dirs| Merged[Tuple: Primary & Legacy Sessions Dirs]
    LegacyDir -->|default_sessions_dirs| Merged
```
*Figure 1: State directory resolution and legacy session merging pipeline.*

Sources: `ida_mcp/paths.py:10-58`[], `tests/test_paths.py:1-44`[]

### Key Path Resolution Functions
* `_idausr_dir()`: Resolves IDA's user directory from the `IDAUSR` environment variable (taking the first path if path-separated), or falls back to OS-specific defaults (`APPDATA` on Windows, `~/.idapro` elsewhere) [ida_mcp/paths.py:16-26]().
* `get_mcp_state_dir()`: Returns the directory where `ida-mcp` stores its runtime state. Controlled by `IDA_MCP_STATE_DIR` or defaulting to `_idausr_dir() / "mcp"` [ida_mcp/paths.py:28-37]().
* `get_legacy_sessions_dir()`: Resolves pre-migration sessions under `ida-nexus`'s state directory via `ida_nexus.get_state_dir() / "sessions"` [ida_mcp/paths.py:39-44]().
* `default_sessions_dirs()`: Returns a deduplicated tuple combining `ida-mcp`'s own sessions folder and the legacy Nexus sessions directory to ensure historical transcripts remain visible to dashboard and log inspection commands [ida_mcp/paths.py:46-57]().

Sources: `ida_mcp/paths.py:10-58`[]

---

## 2. The `_TraceLogger` & JSONL Schema-1 Format (`ida_mcp/mcp.py`)
Semantic traces record tool invocations, inputs, results, and protocol lifecycles. They are managed by `_TraceLogger` in `ida_mcp/mcp.py`, which ensures thread safety and structured JSONL logging [ida_mcp/mcp.py:146-155]().

### Serialization and Formatting (`_trace_jsonable`)
Arbitrary Python objects, exceptions, enums, paths, and dataclasses are normalized into JSON-serializable structures using `_trace_jsonable(value)` before being written to disk [ida_mcp/mcp.py:130-144]().

Each record conforms to Schema-1 and includes:
* `schema`: Fixed integer `1` [ida_mcp/mcp.py:177]()
* `ts`: ISO-8601 UTC timestamp (`datetime.now(UTC).isoformat()`) [ida_mcp/mcp.py:178]()
* `mcp_server_id`: A 12-character hexadecimal UUID (`uuid.uuid4().hex[:12]`) [ida_mcp/mcp.py:150](), [ida_mcp/mcp.py:179]()
* `pid`: Operating system process ID (`os.getpid()`) [ida_mcp/mcp.py:180]()
* `event`: String identifier of the event (e.g., `mcp_started`, `tool_call`, `mcp_stopped`) [ida_mcp/mcp.py:181]()
* Additional event-specific fields [ida_mcp/mcp.py:182]()

Sources: `ida_mcp/mcp.py:130-192`[]

---

## 3. Lazy Creation, Buffering, and Call ID Correlation
To prevent writing empty session files for lightweight or aborted client connections, `_TraceLogger` operates lazily.

```mermaid
graph TD
    Start[Server Initialization] -->|Create _TraceLogger instance| InitState[State: _active = False, _buffer = []]
    InitState -->|Event emitted via emit| CheckActive{Is _active True?}
    
    CheckActive -->|No| BufferRecord[Append JSONL string to _buffer]
    BufferRecord -->|Is event == tool_call?| IsToolCall{Event is tool_call?}
    
    IsToolCall -->|Yes| Activate[_activate: Create SESSIONS_DIR, chmod 0o700, flush _buffer]
    IsToolCall -->|No| WaitMore[Retain in buffer]
    
    CheckActive -->|Yes| DirectAppend[_append: Write directly to file path]
    Activate --> DirectAppend
```
*Figure 2: Lazy trace activation and record buffering flow in `_TraceLogger`.*

Sources: `ida_mcp/mcp.py:146-206`[]

### Buffering & Activation Logic
1. **Deferred Creation**: When `_TraceLogger` is instantiated, no filesystem directories or trace files are created [ida_mcp/mcp.py:146-155]().
2. **Buffer Accumulation**: Calls to `emit()` append JSON-encoded lines to an internal `_buffer` list while `self._active` is `False` [ida_mcp/mcp.py:192-205]().
3. **Activation Trigger**: The moment an event with name `tool_call` occurs, `_activate()` creates `SESSIONS_DIR` with strict POSIX mode `0o700`, flushes all previously buffered records to the disk file (`self.path`), and sets `self._active = True` [ida_mcp/mcp.py:156-174](), [ida_mcp/mcp.py:205-206]().
4. **Shutdown Handling**: Server shutdown (`mcp_stopped`) does not discard buffered items. If a connection terminates via stdio EOF while a tool call is in flight, the trace file is correctly materialized with its `mcp_started` header and subsequent records rather than dropping the session context [ida_mcp/mcp.py:197-204]().

Sources: `ida_mcp/mcp.py:146-206`[]

---

## 4. Agent Session-Path Metadata Stripping & Correlation
Agent hooks capture external transcripts and inject agent session paths into tool calls. `_TraceLogger` correlates these traces with agent sessions using `call_id` and environment variables. If environment overrides contain empty strings, `_unset_empty_environment_variables()` purges them from `os.environ` to avoid corrupting child process execution parameters or trace metadata [ida_mcp/mcp.py:66-71]().

Sources: `ida_mcp/mcp.py:57-71`[]

---

