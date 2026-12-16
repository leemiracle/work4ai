<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 12 Cyber Audit — Source and Binary Auditing · fetched 2026-11-13 -->

# Cyber Audit — Source and Binary Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audit/README.md](audit/README.md)
- [audit/internal/app/app.go](audit/internal/app/app.go)
- [audit/internal/app/lifecycle_test.go](audit/internal/app/lifecycle_test.go)
- [audit/internal/app/output_contract_test.go](audit/internal/app/output_contract_test.go)
- [audit/internal/app/preflight_test.go](audit/internal/app/preflight_test.go)
- [audit/internal/app/report.go](audit/internal/app/report.go)
- [audit/internal/app/report_contract_test.go](audit/internal/app/report_contract_test.go)
- [audit/internal/app/startup_output_test.go](audit/internal/app/startup_output_test.go)
- [audit/internal/app/validation_test.go](audit/internal/app/validation_test.go)
- [audit/pkg/exts/audit/skills/report.md](audit/pkg/exts/audit/skills/report.md)
- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/aiscan/agent_transport.go](cmd/aiscan/agent_transport.go)
- [cmd/aiscan/mode_profile.go](cmd/aiscan/mode_profile.go)
- [pkg/config/tool_runtime_test.go](pkg/config/tool_runtime_test.go)
- [pkg/console/machine_output.go](pkg/console/machine_output.go)
- [pkg/console/machine_output_test.go](pkg/console/machine_output_test.go)
- [pkg/console/task.go](pkg/console/task.go)
- [tools/okf/empty_log_test.go](tools/okf/empty_log_test.go)
- [tools/okf/validate.go](tools/okf/validate.go)

</details>



The `cyber-audit` distribution provides a specialized, model-led approach to source code and binary auditing within the cyber-harness framework. It operates as an independent Go module, leveraging AI agents to investigate code and business logic, supported by a robust toolchain for static analysis, dependency advisories, and content leak detection. This page offers a high-level overview of its architecture, toolchain, report generation, and validation processes.

