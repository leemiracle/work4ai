<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 4 TypeScript SDK · fetched 2026-11-13 -->

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migrating-to-1-0.mdx](docs/migrating-to-1-0.mdx)
- [sdks/typescript/packages/cli/package.json](sdks/typescript/packages/cli/package.json)
- [sdks/typescript/packages/client/package.json](sdks/typescript/packages/client/package.json)
- [sdks/typescript/packages/client/src/agent/__tests__/agent-result.test.ts](sdks/typescript/packages/client/src/agent/__tests__/agent-result.test.ts)
- [sdks/typescript/packages/core/package.json](sdks/typescript/packages/core/package.json)
- [sdks/typescript/packages/core/scripts/verify-zod-matrix.mjs](sdks/typescript/packages/core/scripts/verify-zod-matrix.mjs)
- [sdks/typescript/packages/encoder/README.md](sdks/typescript/packages/encoder/README.md)
- [sdks/typescript/packages/encoder/package.json](sdks/typescript/packages/encoder/package.json)
- [sdks/typescript/packages/proto/README.md](sdks/typescript/packages/proto/README.md)
- [sdks/typescript/packages/proto/package.json](sdks/typescript/packages/proto/package.json)

</details>



This page provides a high-level overview of the TypeScript SDK packages and architecture within the AG-UI protocol repository. The SDK implements the AG-UI protocol for building agentic systems that complement other protocols like MCP and A2A. It is composed of modular packages that collectively provide schema definitions, runtime libraries, serialization utilities, and developer tooling.

This page serves as a parent index for the detailed documentation of each package and major submodule. For in-depth coverage and API references, see the linked child pages mentioned below.

---

## Package Overview and Role

The TypeScript SDK is published under the `@ag-ui` npm scope and organized into core packages. Each package focuses on a specific aspect of protocol implementation or developer support:

| Package           | npm Name            | Purpose                                                            |
|-------------------|---------------------|-------------------------------------------------------------------|
| Core              | `@ag-ui/core`       | Core protocol types, enums (`EventType`), Zod schemas, event factories, and utilities. Defines contract shapes without runtime logic. |
| Client            | `@ag-ui/client`     | `AbstractAgent` base class, `HttpAgent`, middleware system, event application pipeline, verification, and event subscribers. Implements runtime agent logic. |
| Encoder           | `@ag-ui/encoder`    | Utilities to encode/decode events into SSE and binary formats for streaming over HTTP. Used primarily server-side for serialization. |
| Proto             | `@ag-ui/proto`      | Protobuf definitions and generated TypeScript bindings. Handles compact binary serialization and deserialization. |
| CLI               | `create-ag-ui-app`  | Command-line scaffolding tool for bootstrapping AG-UI projects with interactive setup and template provisioning. |

Beyond these, the SDK includes middleware packages supporting usability (A2A, MCP, throttling) and the `@ag-ui/a2ui-toolkit` for UI tool composability.

Sources: [sdks/typescript/packages/core/package.json:2-4](), [sdks/typescript/packages/client/package.json:2-4](), [sdks/typescript/packages/encoder/package.json:2-4](), [sdks/typescript/packages/proto/package.json:2-4](), [sdks/typescript/packages/cli/package.json:2-4]()

---

## Dependency and Architecture Graph

The following dependency graph bridges natural language descriptions to concrete code entities, visualizing internal relationships among the main TypeScript packages and external libraries:

```mermaid
graph BT
    subgraph "External Libraries"
        rxjs["rxjs"]
        zod["zod"]
        bufbuild["@bufbuild/protobuf"]
        uuid["uuid"]
        fastpatch["fast-json-patch"]
        giget["giget"]
        inquirer["inquirer"]
        commander["commander"]
    end

    subgraph "TypeScript SDK Packages"
        core["@ag-ui/core\nEvent schemas, EventType enum, validation"]
        proto["@ag-ui/proto\nProtobuf definitions, codegen"]
        encoder["@ag-ui/encoder\nSSE and binary serialization"]
        client["@ag-ui/client\nAbstractAgent, HttpAgent, middleware, event pipeline"]
        cli["create-ag-ui-app\nProject scaffolder CLI"]
    end

    rxjs --> client
    zod --> core
    zod --> client
    bufbuild --> proto
    core --> proto
    core --> encoder
    proto --> encoder
    core --> client
    encoder --> client
    proto --> client
    uuid --> client
    fastpatch --> client
    giget --> cli
    inquirer --> cli
    commander --> cli
```

