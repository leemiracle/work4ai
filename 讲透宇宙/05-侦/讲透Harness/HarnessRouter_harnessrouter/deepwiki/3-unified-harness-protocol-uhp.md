<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 3 Unified Harness Protocol (UHP) · fetched 2026-11-13 -->

# Unified Harness Protocol (UHP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_session_delete.py](gateway/tests/test_session_delete.py)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/VERSIONING.md](protocol/VERSIONING.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/schema/uhp-2026-08-11.openapi.yaml](protocol/schema/uhp-2026-08-11.openapi.yaml)
- [protocol/schema/uhp-2026-08-11.schema.json](protocol/schema/uhp-2026-08-11.schema.json)
- [protocol/versions/2026-08-11/harnesses.md](protocol/versions/2026-08-11/harnesses.md)
- [protocol/versions/2026-08-11/index.md](protocol/versions/2026-08-11/index.md)
- [protocol/versions/2026-08-11/sessions.md](protocol/versions/2026-08-11/sessions.md)

</details>



The **Unified Harness Protocol (UHP)** is an open HTTP standard designed to run complete agent harnesses as shared infrastructure. Unlike standard model APIs that provide a single "turn" interaction (messages in, tokens out), UHP introduces the "task" concept — work input to a running agent that manages its own session, tools, and working directory, returning results and optionally produced files [protocol/schema/uhp-2026-08-11.openapi.yaml:180-188](), [protocol/README.md:1-3,32-35]().

HarnessRouter Community Edition (CE) is the reference implementation of the UHP server-side protocol [protocol/conformance/README.md:1-5](). This page offers a high-level overview of UHP's purpose, its conformance classes, versioning approach, and specification structure, serving as the parent with links to detailed child pages.

---

## Purpose and Scope

UHP provides a uniform HTTP API to interact with diverse agent runtimes ("harnesses") such as **Codex**, **Claude Code**, **Hermes**, and others [protocol/schema/uhp-2026-08-11.openapi.yaml:98-155](). It abstracts differences between them behind a stable interface for:

- Discovering available harnesses and their models
- Running tasks, streaming progress, and handling cancellations
- Managing sessions for multi-turn conversations
- Uploading and downloading files involved in tasks
- Attaching plugins, skills, and external MCP servers
- Controlling environments built from project files and dependencies

The protocol aims to decouple clients from intricacies of specific agent implementations and support flexible deployment topologies [protocol/versions/2026-08-11/index.md:5-15]().

---

## Conformance Classes

UHP defines three **conformance classes**:

- **Core**: Basic operation — discovery, version negotiation, authentication, task launch and streaming, sessions, cancellation, essential error handling.
- **Extended**: Adds session listing, session inspection, input and output file handling.
- **Full**: Includes harness management (create/update/delete), skill folder round-trips, session sharing (read-only access), plugin package support, and full MCP integration.

A server's conformance is verified by running the UHP Conformance Suite command-line tool [`uhp-conformance`] against it [protocol/conformance/README.md:54-93]().

---

## Versioning Scheme

UHP versions use **date-based identifiers** of the form `YYYY-MM-DD` (e.g. `2026-09-28`) rather than semantic versioning [protocol/VERSIONING.md:3-15]():

- Versions are immutable in structure once published.
- A server **MUST** report the version served in the `UHP-Version` HTTP response header on every response [protocol/conformance/uhp_conformance/checks.py:141-173]().
- Servers **MUST** reject unsupported versions explicitly, not silently downgrade [protocol/VERSIONING.md:43-54]().
- Clients **MUST** ignore unknown fields and event types for forward compatibility.

Multiple versions may be served simultaneously for extended compatibility, and older versions remain published indefinitely [protocol/CHANGELOG.md:5-65]().

---

## Protocol Specification Structure

The specification is split into chapters addressing different protocol domains:

| Chapter        | Description                                                       | Coverage Scale           |
|----------------|-----------------------------------------------------------------|-------------------------|
| Architecture   | Roles (Client, Server, Harness), conformance classes, object model, authentication, design principles | Foundation (all classes) |
| Lifecycle      | Version negotiation, capability discovery, task states, concurrency | Core                    |
| Harnesses      | Harness discovery, configuration, models, skills, MCP servers   | Full                    |
| Tasks          | Task execution, streaming, response shapes, idempotency         | Core                    |
| Streaming      | Event stream vocabulary, ordering, reconnection                  | Core                    |
| Sessions       | Continuations, inspection, cancellation, sharing, deletion      | Extended/Full            |
| Files          | Input files, artifacts, download, retention                      | Extended                 |
| Errors         | Error envelope, codes, retry rules, timeouts                     | Core                    |
| Security       | Credential management, object scoping, artifact access           | Core                    |
| Schema         | Machine-readable JSON Schema and OpenAPI artifacts               | All                     |

The normative behavioral specification lives alongside machine-readable OpenAPI 3.1 definitions and JSON Schemas, which are auto-generated from source YAML files [protocol/versions/2026-08-11/index.md:4-22](), [protocol/schema/uhp-2026-08-11.schema.json:1-110]().

---

## Interaction Flow Overview

Client applications use the UHP HTTP API exposed at paths prefixed with `/v1/`. Core endpoints include:

- `GET /v1/uhp`: Discovery document listing versions, capabilities, and conformance class (served without authentication).
- `GET /v1/harnesses`: List configured harnesses available to the client.
- `POST /v1/responses`: Submit tasks to run in a harness, optionally streamed.
- `GET /v1/sessions/{id}`: Inspect a session's state and history.
- `POST /v1/responses/{id}/cancel`: Cancel a running task.
- Additional extended/full endpoints for harness management, files, session sharing, plugins.

