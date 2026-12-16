<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 4 APIs and SDKs · fetched 2026-11-16 -->

# APIs and SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [docs/API.md](docs/API.md)
- [recipes/langgraph-react/requirements.txt](recipes/langgraph-react/requirements.txt)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the external interfaces exposed by the Sandstorm control plane. Sandstorm offers a JSON/HTTP REST API (`/v1`) for direct integration, alongside official client libraries and bindings in Python, TypeScript, and the Model Context Protocol (MCP). These interfaces allow external services, orchestration tools, and AI agents to programmatically provision, snapshot, branch, and execute code inside isolated microVMs or sandboxes.

For granular endpoint specifications, package structures, and implementation details, refer to the respective child pages:
- [HTTP /v1 API Reference](#4.1)
- [Python SDK](#4.2)
- [TypeScript SDK](#4.3)
- [MCP Server](#4.4)

Sources: [docs/API.md:1-15](), [sdk/typescript/README.md:1-15]()

---

## 4.1. HTTP /v1 API Reference

The Sandstorm control plane exposes a JSON and HTTP API running by default on `127.0.0.1:8889` (supporting TLS via `--tls-cert` and `--tls-key`) [docs/API.md:3-7]. Authentication is handled via bearer tokens when started with `--token-file`, requiring an `Authorization: Bearer <token>` header for all endpoints except liveness probes [docs/API.md:5-10]. 

The API is versioned via URI prefixes (`/v1`), where breaking changes require a new major prefix while maintaining backward compatibility for the previous major version for one minor release [docs/API.md:12-14]. Core functional areas include:
- **Discovery and Health**: `/healthz` for unauthenticated liveness checks, `/version` for daemon and API level reporting, and `/metrics` for Prometheus text exposition [docs/API.md:18-70].
- **Nodes**: Management of fleet nodes via registration, listening modes, and revocation (`POST /v1/nodes`, `POST /v1/node/revoke/:id`) [docs/API.md:74-128].
- **Snapshots**: Creation, listing, inspection, and cascading deletion of microVM rootfs snapshots (`POST /v1/snapshots`, `DELETE /v1/snapshots/:tag`) [docs/API.md:131-197].

```mermaid
graph TD
    Client["Client / SDK"] -->|HTTP /v1| Gateway["api.rs HTTP Router"]
    Gateway -->|Healthz| Health["GET /healthz"]
    Gateway -->|Metrics| Metrics["GET /metrics"]
    Gateway -->|Nodes| NodeHandler["POST /v1/nodes"]
    Gateway -->|Snapshots| SnapshotHandler["POST /v1/snapshots"]
    SnapshotHandler -->|Disk State| SnapshotDir["/var/lib/sandstorm/snapshots"]

    style Client fill:#none,stroke:#333,stroke-width:2px
    style Gateway fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: HTTP API routing architecture bridging external client payloads to backend request handlers in `api.rs`.*

Sources: [docs/API.md:1-197]()

For details, see [HTTP /v1 API Reference](#4.1).

---

## 4.2. Python SDK

The Python SDK (`sandstorm-sdk`) provides a synchronous and asynchronous client interface mirroring the REST API surface. It encapsulates low-level HTTP interactions into intuitive `Controller` and `Sandbox` classes, allowing developers to spawn isolated environments, execute shell commands, evaluate code snippets, and perform fast copy-on-write `branch()` operations directly from Python applications or AI workflows.

Sources: [sdk/typescript/README.md:52-83]()

For details, see [Python SDK](#4.2).

---

## 4.3. TypeScript SDK

The TypeScript SDK (`@deeplethe/sandstorm`) provides native TypeScript bindings for Node.js (>=20) applications [sdk/typescript/package.json:2-39]. Distributed via npm with provenance verification, the library exports `Controller` and `Sandbox` classes that communicate with the sandstorm daemon over HTTP using standard fetch APIs [sdk/typescript/README.md:16-94].

The package defines its build pipeline and testing framework around TypeScript and Vitest [sdk/typescript/package.json:41-52]. It offers full parity with the Python SDK, translating camelCase method arguments into the snake-case wire format expected by the daemon [sdk/typescript/README.md:52-70].

```mermaid
graph TD
    TSClient["@deeplethe/sandstorm Controller"] -->|HTTP REST| Daemon["sandstormd /v1"]
    subgraph "sdk/typescript/src"
        ControllerClass["Controller"] --> SandboxClass["Sandbox"]
        SandboxClass -->|exec / eval / branch| TSClient
    end

    style TSClient fill:#none,stroke:#333,stroke-width:2px
    style ControllerClass fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: TypeScript SDK component hierarchy in `@deeplethe/sandstorm` connecting application logic to the control plane.*

Sources: [sdk/typescript/package.json:1-57](), [sdk/typescript/README.md:1-94]()

For details, see [TypeScript SDK](#4.3).

---

## 4.4. MCP Server

Sandstorm provides Model Context Protocol (MCP) server bindings under the `sdk/mcp` directory. This integration exposes sandstorm capabilities as MCP tools, allowing AI coding assistants and agent runtimes (such as Claude Desktop, Cursor, or Cline) to dynamically spawn sandboxes, run tests, and branch execution contexts over a standard `stdio` transport layer [sdk/typescript/README.md:138-141].

Sources: [sdk/typescript/README.md:138-141]()

For details, see [MCP Server](#4.4).

---

