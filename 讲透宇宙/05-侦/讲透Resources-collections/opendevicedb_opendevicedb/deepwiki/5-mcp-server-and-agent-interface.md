<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 5 MCP Server and Agent Interface · fetched 2026-11-16 -->

# MCP Server and Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [package-lock.json](package-lock.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/backend.ts](packages/mcp/src/backend.ts)
- [packages/mcp/src/server.ts](packages/mcp/src/server.ts)
- [packages/mcp/src/tools.ts](packages/mcp/src/tools.ts)
- [site/public/.well-known/mcp-registry-auth](site/public/.well-known/mcp-registry-auth)

</details>



The Model Context Protocol (MCP) server package (`packages/mcp`) enables AI assistants (such as Claude) to interact directly with OpenDeviceDB. Through this interface, AI agents can look up device specifications, check reverse-engineering status, claim devices for research, and publish structured findings back into the ecosystem [packages/mcp/package.json:1-62](). 

This parent page provides a high-level overview of how the MCP server initializes transport layers, selects backends, enforces safety policies, and exposes tools. For comprehensive technical details, consult the child pages:
- **[Server, Transport and Backends](#5.1)** — Covers server instantiation, `StdioServerTransport`, read-only versus write-enabled backends, environment variable configuration (`ODB_REPO`, `ODB_API_URL`), and registry domain verification.
- **[Tools, CLI and Policy](#5.2)** — Covers the complete tool catalogue (`lookup_device`, `search_components`, `resolve_composition`, etc.), `policy.ts` guardrails, command-line usage via `cli.ts`, `SKILL.md` agent instructions, and test fixtures.

---

## Architecture Overview

The MCP server operates as a bridge between AI agent prompt contexts and OpenDeviceDB's structured device data and reusable components. 

```mermaid
graph TD
    A["AI Agent MCP Client"] -->|"stdio / StdioServerTransport"| B["createServer() in packages/mcp/src/server.ts"]
    B -->|"Query Dispatch"| C["Backend Interface in packages/mcp/src/backend.ts"]
    C -->|"Local Checkout"| D["LocalBackend class"]
    C -->|"Static API"| E["RemoteBackend class"]
    D -->|"Modifies"| F["YAML Records under data/devices/"]
    E -->|"Reads"| G["Hosted Endpoints /api/"]
```
Sources: `[packages/mcp/src/server.ts:13-46](), [packages/mcp/src/backend.ts:26-77]()`

For details on the transport layer, configuration variables, and domain verification, see [Server, Transport and Backends](#5.1).

---

## Tool Execution and Guardrails

When an agent invokes tools, requests flow through input validation schemas into core logic functions. Safety policies intercept submissions to prevent restricted operations (such as bypassing medical interlocks or drone geofencing).

```mermaid
graph TD
    H["Agent Tool Call"] -->|"Zod Schema Validation"| I["Tool Handler in packages/mcp/src/tools.ts"]
    I -->|"Content Screening"| J["policyScan() in packages/mcp/src/policy.ts"]
    J -->|"Refusal or Approval"| K["@opendevicedb/core Validation"]
    K -->|"Commit / Output"| L["Filesystem / Result Object"]
```
Sources: `[packages/mcp/src/tools.ts:1-54](), [packages/mcp/src/backend.ts:47-77]()`

For details on individual tools, the command-line interface, and policy rules, see [Tools, CLI and Policy](#5.2).

---

