<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 1 AIScan Overview · fetched 2026-11-13 -->

# AIScan Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [audit/go.mod](audit/go.mod)
- [audit/go.sum](audit/go.sum)
- [docs/agent.md](docs/agent.md)
- [docs/reference.md](docs/reference.md)
- [docs/scan.md](docs/scan.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [web/static/.gitkeep](web/static/.gitkeep)

</details>



## Purpose and Scope

`aiscan` is a single-binary penetration testing framework combining autonomous Large Language Model (LLM) agents with deterministic security scanning engines, developed at `https://github.com/chainreactors/cyber-harness` [go.mod:1-3](), [README.md:3-4](). This page provides a high-level introduction to the platform, covering its three core operating modes—**Scan**, **Agent**, and **IOA**—the module topology, the definition of build profiles, and the cyber-audit independent distribution.

For detailed usage of the CLI, environment configuration, and configuration merging, see [Getting Started — CLI, Configuration, and Environment](#1.1). For deep details on build profiles, build tags, and the cyber-audit distribution, see [Build Profiles and Distribution](#1.2).

---

## Core Operational Modes and Module Topology

The `aiscan` platform serves as a bridge between natural language-driven autonomous task planning and deterministic cybersecurity scanning tools through a comprehensive unified architecture [README.md:21-22,122](). It supports three core operational modes:

1. **Scan Mode (`scan`)**: This runs a deterministic multi-stage pipeline connecting scanner engines in sequence — `gogo`, `spray`, `zombie`, and `neutron` — covering port discovery, web probing, weak credential testing, and template-based vulnerability verification without mandatory LLM usage [docs/scan.md:5-35](), [docs/reference.md:16](). Optional AI-enhanced validation and intelligence enrichment passes like `--verify`, `--sniper`, and `--deep` can be enabled [README.md:122]().
2. **Agent Mode (`agent`)**: An autonomous agent runtime loop that interprets natural language tasks, consults model outputs, invokes security tools, evaluates task progress, and manages multi-turn interactions [docs/agent.md:5-44](), [README.md:21-22]().
3. **IOA Mode (`ioa serve`)**: The Internet of Agents (IOA) framework, enabling distributed multi-agent coordination via shared message spaces and worker nodes for collaborative cybersecurity assessments [README_CN.md:104-106](), [docs/agent.md:70-73]().

### Diagram: Natural Language and Operational Modes to Core Code Entities

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NLScan["Deterministic Scan Request"]
        NLAgent["Autonomous Agent Task"]
        NLIOA["Distributed Collaboration"]
    end

    subgraph CmdEntrypoints ["Command Entrypoints"]
        CmdScan["cmd/aiscan/scan"]
        CmdAgent["cmd/aiscan/agent"]
        CmdIOA["cmd/aiscan/ioa"]
    end

    subgraph Code_Execution_Space ["Code Entity Space"]
        ScanPipeline["pkg/runner/pipeline (Scan Pipeline)"]
        AgentLoop["agent.Agent.runLoop (Agent Loop)"]
        IOAServer["github.com/chainreactors/ioa (IOA Server)"]
    end

    NLScan --> CmdScan --> ScanPipeline
    NLAgent --> CmdAgent --> AgentLoop
    NLIOA --> CmdIOA --> IOAServer
```

This mapping shows how user-facing natural language tasks and commands flow into their respective code implementations and runtimes.

*Sources:* `README.md`, `README_CN.md`, `docs/agent.md`, `docs/reference.md`

---

## 1.1 Getting Started — CLI, Configuration, and Environment

The single binary `aiscan` entrypoint dispatches subcommands using the Cobra CLI framework, supporting subcommands such as `scan`, `agent`, `web`, `ioa serve`, and others [docs/reference.md:11-32](). Configuration is merged following a strict priority order to resolve settings seamlessly:

1. **CLI flags** (highest precedence)
2. **Cyber environment variables** (`AISCAN_*`, `FOFA_KEY`, `HUNTER_API_KEY`, etc.)
3. **Configuration files** such as `aiscan.yaml` (lookups in current directory or binary directory)
4. **Protocol-specific environment variables** (`OPENAI_*`, `ANTHROPIC_*`) as fallbacks
5. **Compile-time defaults** (lowest precedence)

Configuration can specify LLM providers, API endpoints, proxy settings, scan and agent parameters, and features toggles [docs/reference.md:35-61](). The typical workflow is to run `aiscan init` to generate `~/.cyber/cyber.yaml`, then run agent or scan commands with appropriate subcommand flags.

For in-depth usage, environment setup, and configuration file layouts, see [Getting Started — CLI, Configuration, and Environment](#1.1).

*Sources:* `docs/reference.md`

---

## 1.2 Build Profiles and Distribution

The `aiscan` platform provides two primary build profiles controlled via Go build tags and environment variables, reflected in the official release binaries [README.md:44-45](), [/.goreleaser.yml:11-74]():

- **Standard Edition (`aiscan`, with `CGO_ENABLED=0`)**: A statically linked binary compiled with build tags like `forceposix`, `emptytemplates`, and `noembed` supporting the core deterministic scanners (`gogo`, `spray`, `zombie`, `neutron`, `proton`) plus the CLI and agent runtime. This build omits heavier dependencies such as SQLite, headless browsing, or passive recon [/.goreleaser.yml:11-38]().

- **Full Edition (`aiscan-full`, with `CGO_ENABLED=1`)**: Includes additional features such as SQLite-backed state storage, Playwright-based headless browser tooling, Katana web crawling, passive reconnaissance engines (FOFA, Hunter, Shodan), and the Web UI frontend for interactive analysis and visualization [README.md:45](), [/.goreleaser.yml:39-74]().

### Diagram: Build Profiles to Code Module Topology

```mermaid
graph TD
    subgraph Build_Profiles ["Build Profiles"]
        Standard["aiscan (CGO_ENABLED=0)"]
        Full["aiscan-full (CGO_ENABLED=1)"]
    end

    subgraph Build_Tags ["Build Tags & Configuration"]
        StdTags["forceposix, emptytemplates, noembed, osusergo, netgo"]
        FullTags["sqlite, re2_cgo, re2_static, full"]
    end

    subgraph Core_Modules ["Core Code Modules"]
        CoreEngines["core/, agent/, pkg/runner/"]
    end

    subgraph Full_Features ["Full Edition Features"]
        WebUI["pkg/web/, web/frontend/"]
        BrowserTools["tools/playwright/, github.com/projectdiscovery/katana"]
        PassiveRecon["tools/passive recon engines"]
    end

    Standard --> StdTags --> CoreEngines
    Full --> FullTags --> CoreEngines
    Full --> FullTags --> WebUI
    Full --> FullTags --> BrowserTools
    Full --> FullTags --> PassiveRecon
```

The build system supports cross-compilation via Zig and UPX compression, with tags controlling inclusion of SQLite, Playwright, and passive scanning. The cyber-audit distribution is a separate Go module focusing on model-led source and binary auditing [README.md:25-26](), [audit/go.mod:1-17]().

For comprehensive details on build tags, profiles, the cyber-audit distribution, and cross-compilation matrix, see [Build Profiles and Distribution](#1.2).

*Sources:* `.goreleaser.yml`, `README.md`, `audit/go.mod`

---

## Cyber-Audit Distribution

`cyber-audit` is an independent Go module specializing in source code and binary auditing powered by model-driven investigation combined with static analysis tools such as ripgrep, ast-grep, osv-scanner, and proton [audit/go.mod:1-16](), [README.md:25-26](). It supports interactive REPL sessions and one-shot audits exporting structured findings with provenance and validation according to the Open Knowledge Framework (OKF).

Its lifecycle handles toolchain initialization, session management, JSONL streaming of audit events, and report generation with evidence tracking and validation [audit/internal/app:1-120]().

---

## Links to Child Pages

For detailed descriptions and technical deep dives of the individual components introduced here, please see the following child pages:

- [Getting Started — CLI, Configuration, and Environment](#1.1) — Details on the binary entrypoint, subcommand and flag parsing, configuration file and environment variable precedence, LLM provider integration, and proxy settings.

- [Build Profiles and Distribution](#1.2) — Explanation of the standard vs. full binary profiles, build tags controlling feature sets, the runner binary, the record edition, and the cyber-audit independent distribution.

These child pages provide comprehensive, focused coverage of critical foundational elements supporting the AIScan platform.

---

# Summary Diagram: High-Level System Flow and Components

```mermaid
flowchart TD
    NLInput["Natural Language or Scan Request"]
    CLI["aiscan CLI"]
    Config["Config Resolution\n(CLI Flags > Env > Files)"]
    ModeChoice{"Mode Selection"}
    ScanCmd["cmd/aiscan/scan"]
    AgentCmd["cmd/aiscan/agent"]
    IOACmd["cmd/aiscan/ioa"]
    ScanPipeline["pkg/runner/pipeline\n(Scan Engines)"]
    AgentLoop["agent.Agent.runLoop\n(LLM Agent)"]
    IOAServer["github.com/chainreactors/ioa\n(IOA Server)"]
    BuildProfile{"Build Profile"}
    StandardBuild["Standard: aiscan\n(no CGO, core engines)"]
    FullBuild["Full: aiscan-full\n(CGO, UI, Browser)"]
    CyberAudit["cyber-audit\nIndependent Module"]

    NLInput --> CLI --> Config --> ModeChoice
    ModeChoice -->|scan| ScanCmd --> ScanPipeline
    ModeChoice -->|agent| AgentCmd --> AgentLoop
    ModeChoice -->|ioa serve| IOACmd --> IOAServer

    CLI --> BuildProfile
    BuildProfile --> StandardBuild
    BuildProfile --> FullBuild

    CLI -.-> CyberAudit
```

This diagram encapsulates the natural language input through CLI, configuration resolution, operational modes dispatch, and the build profiles shaping available capabilities.

*Sources:* `README.md`, `docs/agent.md`, `docs/scan.md`, `docs/reference.md`, `audit/go.mod`

---

# References

- `README.md:1-107` — General project overview, modes, and usage [README.md:1-107]()
- `docs/reference.md:1-213` — CLI commands, configuration, and parameters [docs/reference.md:1-213]()
- `docs/agent.md:1-77` — Agent mode usage and mechanics [docs/agent.md:1-76]()
- `.goreleaser.yml:11-74` — Build profiles and tag configuration [.goreleaser.yml:11-74]()
- `audit/go.mod:1-17` — Cyber-audit module [audit/go.mod:1-17]()

---

This concludes the high-level overview of the AIScan platform. For implementation details, developer workflows, and subsystem architectures, please consult the respective child pages linked above.

---

