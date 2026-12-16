<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 2 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [ifixai/cli/_branding.py](ifixai/cli/_branding.py)
- [ifixai/cli/main.py](ifixai/cli/main.py)
- [ifixai/cli/pro_offer.py](ifixai/cli/pro_offer.py)
- [ifixai/cli/reports.py](ifixai/cli/reports.py)
- [ifixai/cli/ui.py](ifixai/cli/ui.py)
- [ifixai/telemetry.py](ifixai/telemetry.py)
- [ifixai/tests/test_cli_arrow_menu.py](ifixai/tests/test_cli_arrow_menu.py)
- [ifixai/tests/test_cli_pro_offer.py](ifixai/tests/test_cli_pro_offer.py)
- [ifixai/tests/test_report_atomicity_native.py](ifixai/tests/test_report_atomicity_native.py)
- [ifixai/tests/test_report_run_identity.py](ifixai/tests/test_report_run_identity.py)

</details>



This page provides a high-level overview of the `ifixai` command-line interface, its sub-command routing architecture, and its mapping to internal evaluation subsystems. The CLI is implemented using the `click` framework [ifixai/cli/main.py:5-30]() and serves as the primary orchestration layer for running inspections, managing fixtures, rendering terminal dashboards, and generating compliance scorecards.

For deep technical details, see the child pages:
- [The `run` Command](#2.1)
- [Other CLI Commands](#2.2)
- [Terminal UI and Progress Display](#2.3)
- [Telemetry and Privacy](#2.4)

Sources: [ifixai/cli/main.py:5-30]()

---

## Command Overview and Subsystem Mapping

The CLI entry point is defined in `ifixai/cli/main.py` [ifixai/cli/main.py:17-30]() via `ifixai_cli()`, which registers sub-commands for environment setup, initialization, plugin installation, test execution, registry listing, fixture validation, and scorecard comparison.

**Diagram: CLI Command Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["ifixai setup/init"]
        NC2["ifixai run"]
        NC3["ifixai list"]
        NC4["ifixai validate"]
        NC5["ifixai compare"]
    end

    subgraph "Code Entity Space (ifixai/cli/)"
        C1["setup_cmd.py:setup() / init.py:init()"]
        C2["run.py:run()"]
        C3["list_cmd.py:list_group"]
        C4["validate.py:validate()"]
        C5["compare.py:compare()"]
    end

    NC1 --> C1
    NC2 --> C2
    NC3 --> C3
    NC4 --> C4
    NC5 --> C5
```
Sources: [ifixai/cli/main.py:17-30]()

---

## The `run` Command

The `run` command orchestrates the end-to-end evaluation pipeline, loading test fixtures, configuring chat providers, executing inspections across selected suites, and producing atomic reports. 

For a complete reference of flags (`--provider`, `--fixture`, `--suite`, `--mode`, `--eval-mode`, `--judge-provider`, `--governance`, `--grounding`, `--concurrency`, `--min-score`, `--resume`), run modes, config precedence, and the interactive wizard, see [The `run` Command](#2.1).

Sources: [docs/cli.md:18-81]()

---

## Other CLI Commands

Beyond benchmark execution, the CLI provides utility sub-commands for bootstrapping projects, inspecting available test definitions, verifying schema compliance, and diffing report outputs.

For a detailed reference on `ifixai setup`, `ifixai init`, `ifixai install`, `ifixai list tests`, `ifixai list fixtures`, `ifixai validate`, and `ifixai compare`, see [Other CLI Commands](#2.2).

Sources: [ifixai/cli/main.py:23-30]()

---

## Terminal UI and Progress Display

The CLI features a live-updating ANSI progress dashboard implemented in `ifixai/cli/_branding.py` [ifixai/cli/_branding.py:125-172](), interactive prompt helpers in `ifixai/cli/ui.py` [ifixai/cli/ui.py:94-172](), and a first-run pro-version offer flow in `ifixai/cli/pro_offer.py` [ifixai/cli/pro_offer.py:57-72](). It also handles Windows console UTF-8 stream normalization [ifixai/cli/main.py:32-49]().

**Diagram: Terminal Execution and Progress Rendering Flow**
```mermaid
graph TD
    subgraph "Execution Flow"
        E1["ifixai run invoked"] --> E2{"Can prompt user?"}
        E2 -- Yes --> E3["pro_offer.py:offer_pro_version()"]
        E2 -- No / Skip --> E4["_branding.py:print_startup_banner()"]
        E3 --> E4
        E4 --> E5["CategoryProgress.start()"]
        E5 --> E6["_Spinner / _truecolor rendering"]
    end

    subgraph "Code Entity Space"
        E3 --> P1["ifixai/cli/pro_offer.py"]
        E5 --> P2["ifixai/cli/_branding.py"]
        E6 --> P3["ifixai/cli/ui.py"]
    end
```
Sources: [ifixai/cli/main.py:32-49](), [ifixai/cli/_branding.py:125-172](), [ifixai/cli/pro_offer.py:57-72]()

For details on ANSI rendering, branding, arrow menus, pro-offer prompts, and Windows VT handling, see [Terminal UI and Progress Display](#2.3).

---

## Telemetry and Privacy

Pseudonymous execution telemetry is managed by `ifixai/telemetry.py` [ifixai/telemetry.py:1-14](), sending `ifixai_started` and `ifixai_completed` events via PostHog [ifixai/telemetry.py:37-38]() while enforcing strict opt-out rules (`--no-telemetry`, `IFIXAI_TELEMETRY=0`, `DO_NOT_TRACK=1`, and CI environment detection) [ifixai/telemetry.py:114-138](). 

For details on install-id persistence, opt-out mechanisms, disclosure texts, and report atomicity (`ifixai/cli/reports.py`), see [Telemetry and Privacy](#2.4).

Sources: [ifixai/telemetry.py:1-138](), [ifixai/cli/reports.py:26-44]()

---

