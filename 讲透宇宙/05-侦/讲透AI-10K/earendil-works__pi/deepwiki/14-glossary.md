<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/agent/CHANGELOG.md](packages/agent/CHANGELOG.md)
- [packages/agent/package.json](packages/agent/package.json)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/models.generated.ts](packages/ai/src/models.generated.ts)
- [packages/chord/CHANGELOG.md](packages/chord/CHANGELOG.md)
- [packages/chord/docs/decisions.md](packages/chord/docs/decisions.md)
- [packages/chord/docs/design.md](packages/chord/docs/design.md)
- [packages/chord/docs/plugin-authoring.md](packages/chord/docs/plugin-authoring.md)
- [packages/chord/docs/slices.md](packages/chord/docs/slices.md)
- [packages/chord/src/host/README.md](packages/chord/src/host/README.md)
- [packages/chord/src/host/attempt.ts](packages/chord/src/host/attempt.ts)
- [packages/chord/src/host/host.ts](packages/chord/src/host/host.ts)
- [packages/chord/src/host/route.ts](packages/chord/src/host/route.ts)
- [packages/chord/src/host/staging.ts](packages/chord/src/host/staging.ts)
- [packages/chord/src/link/README.md](packages/chord/src/link/README.md)
- [packages/chord/src/link/channel.ts](packages/chord/src/link/channel.ts)
- [packages/chord/src/remote/host-link.ts](packages/chord/src/remote/host-link.ts)
- [packages/chord/src/state/framed.ts](packages/chord/src/state/framed.ts)
- [packages/chord/src/telemetry.ts](packages/chord/src/telemetry.ts)
- [packages/chord/test/host/list.test.ts](packages/chord/test/host/list.test.ts)
- [packages/chord/test/host/route.test.ts](packages/chord/test/host/route.test.ts)
- [packages/chord/test/link/channel.test.ts](packages/chord/test/link/channel.test.ts)
- [packages/chord/test/state/framed.test.ts](packages/chord/test/state/framed.test.ts)
- [packages/chord/test/support.ts](packages/chord/test/support.ts)
- [packages/coding-agent/CHANGELOG.md](packages/coding-agent/CHANGELOG.md)
- [packages/coding-agent/package.json](packages/coding-agent/package.json)
- [packages/durable/CHANGELOG.md](packages/durable/CHANGELOG.md)
- [packages/durable/README.md](packages/durable/README.md)
- [packages/durable/docs/spec.md](packages/durable/docs/spec.md)
- [packages/durable/src/harness/agent.ts](packages/durable/src/harness/agent.ts)
- [packages/durable/src/harness/compaction.ts](packages/durable/src/harness/compaction.ts)
- [packages/durable/src/harness/generation.ts](packages/durable/src/harness/generation.ts)
- [packages/durable/src/harness/harness.ts](packages/durable/src/harness/harness.ts)
- [packages/durable/src/harness/inbox.ts](packages/durable/src/harness/inbox.ts)
- [packages/durable/src/harness/live.ts](packages/durable/src/harness/live.ts)
- [packages/durable/src/harness/scheduler.ts](packages/durable/src/harness/scheduler.ts)
- [packages/durable/src/harness/tool.ts](packages/durable/src/harness/tool.ts)
- [packages/durable/src/harness/types.ts](packages/durable/src/harness/types.ts)
- [packages/durable/src/index.ts](packages/durable/src/index.ts)
- [packages/durable/src/types.ts](packages/durable/src/types.ts)
- [packages/durable/test/harness-compaction.test.ts](packages/durable/test/harness-compaction.test.ts)
- [packages/durable/test/harness-generation-recovery.test.ts](packages/durable/test/harness-generation-recovery.test.ts)
- [packages/durable/test/harness-generation.test.ts](packages/durable/test/harness-generation.test.ts)
- [packages/durable/test/harness-input-entries.test.ts](packages/durable/test/harness-input-entries.test.ts)
- [packages/durable/test/harness-live-deltas.test.ts](packages/durable/test/harness-live-deltas.test.ts)
- [packages/durable/test/harness-view-run.test.ts](packages/durable/test/harness-view-run.test.ts)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/package.json](packages/tui/package.json)

</details>



