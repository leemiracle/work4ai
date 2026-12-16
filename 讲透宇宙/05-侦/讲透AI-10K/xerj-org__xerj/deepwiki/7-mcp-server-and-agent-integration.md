<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 7 MCP Server and Agent Integration · fetched 2026-11-19 -->

# MCP Server and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-common/src/feedback.rs](engine/crates/xerj-common/src/feedback.rs)
- [engine/crates/xerj-mcp/Cargo.toml](engine/crates/xerj-mcp/Cargo.toml)
- [engine/crates/xerj-mcp/src/lib.rs](engine/crates/xerj-mcp/src/lib.rs)
- [engine/crates/xerj-mcp/src/main.rs](engine/crates/xerj-mcp/src/main.rs)
- [engine/crates/xerj-mcp/tests/published_schema_drift.rs](engine/crates/xerj-mcp/tests/published_schema_drift.rs)
- [engine/crates/xerj-server/tests/feedback_invite.rs](engine/crates/xerj-server/tests/feedback_invite.rs)
- [landing/agent-search/index.html](landing/agent-search/index.html)
- [landing/docs/agents/endpoints.html](landing/docs/agents/endpoints.html)
- [landing/docs/agents/index.html](landing/docs/agents/index.html)
- [landing/docs/agents/quickstart.html](landing/docs/agents/quickstart.html)
- [landing/docs/agents/schemas/mcp-tools.json](landing/docs/agents/schemas/mcp-tools.json)

</details>



This page details the `xerj-mcp` crate, which provides a Model Context Protocol (MCP) stdio server for XERJ. Its purpose is to expose XERJ's core functionalities as a set of canonical agent tools, enabling seamless integration with MCP-capable agent hosts. We will cover the architecture, the ten canonical agent operations, the MCP tool schema, schema drift testing, and environment variable configuration.

## Overview of `xerj-mcp`

The `xerj-mcp` crate functions as both a library and a standalone binary. The library entry point, `xerj_mcp::run` [engine/crates/xerj-mcp/src/lib.rs:10-11](), is invoked by the main `xerj` binary for its `xerj mcp` subcommand — so a user who installed the single `xerj` binary already has the MCP server, with nothing to clone and nothing to compile. The standalone `xerj-mcp` binary [engine/crates/xerj-mcp/src/main.rs:1-12]() is a thin wrapper over the same `run` function and stays available for CI and for embedding without the engine.

It speaks the MCP **stdio transport**: newline-delimited JSON-RPC 2.0 messages on stdin/stdout [engine/crates/xerj-mcp/src/lib.rs:10-11](). It exposes XERJ to any MCP-capable agent host (Claude Desktop, IDE agents, custom orchestrators) as ten tools that map 1:1 onto XERJ's real, verified REST surface. Every tool is a *thin proxy*: it constructs exactly the request the running engine already accepts and forwards it to a configurable base URL [engine/crates/xerj-mcp/src/lib.rs:14-16]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:10-16]()
* [engine/crates/xerj-mcp/src/main.rs:1-12]()

## Canonical Agent Operations

XERJ exposes ten canonical agent operations through the MCP server. These operations cover common agent needs such as searching, semantic retrieval, vector search, hybrid search, and managing agent memory and knowledge graphs.

The operations are:

| MCP tool | XERJ endpoint | Real capability |
|---|---|---|
| `xerj_search` | `POST /{index}/_search` | ES query-DSL search (full-text / keyword / structured) |
| `xerj_semantic_search` | `POST /{index}/_search` (`semantic`) | server-side lexical embedding, no external key |
| `xerj_vector_search` | `POST /{index}/_search` (`knn`) | kNN over a `dense_vector` field (HNSW-served unfiltered, exact filtered) |
| `xerj_hybrid_search` | `POST /{index}/_search` (`hybrid`) | RRF or linear fusion of sub-queries |
| `xerj_memory_store` | `POST /_memory/{ns}` | namespaced agent-memory write |
| `xerj_memory_recall` | `POST /_memory/{ns}/_recall` | recall by meaning (BM25 / semantic / vector), optionally graph-coupled |
| `xerj_brain_ego` | `GET /_graph/{brain}/ego` | one node's evidence-backed, bi-temporal link neighborhood |
| `xerj_brain_link` | `POST /_graph/{brain}/link` | assert a link (idempotent, deterministic edge_id) |
| `xerj_brain_unlink` | `DELETE /_graph/{brain}/link/{id}` | retire a link (soft-invalidate; never deletes) |
| `xerj_brain_overview` | `GET /_graph/{brain}/overview` | whole-brain orientation: counts, hubs, detectors, timeline |

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:18-31]()
* [landing/docs/agents/endpoints.html:114]()

### Honesty Notes and Implementation Details

The tool descriptions are carefully crafted to accurately reflect XERJ's capabilities and limitations, avoiding overselling:

