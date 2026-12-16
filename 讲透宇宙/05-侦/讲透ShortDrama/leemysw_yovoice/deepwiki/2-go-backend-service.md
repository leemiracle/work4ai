<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 2 Go Backend Service · fetched 2026-11-12 -->

# Go Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice-service/main.go
- desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift
- desktop/windows/VoiceWorkbench/App.xaml.cs
- internal/msg/msg.go
- internal/store/store.go
- internal/store/store_test.go
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/workbench.ts

</details>



The Go backend service (`yovoice-service`) provides the core application logic, state management, audio generation pipelines, and local API coordination for yovoice. Implemented within the `cmd/` and `internal/` packages, it runs as a local background service supervised by the desktop native hosts or CLI commands, communicating state changes through SQLite-backed storage and Server-Sent Events (SSE).

For a complete breakdown of the backend packages, see the child pages below:
- [Workbench Service Core](#2.1)
- [Models, Catalog and Runtimes](#2.2)
- [AI Provider Integration](#2.3)
- [Score Engine and MIDI](#2.4)

---

## Architecture and Control Flow

The backend coordinates concurrent activities, handles data durability through SQLite, and manages lifecycle operations for inference engines and models.

```mermaid
graph TD
    sub5["Desktop Host / CLI"] -->|"HTTP / SSE"| sub4["desktop.Server"]
    sub4 -->|"RPC / Commands"| sub1["workbench.Workbench"]
    sub1 -->|"Short Transactions & State"| sub2["store.Store"]
    sub1 -->|"Process Supervision"| sub3["engine.Engine"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: System-to-Code mapping connecting entrypoints, the service coordinator (`workbench.Workbench`), persistence (`store.Store`), and the inference subprocess (`engine.Engine`).*

Sources: `cmd/yovoice-service/main.go:43-145`, `internal/workbench/workbench.go:22-38`, `internal/store/store.go:23-36` [cmd/yovoice-service/main.go:43-145](), [internal/workbench/workbench.go:22-38](), [internal/store/store.go:23-36]()

---

## 2.1 Workbench Service Core

The `internal/workbench` package acts as the central service layer. It orchestrates projects, drafts, media assets, character definitions, model runtimes, and speech generation [internal/workbench/workbench.go:1-3]. Concurrency is managed via two distinct mutexes: an `edit` mutex for short transactional reads/validations, and an `mu` mutex protecting background processes such as model downloads and inference engine tasks [internal/workbench/workbench.go:22-37].

For full implementation details, see [Workbench Service Core](#2.1).

Sources: `internal/workbench/workbench.go:1-43` [internal/workbench/workbench.go:1-43]()

---

## 2.2 Models, Catalog and Runtimes

Model packaging, remote catalog definitions, verification checks, and backend process installation are handled by the catalog and runtime subsystems. These ensure that GGUF models and platform-specific execution engines (such as CPU, CUDA, or Metal runtimes) are securely downloaded, verified via SHA256 checksums, and correctly mapped into the inference subprocess.

For full implementation details, see [Models, Catalog and Runtimes](#2.2).

Sources: `internal/workbench/workbench.go:58-72`, `cmd/yovoice-service/main.go:83-106` [internal/workbench/workbench.go:58-72](), [cmd/yovoice-service/main.go:83-106]()

---

## 2.3 AI Provider Integration

The `internal/llm` package along with workbench composition components manage integration with remote and local Large Language Models. This subsystem powers AI-assisted lyric writing, multi-provider API routing through `OrcaRouter`, style preset management, and automated score arrangement.

For full implementation details, see [AI Provider Integration](#2.3).

Sources: `internal/workbench/workbench.go:41` [internal/workbench/workbench.go:41]()

---

## 2.4 Score Engine and MIDI

Music composition and score rendering are processed through the `internal/score` package. It handles MIDI file parsing and export, schema definitions for musical notes and tracks (`schema.Score`), and SoundFont-based audio rendering leveraging `go-meltysynth`.

For full implementation details, see [Score Engine and MIDI](#2.4).

Sources: `web/src/shared/workbench.ts:24-31` [web/src/shared/workbench.ts:24-31]()

---

