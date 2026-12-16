<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [REASONIX.md](REASONIX.md)
- [desktop/frontend-next/src/port/session.ts](desktop/frontend-next/src/port/session.ts)
- [desktop/frontend-next/src/state/idle_prompt.test.ts](desktop/frontend-next/src/state/idle_prompt.test.ts)
- [desktop/frontend-next/src/state/prompts.ts](desktop/frontend-next/src/state/prompts.ts)
- [desktop/frontend-next/src/state/queued.ts](desktop/frontend-next/src/state/queued.ts)
- [desktop/frontend-next/src/state/session.test.ts](desktop/frontend-next/src/state/session.test.ts)
- [desktop/frontend-next/src/state/session.ts](desktop/frontend-next/src/state/session.ts)
- [desktop/frontend-next/src/state/session_types.ts](desktop/frontend-next/src/state/session_types.ts)
- [desktop/frontend-next/src/styles/decorative-tokens.test.ts](desktop/frontend-next/src/styles/decorative-tokens.test.ts)
- [desktop/frontend-next/src/ui/Markdown.plugins.test.tsx](desktop/frontend-next/src/ui/Markdown.plugins.test.tsx)
- [desktop/frontend-next/src/ui/Markdown.tsx](desktop/frontend-next/src/ui/Markdown.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx](desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.tsx](desktop/frontend-next/src/ui/StudioIcon.tsx)
- [desktop/frontend-next/src/ui/Transcript.tsx](desktop/frontend-next/src/ui/Transcript.tsx)
- [desktop/frontend-next/src/ui/autolink.ts](desktop/frontend-next/src/ui/autolink.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.test.ts](desktop/frontend-next/src/ui/cards/DiffView.test.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.tsx](desktop/frontend-next/src/ui/cards/DiffView.tsx)
- [desktop/frontend-next/src/ui/cards/SayCard.tsx](desktop/frontend-next/src/ui/cards/SayCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCard.tsx](desktop/frontend-next/src/ui/cards/ToolCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx](desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx)
- [desktop/frontend-next/src/ui/cards/ToolOutput.tsx](desktop/frontend-next/src/ui/cards/ToolOutput.tsx)
- [desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx](desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx)
- [desktop/frontend-next/src/ui/conversation-images.test.tsx](desktop/frontend-next/src/ui/conversation-images.test.tsx)
- [desktop/frontend-next/src/ui/filelinks.ts](desktop/frontend-next/src/ui/filelinks.ts)
- [desktop/frontend-next/src/ui/image-preview.interaction.test.tsx](desktop/frontend-next/src/ui/image-preview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/paired-running.interaction.test.tsx](desktop/frontend-next/src/ui/paired-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useConversationFiles.tsx](desktop/frontend-next/src/ui/useConversationFiles.tsx)
- [desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md)
- [docs/SESSION_MEMORY_RETRIEVAL.md](docs/SESSION_MEMORY_RETRIEVAL.md)
- [docs/SPEC.md](docs/SPEC.md)
- [internal/assembly/boot/migration_backup_effect_test.go](internal/assembly/boot/migration_backup_effect_test.go)
- [internal/base/netclient/dialer_test.go](internal/base/netclient/dialer_test.go)
- [internal/session/control/git_push_test.go](internal/session/control/git_push_test.go)
- [internal/state/memory/migration_backup.go](internal/state/memory/migration_backup.go)
- [internal/state/memory/migration_backup_test.go](internal/state/memory/migration_backup_test.go)
- [reasonix.example.toml](reasonix.example.toml)
- [tools/covergate/baseline.json](tools/covergate/baseline.json)
- [tools/repolint/baseline.json](tools/repolint/baseline.json)
- [tools/repolint/main.go](tools/repolint/main.go)
- [tools/repolint/size.go](tools/repolint/size.go)
- [tools/repolint/size_test.go](tools/repolint/size_test.go)
- [tools/repolint/source.go](tools/repolint/source.go)
- [tools/repolint/source_test.go](tools/repolint/source_test.go)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the Reasonix engine. It serves as a technical reference for the internal architecture, data flow, configuration systems, frontend ports, and core abstractions of the codebase.

---

## 1. Core Architecture & Session Storage

### DAG Session Log
An append-only event stream used to persist conversation transcripts and state transitions. Unlike flat message files, schema-2 logs maintain lineage headers, allowing session branches, forks, and rewinds without corrupting sibling history.
* **Code Pointers**: `agent.Session` [REASONIX.md:9-10](), session state DAG log [desktop/frontend-next/src/state/session.ts:162-166]()