*   **`xerj_vector_search`**: Unfiltered kNN is HNSW-served with exact rescoring (measured recall@10 1.00 on the official bench query); filtered kNN and other ineligible shapes (non-cosine, SQ8, small indexes) run the exact brute-force scan. The tool description says so [engine/crates/xerj-mcp/src/lib.rs:34-37]().
*   **`xerj_hybrid_search`**: Supports `fusion: "rrf"` and `"linear"` only. `"learned"` is forwarded verbatim and the engine rejects it loudly; the schema therefore advertises only `rrf`/`linear` [engine/crates/xerj-mcp/src/lib.rs:38-40]().
*   **`xerj_brain_*` tools**: These work a **link index, not a graph database**: deterministic lexical detection plus explicit assertions — no neural understanding, no query language, no unbounded traversal. Every brain tool description says both things, and engine refusals (e.g. the hops cap) are passed back to the agent verbatim [engine/crates/xerj-mcp/src/lib.rs:41-45]().
*   This proxy adds **no** capabilities of its own — whatever the engine returns (including errors) is passed straight back to the agent [engine/crates/xerj-mcp/src/lib.rs:46-48]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:34-48]()

## MCP Tool Schema

The MCP tool schema defines the interface for each agent tool, including its name, description, and input schema. This schema is published in `landing/docs/agents/schemas/mcp-tools.json` [landing/docs/agents/schemas/mcp-tools.json:1-209]().

### Schema Drift Tests

To prevent discrepancies between the published schema and the actual tools served by the MCP server, a drift guard test is in place. This test compares the `xerj_mcp::tool_specs` function's output (which the server uses) against the content of `landing/docs/agents/schemas/mcp-tools.json` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:1-19]().

The test `published_tool_names_match_the_server` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:71-82]() verifies that the names and order of tools in the published schema match those served by the server. The `published_schemas_match_the_server_exactly` test [engine/crates/xerj-mcp/tests/published_schema_drift.rs:88-111]() performs a byte-for-byte comparison of every field, including descriptions, after JSON normalization. This ensures that even subtle changes in descriptions, which agents rely on, are caught.

If a drift is detected, the test will fail and instruct the developer to regenerate the published schema using `scripts/mcp-schema-check.sh --write` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:78-80]().

The published file must keep the envelope agents already fetch: a top-level object with a `tools` array. Reshaping it silently breaks every consumer [engine/crates/xerj-mcp/tests/published_schema_drift.rs:115-123]().

Sources:
* [landing/docs/agents/schemas/mcp-tools.json:1-209]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:1-19]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:71-82]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:88-111]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:115-123]()

## Environment Variables and Configuration

The `xerj-mcp` server is configured primarily through environment variables or command-line flags.

*   `XERJ_URL`: Specifies the base URL of the XERJ ES-compatible listener. The default is `http://localhost:9200` [engine/crates/xerj-mcp/src/lib.rs:51-52](). This can be overridden by the `--url` command-line flag [engine/crates/xerj-mcp/src/lib.rs:96-97]().
*   `XERJ_AUTH`: An optional variable that, if set, is sent verbatim as the `Authorization` header on every proxied request (e.g., `ApiKey <token>`) [engine/crates/xerj-mcp/src/lib.rs:53-54](). This can be overridden by the `--auth` command-line flag [engine/crates/xerj-mcp/src/lib.rs:98-99]().

Both have a flag form — `--url` and `--auth` — which wins over the environment. MCP client configs usually set the `env` block, so the environment stays the documented path; the flags exist for hosts that only let you supply `args` [engine/crates/xerj-mcp/src/lib.rs:56-59](). Diagnostics go to `stderr`; `stdout` is reserved exclusively for the JSON-RPC stream [engine/crates/xerj-mcp/src/lib.rs:61-62]().

### MCP Client Configuration Example

For MCP client configurations (e.g., Claude Desktop, IDE agents), the `mcpServers` block typically specifies the command, arguments, and environment variables for launching `xerj-mcp`:

```json
{
  "mcpServers": {
    "xerj": {
      "command": "/home/you/.local/bin/xerj",
      "args": ["mcp"],
      "env": { "XERJ_URL": "http://localhost:9200" }
    }
  }
}
```
[engine/crates/xerj-mcp/src/lib.rs:113-121]()

It is crucial to use an ABSOLUTE path for the `command` field, as an MCP host launched from a desktop icon does not inherit your shell's PATH, so a bare `"xerj"` fails there with no useful error [engine/crates/xerj-mcp/src/lib.rs:123-125](). When the node is not running `--insecure`, add `"XERJ_AUTH": "ApiKey <key>"` beside `XERJ_URL`; the key is `<data-dir>/admin.key` [engine/crates/xerj-mcp/src/lib.rs:126-127]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:51-54]()
* [engine/crates/xerj-mcp/src/lib.rs:56-59]()
* [engine/crates/xerj-mcp/src/lib.rs:61-62]()
* [engine/crates/xerj-mcp/src/lib.rs:96-99]()
* [engine/crates/xerj-mcp/src/lib.rs:113-127]()

