<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 7 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/autoswarm/assets/references/setup.md](src/autoswarm/assets/references/setup.md)
- [src/autoswarm/assets/skill-template.md](src/autoswarm/assets/skill-template.md)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



## Purpose and Scope

This page defines AutoSwarm-specific technical terms, bridging natural language concepts used in user guides and agent prompts to their exact implementations, classes, functions, and data paths in the codebase. It serves as a reference for developers working on the `autoswarm` core (`src/autoswarm/`) and AutoSwarm Desk (`src/autoswarm/desk/`).

Sources: [docs/architecture.md:1-43]()

---

## Core Architecture & Identity

### Host
The primary AI coding agent (e.g., Claude Code, Codex, Cursor, Kimi Code) that acts as the user's entry point, orchestrating subtasks, delegating to collaborators, and synthesizing results.
* **Code Implementation**: Represented dynamically via runtime invocation environments and bound through launcher configurations.
* **Sources**: [docs/architecture.md:1-5]()

### Collaborator / Provider
An individual AI agent product invoked by the host to perform parallel or specialized subtasks. AutoSwarm supports a wide range of providers managed through canonical names and aliases.
* **Code Implementation**: Defined in `src/autoswarm/providers.py` via `BINARIES` and `ACP_PROVIDERS`.
* **Sources**: [tests/test_runtime.py:17-21](), [docs/architecture.md:3-4]()

### Skill
The Markdown-based plug-in package (`assets/skill-template.md`) installed into a host's skill directory (e.g., `~/.claude/skills/autoswarm`) that teaches the host how to invoke the AutoSwarm CLI and coordinate subtasks.
* **Code Implementation**: `src/autoswarm/assets/skill-template.md`, installed via `src/autoswarm/setup.py`.
* **Sources**: [src/autoswarm/assets/skill-template.md:1-40](), [docs/architecture.md:9-11]()

### Call ID (`call_id`)
A unique string identifier generated for every independent execution task instance or turn. It isolates state across runs and resumes.
* **Code Implementation**: `engine.start_call()` and `Records.call()`.
* **Sources**: [tests/test_runtime.py:49-52](), [docs/architecture.md:44-52]()

### Records
The file-backed state storage class (`Records`) that manages task directories, configuration persistence, logs, and metadata under `AUTOSWARM_HOME` using atomic file writes (`os.replace`).
* **Code Implementation**: `src/autoswarm/records.py` (`Records` class).
* **Sources**: [tests/test_runtime.py:18-36](), [docs/architecture.md:18-18]()

---

## Execution, Concurrency & Transport

### Native Session (`native_session_id`)
The underlying provider's internal session or transcript identifier (e.g., fixture session ID, Claude session) preserved across resumed turns to maintain conversational context.
* **Code Implementation**: Returned in task result dictionaries and tracked in `engine.py`.
* **Sources**: [tests/test_runtime.py:54-69](), [docs/architecture.md:46-48]()

### ACP (Agent Client Protocol)
A JSON-RPC over wire protocol adapter layer enabling two-way communication, approvals, and question relays between AutoSwarm and supporting agents (such as Kimi, Hermes, DSH, and Grok).
* **Code Implementation**: `src/autoswarm/acp.py` and `src/autoswarm/native.py`.
* **Sources**: [docs/architecture.md:13-13](), [src/autoswarm/assets/references/setup.md:25-28]()

### Dispatch Lock
A concurrency control primitive using file locking (`flock` or byte-range locks) to prevent race conditions or duplicate execution during session lease acquisition and runner bookkeeping.
* **Code Implementation**: `src/autoswarm/platform.py` (`session_lease`, `dispatch.lock`).
* **Sources**: [tests/test_runtime.py:112-128](), [docs/architecture.md:18-18]()

### Baseline
The reference configuration or initial system state against which updates, model selections, and adapter verifications are evaluated.
* **Code Implementation**: Maintained in `home/config.json` via `Records.config()`.
* **Sources**: [tests/test_runtime.py:35-36](), [src/autoswarm/assets/references/setup.md:21-22]()

---

## Messaging, Coordination & Permissions

### Delivery Receipt (`delivery.json`)
A structured confirmation artifact stored within a call directory confirming that a directed peer message or interrupt was successfully delivered and acknowledged.
* **Code Implementation**: `src/autoswarm/messages.py` and `src/autoswarm/hosts.py`.
* **Sources**: [docs/architecture.md:15-17]()

