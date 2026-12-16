<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 7 Skills, Tools, and MCP · fetched 2026-11-19 -->

# Skills, Tools, and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-agent/Cargo.toml](crates/pa-agent/Cargo.toml)
- [crates/pa-agent/README.md](crates/pa-agent/README.md)
- [crates/pa-agent/src/lib.rs](crates/pa-agent/src/lib.rs)
- [crates/pa-core/README.md](crates/pa-core/README.md)
- [crates/pa-core/src/mcp/catalog_plugin_views.rs](crates/pa-core/src/mcp/catalog_plugin_views.rs)
- [crates/pa-core/src/mcp/catalog_schema.rs](crates/pa-core/src/mcp/catalog_schema.rs)
- [crates/pa-core/src/mcp/login.rs](crates/pa-core/src/mcp/login.rs)
- [crates/pa-core/src/mcp/manager_catalog.rs](crates/pa-core/src/mcp/manager_catalog.rs)
- [crates/pa-core/src/mcp/manager_catalog/tests.rs](crates/pa-core/src/mcp/manager_catalog/tests.rs)
- [crates/pa-core/src/mcp/mod.rs](crates/pa-core/src/mcp/mod.rs)
- [crates/pa-core/src/mcp/oauth.rs](crates/pa-core/src/mcp/oauth.rs)
- [crates/pa-core/src/mcp/oauth_callback.rs](crates/pa-core/src/mcp/oauth_callback.rs)
- [crates/pa-core/src/mcp/oauth_discovery.rs](crates/pa-core/src/mcp/oauth_discovery.rs)
- [crates/pa-core/src/tools/golden_replay.rs](crates/pa-core/src/tools/golden_replay.rs)
- [crates/pa-core/src/tools/mod.rs](crates/pa-core/src/tools/mod.rs)
- [crates/pa-daemon/src/mcp_connections.rs](crates/pa-daemon/src/mcp_connections.rs)
- [crates/pa-daemon/src/mcp_login.rs](crates/pa-daemon/src/mcp_login.rs)
- [crates/pa-daemon/tests/mcp_catalog_e2e.rs](crates/pa-daemon/tests/mcp_catalog_e2e.rs)

</details>



## Purpose and scope

This page outlines Prime Agent’s extensibility surface: reusable skills, model-facing built-in tools, and connections to MCP servers. These parts meet at the session engine and Python kernel, while host-side MCP code handles configuration, authentication, and requests from the kernel. This is a parent page; implementation details are covered in the child pages. [crates/pa-core/README.md:5-18]()

Sources: `crates/pa-core/README.md`

---

## Overview of extensibility

Skills package reusable workflows and runtime resources. Built-in tools provide core model-facing capabilities, including `python_repl`; the tools subsystem also includes the IPython implementation, tool definitions, and a golden replay test harness. The session engine loads skills and assembles prompts, while the kernel provides the Python-side runtime. [crates/pa-core/README.md:18-28]()[crates/pa-core/src/tools/mod.rs:1-9]()

MCP adds external services to this runtime. The protocol client runs in Python; the Rust host provides integration configuration, authentication gating, catalog and connection surfaces, and `mcp.*` host-request handlers. The host does not spawn MCP servers. [crates/pa-core/README.md:6-18]()[crates/pa-core/src/mcp/mod.rs:1-19]()

