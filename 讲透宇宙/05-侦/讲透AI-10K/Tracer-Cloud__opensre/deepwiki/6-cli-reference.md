<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 6 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/analytics.py](config/constants/analytics.py)
- [infrastructure/analytics/METRICS.md](infrastructure/analytics/METRICS.md)
- [infrastructure/analytics/README.md](infrastructure/analytics/README.md)
- [infrastructure/analytics/capture.py](infrastructure/analytics/capture.py)
- [infrastructure/analytics/events.py](infrastructure/analytics/events.py)
- [infrastructure/analytics/prompt_log/recorder.py](infrastructure/analytics/prompt_log/recorder.py)
- [infrastructure/analytics/provider.py](infrastructure/analytics/provider.py)
- [infrastructure/analytics/react_turn.py](infrastructure/analytics/react_turn.py)
- [surfaces/cli/__main__.py](surfaces/cli/__main__.py)
- [surfaces/cli/app.py](surfaces/cli/app.py)
- [surfaces/cli/lifecycle/uninstall.py](surfaces/cli/lifecycle/uninstall.py)
- [surfaces/cli/telemetry.py](surfaces/cli/telemetry.py)
- [tests/analytics/_integrity_process.py](tests/analytics/_integrity_process.py)
- [tests/analytics/test_capture.py](tests/analytics/test_capture.py)
- [tests/analytics/test_integrity_environments.py](tests/analytics/test_integrity_environments.py)
- [tests/analytics/test_provider.py](tests/analytics/test_provider.py)
- [tests/analytics/test_react_turn.py](tests/analytics/test_react_turn.py)
- [tests/cli/test_exception_reporting.py](tests/cli/test_exception_reporting.py)
- [tests/cli/test_layout.py](tests/cli/test_layout.py)
- [tests/cli/test_main.py](tests/cli/test_main.py)
- [tests/cli/test_uninstall.py](tests/cli/test_uninstall.py)
- [tests/cli/test_version_cmd.py](tests/cli/test_version_cmd.py)

</details>



The `opensre` command-line interface (CLI) serves as the primary operational entry point for the open-source SRE agent. Built around the Python `click` library [surfaces/cli/app.py:17-17](), the CLI provides a modular command group structure [surfaces/cli/app.py:171-175]() backed by lazy loading groups (`LazyRichGroup`) [surfaces/cli/group.py]() and telemetry wrappers [surfaces/cli/telemetry.py](). When invoked without a subcommand in an interactive terminal [surfaces/cli/app.py:145-145](), it defaults to launching the interactive shell REPL [surfaces/cli/app.py:123-142]().

For deep technical details on specific command families, see the child pages:
- [Core Commands (ask, onboard, doctor, account, config)](#6.1)
- [Scheduling Commands (cron, work, scheduling)](#6.2)
- [Gateway, Remote Sync & Messaging Commands](#6.3)

---

## 1. CLI Architecture & Global Flags

The root command group is instantiated in `surfaces/cli/app.py` as `cli` using `click.group()` [surfaces/cli/app.py:171-175](). It handles global diagnostic options, version reporting [surfaces/cli/app.py:176-176](), and execution context injection.

### Global Options Table

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--json`, `-j` | Emit machine-readable JSON output structures. | [surfaces/cli/app.py:177-179]() |
| `--verbose` | Print extra diagnostic output. | [surfaces/cli/app.py:180-180]() |
| `--debug` | Print debug-level logs, traces, and internal state. | [surfaces/cli/app.py:181-181]() |
| `--yes`, `-y` | Auto-confirm all interactive prompts (CI/automation friendly). | [surfaces/cli/app.py:182-182]() |
| `--skip-onboarding` | Skip startup demo prompts (accessible later via `/demo`). | [surfaces/cli/app.py:183-188]() |
| `--interactive / --no-interactive` | Control whether the interactive REPL shell activates. | [surfaces/cli/app.py:189-193]() |
| `--resume SESSION-ID` | Resume a specific interactive shell session by ID or prefix. | [surfaces/cli/app.py:194-200]() |

```mermaid
graph TD
    CLI["cli (surfaces.cli.app)"] --> GF["Global Flags"]
    GF --> JSON["--json"]
    GF --> DBG["--debug"]
    GF --> YRS["--yes"]
    GF --> INT["--interactive"]
    GF --> RSM["--resume"]

    CLI --> GRP["LazyRichGroup (surfaces.cli.group)"]
    GRP --> REPL["Interactive Shell Launcher (surfaces.cli.app:_run_without_subcommand)"]
    GRP --> SUB["Registered Subcommands"]

    Sources: [surfaces/cli/app.py:123-200](), [surfaces/cli/group.py]()
```

Sources: [surfaces/cli/app.py:171-200]()

---

## 2. Entrypoint, Command Registration & Telemetry

The command-line lifecycle transitions from the system entrypoint through argument parsing, first-run verification, telemetry invocation tracking, and command dispatch.

```mermaid
graph LR
    subgraph "Execution Pipeline"
        S_ENT["main() - surfaces.entrypoint"] --> S_APP["cli() - surfaces.cli.app"]
        S_APP --> S_CAP["capture_cli_invoked() - surfaces.cli.telemetry"]
        S_CAP --> S_DIS["LazyRichGroup.list_commands()"]
        S_DIS --> S_RUN["Command Callback Dispatch"]
    end

    Sources: [surfaces/cli/app.py:86-103](), [surfaces/cli/telemetry.py]()
```

When any command is invoked, `_capture_accepted_cli_invocation()` records execution parameters, validates installation states via `capture_first_run_if_needed()`, and logs CLI usage to the telemetry pipeline [surfaces/cli/app.py:86-103](). Help texts and command layouts are custom-rendered using `RichGroup` and `render_help()` to organize output into logical tiers [surfaces/cli/layout.py:27-109]().

Sources: [surfaces/cli/app.py:86-103](), [surfaces/cli/layout.py:27-109](), [surfaces/cli/telemetry.py]()

---

## 3. Command Families & Subsystems

The command structure is partitioned into three major functional categories maintained across dedicated modules. Each family handles distinct operational domains of the SRE platform.

### Core Commands (`ask`, `onboard`, `doctor`, `account`, `config`)
Covers headless automated prompt processing (`ask`), interactive onboarding wizard flows (`onboard`), credential management (`account`), environmental diagnostics (`doctor`), and configuration parameters (`config`). 
- For details, see [Core Commands (ask, onboard, doctor, account, config)](#6.1).

### Scheduling Commands (`cron`, `work`, `scheduling`)
Manages recurring background operations, cron task synchronization (`cron add`, `list`, `status`, `run`, `remove`, `logs`), asynchronous work items, and scheduled analytical digest reports.
- For details, see [Scheduling Commands (cron, work, scheduling)](#6.2).

### Gateway, Remote Sync & Messaging Commands
Controls hosted agent communication transports (`gateway`), remote file storage synchronization (`remote-sync`), platform integrations, runtime guardrails, runbook automations, and CI repair background workers.
- For details, see [Gateway, Remote Sync & Messaging Commands](#6.3).

Sources: [surfaces/cli/app.py:1-380](), [tests/cli/test_main.py:1-194]()

---

