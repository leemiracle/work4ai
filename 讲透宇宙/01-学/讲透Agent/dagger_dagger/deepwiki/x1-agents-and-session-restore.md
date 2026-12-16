<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Agents and Session Restore · fetched 2026-11-13 -->

# Agents and Session Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Experimental-20260930-193000.yaml](.changes/unreleased/Experimental-20260930-193000.yaml)
- [core/agent.go](core/agent.go)
- [core/agent_client_scope_test.go](core/agent_client_scope_test.go)
- [core/agent_control.go](core/agent_control.go)
- [core/agent_control_test.go](core/agent_control_test.go)
- [core/agent_messaging_test.go](core/agent_messaging_test.go)
- [core/agent_rewind_ctx_test.go](core/agent_rewind_ctx_test.go)
- [core/integration/agent_notify_test.go](core/integration/agent_notify_test.go)
- [core/integration/agent_restore_test.go](core/integration/agent_restore_test.go)
- [core/integration/agent_runtime_test.go](core/integration/agent_runtime_test.go)
- [core/integration/llm_media_test.go](core/integration/llm_media_test.go)
- [core/integration/telemetry_test.go](core/integration/telemetry_test.go)
- [core/integration/tracesink_restore_test.go](core/integration/tracesink_restore_test.go)
- [core/integration/tracesink_test.go](core/integration/tracesink_test.go)
- [core/llm_media_telemetry_test.go](core/llm_media_telemetry_test.go)
- [core/llm_media_test.go](core/llm_media_test.go)
- [core/llm_openai_media_test.go](core/llm_openai_media_test.go)
- [core/llm_provider_media_test.go](core/llm_provider_media_test.go)
- [core/llm_recording.go](core/llm_recording.go)
- [core/llm_recording_test.go](core/llm_recording_test.go)
- [core/object_state.go](core/object_state.go)
- [core/object_state_test.go](core/object_state_test.go)
- [core/persisted_families.go](core/persisted_families.go)
- [core/schema/agent.go](core/schema/agent.go)
- [dagql/dagui/agent_control.go](dagql/dagui/agent_control.go)
- [dagql/dagui/agent_control_test.go](dagql/dagui/agent_control_test.go)
- [dagql/dagui/agents.go](dagql/dagui/agents.go)
- [dagql/dagui/agents_test.go](dagql/dagui/agents_test.go)
- [dagql/dagui/media.go](dagql/dagui/media.go)
- [dagql/dagui/media_test.go](dagql/dagui/media_test.go)
- [dagql/idtui/frontend_media_test.go](dagql/idtui/frontend_media_test.go)
- [dagql/idtui/frontend_streaming_logs.go](dagql/idtui/frontend_streaming_logs.go)
- [dagql/idtui/frontend_test_summary_logs.go](dagql/idtui/frontend_test_summary_logs.go)
- [engine/agentcontrol/control.go](engine/agentcontrol/control.go)
- [engine/agentcontrol/control_test.go](engine/agentcontrol/control_test.go)
- [engine/agentcontrol/otlp.go](engine/agentcontrol/otlp.go)
- [hack/designs/agent-messaging.md](hack/designs/agent-messaging.md)
- [hack/designs/async-agents.md](hack/designs/async-agents.md)
- [hack/designs/resume-from-trace.md](hack/designs/resume-from-trace.md)
- [hack/designs/trace-native-agent-resume.md](hack/designs/trace-native-agent-resume.md)
- [hack/designs/workspace-agents.md](hack/designs/workspace-agents.md)
- [internal/cmd/dagger/agent.go](internal/cmd/dagger/agent.go)
- [internal/cmd/dagger/agent_test.go](internal/cmd/dagger/agent_test.go)
- [internal/cmd/dagger/debug.go](internal/cmd/dagger/debug.go)
- [internal/cmd/dagger/functions.go](internal/cmd/dagger/functions.go)
- [internal/cmd/dagger/llm.go](internal/cmd/dagger/llm.go)
- [internal/cmd/dagger/llm_changes.go](internal/cmd/dagger/llm_changes.go)
- [internal/cmd/dagger/llm_changes_test.go](internal/cmd/dagger/llm_changes_test.go)
- [internal/cmd/dagger/restore.go](internal/cmd/dagger/restore.go)
- [internal/cmd/dagger/restore_archive.go](internal/cmd/dagger/restore_archive.go)
- [internal/cmd/dagger/restore_archive_test.go](internal/cmd/dagger/restore_archive_test.go)
- [internal/cmd/dagger/restore_cloud.go](internal/cmd/dagger/restore_cloud.go)
- [internal/cmd/dagger/restore_cloud_test.go](internal/cmd/dagger/restore_cloud_test.go)
- [internal/cmd/dagger/restore_test.go](internal/cmd/dagger/restore_test.go)
- [internal/cmd/dagger/session_agent.go](internal/cmd/dagger/session_agent.go)
- [internal/cmd/dagger/session_agent_test.go](internal/cmd/dagger/session_agent_test.go)
- [internal/cmd/dagger/shell.go](internal/cmd/dagger/shell.go)
- [internal/cmd/dagger/shell_commands.go](internal/cmd/dagger/shell_commands.go)
- [internal/cmd/dagger/shell_slash_test.go](internal/cmd/dagger/shell_slash_test.go)
- [internal/cmd/dagger/shell_state.go](internal/cmd/dagger/shell_state.go)
- [internal/cmd/dagger/shell_test.go](internal/cmd/dagger/shell_test.go)