For details, see [Built-in Tools](#7.1), [Skills Library](#7.2), and [MCP Integration](#7.3).

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/mcp/mod.rs`

---

## Natural-language requests and code entities: skills and tools

This map connects common user intents to identifiable runtime entities. The skills and machine-library references reflect the session engine’s documented resource loading and resolution responsibilities; consult the child pages for the specific skill implementations. [crates/pa-core/README.md:18-28]()

**Diagram 7.1: From user intent to runtime entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Use a reusable skill"]
        N2["Run Python code"]
        N3["Run a shell command"]
    end
    subgraph "Code Entity Space"
        C1["skills/ resources"]
        C2["python_repl"]
        C3["prime-agent-runtime Python runtime"]
        C4["bash execution"]
        C5["crates/pa-core/src/tools/ipython"]
    end
    N1 --> C1
    N2 --> C2
    N2 --> C3
    N2 --> C5
    N3 --> C4
    N3 --> C3
```

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`

---

## Built-in Tools

The model-facing tool surface includes `python_repl`, backed by the IPython kernel integration. The tools module also defines tool schemas and includes a golden replay harness that compares Rust tool output against a recorded corpus. Bash and edit tooling are part of the broader extensibility surface; their implementation details belong on the child page. [crates/pa-core/README.md:18-28]()[crates/pa-core/src/tools/mod.rs:1-9]()[crates/pa-core/src/tools/golden_replay.rs:1-19]()

For details, see [Built-in Tools](#7.1).

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/tools/golden_replay.rs`

---

## Skills Library

The session engine loads skills and resolves session resources across configured packages, settings, automatic discovery, and bundled skills. This page treats the skills library as the reusable workflow layer; the child page covers `SKILL.md` discovery, built-in skill packages, and the runtime machine library. [crates/pa-core/README.md:18-28]()

For details, see [Skills Library](#7.2).

Sources: `crates/pa-core/README.md`

---

## MCP Integration

The MCP host subsystem exposes server configuration and catalog surfaces, including the built-in catalog and user-declared `mcpServers` configuration. Built-in catalog entries include Linear and Notion; user-defined servers can use HTTP or stdio configurations. [crates/pa-core/src/mcp/mod.rs:46-60]()[crates/pa-core/src/mcp/mod.rs:74-167]()

For OAuth-enabled integrations, the host can run login and persist credentials under an `mcp:<server>` provider key. The Python-side protocol client reaches host handlers such as `mcp.config`, `mcp.refresh`, and optional `mcp.begin_login`; OAuth discovery and login are implemented in the host-side MCP modules. [crates/pa-core/README.md:6-18]()[crates/pa-core/src/mcp/login.rs:16-43]()

For details, see [MCP Integration](#7.3).

Sources: `crates/pa-core/src/mcp/mod.rs`, `crates/pa-core/src/mcp/login.rs`, `crates/pa-core/README.md`

---

## Natural-language requests and MCP code entities

This map links an intent to the catalog, configuration, and host-login entities that implement the MCP integration surface. The MCP protocol itself runs kernel-side rather than being spawned by the Rust host. [crates/pa-core/src/mcp/mod.rs:1-19]()[crates/pa-core/src/mcp/mod.rs:46-60]()[crates/pa-core/src/mcp/mod.rs:74-167]()

**Diagram 7.2: From external-service intent to MCP entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Connect to a built-in MCP service"]
        N2["Configure a user MCP server"]
        N3["Log in to an OAuth MCP service"]
        N4["Call an MCP tool from the runtime"]
    end
    subgraph "Code Entity Space"
        C1["BUILTIN_MCP_CATALOG"]
        C2["get_catalog_entry"]
        C3["McpServerConfig::Http"]
        C4["McpServerConfig::Stdio"]
        C5["McpManager::login_context"]
        C6["McpLoginContext::run"]
        C7["mcp.begin_login"]
        C8["kernel-side Python MCP client"]
    end
    N1 --> C1
    N1 --> C2
    N2 --> C3
    N2 --> C4
    N3 --> C5
    N3 --> C6
    N3 --> C7
    N4 --> C8
```

Sources: `crates/pa-core/src/mcp/mod.rs`, `crates/pa-core/src/mcp/login.rs`, `crates/pa-core/README.md`

---

## How the extensibility surfaces fit together

The session engine loads skills and supplies built-in tools to the runtime. For MCP, the kernel-side client uses host requests, while the host-side manager and authentication flow provide configuration and credentials. This separation lets skills and tools form the agent’s local capability layer while MCP connects that runtime to external services. [crates/pa-core/README.md:6-28]()[crates/pa-core/src/mcp/mod.rs:1-19]()

**Diagram 7.3: Runtime and host responsibilities**

```mermaid
graph TD
    U["User request"]
    S["Session engine"]
    SK["Skills and resolved resources"]
    T["python_repl and built-in tools"]
    K["Python kernel"]
    P["Python-side MCP protocol client"]
    H["mcp.* host-request handlers"]
    M["MCP host integration and configuration"]
    A["AuthStorage and OAuth login"]
    E["External MCP server"]

    U --> S
    S --> SK
    S --> T
    T --> K
    K --> P
    P --> H
    H --> M
    M --> A
    P --> E
```

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/mcp/mod.rs`

---

## Child pages

| Section | Page | Scope |
|---|---|---|
| 7.1 | [Built-in Tools](#7.1) | IPython, bash, edit tooling, golden replay, tool definitions, and export. |
| 7.2 | [Skills Library](#7.2) | `skills/`, `SKILL.md`, discovery, built-in skills, and the runtime machine library. |
| 7.3 | [MCP Integration](#7.3) | MCP manager and catalog, plugin views, connection store, OAuth, Python client, and ACP admission. |

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/mcp/mod.rs`

---