This page defines codebase-specific terms and domain concepts used across the `pi` monorepo. It connects the vocabulary engineers encounter in Chord, Durable, the coding agent, and `p2` to the corresponding code and documentation.

Sources: [packages/chord/docs/design.md:48-58]() [packages/durable/docs/spec.md:3-50]() [packages/coding-agent/package.json:1-13]()

---

## Chord and Architecture Domain Concepts

### Host

A logical participant in a Chord distributed runtime, such as a process, web tab, or Durable Object. A host has a logical identity and an incarnation; Chord hosts route object activations and serve contracts. [packages/chord/docs/design.md:48-51]()

Sources: [packages/chord/docs/design.md:48-51]()

### Facet

A facet declares a plugin’s contributions for a particular host kind. Facets compose capabilities such as server, worker, web, and TUI behavior into host implementations. [packages/chord/docs/design.md:52-53]()

Sources: [packages/chord/docs/design.md:52-53]()

### Contract

A contract describes a typed object boundary: its name, parameters, host address, members, and version. Contracts define the state, methods, and events available across local and remote object boundaries. [packages/chord/docs/design.md:54-55]()

Sources: [packages/chord/docs/design.md:54-55]()

### Principal

The authenticated or cryptographic identity associated with an operation or method call. Chord uses principals at link and access boundaries; application code supplies the semantics of principal identity and authorization. [packages/chord/docs/design.md:56-56]()

Sources: [packages/chord/docs/design.md:56-56]()

### Ref

A reference returned by a Chord `get` operation. A ref keeps its target object alive; awaiting it provides a live, hydrated reference. Refs also follow object lifecycle changes across connections. [packages/chord/docs/design.md:57-57]()

Sources: [packages/chord/docs/design.md:57-57]()

### Document

A named JSON value associated with an object and read or changed within transactional boundaries. In Durable, documents are among the data owned by a session and committed through storage. [packages/chord/docs/design.md:58-58] [packages/durable/docs/spec.md:49-50]()

Sources: [packages/chord/docs/design.md:58-58] [packages/durable/docs/spec.md:49-50]()

### Outbox

The Chord synchronization subsystem’s local buffer for outgoing commits awaiting synchronization with remote peers. The Chord changelog identifies the outbox as part of synchronization work. [packages/chord/CHANGELOG.md:15-15]()

Sources: [packages/chord/CHANGELOG.md:15-15]()

---

## Durable and Agent Session Concepts

### Session

In Durable, a session is an atomic mutation scope that owns a mutation line, conversations, entries, tasks, submissions, and documents. Its commits group related changes for storage. In the coding agent, `AgentSession` is the API-facing session abstraction used by the coding-agent package. [packages/durable/docs/spec.md:44-45] [packages/coding-agent/src/core/agent-session.ts:1-14]()

Sources: [packages/durable/docs/spec.md:44-45] [packages/coding-agent/src/core/agent-session.ts:1-14]()

### Conversation

A transcript scope within a Durable session. Conversations maintain ordered history and can fork other conversations, allowing independent branches of a session’s history. [packages/durable/docs/spec.md:46-46]()

Sources: [packages/durable/docs/spec.md:46-46]()

### Entry

An immutable transcript record, such as a user message, assistant reply, tool execution, or state annotation. Entries are appended to session history and form the durable record used to reconstruct conversation state. [packages/durable/docs/spec.md:47-47]()

Sources: [packages/durable/docs/spec.md:47-47]()

### Task

A durable state machine associated with a conversation, used for asynchronous or multi-phase execution. Durable tasks support scheduling, recovery, and lifecycle management. [packages/durable/docs/spec.md:48-48]()

Sources: [packages/durable/docs/spec.md:48-48]()

### Harness

The durable execution and orchestration layer provided by `@earendil-works/pi-durable`. It coordinates tasks, scheduling, commits, and recovery. The package boundary matters: `@earendil-works/pi-agent-core` now contains the agent, agent loop, proxy stream, and related types, while durable sessions and runtime belong in `@earendil-works/pi-durable`. [packages/durable/docs/spec.md:3-3] [packages/agent/CHANGELOG.md:57-60]()

Sources: [packages/durable/docs/spec.md:3-3] [packages/agent/CHANGELOG.md:57-60]()

