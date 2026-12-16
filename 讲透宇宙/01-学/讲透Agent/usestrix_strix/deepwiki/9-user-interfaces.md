<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 9 User Interfaces · fetched 2026-11-13 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/utils.py](strix/interface/utils.py)

</details>





## Purpose and Scope

This page provides a high-level overview of the user interfaces provided by Strix, spanning headless terminal execution, interactive terminal dashboards, local web viewing, and managed cloud control planes. Strix caters to different execution environments and workflows through dedicated interface modules.

For detailed documentation, refer to the child pages:
- [Entrypoint and CLI Arguments](#9.1)
- [Non-Interactive CLI Mode](#9.2)
- [Interactive TUI](#9.3)
- [Local Viewer Dashboard](#9.4)
- [Managed Cloud CLI](#9.5)

---

## Interface Architecture Overview

Strix initiates all local interactions through the central entrypoint function `main()` in `strix/interface/main.py`, which parses arguments using `parse_arguments()`, validates environment settings via `validate_environment()`, warms up model connections, and routes execution to the appropriate interface modality based on user commands [strix/interface/main.py:1-48]().

Title: "Strix Interface Dispatch Architecture"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Entrypoint["CLI Entrypoint"]
        EnvironmentValidation["Environment & Docker Validation"]
        DispatchEngine["Interface Dispatcher"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        main["main() strix/interface/main.py:1"] --> parse_args["parse_arguments() strix/interface/cli_args.py:1"]
        parse_args --> env_check["validate_environment() strix/interface/environment.py:22"]
        env_check --> warmup["warm_up_llm() strix/interface/main.py:138"]
        warmup --> dispatch{"Dispatch Mode"}
        dispatch -- "CLI" --> run_cli["run_cli() strix/interface/cli.py:41"]
        dispatch -- "TUI" --> run_tui["run_tui() strix/interface/interactive.py:24"]
        dispatch -- "View" --> run_view["run_view() strix/interface/viewer/cli.py:31"]
    end

    Entrypoint --> main
    EnvironmentValidation --> env_check
    DispatchEngine --> dispatch
```

**Sources:** [strix/interface/main.py:1-48](), [strix/interface/interactive.py:24-40](), [strix/interface/cli.py:41](), [strix/interface/viewer/cli.py:31-76]()

---

## 9.1 Entrypoint and CLI Arguments

The CLI command dispatcher `main()` parses options using `parse_arguments()`, validates environment dependencies and Docker configuration via `check_docker_installed()`, performs preflight checks, and handles background update checks before initializing scans [strix/interface/main.py:16-51]().

For deep technical details, see [Entrypoint and CLI Arguments](#9.1).

**Sources:** [strix/interface/main.py:16-51]()

---

## 9.2 Non-Interactive CLI Mode

Headless execution is managed by `run_cli()` in `strix/interface/cli.py`. It renders real-time status updates via `rich.live.Live`, executes vulnerability callbacks to format findings using `format_vulnerability_report()`, and registers signal handlers (`SIGINT`, `SIGTERM`) for safe exit and resource cleanup [strix/interface/cli.py:41-164]().

For deep technical details, see [Non-Interactive CLI Mode](#9.2).

**Sources:** [strix/interface/cli.py:41-164](), [strix/interface/utils.py:61-105]()

---

## 9.3 Interactive TUI

The interactive TUI provides a rich dashboard built on the Bubble Tea framework and supervised via `GoTuiRuntime` [strix/interface/tui/runtime.py:65](). It bridges the Python execution engine with a reactive UI controller, visualizing agent hierarchies, real-time tool execution, threat models, and vulnerability panels with resume history support [strix/interface/interactive.py:24]().

For deep technical details, see [Interactive TUI](#9.3).

**Sources:** [strix/interface/interactive.py:24-40](), [strix/interface/tui/runtime.py:65-115]()

---

## 9.4 Local Viewer Dashboard

The local viewer dashboard (`strix view`) serves run artifacts directly from disk via a lightweight `ThreadingHTTPServer` backed by `_ViewerState` and bundled React static assets [strix/interface/viewer/cli.py:31-76](), [strix/interface/viewer/server.py:1-39](). It enables post-hoc or live inspection of transcripts, agent graphs, and vulnerability reports, as well as encrypted PDF report generation.

Title: "Local Viewer Server and Transcript Architecture"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ViewerCLI["Viewer CLI Request"]
        HTTPServer["HTTP Request Handler"]
        StateStore["On-Disk Run Artifacts"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        run_view["run_view() strix/interface/viewer/cli.py:31"] --> serve["serve() strix/interface/viewer/server.py:15"]
        serve --> viewerState["_ViewerState strix/interface/viewer/server.py:117"]
        viewerState --> makeHandler["_make_handler() strix/interface/viewer/server.py:147"]
        makeHandler --> transcript["build_run_state() strix/interface/viewer/transcript.py:17"]
        transcript --> diskReads["read_vulnerabilities() strix/interface/viewer/transcript.py:20"]
    end

    ViewerCLI --> run_view
    HTTPServer --> makeHandler
    StateStore --> diskReads
```

For deep technical details, see [Local Viewer Dashboard](#9.4).

**Sources:** [strix/interface/viewer/cli.py:31-76](), [strix/interface/viewer/server.py:1-146](), [strix/interface/viewer/transcript.py:17-21]()

---

## 9.5 Managed Cloud CLI

The `strix cloud` CLI subcommand group drives [app.strix.ai](https://app.strix.ai) remotely. It manages personal API tokens stored in configuration paths, workspace switching, scan orchestration, source archive uploads with SHA256 digest validation, idempotency checks, and billing/wallet management.

For deep technical details, see [Managed Cloud CLI](#9.5).

**Sources:** [strix/interface/main.py:62-70]()

---

## User Interface Ecosystem

Title: "Strix User Interface Ecosystem and Core Engine Integration"
```mermaid
flowchart TD
    subgraph InterfaceLayer["Interface Layer"]
        cli["run_cli() strix/interface/cli.py:41"]
        tui["run_tui() strix/interface/interactive.py:24"]
        viewer["serve() strix/interface/viewer/server.py:15"]
        cloud["strix cloud command"]
    end
    subgraph CoreEngine["Core Engine"]
        runner["run_strix_scan() strix/core/runner.py:17"]
        repState["ReportState strix/report/state.py:18"]
        sandbox["session_manager strix/runtime/session_manager.py:1"]
    end
    cli --> runner
    tui --> runner
    viewer -- "reads disk" --> repState
    cloud -- "HTTP API" --> cloudAPI["app.strix.ai"]
    runner --> repState
    runner --> sandbox
```

**Sources:** [strix/interface/cli.py:41](), [strix/interface/interactive.py:24-40](), [strix/interface/viewer/server.py:15](), [strix/core/runner.py:17](), [strix/report/state.py:18]()

---