The following diagram shows the relationship between natural language domain concepts and their code entities and API surfaces:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[/"Agent Task"/]
        B[/"Conversation Context"/]
        C[/"Agent Runtime"/]
    end

    subgraph "CodeEntitySpace"
        direction LR
        TaskEntity["Response Object"]
        SessionEntity["Session Object"]
        HarnessEntity["Harness Object"]

        POST_Task["POST /v1/responses"]
        GET_Session["GET /v1/sessions/{id}"]
        GET_Harnesses["GET /v1/harnesses"]
    end

    A --> TaskEntity
    B --> SessionEntity
    C --> HarnessEntity

    TaskEntity -.-> POST_Task
    SessionEntity -.-> GET_Session
    HarnessEntity -.-> GET_Harnesses
```

Sources: [protocol/schema/uhp-2026-08-11.openapi.yaml:44-150](), [protocol/versions/2026-08-11/sessions.md:1-166](), [protocol/conformance/uhp_conformance/checks.py:87-147]()

---

## Sub-Topics and Child Pages

### 3.1 UHP Specification

The UHP Specification provides a detailed normative description for each supported version (such as `2026-08-11`, `2026-09-12`, and `2026-09-28`). It defines the core protocol roles, conformance classes, endpoint surface, task lifecycle, sessions, streaming events, file and environment handling, error model, reserved request fields, schema definitions, and OpenAPI artifacts.

For comprehensive details on each version’s specification, see [UHP Specification](#3.1).

Sources: [protocol/versions/2026-08-11/index.md:1-76](), [protocol/schema/uhp-2026-08-11.openapi.yaml:1-200](), [protocol/CHANGELOG.md:5-43]()

---

### 3.2 UHP Conformance Suite

The UHP Conformance Suite is a fully automated CLI tool [`uhp-conformance`] that runs against any UHP server via HTTP to verify correctness and interoperability. It rigorously tests the server based on the conformance classes (Core, Extended, Full) by sending real tasks, validating streaming event behavior, session lifecycle, error cases, plugin integration, file uploads/downloads, and more.

Key features include:

- Command line options to specify the server URL, API key, conformance class, harness, model, and output formats.
- Extensive checks each targeting specific protocol requirements, named and linked to specification sections.
- Real-time and post-mortem failure detection for subtle issues like event flushing delays, cancellation behavior, security flaws in artifact headers, and session sharing restrictions.
- Produces machine-readable JSON conformance reports for publishing.

For usage, coverage, and how to interpret results, see [UHP Conformance Suite](#3.2).

Sources: [protocol/conformance/README.md:1-107](), [protocol/conformance/uhp_conformance/checks.py:1-163](), [protocol/conformance/pyproject.toml:1-25]()

---

### 3.3 Protocol Site and Publishing

The Unified Harness Protocol documentation, schema, and OpenAPI specifications are built and published via scripts in `protocol/site/build.py` and `schema/build.py`. Deployment is managed with configuration files such as `vercel.json`, supporting versioning conventions and multi-version serving.

This infrastructure also manages:

- The registry of UHP implementations in `IMPLEMENTATIONS.md`
- Automated version and naming conventions adherence
- Publishing stable protocol versions and changelogs

For details on the build process, publishing pipeline, and maintaining the public protocol site, see [Protocol Site and Publishing](#3.3).

Sources: [protocol/README.md:44-50](), [protocol/versions/2026-08-11/index.md:75-76]()

---

# Summary

UHP orchestrates running complete agent harnesses via a standardized HTTP API facilitating discovery, orchestration, streaming interaction, session continuity, file transfer, plugin integration, and environmental control. It supports three conformance tiers, robust versioning, and is verified by a comprehensive conformance test suite.

HarnessRouter CE implements and serves as the reference server for UHP’s evolving versions.

---

# Additional Diagrams Bridging Concepts to Code

## Diagram: UHP Roles and Core API Endpoints Mapping

```mermaid
graph LR
    Client["UHP Client"]
    Server["UHP Server (Gateway)"]
    Harness["Harness Runtime (Runner)"]

    Client -->|HTTP /v1/uhp (Discovery)| Server
    Client -->|HTTP /v1/harnesses| Server
    Client -->|HTTP POST /v1/responses| Server

    Server -->|Spawns and Talks| Harness
    Harness -->|Streams Events, Produces Files| Server
    Server -->|SSE Stream, HTTP Responses| Client
```
Sources: [protocol/README.md:80-101](), [protocol/schema/uhp-2026-08-11.openapi.yaml:179-188]()

---

## Diagram: UHP Conformance to Specification Artifacts

```mermaid
graph TD
    Spec["Protocol Specification (Markdown, OpenAPI, Schema)"]
    Suite["Conformance Suite (`uhp-conformance`)"]
    Impl["HarnessRouter CE (Reference Implementation)"]

    Spec --> Suite
    Suite --> Impl
    Impl -->|Passes Tests| Suite
    Suite -->|Certifies| Impl
```

This cyclical relationship embodies the "Three Artifacts" rule: specification, reference implementation, and conformance suite must evolve together for proper governance.

Sources: [protocol/conformance/README.md:1-100](), [protocol/CHANGELOG.md:5-65]()

---

# References

- UHP OpenAPI and JSON Schema: `protocol/schema/uhp-2026-08-11.openapi.yaml`, `protocol/schema/uhp-2026-08-11.schema.json`
- UHP Specification chapters: `protocol/versions/2026-08-11/index.md` and sub-documents
- UHP Conformance Suite: `protocol/conformance/README.md`, `protocol/conformance/uhp_conformance/checks.py`
- Versioning Policy: `protocol/VERSIONING.md`
- Changelog: `protocol/CHANGELOG.md`

---

