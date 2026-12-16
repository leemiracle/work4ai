<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page LFX MCP Server and Flow Builder Tools · fetched 2026-11-13 -->

# LFX MCP Server and Flow Builder Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/base/langflow/agentic/helpers/code_security.py](src/backend/base/langflow/agentic/helpers/code_security.py)
- [src/backend/base/langflow/api/v1/mcp_utils.py](src/backend/base/langflow/api/v1/mcp_utils.py)
- [src/backend/base/langflow/events/event_manager.py](src/backend/base/langflow/events/event_manager.py)
- [src/backend/base/langflow/helpers/data.py](src/backend/base/langflow/helpers/data.py)
- [src/backend/base/langflow/helpers/flow.py](src/backend/base/langflow/helpers/flow.py)
- [src/backend/base/langflow/schema/artifact.py](src/backend/base/langflow/schema/artifact.py)
- [src/backend/base/langflow/schema/data.py](src/backend/base/langflow/schema/data.py)
- [src/backend/base/langflow/schema/dataframe.py](src/backend/base/langflow/schema/dataframe.py)
- [src/backend/base/langflow/schema/encoders.py](src/backend/base/langflow/schema/encoders.py)
- [src/backend/base/langflow/schema/playground_events.py](src/backend/base/langflow/schema/playground_events.py)
- [src/backend/base/langflow/schema/schema.py](src/backend/base/langflow/schema/schema.py)
- [src/backend/base/langflow/schema/serialize.py](src/backend/base/langflow/schema/serialize.py)
- [src/backend/tests/unit/agentic/helpers/test_code_security.py](src/backend/tests/unit/agentic/helpers/test_code_security.py)
- [src/backend/tests/unit/agentic/helpers/test_code_security_gc_recovery.py](src/backend/tests/unit/agentic/helpers/test_code_security_gc_recovery.py)
- [src/backend/tests/unit/agentic/helpers/test_code_security_process_loading.py](src/backend/tests/unit/agentic/helpers/test_code_security_process_loading.py)
- [src/backend/tests/unit/agentic/helpers/test_code_security_runtime_capabilities.py](src/backend/tests/unit/agentic/helpers/test_code_security_runtime_capabilities.py)
- [src/backend/tests/unit/agentic/helpers/test_pickle_deserialization.py](src/backend/tests/unit/agentic/helpers/test_pickle_deserialization.py)
- [src/backend/tests/unit/agentic/services/test_flow_run.py](src/backend/tests/unit/agentic/services/test_flow_run.py)
- [src/backend/tests/unit/api/v1/test_mcp_projects_auto_login_guard.py](src/backend/tests/unit/api/v1/test_mcp_projects_auto_login_guard.py)
- [src/backend/tests/unit/api/v1/test_mcp_utils.py](src/backend/tests/unit/api/v1/test_mcp_utils.py)
- [src/backend/tests/unit/base/mcp/test_mcp_timeout_configuration.py](src/backend/tests/unit/base/mcp/test_mcp_timeout_configuration.py)
- [src/backend/tests/unit/base/mcp/test_mcp_util.py](src/backend/tests/unit/base/mcp/test_mcp_util.py)
- [src/backend/tests/unit/components/flow_controls/test_flow_tool.py](src/backend/tests/unit/components/flow_controls/test_flow_tool.py)
- [src/backend/tests/unit/components/models_and_agents/test_mcp_component_output.py](src/backend/tests/unit/components/models_and_agents/test_mcp_component_output.py)
- [src/backend/tests/unit/helpers/__init__.py](src/backend/tests/unit/helpers/__init__.py)
- [src/backend/tests/unit/helpers/test_data.py](src/backend/tests/unit/helpers/test_data.py)
- [src/backend/tests/unit/helpers/test_data_to_text_list.py](src/backend/tests/unit/helpers/test_data_to_text_list.py)
- [src/backend/tests/unit/helpers/test_flow.py](src/backend/tests/unit/helpers/test_flow.py)
- [src/backend/tests/unit/initial_setup/test_starter_projects_mcp_schema.py](src/backend/tests/unit/initial_setup/test_starter_projects_mcp_schema.py)
- [src/lfx/src/lfx/base/mcp/util.py](src/lfx/src/lfx/base/mcp/util.py)
- [src/lfx/src/lfx/base/tools/flow_tool.py](src/lfx/src/lfx/base/tools/flow_tool.py)
- [src/lfx/src/lfx/components/deactivated/sub_flow.py](src/lfx/src/lfx/components/deactivated/sub_flow.py)
- [src/lfx/src/lfx/schema/encoders.py](src/lfx/src/lfx/schema/encoders.py)
- [src/lfx/src/lfx/schema/json_schema.py](src/lfx/src/lfx/schema/json_schema.py)
- [src/lfx/tests/unit/base/mcp/test_tool_wire_names.py](src/lfx/tests/unit/base/mcp/test_tool_wire_names.py)
- [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py](src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py)
- [src/lfx/tests/unit/mcp/test_session_recovery_http.py](src/lfx/tests/unit/mcp/test_session_recovery_http.py)
- [src/lfx/tests/unit/mcp/test_session_refcount.py](src/lfx/tests/unit/mcp/test_session_refcount.py)
- [src/lfx/tests/unit/mcp/test_tool_execution_timeout.py](src/lfx/tests/unit/mcp/test_tool_execution_timeout.py)
- [src/lfx/tests/unit/mcp/test_tool_timeout_side_effects.py](src/lfx/tests/unit/mcp/test_tool_timeout_side_effects.py)
- [src/lfx/tests/unit/schema/test_json_schema.py](src/lfx/tests/unit/schema/test_json_schema.py)