For detailed information on the application lifecycle and toolchain, refer to [Audit Application Lifecycle and Toolchain](#12.1). For specifics on report generation, validation, and skills, see [Audit Reports, Validation, and Skills](#12.2).

## Architecture Overview

The `cyber-audit` module integrates with the broader cyber-harness platform, focusing on a model-led auditing workflow. It orchestrates various external and built-in tools to perform comprehensive analysis. The core application logic resides in the `audit/internal/app` package, managing the audit session, tool execution, and report generation.

The audit process begins with `Run` [audit/internal/app/app.go:61-63]() function, which handles command-line arguments, configuration, and dispatches to specific audit functionalities like `validate` [audit/internal/app/app.go:66-75]() or the main audit run. It sets up the working directory, resolves the audit task, and initializes the toolchain manager.

```mermaid
graph TD
    A[cyber-audit CLI] --> B{Run Function audit/internal/app/app.go:61-63};
    B --> C{Parse Options};
    C --> D{Handle Help/Version};
    C --> E{Handle 'validate' Command audit/internal/app/app.go:66-75};
    C --> F{Handle Tool Commands};
    C --> G{Resolve Configuration};
    G --> H{Prepare Work Directory};
    H --> I{Resolve Audit Task};
    I --> J{Initialize Toolchain Manager audit/internal/app/app.go:134-137};
    J --> K{Ensure Tools};
    K --> L{Initialize Report audit/internal/app/app.go:149-152};
    L --> M{Create Audit Profile audit/internal/app/app.go:154-155};
    M --> N{Execute Audit Session};
```
Sources:
- [audit/internal/app/app.go:61-63]()
- [audit/internal/app/app.go:66-75]()
- [audit/internal/app/app.go:134-137]()
- [audit/internal/app/app.go:149-152]()
- [audit/internal/app/app.go:154-155]()

## Toolchain

The `cyber-audit` distribution relies on a specific set of tools for its auditing capabilities. These tools are managed by an Arsenal-based system, ensuring consistent versions and availability. The `toolchain.Manager` [audit/internal/app/app.go:134-137]() is responsible for checking, installing, and managing these tools.

The required tools include:

| Capability | Tool | Pinned Installation | Platforms |
|---|---|---|---|
| Text search, filtering, navigation hints | `ripgrep` (`rg`) | 15.2.0 | All six platforms |
| Structural patterns | `ast-grep` | 0.45.3 | All six platforms |
| Dependency advisories | `osv-scanner` | 2.6.0 | All six platforms |
| Content leaks | built-in `proton` | harness dependency and keys rules | All six platforms |
| Binary inspection and disassembly | `radare2` | 6.2.2 | Windows amd64 |
| Executable capabilities | `capa` | 9.4.0 | Windows/Linux amd64 |
| Static, stack and decoded strings | `floss` | 3.1.1 | Windows/Linux amd64 |

The `cyber-audit` binary can be built with embedded tools using `make audit ARSENAL_EMBED=1` [audit/README.md:16-17](), or configured to download them at runtime. Preflight checks ensure that necessary tools are present and correctly versioned, installing or repairing them via CRTM if needed [audit/README.md:124-132]().

For a detailed explanation of tool installation, preflight checks, and the `audit/internal/toolchain` bundle specification, see [Audit Application Lifecycle and Toolchain](#12.1).

Sources:
- [audit/README.md:113-122]()
- [audit/README.md:16-17]()
- [audit/README.md:124-132]()
- [audit/internal/app/app.go:134-137]()

## Report Generation

`cyber-audit` generates comprehensive reports that document the audit process, findings, and coverage. These reports are structured to facilitate review and validation, adhering to the Open Knowledge Foundation (OKF) validation standards. A `runReport` [audit/internal/app/report.go:21-38]() struct captures metadata about the audit run, including workspace, goal, Git revision, and tool statuses.

Key report files include:
- `run.json`: Contains metadata about the audit run, including Git provenance and tool versions [audit/pkg/exts/audit/skills/report.md:7-8]().
- `session.jsonl`: A stream of AOP events, enabling session resumption [audit/pkg/exts/audit/skills/report.md:9]().
- `coverage.json`: Details the scope of the audit, examined paths, excluded items, and the status of various checks [audit/pkg/exts/audit/skills/report.md:10-20]().
- `findings.json`: An array of identified security findings, each with an ID, title, status, severity, location, and evidence [audit/pkg/exts/audit/skills/report.md:33-35]().
- `index.md`: The final OKF summary, providing an overview of the audit, prioritized findings, and links to other report artifacts [audit/pkg/exts/audit/skills/report.md:46-48]().
- `log.md`: Records dated investigation decisions [audit/pkg/exts/audit/skills/report.md:49]().

The `newReport` function [audit/internal/app/report.go:75-121]() initializes the report directory and creates these initial files. Git information, such as revision and dirty status, is captured by `captureGit` [audit/internal/app/report.go:126-170]() to provide provenance for the audited codebase.

For an in-depth look at report structures, finding states, evidence management, and the report repair loop, refer to [Audit Reports, Validation, and Skills](#12.2).

Sources:
- [audit/internal/app/report.go:21-38]()
- [audit/internal/app/report.go:75-121]()
- [audit/internal/app/report.go:126-170]()
- [audit/pkg/exts/audit/skills/report.md:7-8]()
- [audit/pkg/exts/audit/skills/report.md:9]()
- [audit/pkg/exts/audit/skills/report.md:10-20]()
- [audit/pkg/exts/audit/skills/report.md:33-35]()
- [audit/pkg/exts/audit/skills/report.md:46-48]()
- [audit/pkg/exts/audit/skills/report.md:49]()

## OKF Validation

The `cyber-audit` system incorporates validation mechanisms to ensure the integrity and completeness of audit reports, adhering to the Open Knowledge Foundation (OKF) standards. The `validateReport` function [audit/internal/app/app.go:75]() performs read-only checks on coverage, findings, evidence paths, and the OKF structure.

The validation process checks for:
- Correctness of `coverage.json` and `findings.json` schemas and enum values [audit/pkg/exts/audit/skills/report.md:54-55]().
- Existence and validity of evidence paths [audit/pkg/exts/audit/skills/report.md:55]().
- Proper formatting and content of `index.md` and `log.md` [audit/pkg/exts/audit/skills/report.md:46-49]().

The `TaskValidation` struct [pkg/console/task.go:21-26]() in the `pkg/console` package defines how deliverables are checked before a session closes, including `MaxRepairRounds` [pkg/console/task.go:24]() for automated repair attempts. If validation fails, the system can return the issues to the model for repair, within a bounded number of rounds [pkg/console/task.go:137-162]().

```mermaid
graph TD
    A[Audit Session Completion] --> B{Report Finalization};
    B --> C{Validate Report audit/internal/app/report.go:176-177};
    C -- Success --> D[Report Status: Completed];
    C -- Failure --> E{TaskValidation Check pkg/console/task.go:23};
    E -- Failure --> F{Repair Round?};
    F -- Yes, < MaxRepairRounds --> G[Instruct Agent for Repair pkg/console/task.go:159-162];
    G --> H[Agent Attempts Repair];
    H --> C;
    F -- No, >= MaxRepairRounds --> I[Report Status: Incomplete/Failed];
    I --> J[TaskValidationError pkg/console/task.go:36-38];
```
Sources:
- [audit/internal/app/app.go:75]()
- [audit/internal/app/report.go:176-177]()
- [audit/pkg/exts/audit/skills/report.md:46-49]()
- [audit/pkg/exts/audit/skills/report.md:54-55]()
- [audit/pkg/exts/audit/skills/report.md:55]()
- [pkg/console/task.go:21-26]()
- [pkg/console/task.go:24]()
- [pkg/console/task.go:36-38]()
- [pkg/console/task.go:137-162]()

For a deeper dive into OKF validation, finding states, and the report repair loop, see [Audit Reports, Validation, and Skills](#12.2).

## Output Formats

`cyber-audit` supports various output formats for both one-shot runs and interactive sessions. The `--output-format` flag [audit/internal/app/app.go:49]() allows users to specify `text`, `json`, or `stream-json`.

- `text`: Human-readable output, typically for interactive use.
- `json`: A compact JSON result document, suitable for shell pipelines [pkg/console/machine_output.go:20-22]().
- `stream-json`: A canonical typed AOP event stream, providing detailed, machine-readable events as they occur [pkg/console/machine_output.go:20-22]().

Startup failures also produce machine-readable output in `json` or `stream-json` format, ensuring consistent error reporting even before a session ID is established [pkg/console/machine_output.go:73-89]().

Sources:
- [audit/internal/app/app.go:49]()
- [pkg/console/machine_output.go:20-22]()
- [pkg/console/machine_output.go:73-89]()

---

