<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 5 Tools and Extensibility · fetched 2026-11-19 -->

# Tools and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execpolicy/src/bash_arity.rs](crates/execpolicy/src/bash_arity.rs)
- [crates/execpolicy/src/command_safety.rs](crates/execpolicy/src/command_safety.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/execpolicy/src/matcher.rs](crates/execpolicy/src/matcher.rs)
- [crates/execpolicy/src/shell_expand.rs](crates/execpolicy/src/shell_expand.rs)
- [crates/execpolicy/src/toml_rules.rs](crates/execpolicy/src/toml_rules.rs)
- [crates/execpolicy/tests/redirection_policy.rs](crates/execpolicy/tests/redirection_policy.rs)
- [crates/execpolicy/tests/shell_parse_policy.rs](crates/execpolicy/tests/shell_parse_policy.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/registry/tests.rs](crates/tui/src/tools/registry/tests.rs)
- [crates/tui/src/tools/spec.rs](crates/tui/src/tools/spec.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the tool surface and extensibility mechanisms within Codewhale. The agent engine interacts with the environment, web, user systems, and external services through a strongly-typed tool dispatch architecture. Capabilities are dynamically registered via `ToolRegistry` [crates/tui/src/tools/registry.rs:31-39]() and configured per-turn by `Engine` [crates/tui/src/core/engine/tool_setup.rs:14-101](). 

For full details on specific extension vectors, consult the respective child pages linked below.

Sources: [crates/tui/src/tools/registry.rs:31-39](), [crates/tui/src/core/engine/tool_setup.rs:14-101]()

---

## 1. Built-in Tool Catalog
For details, see [Built-in Tool Catalog](#5.1).

The core tool catalog provides primitives for file manipulation, patch application, git operations, search, shell execution, testing, and language server protocol (LSP) queries. Tools implement the `ToolSpec` trait and register themselves into a `ToolRegistry` instance [`crates/tui/src/tools/registry.rs:31-39`](). During turn initialization, `Engine::build_turn_tool_registry_builder_for_route` selects which subset of tools is exposed based on the active `AppMode` and feature flags [`crates/tui/src/core/engine/tool_setup.rs:70-101`]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Prompt: 'Run tests and fix failures'"]
    end
    subgraph "Code Entity Space"
        NL1 --> A["Engine::build_turn_tool_registry_builder_for_route"]
        A --> B["ToolRegistry"]
        B --> C["BashTool / RunTestsTool"]
        C --> D["ToolSpec::execute_rich"]
    end
```
*Diagram 1: Natural Language routing to `ToolRegistry` execution.*

Sources: [crates/tui/src/tools/registry.rs:31-39](), [crates/tui/src/core/engine/tool_setup.rs:70-101]()

---

## 2. Web and Search Tools
For details, see [Web and Search Tools](#5.2).

Web capabilities include `web_search`, `fetch_url`, and content extraction backed by caching, citation tracking, and strict network policy enforcement. These tools provide models with external read access while adhering to sandboxing and safety policies.

Sources: [crates/tui/src/tools/mod.rs:90-93]()

---

## 3. MCP Integration
For details, see [MCP Integration](#5.3).

Model Context Protocol (MCP) integration allows Codewhale to act as both an MCP client (connecting via `stdio`, SSE, or streamable HTTP transports) and an MCP server. External tools and resources imported via MCP are normalized into standard tool specifications within the runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL2["User query requiring external MCP resource"]
    end
    subgraph "Code Entity Space"
        NL2 --> E["ToolRegistry::register"]
        E --> F["mcp_registry"]
        F --> G["RuntimeToolServices"]
    end
```
*Diagram 2: MCP registry binding to runtime services.*

Sources: [crates/tui/src/tools/mod.rs:43](), [crates/tui/src/tools/spec.rs:99-126]()

---

## 4. Skills
For details, see [Skills](#5.4).

Skills package reusable instructions, scripts, and domain knowledge into directories containing a `SKILL.md` asset with YAML frontmatter. The skill subsystem handles skill discovery, installation, and invocation via specialized slash commands or agent triggers.

Sources: [crates/tui/src/tools/mod.rs:72]()

---

## 5. Plugins and Extension Host
For details, see [Plugins and Extension Host](#5.5).

The plugin architecture supports extension manifests, registry discovery, bundle formats, and Claude plugin imports. A dedicated TypeScript extension host supervisor executes extensions via a robust inter-process protocol, enabling advanced capabilities like computer-use plugins.

Sources: [crates/tui/src/tools/mod.rs:49]()

---