### Workspace Lease
A concurrency control mechanism that ensures multiple processes or threads do not write to the same project workspace concurrently. It supports modes such as `strict` (default) and `optimistic` (where a writer declaring no path does not hold the whole workspace against other sessions).
* **Code Pointers**: Workspace lease configuration [docs/GUIDE.md:73-73](), workspace lease wire definition [desktop/frontend-next/src/port/wire.ts:31-31]()

### Write Authority
The exclusive privilege of a running controller or agent generation to commit modifications to disk transcripts and workspace files. When a runtime rebuild occurs or a session forks, write authority is revoked from the draining generation to prevent race conditions.
* **Code Pointers**: Concurrency control and parallel writers [docs/GUIDE.md:72-72](), project memory conventions [REASONIX.md:33-38]()

### Cache-Stable Prefix
The static head of conversation contexts, including the system prompt, discovered project memory (`REASONIX.md`), and the core tool index. Keeping this prefix byte-identical across turns maximizes prefix-cache hits on DeepSeek and Anthropic endpoints.
* **Code Pointers**: Project memory standing instructions [REASONIX.md:3-5](), cache-first invariants [REASONIX.md:25-28]()

### Trusted State
The validated object cache and file ID mappings maintained by the state manager (`internal/state`), guaranteeing that cached artifacts reference verified disk states rather than unvalidated memory structures.
* **Code Pointers**: State management package [docs/SPEC.md:51-52](), configuration paths [docs/GUIDE.md:40-42]()

Sources: [REASONIX.md:3-38](), [docs/GUIDE.md:40-73](), [docs/SPEC.md:51-52](), [desktop/frontend-next/src/port/wire.ts:31-31](), [desktop/frontend-next/src/state/session.ts:162-166]()

---

## 2. Natural Language to Code Entity Mapping: Session & Storage

The following diagram bridges natural language storage concepts to their concrete Go and TypeScript data structures and files.

**Diagram: "SessionStorageAndWriteAuthorityMapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Log["DAG_Session_Log"]
        NL_Lease["Workspace_Lease"]
        NL_Auth["Write_Authority"]
    end

    subgraph "Code Entity Space"
        Sess["SessionState \n desktop/frontend-next/src/state/session.ts:37-62"]
        WL["WorkspaceLease Wire DTO \n desktop/frontend-next/src/port/wire.ts:31-31"]
        Ctrl["Controller Runtime Guard \n REASONIX.md:33-38"]
    end

    NL_Log --> Sess
    NL_Lease --> WL
    NL_Auth --> Ctrl
```
Sources: [REASONIX.md:33-38](), [desktop/frontend-next/src/state/session.ts:37-62](), [desktop/frontend-next/src/port/wire.ts:31-31]()

---

## 3. Execution, Evidence & Quality

### Evidence Gating
A mandatory validation mechanism requiring writers and agents to establish concrete acceptance criteria and verify their changes before signing off on steps. The host blocks task completion or state-changing tools if verification evidence or operation prerequisites are missing.
* **Code Pointers**: Tool execution validation [desktop/frontend-next/src/ui/cards/ToolCard.tsx:88-92](), outcome resolution [desktop/frontend-next/src/ui/cards/outcome.ts]()

### Receipts
Detailed per-request token usage, cost valuations, and verification logs emitted during agent turns and displayed in transcript scrollbacks or TUI widgets.
* **Code Pointers**: Turn usage display config [docs/GUIDE.md:64-64](), example configuration [reasonix.example.toml:17-17]()

### Quality Floor
A baseline configuration policy established by agent presets and token modes. It controls strictness settings such as plan mode enforcement, required verification evidence, and compaction triggers.
* **Code Pointers**: Agent options and compaction ratio [docs/GUIDE.md:74-74](), configuration specs [reasonix.example.toml:62-62]()

### Lazy Toolset
An optimization state machine used by the Model Context Protocol (MCP) host and plugin registry. It defers full schema loading and tool enumeration for secondary plugins until an explicit match or cache miss occurs, reducing initial prompt weight.
* **Code Pointers**: MCP and tool startup limits [docs/GUIDE.md:96-97](), config options [reasonix.example.toml:104-106]()

### Output Budget
The strict limit placed on model response length per turn (`max_output_tokens`), used for ordinary coding cost control or heavy reasoning loops without modifying the auto-compaction ratio.
* **Code Pointers**: Output token configuration [docs/GUIDE.md:75-79](), configuration limits [reasonix.example.toml:98-102]()

Sources: [docs/GUIDE.md:64-79](), [reasonix.example.toml:17-106](), [desktop/frontend-next/src/ui/cards/ToolCard.tsx:88-92]()

---

## 4. Natural Language to Code Entity Mapping: Execution & Evidence

The following diagram maps execution controls and evidence verification rules to their concrete implementation classes and test suites.

**Diagram: "EvidenceGatingAndTurnOrchestrationMapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Gate["Evidence_Gating"]
        NL_Turn["Agent_Turn_And_Seal"]
        NL_Effect["Effect_Test_Spec"]
    end

    subgraph "Code Entity Space"
        Seal["sealTurn \n desktop/frontend-next/src/state/session.ts:84-114"]
        Test["sealTurn Test Suite \n desktop/frontend-next/src/state/session.test.ts:48-94"]
        Effect["effect_test.go Pattern \n REASONIX.md:29-32"]
    end

    NL_Gate --> Seal
    NL_Turn --> Test
    NL_Effect --> Effect
```
Sources: [REASONIX.md:29-32](), [desktop/frontend-next/src/state/session.ts:84-114](), [desktop/frontend-next/src/state/session.test.ts:48-94]()

