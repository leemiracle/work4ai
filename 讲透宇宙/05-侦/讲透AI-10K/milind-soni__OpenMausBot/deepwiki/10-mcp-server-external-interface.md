<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 10 MCP Server (External Interface) · fetched 2026-11-19 -->

# MCP Server (External Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp-server.md](docs/mcp-server.md)
- [docs/superpowers/plans/2026-10-27-waits.md](docs/superpowers/plans/2026-10-27-waits.md)
- [docs/superpowers/specs/2026-10-27-waits-design.md](docs/superpowers/specs/2026-10-27-waits-design.md)
- [docs/verification/waits.md](docs/verification/waits.md)
- [scripts/mcp-message-projection.ts](scripts/mcp-message-projection.ts)
- [scripts/mcp-server.ts](scripts/mcp-server.ts)
- [server/host/sign-in-settle.ts](server/host/sign-in-settle.ts)
- [server/mcp-server.test.ts](server/mcp-server.test.ts)
- [server/testing/omb-env.ts](server/testing/omb-env.ts)
- [server/testing/scrub-ambient-omb-env.ts](server/testing/scrub-ambient-omb-env.ts)

</details>



The purpose of this section is to document the external integration layers of OpenMausBot, specifically focusing on `scripts/mcp-server.ts`, which exposes the platform to external model orchestrators via a Model Context Protocol (MCP) JSON-RPC 2.0 stdio server [scripts/mcp-server.ts:1-4](). This page also overviews verification harnesses, custom bot MCP servers, and evaluation suites.

For deep technical specifications, refer to the child pages:
- [MCP Tool Surface & Protocol](#10.1)
- [control-omb & Verification Harness](#10.2)
- [Custom MCP Servers for Bots](#10.3)
- [Evals Harness (evals/)](#10.4)

---

### External MCP Architecture

The MCP server acts as a translation layer between external desktop clients (such as Claude Desktop or Cursor) and the local OpenMausBot harness server [docs/mcp-server.md:3-4](). It performs automatic port discovery, validates base URLs against security constraints, and projects message transcripts while scrubbing sensitive credentials [scripts/mcp-server.ts:7-120]().

Diagram: MCP Architecture Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExternalOrchestrator["ExternalMCPClient"]
    end
    subgraph "CodeEntitySpace"
        McpServer["scripts/mcp-server.ts"]
        MessageProjection["scripts/mcp-message-projection.ts"]
        HarnessApi["server/index.ts"]
        Store["server/store.ts"]
    end
    ExternalOrchestrator -- "JSON-RPC 2.0 (stdio)" --> McpServer
    McpServer -- "projectMessage()" --> MessageProjection
    McpServer -- "fetchJson()" --> HarnessApi
    HarnessApi <--> Store
```
Sources: [scripts/mcp-server.ts:1-125](), [scripts/mcp-message-projection.ts:1-10](), [server/index.ts:1-15]()

---

### 10.1. MCP Tool Surface & Protocol

The MCP server implements a closed, annotated set of orchestration tools [server/mcp-server.test.ts:60-74](). Tools are partitioned into inspection (`list_bots`, `list_channels`, `search_messages`), management (`create_bot`, `update_bot_profile`), and execution (`send_bot_message`, `wait_for_conversation`, `interrupt_conversation`) categories [docs/mcp-server.md:120-127](). All responses pass through projection filters in `scripts/mcp-message-projection.ts` to strip raw pixel data and secure credentials [scripts/mcp-message-projection.ts:1-76]().

For details, see [MCP Tool Surface & Protocol](#10.1).

Sources: [scripts/mcp-server.ts:127-200](), [scripts/mcp-message-projection.ts:1-76](), [docs/mcp-server.md:120-147]()

---

### 10.2. control-omb & Verification Harness

To verify behavior without manual UI interaction, OpenMausBot provides the `scripts/control-omb.ts` CLI harness. It shares the exact URL resolution, task pinning, and redaction logic of the production MCP server [docs/verification/waits.md:3-6](). Developers use it to spin up isolated verification instances, drive headless browser tests, and assert expected message timelines.

For details, see [control-omb & Verification Harness](#10.2).

Sources: [scripts/control-omb.ts:1-30](), [docs/verification/waits.md:1-25]()

---

### 10.3. Custom MCP Servers for Bots

In addition to exposing OpenMausBot as an MCP server, individual bots can mount external user-defined custom MCP servers into their execution runtimes [docs/custom-mcp-servers.md:1-15](). This mechanism handles transport bridging, schema conversion from external specifications, and team connection sharing.

For details, see [Custom MCP Servers for Bots](#10.3).

Sources: [docs/custom-mcp-servers.md:1-20]()

---

### 10.4. Evals Harness (evals/)

The `evals/` directory houses golden and live evaluation suites, runners, scorers, scenarios, and mock judges. These evaluation pipelines test prompt regressions, multi-agent coordination, and skill execution benchmarks, integrating directly into the continuous integration pipeline.

Diagram: Evaluation and Verification Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestScenarios["EvaluationScenarios"]
    end
    subgraph "CodeEntitySpace"
        ControlOmb["scripts/control-omb.ts"]
        McpTest["server/mcp-server.test.ts"]
        EvalsRunner["evals/runner.ts"]
        HarnessServer["server/index.ts"]
    end
    TestScenarios -- "drives" --> EvalsRunner
    EvalsRunner -- "tests" --> HarnessServer
    ControlOmb -- "verifies UI" --> HarnessServer
    McpTest -- "validates protocol" --> McpServer["scripts/mcp-server.ts"]
```
Sources: [scripts/control-omb.ts:1-20](), [server/mcp-server.test.ts:1-20]()

For details, see [Evals Harness (evals/)](#10.4).

Sources: [evals/]()

---

