<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 4 Security Scanning Tools · fetched 2026-11-13 -->

# Security Scanning Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/agent.md](docs/agent.md)
- [docs/reference.md](docs/reference.md)
- [docs/scan.md](docs/scan.md)
- [tools/scan/capability.go](tools/scan/capability.go)
- [tools/scan/collector.go](tools/scan/collector.go)
- [tools/scan/command.go](tools/scan/command.go)
- [tools/scan/command_test.go](tools/scan/command_test.go)
- [tools/scan/http_auth.go](tools/scan/http_auth.go)
- [tools/scan/pipeline/pipeline.go](tools/scan/pipeline/pipeline.go)
- [tools/scan/pipeline/pipeline_test.go](tools/scan/pipeline/pipeline_test.go)
- [tools/scan/report.go](tools/scan/report.go)

</details>



This page provides a high-level overview of the built-in security scanning tool suite within `aiscan`. It covers the scan pipeline, the individual scanner engines, and how they are integrated as pseudo-commands. For detailed information on each component, please refer to the linked child pages.

`aiscan` integrates various security scanning engines into a unified framework, allowing for both deterministic pipeline-driven scans and autonomous agent-driven assessments. These tools are exposed as pseudo-commands, enabling seamless interaction within the `aiscan` environment, whether through the CLI or via LLM agents.

## Scan Pipeline and Orchestration

The `scan` command orchestrates a multi-stage, event-driven pipeline that chains together various scanning capabilities. This pipeline automatically progresses from initial host and port discovery to web probing, weak credential testing, and proof-of-concept (POC) execution. It can operate without an LLM, providing a deterministic scanning workflow, but also supports AI-enhanced passes for result verification, vulnerability correlation, and dynamic testing. The pipeline emits structured output and artifacts, which can be further processed or reported.

For details, see [Scan Pipeline and Orchestration](#4.1).

### Scan Pipeline Overview

```mermaid
graph TD
    A["Input Targets"] --> B["gogo Port Discovery"]
    B -- "HTTP Services" --> C["spray Web Probing/Fingerprinting"]
    B -- "Authenticatable Services" --> D["zombie Weak Credential Testing"]
    C -- "Web Fingerprints" --> E["neutron POC Execution"]
    E -- "Vulnerability Findings" --> F["AI Verification (--verify)"]
    C -- "Discovered Fingerprints" --> G["AI Vulnerability Search (--sniper)"]
    C -- "Web Assets" --> H["AI Dynamic Testing (--deep)"]
    F --> I["Output Results"]
    G --> I
    H --> I
```

The `scan` command (`tools/scan/command.go` [tools/scan/command.go:22-29]()) serves as the pipeline orchestrator. It parses CLI flags to configure scan profiles such as `quick` or `full`, concurrency, AI passes (`--verify`, `--sniper`, `--deep`), and other parameters [tools/scan/command.go:31-57](). The pipeline is assembled by chaining capabilities—each representing a scanning stage—and is executed through the `pipeline` package which manages event routing, deduplication, and worker concurrency [tools/scan/pipeline/pipeline.go:55-161]().

This design enables each scanning capability to asynchronously process incoming events and emit new events for subsequent capabilities, forming a directed acyclic graph of scanning phases. The scan profile selects which capabilities are enabled and how resources such as threads are allocated. The pipeline also supports detailed event observation and tracing for debugging and telemetry.

Sources: [docs/scan.md:18-53](), [tools/scan/command.go:22-29](), [tools/scan/command.go:31-57](), [tools/scan/pipeline/pipeline.go:55-161]()

## Individual Scanner Engines

`aiscan` includes a suite of specialized scanner engines, each implementing distinct security testing tasks. These engines are exposed as pseudo-commands, enabling flexible invocation from the CLI or LLM-driven agents. The engines cover broad tasks such as network port scanning, web probing, credential brute forcing, POC template execution, sensitive data discovery, web crawling, passive reconnaissance, and external tool management.

For details, see [Individual Scanner Engines](#4.2).

### Scanner Engine Integration

```mermaid
graph TD
    subgraph "aiscan CLI / Agent"
        A["User Input / LLM Prompt"] --> B["CommandRegistry"]
    end

    subgraph "Pseudo-Commands"
        B --> C1["gogo"]
        B --> C2["spray"]
        B --> C3["zombie"]
        B --> C4["neutron"]
        B --> C5["proton"]
        B --> C6["katana"]
        B --> C7["passive"]
        B --> C8["arsenal"]
    end

    subgraph "Underlying Engine Implementations"
        C1 --> GOGO_ENGINE["github.com/chainreactors/gogo/v2/core.Runner"]
        C2 --> SPRAY_ENGINE["github.com/chainreactors/spray/pkg/core.Runner"]
        C3 --> ZOMBIE_ENGINE["github.com/chainreactors/zombie/pkg/core.Runner"]
        C4 --> NEUTRON_ENGINE["github.com/chainreactors/neutron/pkg/core.Runner"]
        C5 --> PROTON_ENGINE["github.com/chainreactors/proton/pkg/core.Runner"]
        C6 --> KATANA_ENGINE["github.com/projectdiscovery/katana/pkg/runner.Runner"]
        C7 --> PASSIVE_ENGINE["github.com/chainreactors/passive/pkg/core.Runner"]
        C8 --> ARSENAL_ENGINE["github.com/chainreactors/crtm/pkg/core.Runner"]
    end
```

The core CLI and agent interface routes user commands through a centralized `CommandRegistry` which dispatches to the respective pseudo-command implementations. Each pseudo-command is defined as a `Command` type wrapping that tool's engine, responsible for argument parsing, environment preparation, and execution.

For example, the `gogo` command is implemented in the `tools/gogo` package and calls into the `gogo` engine runner [tools/gogo/gogo.go:20-23](). Other commands follow the same pattern for their respective engines.

This modular setup allows independent development and extension of individual scanners, while providing a unified user interface and shared ecosystem services such as proxy integration, telemetry, and artifact management.

Sources: [docs/reference.md:14-28](), [README_CN.md:118](), [tools/gogo/gogo.go:20-23]()

## Curl Tool and HTTP Client

`aiscan` provides a pure-Go HTTP client tool named `curl` acting as a replacement for traditional curl, specialized for security scanning scenarios. It integrates seamlessly with the scanning framework, supporting features like browser naturalization headers for realistic requests, evidence-first artifact recording, ASCII wire tracing for protocol debugging, custom DNS resolve mappings, cookie jar management, proxy and egress routing, and TLS configuration.

This HTTP client underpins HTTP-related scanning engines, enabling consistent request generation, response handling, and traceability crucial for security assessments.

For details, see [Curl Tool and HTTP Client](#4.3).

---

These core subsystems compose the security scanning suite of `aiscan`. Together, they provide a flexible, event-driven pipeline for orchestrating multiple scanning engines, expose those engines as integrated pseudo-commands, and support advanced HTTP tooling tailored for security testing.

Explore the child pages below for in-depth information:

- [Scan Pipeline and Orchestration](#4.1)
- [Individual Scanner Engines](#4.2)
- [Curl Tool and HTTP Client](#4.3)

Sources: [docs/scan.md:18-53](), [tools/scan/command.go:22-57](), [tools/scan/pipeline/pipeline.go:55-161](), [docs/reference.md:14-28](), [README_CN.md:118](), [tools/gogo/gogo.go:20-23]()

---

