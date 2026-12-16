<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [scripts/install.sh](scripts/install.sh)

</details>



Overview of setup and first usage, linking to installation, configuration, and first-scan pages. Strix is an autonomous AI penetration-testing system designed to be developer-first, offering both an interactive TUI for manual exploration and a non-interactive mode for CI/CD integration [docs/index.mdx:6]().

For detailed information about specific setup steps, see the child pages:
- [Installation](#2.1) — Installation via `scripts/install.sh`, pipx/uv, PyInstaller binaries, Docker prerequisites, and sandbox image pulling.
- [Configuration](#2.2) — Settings schema (`STRIX_LLM`, `LLM_API_KEY`, context, runtime, telemetry, integrations), `~/.strix/cli-config.json` loader, and `validate_environment` startup checks [docs/advanced/configuration.mdx:1-143]().
- [Running Your First Scan](#2.3) — Walkthrough of `strix --target ...` for local code, repos, web apps and API specs, CLI arguments, run artifacts in `strix_runs/`, and `strix view`.

---

## Prerequisites and Initialization

Before running Strix, ensure your environment meets core prerequisites including running Docker and a valid LLM API key [README.md:76-79](). The initialization process validates environment variables via `validate_environment()` [strix/interface/environment.py:34]() and checks the Docker sandbox container image `ghcr.io/usestrix/strix-sandbox:1.3.0` [scripts/install.sh:7]().

### System Initialization Flow
```mermaid
graph TD
    User[""UserCommand""] -- "strix --target [T]" --> Main[""strix.interface.main.main()""]
    Main --> EnvVal[""strix.interface.environment.validate_environment()""]
    Main --> DockerCheck[""strix.interface.utils.check_docker_connection()""]
    
    subgraph "Code Entity Space"
        DockerCheck -- "Success" --> Runtime[""strix.runtime.docker_runtime.StrixDockerSandboxClient""]
        Runtime --> Container[""ghcr.io/usestrix/strix-sandbox:1.3.0""]
        Container --> Entrypoint[""docker-entrypoint.sh""]
    end

    subgraph "Agent Space"
        Entrypoint --> AgentLoop[""strix.agents.base.BaseAgent.agent_loop()""]
        AgentLoop --> Skills[""strix/skills/ registry""]
        AgentLoop --> ToolExec[""strix.tools.execute_tool()""]
    end

    AgentLoop --> Tracer[""strix.telemetry.tracer.Tracer""]
    Tracer --> Report[""penetration_test_report.md""]
```
Sources: [README.md:76-79](), [scripts/install.sh:7](), [scripts/install.sh:177-207](), [strix/interface/environment.py:34]()

---

## 2.1 Installation

Strix offers multiple installation mechanisms tailored to your environment, such as automated shell scripts (`scripts/install.sh`), package managers (`pipx`, `uv`), and PyInstaller precompiled binaries. The installation process checks dependencies like `tar` [scripts/install.sh:60-63]() and `unzip` [scripts/install.sh:67-70](), configures the binary directory at `~/.strix/bin` [scripts/install.sh:73](), and pulls the mandatory sandbox container image `ghcr.io/usestrix/strix-sandbox:1.3.0` [scripts/install.sh:7]().

For detailed installation instructions, environment preparation, and binary management, see [Installation](#2.1).

Sources: [README.md:80-108](), [scripts/install.sh:1-219]()

---

## 2.2 Configuration

Strix relies heavily on environment variables modeled via `Settings` and configuration parameters (`STRIX_LLM`, `LLM_API_KEY`, runtime options, and telemetry toggles) defined in configuration schemas [docs/advanced/configuration.mdx:6-125](). Startup checks are enforced by environment validation utilities which verify required variables such as `STRIX_LLM` and provider keys like `LLM_API_KEY` [docs/advanced/configuration.mdx:10-16]().

### Configuration and Validation Flow
```mermaid
graph LR
    Env[""Environment Variables""] --> Settings[""strix.config.settings.load_settings()""]
    Settings --> LlmSet[""strix.config.settings.LlmSettings""]
    Settings --> RuntimeSet[""strix.config.settings.RuntimeSettings""]
    Settings --> IntSet[""strix.config.settings.IntegrationSettings""]
    
    LlmSet --> ValEnv[""strix.interface.environment.validate_environment()""]
    IntSet --> ValEnv
    
    ValEnv -- "Missing Vars" --> Exit[""sys.exit(1)""]
    ValEnv -- "Valid" --> Run[""Scan Execution Pipeline""]
```
Sources: [docs/advanced/configuration.mdx:6-137]()

For detailed configuration schemas, validation checks, and provider setups, see [Configuration](#2.2).

Sources: [docs/advanced/configuration.mdx:1-143]()

---

## 2.3 Running Your First Scan

Once installed and configured, Strix accepts a variety of targets including local directories, remote Git repositories, live web applications, and OpenAPI/Postman specs [README.md:90-92](). 

### Target Mapping
```mermaid
graph CLI[""CLI Input""]
    CLI --> Args[""strix.interface.cli_args.parse_arguments()""]
    
    Args --> TargetInfo[""args.targets_info""]
    
    TargetInfo -- "Local Path" --> Local[""./app-directory""]
    TargetInfo -- "Git URL" --> Remote[""https://github.com/org/repo""]
    TargetInfo -- "Web URL" --> Web[""https://your-app.com""]
    
    Local --> Scan[""strix.core.runner.run_strix_scan()""]
    Remote --> Scan
    Web --> Scan
    
    Scan --> Agent[""strix.agents.strix_agent.StrixAgent""]
```
Sources: [README.md:90-95]()

Executing a scan provisions the workspace, invokes the agent graph, and saves run transcripts and vulnerability reports into `strix_runs/<run-name>` [README.md:95](). Results can subsequently be explored via the local web dashboard using `strix view`.

For a complete walkthrough of command-line arguments, headless execution, run artifacts, and dashboard viewing, see [Running Your First Scan](#2.3).

Sources: [README.md:80-96]()

---

