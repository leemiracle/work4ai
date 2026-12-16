<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/mlintern-plugin · page 3 Companion Script Runtime · fetched 2026-11-22 -->

# Companion Script Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)

</details>



The companion script runtime provides the execution backbone for the `mlintern` Claude Code plugin. Centered around `plugins/mlintern/scripts/mlintern-companion.mjs`, this Node.js CLI parses user inputs from slash commands, routes subcommands, manages background processes, persists job state, and interfaces with the underlying `ml-intern` binary.

This is a parent page providing a high-level architectural overview. For deep technical details, refer to the child pages:
- CLI Parsing & Subcommand Handlers: See [CLI Parsing & Subcommand Handlers](#3.1)
- Background Jobs & Worker Processes: See [Background Jobs & Worker Processes](#3.2)
- State Persistence Library: See [State Persistence Library](#3.3)
- Process Utilities: See [Process Utilities](#3.4)

---

## Architectural Overview

The runtime connects high-level plugin commands to the system environment. It splits responsibilities into discrete library modules (`lib/state.mjs`, `lib/process.mjs`) and command handlers inside the main CLI entrypoint.

```mermaid
graph TD
  Title["Figure 1: Companion Runtime Architecture Bridge"]
  UserCommand["User Slash Command (/mlintern:run, setup)"] --> CLI["plugins/mlintern/scripts/mlintern-companion.mjs"]
  CLI -->|parseArgs| Parse["parseArgs() & Routing"]
  Parse --> Setup["handleSetup()"]
  Parse --> Run["handleRun() / spawnWorker()"]
  Parse --> Status["handleStatus()"]
  
  Setup --> ProcLib["lib/process.mjs (binaryAvailable)"]
  Run --> StateLib["lib/state.mjs (upsertJob, appendLog)"]
  Run --> MlIntern["ml-intern Binary Process"]
  Status --> StateLib
```
Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:1-235]()

---

## Subcommand Routing & CLI Architecture

The companion script acts as a multi-mode CLI utility. When executed via Node.js, `printUsage` defines the entry points [plugins/mlintern/scripts/mlintern-companion.mjs:20-32] while `parseArgs` tokenizes command-line flags and positional arguments [plugins/mlintern/scripts/mlintern-companion.mjs:34-57].

Subcommands supported by the runtime include:
- `setup`: Verifies environment binaries (`node`, `ml-intern`) and workspace roots [plugins/mlintern/scripts/mlintern-companion.mjs:172-186].
- `run`: Executes prompts either synchronously or dispatches a background worker.
- `worker`: Executes long-running tasks detached from the primary invocation shell [plugins/mlintern/scripts/mlintern-companion.mjs:202-213].
- `status`, `result`, `cancel`: Inspects, retrieves, or terminates active operations.

```mermaid
graph TD
  Title["Figure 2: Subcommand Execution Flow"]
  Argv["Node.js argv"] --> Parse["parseArgs()"]
  Parse --> Route{"Subcommand"}
  Route -->|setup| HSetup["handleSetup()"]
  Route -->|run| HRun["handleRun()"]
  Route -->|worker| HWorker["handleWorker()"]
  Route -->|status| HStatus["handleStatus()"]
  Route -->|cancel| HCancel["handleCancel()"]
```
Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:20-57]()

For detailed documentation on argument parsing logic, error outputs, and `--json` formatting modes, see [CLI Parsing & Subcommand Handlers](#3.1).

---

## Background Jobs & Worker Processes

To prevent blocking the Claude Code host interface during lengthy machine learning operations (such as fine-tuning or evaluation pipelines), the runtime supports asynchronous background job execution. 

The companion script spawns detached child processes running the `worker` subcommand [plugins/mlintern/scripts/mlintern-companion.mjs:202-213]. These worker processes execute `ml-intern` streaming output directly to persistent job log files. The parent process or status checks inspect process liveness using PID tracking via `refreshActiveJob` [plugins/mlintern/scripts/mlintern-companion.mjs:215-235].

For information regarding job lifecycle transitions (`queued`, `running`, `completed`, `failed`), detached process spawning, and log streaming, see [Background Jobs & Worker Processes](#3.2).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:202-235]()

---

## State Persistence Library

The runtime maintains workspace-scoped operational history using `lib/state.mjs`. It resolves the workspace root directory, computes hashes for isolation, and maintains `state.json` alongside individual job metadata files and execution logs.

Key state operations exposed to the companion script include:
- Workspace root discovery and state directory setup.
- Generating unique job identifiers (prefixed with `mli-`).
- Upserting and reading job status records.
- Appending streaming log data.

For details on file-system structures, state serialization, and lookup functions, see [State Persistence Library](#3.3).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:9-18]()

---

## Process Utilities & Verification

System dependencies and worker process lifecycles are governed by `lib/process.mjs`. The runtime relies on these helpers to confirm that necessary system binaries are present before executing workloads and to safely monitor or terminate background processes.

Core utilities include:
- `binaryAvailable`: Checks command availability and retrieves version metadata.
- `processAlive`: Verifies whether a given process ID is active.
- `terminateProcess`: Sends signals to halt runaway workers safely.

For implementation details on process verification and signal handling, see [Process Utilities](#3.4).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:8]()

---

