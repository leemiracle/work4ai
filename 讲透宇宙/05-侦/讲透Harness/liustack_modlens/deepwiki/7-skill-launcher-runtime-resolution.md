<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 7 Skill Launcher & Runtime Resolution · fetched 2026-11-13 -->

# Skill Launcher & Runtime Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [skills/modlens/SKILL.md](skills/modlens/SKILL.md)
- [skills/modlens/references/runtime.md](skills/modlens/references/runtime.md)
- [skills/modlens/scripts/run.ps1](skills/modlens/scripts/run.ps1)
- [skills/modlens/scripts/run.sh](skills/modlens/scripts/run.sh)

</details>



The **Skill Launcher** is a pair of platform-specific scripts (`run.sh` for macOS/Linux and `run.ps1` for Windows) designed to provide a stable, zero-dependency entry point for AI agents. Because AI agents often operate in environments where global packages cannot be installed, the launcher handles the complexity of finding or fetching a compatible `modlens` runtime without requiring user intervention or `PATH` modifications.

### Purpose and Resolution Order
The launcher ensures that when an agent executes "run modlens", the command succeeds regardless of whether the CLI is globally installed, available via a package manager, or needs to be run as a transient dependency.

The scripts follow a strict resolution order to find a working runtime:
1.  **Compatible PATH Binary**: A `modlens` executable already on the system `PATH`.
2.  **npx**: Running the pinned version via Node.js (requires Node 22.13+).
3.  **bunx**: Running the pinned version via Bun.
4.  **Native Artifact**: (Reserved for future use) A pre-compiled binary cached locally.
5.  **Failure**: If no runtime is found, the script exits with code `78` and a JSON diagnosis.

For details on the agent-facing interface and trigger conditions, see [SKILL.md Agent Interface](#7.1).
For details on where these scripts are located within different agent harnesses, see [Harness Setup & Skill Locations](#7.2).

### Runtime Resolution Logic
The launcher maintains environment stability by enforcing a compatibility rule: a local binary is only used if its major version matches the pinned version and its version is not older than the pin.

#### Resolution Flow
The following diagram illustrates the decision logic inside `run.sh` and `run.ps1`.

**Diagram: Launcher Resolution Strategy**
```mermaid
graph TD
    START["Invocation (run.sh / run.ps1)"] --> CHECK_PATH["check_path: command -v modlens"]
    CHECK_PATH -- "Found" --> COMPAT["compatible(): Major match & >= Pinned?"]
    COMPAT -- "Yes" --> EXEC_PATH["Execute: modlens"]
    
    CHECK_PATH -- "Not Found" --> CHECK_NPX["node_meets_floor(): Node >= 22.13.0?"]
    COMPAT -- "No" --> CHECK_NPX
    
    CHECK_NPX -- "Yes" --> EXEC_NPX["Execute: npx --package @liustack/modlens@3.3.0"]
    CHECK_NPX -- "No / Missing" --> CHECK_BUNX["command -v bunx"]
    
    CHECK_BUNX -- "Found" --> EXEC_BUNX["Execute: bunx --bun @liustack/modlens@3.3.0"]
    CHECK_BUNX -- "Not Found" --> EXIT_78["emit_json(): Exit 78 (EX_CONFIG)"]

    subgraph "Code Entities"
        COMPAT
        CHECK_NPX
        EXIT_78
    end
```
Sources: [skills/modlens/scripts/run.sh:88-109](), [skills/modlens/scripts/run.ps1:91-105](), [skills/modlens/references/runtime.md:20-29]()

### Compatibility & Versioning
The launcher is "stamped" during the release process to ensure the `$PINNED` (or `PINNED`) variable matches the `package.json` version.

| Rule | Logic | Source |
| :--- | :--- | :--- |
| **Major Version** | Must match exactly (e.g., 3.x.x) | [skills/modlens/scripts/run.sh:58-58]() |
| **Semver Floor** | Must be greater than or equal to `$PINNED` | [skills/modlens/scripts/run.sh:59-61]() |
| **Node Floor** | Node.js must be at least `22.13.0` for `npx` | [skills/modlens/scripts/run.sh:73-73]() |

Sources: [skills/modlens/scripts/run.sh:49-62](), [skills/modlens/scripts/run.ps1:56-70](), [skills/modlens/references/runtime.md:34-42]()

### Diagnostics and Doctor Chaining
When the launcher fails to find a runtime, or when explicitly invoked with the `doctor` command, it generates a structured JSON report. This report includes a `nextSteps` field that provides human-readable instructions for the agent to relay to the user.

If a runtime *is* found, the launcher "chains" the execution by calling `modlens doctor --json` and nesting that output inside the launcher's own report under the `cliDoctor` key.

**Diagram: Doctor Chaining and Diagnosis**
```mermaid
graph LR
    AGENT["Agent/User"] -- "run.sh doctor --json" --> COLLECT["collect(): Probe Env"]
    COLLECT --> RESOLVE["resolve(): Select Runtime"]
    
    RESOLVE -- "Runtime Found" --> CHAIN["run_cli(): modlens doctor --json"]
    CHAIN --> EMIT["emit_json(): Merge Results"]
    
    RESOLVE -- "none" --> STEPS["compute_next_steps(): Generate Advice"]
    STEPS --> EMIT
    
    EMIT -- "JSON Output" --> AGENT

    subgraph "Data Fields"
        COLLECT -- "G_OS, G_ARCH" --> EMIT
        RESOLVE -- "G_SEL" --> EMIT
        STEPS -- "G_NEXTSTEPS" --> EMIT
        CHAIN -- "cliDoctor" --> EMIT
    end
```
Sources: [skills/modlens/scripts/run.sh:144-184](), [skills/modlens/scripts/run.sh:202-234](), [skills/modlens/references/runtime.md:63-87]()

### Key Exit Codes
| Code | Name | Meaning |
| :--- | :--- | :--- |
| **0** | Success | Command executed and returned successfully. |
| **78** | `EX_CONFIG` | Configuration error: No usable JavaScript runtime or compatible binary found. |
| **Other** | Varied | The launcher forwards the exit code of the underlying `modlens` process unchanged. |

Sources: [skills/modlens/scripts/run.sh:14-14](), [skills/modlens/references/runtime.md:29-32]()

---

