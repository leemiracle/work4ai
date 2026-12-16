<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page generate-cli Scaffolding · fetched 2026-11-19 -->

# generate-cli Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/generate-cli.mdx](docs/cli/generate-cli.mdx)
- [docs/python-sdk/fastmcp-cli-generate.mdx](docs/python-sdk/fastmcp-cli-generate.mdx)
- [docs/python-sdk/fastmcp-mcp_config.mdx](docs/python-sdk/fastmcp-mcp_config.mdx)
- [fastmcp_slim/fastmcp/cli/generate.py](fastmcp_slim/fastmcp/cli/generate.py)
- [tests/cli/test_generate_cli.py](tests/cli/test_generate_cli.py)
- [tests/cli/test_generate_cli_arguments.py](tests/cli/test_generate_cli_arguments.py)
- [tests/cli/test_generate_cli_help.py](tests/cli/test_generate_cli_help.py)
- [tests/cli/test_generate_cli_tool_names.py](tests/cli/test_generate_cli_tool_names.py)

</details>



## Purpose and Scope

This page provides a deep technical dive into the `fastmcp generate-cli` command subsystem implemented in `fastmcp.cli.generate`. It examines how MCP server schemas are introspected, translated into typed Python command structures using the [cyclopts](https://cyclopts.readthedocs.io/) framework, how client transports and authentication states are serialized into executable Python expressions, how flag disambiguation and argument parsing handle complex structures, and how agent-compatible `SKILL.md` files are produced.

Sources: `fastmcp_slim/fastmcp/cli/generate.py:1-194` [fastmcp_slim/fastmcp/cli/generate.py:1-194](), `docs/python-sdk/fastmcp-cli-generate.mdx:1-68` [docs/python-sdk/fastmcp-cli-generate.mdx:1-67]()

---

## 1. Schema-to-Cyclopts Code Generation

The generation subsystem introspects an MCP server to retrieve its tool schemas via `client.list_tools()`. Each tool's JSON Schema `input_schema` is mapped into Python type annotations and `cyclopts.Parameter` definitions so that command-line options carry accurate type constraints, help text, and defaults.

### Type Mapping Logic
The core conversion functions `_is_simple_type`, `_is_simple_array`, and `_schema_to_python_type` determine whether a parameter can be mapped directly to a primitive Python CLI flag or requires JSON parsing [fastmcp_slim/fastmcp/cli/generate.py:35-111]().

* **Simple Types**: JSON Schema types `string`, `integer`, `number`, `boolean`, and `null` map directly to `str`, `int`, `float`, `bool`, and `None` [fastmcp_slim/fastmcp/cli/generate.py:35-107](). Union types (e.g., `["string", "null"]`) are converted to union annotations such as `str | None` [tests/cli/test_generate_cli.py:82-86]().
* **Simple Arrays**: Arrays where `items` conform to a simple type are mapped to `list[str]`, `list[int]`, `list[float]`, or `list[bool]`, enabling repeatable CLI flags [fastmcp_slim/fastmcp/cli/generate.py:47-73]().
* **Complex Types**: Objects, nested arrays, or unconstrained structures fall back to `str` with a flag indicating that JSON parsing is required at runtime [fastmcp_slim/fastmcp/cli/generate.py:109-111]().

```mermaid
graph TD
  A["MCPToolSchema"] --> B["_schema_to_python_type"]
  B --> C{"Is Simple Type?"}
  C -- "Yes" --> D["Map to str, int, float, bool"]
  C -- "No" --> E{"Is Simple Array?"}
  E -- "Yes" --> F["Map to list[T]"]
  E -- "No" --> G["Fallback to str with JSON Parsing"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
```

Sources: `fastmcp_slim/fastmcp/cli/generate.py:35-111` [fastmcp_slim/fastmcp/cli/generate.py:35-111](), `tests/cli/test_generate_cli.py:31-87` [tests/cli/test_generate_cli.py:31-87]()

---

## 2. Transport Serialization

When `fastmcp generate-cli` runs, it resolves the target server spec into a concrete connection transport. The generated script must be a standalone client that connects dynamically on invocation. Therefore, the resolved transport instance is serialized back into a Python expression string via `serialize_transport` and `_serialize_auth` [fastmcp_slim/fastmcp/cli/generate.py:128-192]().

### Serialization Rules by Transport Type
* **String URLs**: Emitted directly as quoted string literals [fastmcp_slim/fastmcp/cli/generate.py:154-155]().
* **StdioTransport**: Serializes `command`, `args`, `env`, and `cwd` attributes into an instantiation expression `StdioTransport(command=..., args=...)` [fastmcp_slim/fastmcp/cli/generate.py:157-165]().
* **StreamableHttpTransport / SSETransport**: Serializes the `url`, `headers`, `auth`, and timeout parameters [fastmcp_slim/fastmcp/cli/generate.py:167-184]().
* **Authentication (`_serialize_auth`)**: Supports standard `BearerAuth` token extraction and the `"oauth"` flag shorthand. Custom `httpx2.Auth` subclasses raise a `ValueError` to prevent silent credential dropping [fastmcp_slim/fastmcp/cli/generate.py:128-142]().

```mermaid
graph TD
  A["ClientTransport"] --> B["serialize_transport"]
  B --> C{"Transport Subclass"}
  C -- "str / URL" --> D["Return URL Literal"]
  C -- "StdioTransport" --> E["Format StdioTransport(command, args, env, cwd)"]
  C -- "StreamableHttpTransport / SSETransport" --> F["Format Http/SSETransport(url, headers, auth)"]
  F --> G["_serialize_auth"]
  G --> H{"Auth Type"}
  H -- "OAuth" --> I["Return 'oauth'"]
  H -- "BearerAuth" --> J["Return Token String"]
  H -- "Custom Auth" --> K["Raise ValueError"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
  style H fill:#none,stroke:#333,stroke-width:2px
  style I fill:#none,stroke:#333,stroke-width:2px
  style J fill:#none,stroke:#333,stroke-width:2px
  style K fill:#none,stroke:#333,stroke-width:2px
```

Sources: `fastmcp_slim/fastmcp/cli/generate.py:128-192` [fastmcp_slim/fastmcp/cli/generate.py:128-192](), `tests/cli/test_generate_cli.py:118-144` [tests/cli/test_generate_cli.py:118-144]()

---

## 3. Flag Disambiguation and Argument Mapping

Generated CLI commands must cleanly map tool parameters to command-line flags without naming collisions or loss of help descriptions.

* **Identifier Sanitization**: Tool and parameter names containing hyphens, spaces, or dots are converted into valid Python identifiers (e.g., `get-forecast` becomes `get_forecast`) [tests/cli/test_generate_cli.py:93-111]().
* **Help Text Preservation**: Field descriptions from Pydantic models or tool schemas are preserved as string literals within `cyclopts.Parameter(help=...)`, correctly retaining line endings, quotes, and international characters [tests/cli/test_generate_cli_help.py:13-140]().
* **JSON Parameter Differentiation**: For complex parameters that accept JSON strings, passing literal `null` parses correctly as `None`, while omitting the optional flag preserves default values or omission semantics [tests/cli/test_generate_cli_arguments.py:30-82]().

Sources: `tests/cli/test_generate_cli.py:93-111` [tests/cli/test_generate_cli.py:93-111](), `tests/cli/test_generate_cli_help.py:13-140` [tests/cli/test_generate_cli_help.py:13-140](), `tests/cli/test_generate_cli_arguments.py:30-82` [tests/cli/test_generate_cli_arguments.py:30-82]()

---

## 4. SKILL.md Generation for Agents

Alongside the executable CLI script, `generate_cli_command` produces a `SKILL.md` file via `generate_skill_content` [docs/python-sdk/fastmcp-cli-generate.mdx:37-58](). 

The `SKILL.md` acts as a native skill catalog for AI agents (such as Claude Code). It embeds:
* Precise invocation syntax for every tool subcommand.
* Exact parameter flags, expected types, and schema descriptions.
* Instructions on how to execute the script using `python cli.py` or via package runners like `uv run`.

This allows agents to invoke server capabilities without performing trial-and-error discovery calls or parsing `--help` output at runtime.

Sources: `docs/python-sdk/fastmcp-cli-generate.mdx:37-58` [docs/python-sdk/fastmcp-cli-generate.mdx:37-58](), `docs/cli/generate-cli.mdx:88-97` [docs/cli/generate-cli.mdx:88-97]()

---

## 5. Command Orchestration & Data Flow

The end-to-end execution of `fastmcp generate-cli` follows a strict pipeline from server resolution to script and skill emission.

```mermaid
graph TD
  A["ServerSpec String"] --> B["resolve_server_spec"]
  B --> C["Client Connection Context"]
  C --> D["client.list_tools()"]
  D --> E["generate_cli_script"]
  E --> F["serialize_transport"]
  E --> G["_schema_to_python_type"]
  F --> H["Emit Python Script"]
  G --> H
  C --> I["generate_skill_content"]
  I --> J["Emit SKILL.md"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
  style H fill:#none,stroke:#333,stroke-width:2px
  style I fill:#none,stroke:#333,stroke-width:2px
  style J fill:#none,stroke:#333,stroke-width:2px
```

Sources: `docs/python-sdk/fastmcp-cli-generate.mdx:47-67` [docs/python-sdk/fastmcp-cli-generate.mdx:47-67](), `docs/cli/generate-cli.mdx:16-30` [docs/cli/generate-cli.mdx:16-30]()

---