Sources: [sdks/typescript/packages/core/package.json:29-31](), [sdks/typescript/packages/client/package.json:34-45](), [sdks/typescript/packages/encoder/package.json:29-32](), [sdks/typescript/packages/proto/package.json:30-34](), [sdks/typescript/packages/cli/package.json:34-39]()

---

## 4.1 Core Package (`@ag-ui/core`)

The foundational package `@ag-ui/core` houses the protocol's event and message type definitions without implementing runtime logic. It defines the schema of agent communication via the `EventType` enum, Zod schemas, typed factory functions, and core union types like `AGUIEvent` and `Message`.

For comprehensive type definitions, event enums, and factory details, see [Core Package (@ag-ui/core)](__CHILD_4_1__) (refer to sub-topic 4.1).

Sources: [sdks/typescript/packages/core/package.json:29-31](), [sdks/typescript/packages/core/src/events.ts:13-65]()

---

## 4.2 Client Library (`@ag-ui/client`)

`@ag-ui/client` delivers the runtime agent framework for interactive single or multi-agent applications. It provides the `AbstractAgent` base class, the `HttpAgent` implementation, the `AgentSubscriber` interface, and middleware support integrated via `.use()` chaining.

### Event Processing Pipeline Architecture

```mermaid
flowchart TD
    agentrun["AbstractAgent.run(input)\nObservable<BaseEvent>"]
    transform["transformChunks()\nRxJS operator\nExpands CHUNK events"]
    verify["verifyEvents()\nRxJS operator\nValidates event sequences"]
    apply["apply()\nApplies events to agent state\nCalls defaultApplyEvents"]
    subscribers["AgentSubscriber[]\nonNewMessage / onStateChanged / onNewToolCall"]
    agentstate["AbstractAgent\n.messages\n.state"]

    agentrun --> transform
    transform --> verify
    verify --> apply
    apply --> subscribers
    subscribers --> agentstate
```

For more detailed components and middleware usage, see [Client Library (@ag-ui/client)](__CHILD_4_2__) (refer to sub-topic 4.2).

Sources: [sdks/typescript/packages/client/src/agent/agent.ts:51-156](), [sdks/typescript/packages/client/src/agent/http.ts:14-67]()

---

## 4.3 Event Encoder (`@ag-ui/encoder`)

The `@ag-ui/encoder` package provides serialization utilities to convert `AGUIEvent` objects into efficient network formats such as Server-Sent Events (SSE) and Protocol Buffers. It ensures protocol-compliant encoding and supports omitting optional nulls for cleaner payloads.

For usage, implementation details, and test coverage overview, see [Event Encoder (@ag-ui/encoder)](__CHILD_4_3__) (refer to sub-topic 4.3).

Sources: [sdks/typescript/packages/encoder/package.json:29-32]()

---

## 4.4 Protocol Buffers (`@ag-ui/proto`)

The `@ag-ui/proto` package encapsulates all `.proto` specification files and the generated TypeScript sources that define the binary wire format of AG-UI events using `protoc` and `ts_proto`.

For protobuf file structures, generation instructions, and integration notes, see [Protocol Buffers (@ag-ui/proto)](__CHILD_4_4__) (refer to sub-topic 4.4).

Sources: [sdks/typescript/packages/proto/package.json:21-35]()

---

## 4.5 Middleware Packages

The TypeScript SDK includes middleware packages designed to be composed with `AbstractAgent` via the `.use()` method, covering A2A, A2UI, MCP apps, event throttling, and starter templates.

For a detailed list of middleware packages, structure, and composition approach, see [Middleware Packages](__CHILD_4_5__) (refer to sub-topic 4.5).

Sources: [sdks/typescript/packages/client/src/agent/agent.ts:148-154]()

---

## 4.6 A2UI Toolkit (`@ag-ui/a2ui-toolkit`)

The `@ag-ui/a2ui-toolkit` provides a framework-agnostic toolkit facilitating agent-to-UI subagent tools, including operation builders, validation helpers, prompt orchestration utilities, and surface management.

For architecture, detailed API, and example usage, see [A2UI Toolkit (@ag-ui/a2ui-toolkit)](__CHILD_4_6__) (refer to sub-topic 4.6).

Sources: [sdks/typescript/packages/client/package.json:35-37]()

---

## 4.7 CLI Package (`create-ag-ui-app`)

`create-ag-ui-app` is the TypeScript SDK’s command-line tool designed to simplify starting new AG-UI projects using `giget` and `inquirer`.

For CLI commands, flags, and extension points, see [CLI Package (@ag-ui/cli)](__CHILD_4_7__) (refer to sub-topic 4.7).

Sources: [sdks/typescript/packages/cli/package.json:2-39]()

---