</details>



This page documents Dagger's native asynchronous agent system, agent control and messaging protocols, trace-native session resume capabilities, and restoration infrastructure from engine archives and Dagger Cloud.

---

## 1. The Agent Object and Asynchronous Execution Architecture

An `Agent` is a conversation loop packaged as an addressable, long-lived entity within a Dagger session [core/agent.go:26-27](). Unlike transient function evaluations, an `Agent` is a spawned runtime instance mapped by a unique runtime handle rather than content-hashed value identity [core/agent.go:29-35](). 

The `Agent` core entity holds a reference to its initial conversation seed (`Seed`), a unique identity handle (`Handle`), and a descriptive display name (`Name`) [core/agent.go:36-63]().

```go
type Agent struct {
	Seed   dagql.ObjectResult[*LLM]
	Handle string
	Name   string
}
```

The computed lifecycle state of an agent runtime entry (`AgentState`) is a projection of runtime facts rather than stored state [core/agent.go:149-151](). The defined states include:
- `IDLE`: Mailbox empty, turn complete; blocked in receive [core/agent.go:157-158]().
- `RUNNING`: A model request or tool evaluation is in flight [core/agent.go:159-160]().
- `WAITING_INPUT`: Blocked on input from the user [core/agent.go:161-162]().
- `PAUSED`: Mailbox accepting but not draining, until resume [core/agent.go:163-164]().
- `STOPPED`: Runtime released; snapshot remains readable [core/agent.go:165-166]().
- `FAILED`: The loop failed; snapshot holds the completed prefix. Resume retries [core/agent.go:167-168]().

```mermaid
graph TD
    subgraph "Natural Language & Control Space"
        AgentSpawn["Spawn Agent Instance"]
        AgentLoop["Agent Evaluation Loop"]
    end
    subgraph "Code Entity Space"
        AgentStruct["core.Agent [core/agent.go:36]"]
        AgentRuntimesTable["core.AgentRuntimes [core/agent.go:118]"]
        StateEnum["core.AgentState [core/agent.go:152]"]
    end
    AgentSpawn --> AgentStruct
    AgentStruct --> AgentRuntimesTable
    AgentLoop --> StateEnum
```

Sources: `core/agent.go:26-190]()`

---

## 2. Agent Messaging and Control Loop

Interactions with running agents are mediated through the `agentRuntime` interface [internal/cmd/dagger/session_agent.go:38-58](). This interface decouples high-level policy (such as message routing and session focus) from raw GraphQL engine calls.

```go
type agentRuntime interface {
	SendMessage(ctx context.Context, msg string) (agentMessage, error)
	Resume(ctx context.Context) error
	Interrupt(ctx context.Context) error
	State(ctx context.Context) (core.AgentState, error)
	SnapshotID(ctx context.Context) (core.ID, error)
	Stop(ctx context.Context) error
	Reseed(ctx context.Context, llm *core.LLM) error
}
```

The concrete implementation `liveAgent` bridges these operations directly to the underlying Dagger client and `core.Agent` methods [internal/cmd/dagger/session_agent.go:68-135](). For example, `SendMessage` invokes `Agent.Send` on the underlying GraphQL object, returning an `agentMessage` handle pinned to the replayable call chain `…agent(handle:…)!message(ref:…)`.

```mermaid
graph TD
    subgraph "Control Seam"
        Interface["agentRuntime [internal/cmd/dagger/session_agent.go:38]"]
    end
    subgraph "Execution Seam"
        LiveAgent["liveAgent [internal/cmd/dagger/session_agent.go:68]"]
        CoreAgent["core.Agent [core/agent.go:36]"]
    end
    Interface -->|Implemented by| LiveAgent
    LiveAgent -->|Calls| CoreAgent
```