</details>



## Purpose and Scope

This page details the MCP runtime behavior, session management, tool input-schema conversion, error handling, resource/tool handlers (`mcp_utils.py`), and flow listing helpers (`flow.py`) that bridge Langflow flows and Model Context Protocol (MCP) clients. It covers session validation, stdio launch security policies, timeout calculation, and integration boundaries between MCP endpoints and the LFX execution plane.

Sources: [src/lfx/src/lfx/base/mcp/util.py:1-48](), [src/backend/base/langflow/api/v1/mcp_utils.py:1-50](), [src/backend/base/langflow/helpers/flow.py:1-60]()

---

## MCP Runtime and Tool-Call Path

The MCP utility module and `mcp_utils.py` coordinate MCP `ClientSession`, FastAPI routing, and LFX services. Handlers such as `handle_list_tools` and `handle_list_resources` translate database flows and user files into MCP-compatible declarations. [src/backend/base/langflow/api/v1/mcp_utils.py:151-161]()

For stdio transport, the lifecycle tests exercise the sequence of connecting to a server, assigning a session context, invoking tools, and disconnecting. The test fixture constructs an `MCPStdioClient`, invoking `_connect_to_server`, `set_session_context`, `run_tool`, and `disconnect` methods. [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py:51-89]()

### Natural-language requests and code entities

This diagram maps a conceptual request to concrete code identifiers in `mcp_utils.py` and `util.py`.

**Diagram: MCP request mapped to handler and client entities**

```mermaid
flowchart LR
    Request[""Natural-language tool/resource request""]
    ListTools[""handle_list_tools""]
    ListResources[""handle_list_resources""]
    SessionNS["" _public_mcp_session_namespace""]
    Connect[""_connect_to_server""]
    Call[""run_tool""]

    Request --> ListTools
    Request --> ListResources
    ListTools --> SessionNS
    ListResources --> SessionNS
    SessionNS --> Connect
    Connect --> Call
```

Sources: [src/backend/base/langflow/api/v1/mcp_utils.py:71-82](), [src/backend/base/langflow/api/v1/mcp_utils.py:151-161](), [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py:51-89]()

### MCP transport clients and execution timeouts

The utility module resolves a tool execution timeout in this order: a positive explicit timeout; otherwise the maximum of the configured `mcp_tool_execution_timeout` and `mcp_server_timeout`; otherwise 180 seconds. Non-positive explicit values do not take the explicit override path. [src/lfx/src/lfx/base/mcp/util.py:87-106]()

Session health-check timeout is derived from `mcp_server_timeout`, with a 10-second floor. Session initialization uses the configured server timeout when positive and falls back to 60 seconds when absent or non-positive. [src/lfx/src/lfx/base/mcp/util.py:109-132]()

The cleanup interval is clamped to at least 30 seconds; session idle timeout and maximum sessions per server are read from MCP settings. [src/lfx/src/lfx/base/mcp/util.py:134-153]()

| Concern | Behavior established by implementation |
|---|---|
| Explicit tool timeout | A positive explicit value takes priority. [src/lfx/src/lfx/base/mcp/util.py:87-101]() |
| Global timeout | The larger configured tool or server timeout is selected. [src/lfx/src/lfx/base/mcp/util.py:102-106]() |
| Fallback tool timeout | 180 seconds when neither setting is available. [src/lfx/src/lfx/base/mcp/util.py:102-106]() |
| Session validation | At least 10 seconds, or one third of the server timeout when larger. [src/lfx/src/lfx/base/mcp/util.py:109-115]() |
| Session initialization | Positive server timeout, otherwise 60 seconds. [src/lfx/src/lfx/base/mcp/util.py:117-132]() |
| Cleanup interval | At least 30 seconds. [src/lfx/src/lfx/base/mcp/util.py:144-153]() |

