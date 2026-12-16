<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/assets/readme/ale-leaderboard.png](docs/assets/readme/ale-leaderboard.png)
- [docs/assets/readme/trailer.webp](docs/assets/readme/trailer.webp)
- [docs/assets/readme/trailer.zh-CN.webp](docs/assets/readme/trailer.zh-CN.webp)
- [docs/maintainers/maintenance.md](docs/maintainers/maintenance.md)
- [docs/maintainers/maintenance.zh-CN.md](docs/maintainers/maintenance.zh-CN.md)
- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)
- [packages/web-client/src/outlet.tsx](packages/web-client/src/outlet.tsx)
- [packages/web-units/src/conversation.ts](packages/web-units/src/conversation.ts)
- [packages/web-units/src/locales/conversation.ts](packages/web-units/src/locales/conversation.ts)
- [packages/web-units/src/locales/index.ts](packages/web-units/src/locales/index.ts)
- [packages/web-units/src/locales/settings-shell.ts](packages/web-units/src/locales/settings-shell.ts)
- [packages/web-units/src/locales/sidebar.ts](packages/web-units/src/locales/sidebar.ts)
- [packages/web-units/src/locales/tool.ts](packages/web-units/src/locales/tool.ts)
- [packages/web-units/src/settings.ts](packages/web-units/src/settings.ts)
- [packages/web/public/style.css](packages/web/public/style.css)
- [packages/web/src/app.ts](packages/web/src/app.ts)
- [packages/web/src/model-picker.ts](packages/web/src/model-picker.ts)
- [packages/web/src/presentation.ts](packages/web/src/presentation.ts)
- [packages/web/src/region-slots.ts](packages/web/src/region-slots.ts)
- [packages/web/test/app.test.ts](packages/web/test/app.test.ts)
- [packages/web/test/empty-state-layout.test.ts](packages/web/test/empty-state-layout.test.ts)
- [packages/web/test/trace-panel-layout.test.ts](packages/web/test/trace-panel-layout.test.ts)
- [tools/guards/ratchet.json](tools/guards/ratchet.json)
- [tools/guards/src/ratchet.test.ts](tools/guards/src/ratchet.test.ts)

</details>



This page provides technical definitions, architectural roles, and exact code pointers for AGH-specific terminology across the Agnes Harness codebase.

## Purpose and Scope

This glossary serves as a definitive reference for developers working with `@agnes/core`, `@agnes/host`, `@agnes/daemon`, `@agnes/protocol`, and client packages. Each term includes its high-level conceptual definition, its runtime or data-flow role, and file paths mapping natural language concepts to concrete code entities.

---

## Core System Concepts

### AGH (Agnes Harness)
The umbrella identifier for the pluggable agent harness and runtime framework. AGH unifies the LLM inference loop, tool execution sandboxes, persistent event-sourced sessions, and pluggable UI workbenches.
- **Code Pointers**: Monorepo root layout, package manifests across `packages/` [README.md:1-35]().

### Brain, Cerebellum, Memory, and Body Model
The four-part metaphorical and architectural model dividing system responsibilities:
- **Brain (LLM)**: Inference provider integration and text/reasoning models.
- **Cerebellum (Jev)**: Structured decision routing and score coordination [README.md:80-86]().
- **Memory (Harness)**: Append-only ledger storage, session recovery, and Skills registry [README.md:80-86]().
- **Body (MHS)**: Physical device telemetry and hardware control channels [README.md:80-86]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["Brain_LLM"]
    B["Cerebellum_Jev"]
    C["Memory_Harness"]
    D["Body_MHS"]
  end
  subgraph "CodeEntitySpace"
    E["packages/ai/src"]
    F["packages/core/src/step/inference.ts"]
    G["packages/core/src/log/session-log.ts"]
    H["packages/channels/src"]
  end
  A --> E
  A --> F
  B --> F
  C --> G
  D --> H