Sources: `internal/cmd/dagger/session_agent.go:38-135]()`

---

## 3. Session Integration and Roster UI

An interactive session is managed via `LLMSession`, which owns plumbing state, frontends, shell call handlers, and a roster of active conversations (`sessionAgent`) [internal/cmd/dagger/llm.go:57-115]() [internal/cmd/dagger/session_agent.go:143-144]().

Routing in multi-agent sessions is explicitly governed by the focused target (`Target`). Background conversations cannot hijack prompts intended for the selected agent [internal/cmd/dagger/llm.go:61-64]().

```go
type LLMSession struct {
	frontend idtui.Frontend
	dag      *dagger.Client
	shell    *shellCallHandler

	agents []*sessionAgent
	target *sessionAgent
	mu     sync.Mutex
	// ... plumbing, telemetry spans, and workspace roots
}
```

Each conversation (`sessionAgent`) tracks its immutable LLM value state, active runtime binding, display name, and cancellation tokens for active turns [internal/cmd/dagger/session_agent.go:143-184]().

Sources: `internal/cmd/dagger/llm.go:57-189](), [internal/cmd/dagger/session_agent.go:143-184]()`

---

## 4. Trace-Native Agent Resume

Trace-native session resumption allows an existing session to be restored from historical telemetry without re-executing initial setup logic [hack/designs/resume-from-trace.md:1-5](). The restoration pipeline is driven by `traceRestore` configs and executed via `restoreFromTrace` [internal/cmd/dagger/restore.go:23-69]().

```go
type traceRestore struct {
	traceID     string
	agent       string
	source      archiveRestoreSource
	cloudSource cloudRestoreSource
}
```

The graph restoration execution model (`executeRestoreGraph`) follows a strict phase order:
1. **Plan Extraction & Dependency Sorting**: Roster plans are read and sorted parent-first to ensure parent agents exist before children [internal/cmd/dagger/restore.go:83-91]().
2. **Anchor Resolution**: Validates anchors and resolves snapshot IDs [internal/cmd/dagger/restore.go:107-114]().
3. **Runtime Rehydration**: Runtimes are created inert via `dst.Rehydrate(...)` [internal/cmd/dagger/restore.go:139-161]().
4. **Adoption & Subscription**: Restored instances are adopted into the session and notification subscriptions are re-installed [internal/cmd/dagger/restore.go:167-175]().

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        Cmd["dagger agent --resume [internal/cmd/dagger/agent.go:47]"]
    end
    subgraph "Restore Orchestrator"
        Restore["restoreFromTrace [internal/cmd/dagger/restore.go:58]"]
        Graph["executeRestoreGraph [internal/cmd/dagger/restore.go:83]"]
    end
    subgraph "Target Execution"
        Rehydrate["Rehydrate Runtime [internal/cmd/dagger/restore.go:46]"]
        Adopt["Adopt Agent [internal/cmd/dagger/restore.go:48]"]
    end
    Cmd --> Restore
    Restore --> Graph
    Graph --> Rehydrate
    Rehydrate --> Adopt
```

Sources: `internal/cmd/dagger/restore.go:18-175]()`

---

## 5. Archive and Cloud Restoration Infrastructure

Source data for restoration is provided through `archiveRestoreSource`, which handles unsealed archives, bootstrap snapshots, and streaming telemetry payloads [internal/cmd/dagger/restore_archive.go:20-28]().

```go
type archiveRestoreSource interface {
	Unsealed(context.Context, string) (archive.UnsealedArchive, error)
	Bootstrap(context.Context, string, func(archive.BootstrapHeader, archive.BootstrapBatch) error) (archive.BootstrapResult, error)
	Traces(context.Context, string, archive.StreamOptions, func(int64, *coltracepb.ExportTraceServiceRequest) error) (int64, error)
	Logs(context.Context, string, archive.StreamOptions, func(int64, *collogspb.ExportLogsServiceRequest) error) (int64, error)
	Metrics(context.Context, string, archive.StreamOptions, func(int64, *colmetricspb.ExportMetricsServiceRequest) error) (int64, error)
}
```

`restoreArchive` coordinates bootstrap verification, applies the log/span archive import via `ArchiveTraceImporter`, and launches background historical streaming for complete UI scrollback recovery [internal/cmd/dagger/restore_archive.go:98-143](). If local archive sources are missing or unavailable, fallback paths query Dagger Cloud endpoints using the OTLP streaming protocol (`otlpstream`) [core/integration/agent_restore_test.go:68-126]().

Sources: `internal/cmd/dagger/restore_archive.go:20-143](), [core/integration/agent_restore_test.go:68-147]()`

---