### Steering

A user input mode that guides an active assistant run rather than waiting as a normal next-turn submission. Durable describes steering as a `whenBusy: "steering"` submission mode. [packages/durable/src/harness/types.ts:83-83]()

Sources: [packages/durable/src/harness/types.ts:83-83]()

### Compaction

A process that summarizes or prunes earlier conversation context to manage the amount of history carried forward. In the coding agent, compaction is exposed through `AgentSession.compact()`; Durable also has compaction support and tests. [packages/coding-agent/src/core/agent-session.ts:157-168] [packages/durable/CHANGELOG.md:8-8]()

Sources: [packages/coding-agent/src/core/agent-session.ts:157-168] [packages/durable/CHANGELOG.md:8-8]()

---

## Platform and Application Concepts

### Sandbox

An isolated execution environment used to restrict what executed code can access. The `p2` notes describe sandboxing in the context of worker isolation and code execution. [apps/p2/docs/p2-notes.md:14-19]()

Sources: [apps/p2/docs/p2-notes.md:14-19]()

### Launcher

The bootstrap or supervisor component that starts an isolated worker and establishes its transport. In the `p2` notes, the launcher is associated with permission setup and frame forwarding between a client transport and an isolated worker. [apps/p2/docs/p2-notes.md:15-15]()

Sources: [apps/p2/docs/p2-notes.md:15-15]()

### Radius

A remote gateway integration referenced by `p2`, including gateway connectivity and device-code authentication. [apps/p2/docs/p2-notes.md:35-36]()

Sources: [apps/p2/docs/p2-notes.md:35-36]()

### Artifact

Renderable output or a structured file produced during tool execution or assistant interaction and displayed in application surfaces. The `p2` notes point to an artifacts plugin store and specialized UI viewers. [apps/p2/docs/p2-notes.md:58-58]()

Sources: [apps/p2/docs/p2-notes.md:58-58]()

### Skill

A resource described by a `SKILL.md` file that supplies on-demand instructions. Skills are discovered and loaded as resources by the coding agent. [packages/coding-agent/src/core/resource-loader.ts:1-10]()

Sources: [packages/coding-agent/src/core/resource-loader.ts:1-10]()

### Codemode

A sandboxed execution mode in which model-written JavaScript can call tools. Durable’s changelog describes code-mode tool namespaces as supplied by extensions; the coding-agent package depends on `@earendil-works/pi-codemode`. [packages/durable/CHANGELOG.md:12-12] [packages/coding-agent/package.json:43-48]()

Sources: [packages/durable/CHANGELOG.md:12-12] [packages/coding-agent/package.json:43-48]()

### Slice

A numbered unit of design and development work in the Chord documentation. Chord’s changelog uses “slice” to identify staged feature work, including named queries and admission. For p3, slice briefs are part of the documented development workflow. [packages/chord/CHANGELOG.md:14-14] [packages/chord/CHANGELOG.md:21-22] [packages/chord/docs/slices.md]()

Sources: [packages/chord/CHANGELOG.md:14-14] [packages/chord/CHANGELOG.md:21-22] [packages/chord/docs/slices.md]()

---

## Architecture Diagrams

### Diagram: Natural Language Concepts Mapped to Code Entities

The left side describes the concepts engineers discuss; the right side names the corresponding Chord and Durable entities. [packages/chord/docs/design.md:48-58] [packages/durable/docs/spec.md:44-50]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      NLHost["Host participant"]
      NLFacet["Host capability contribution"]
      NLContract["Typed object boundary"]
      NLPrincipal["Caller identity"]
      NLRef["Live object reference"]
      NLDocument["Named persistent value"]
      NLHost --> NLFacet
      NLFacet --> NLContract
      NLPrincipal --> NLContract
      NLContract --> NLRef
      NLRef --> NLDocument
    end

    subgraph "CodeEntitySpace"
      CodeHost["Chord host"]
      CodeFacet["Facet"]
      CodeContract["Contract"]
      CodePrincipal["Principal"]
      CodeRef["get() ref"]
      CodeDocument["Document"]
      CodeHost --> CodeFacet
      CodeFacet --> CodeContract
      CodePrincipal --> CodeContract
      CodeContract --> CodeRef
      CodeRef --> CodeDocument
    end

    NLHost -.-> CodeHost
    NLFacet -.-> CodeFacet
    NLContract -.-> CodeContract
    NLPrincipal -.-> CodePrincipal
    NLRef -.-> CodeRef
    NLDocument -.-> CodeDocument