## Data Flow and Architecture

The `xerj-mcp` server acts as an intermediary between an MCP-capable agent host and the XERJ engine.

```mermaid
graph TD
    A[Agent Host] -- "JSON-RPC Request (stdin)" --> B(xerj-mcp Server)
    B -- "HTTP Request (reqwest::Client)" --> C[XERJ Engine :9200]
    C -- "HTTP Response" --> B
    B -- "JSON-RPC Response (stdout)" --> A
```
**Diagram 1: MCP Server Data Flow**

The `Ctx` struct [engine/crates/xerj-mcp/src/lib.rs:75-79]() holds the `reqwest::Client` instance, the `base_url` of the XERJ engine, and the optional `auth` header. This context is used to construct and send HTTP requests to the XERJ engine.

The `run` function [engine/crates/xerj-mcp/src/lib.rs:150-151]() is the main entry point for the MCP server. It initializes the HTTP client and then enters a loop to process incoming JSON-RPC messages from stdin.

```mermaid
graph TD
    subgraph "Agent Host"
        Agent[Agent Application]
    end

    subgraph "xerj-mcp Server"
        MCP_Run["xerj_mcp::run()"]
        MCP_Ctx["Ctx { client, base_url, auth }"]
        MCP_Read["tokio::io::BufReader::read_line()"]
        MCP_Parse["serde_json::from_str()"]
        MCP_Dispatch["dispatch_tool_call()"]
        MCP_Proxy["proxy_request()"]
        MCP_Write["tokio::io::AsyncWriteExt::write_all()"]
    end

    subgraph "XERJ Engine"
        XERJ_API["ES-compatible API :9200"]
    end

    Agent -- "JSON-RPC Request" --> MCP_Read
    MCP_Read -- "Raw JSON" --> MCP_Parse
    MCP_Parse -- "Parsed JSON-RPC" --> MCP_Dispatch
    MCP_Dispatch -- "Construct HTTP Request" --> MCP_Proxy
    MCP_Proxy -- "HTTP Request" --> XERJ_API
    XERJ_API -- "HTTP Response" --> MCP_Proxy
    MCP_Proxy -- "JSON-RPC Response" --> MCP_Write
    MCP_Write -- "JSON-RPC Response" --> Agent

    MCP_Run --> MCP_Ctx
    MCP_Ctx --> MCP_Proxy
```
**Diagram 2: Detailed MCP Server Interaction**

The `dispatch_tool_call` function [engine/crates/xerj-mcp/src/lib.rs:260-261]() is responsible for routing the incoming MCP tool call to the appropriate proxy function based on the tool name. Each proxy function (e.g., `proxy_search`, `proxy_semantic_search`, `proxy_memory_store`) constructs the specific HTTP request body and path required by the XERJ engine.

For example, `xerj_search` maps to a `POST /{index}/_search` request [engine/crates/xerj-mcp/src/lib.rs:21-21](), while `xerj_memory_store` maps to `POST /_memory/{namespace}` [engine/crates/xerj-mcp/src/lib.rs:25-25](). The `proxy_request` helper [engine/crates/xerj-mcp/src/lib.rs:300-301]() then executes the HTTP request using the `reqwest::Client` and handles the response.

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:21-25]()
* [engine/crates/xerj-mcp/src/lib.rs:75-79]()
* [engine/crates/xerj-mcp/src/lib.rs:150-151]()
* [engine/crates/xerj-mcp/src/lib.rs:260-261]()
* [engine/crates/xerj-mcp/src/lib.rs:300-301]()

## Feedback Invitation

The `xerj-mcp` server, like other XERJ binaries, includes a feedback invitation in its `--help` output. This invitation encourages users and agents to report bugs or confusing experiences to the XERJ GitHub issues or discussions [engine/crates/xerj-common/src/feedback.rs:17-20]().

The invitation is designed to be:
*   **Prominent**: It appears near the top of the help output, typically within the first 10 lines [engine/crates/xerj-server/tests/feedback_invite.rs:26-26]().
*   **Informative**: It includes the GitHub issues URL and advises against sharing sensitive information [engine/crates/xerj-common/src/feedback.rs:48-48]().
*   **Controllable**: It can be disabled using the `--disable-feedback` flag or by setting the `XERJ_DISABLE_FEEDBACK` environment variable to `true` [engine/crates/xerj-common/src/feedback.rs:23-26]().

The `help_text` function in `xerj-mcp` [engine/crates/xerj-mcp/src/lib.rs:138-146]() is responsible for splicing this feedback block into the MCP server's help message.

Sources:
* [engine/crates/xerj-common/src/feedback.rs:17-20]()
* [engine/crates/xerj-common/src/feedback.rs:23-26]()
* [engine/crates/xerj-common/src/feedback.rs:48-48]()
* [engine/crates/xerj-mcp/src/lib.rs:138-146]()
* [engine/crates/xerj-server/tests/feedback_invite.rs:26-26]()

---