Sources: [src/lfx/src/lfx/base/mcp/util.py:81-153]()

---

## Session Ownership and Recovery

`MCPSessionManager` manages pooled sessions. Repeated acquisition by the same context does not increase that context’s reference more than once, while distinct contexts can share a session. Cleaning up one context preserves the session while another reference remains; cleaning up the final context removes it. [src/lfx/tests/unit/mcp/test_session_refcount.py:70-107]()

The stdio lifecycle tests verify that disconnect releases session references and ends the session task. They also exercise recovery after a server process dies [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py:75-89](), [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py:135-165]().

**Diagram: Context ownership and recovery mapped to manager methods**

```mermaid
flowchart TD
    Context[""MCP context""]
    Acquire[""MCPSessionManager.get_session""]
    Map[""_context_to_session""]
    Count[""_session_refcount""]
    Cleanup[""_cleanup_session""]
    Server[""stdio or Streamable HTTP server""]

    Context --> Acquire
    Acquire --> Map
    Acquire --> Count
    Acquire --> Server
    Context --> Cleanup
    Cleanup --> Count
    Count -->|"remaining references"| Server
    Count -->|"final reference"| Server
```

Sources: [src/lfx/tests/unit/mcp/test_session_refcount.py:70-165](), [src/lfx/tests/unit/mcp/test_session_lifecycle_stdio.py:75-165]()

---

## Stdio Launch Validation

`_validate_mcp_stdio_env` delegates environment validation to `validate_mcp_stdio_config` before returning the provided environment or an empty dictionary [src/lfx/src/lfx/base/mcp/util.py:28-40](), [src/lfx/src/lfx/base/mcp/util.py:75-78]().

Environment variables such as `SHELLOPTS`, `BASHOPTS`, and `PS4` are rejected, while ordinary variables like `DEBUG` and `PORT` are accepted [src/backend/tests/unit/base/mcp/test_mcp_util.py:37-52](). Commands are split via `shlex.split` and passed directly to `StdioServerParameters` under `shell=False` [src/backend/tests/unit/base/mcp/test_mcp_util.py:75-105]().

Sources: [src/lfx/src/lfx/base/mcp/util.py:28-40](), [src/lfx/src/lfx/base/mcp/util.py:75-78](), [src/backend/tests/unit/base/mcp/test_mcp_util.py:37-169]()

---

## Tool Input Schemas and Wire Arguments

`create_input_schema_from_json_schema` parses an object-root JSON Schema and dynamically builds a Pydantic model with `$defs` resolution, safe field naming, and validation aliases [src/lfx/src/lfx/schema/json_schema.py:42-92](), [src/lfx/src/lfx/schema/json_schema.py:96-126]().

Internal Pydantic field names may differ from server-facing JSON property names when handling leading underscores or special characters, preserving aliases for validation [src/lfx/src/lfx/schema/json_schema.py:67-85]().

**Diagram: JSON Schema names mapped to MCP tool-call entities**

```mermaid
flowchart LR
    Intent[""JSON Schema input""]
    Schema[""create_input_schema_from_json_schema""]
    Model[""Pydantic input model""]
    Aliases[""_alias_choices""]
    Wire[""Wire property names""]

    Intent --> Schema
    Schema --> Model
    Model --> Aliases
    Aliases --> Wire
```

Sources: [src/lfx/src/lfx/schema/json_schema.py:42-126]()

---

## Flow Listing and Tool Execution Helpers

Flow helper functions in `langflow.helpers.flow` provide database querying and argument sanitization for tool generation. `_safe_function_argument_names` ensures input arguments are unique Python identifiers [src/backend/base/langflow/helpers/flow.py:42-58](). Functions like `list_flows`, `list_flows_by_flow_folder`, and `list_a2a_agents_by_flow_folder` query database flows grouped by folder and principal [src/backend/base/langflow/helpers/flow.py:61-144]().

**Diagram: Flow helper functions and argument sanitization**

```mermaid
flowchart LR
    Inputs[""List of Vertex inputs""]
    Sanitize[""_safe_function_argument_names""]
    ListFlows[""list_flows""]
    FolderFlows[""list_flows_by_flow_folder""]
    A2A[""list_a2a_agents_by_flow_folder""]

    Inputs --> Sanitize
    Sanitize -->|"unique python identifiers"| ListFlows
    ListFlows --> FolderFlows
    FolderFlows --> A2A
```

Sources: [src/backend/base/langflow/helpers/flow.py:42-144]()

---

