<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 12 Protocol Specification and Conformance Suite · fetched 2026-11-13 -->

# Protocol Specification and Conformance Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agentic-protocols.mdx](docs/agentic-protocols.mdx)
- [docs/concepts/events.mdx](docs/concepts/events.mdx)
- [docs/concepts/generative-ui-specs.mdx](docs/concepts/generative-ui-specs.mdx)
- [docs/concepts/messages.mdx](docs/concepts/messages.mdx)
- [docs/concepts/reasoning.mdx](docs/concepts/reasoning.mdx)
- [docs/concepts/serialization.mdx](docs/concepts/serialization.mdx)
- [docs/concepts/tools.mdx](docs/concepts/tools.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/logo/dotnet.svg](docs/logo/dotnet.svg)
- [docs/quickstart/clients.mdx](docs/quickstart/clients.mdx)
- [docs/sdk/dotnet/abstractions/events.mdx](docs/sdk/dotnet/abstractions/events.mdx)
- [docs/sdk/dotnet/abstractions/overview.mdx](docs/sdk/dotnet/abstractions/overview.mdx)
- [docs/sdk/dotnet/abstractions/types.mdx](docs/sdk/dotnet/abstractions/types.mdx)
- [docs/sdk/dotnet/client/overview.mdx](docs/sdk/dotnet/client/overview.mdx)
- [docs/sdk/dotnet/hosting/endpoints.mdx](docs/sdk/dotnet/hosting/endpoints.mdx)
- [docs/sdk/dotnet/hosting/extensibility.mdx](docs/sdk/dotnet/hosting/extensibility.mdx)
- [docs/sdk/dotnet/hosting/overview.mdx](docs/sdk/dotnet/hosting/overview.mdx)
- [docs/sdk/js/client/compaction.mdx](docs/sdk/js/client/compaction.mdx)
- [docs/sdk/js/core/events.mdx](docs/sdk/js/core/events.mdx)
- [docs/sdk/js/core/types.mdx](docs/sdk/js/core/types.mdx)
- [docs/sdk/kotlin/core/types.mdx](docs/sdk/kotlin/core/types.mdx)
- [docs/sdk/python/core/events.mdx](docs/sdk/python/core/events.mdx)
- [docs/sdk/python/core/multimodal-inputs.mdx](docs/sdk/python/core/multimodal-inputs.mdx)
- [docs/sdk/python/core/types.mdx](docs/sdk/python/core/types.mdx)
- [docs/style.css](docs/style.css)
- [docs/support.mdx](docs/support.mdx)
- [docs/talk-to-us.mdx](docs/talk-to-us.mdx)
- [sdks/community/c++/CMakeLists.txt](sdks/community/c++/CMakeLists.txt)
- [sdks/community/c++/README.md](sdks/community/c++/README.md)

</details>



This section provides a high-level overview of the protocol specification and conformance infrastructure within the AG-UI repository. It is primarily focused on the contents of the `spec/` directory, which defines the machine-readable contract of the AG-UI protocol, along with extensive tooling for testing conformance, generating code, and producing reconciliation reports.

The topics covered here revolve around how the protocol is formally specified using JSON Schema, how conformance is validated using curated event fixture streams, the automated machinery that translates the JSON Schema into SDK types across several programming languages, and how system state and event reconciliation is analyzed and reported.

This page is a parent page and links to detailed child pages for more exhaustive explanations of each sub-topic:

