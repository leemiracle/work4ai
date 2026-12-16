<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · extra page Shell Execution and Command Risk · fetched 2026-11-19 -->

# Shell Execution and Command Risk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/apply_patch_tests.rs](crates/jcode-app-core/src/tool/apply_patch_tests.rs)
- [crates/jcode-app-core/src/tool/bash.rs](crates/jcode-app-core/src/tool/bash.rs)
- [crates/jcode-app-core/src/tool/bash_destructive_gate.rs](crates/jcode-app-core/src/tool/bash_destructive_gate.rs)
- [crates/jcode-app-core/src/tool/bash_tests.rs](crates/jcode-app-core/src/tool/bash_tests.rs)
- [crates/jcode-app-core/src/tool/bg.rs](crates/jcode-app-core/src/tool/bg.rs)
- [crates/jcode-app-core/src/tool/session_search.rs](crates/jcode-app-core/src/tool/session_search.rs)
- [crates/jcode-command-risk/src/assess_tests.rs](crates/jcode-command-risk/src/assess_tests.rs)
- [crates/jcode-command-risk/src/gate_tests.rs](crates/jcode-command-risk/src/gate_tests.rs)
- [crates/jcode-command-risk/src/lib.rs](crates/jcode-command-risk/src/lib.rs)
- [crates/jcode-command-risk/src/paths.rs](crates/jcode-command-risk/src/paths.rs)
- [crates/jcode-command-risk/src/paths_tests.rs](crates/jcode-command-risk/src/paths_tests.rs)
- [crates/jcode-command-risk/src/tokenize.rs](crates/jcode-command-risk/src/tokenize.rs)
- [crates/jcode-command-risk/src/tokenize_tests.rs](crates/jcode-command-risk/src/tokenize_tests.rs)

</details>



## Purpose and Scope