---

## 5. Tools, Plugins & Extensions

### Extension Sidecar
An out-of-process auxiliary binary managed by the extension runtime. Sidecars communicate with Reasonix via JSON-RPC / `rpcwire` protocols, providing isolated hooks, UI enhancements, and custom proxy logic.
* **Code Pointers**: Extension runtime sidecar tests [internal/assembly/boot/extension_sidecar_test.go:28-28](), plugin timeout configuration [docs/GUIDE.md:151-153]()

### Permission Gate
A security policy engine that evaluates tool execution requests against configured rules (`allow`, `ask`, `deny`). Determines whether a tool runs automatically or prompts the user via decision surfaces.
* **Code Pointers**: Permissions configuration block [docs/GUIDE.md:123-127](), permission modes in example config [reasonix.example.toml:132-136]()

### WireEvent
The foundational protocol DTO transmitted from the kernel to frontends (TUI, Serve SSE, Electron Desktop) representing updates like text deltas, tool dispatches, execution receipts, and compaction notices.
* **Code Pointers**: WireEvent kind definitions [desktop/frontend-next/src/port/wire.ts:4-43](), session reducer event mapping [desktop/frontend-next/src/state/session.ts:162-166]()

Sources: [docs/GUIDE.md:123-153](), [reasonix.example.toml:132-136](), [internal/assembly/boot/extension_sidecar_test.go:28-28](), [desktop/frontend-next/src/port/wire.ts:4-43](), [desktop/frontend-next/src/state/session.ts:162-166]()

---

## 6. Frontend, Ports & Drivers

### AgentPort
The desktop client interface representing the IPC and method surface for driving a specific agent session, handling transcript queries, approvals, answers, rewinds, and workspace attachments.
* **Code Pointers**: AgentPort method parameters [desktop/frontend-next/src/ui/Transcript.tsx:5-5](), session transcript bindings [desktop/frontend-next/src/ui/Transcript.tsx:88]()

### HubPort
The high-level server interface managing multiple workspaces, session trees, sweep routines, device pairing, and global settings across the desktop application shell.
* **Code Pointers**: Desktop architecture specification [docs/GUIDE.md:133-146](), desktop application structure [reasonix.example.toml:23-28]()

### Sub-agent Isolation
A hierarchical delegation boundary where child agents operate within sandboxed task parameters and token constraints, reporting outcomes back to the parent runner through event scoping.
* **Code Pointers**: Subagent concurrency and depth limits [docs/GUIDE.md:70-71](), configuration attributes [reasonix.example.toml:71-72]()

Sources: [docs/GUIDE.md:70-146](), [reasonix.example.toml:23-72](), [desktop/frontend-next/src/ui/Transcript.tsx:5-88]()

---

## 7. Validation, Testing & Configuration

### Effect Test
An executable specification pattern ensuring performance and architectural features are validated at their real boundaries (provider request, frontend sink, or trajectory) through real boot assembly rather than mocked components.
* **Code Pointers**: Effect test engineering rule [REASONIX.md:29-32](), perseveration effect test [internal/assembly/boot/migration_backup_effect_test.go]()

### Repolint Baseline
A quality and compliance gating mechanism that enforces codebase invariants, layout rules, complexity caps, size limits, and comment styles across source files and documentation.
* **Code Pointers**: Repolint limits configuration [tools/repolint/baseline.json:2-32](), target rule validation [tools/repolint/baseline.json:33-268]()

### Studio Manifest
The distribution and release specification used by the Electron desktop shell, packaging assets, update transport hubs, and code-signing pipelines for multi-platform delivery.
* **Code Pointers**: Build and distribution configuration [reasonix.example.toml:23-28](), desktop release workflows in CI templates [docs/GUIDE.md:133-146]()

Sources: [REASONIX.md:29-32](), [docs/GUIDE.md:133-146](), [reasonix.example.toml:23-28](), [tools/repolint/baseline.json:2-268](), [internal/assembly/boot/migration_backup_effect_test.go]()