```

Sources: [packages/chord/docs/design.md:48-58]()

### Diagram: Durable Session Concepts Mapped to Code Entities

This maps transcript and execution vocabulary to Durable types and coding-agent session APIs. [packages/durable/docs/spec.md:44-50] [packages/coding-agent/src/core/agent-session.ts:1-14] [packages/coding-agent/src/core/agent-session.ts:157-168]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
      NLSession["Session"]
      NLConversation["Conversation history"]
      NLEntry["Transcript record"]
      NLTask["Durable work"]
      NLCompact["Context compaction"]
      NLSession --> NLConversation
      NLConversation --> NLEntry
      NLConversation --> NLTask
      NLConversation --> NLCompact
    end

    subgraph "CodeEntitySpace"
      CodeSession["AgentSession"]
      CodeDurableSession["Durable session"]
      CodeConversation["Conversation"]
      CodeEntry["Entry"]
      CodeTask["Task"]
      CodeCompact["AgentSession.compact()"]
      CodeSession --> CodeDurableSession
      CodeDurableSession --> CodeConversation
      CodeConversation --> CodeEntry
      CodeConversation --> CodeTask
      CodeSession --> CodeCompact
    end

    NLSession -.-> CodeSession
    NLConversation -.-> CodeConversation
    NLEntry -.-> CodeEntry
    NLTask -.-> CodeTask
    NLCompact -.-> CodeCompact
```

Sources: [packages/durable/docs/spec.md:44-50] [packages/coding-agent/src/core/agent-session.ts:1-14] [packages/coding-agent/src/core/agent-session.ts:157-168]()

---

## Terminology Summary Table

| Term | Category | Primary Code Location |
|---|---|---|
| **Host** | Chord | [packages/chord/docs/design.md:48-51]() |
| **Facet** | Chord | [packages/chord/docs/design.md:52-53]() |
| **Contract** | Chord | [packages/chord/docs/design.md:54-55]() |
| **Principal** | Chord | [packages/chord/docs/design.md:56-56]() |
| **Ref** | Chord / Durable | [packages/chord/docs/design.md:57-57]() |
| **Document** | Chord / Durable | [packages/durable/docs/spec.md:49-50]() |
| **Session** | Durable / Agent | [packages/durable/docs/spec.md:44-45]() |
| **Conversation** | Durable | [packages/durable/docs/spec.md:46-46]() |
| **Entry** | Durable | [packages/durable/docs/spec.md:47-47]() |
| **Task** | Durable | [packages/durable/docs/spec.md:48-48]() |
| **Harness** | Durable | [packages/durable/docs/spec.md:3-3]() |
| **Outbox** | Chord | [packages/chord/CHANGELOG.md:15-15]() |
| **Sandbox** | Platform (`p2`) | [apps/p2/docs/p2-notes.md:14-19]() |
| **Launcher** | Platform (`p2`) | [apps/p2/docs/p2-notes.md:15-15]() |
| **Radius** | Platform (`p2`) | [apps/p2/docs/p2-notes.md:35-36]() |
| **Artifact** | Platform (`p2`) | [apps/p2/docs/p2-notes.md:58-58]() |
| **Skill** | Resources | [packages/coding-agent/src/core/resource-loader.ts:1-10]() |
| **Codemode** | Extension / Sandbox | [packages/durable/CHANGELOG.md:12-12]() |
| **Steering** | Agent Core | [packages/durable/src/harness/types.ts:83-83]() |
| **Compaction** | Agent Session | [packages/coding-agent/src/core/agent-session.ts:157-168]() |
| **Slice** | Chord / p3 workflow | [packages/chord/docs/slices.md]() |

Sources: [packages/chord/docs/design.md:48-58]() [packages/durable/docs/spec.md:3-50]() [packages/chord/docs/slices.md]() [packages/coding-agent/src/core/agent-session.ts:1-14]()