- For schema layout, closed objects, forgiving receivers, accept/reject fixtures, conformance streams, and harness tests, see [Schema, Fixtures, and Conformance Harness](#12.1) [docs/docs.json:149-152]().
- For schema-in/source-out determinism, proto-freeze ledgers, publishing guards, and reconciliation reporting, see [Code Generation and Reconciliation](#12.2) [docs/docs.json:149-152]().

---

## 1. JSON Schema Contract

At the core of the specification is a comprehensive **JSON Schema** that defines the full AG-UI protocol contract. This schema precisely describes the allowed event types, their fields, and the structural invariants every message must follow. Key aspects include:

- A closed object model where only declared fields are permitted; unknown fields fail validation unless explicitly tolerated by behavioral rules.
- A rich enumeration of event types (`EventType`), covering chat messages, tool calls, state synchronization, reasoning, lifecycle (run/step) events, subagents, and activity reporting.
- Use of discriminated unions to distinguish event kinds by their `"type"` property.
- Inclusion of metadata, raw event carriers, and attribution fields such as `subagentRunId`.
- Explicit schema anchors for all entities, facilitating precise referencing and automated code generation.
- Distinction between structural validation (checked by JSON Schema) and behavioral rules (stated normatively in prose but not enforced by the schema validator).

This schema acts as the **authoritative machine-readable contract** for the protocol, ensuring protocol messages are consistent across implementations and enabling multiple SDKs to share a common understanding.

### Schema Location and Details
The active schema for the draft protocol is stored at:

```
docs/spec/draft/schema.json
```

which is the authoritative source consumed by code generators, validators, and test fixtures. It is complemented by prose pages detailing behavioral interpretations and usage rules.

Sources: `docs/spec/draft/schema.json:1-122`, `docs/docs.json:149-152`

---

## 2. Protocol Fixtures and Conformance Streams

To ensure protocol implementations conform strictly to the specification, the repository includes curated **acceptance and rejection fixture streams** representing canonical, valid, and intentionally malformed sequences of protocol events.

- All conformance fixtures reside under `spec/1.0/conformance/streams/`.
- Fixtures test boundary cases such as omitting required fields, version negotiation edge cases, event ordering rules, and error reporting paths.
- Test harnesses consume these fixtures to verify runtime adherence against schema validation and behavioral expectations.
- The conformance suite includes coverage for positive tests (should be accepted) and negative tests (should be rejected or cause warnings).
  
This approach guarantees that SDKs and components across languages and platforms behave uniformly when encountering the full spectrum of protocol-valid event sequences.

Sources: `docs/docs.json:133-145`

---

## 3. Conformance Test Harness

The conformance **test harness** leverages these fixtures and the JSON Schema to execute structural validation and behavioral conformance:

- The harness interprets event streams, validating events against the schema and simulating producer-consumer messaging flows.
- It checks protocol version negotiation semantics, event ordering, error recognition, and policies like tolerant acceptance of unknown fields.
- Executed as part of CI workflows and SDK unit tests, it provides automated early detection of protocol violations.
- Includes specialized support for interpreting warning situations (e.g., unknown or newer protocol versions), which SDKs must identify and handle gracefully.

Sources: `sdks/dotnet/tests/AGUI.Client.UnitTests/ProtocolVersionTest.cs:1-185`

---

## 4. Code Generator

The AG-UI repository provides an automated **code generation subsystem** bridging the JSON Schema to programming language models:

- The generator accepts the JSON Schema as input and produces **source code** defining type-safe classes, enums, and serialization logic.
- This mechanism ensures every SDK version derives its model classes from the exact same authoritative input, maintaining parity across languages.
- The code generator enforces **source-out determinism**, so generated code is stable across runs unless the schema changes.
- It also supports generating code for multiple languages (TypeScript, Python, .NET, etc.) from a single schema.
- Published manifests and publishing guards prevent accidental release of code mismatched with the current schema version.

Sources: `docs/spec/draft/architecture.mdx:1-100`

---

## 5. Reconciliation Reporting

A critical component of the protocol tooling is the **reconciliation reporting** process, which analyzes event streams and their resulting state:

- Using the tooling found in `tools/reconcile.ts`, event streams replay against expected state snapshots derived from the protocol.
- The process generates `RECONCILIATION.md`, a human-readable report summarizing any discrepancies or divergences between expected and actual state.
- This report assists in debugging protocol implementations and in ensuring stateful synchronizations are exact and consistent.

Sources: `README.md:41-55`

---

## 6. Protocol Versioning and Compatibility

Version negotiation is an integral part of protocol conformance:

- The protocol uses version strings (e.g., `"1.0"`) embedded in `RUN_STARTED` events and `RunAgentInput`.
- SDKs must declare the version they speak and assess the peer’s declared version, warning on unrecognized or newer versions.
- This mechanism allows graceful backward and forward compatibility without breaking streaming pipelines or event interpretation.

Sources: `sdks/dotnet/src/AGUI.Client/Internal/AGUIProtocolVersion.cs:1-164`, `sdks/python/ag_ui/core/version.py:1-39`

---

# Interrelations and Workflows

Below is a conceptual diagram showing how the pieces in this suite relate from natural language concepts to concrete code entities.

Title: "Protocol Specification Architecture and Code Entities"
```mermaid
graph LR
  NL_Schema["NaturalLanguageProtocolSchema"] --> JSON_Schema["JSONSchemaContract"]
  JSON_Schema --> CodeGen["CodeGenerator"]
  CodeGen --> SDK_TS["TypeScriptSDKTypes"]
  CodeGen --> SDK_PY["PythonSDKTypes"]
  CodeGen --> SDK_DOTNET["DotNetSDKTypes"]

  Fixtures["ConformanceFixtures"] --> ConformanceHarness["ConformanceTestHarness"]
  JSON_Schema --> ConformanceHarness
  ConformanceHarness --> Testing["SDKUnitAndIntegrationTests"]

  EventStreams["EventStreams"] --> ReconcileTool["ReconciliationTool"]
  ReconcileTool --> RECONCILIATION_MD["ReconciliationReportMarkdown"]

  subgraph NL_Space ["Natural Language Space"]
    NL_Schema
    Fixtures
  end

  subgraph Code_Space ["Code Entity Space"]
    CodeGen
    SDK_TS
    SDK_PY
    SDK_DOTNET
    ConformanceHarness
    Testing
    ReconcileTool
    RECONCILIATION_MD
  end
```

Sources: `docs/spec/draft/schema.json:1-122`, `docs/docs.json:149-152`

---

# Bridge Diagram: Protocol Concepts to .NET Client Implementation Example

This diagram associates natural language protocol concepts with their corresponding .NET SDK code entities, highlighting version negotiation and event streaming aspects:

Title: "Protocol Concepts to .NET Code Entities"
```mermaid
graph TD
  RunAgentInput_NL["RunAgentInputNaturalLanguage"] -->|schema-defined| RunAgentInput_CS["RunAgentInputClass"]

  RunStartedEvent_NL["RunStartedEventProtocol"] -->|schema-defined| RunStartedEvent_CS["RunStartedEventClass"]

  ProtocolVersion_NL["ProtocolVersioningSpec"] --> AGUIProtocolVersion_CS["AGUIProtocolVersionInternal"]

  ClientCall["ClientExecutionCall"] --> AGUIChatClient_CS["AGUIChatClient"]
  AGUIChatClient_CS -->|uses| IAGUITransport_CS["IAGUITransportInterface"]

  AGUIChatClient_CS -->|sends| RunAgentInput_CS
  AGUIChatClient_CS -->|receives| BaseEvent_CS["BaseEventClass"]

  EventStreaming["StreamingEventPipeline"] --> AGUIChatClient_CS

  AGUIProtocolVersion_CS -->|judges| RunStartedEvent_CS
```

Sources: `sdks/dotnet/src/AGUI.Client/AGUIChatClient.cs:1-154`, `sdks/dotnet/src/AGUI.Client/Internal/AGUIProtocolVersion.cs:1-164`

---

# Summary

This parent page orients readers to the overall design and relationships of the *Protocol Specification and Conformance Suite* within the AG-UI project. The JSON Schema specifies the protocol structure, fixtures provide canonical event streams for validation, the conformance harness runs automated protocol correctness tests, the code generator produces type-safe SDK coding surfaces, and the reconciliation tooling ensures state consistency.

Detailed coverage of each sub-area is delegated to child pages:

- For the JSON Schema design, fixtures, streams, and the harness tests, see [Schema, Fixtures, and Conformance Harness](#12.1) [docs/docs.json:149-152]().
- For code generation mechanics, proto freezing, publishing manifests, and reconciliation report generation, see [Code Generation and Reconciliation](#12.2) [docs/docs.json:149-152]().

---

### Sources

- `docs/spec/draft/schema.json:1-122`  
- `docs/docs.json:149-152`  
- `sdks/dotnet/src/AGUI.Client/AGUIChatClient.cs:1-154`  
- `sdks/dotnet/src/AGUI.Client/Internal/AGUIProtocolVersion.cs:1-164`  
- `sdks/dotnet/tests/AGUI.Client.UnitTests/ProtocolVersionTest.cs:1-185`  
- `sdks/python/ag_ui/core/version.py:1-39`

---

