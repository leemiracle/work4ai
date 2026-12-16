<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · extra page Asciicast Recording Pipeline · fetched 2026-11-22 -->

# Asciicast Recording Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/lib.rs](crates/tui-test/src/lib.rs)
- [crates/tui-test/src/record.rs](crates/tui-test/src/record.rs)
- [crates/tui-test/src/record/cast.rs](crates/tui-test/src/record/cast.rs)
- [crates/tui-test/src/record/frames.rs](crates/tui-test/src/record/frames.rs)
- [crates/tui-test/src/record/worker.rs](crates/tui-test/src/record/worker.rs)
- [crates/tui-test/src/render/encode.rs](crates/tui-test/src/render/encode.rs)
- [crates/tui-test/src/runtime.rs](crates/tui-test/src/runtime.rs)
- [crates/tui-test/src/trace/recorder.rs](crates/tui-test/src/trace/recorder.rs)

</details>



This page documents the asciicast recording pipeline inside `tui-test` (`crates/tui-test/src/record`), covering session capture, the background worker loop, streaming via `CastWriter`, incremental parsing, seed state initialization, automatic vs. manual recording lifecycles, and sidecar path protection.

---

## 1. Recorder and Capture Architecture

The recording subsystem is split into two primary handles: `Recorder`, which manages the background worker thread and file lifecycle, and `Capture`, a lightweight cloneable handle passed to the terminal engine to funnel raw PTY byte streams (`[crates/tui-test/src/record.rs:17-26]`).

Communication between the active terminal session and the background writer occurs through an unbuffered or bounded multi-producer, single-consumer (`mpsc`) channel (`[crates/tui-test/src/record.rs:118]`).

```mermaid
graph TD
    subgraph "Engine Space"
        Session["SessionRuntime"] -->|on_data| Capture["Capture (crates/tui-test/src/record.rs)"]
    end
    subgraph "Worker Thread Space"
        Capture -->|mpsc::Sender<Message>| Channel["mpsc::Receiver<Message>"]
        Channel -->|Dispatch| WorkerLoop["worker_loop (crates/tui-test/src/record/worker.rs)"]
        WorkerLoop -->|Write Events| CastWriter["CastWriter (crates/tui-test/src/record/cast.rs)"]
    end
```

Sources: `crates/tui-test/src/record.rs:17-26`, `crates/tui-test/src/record/worker.rs:22-28`

---

## 2. The Worker Loop

The core message-driven engine for recording is `worker_loop`, residing in `crates/tui-test/src/record/worker.rs`. It runs in a dedicated background thread spawned when a `Recorder` is instantiated (`[crates/tui-test/src/record.rs:119]`).

The loop processes the `Message` enum variants:
- `Message::Data`: Feeds raw byte slices into an `IncrementalDecoder` to extract printable strings, updates the tracking `seed::State`, and writes `o` (output) events to the automatic sink and/or active manual recording (`[crates/tui-test/src/record/worker.rs:37-59]`).
- `Message::Resize`: Updates grid dimensions in the seed state and records an `r` (resize) event (`[crates/tui-test/src/record/worker.rs:60-73]`).
- `Message::Start`: Initializes a new manual recording (`ActiveRecording`), checks path protection constraints, and writes out the current terminal seed state so the recording opens with an accurate visual snapshot (`[crates/tui-test/src/record/worker.rs:74-118]`).
- `Message::Stop`: Finalizes the active recording, flushes buffers, and returns a `StoppedRecording` handle (`[crates/tui-test/src/record/worker.rs:119-155]`).
- `Message::Flush` & `Message::SnapshotAutomatic`: Manages file sync and automatic recording snapshots (`[crates/tui-test/src/record/worker.rs:156-336]`).

Sources: `crates/tui-test/src/record/worker.rs:22-155`, `crates/tui-test/src/record.rs:119`

---

## 3. CastWriter and Asciicast v2 Format

