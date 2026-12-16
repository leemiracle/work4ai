<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 5 Protocol and SDK · fetched 2026-11-13 -->

# Protocol and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/test/sdk-unix-integration.test.ts](packages/daemon/test/sdk-unix-integration.test.ts)
- [packages/daemon/test/session-title.test.ts](packages/daemon/test/session-title.test.ts)
- [packages/protocol-validation/src/attachments.ts](packages/protocol-validation/src/attachments.ts)
- [packages/protocol-validation/test/attachments.test.ts](packages/protocol-validation/test/attachments.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/src/validate.ts](packages/protocol/src/validate.ts)
- [packages/protocol/test/ajv-parity.test.ts](packages/protocol/test/ajv-parity.test.ts)
- [packages/protocol/test/attachments.slow.test.ts](packages/protocol/test/attachments.slow.test.ts)
- [packages/protocol/test/boundary.test.ts](packages/protocol/test/boundary.test.ts)
- [packages/resource-control-store/src/mcp.ts](packages/resource-control-store/src/mcp.ts)
- [packages/resource-control-store/test/mcp-control.test.ts](packages/resource-control-store/test/mcp-control.test.ts)
- [packages/web-units/src/composer-errors.ts](packages/web-units/src/composer-errors.ts)
- [packages/web-units/test/composer-errors.test.ts](packages/web-units/test/composer-errors.test.ts)
- [packages/worker-runtime/src/commands.ts](packages/worker-runtime/src/commands.ts)
- [packages/worker-runtime/test/resource-reload.test.ts](packages/worker-runtime/test/resource-reload.test.ts)

</details>



## Purpose and Scope

The protocol and client software development kit (SDK) layer defines the wire contracts, serialization standards, schema definitions, validation gates, and client communication interfaces used across the Agnes Harness (AGH) monorepo. Anchored by `@agnes/protocol`, `@agnes/protocol-validation`, and `@agnes/sdk`, this layer ensures strict boundary safety, type parity between TypeBox and Ajv, secure attachment handling, and reliable Unix-socket or network transport for daemon interaction.

For detailed exploration of specific protocol components, refer to the following child pages:
- [Protocol Schemas and Boundary Validation](#5.1) — covers `agnes-v1`, `session-v1`, and preset schemas, generated TypeScript outputs, Ajv parity testing, and boundary export guards.
- [Attachment and Image Validation](#5.2) — covers safe-image decoding, attachment limits, and user message image validation on both the client and core layers.
- [Session Import/Export and Bridges](#5.3) — covers import roundtrips, bridge converters from external agent formats, and session documentation specs.

---

## High-Level Architecture

The protocol boundary isolates internal kernel operations from external daemon clients, web workbenches, and remote integrations. Serialization relies on strict RFC 8785 JSON Canonicalization Scheme (`jcs`) for signature generation and state hashing (`[packages/protocol/src/index.ts:1]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A[""Client Input / SDK Prompt""] --> B[""Message & Attachment Payload""]
    end
    subgraph "Code Entity Space"
      B --> C["validateUserAttachments<br/>packages/protocol-validation/src/attachments.ts:48-89"]
      C --> D["validateEvent<br/>packages/protocol/src/validate.ts:48-77"]
      D --> E["jcs & RpcError<br/>packages/protocol/src/index.ts:1, packages/protocol/src/validate.ts:79-87"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.1: Protocol validation pipeline bridging message input to canonical RPC frames.*  
Sources: `packages/protocol/src/index.ts:1-2`, `packages/protocol/src/validate.ts:48-87`, `packages/protocol-validation/src/attachments.ts:48-89`.

---

## Sub-Topic Overviews

### 5.1 Protocol Schemas and Boundary Validation

The protocol package (`@agnes/protocol`) generates static TypeScript definitions and TypeBox validators from source JSON schemas (`schema/session-v1.json`, `schema/agnes-v1.json`, `schema/model.json`). To guarantee that no unvouched types leak onto the root export surface, the codebase enforces strict boundary export checks and permanent Ajv 2020 differential testing (`[packages/protocol/test/boundary.test.ts:39-176]()`, `[packages/protocol/test/ajv-parity.test.ts:1-78]()`).

For complete details on schema compilation, TypeBox-to-Ajv parity rules, and envelope validation (`validateEvent`), see [Protocol Schemas and Boundary Validation](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
      X[""Schema Definition Edit""] --> Y[""Boundary & Parity Verification""]
    end
    subgraph "Code Entity Space"
      Y --> Z["boundary.test.ts<br/>packages/protocol/test/boundary.test.ts:39-58"]
      Y --> W["ajv-parity.test.ts<br/>packages/protocol/test/ajv-parity.test.ts:1-78"]
      Z --> V["validateEvent<br/>packages/protocol/src/validate.ts:48-77"]
    end
    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:2px
    style Z fill:none,stroke:#000,stroke-width:2px
    style W fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.2: Schema validation and test harness gating protocol exports.*  
Sources: `packages/protocol/test/boundary.test.ts:39-176`, `packages/protocol/test/ajv-parity.test.ts:1-78`, `packages/protocol/src/validate.ts:48-77`.

---

### 5.2 Attachment and Image Validation

User messages containing files or inline images undergo rigorous pre-flight validation via `@agnes/protocol-validation`. The system enforces strict limits on aggregate payload sizes, MIME type patterns, filename safety, and base64 structural integrity (`[packages/protocol-validation/src/attachments.ts:33-89]()`). Errors are classified using specific runtime error classes like `AttachmentValidationError` and `SafeImageError`, which map directly to UI notification entries (`[packages/web-units/src/composer-errors.ts:23-44]()`).

For detailed rules on image dimensions, byte ceilings, pixel limits, and decoding logic, see [Attachment and Image Validation](#5.2).

---

### 5.3 Session Import/Export and Bridges

Sessions can be serialized, roundtripped, and converted across disparate agent execution formats via protocol bridges. These routines maintain ledger integrity, program counter state (`OpState`), and metadata alignment when importing historical records or translating external payloads into native Agnes Harness session logs.

For specifications on import roundtrips, migration maps, and format converters, see [Session Import/Export and Bridges](#5.3).

---