This page documents the shell execution subsystem and the safety architecture guarding command execution within `jcode`. It covers the implementation of the `bash` and `bg` tools [crates/jcode-app-core/src/tool/bash.rs:1-38](), [crates/jcode-app-core/src/tool/bg.rs:1-38](), the background task manager and persistence layer [crates/jcode-base/src/background.rs:1-60](), and the safety guarantees provided by the `jcode-command-risk` crate [crates/jcode-command-risk/src/lib.rs:1-57](). This subsystem bridges high-level agent intents with low-level process execution while enforcing deterministic barriers against destructive actions (such as issue #604) [crates/jcode-command-risk/src/lib.rs:3-9]().

Sources: [crates/jcode-app-core/src/tool/bash.rs:1-38](), [crates/jcode-app-core/src/tool/bg.rs:1-38](), [crates/jcode-base/src/background.rs:1-60](), [crates/jcode-command-risk/src/lib.rs:1-57]()

---

## 1. Shell Execution Subsystem (`bash` and `bg`)

The `bash` tool executes shell commands on behalf of the agent [crates/jcode-app-core/src/tool/bash.rs:35](). On Unix platforms, execution involves specific preprocessing steps to wrap repository-level actions, capture progress streams, and manage process lifetimes via `tokio::process::Command` [crates/jcode-app-core/src/tool/bash.rs:13-70]().

### Key Execution Behaviors

- **Cargo Command Wrapping**: On Unix, ordinary `cargo` invocations are automatically intercepted and routed through `scripts/dev_cargo.sh` if the working directory sits within the `jcode` repository [crates/jcode-app-core/src/tool/bash.rs:47-70](). This injects `JCODE_IN_DEV_CARGO=1` to record timing metrics into `rust-actions.jsonl` [crates/jcode-app-core/src/tool/bash.rs:45-48]().
- **Timeout Translation**: Timeouts are specified in milliseconds (defaulting to 120,000ms / 2 minutes) [crates/jcode-app-core/src/tool/bash.rs:29](). Because models frequently confuse milliseconds with seconds, `timeout_message` provides clear formatting and explicit warnings for short timeouts ($\le 5000\text{ms}$) [crates/jcode-app-core/src/tool/bash.rs:76-86]().
- **Progress Tracking**: Long-running commands can emit structured markers prefixed with `JCODE_PROGRESS ` or `JCODE_CHECKPOINT ` containing JSON payloads with keys like `percent`, `message`, `current`, `total`, `unit`, and `eta_seconds` [crates/jcode-app-core/src/tool/bash.rs:31-34](). Heuristic regexes also parse standard progress ratios (e.g., `3/10 tests`, `42%`) [crates/jcode-app-core/src/tool/bash.rs:88-128]().

Sources: [crates/jcode-app-core/src/tool/bash.rs:13-128]()

---

## 2. Background Process Management & Persistence

The background task engine, orchestrated by `BackgroundTaskManager` in `jcode-base`, allows commands to run asynchronously while persisting state for crash recovery and real-time updates [crates/jcode-base/src/background.rs:1-60]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    userIntent["Agent invokes bash tool with run_in_background: true"] --> toolExec

    subcode2["Code Entity Space"]
    toolExec["BashTool::execute"] --> spawnMgr["BackgroundTaskManager::spawn_with_notify"]
    spawnMgr --> runningTask["RunningTask & Tokio JoinHandle"]
    runningTask --> statusJson["Write TaskStatusFile to output_dir/*.status.json"]
    runningTask --> outputStream["Pipe stdout/stderr to output_dir/*.output"]
    runningTask --> watchdog["Stall Watchdog Monitor"]
    watchdog --> busEvent["Publish BusEvent::BackgroundTaskStalled or Progress"]
```
*Figure 1: Natural Language to Code Entity Space mapping for background task orchestration [crates/jcode-base/src/background.rs:48-120]().*

### Lifecycle and State Synchronization
- **File-Backed Persistence**: Tasks maintain dedicated `.status.json` and `.output` files under the task directory, enabling detached tasks to survive server reloads and crashes [crates/jcode-base/src/background.rs:91-98]().
- **Stall Watchdogs**: Each background task can configure a stall timer (`stall_wake_seconds`). A dedicated watchdog task fires a `BusEvent::BackgroundTaskStalled` if no output or progress events arrive within the configured threshold [crates/jcode-base/src/background.rs:41-47]().
- **Process Reaping**: Detached tasks monitor child PIDs via platform integration (`try_reap_child_process`) to update status files upon exit [crates/jcode-base/src/background.rs:148-178]().

Sources: [crates/jcode-base/src/background.rs:1-178](), [crates/jcode-app-core/src/tool/bg.rs:1-103]()

---

## 3. Command Risk Architecture (`jcode-command-risk`)

To prevent catastrophic accidents like issue #604 (`rm -rf ~`), `jcode` uses a deterministic, zero-I/O safety analysis pipeline inside the `jcode-command-risk` crate [crates/jcode-command-risk/src/lib.rs:1-34](). It operates as a high-recall filter (Stage 1) before any reflection or execution occurs [crates/jcode-command-risk/src/lib.rs:10-17]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    userCmd["Agent requests shell execution (e.g. rm -rf ~)"] --> tokenize

    subcode2["Code Entity Space"]
    tokenize["tokenize::split_segments & tokenize"] --> tokens["Vec<Token> (with flags & redirect targets)"]
    tokens --> riskCtx["RiskContext (working_dir, home_dir, scratch_dir)"]
    riskCtx --> assess["jcode_command_risk::assess(command, &ctx) -> RiskAssessment"]
    
    assess --> levelCheck{RiskLevel}
    levelCheck -->|Safe / Low| runImmediate["Run Immediately"]
    levelCheck -->|Confirm| reflectGate["GateOutcome::Reflect (Force Justification)"]
    levelCheck -->|Catastrophic| denyGate["GateOutcome::Deny (Absolute Block)"]
```
*Figure 2: Data flow and transformation pipeline bridging natural language commands to `jcode-command-risk` assessment and gating entities [crates/jcode-command-risk/src/lib.rs:35-87]().*

### 3.1 Tokenization (`tokenize.rs`)
The custom shell tokenizer splits commands into logical segments separated by operators (`&&`, `||`, `;`, `|`, `\n`, `(`, `)`) [crates/jcode-command-risk/src/tokenize.rs:56-87](). 
- **Heredoc Containment**: Heredoc bodies are stripped (`without_heredoc_bodies`) to ensure that scripts or payloads inside heredocs (e.g., `cat <<'EOF' \n rm -rf ~ \n EOF`) are treated as literal data rather than active command source [crates/jcode-command-risk/src/tokenize.rs:96]().
- **Token Flags**: Each `Token` tracks whether it receives a pipe (`receives_pipe`), acts as a truncating redirect target (`is_truncating_redirect_target`), or represents a recursive flag (`is_recursive_flag`, detecting `-rf`, `--recursive`, etc.) [crates/jcode-command-risk/src/tokenize.rs:8-54]().

Sources: [crates/jcode-command-risk/src/tokenize.rs:1-100]()

### 3.2 Path Analysis and Normalization (`paths.rs`)
Path resolution maps raw arguments (such as `~`, `$HOME`, or relative paths) to absolute paths using a lexical-only expansion engine (`expand`) that never touches disk or triggers slow I/O operations [crates/jcode-command-risk/src/paths.rs:79-98]().
- **Lexical Normalization**: `normalize` strips `.` and `..` components to prevent traversal attacks like `rm -rf ~/../..` from bypassing filters [crates/jcode-command-risk/src/paths.rs:132-147]().
- **Protected Targets**: `is_catastrophic_target` validates absolute system paths (`/`, `/etc`, `/usr`, etc.) and recursive home subpaths (`.ssh`, `.gnupg`, `.aws`, `.kube`, `.docker`) [crates/jcode-command-risk/src/paths.rs:15-52, 153-190](). Individual credential files inside these directories are protected as strictly as the directories themselves [crates/jcode-command-risk/src/paths_tests.rs:184-200]().

Sources: [crates/jcode-command-risk/src/paths.rs:1-201](), [crates/jcode-command-risk/src/paths_tests.rs:1-200]()

### 3.3 Risk Assessment Levels (`lib.rs`)
The engine categorizes commands into four strict hierarchical `RiskLevel` variants [crates/jcode-command-risk/src/lib.rs:44-57]():

| Risk Level | Behavior & Execution Rule |
| :--- | :--- |
| **`Safe`** | No destructive potential detected. Runs immediately with zero overhead [crates/jcode-command-risk/src/lib.rs:46](). |
| **`Low`** | Destructive potential bounded inside the project working directory or temp folders (e.g., `rm -rf target`). Runs immediately but is recorded [crates/jcode-command-risk/src/lib.rs:48-50](). |
| **`Confirm`** | Target cannot be resolved statically (e.g., `rm -rf $TARGET`). Requires the model to provide a substantive user-backed justification before proceeding [crates/jcode-command-risk/src/lib.rs:51-53](). |
| **`Catastrophic`** | Targets home, system root, or credential stores. Absolute un-unlockable denial; no amount of model justification can execute it [crates/jcode-command-risk/src/lib.rs:54-56](). |

Sources: [crates/jcode-command-risk/src/lib.rs:40-70]()

### 3.4 Destructive-Command Gate and Reflection Loop (`gate.rs`, `bash_destructive_gate.rs`)
The integration with the `bash` tool is governed by `destructive_command_refusal` [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:13-45](). When a command is assessed:
1. If the level is `Safe` or `Low`, execution proceeds [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:25-27]().
2. If `Catastrophic`, it is blocked outright with a hard denial reason [crates/jcode-command-risk/src/gate.rs]().
3. If `Confirm`, the gate returns a reflection prompt (`GateOutcome::Reflect`) [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:38-43](). A blind retry with identical parameters or empty affirmations (e.g. `"yes"`, `"ok"`) is rejected; the model must supply a substantive justification referencing the user's actual prompt history [crates/jcode-command-risk/src/gate_tests.rs:70-112]().

Sources: [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:1-45](), [crates/jcode-command-risk/src/gate_tests.rs:1-124]()

---