`CastWriter` (`crates/tui-test/src/record/cast.rs`) encapsulates file operations for [Asciicast v2](https://docs.asciinema.org/manual/asciicast/v2/) format streams. 

When created via `CastWriter::create` or `CastWriter::create_guarded`, it immediately writes a JSON header object containing terminal dimensions, start timestamp, and environment variables (`[crates/tui-test/src/record/cast.rs:21-67, 93-115]`):

```json
{
  "version": 2,
  "width": 80,
  "height": 24,
  "timestamp": 1700000000,
  "env": { "TERM": "xterm-256color" }
}
```

Events are written as JSON array lines containing elapsed time floats, event types (`"o"` for output, `"r"` for resize), and payload data (`[crates/tui-test/src/record/cast.rs:117-125]`):

```json
[0.123456, "o", "Hello world"]
[0.543210, "r", "120x30"]
```

Sources: `crates/tui-test/src/record/cast.rs:13-126`

---

## 4. IncrementalDecoder and Seed State

When a manual recording starts midway through a session, it cannot simply capture future bytes; it requires the current visual state of the terminal. The recording pipeline achieves this through **seed state rendering** (`[crates/tui-test/src/record/seed.rs]`) and `snapshot_to_ansi` (`[crates/tui-test/src/record/cast.rs:130-181]`).

```mermaid
graph TD
    subgraph "Parser Pipeline"
        RawBytes["Raw PTY Data Stream"] -->|IncrementalDecoder| CleanText["Parsed Text Increments"]
        CleanText -->|seed::State| GridModel["Active Terminal Grid"]
    end
    subgraph "Snapshot Serialization"
        GridModel -->|snapshot_to_ansi| AnsiStream["ANSI Control Sequence Stream"]
        AnsiStream -->|Initial Output| ManualCast["Manual Recording Start"]
    end
```

`snapshot_to_ansi` iterates over active rows, cell attributes, cursor shapes, and palette modifications in the emulator, translating them into a synthetic ANSI byte sequence. This sequence is injected as the initial output of a manual recording so that players rendering the asciicast start with an exact pixel-and-text replica of the live screen (`[crates/tui-test/src/record/cast.rs:130-181]`, `[crates/tui-test/src/record/worker.rs:104]`).

Sources: `crates/tui-test/src/record/cast.rs:130-181`, `crates/tui-test/src/record/worker.rs:37-116`

---

## 5. Automatic vs. Manual Recordings

The engine supports two parallel recording categories:

1. **Automatic Recordings**: Configured at session start via profile or command options. They run continuously in the background thread (`primary: Option<CastWriter>`), capturing all session output from startup without manual intervention. If file creation fails for an optional automatic recording, it logs a warning rather than aborting the test (`[crates/tui-test/src/record.rs:103-116]`).
2. **Manual Recordings**: Toggled explicitly via test commands (`record start` / `record stop`). These instantiate an `ActiveRecording` inside the worker loop, routing output to a separate destination path with an injected seed state header (`[crates/tui-test/src/record/worker.rs:74-155]`).

Sources: `crates/tui-test/src/record.rs:103-125`, `crates/tui-test/src/record/worker.rs:74-155`

---

## 6. Sidecar Paths and Path Protection

To prevent path spoofing, directory traversal, or unauthorized file overwrites when recordings are written to disk, `CastWriter::create_guarded` integrates with `ProtectedFile` (`[crates/tui-test/src/record/path.rs]`). 

Before truncating or writing to target files, the pipeline verifies that:
- Parent directories exist and can be safely created (`[crates/tui-test/src/record/cast.rs:42-47]`).
- File descriptors match expected inodes and path constraints, preventing symlink redirection attacks during concurrent test execution (`[crates/tui-test/src/record/cast.rs:39-57]`).

Sources: `crates/tui-test/src/record/cast.rs:31-67`, `crates/tui-test/src/record/path.rs`

---