```
*Sources: README.md:74-98, packages/core/src/step/session.ts:1-132*

---

## Architecture and Execution Terms

### Ledger
An append-only event-sourced log backing every agent session. All state mutations, tool invocations, user inputs, and model outputs are recorded as discrete ledger events (`LedgerEvent`) to guarantee deterministic replay, recovery, and inspection.
- **Implementation**: `SessionLogImpl` in `packages/core/src/log/session-log.ts` and storage adapters in `packages/host/src/adapters/storage-sqlite/` [tools/guards/ratchet.json:72-72]().
- **Code Pointers**: `packages/core/src/log/session-log.ts`, `packages/sdk/src/` [packages/core/src/step/session.ts:1-132]().

### Seam
An effect interception boundary and modular extension point (`SeamRuntime`) that allows core execution steps to delegate side effects, approvals, and tool scheduling to wrapped host environments.
- **Implementation**: Defined in `packages/core/src/effects/seams.ts` and wrapped via `packages/core/src/effects/wrap.ts`.
- **Code Pointers**: `packages/core/src/effects/seams.ts`, `packages/core/src/effects/wrap.ts` [packages/core/src/step/session.ts:35-48]().

### Ratchet
A structural code-size and line-count enforcement mechanism (`tools/guards/ratchet.json`) that prevents unintended code bloat or unauthorized module growth across monorepo packages during CI builds.
- **Implementation**: Verified via `tools/guards/ratchet.test.ts`.
- **Code Pointers**: `tools/guards/ratchet.json`, `tools/guards/ratchet.test.ts` [tools/guards/ratchet.json:1-132]().

### DSH (Dynamic Slot Hierarchy)
The modular UI extension and component-mounting framework used by the web workbench to dynamically inject slots, sidebars, panes, and tool views without hardcoding component trees.
- **Implementation**: Managed by `SlotRegistry` and `SlotOutlet` in `@agnes/web-client` and `@agnes/web-slots`.
- **Code Pointers**: `packages/web-slots/src`, `packages/web/src/region-slots.ts` [packages/web/src/region-slots.ts:1-24]().

```mermaid
graph TD
  subgraph "UIConceptSpace"
    S["DynamicSlotHierarchy_DSH"]
    T["Taint_Policy"]
    R["LineCountRatchet"]
  end
  subgraph "CodeEntitySpace"
    U["packages/web-slots/src"]
    V["packages/registry/tool-policy.ts"]
    W["tools/guards/ratchet.json"]
  end
  S --> U
  T --> V
  R --> W
```
*Sources: tools/guards/ratchet.json:1-133, packages/web/src/region-slots.ts:1-24, packages/registry/tool-policy.ts:1-90*

---

## Governance and Security Terms

### Taint
The security tracking state associated with tool calls, attachments, and data sources. Taint verification ensures that untrusted outputs (e.g., external file reads or unverified MCP resources) cannot bypass execution policies or prompt injections.
- **Implementation**: Verified through policy hash checkers (`hasAuthenticToolPolicyHash`, `hasTrustedToolCallProvenance`).
- **Code Pointers**: `packages/registry/tool-policy.ts`, `packages/core/src/step/session.ts` [packages/core/src/step/session.ts:85-90]().

### Writer Lease / Worker Lease
An exclusive concurrency lock or runtime reservation token ensuring that only one active writer or worker process can mutate a given session ledger or execute subagent tool batches at any single point in time.
- **Implementation**: Managed via execution permits (`ExecutePermitRegistry`) and scheduler leases.
- **Code Pointers**: `packages/core/src/effects/execute-permits.ts`, `packages/core/src/effects/scheduler.ts` [packages/core/src/step/session.ts:35-40]().

### Preset
A declarative configuration profile bundling model parameters, prompt behaviors, and default system settings into a reusable template.
- **Implementation**: Parsed and applied via preset view handlers.
- **Code Pointers**: `packages/core/src/step/preset.ts`, configuration schemas in `packages/protocol/src/` [packages/core/src/step/session.ts:124-126]().

---

## Hardware and Interop Terms

### MHS / MOS (Model Hardware Standard / Model Observation Standard)
Open device communication and telemetry protocols enabling AGH agents to interact with physical hardware, IoT controllers, and spatial sensors through standardized WebSocket channels (`AgnesHub`).
- **Implementation**: Channel runtimes, reference stores, and device SDK bindings.
- **Code Pointers**: `packages/channels/src`, `packages/runtime-python/src` [README.md:80-86]().