### Turn Steering (`resume`)
The action of continuing an existing agent conversation turn with follow-up instructions without discarding the prior native session history.
* **Code Implementation**: `engine.resume()` in `src/autoswarm/engine.py`.
* **Sources**: [tests/test_runtime.py:62-68](), [docs/architecture.md:50-51]()

### Controller ID (`controller_id`)
An identifier representing the host control plane or session controller, passed globally via `--controller <id>` when the calling host lacks an independent session identity.
* **Code Implementation**: Handled in command-line argument parsing (`src/autoswarm/cli.py`) and message routing (`src/autoswarm/messages.py`).
* **Sources**: [src/autoswarm/assets/skill-template.md:37-37]()

### Access Mode
Permission and tool isolation levels restricting what actions or files an executing collaborator can access.
* **Code Implementation**: `src/autoswarm/permissions.py`.
* **Sources**: [docs/architecture.md:35-36]()

---

## Interactions, Approvals & Diagnostics

### Approval Required (`approval_required`)
A suspended workflow state where an agent operation or tool execution requires explicit user or parent permission before proceeding, recorded via `resolution.json`.
* **Code Implementation**: `src/autoswarm/approvals.py`.
* **Sources**: [docs/architecture.md:14-14](), [src/autoswarm/assets/references/setup.md:10-10]()

### Interaction Required (`interaction_required`) & Elicitation
A state where an agent prompts the user or host with questions, plan confirmations, or forms requiring schema validation and an `answer` flow.
* **Code Implementation**: `src/autoswarm/interactions.py`.
* **Sources**: [docs/architecture.md:14-15]()

### Probe
A diagnostic check performed to verify that a provider's CLI, model access, and native resume capabilities are fully functional.
* **Code Implementation**: `doctor.probe()` in `src/autoswarm/doctor.py`.
* **Sources**: [tests/test_runtime.py:20-21](), [src/autoswarm/assets/references/setup.md:10-10]()

### Doctor
A diagnostic subcommand and module that inspects system dependencies, skill installations, and provider health.
* **Code Implementation**: `src/autoswarm/doctor.py` (`autoswarm doctor`).
* **Sources**: [tests/test_runtime.py:20-21](), [src/autoswarm/assets/references/setup.md:40-41]()

### Desk Lens
A real-time stream and event parser in the AutoSwarm Desk backend that monitors process execution, stdout/stderr streams, and native session histories for UI rendering.
* **Code Implementation**: `src/autoswarm/desk/lens.py`, `src/autoswarm/desk/streams.py`, and `src/autoswarm/desk/watch.py`.
* **Sources**: [docs/architecture.md:28-28]()

---

## System Architecture Mapping (Natural Language Space to Code Entity Space)

The following diagrams bridge high-level natural language concepts to their precise implementation classes and functions across the codebase.

### Diagram 1: Core Execution & Storage Entities

```mermaid
graph TD
    UserPrompt["Natural Language Task"] --> CLI["cli.py (Command Parser)"]
    CLI --> Engine["engine.py (start_call / resume)"]
    Engine --> RecordsClass["records.py (Records Class)"]
    Engine --> Runner["runner.py (Independent Process)"]
    Runner --> ProviderAdapter["providers.py / native.py (ACP & Binaries)"]

    subCodeEntitySpace["Code Entity Space"]
    Engine --> RecordsClass
    RecordsClass --> StateDir["AUTOSWARM_HOME/state/"]
    Runner --> DispatchLock["platform.py (session_lease)"]
```
Sources: [docs/architecture.md:7-20](), [tests/test_runtime.py:35-52]()

### Diagram 2: Coordination, Approvals & Diagnostics Entities

```mermaid
graph TD
    AgentEvent["Agent Interruption / Question"] --> Interactions["interactions.py (Interaction Flow)"]
    AgentEvent --> Approvals["approvals.py (approval_required)"]
    AgentEvent --> Messages["messages.py (Delivery Receipts)"]
    
    Diagnostics["Health / Setup Check"] --> Doctor["doctor.py (probe)"]
    Diagnostics --> Skills["skills.py (Skill Verification)"]
    
    DeskUI["Desktop App UI"] --> DeskLens["desk/lens.py & desk/watch.py"]

    subcode["Code Entity Space"]
    Approvals --> ResJSON["resolution.json"]
    Messages --> DelJSON["delivery.json"]
    Doctor --> ProbeFunc["probe()"]
```
Sources: [docs/architecture.md:13-20](), [src/autoswarm/assets/references/setup.md:40-42]()