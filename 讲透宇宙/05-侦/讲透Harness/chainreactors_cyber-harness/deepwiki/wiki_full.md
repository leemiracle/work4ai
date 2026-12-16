# Page: AIScan Overview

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

# Page: Getting Started — CLI, Configuration, and Environment

# Getting Started — CLI, Configuration, and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cmd/aiscan/cli.go](cmd/aiscan/cli.go)
- [cmd/aiscan/cli_test.go](cmd/aiscan/cli_test.go)
- [cmd/aiscan/web_full.go](cmd/aiscan/web_full.go)
- [cmd/aiscan/web_full_test.go](cmd/aiscan/web_full_test.go)
- [docs/agent.md](docs/agent.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/reference.md](docs/reference.md)
- [docs/scan.md](docs/scan.md)
- [pkg/cli/configuration/commands_test.go](pkg/cli/configuration/commands_test.go)
- [pkg/config/config_gen.go](pkg/config/config_gen.go)
- [pkg/config/env.go](pkg/config/env.go)
- [pkg/config/option_defaults.go](pkg/config/option_defaults.go)
- [pkg/config/options.go](pkg/config/options.go)
- [pkg/config/provider_runtime.go](pkg/config/provider_runtime.go)
- [pkg/config/remote.go](pkg/config/remote.go)
- [pkg/config/remote_test.go](pkg/config/remote_test.go)
- [pkg/config/snapshot.go](pkg/config/snapshot.go)
- [pkg/config/snapshot_test.go](pkg/config/snapshot_test.go)
- [pkg/node/server_config_test.go](pkg/node/server_config_test.go)

</details>



---

## Purpose and Scope
This page covers the foundational initialization and configuration architecture of the `aiscan` platform. It details:

- The binary entrypoint of the `aiscan` CLI (`cmd/aiscan/cli.go`)
- Subcommand dispatch for commonly used verbs such as `scan`, `agent`, `web`, and `ioa serve`
- Configuration file loading and resolution (`cyber.yaml`)
- Environment variable precedence and namespacing (`CYBER_*`, `OPENAI_*`, `ANTHROPIC_*`)
- LLM provider setup including protocol/vendor alias handling
- Proxy configuration for scanner tool egress and LLM API communication
- The layered configuration merge pipeline: **CLI flags > environment variables > config file > defaults**

This page is a LEAF node in the documentation tree and focuses on the low-level implementation, data flow, and key functions/classes involved.

---

## 1. Binary Entrypoint and Subcommand Dispatch

The executable starts in the `cyber()` function (entrypoint) defined in `cmd/aiscan/cli.go`. It sets up a root context, installs signal handlers, and then calls `runCLI()` with the command-line arguments and standard IO streams [cmd/aiscan/cli.go:74-82]().

### CLI Parsing and Mode Dispatch

- `runCLI()` calls `parseCLIWithOutput()` which orchestrates command-line parsing using `go-flags`, applying different subcommand groups and extracting a structured `cfg.Option` config instance plus runtime mode (`cfg.RunMode`) [cmd/aiscan/cli.go:85-161]().

- The supported modes correspond to the main subcommands or invocation patterns:
  - **Agent** mode (`cfg.RunModeAgent`): Runs the natural-language agent loop or REPL [cmd/aiscan/cli.go:57-61]().
  - **Web** mode (`"web"` - special `runModeWeb` constant): Starts the web UI server including the embedded agent node [cmd/aiscan/cli.go:38-47](), [cmd/aiscan/web_full.go:37-165]() .
  - **Scanner** mode (`cfg.RunModeScanner`): Directly executes individual scanners (`gogo`, `spray`, `zombie`, etc.) or the aggregate `scan` pipeline [docs/reference.md:16-30]().
  - **IOA Serve** mode (`ioa serve`): Starts the IOA HTTP server node.
  - When no subcommand or help flag is given, CLI usage info is displayed.

- After parsing, `runCLI()` resolves the runtime configuration (described below), sets up logging, applies timeouts, then dispatches to the relevant runner function:

```mermaid
flowchart TD
  CLI["User CLI Invocation: aiscan <args>"] -->|parseCLIWithOutput| Parse["parseCLIWithOutput()"]
  Parse --> ParsedCLI["parsedCLI struct"]
  ParsedCLI -->|Determine Mode| Mode["cfg.RunMode"]
  Mode -->|Agent| AgentRun["runAgentTransport()"]
  Mode -->|Web| WebRun["serveWeb()"]
  Mode -->|Scanner| ScannerRun["runDirectScannerMode()"]
  Mode -->|IOA Serve| IOARun["runIOAServe()"]
```

---

## 2. Configuration File Resolution and Merging

### File Discovery and Loading

The configuration system uses layered YAML files loaded into a typed `cfg.Option` structure defined in `pkg/config/options.go` [pkg/config/options.go:15-37](). 

The resolution procedure is orchestrated by `LoadAndApplyConfig()` in `pkg/config/loader.go` which tries the following, in order:

1. Use an explicit config path passed via CLI `-c` (if any)
2. Try current working directory for `cyber.yaml`
3. Try the executable directory for `cyber.yaml`
4. Fall back to user config in `~/.cyber/cyber.yaml`

Only one current/project config file is loaded; project config overlays user config. This behavior is enforced inside `findDefaultConfigFile()` [pkg/config/loader.go:54-67]().

```go
func findDefaultConfigFile() string {
	if _, err := os.Stat(DefaultConfigName); err == nil {
		return DefaultConfigName
	}
	if exe, err := os.Executable(); err == nil {
		p := filepath.Join(filepath.Dir(exe), DefaultConfigName)
		if _, err := os.Stat(p); err == nil {
			return p
		}
	}
	return ""
}
```

### Configuration Merge Pipeline

The system merges configuration layers and applies explicit CLI options, environment variables, and defaults according to this precedence:

```
CLI Flags > CYBER_* Env Vars > Project Config File > User Config File > OPENAI_* / ANTHROPIC_* Env Vars > Compile-time Defaults
```

The merge involves selective field copying without overwriting explicitly set values, handled by `mergeOption()` [pkg/config/loader.go:92-93](). Resolution continues by loading and combining LLM provider profiles and extensions [pkg/config/env.go:37-93]().

```mermaid
flowchart TD
  CLIFlags["CLI Flags\n(cmd/aiscan/cli.go -> go-flags)"] --> Merge["LoadAndApplyConfig()\n(pkg/config/loader.go)"]
  EnvVars["Environment Variables\n(CYBER_*, OPENAI_*, ANTHROPIC_*)"] --> Merge
  ConfigFile["cyber.yaml Config File"] --> Merge
  Merge --> Defaults["ApplyDefaults()\n(pkg/config/option_defaults.go)"]
  Defaults --> Resolved["Final Resolved Option struct"]
```

---

## 3. Environment Variable Precedence and Namespace Rules

Environment variables are processed inside the resolution pipeline in `ResolveRuntimeConfig()` [pkg/config/env.go:13-93](). The code uses explicit tracking of which fields are set via CLI flags to avoid unwanted overwrites.

### Priority of Environment Variables

- **`CYBER_*` environment variables** (e.g. `CYBER_API_KEY`, `CYBER_BASE_URL`, `CYBER_MODEL`) have high precedence and intentionally override values in config files unless the same field is explicitly set by CLI flags [pkg/config/env.go:128-183]().

- **Provider-scoped fallback** environment variables `OPENAI_*` and `ANTHROPIC_*` serve only to supply missing values; they do not override explicit config or CLI options, to avoid clashes with other adjacent tooling environments (e.g., Claude, Anthropic apps) [pkg/config/env.go:140-180]().

- The LLM provider environment variables and configuration fields are carefully reconciled, with the priority order:

| Priority | Source                           | Behavior                                     |
| -------- | ------------------------------- | --------------------------------------------|
| 1        | CLI flags                       | Fully explicit overrides                      |
| 2        | `CYBER_*` environment variables | Strong override except CLI flags preserved   |
| 3        | Configuration file (`cyber.yaml`) | Base persistent config                        |
| 4        | `OPENAI_*`, `ANTHROPIC_*` env vars | Fallbacks to fill missing values only         |
| 5        | Compile-time defaults           | Applied if still unset                        |

---

## 4. LLM Provider Setup and Vendor Alias Resolution

LLM provider configuration supports multiple vendor aliases and protocols, defined in `pkg/config/provider.go`.

### Provider String Normalization and Protocol Selection

- `NormalizeProvider()` and `ProtocolOf()` functions map user-supplied LLM provider strings to standard protocol identifiers (`openai` or `anthropic`) [pkg/config/provider.go:5-83]().

- Vendor aliases support well-known OpenAI-compatible endpoints from third parties like Deepseek, Moonshot, Qwen, Groq, Ollama, and SiliconFlow.

- The mapping logic treats these aliases as `openai` protocol with vendor-specific base URLs, while telemetry and logs retain the original vendor name for clarity.

```mermaid
flowchart TD
  Input["User Config or CLI Provider String"] --> Norm["NormalizeProvider()"]
  Norm --> Proto["ProtocolOf()"]
  Proto --> AliasesCheck["Check vendorAliases map"]
  AliasesCheck --> BaseURL["Assign BaseURL for vendor"]
  BaseURL --> FinalConfig["Final LLM Provider Config"]
```

Examples of vendor aliases:

```go
var vendorAliases = map[string]string{
  "deepseek": "https://api.deepseek.com/v1",
  "moonshot": "https://api.moonshot.cn/v1",
  "qwen":     "https://dashscope.aliyuncs.com/compatible-mode/v1",
  "groq":     "https://api.groq.com/openai/v1",
  "ollama":   "http://localhost:11434/v1",
  "siliconflow": "https://api.siliconflow.com/v1",
}
```

---

## 5. Proxy Configuration and Routing

Proxy configuration is split between two main concerns:

- **Scanner Tool Proxy** — Scanner engines use a proxy set via `--proxy` flag or `cyberhub.proxy` config (string URI). Supported protocols:
  - `socks5://`
  - `trojan://`
  - `vless://`
  - `clash://` (supports subscription based load balancing)
  
  This allows scanner traffic egress to be routed and load-balanced appropriately [pkg/config/options.go:66-76](), [docs/reference.md:193-197]().

- **LLM API Proxy** — Configured with the `--llm-proxy` flag or `llm.proxy` config field, this HTTP/HTTPS proxy is used for outgoing requests to the LLM API endpoint, enabling environments behind firewalls or custom routing [pkg/config/options.go:39-50]().

### MITM Proxy Capture Flag

- The `--mitm` flag (default: enabled) enables proxying and recording of scanner traffic by the internal `ProxyHub` [pkg/config/options.go:67-70]().
- Setting `--mitm=false` disables man-in-the-middle interception, causing scanner traffic to flow through as a transparent relay without capture or inspection [docs/reference.md:176-177]().

---

# Summary Diagram: CLI to Runtime Configuration Flow

```mermaid
flowchart TD
  CLI["User Command Line Input"] --> ParseCLI["parseCLIWithOutput() (cmd/aiscan/cli.go)"]
  ParseCLI --> Parsed["parsedCLI (Mode + Option + Args)"]
  Parsed --> ConfigResolve["ResolveRuntimeConfig() (pkg/config/env.go)"]
  ConfigResolve --> LoadConfig["LoadAndApplyConfig() (pkg/config/loader.go)"]
  LoadConfig --> FindFile["findDefaultConfigFile() (project/user config)"]
  FindFile --> ConfigYAML["LoadConfig() reads cyber.yaml"]
  ConfigYAML --> Merge["mergeOption() overlays layers"]
  Merge --> EnvApply["applyEnvironment() applies env vars"]
  EnvApply --> DefaultsApply["ApplyDefaults() applies compile-time defaults"]
  DefaultsApply --> FinalConfig["Final resolved Option"]
  FinalConfig --> RunModeDispatch["Run appropriate mode (agent, scan, web, etc.)"]
```

---

# Summary Diagram: LLM Provider Setup and Environment Precedence

```mermaid
flowchart TD
  UserInput["User input (CLI flags)"] -->|Highest priority| ExplicitFlags["Explicit flags (e.g. --api-key, --model)"]
  ExplicitFlags --> MergeConfig["Merge with config file"]
  EnvCyber["CYBER_* environment vars"] --> MergeConfig
  MergeConfig --> FillFallbacks["Fill missing from OPENAI_*/ANTHROPIC_* env"]
  FillFallbacks --> Defaults["Compile-time default values"]
  Defaults --> FinalLLMConfig["Final LLMOptions struct"]

  subgraph LLM Provider Resolution
    FinalLLMConfig --> Normalize["NormalizeProvider()"]
    Normalize --> Protocol["ProtocolOf()"]
    Protocol --> AliasCheck["Check vendorAliases map for alias"]
    AliasCheck --> SetBaseURL["Assign BaseURL if alias"]
    SetBaseURL --> SelectedProvider["Selected LLM Provider"]
  end
```

---

## References to Key Files and Functions

| Area                            | File / Lines                                    |
| -------------------------------|------------------------------------------------|
| Binary Entrypoint and CLI       | `cmd/aiscan/cli.go:74-161`                     |
| CLI Parsing and Mode Dispatch   | `cmd/aiscan/cli.go:29-94`                      |
| Web Mode Serve                  | `cmd/aiscan/web_full.go:37-165`                |
| Configuration Structure         | `pkg/config/options.go:15-60`                   |
| Configuration Loader and Merge  | `pkg/config/loader.go:54-136`                   |
| Environment Variable Handling   | `pkg/config/env.go:11-93`                        |
| LLM Provider Normalization      | `pkg/config/provider.go:5-83`                    |
| Proxy and Traffic Options       | `pkg/config/options.go:66-76`                    |
| Command Reference               | `docs/reference.md:9-41`                         |

---

# Notes

- Agent mode supports different transports (local, web, stdio), with node mode deferring LLM config loading from server runtime config [pkg/config/env.go:31-73]().

- Configuration files are YAML; user config is normally `~/.cyber/cyber.yaml`, project config is `./cyber.yaml` or `.cyber/cyber.yaml` but no parent directory inheritance.

- LLM context window and max tokens can be set in config or via env flags, with complex fallback logic to support large context windows.

- The `web` command starts an HTTP server wrapping ConnectRPC and REST UI, includes an embedded agent node that runs in-proc connecting via websocket to the same process (loopback).

- Proxy URIs for scanner traffic can use complex schemes for integration with proxy subscription managers (Clash, Trojan).

- The agent's LLM credentials may come from environment, file, or server-downloaded config depending on usage context.

---

**Sources:**  
[cmd/aiscan/cli.go:1-187](), [cmd/aiscan/web_full.go:1-165](), [pkg/config/options.go:1-76](), [pkg/config/env.go:1-184](), [pkg/config/provider.go:1-83](), [docs/reference.md:9-41]()

---

# Page: Build Profiles and Distribution

# Build Profiles and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/native/sdk.sh](.github/native/sdk.sh)
- [.github/native/versions.env](.github/native/versions.env)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/go-release.yml](.github/workflows/go-release.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.github/workflows/scanner-regression.yml](.github/workflows/scanner-regression.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [cmd/aiscan/imports_default_test.go](cmd/aiscan/imports_default_test.go)
- [cmd/aiscan/imports_full_test.go](cmd/aiscan/imports_full_test.go)
- [cmd/aiscan/imports_record_full_test.go](cmd/aiscan/imports_record_full_test.go)
- [cmd/aiscan/manifest_test.go](cmd/aiscan/manifest_test.go)
- [cmd/aiscan/scanner_available_test.go](cmd/aiscan/scanner_available_test.go)
- [cmd/harness/process_test.go](cmd/harness/process_test.go)
- [docs/changelog.md](docs/changelog.md)
- [docs/record.md](docs/record.md)
- [docs/v1.0.0.md](docs/v1.0.0.md)
- [editions.env](editions.env)

</details>



This page explains the binary build profiles, distribution matrices, build-tag conditional compilation mechanisms, the runner binary, the record edition, and the standalone `cyber-audit` module in the `aiscan` codebase [.goreleaser.yml:1-91](), [.github/workflows/release-build.yml:1-209](), [docs/record.md:1-141]().

---

## 1. Standard vs. Full Build Profiles

The `aiscan` platform distributes two primary user-facing binary variants, alongside a specialized runner binary for tool execution and a native-enabled record edition:

| Binary Profile              | Entrypoint          | `CGO_ENABLED` | Included Capabilities & Features                                                                                               | Target Platforms                                             |
|-----------------------------|---------------------|---------------|-------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **`aiscan` (Standard)**      | `cmd/aiscan`        | `0`           | Core scan engines (`gogo`, `spray`, `zombie`, `neutron`, `proton`), agent loop, IOA, pure-Go tools (`curl`, `search`, `proxy`), no SQLite or browser components                                                         | Linux, macOS, Windows (amd64, arm64)                         |
| **`aiscan-full` (Full)**     | `cmd/aiscan`        | `0`           | Includes all standard capabilities plus Web UI (`pkg/web`), SQLite backend (`modernc.org/sqlite`), Playwright browser automation (`tools/playwright`), Katana web crawler (`tools/katana`), passive reconnaissance                                                                                          | Linux, macOS, Windows (amd64 only)                           |
| **`aiscan-record` (Record)** | `cmd/aiscan`        | `1`           | Full edition plus native desktop/window capture SDK (`pkg/exts/record`), with CGO and native FFmpeg/x264 components linked      | Linux amd64/arm64, Windows amd64 (supported platforms only) |
| **`runner`**                 | `cmd/runner`        | `0`           | Lightweight independent tool execution node designed as a minimal tag-free daemon, connecting to central AOP servers             | Linux, macOS, Windows (amd64, arm64)                         |

The `aiscan` and `aiscan-full` share the same entrypoint (`cmd/aiscan`), but are distinguished by build tags and linkage, while `aiscan-record` adds native capture capabilities requiring CGO. The `runner` binary (`cmd/runner`) is a separate executable specialized for tool execution node operation.

### Capability Inclusion Examples

- `aiscan` excludes heavy dependencies such as SQLite and browser automation.
- `aiscan-full` activates advanced capabilities gated behind build tags, including Web UI support and browser automation.
- `aiscan-record` compiles and links native C SDKs with CGO for recording features.

### Building and Conditions

- Both `aiscan` and `aiscan-full` are compiled with `CGO_ENABLED=0`, meaning no C toolchains are required.
- The record edition requires `CGO_ENABLED=1` due to native SDK linkage.
- The runner is a minimal executable for remote tool invocation, also built with pure Go CGO disabled.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CmdAiscan["cmd/aiscan/main.go"]
    CmdRunner["cmd/runner/main.go"]
    RecordExt["pkg/exts/record Extension"]
    FullImports["cmd/aiscan/imports_full.go"]
    CapabilityRegistry["core/capability Registry"]
    BuildConfig[".goreleaser.yml / Makefile / editions.env"]

    subnat["Natural Language Space"]
    StandardProfile["Standard aiscan"]
    FullProfile["Full aiscan-full"]
    RecordProfile["Record aiscan-record"]
    RunnerBinary["Runner Binary"]

    StandardProfile -->|Builds via| CmdAiscan
    FullProfile -->|Builds via with 'full' tag| CmdAiscan
    FullProfile -->|Imports| FullImports
    FullImports -->|Registers| CapabilityRegistry
    RecordProfile -->|Composes| FullProfile
    RecordProfile -->|Includes| RecordExt
    RunnerBinary -->|Builds via| CmdRunner
    BuildConfig --> CmdAiscan
    BuildConfig --> CmdRunner
    BuildConfig --> RecordExt
```
*Sources: [.goreleaser.yml:12-91](), [cmd/aiscan/imports_full.go:1-29](), [cmd/runner/main.go:1-122](), [docs/record.md:1-141]()*

---

## 2. Build Tags and Feature Availability

The capability inclusion and linking in aiscan's build targets are governed by explicit Go build tags combined in `editions.env` and used in CI and release workflows [.goreleaser.yml:20-67](), [.github/workflows/ci.yml:80-140]():

| Feature                 | Build Tag(s)                       | Included In                | Notes                                                                                       |
|-------------------------|----------------------------------|----------------------------|---------------------------------------------------------------------------------------------|
| Standard core scan tools | `standard` (implicit)             | `aiscan` (standard)        | Core scanners and tools: `gogo`, `spray`, `neutron`, `zombie`, `proton`, `curl`, `proxy`    |
| Full profile features    | `full`                           | `aiscan-full`              | Adds SQLite (`sqlite`), browser automation (`playwright`), web crawler (`katana`), passive recon (`passive`) |
| SQLite storage           | `sqlite`                         | `aiscan-full`              | Uses `modernc.org/sqlite` pure-Go bindings                                                |
| Playwright headless browser | `full`                        | `aiscan-full`              | Browser automation using Playwright, for advanced scanning tasks                            |
| Katana web crawler       | `full`                           | `aiscan-full`              | Web crawling tool dependency                                                             |
| Passive recon tools      | `full`                           | `aiscan-full`              | Passive reconnaissance and external service integration                                   |
| Recorder native SDK      | `record`                         | `aiscan-record`            | Requires CGO, links native FFmpeg/x264 SDK, provides desktop/window capture extensions     |
| Arsenal tools embedding  | `arsenal_embed`                  | Full and audit builds      | Embeds bundled tools as one binary                                                        |

The build tags are logically additive: `full` extends `standard`, and `record` extends `full` with native capture support.

```mermaid
graph TD
    BuildTags["Build Tags"] --> StandardTag["standard (default)"]
    BuildTags --> FullTag["full"]
    BuildTags --> SqliteTag["sqlite"]
    BuildTags --> RecordTag["record"]
    StandardTag -->|Includes| CoreTools["'gogo', 'neutron', 'spray', 'zombie', 'proton', 'curl'"]
    FullTag -->|Includes| BrowserTools["tools/playwright", "tools/katana", "passive"]
    FullTag -->|Depends on| SqliteTag
    RecordTag -->|Includes| NativeRecordSDK["pkg/exts/record + CGO native SDK"]
    ArsenalEmbed -->|Applies to| FullTag
    ArsenalEmbed -->|Applies to| AuditTag["cyber-audit"]
```
*Sources: [.goreleaser.yml:30-91](), [docs/record.md:57-87](), [.github/workflows/ci.yml:80-140](), [Makefile:49-86](), [cmd/aiscan/imports_full_test.go:1-29](), [cmd/aiscan/imports_default_test.go:1-33]()*


---

## 3. The `runner` Binary (`cmd/runner`)

The `runner` binary is a lightweight, standalone daemon for executing tools on remote nodes. It maintains an AOP WebSocket connection to a central controller, enabling distributed tool invocation without the full aiscan runtime [cmd/runner/main.go:42-122](), [internal/repositorytest/architecture_test.go:55-75]().

### Runner Initialization and Execution Flow

```mermaid
sequenceDiagram
    participant Main as cmd/runner/main.go
    participant Config as runner.ResolveRuntimeConfig
    participant App as runner.NewApp
    participant Node as node.RunToolNode
    participant Server as AOP Server

    Main->>Config: Load runtime config
    Config-->>Main: Config struct
    Main->>App: Initialize runner app (ToolsEnabled: true)
    App-->>Main: Runner application structure with Commands & EventBus
    Main->>Node: Start tool node with config & registry
    Node->>Server: Connect WebSocket (AgentHello)
    Server-->>Node: Accept & multiplex namespaces
    Node->>Node: Serve tool command executions & terminal events
```

- `runner.NewApp` constructs the minimal runtime environment with tool and command registries, an event bus, and file audit engine.
- `node.RunToolNode` connects to the AOP server with WebSocket, establishing namespaces for handling tool calls and command execution.
- It supports multiplexed namespaces for file, exec, PTY, command, and traffic operations, enabling interactive remote execution with PTY support.

The runner binary is deliberately stripped of complex extensions such as scanning or agent loop logic to remain lightweight and portable.

*Sources: [cmd/runner/main.go:40-120](), [internal/repositorytest/architecture_test.go:55-75]()*

---

## 4. Record Edition with Native SDK (`aiscan-record`)

The `aiscan-record` edition extends the full build with native desktop and window capture capabilities requiring CGO and prebuilt native SDKs as detailed in `docs/record.md` [docs/record.md:1-141]().

- Supports PNG screenshots and H.264/MP4 recordings on:
  - Windows amd64
  - Linux amd64 and arm64 (X11)
- Not supported on macOS or Windows arm64.
- Depends on a custom prebuilt FFmpeg/x264 SDK published by `chainreactors/native`, which is fetched and verified automatically during build via Makefile targets (`make record-native`, `make record`) and `.github/native/sdk.sh` [Makefile:98-130](), [.github/native/versions.env:1-15]().

**Build Process Highlights:**

- The native SDK archive is downloaded and validated against SHA-256 and manifest metadata.
- The CGO environment is configured to link to the extracted native library.
- The build fails on unsupported platforms or without a proper C toolchain.
- The recorder binaries have a size-constrained static FFmpeg build with minimal codec support.

This edition is ideal for advanced users or SDK developers requiring screen recording as part of automated testing or manual security operations.

*Sources: [docs/record.md:1-141](), [Makefile:98-130](), [.github/native/versions.env:1-15]()*

---

## 5. The `cyber-audit` Distribution

`cyber-audit` is a source and binary auditing distribution implemented as an independent Go module located in the `audit` directory. It provides a model-led audit toolchain combining content search (ripgrep), AST-based grep (`ast-grep`), OSV scanning, binary disassembly (radare2, capa, floss), and custom scanning primitives [docs/changelog.md:7-39; 12-15](), [.goreleaser.yml:70-91]().

- It is built separately from aiscan with `CGO_ENABLED=0` and the build tag `arsenal_embed`.
- The module compiles a standalone binary to audit code and binaries, producing detailed reports and supporting session recovery.
- It embeds a curated set of external tools via Arsenal bundles, which can be included or optionally deferred.
- Continuous delivery pipelines treat `cyber-audit` similarly to aiscan editions, with cross-platform release artifacts published for Linux, macOS, and Windows.

```mermaid
graph TD
    CyberAudit["cyber-audit module"]
    ArsenalSpec["Audit Arsenal Config"]
    ExternalTools["ripgrep, ast-grep, osv-scanner, proton, radare2, capa, floss"]
    AuditCmd["audit/cmd/cyber-audit/main.go"]
    BuildEnv["GORELEASER with arsenal_embed tag"]
    AuditReports["JSON reports, OKF validation"]
    CIWorkflow["GitHub Actions / Release Workflow"]

    AuditCmd --> CyberAudit
    CyberAudit --> ArsenalSpec
    ArsenalSpec --> ExternalTools
    BuildEnv --> CyberAudit
    CyberAudit --> AuditReports
    CIWorkflow --> BuildEnv
```

*Sources: [docs/changelog.md:7-39, 34-37](), [.goreleaser.yml:70-91](), [audit/cmd/cyber-audit/main.go:1-26]()*

---

## 6. Build and Release Automation

The full release cycle and binary build matrix are managed via:

- GitHub Actions workflows (`.github/workflows/ci.yml`, `.github/workflows/release-build.yml`)
- GoReleaser build definitions (`.goreleaser.yml`)

### Key Points:

- The `editions.env` file is the canonical source of truth for edition build tags applied both in Makefile and CI environments.
- Official releases produce ZIP archives for all platforms and architectures for:
  - `aiscan` (standard)
  - `aiscan-full`
  - `cyber-audit`
- The binaries are built with reproducible flags (`-trimpath`, `-buildvcs=false`) and version injection.
- UPX compression is applied to Windows and Linux binaries post-build.
- Smoke tests execute `--version` and minimal self-checks to verify build integrity.
- The CI enforces dependency and architecture correctness, including no unintended linkage to native CSTX and ensuring CGO settings match the edition profile.

*Sources: [.github/workflows/ci.yml:80-140](), [.github/workflows/release-build.yml:1-209](), [.goreleaser.yml:1-91](), [Makefile:49-131]()*


---

# Summary

This `aiscan` codebase provides flexible build profiles tuned to different deployment needs:

- **Standard build (`aiscan`)**: Lightweight, pure-Go, suitable for general scanning without browser dependencies.
- **Full build (`aiscan-full`)**: Adds UI, browser automation, advanced tools with SQLite in pure Go.
- **Record build (`aiscan-record`)**: Full capabilities plus native screen capture requiring CGO and external SDK.
- **Runner (`cmd/runner`)**: Minimal remote tool executor running without feature flags.

Feature availability is strictly controlled by build tags, ensuring minimal dependencies in standard builds, and gating heavier or native features to full and record editions. The `cyber-audit` standalone distribution exemplifies modular design for specialized source and binary auditing with embedded external tooling.

These profiles are orchestrated in CI and release workflows for cross-architecture, multi-OS packaging with strict reproducibility and integrity guarantees.

---

*Sources:*

- [.goreleaser.yml:1-91]()
- [.github/workflows/release-build.yml:1-209]()
- [.github/workflows/ci.yml:80-140]()
- [cmd/aiscan/imports_full.go:1-29]()
- [cmd/aiscan/imports_default.go:1-34]()
- [cmd/runner/main.go:40-122]()
- [docs/record.md:1-141]()
- [.github/native/versions.env:1-15]()
- [docs/changelog.md:7-39, 34-37]()
- [Makefile:49-131]()
- [internal/repositorytest/architecture_test.go:55-75]()
- [audit/cmd/cyber-audit/main.go:1-26]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [agent/session/resource_test.go](agent/session/resource_test.go)
- [audit/go.mod](audit/go.mod)
- [audit/go.sum](audit/go.sum)
- [cmd/agent/main_test.go](cmd/agent/main_test.go)
- [core/eventbus/README.md](core/eventbus/README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/development.md](docs/development.md)
- [examples/session/main.go](examples/session/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/exts/README.md](pkg/exts/README.md)
- [pkg/harness/harness.go](pkg/harness/harness.go)
- [pkg/harness/harness_test.go](pkg/harness/harness_test.go)
- [web/static/.gitkeep](web/static/.gitkeep)

</details>



## Purpose and Scope

This page provides a high-level overview of the core architectural layering of the `aiscan` platform within the `cyber-harness` codebase. It describes the well-defined layered structure, the strict unidirectional import relationships enforced between packages, the extension composition lifecycle model, and links to detailed child pages covering each major subsystem.

The architecture enables clean separation of concerns from protocol handling (`aop`) up through the runtime agent loop and tools, ensuring modularity, testability, and extensibility.

```
aop (protocol layer) → core (shared libs) → agent (LLM loop) → pkg (runtime services) → tools (capabilities) → cmd (entrypoints)
```

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47]()

---

## 1. Layered Architecture Topology

The codebase is organized into a layered stack with strict import directions: lower-level packages may be imported by higher levels but not vice versa.

- **`aop` — Agent Operations Protocol Layer:** Defines protobuf messages, envelope wire format, and namespace multiplexing routing with zero dependencies on higher-level packages.
- **`core` — Shared Libraries and Infrastructure:** Provides foundational libraries such as event bus, telemetry, resource lifecycle, process management, and capability abstractions. Does not depend on `agent`, `tools`, or `cmd`.
- **`agent` — Agent Loop and LLM Integration:** Implements the core `Agent` struct with run loop logic, conversation state, multi-turn input handling, model provider integrations (OpenAI, Anthropic).
- **`pkg` — Runtime Services and Composition Roots:** Hosts composition helpers like `harness` for assembly of extensions, the session runtime, and higher-order orchestration.
- **`tools` — Domain-Specific Capabilities:** Implements concrete tools and command executors (e.g. BashTool, file scanning, browser automation).
- **`cmd` — Entrypoints and Products:** Contains CLI binaries such as `aiscan` and `agent` that configure and bootstrap the system.

### Layer Topology and Key Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Entrypoints["CLI / Entrypoints"]
        RuntimeServices["Runtime Services"]
        AgentLoop["Agent Loop / LLM Integration"]
        Capabilities["Tools / Capabilities"]
        SharedLibraries["Core Shared Libraries"]
        ProtocolLayer["AOP Protocol Layer"]
    end

    subgraph CodeEntities["Code Entity Space"]
        CmdPkg["cmd/aiscan/main.go"]
        PkgHarness["pkg/harness/harness.go"]
        AgentPkg["agent/loop.go"]
        ToolsPkg["tools/"]
        CorePkg["core/eventbus/, core/telemetry/, core/tool/"]
        AopPkg["aop/envelope.go, aop/namespace.go"]
    end

    Entrypoints --> CmdPkg
    RuntimeServices --> PkgHarness
    AgentLoop --> AgentPkg
    Capabilities --> ToolsPkg
    SharedLibraries --> CorePkg
    ProtocolLayer --> AopPkg
```

This layered structure clarifies ownership and dependencies, making the system modular and scalable.

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47](), `pkg/harness/harness.go:10-130` [pkg/harness/harness.go:10-130]()

---

## 2. Unidirectional Import Governance and Boundaries

The repository includes automated architecture tests that enforce strict import rules between layers to prevent cyclic dependencies and preserve clean boundaries:

- The **`core`** package cannot import `agent`, `tools`, or `cmd`.
- The **`agent`** package cannot import `tools` or `cmd`.
- The **`aop`** (protocol) layer is completely isolated and must not depend on any runtime package in `agent`, `core`, `pkg`, `tools`, or `cmd`.

This import governance is validated by the test functions `TestLayerImportsAreUnidirectional` and `TestAOPProtocolLayerHasNoRuntimeDependencies` in the internal test suite.

### Import Governance Flow

```mermaid
graph LR
    subgraph Governance["Import Rules Enforcement"]
        TestUnidirectional["TestLayerImportsAreUnidirectional"]
        TestAOPIsolation["TestAOPProtocolLayerHasNoRuntimeDependencies"]
    end

    subgraph Layers["Architecture Layers"]
        Cmd["cmd Entrypoints"] --> Pkg["pkg Runtime Services"]
        Pkg --> Agent["agent Loop & Provider"]
        Pkg --> Tools["tools Capabilities"]
        Agent --> Core["core Shared Libraries"]
        Tools --> Core
        Core --> Aop["aop Protocol Layer"]
    end

    TestUnidirectional -.-> Layers
    TestAOPIsolation -.-> Aop
```

This layered governance prevents accidental dependency reversal and enables independent evolution of protocol, core infrastructure, and runtime logic.

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47]()

---

## 3. Extension Composition Model and Lifecycle

The `pkg/harness` package is the primary composition root that assembles the full runtime graph by loading ordered extensions. Each extension provides capabilities (tools, commands, providers, runtime resources) or borrows shared services.

- Extensions are composed linearly, with earlier extensions declaring capability **points** and later extensions contributing or borrowing implementations.
- The lifecycle follows **Scope → Set → Load → Close**, with explicit loading order and rollback on failure.
- Capability contributions are strongly typed and owned by the providing extension.
- Extensions are used to compose product profiles — for example `cmd/aiscan` orchestrates the full scanner product by combining extensions providing scanning, IOA, Web UI, and tooling capabilities.

The `Harness` struct in `pkg/harness/harness.go` owns the extension set and its published capabilities such as `Agent Runtime`, `Tool Executor`, `Command Executor`, `Process Manager`, and event streams. Its `Load` and `Close` methods manage the lifecycle of all installed capabilities.

### Extension Contribution and Borrowing Model

```mermaid
graph TD
    ExtLoader["Extension Loader"] --> ExtSet["extension.Set (Composition Graph)"]
    ExtSet -->|Provides| Capabilities["Typed Capability Points"]
    ExtSet -->|Borrows| SharedServices["Shared Resources (Provider, Events, Process)"]

    Capabilities -->|Used by| Runtime["Agent Runtime / Session"]
    Capabilities -->|Used by| CommandExec["Command Executor / Tools"]
```

Product profiles and use cases assemble distinct sets of extensions to tailor capabilities and dependence closure.

Sources: `pkg/harness/harness.go:20-130` [pkg/harness/harness.go:20-130](), `pkg/exts/README.md:1-67` [pkg/exts/README.md:1-66]()

---

## 4. Major Subsystems and Linked Documentation

This page serves as a gateway to in-depth child pages focusing on each major architectural subsystem:

| Subsystem | Description | Link |
|-----------|-------------|------|
| AOP — Agent Operations Protocol | Envelope format, namespace multiplexing, protobuf schemas, event streaming, sub-namespaces like `traffic`, `file`, `exec`, `pty`, `tool`. | [AOP — Agent Operations Protocol](#2.1) |
| Agent Loop and LLM Integration | `Agent` struct, conversation loop, inbox scheduling, context window, tool calls, retry logic, provider abstractions (OpenAI, Anthropic), sub-agent delegation. | [Agent Loop and LLM Integration](#2.2) |
| Extension Composition and Harness Lifecycle | Extension lifecycle, Scope/Set/Load/Close model, resource points, contribution/borrowing patterns, linear ordering, rollback, close draining semantics. | [Extension Composition and Harness Lifecycle](#2.3) |
| Event Bus and Telemetry | Typed event bus for AOP events, subscription and emission patterns, telemetry logging, startup diagnostics, panic recovery. | [Event Bus and Telemetry](#2.4) |

These pages provide detailed architectural insights, code walk-throughs, and design rationales to equip developers with comprehensive system understanding.

Sources: `pkg/runner/app.go:29-80` [pkg/runner/app.go:29-80](), `pkg/commands/factory.go:88-108` [pkg/commands/factory.go:88-108](), `docs/architecture.md:1-109` [docs/architecture.md:1-108]()

---

## Summary Diagram: Bridging Natural Language and Code Entities

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Concepts"]
        Host["Host (CLI, Web, Embedded)"]
        Composition["Extension Composition & Lifecycle"]
        Runtime["Agent Loop & Session Runtime"]
        Tools["Tools & Capabilities"]
        Protocol["AOP Protocol Layer"]
    end

    subgraph CodeEntities["Codebase Code Entities"]
        CmdMain["cmd/aiscan/main.go"]
        Harness["pkg/harness/harness.go (Harness struct)"]
        AgentLoop["agent/loop.go (Agent & Session)"]
        ToolsPkg["tools/ (Tool Implementations)"]
        CoreLib["core/ (Eventbus, Telemetry, Proc)"]
        AopPkg["aop/ (Envelope, NamespaceMux)"]
    end

    Host --> CmdMain
    CmdMain --> Harness
    Harness --> AgentLoop
    Harness --> ToolsPkg
    AgentLoop --> CoreLib
    ToolsPkg --> CoreLib
    CoreLib --> AopPkg
    Protocol --> AopPkg
```

This diagram connects user-facing concepts to tangible code entities, showing how each responsibility maps to specific packages and files.

---

This completes the high-level architectural overview of the `cyber-harness` codebase's core layered design, import governance, extension composition, and key subsystems.

For detailed technical deep dives, follow the child pages linked in section 4.

# References

- `internal/repositorytest/architecture_test.go:23-47`  
- `pkg/harness/harness.go:10-130`  
- `pkg/exts/README.md:1-67`  
- `pkg/runner/app.go:29-80`  
- `pkg/commands/factory.go:88-108`  
- `docs/architecture.md:1-109`

---

# Page: AOP — Agent Operations Protocol

# AOP — Agent Operations Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/session/protocol.go](agent/session/protocol.go)
- [aop/binding.go](aop/binding.go)
- [aop/file/protocol.pb.go](aop/file/protocol.pb.go)
- [core/namespaces/registry.go](core/namespaces/registry.go)
- [core/namespaces/registry_test.go](core/namespaces/registry_test.go)
- [docs/api.md](docs/api.md)
- [docs/api/README.md](docs/api/README.md)
- [docs/protocol-architecture.md](docs/protocol-architecture.md)
- [pkg/exts/cstx/extension.go](pkg/exts/cstx/extension.go)
- [pkg/exts/cstx/extension_test.go](pkg/exts/cstx/extension_test.go)
- [pkg/exts/observe/extension.go](pkg/exts/observe/extension.go)
- [pkg/exts/pty/extension.go](pkg/exts/pty/extension.go)
- [pkg/exts/pty/router.go](pkg/exts/pty/router.go)
- [pkg/exts/pty/router_test.go](pkg/exts/pty/router_test.go)
- [pkg/web/api/artifact_test.go](pkg/web/api/artifact_test.go)

</details>



## Purpose and Scope

The Agent Operations Protocol (AOP) forms the core communication and multiplexing layer of the `aiscan` ecosystem. It defines how remote agents, tool nodes, and the control plane communicate through a bidirectional, structured protocol over persistent transports like WebSocket. AOP provides the essential mechanisms of envelope encapsulation, namespace-based routing (`NamespaceMux`), protobuf-based messaging with rich domain sub-namespaces (`traffic`, `file`, `exec`, `pty`, `sco`, `tool`), real-time event streaming, delivery cursors for event replay, and lifecycle management of namespace handlers.

This protocol is the foundation for live agent sessions, tool invocation tracking, proxy traffic ingestion, file operations, and terminal multiplexing — enabling an extensible and robust architecture to orchestrate security scanning and autonomous agent tooling.

Sources: `[pkg/node/proto_connection.go:37-118]()`, `[pkg/node/toolnode.go:27-51]()`


---

## 1. Wire Format and Envelope Architecture

AOP messages flow as a sequence of `aop.Envelope` frames encapsulated inside a persistent transport, commonly WebSocket. Each envelope carries a protobuf message in its payload and supports request-reply correlation with fields for `id`, `reply_to`, and event replay via `delivery_cursor`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        WS["webSocketEnvelopeStream"]
        Env["aop.Envelope"]
        Dial["dialProtoWebSocket"]
        Serve["serveAgentConnection"]
    end

    subnl["Natural Language Space"]
        Client["Remote Tool Node"] -->|WebSocket Dial| Dial
        Dial -->|Read/Write Frames| WS
        WS -->|Unmarshal Binary / JSON| Env
        Env -->|Dispatch to Handlers| Serve
    end

    style WS fill:#fff,stroke:#000,stroke-width:1px
    style Env fill:#fff,stroke:#000,stroke-width:1px
    style Dial fill:#fff,stroke:#000,stroke-width:1px
    style Serve fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 1: AOP Wire Protocol and Connection Lifecycle Bridge*

### Key Implementation Details

- **Envelope Format**: Defined as `aop.Envelope` containing:
  - `id`: Unique request ID (client-generated).
  - `reply_to`: ID of the request this envelope responds to.
  - `delivery_cursor`: Used for event replay, marking persisted event sequence positions.
  - `payload`: `google.protobuf.Any` housing namespace-specific protobuf messages.

- **Transport Layer**: `webSocketEnvelopeStream` wraps a `*websocket.Conn`, optionally toggling between protobuf binary and ProtoJSON encoding based on `cc.JSONFrames` flag, transparently handling serialization (`[pkg/node/proto_connection.go:82-117]()`).

- **Heartbeat**: Background ping/pong frames prevent idle connection timeouts (configured as 30 seconds ping period and 90 seconds pong wait) (`[pkg/node/proto_connection.go:43-78]()`).

- **Envelope ID Generation**: Uses timestamp nanoseconds plus an atomic counter for monotonic unique IDs (`[pkg/node/proto_connection.go:187-191]()`).

Overall, this layer cleanly abstracts message framing and delivery over WebSocket, enabling multiplexing and eventual reliable event replay.

Sources: `[pkg/node/proto_connection.go:37-191]()`

---

## 2. NamespaceMux Routing and Handler Pattern

The AOP core employs a powerful `NamespaceMux` that routes incoming envelopes based on the protobuf message type within the envelope's payload. This promotes modular, independent protocol handling per functional domain while sharing a single WebSocket stream.

```mermaid
graph TD
    Envelope["aop.Envelope"] --> Mux["NamespaceMux Router"]
    Mux --> Core["core.ProtocolMessage (session management)"]
    Mux --> Tool["toolpb.ProtocolMessage (tool calls)"]
    Mux --> File["file.ProtocolMessage (file ops)"]
    Mux --> Exec["exec.ProtocolMessage (process execution)"]
    Mux --> PTY["pty.ProtocolMessage (terminal multiplexing)"]
    Mux --> Traffic["traffic.ProtocolMessage (mitm proxy flows)"]
    Mux --> SCO["sco.ProtocolMessage (structured cyber objects)"]

    style Envelope fill:#fff,stroke:#000,stroke-width:1px
    style Mux fill:#fff,stroke:#000,stroke-width:1px
    style Core fill:#fff,stroke:#000,stroke-width:1px
    style Tool fill:#fff,stroke:#000,stroke-width:1px
    style File fill:#fff,stroke:#000,stroke-width:1px
    style Exec fill:#fff,stroke:#000,stroke-width:1px
    style PTY fill:#fff,stroke:#000,stroke-width:1px
    style Traffic fill:#fff,stroke:#000,stroke-width:1px
    style SCO fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 2: Namespace Multiplexing Architecture*

### Conceptual Overview

- Each connected client or agent registers handler bindings per namespace protobuf type via `aop.Binding`.
- When an envelope is received, the `NamespaceMux` determines the protobuf message type and dispatches it to the corresponding namespace handler (implements `NamespaceHandler` interface).
- Handlers can be connection-scoped or shared singletons. Connection-scoped handlers maintain ephemeral request states; singletons can serve global control messages.
- The `core` namespace handles agent lifecycle: opening/closing chat sessions, running turns, cancellation, session state reports.
- Other namespaces correspond to operational protocol domains (tools, files, exec, terminal, traffic capture).

This pattern cleanly separates major protocol concerns and simplifies extensibility without monolithic switch statements.

Sources: `[pkg/node/proto_connection.go:22-35]()`, `[pkg/node/toolnode.go:27-51]()`, `[tools/proxy/hub_traffic.go:33-110]()`


---

## 3. Protocol Message Schemas and AOP Sub-Namespaces

The AOP protocol messages are organized under the `aop/` repository subfolders — each defines a domain-specific protobuf message set wrapped inside the AOP Envelope.

### Overview of Major Sub-Namespaces

| Namespace | Description | Primary Use-Case |
|-----------|-------------|------------------|
| `core` | Agent lifecycle management: sessions, turns, cancellation, heartbeat | Session and turn control, error reporting |
| `tool` | Tool invocation calls, execution progress, artifacts, and results | Running scanners, commands, and tool invocations |
| `file` | Remote file operations: reads, writes, globbing, audit telemetry | Virtual file system interaction for tools and agents |
| `exec` | Subprocess execution and command management (legacy) | Running remote processes (deprecated in Cyber) |
| `pty` | Pseudo terminal session multiplexing, resize, I/O | Interactive shell management |
| `traffic` | HTTP proxy capture and flow streaming | MITM proxy traffic ingestion and analysis |
| `sco` | Structured Cyber Objects modeling assets and vulnerabilities | Normalized security asset representation |

### Traffic Namespace Example

Defined in `aop/traffic`:

- **`Pair`**: Represents one HTTP header line, preserving order and duplicates for strict replay fidelity.
- **`Exchange`**: Canonical in-memory model representing one HTTP request-response transaction.
- **`Flow`**: Serialized wire format capturing metadata and the `Exchange`, with tool attribution and timestamp.

Example struct snippet from `aop/traffic/exchange.go`:

```go
// Pair is one header line: flat, ordered, duplicates preserved.
type Pair struct {
	Name  string
	Value string
}

// Exchange is the canonical in-memory form of one captured HTTP exchange.
type Exchange struct {
	ID       string
	Request  Request
	Response *Response
	Error    string
	Complete bool
}
```

This design enables faithful and extensible HTTP traffic representation for downstream MITM processing and replay.

Sources: `[aop/traffic/exchange.go:13-54]`, `[tools/proxy/hub_traffic.go:113]()`

---

## 4. Event Streaming, Delivery Cursors, and Replay Semantics

AOP supports event streaming with durable event replay using delivery cursors to enable resuming subscriptions from historical positions. This supports live telemetry delivery, reliable client recoveries, and event-driven UIs or tools.

```mermaid
graph TD
    subcode["Code Entity Space"]
        SubFlows["ProxyHub.SubscribeFlows"]
        Store["FlowStore"]
        Bus["eventbus.Bus[Flow]"]
        Consumer["AOP Stream Consumer"]
    end

    subnl["Natural Language Space"]
        ClientReq["Client Request (after cursor)"] --> SubFlows
        SubFlows -->|Query Bounded History| Store
        Store -->|Replay Past Flows| Bus
        Bus -->|Emit Live & Replayed| Consumer
    end

    style SubFlows fill:#fff,stroke:#000,stroke-width:1px
    style Store fill:#fff,stroke:#000,stroke-width:1px
    style Bus fill:#fff,stroke:#000,stroke-width:1px
    style Consumer fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 3: Event Streaming and Cursor Replay Flow*

### Details of Cursor and Subscription Handling

- Method `SubscribeFlows(after int, opts eventbus.SubscribeOptions[Flow], handler func(Flow) error)` registers a real-time flow subscription.
- If `after >= 0`, the store holds a publication lock to replay the entire bounded history from the ring buffer before forwarding live events.
- Subscribers are protected from backpressure by:
  - Limiting maximum bytes in the subscriber queue.
  - Using shallow cloning of metadata to minimize allocations.
- Delivered events embed a delivery cursor which clients store to support incremental subscription and disconnection recovery.

This pattern is fundamental for reliably streaming proxies, tool events, and session telemetry.

Sources: `[tools/proxy/hub_traffic.go:33-110]()`

---

## 5. AOP Sub-Namespace Handler Lifecycle and Node Handshake

When a tool node or agent connects, it engages a handshake protocol mediated over AOP envelopes. This negotiation configures capabilities and stateful dispatch for the connection.

### Handshake Flow

```mermaid
sequenceDiagram
    participant Node as Tool or Agent Node
    participant Server as Cyber Server

    Node->>Server: Send AgentHello (node_id, runtime, capabilities, command catalog)
    Server->>Node: Send AgentAccepted (confirm connection, assign session params)
    Server->>Server: Register NamespaceMux with handlers for: core, tool, file, exec, pty, sco
    Node->>Server: Send envelopes routed via NamespaceMux
    Server->>Node: Responses, events, telemetry sent back in envelopes
```

*Figure 4: Node Handshake and NamespaceMux Binding*

### Namespace Handler Bindings

- The runtime exposes protocol handlers via `NamespaceBindings()` returning a slice of `aop.Binding`:
  - Typically includes shared bindings for core session messages (`aop.ProtocolMessage`) and command protocol (`types.CommandProtocolMessage`).
- Each binding defines the protobuf message type (`Prototype`) and a factory function (`Open`) returning a `NamespaceHandler`.
- The `NamespaceMux` registers these bindings and dispatches envelopes to the appropriate handler.
- Core namespace handles session open/close, turn run/cancel (`pkg/agent/session/protocol.go`).
- Tool node exposes file, exec, pty, tool, sco namespaces also bound at connection open.

This pattern establishes an extensible per-connection protocol runtime driven by typed protobuf namespaces.

Sources: `[pkg/node/proto_connection.go:193-228]`, `[pkg/node/toolnode.go:55-105]`, `[agent/session/protocol.go:13-119]`, `[aop/binding.go:1-37]`, `[core/namespaces/registry.go:1-119]`


---

## 6. Package Structure of aop/

The `aop/` Go package organizes its protocol namespaces under subfolders, each implementing domain-specific protocol messages and logic:

| Subpackage                     | Purpose                                                 |
|-------------------------------|---------------------------------------------------------|
| `aop/traffic`                  | HTTP proxy traffic capture, canonical Exchange model    |
| `aop/file`                    | Remote file access and audit events with read/write ops |
| `aop/exec`                    | Process execution commands and lifecycle messages       |
| `aop/pty`                     | Terminal allocation, multiplexing, resize events        |
| `aop/sco`                     | Structured Cyber Objects for normalized security data   |
| `aop/tool`                    | Tool calls, call progress, artifacts, and call results  |

Each namespace defines corresponding protobuf protocol messages (e.g. `pty.ProtocolMessage`, `file.ProtocolMessage`) that are wrapped in `aop.Envelope` payloads.

### pty Example

- `pkg/exts/pty/extension.go` shows a `pty.Extension` that owns the canonical PTY protocol on AOP.
- It borrows session info and opens a router per connection.
- The router multiplexes PTY I/O and events to manage multiple interactive terminals.

Sources: `[pkg/exts/pty/extension.go:1-44]`

---

## Summary of Code Entities to Protocol Concepts

```mermaid
graph TD
    NaturalLangSpace["Natural Language Space: Conceptual Protocol Domains"] 
        -->|"namespace routing"| NamespaceMux["NamespaceMux (aop.NamespaceMux)"]
    NamespaceMux --> CoreNS["core.ProtocolMessage Handler\n(session open/close, turns)"]
    NamespaceMux --> ToolNS["toolpb.ProtocolMessage Handler\n(tool.run, artifacts)"]
    NamespaceMux --> FileNS["file.ProtocolMessage Handler\n(file read/write/glob)"]
    NamespaceMux --> ExecNS["exec.ProtocolMessage Handler\n(process exec)"]
    NamespaceMux --> PTYNS["pty.ProtocolMessage Handler\n(terminal multiplexing)"]
    NamespaceMux --> TrafficNS["traffic.ProtocolMessage Handler\n(MITM proxy flows)"]
    NamespaceMux --> SCONS["sco.ProtocolMessage Handler\n(cyber assets)"]

    subgraph "Code Entity Space"
        NamespaceMux
        CoreNS
        ToolNS
        FileNS
        ExecNS
        PTYNS
        TrafficNS
        SCONS
    end

    subgraph "Protocol Wire Format"
        Envelope["aop.Envelope: id, reply_to, delivery_cursor, payload(Any)"] 
        WSStream["webSocketEnvelopeStream"]
        DialConnect["dialProtoWebSocket"]
        ServeConn["serveAgentConnection"]
    end

    DialConnect --> WSStream --> Envelope --> NamespaceMux --> CoreNS & ToolNS & FileNS & ExecNS & PTYNS & TrafficNS & SCONS
    ServeConn --> NamespaceMux

    NaturalLangSpace -->|Wire Data| Envelope

```

*Figure 5: Bridging Protocol Concepts to Code Entities*

Sources: `[pkg/node/proto_connection.go:37-191]`, `[core/namespaces/registry.go:1-119]`, `[aop/binding.go:1-37]`


---

```mermaid
graph TD
    Client["WebSocket Client / Tool Node"] -->|WebSocket| WS["*websocket.Conn"]
    WS -->|Framed binary protobuf / ProtoJSON| EnvStream["webSocketEnvelopeStream"]
    EnvStream -->|Envelope Decode| Envelope["aop.Envelope"]
    Envelope --> Mux["NamespaceMux"]
    Mux --> CoreHandler["core.ProtocolMessage Handler\n(pkg/agent/session/protocol.go)"]
    Mux --> ToolHandler["tool.ProtocolMessage Handler\n(pkg/node/toolhandler.go)"]
    Mux --> FileHandler["file.ProtocolMessage Handler\n(pkg/node/filehandler.go)"]
    Mux --> ExecHandler["exec.ProtocolMessage Handler\n(pkg/node/exechandler.go)"]
    Mux --> PTYHandler["pty.ProtocolMessage Handler\n(pkg/exts/pty/router.go)"]
    Mux --> TrafficHandler["traffic.ProtocolMessage Handler\n(tools/proxy/hub_traffic.go)"]
    Mux --> SCOHandler["sco.ProtocolMessage Handler\n(pkg/sco/handler.go)"]

    style WS fill:#fff,stroke:#000,stroke-width:1px
    style EnvStream fill:#fff,stroke:#000,stroke-width:1px
    style Envelope fill:#fff,stroke:#000,stroke-width:1px
    style Mux fill:#fff,stroke:#000,stroke-width:1px
    style CoreHandler fill:#fff,stroke:#000,stroke-width:1px
    style ToolHandler fill:#fff,stroke:#000,stroke-width:1px
    style FileHandler fill:#fff,stroke:#000,stroke-width:1px
    style ExecHandler fill:#fff,stroke:#000,stroke-width:1px
    style PTYHandler fill:#fff,stroke:#000,stroke-width:1px
    style TrafficHandler fill:#fff,stroke:#000,stroke-width:1px
    style SCOHandler fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 6: Runtime Flow from WebSocket Frame to Namespace Handlers*

---

# Summary

This page has provided an in-depth description of the Agent Operations Protocol (AOP) used inside `aiscan` for orchestrating secure, multi-domain agent interactions, tool executions, and telemetry streaming.

Key takeaways include:

- The envelope wire format encapsulates protobuf messages on a stable session-oriented framing.
- The `NamespaceMux` architecture routes unrelated protocol domains by protobuf message type, enabling modular, per-domain handlers.
- Delivery cursors and event streaming semantics ensure reliable client recovery and incremental subscriptions.
- The protocol subsystems cover a rich suite of operational needs including HTTP traffic proxying, remote file operations, terminal multiplexing, tool call control, and security asset modeling.
- Namespace handlers are provided through typed `aop.Binding` instances, loaded per connection and contributing handlers conforming to `NamespaceHandler`.

This design yields a flexible, extensible, and efficient framework for agent tooling and multi-agent collaboration.

---

Sources:  
`[pkg/node/proto_connection.go:37-191]`  
`[pkg/node/toolnode.go:27-105]`  
`[tools/proxy/hub_traffic.go:33-110]`  
`[aop/traffic/exchange.go:13-54]`  
`[agent/session/protocol.go:13-119]`  
`[aop/binding.go:1-37]`  
`[core/namespaces/registry.go:1-119]`  
`[pkg/exts/pty/extension.go:1-44]`

---

# Page: Agent Loop and LLM Integration

# Agent Loop and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agent.go](agent/agent.go)
- [agent/agent_test.go](agent/agent_test.go)
- [agent/compact.go](agent/compact.go)
- [agent/compact_test.go](agent/compact_test.go)
- [agent/evaluator/evaluator.go](agent/evaluator/evaluator.go)
- [agent/evaluator/loop.go](agent/evaluator/loop.go)
- [agent/evaluator/loop_test.go](agent/evaluator/loop_test.go)
- [agent/hooks_emit.go](agent/hooks_emit.go)
- [agent/image_recovery_test.go](agent/image_recovery_test.go)
- [agent/inbox/inbox.go](agent/inbox/inbox.go)
- [agent/inbox/inbox_test.go](agent/inbox/inbox_test.go)
- [agent/inbox/interrupt_test.go](agent/inbox/interrupt_test.go)
- [agent/inbox_wait.go](agent/inbox_wait.go)
- [agent/loop.go](agent/loop.go)
- [agent/loop_scheduler.go](agent/loop_scheduler.go)
- [agent/loop_scheduler_test.go](agent/loop_scheduler_test.go)
- [agent/provider/anthropic.go](agent/provider/anthropic.go)
- [agent/provider/http.go](agent/provider/http.go)
- [agent/provider/openai.go](agent/provider/openai.go)
- [agent/provider/provider_test.go](agent/provider/provider_test.go)
- [agent/provider/types.go](agent/provider/types.go)
- [agent/retry.go](agent/retry.go)
- [agent/session/manager_test.go](agent/session/manager_test.go)
- [agent/session/provider_fixture_test.go](agent/session/provider_fixture_test.go)
- [agent/session/runtime_test.go](agent/session/runtime_test.go)
- [agent/session/session.go](agent/session/session.go)
- [agent/session/session_test.go](agent/session/session_test.go)
- [agent/subagent/registry.go](agent/subagent/registry.go)
- [cmd/aiscan/browser.go](cmd/aiscan/browser.go)
- [cmd/aiscan/config_test.go](cmd/aiscan/config_test.go)
- [cmd/aiscan/profile.go](cmd/aiscan/profile.go)
- [cmd/aiscan/record_linked.go](cmd/aiscan/record_linked.go)
- [cmd/harness/ioa_protocol_test.go](cmd/harness/ioa_protocol_test.go)
- [cmd/harness/live_helpers_test.go](cmd/harness/live_helpers_test.go)
- [cmd/harness/orderlab_test.go](cmd/harness/orderlab_test.go)
- [cmd/harness/stdio_client_test.go](cmd/harness/stdio_client_test.go)
- [pkg/console/interactive.go](pkg/console/interactive.go)
- [pkg/exts/observe/extension_test.go](pkg/exts/observe/extension_test.go)
- [pkg/exts/scanner/commands_test.go](pkg/exts/scanner/commands_test.go)
- [pkg/exts/session/extension.go](pkg/exts/session/extension.go)
- [pkg/harness/shared_test.go](pkg/harness/shared_test.go)
- [web/frontend/src/cyber-proto.ts](web/frontend/src/cyber-proto.ts)

</details>



## Purpose and Scope

This document covers the technical architecture and implementation details of the `agent/` package within the `aiscan` codebase. The `agent` package is responsible for the core autonomous execution cycle (`runLoop`), managing multi-turn conversation transcripts, handling asynchronous message ingestion through an inbox subsystem, estimating context window utilization, performing auto-compaction of conversation history, executing tool call batches, implementing robust retry logic with exponential backoff, and providing an abstraction layer over LLM providers such as OpenAI and Anthropic. It also includes capabilities for sub-agent delegation and evaluation loops for goal verification.

---

## 1. The `Agent` Struct and State Management

The primary orchestrator for agent behavior is the `Agent` struct, which holds configuration, synchronization primitives, and mutable conversation state.

```go
type Agent struct {
	Cfg Config

	mu      sync.Mutex
	state   State
	running bool
}
```
*(Defined in `agent/agent.go:14-22`)*

### Run and Continue Methods

- `Run(ctx, input, opts...)` executes the agent loop using a user prompt, first validating the prompt, acquiring a lifecycle context, injecting the message into the inbox, and forwarding to the configured loop implementation.
- `Continue(ctx, opts...)` resumes the agent process without a new prompt, useful for post-tool-execution continuation.

Both methods snapshot the current messages and configuration, and handle necessary locking to maintain thread safety [agent/agent.go:38-134]().

### Message Inbox Integration

The agent uses an `inbox.Buffered` instance to queue incoming user messages and other system prompts asynchronously. The inbox supports priority-based eviction and producer registration, helping synchronize asynchronous input sources with the agent's synchronous execution cycle [agent/inbox/inbox.go:37-56]().

---
### Agent Lifecycle: Natural Language to Code Entity Mapping

```mermaid
graph TD
    UserPrompt["User Prompt & Turn Input"] -->|calls| AgentRun[`Agent.Run()`<br/>`agent/agent.go:38-134`]
    AgentRun -->|wraps context & pushes to| Inbox["inbox.Buffered"<br/>`agent/inbox/inbox.go:37-56`]
    Inbox -->|drained by| RunLoop[`runLoop()`<br/>`agent/loop.go:29-61`]
    RunLoop -->|invokes| ProviderReq["provider.ChatCompletionRequest"<br/>`agent/retry.go:215-223`]
    ProviderReq -->|returns assistant message| ToolExec[`executeToolCalls()`<br/>`agent/loop.go:177-189`]
    ToolExec -->|records transcript| Transcript[`transcript` struct<br/>`agent/loop.go:37`]
```
*(Sources: `agent/agent.go:38-134`(), `agent/inbox/inbox.go:37-56`(), `agent/loop.go:29-189`(), `agent/retry.go:215-223`())*

---

## 2. Execution Cycle (`runLoop`) and Multi-Turn Conversation

### Core Loop Structure

The heart of the `agent` implementation is the `StandardLoop` type and its `Run` method (`runLoop`), which processes multi-turn conversations in a cyclical fashion.

Core responsibilities include:

- Draining input messages from the inbox.
- Appending new input messages to the conversation transcript.
- Estimating token usage and triggering auto-compaction when context window thresholds are approached.
- Calling the LLM provider via reliable retry wrappers.
- Handling assistant responses including tool call instructions.
- Executing tool functions and appending results back into the transcript.
- Enforcing turn limits and token budget constraints.
- Emitting telemetry events reflecting run, turn start, turn end, and error conditions.

```mermaid
sequenceDiagram
    autonumber
    participant Engine as runLoop (agent/loop.go)
    participant Inbox as inbox.Buffered (agent/inbox)
    participant Trans as transcript (agent/loop.go)
    participant LLM as Provider (agent/provider)
    participant Tools as ToolExecutor (core/tool)

    Engine->>Inbox: Drain pending messages
    Inbox-->>Engine: Return new user/system messages
    Engine->>Trans: Append drained messages
    Engine->>Trans: Estimate context window tokens
    alt Context Threshold Exceeded
        Engine->>Engine: runAutoCompaction()
    end
    Engine->>LLM: requestWithRetry() (ChatCompletion)
    LLM-->>Engine: Assistant message & token usage
    Engine->>Trans: Record turn usage & append assistant message
    alt Tool Calls Present
        Engine->>Tools: executeToolCalls()
        Tools-->>Engine: Tool results batch
        Engine->>Trans: Append tool results
    end
    Engine->>Engine: Check Turn/Token Budget & continue or end
```
*(Sources: `agent/loop.go:29-192`())*

---

## 3. Inbox Draining and Asynchronous Message Ingestion

The `inbox.Buffered` implementation offers:

- A thread-safe bounded buffer supporting message priority and eviction policies.
- Methods for enqueueing messages asynchronously from multiple producers.
- Draining of all pending messages at the start of each agent turn, converting them into conversation messages.
- Expansion of messages through an optional expander for dynamic content injection (e.g., system prompts).

Example draining occurs early in `runLoop`:

```go
inboxMsgs := ib.Drain()
for i, msg := range inboxMsgs {
	if cfg.Expander != nil {
		inboxMsgs[i] = cfg.Expander.Expand(msg)
	}
	for _, cm := range inboxMsgs[i].ToMessages() {
		transcript.append(cm)
		if inboxMsgs[i].Origin == inbox.OriginUser {
			em.message(cm.Role, cm.Content)
		}
	}
}
```
*(From `agent/loop.go:73-96`)*

---

## 4. Context Window Estimation and Auto-Compaction

### Context Token Estimation

The `transcript.estimatedContextTokens()` method calculates an approximate token footprint of the conversation history combined with the current tool definitions [agent/loop.go:102-103](). This enables proactive planning to stay within the LLM context window constraints.

### Auto-Compaction Strategy

If estimated tokens exceed thresholds (defined by system constraints, model context window, and safety margins), `runAutoCompaction()` attempts to summarize old chat turns into a compressed form [agent/loop.go:104-111](). This reduces token footprint and maintains conversation coherence while avoiding LLM input overflow.

### Overflow Recovery

If the LLM provider reports context overflow errors or the assistant's finish reason indicates length constraints exceeded, the loop triggers emergency compaction and retries the turn after adjusting the transcript [agent/loop.go:120-154]().

---

## 5. Tool Call Execution and Batch Dispatch

When the assistant response signals tool calls (structured instructions for external commands or functions), `runLoop` defers to `executeToolCalls` which:

- Parses the batch of tool calls.
- Invokes pre-execution hooks for instrumentation.
- Executes each tool call synchronously via the `core/tool.Executor` interface.
- Captures tool outputs and wrap results into `aop.Message` objects with the `tool` role.
- Appends tool result messages back into the conversation transcript.

This flow bridges the generated instructions to concrete command execution:

```mermaid
graph TD
    AssistantMsg["Assistant Message with Tool Calls<br/>agent/loop.go:177"] -->|extracts tool calls| BatchExec["executeToolCalls()<br/>agent/loop.go:177-189"]
    BatchExec -->|executes each call| ToolExec["tool.Executor.Execute()<br/>core/tool"]
    ToolExec -->|captures output| ToolResultMsg["aop.Message (Role: tool)<br/>agent/loop.go:186"]
    ToolResultMsg -->|append result| TranscriptUpdate["transcript.append()<br/>agent/loop.go:188"]
```
*(Sources: `agent/loop.go:177-189`(), `agent/loop_test.go:23-66`())*

---

## 6. Retry Logic and Overflow Recovery

### Retryable Error Detection

`isRetryableError(err)` classifies errors returned by LLM calls as retryable or not based on:

- Network transient errors (timeouts, resets, connection refusal).
- HTTP status codes related to rate limiting or server errors (429, 5xx).
- Stream stalls or incomplete reads.
- Explicit exclusions: context cancellation, context overflow errors, and unauthorized errors.

### Retry Backoff Strategy

`requestWithRetry()` implements an exponential backoff policy with randomized additive jitter to delay retries, capped by a configurable maximum:

- Base delay: 500ms, doubled per attempt.
- Max delay: 32s.
- Jitter factor: ~25% of delay added randomly.
- Honors `Retry-After` HTTP header when present for immediate server-directed pause.

### Image Capability Fallback

If a provider returns an error indicating unsupported image inputs, the retry logic strips image content, disables image support dynamically if supported, and retries the request gracefully [agent/retry.go:164-212]().

---

## 7. Provider Abstraction

The `agent/provider` package defines the `Provider` interface for LLM backends, unifying:

- ChatCompletion requests/responses.
- Normalized message and content models (`aop.Message`, `aop.Content`).
- Tool call representations.
- Token usage and finish reasons.

Concrete implementations exist for OpenAI (`agent/provider/openai.go`) and Anthropic (`agent/provider/anthropic.go`), enabling multi-vendor support and transparent API encapsulation.

---

## 8. Sub-Agent Delegation and Evaluator Loops

### Sub-Agent Model

The agent supports sub-agent delegation via `Agent.Derive()` and `Agent.DeriveNamed()`:

- Sub-agents share the same tool executor and LLM provider connections.
- Operate in isolated AOP name spaces to prevent event collisions.
- Support multi-agent collaboration and task farming.

### Evaluator Loop

The `agent/evaluator` package provides loops to verify goals or perform multi-round prompt evaluation:

- Uses evaluation criteria (`EvalCriteria`) and maximum rounds (`EvalMaxRounds`).
- Orchestrates evaluation turns in the executor context.
- Provides programmatic validation and feedback control over assistant outputs.

---

# Summary Diagram: Natural Language Space to Code Entities

```mermaid
graph LR
  UserPrompt["Natural Language Prompt (User Input)"]
  AgentStruct["Agent struct\n(agent/agent.go)"]
  RunLoopFunc["StandardLoop.Run() / runLoop\n(agent/loop.go)"]
  InboxBuffered["inbox.Buffered\n(agent/inbox/inbox.go)"]
  TranscriptStruct["transcript struct\n(agent/loop.go)"]
  ProviderInterface["Provider Interface\n(agent/provider)"]
  RetryLogic["requestWithRetry()\n(agent/retry.go)"]
  ToolExecutor["tool.Executor Interface\n(core/tool)"]
  SubAgent["SubAgent Registry\n(agent/subagent/registry.go)"]
  Evaluator["Evaluator Loop\n(agent/evaluator/loop.go)"]

  UserPrompt --> AgentStruct
  AgentStruct --> InboxBuffered
  InboxBuffered --> RunLoopFunc
  RunLoopFunc --> TranscriptStruct
  RunLoopFunc --> ProviderInterface
  ProviderInterface --> RetryLogic
  RunLoopFunc --> ToolExecutor
  AgentStruct --> SubAgent
  AgentStruct --> Evaluator
```
*(Sources: All primary files in the `agent/` package above)*

---

# Detailed References

| Topic                       | File (lines)                          |
|-----------------------------|-------------------------------------|
| `Agent` struct              | `agent/agent.go:14-252`              |
| `runLoop` (StandardLoop.Run)| `agent/loop.go:29-192`               |
| Inbox implementation        | `agent/inbox/inbox.go:15-195`       |
| Tool execution logic        | `agent/loop.go:175-189`              |
| Retry logic and backoff     | `agent/retry.go:30-212`              |
| Provider interfaces         | `agent/provider/`                    |
| Sub-agent registry          | `agent/subagent/registry.go:1-245`  |
| Evaluator loop              | `agent/evaluator/loop.go`            |

---

**Sources:**  
`agent/agent.go`(), `agent/loop.go`(), `agent/inbox/inbox.go`(), `agent/retry.go`(), `agent/provider/`(), `agent/subagent/registry.go`(), `agent/evaluator/loop.go`()

---

# Page: Extension Composition and Harness Lifecycle

# Extension Composition and Harness Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/session/protocol.go](agent/session/protocol.go)
- [agent/session/resource_test.go](agent/session/resource_test.go)
- [aop/binding.go](aop/binding.go)
- [cmd/agent/main_test.go](cmd/agent/main_test.go)
- [cmd/aiscan/bundle_test.go](cmd/aiscan/bundle_test.go)
- [cmd/aiscan/config_extensions.go](cmd/aiscan/config_extensions.go)
- [cmd/aiscan/config_extensions_full_test.go](cmd/aiscan/config_extensions_full_test.go)
- [cmd/aiscan/config_extensions_test.go](cmd/aiscan/config_extensions_test.go)
- [cmd/aiscan/extensions.go](cmd/aiscan/extensions.go)
- [core/eventbus/README.md](core/eventbus/README.md)
- [core/extension/README.md](core/extension/README.md)
- [core/extension/extension.go](core/extension/extension.go)
- [core/extension/func.go](core/extension/func.go)
- [core/namespaces/registry.go](core/namespaces/registry.go)
- [core/namespaces/registry_test.go](core/namespaces/registry_test.go)
- [core/types/config.pb.go](core/types/config.pb.go)
- [docs/architecture.md](docs/architecture.md)
- [docs/development.md](docs/development.md)
- [examples/session/main.go](examples/session/main.go)
- [pkg/cli/configuration/commands.go](pkg/cli/configuration/commands.go)
- [pkg/config/inspect.go](pkg/config/inspect.go)
- [pkg/exts/README.md](pkg/exts/README.md)
- [pkg/exts/arsenal/extension.go](pkg/exts/arsenal/extension.go)
- [pkg/exts/ioa/client/lifecycle_test.go](pkg/exts/ioa/client/lifecycle_test.go)
- [pkg/exts/observe/extension.go](pkg/exts/observe/extension.go)
- [pkg/exts/proton/extension.go](pkg/exts/proton/extension.go)
- [pkg/exts/pty/extension.go](pkg/exts/pty/extension.go)
- [pkg/exts/pty/router.go](pkg/exts/pty/router.go)
- [pkg/exts/pty/router_test.go](pkg/exts/pty/router_test.go)
- [pkg/exts/scanner/available.go](pkg/exts/scanner/available.go)
- [pkg/harness/harness.go](pkg/harness/harness.go)
- [pkg/harness/harness_test.go](pkg/harness/harness_test.go)
- [proto/types/config.proto](proto/types/config.proto)
- [tools/proton/command.go](tools/proton/command.go)
- [web/frontend/src/gen/types/config_pb.ts](web/frontend/src/gen/types/config_pb.ts)

</details>



### Purpose and Scope
This page details the **extension composition and harness lifecycle** within the Cyber platform. It explains the mechanism by which core and product extensions are composed, loaded, and unloaded in a well-defined linear order, using the extension framework powered by the `core/extension` package. It covers the **Scope / Set / Load / Close** model, the use of typed resource **Points** for contribution and borrowing, the design of the **pkg/harness** composition roots (`BaseExtensions` and `New`), and the adapter layer in `pkg/exts` which bridges packages to the extension system. Additionally, it explains how products combine capabilities through ordered extension sets, the rollback and closing semantics ensuring clean resource lifecycle, and the patterns of **contribution** (publishing capabilities) and **borrowing** (using capabilities) between extensions.

---

## 1. Extension Lifecycle: Core and Extension

The Cyber platform employs an explicit **extension lifecycle** model. Each extension is a unit of code that can **contribute** capabilities (such as tools, providers, or shared services) and **borrow** capabilities contributed by earlier extensions in a form of dependency injection.

- **Extension**: Implemented as types that satisfy the `extension.Extension` interface. They implement methods such as `Load(*extension.Scope) error` and optionally `Close(context.Context) error`.
- **Scope**: Represents the environment of an extension instance during loading. It manages contribution points (typed capability sets) and allows borrowing of capabilities published by previously loaded extensions.
- **Set**: An ordered linear sequence of extensions. Extensions are loaded sequentially, respecting the declared order.
- **Loading**: When `Set.Load(ctx)` is called, extensions are loaded in the order appended to the set. Each extension registers their resources into the `Scope`, which become available for later extensions to borrow.
- **Closing**: Extensions are closed in reverse load order to safely release resources and cancel dependencies.

This linear ordering enforces dependencies: early extensions **publish** capabilities, later ones **borrow** them and add or customize functionality.

---

## 2. Scope / Set / Load / Close Model Explained

| Term   | Description                                                                                               |
|--------|-----------------------------------------------------------------------------------------------------------|
| Scope  | Context during loading of one extension. Provides APIs: `Add()` to contribute capabilities, `Use()` to borrow capabilities contributed by earlier extensions. |
| Set    | Immutable ordered list of extensions. Responsible for loading and closing all of them.                    |
| Load() | Starts all extensions sequentially, accumulating contributed capabilities into shared resource sets.     |
| Close()| Shuts down extensions gracefully in the reverse order of loading, allowing resource cleanup and deregistration. |

**Behavioral semantics:**

- Extension *contribution* uses typed resources called **Points** (e.g., `Tool`, `Executor`, `CommandExecutor`).
- Borrowing uses `extension.Use[T](scope)` to obtain references to capabilities contributed earlier.
- Failures during loading cause **rollback**: extensions already loaded are closed immediately.
- On shutdown, close calls are **draining**: extensions are expected to reject new usage and release active resources.
- Extensions can unregister their capabilities during Close.

---

## 3. Typed Resource Points and Contribution/Borrowing Patterns

The framework strongly types resource capabilities by interface or concrete types, referred to as **Points**. An extension declares the capabilities it publishes by calling:

```go
extension.Add[T](scope, resource)
```

Here, `T` expresses the capability type (e.g., `coretool.Executor`, `*provider.State`).

Other extensions, in turn, **borrow** such a capability with:

```go
resource, err := extension.Use[T](scope)
```

This pattern enforces explicit capability ownership and decouples extension dependencies. Typical capabilities include:

- `*provider.State` (LLM provider state and configuration)
- `*events.Stream` (AOP event streaming)
- `coretool.Executor`, `coretool.CommandExecutor` (tools and commands)
- `*proc.Manager` (process management)
- `*agentsession.Runtime` (agent conversation runtime)
- `*terminaltool.BashTool` (shell command executor)
- `*eventbus.Bus[*toolpb.Progress]` (progress event bus)

All extensions operate by first borrowing needed capabilities, then contributing their own.

---

## 4. pkg/harness: Composition Roots (`BaseExtensions` & `New`)

The package `pkg/harness` provides reusable composition roots and lifecycle management for extension sets.

### Config and Harness

```go
type Config struct {
    Base       BaseConfig
    Extensions []extension.Extension
    Session    *agentsession.Config
}
```

- `Base` is base capabilities like directory, skills, logger, etc.
- `Extensions` is a slice of extra extensions the product or host wants to add.
- `Session` configures optional conversational runtime; if nil, a tool host is constructed.

### Harness Struct

The `Harness` owns one `extension.Set` and exposes the key capabilities (providers, tools, runtime, events, etc.) after loading:

```go
type Harness struct {
    set       *extension.Set
    providers *provider.State
    events    *events.Stream
    progress  *eventbus.Bus[*toolpb.Progress]
    processes *proc.Manager
    runtime   *agentsession.Runtime
    tools     coretool.Executor
    commands  coretool.CommandExecutor
    bash      *terminaltool.BashTool
}
```

### Construction: `New(config Config)`

- Calls `BaseExtensions(config.Base)` to get baseline extensions.
- Appends extra extensions: subagent, loop, session runtime extensions if session configured.
- Appends a final extension to borrow and expose the core borrowed capabilities as fields on `Harness`.
- Creates the `extension.Set` with all extensions in linear order.

Loading lifecycle is still separated — calling `Load(ctx)` starts the entire extension graph.

### Usage after Load

After successful load:

- Host code can call `Runtime()` to get agent runtime.
- Call `Tools()` or `Commands()` for tool execution.
- Borrow providers, events, progress, etc. as needed.

Closing the `Harness` calls `Set.Close()`, unsubscribes all, and cleans up resources in reverse order of loading.

---

## 5. pkg/exts Adapter Layer and Product Assembly of Capabilities

The `pkg/exts` package hosts extension implementations for product capabilities:

- Extensions implement business domains or tools (e.g., scanners, proton leak detector, subagent, arsenal manager).
- They conform to the `extension.Extension` interface and encapsulate internal initialization, dependency lookup, and contribution calls.
- This isolates package internals from the extension loader framework, allowing safe separation of concerns.

Products assemble capabilities by explicitly listing extensions in a fixed order reflecting dependencies, e.g., in:

- `cmd/aiscan/extensions.go` — the full aiscan product's extension list.
- `harness.BaseExtensions()` — basic product extensions (tools, base providers).
- Additional custom extensions appended thereafter.

By layering extensions explicitly, products realize composite capabilities like:

- Agent runtimes (by adding session extensions & agent loops).
- Security scanning engines (scanner extensions).
- Browser automation in full builds.
- Internet of Agents (IOA) collaboration environment.

---

## 6. Linear Extension Ordering, Rollback on Failure, and Close Draining Semantics

### Linear Ordering

Extensions are ordered explicitly in slice form when creating the set. The order:

- Guarantees earlier extensions publish capabilities that later ones can borrow.
- Reflects the chain of capability ownership (e.g., providers before loops, loops before sessions).

### Rollback on Load Failure

If any extension fails to load:

- The set calls Close on already loaded extensions in reverse order.
- This ensures consistent unrolling of partial initialization.
- Hosts detect errors from `Load()` and can retry or exit gracefully.

### Close Draining Semantics

- `Close()` calls cancellation on contexts and signals work termination.
- Extensions are expected to drain background workers and release capability contributions.
- Borrowed capabilities are valid until all dependents complete Close.
- Resources like tool registries or event streams are torn down cleanly.

---

## 7. Illustrated Overview: Natural Language Concepts to Code Entities

```mermaid
flowchart TD
  NL1["User/Product desire: Assemble app capabilities, tools, session"] --> ExtModel["Extension Composition Model"]
  ExtModel --> {extension.Set}
  ExtModel --> {extension.Scope}
  
  style ExtModel fill:#f9f9f9,stroke:#333,stroke-width:1px

  subgraph Code Entities
    ExtI[extension.Extension interface]
    ScopeAPI[extension.Scope:\nAdd/Use (contribute/borrow)]
    SetLifecycle[extension.Set:\nLoad()/Close() managing lifecycle]
    HarnessPkg[pkg/harness:\nBaseExtensions(), New()]
    ExtsPkg[pkg/exts:\nConcrete extensions implementations]
    ProductEntry[cmd/aiscan/extensions.go:\nProduct-specific extension list]
  end

  ExtModel --> ExtI
  ExtModel --> ScopeAPI
  ExtModel --> SetLifecycle
  SetLifecycle --> HarnessPkg
  HarnessPkg -.> ProductEntry
  ProductEntry -.> ExtsPkg
```
*Figure 1: Conceptual mapping of the extension lifecycle and composition model in Cyber, showing key code entities.*

---

```mermaid
flowchart TD
  NewHarness["harness.New(Config)"] --> BaseExt["BaseExtensions(BaseConfig)"]
  BaseExt --> ExtList["Ordered []extension.Extension"]
  ExtList --> AppendSession["Append Session, Agent Loop extensions"]
  AppendSession --> FinalExt["Final extension exposing borrowed caps to Harness"]
  FinalExt --> CreateSet["extension.New(...)"]
  CreateSet --> HarnessInstance["*Harness instance"]
  HarnessInstance --> LoadCall["Harness.Load(ctx)"]
  LoadCall --> SequentialLoad["extension.Set.Load(ctx) sequentially"]
  SequentialLoad --> CapabilityContrib["Each extension calls Add() and Use()"]
  LoadCall -- on error --> RollbackClose["extension.Set.Close() in reverse order"]
  CloseCall["Harness.Close(ctx)"] --> extensionSetClose["extension.Set.Close() reverse order"]

  style NewHarness fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Figure 2: `pkg/harness` construction pipeline and lifecycle flow, emphasizing linear extension ordering, loading, rollback, and closing steps.*

---

## 8. Summary

- The Cyber platform centers around a **linear extension loading model** orchestrated by a `Set` of `Extension`s.
- Extensions use typed **points** to contribute and borrow capabilities via the `Scope`.
- The `pkg/harness` package provides standard composition roots for assembling baseline and product-specific extension sets, with session and agent runtime support.
- Products define explicit ordered extension lists, ensuring load and close correctness.
- Failure in loading triggers rollback unregistering of installed capabilities.
- Clean close semantics ensure proper resource draining.
- This design enables modular, composable, and testable platform capability assembly.

---

## Sources
- `pkg/harness/harness.go:10-199`  
- `cmd/aiscan/extensions.go:1-82`  
- `docs/architecture.md:5-109`  
- `pkg/exts/arsenal/extension.go:1-24`  
- `pkg/exts/proton/extension.go:1-72`  
- `examples/session/main.go:18-103`  
- `core/extension/extension.go` (implied core extension API)

---

# Page: Event Bus and Telemetry

# Event Bus and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/inbox/message.go](agent/inbox/message.go)
- [agent/session/resource_test.go](agent/session/resource_test.go)
- [cmd/agent/main_test.go](cmd/agent/main_test.go)
- [core/eventbus/README.md](core/eventbus/README.md)
- [core/telemetry/logger.go](core/telemetry/logger.go)
- [core/tool/tool_result_budget.go](core/tool/tool_result_budget.go)
- [docs/architecture.md](docs/architecture.md)
- [docs/development.md](docs/development.md)
- [examples/session/main.go](examples/session/main.go)
- [pkg/exts/README.md](pkg/exts/README.md)
- [pkg/exts/guard_test.go](pkg/exts/guard_test.go)
- [pkg/exts/telemetry/extension.go](pkg/exts/telemetry/extension.go)
- [pkg/exts/telemetry/extension_test.go](pkg/exts/telemetry/extension_test.go)
- [pkg/harness/harness.go](pkg/harness/harness.go)
- [pkg/harness/harness_test.go](pkg/harness/harness_test.go)

</details>



This section covers the typed generic event bus infrastructure (`core/eventbus`), subscription and emission patterns, integration with traffic events, telemetry logging via JSONL output (`core/telemetry`), startup diagnostics, and panic recovery mechanisms. It also explains how Agent Operations Protocol (AOP) events naturally flow from agent turns through the event bus to subscribed consumers like the Terminal User Interface (TUI), web frontend via ConnectRPC, and persistent JSONL recorders, facilitating consistent event streaming and observability.

---

## 1. Typed Generic Event Bus Architecture (`core/eventbus`)

The `core/eventbus` package provides a generic, protocol-agnostic messaging primitive designed for strong typing and efficient event delivery without allocations when unobserved [core/eventbus/eventbus.go:1-61]().

### Key Characteristics
- **Generic over any Go type `T`**, allowing compile-time safety for event payloads such as `*aop.Event`, flow traffic records, etc.  
- Supports **synchronous immediate subscriptions** (`Subscribe`, `SubscribeFiltered`) and **asynchronous buffered subscriptions** (`SubscribeAsync`) backed by bounded queues with byte size limits.
- Designed for **error isolation**: subscriber panics or slow consumers do not block or crash other subscribers or producers.
- Provides explicit **flush and drain semantics** to control event durability and shutdown behavior.

### Synchronous Subscription API
The bus offers immediate synchronous delivery through:

```go
func (b *Bus[T]) Subscribe(handler func(T)) *Subscription[T]
func (b *Bus[T]) SubscribeFiltered(filter func(T) bool, handler func(T)) *Subscription[T]
```

- Handlers run in the emitter goroutine but outside the bus mutex to minimize contention.  
- Filtered subscriptions enable early filtering for correctness visibility boundaries.

### Asynchronous Subscription API
For cases needing to **decouple event delivery from emission and avoid blocking the producer**:

```go
func (b *Bus[T]) SubscribeAsync(opts SubscribeOptions[T], handler func(T) error) (*Subscription[T], error)
```

- Runs a background goroutine with an internal ring-buffer or byte-limit queue.  
- Supports admission control with item size and per-subscription filtering.  
- On overflow or panic, only the individual subscription is aborted, preserving bus and other subscribers.

### Event Emission and Dispatch Flow

```mermaid
graph TD
    Producer["Producer: emit(event T)"] -->|snapshot subscribers| EventBus["Bus[T]\n(core/eventbus/eventbus.go)"]
    EventBus --> SyncSub["Subscribe(handler)"]
    EventBus --> FilteredSub["SubscribeFiltered(filter, handler)"]
    EventBus --> AsyncSub["SubscribeAsync(opts, handler)"]
```

In this flow, the bus takes a read-locked snapshot of current subscriptions and dispatches events accordingly.

*Sources: [core/eventbus/eventbus.go:11-61](), [core/eventbus/subscription.go:1-69]()*


---

## 2. Asynchronous Subscriptions and Backpressure Handling (`Subscription[T]`)

`Subscription[T]` objects handle asynchronous event consumption with bounded queues, cancellation, overflow detection, and failure containment [core/eventbus/subscription.go:30-173]().

### Internal Structure and Control Flow

```mermaid
graph TD
    BA["Bus.SubscribeAsync(opts, handler)"] --> SUB["Subscription[T]"]
    SUB --> enqueue["enqueue(event T)"]
    enqueue --> run["run() background worker loop"]
    run --> Handler["handler(T) error"]
    Handler --> abort["abortLocked(error)"]
    abort --> StopChan["closed stopped channel"]
```

- `enqueue` accepts events from the bus, applying filter and size checks before storing them in the queue.  
- `run` executes in a background goroutine, pulling queued items and invoking handlers serially.  
- Panics or errors trigger `abortLocked` which terminates the subscription cleanly without affecting others.

### Admission Control Pipeline
When enqueuing a published event:
1. Check configured **filter predicate**; drop events failing the filter immediately [core/eventbus/subscription.go:87-89]().
2. If `MaxBytes` is set, compute event size using `Size` callback. Size overflows abort the subscription or drop the event [core/eventbus/subscription.go:90-100]().
3. When `Clone` is specified, clone the event on enqueue to avoid ownership conflicts between publisher and subscriber [core/eventbus/subscription.go:101-110](), [core/eventbus/subscription_test.go:21-45]().

If queue capacity is full, the subscription aborts with `ErrOverflow`. Overflow triggers increment of a dropped message counter and invokes the configured `OnDrop` callback. This failure is isolated to the subscription, preventing ripple failures to other consumers or the publisher [core/eventbus/subscription.go:97-114]().

### Panic Protection

Every handler invocation and main enqueue operation is guarded by `protect()`, recovering panics and converting them to errors `"eventbus: subscriber panic: ..."` to safeguard the host process [core/eventbus/subscription.go:71-78]().

```go
func protect(fn func() error) (err error) {
	defer func() {
		if p := recover(); p != nil {
			err = fmt.Errorf("eventbus: subscriber panic: %v", p)
		}
	}()
	return fn()
}
```

On panic, the subscription is aborted and an error is reported via the subscription's `OnError` callback, which telemetry loggers or diagnostic handlers can consume [core/eventbus/subscription.go:116-148]().

*Sources: [core/eventbus/subscription.go:30-173](), [core/eventbus/subscription_test.go:1-127]()*


---

## 3. Agent Operations Protocol (AOP) Event Emission Pipeline

Agent runtime components emit structured events conforming to the AOP protobuf schema. These events are published on a typed event bus for consumption by multiple downstream services (TUI, web frontends, telemetry).

### `aopEmitter` - Event Emission Wrapper

The `aopEmitter` struct wraps an `eventbus.Bus[*aop.Event]` and enriches each event with monotonic sequence numbers, session and turn IDs, timestamps, ensuring a canonical, ordered event stream [agent/aop_emit.go:20-70]().

The emitter increments sequence counters atomically and timestamps events on emission. It surfaces methods like:

- `EmitTurnStart`
- `EmitMessage`
- `EmitToolCall`
- `EmitTurnEnd`
- `EmitSessionStart`
- `EmitSessionEnd`

providing well-defined event lifecycle boundary markers for consumers.

### Event Flow Diagram

```mermaid
graph TD
    AOPEmitter["aopEmitter\n(agent/aop_emit.go)"] --> emit["emit(event *aop.Event)"]
    emit --> EventBus["Bus[*aop.Event]\n(core/eventbus/eventbus.go)"]
    EventBus --> TUI["Terminal Console / TUI\n(pkg/runner)"]
    EventBus --> Web["Web ConnectRPC / WebSocket\n(pkg/runner)"]
    EventBus --> Recorder["JSONL Recorder\n(pkg/exts/telemetry/extension.go)"]
```

### Event Types Emitted Include

| Event Type     | Description                              |
|----------------|------------------------------------------|
| `SessionStarted`  | Agent session start boundary          |
| `SessionEnded`    | Agent session termination             |
| `TurnStarted`     | Start of an agent interaction turn   |
| `TurnEnded`       | End of turn, capture stop reasons and token metrics |
| `Message`         | Full text messages (user/assistant)  |
| `MessageDelta`    | Partial incremental text outputs     |
| `ToolCall`        | Tool invocation requests              |
| `ToolResult`      | Tool execution results and errors    |

These events let downstream consumers reconstruct session and turn boundaries, track token usage, and produce rich real-time or deferred UI and telemetry views.

*Sources: [agent/aop_emit.go:23-70](), [core/eventbus/eventbus.go:1-61](), [pkg/exts/telemetry/extension.go:20-130]()*

---

## 4. Traffic Event Integration and Storage Policies

Traffic events, including network and MITM proxy flows, integrate into this same event bus abstraction without separate events or serialization formats. Traffic capture components publish events aligned with the event bus contract and AOP namespaces [docs/traffic-events.md:1-87](), [core/config/traffic.go:1-32]().

### Local Storage Options

The platform supports two primary modes for traffic body persistence, configurable via `TrafficOptions` [core/config/traffic.go:5-32]():

| Setting      | Description                                                      |
|--------------|------------------------------------------------------------------|
| `none`       | Memory-only storage with metadata and small preview limits; no disk journaling |
| `disk`       | Full disk-based capture of body chunks with metadata journal file `.aiscan/mitm/capture/body` + `flows.jsonl` |

The body storage policy influences both resource usage and persistence durability.

```go
func (c TrafficOptions) Normalize() (TrafficOptions, error) {
	if c.BodyStorage == "" {
		c.BodyStorage = "none"
	}
	if c.BodyStorage != "none" && c.BodyStorage != "disk" {
		return c, fmt.Errorf("traffic body_storage must be none or disk")
	}
    ...
}
```

*Sources: [core/config/traffic.go:12-32](), [docs/traffic-events.md:14-43]()*

---

## 5. Telemetry Logging via JSONL Output (`pkg/exts/telemetry`)

The telemetry extension serializes and persists the canonical event stream (`*aop.Event`) as a newline-delimited JSON (JSONL) file written incrementally during runtime [pkg/exts/telemetry/extension.go:1-216]().

### Implementation Details

- The extension subscribes asynchronously to the global event stream with a bounded queue and applies optional flow control [pkg/exts/telemetry/extension.go:101-117]().
- Output file is opened with exclusive create flags, preventing overwrites. Existing files cause Load to fail to avoid clobbering [pkg/exts/telemetry/extension.go:62-77]().

- Event messages are marshaled to JSON with protojson using `UseProtoNames=true` to maintain consistent field names compatible with protobuf serialization [pkg/exts/telemetry/extension.go:122-140]().
- Thread-safe flush and sync is supported to make recently admitted events durable on disk without stopping admission [pkg/exts/telemetry/extension.go:155-185]().
- Shutdown drains queues, closes subscriptions cleanly, and closes the output file with synchronization [pkg/exts/telemetry/extension.go:187-216]().

This persistent stream file is the canonical audit trail for agent runs, replayable offline or ingestible by external tools.

---

### Telemetry Extension Lifecycle Diagram

```mermaid
graph TD
    Events["*core/events.Stream"] --> Sub["SubscribeAsync(*aop.Event)"]
    Sub --> TelemetryExt["Telemetry Extension\n(pkg/exts/telemetry/extension.go)"]
    TelemetryExt --> File["File Handle (exclusive)"]
    TelemetryExt --> WriteJSONL["Marshal ProtoJSON + Write to File"]
    TelemetryExt --> FlushSync["Flush + Sync"]
    TelemetryExt --> Close["Close Subscription + File"]
```

*Sources: [pkg/exts/telemetry/extension.go:22-216](), [core/events/events.go:12-40]*

---

## 6. Startup Diagnostics and Panic Recovery

- The event bus uses the `protect()` function to wrap all user callbacks and enqueue operations, preventing panics in subscribers from propagating and killing the host.  
- When a panic occurs, the subscription aborts itself gracefully and reports the error to the registered `OnError` handler for logging or diagnostics [core/eventbus/subscription.go:71-78]().  
- This design supports hot-pluggable listeners that cannot compromise host stability.

---

## 7. How AOP Events Flow Through the Event Bus

The overall data flow from natural language operations to observable events in the codebase can be summarized as follows:

```mermaid
flowchart TD
    NL["Natural Language Input\n(User / System Prompts)"] --> Agent["Agent Runtime\n(agent/session/session.go)"]
    Agent --> AopEmit["aopEmitter.Emit(event *aop.Event)\n(agent/aop_emit.go)"]
    AopEmit --> EventBus["EventBus[*aop.Event]\n(core/eventbus/eventbus.go)"]
    EventBus --> TUI["Terminal User Interface\n(pkg/runner/console.go, pkg/runner)"]
    EventBus --> WebUI["Web ConnectRPC / WebSocket\n(pkg/runner, pkg/web)"]
    EventBus --> TelemetryRec["Telemetry Recorder\n(pkg/exts/telemetry/extension.go)"]
```

This pipeline ensures that every conversational turn, message, and tool call in the agent loop is emitted as a typed event and consumed consistently by:

- The Terminal UI for live display  
- Web clients for remote session visualization  
- Persistent JSONL records for auditing and offline analysis  

This uniform event-driven architecture enables multi-channel observability and extensibility.

*Sources: [agent/aop_emit.go:23-70](), [core/eventbus/eventbus.go:1-61](), [pkg/exts/telemetry/extension.go:20-130](), [examples/session/main.go:10-90]()*

---

# Summary Table of Core Code Entities

| Code Entity                         | Role and Description                                                      | Key File(s) and Lines                        |
|-----------------------------------|---------------------------------------------------------------------------|---------------------------------------------|
| `core/eventbus.Bus[T]`             | Generic typed event bus with sync and async subscriptions                 | `core/eventbus/eventbus.go:11-61`           |
| `core/eventbus.Subscription[T]`   | Individual subscription with async, queueing, filtering, overflow control | `core/eventbus/subscription.go:30-173`      |
| `agent/aopEmitter`                 | Agent event emitter wrapping event bus with sequencing and stamps         | `agent/aop_emit.go:20-70`                    |
| `pkg/exts/telemetry.Extension`    | Telemetry extension that logs events to JSONL                              | `pkg/exts/telemetry/extension.go:20-216`   |
| `agent/session.Session`            | Agent session managing conversation state and producing AOP events        | `agent/session/session.go` (referenced)     |
| `pkg/harness.Harness`              | Composition root exposing event bus and runtime access                    | `pkg/harness/harness.go:40-198`              |

---

This detailed event bus and telemetry design provides a strongly-typed, asynchronous, and recoverable framework underpinning the entire aiscan platform’s event-driven observability and recording capabilities.

---

**Sources:**  
- `core/eventbus/eventbus.go:1-61`  
- `core/eventbus/subscription.go:1-173`  
- `core/eventbus/subscription_test.go:1-127`  
- `agent/aop_emit.go:20-70`  
- `pkg/exts/telemetry/extension.go:1-216`  
- `core/config/traffic.go:5-32`  
- `examples/session/main.go:10-90`  
- `docs/architecture.md:7-60`

---

# Page: Command Execution Framework

# Command Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/profile.go](cmd/agent/profile.go)
- [cmd/harness/testdata/neutralhost/main.go](cmd/harness/testdata/neutralhost/main.go)
- [core/tool/command_registry.go](core/tool/command_registry.go)
- [pkg/exts/files/extension.go](pkg/exts/files/extension.go)
- [pkg/exts/terminal/extension.go](pkg/exts/terminal/extension.go)
- [tools/terminal/bash.go](tools/terminal/bash.go)
- [tools/terminal/bash_syntax.go](tools/terminal/bash_syntax.go)
- [tools/terminal/bash_syntax_test.go](tools/terminal/bash_syntax_test.go)
- [tools/terminal/bash_test.go](tools/terminal/bash_test.go)
- [tools/terminal/foreground_windows_test.go](tools/terminal/foreground_windows_test.go)

</details>



## Purpose and Scope

The Command Execution Framework is the core subsystem for executing commands within the aiscan platform. It serves to bridge user or agent intent to actual execution on the host environment, handling both traditional shell commands and a rich set of pseudo-commands such as security scanners, operational verbs, and interactive tools.

This framework orchestrates command routing via a central `CommandRegistry`, supports Bash shell syntax interoperability through the `BashTool` facade, manages tool lifecycle and capability injection, and implements file operation telemetry to ensure comprehensive auditing and integration with LLM-driven agents.

As a parent page, this overview highlights the primary components and their relationships. Detailed technical material and usage patterns can be found in the child pages below:
- [BashTool and Pseudo-Command Routing](#3.1)
- [File Tools, Glob, and File Audit](#3.2)
- [Tool Registration and Extension Pattern](#3.3)


---

## Architecture Overview

The Command Execution Framework resides between agent natural language command intents and concrete tooling implementations. It manages the lifecycle and routing of commands via the `CommandRegistry`, which maps command names to executable code or shell-backed tools.

At the user/agent interface level, commands are expressed as text—either full shell syntax or pseudo-commands. The `BashTool` acts as the main executor and interpreter, distinguishing and dispatching commands into either shell execution or internal pseudo-command handlers.

File operations are delegated to specialized tools that also integrate with telemetry systems to audit usage and maintain state. Additionally, the framework supports a factory pattern for extension and dynamic tool registration, enabling modular growth of command capabilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentIntent["Agent Command Intent (text)"]
        FileIntent["File Operation Intent"]
    end

    subgraph "Code Entity Space"
        AgentIntent -->|Execute(ctx, args)| BashTool["tools/terminal.BashTool"]
        BashTool -->|Resolve Command| CommandRegistry["core/tool.CommandRegistry"]
        CommandRegistry -->|Execute Pseudo-Command| CommandImpl["commands.Command"]
        CommandRegistry -->|Invoke File Tools| FileTools["tools/files.*Tool"]
        BashTool -->|Audit Entangled File Ops| FileAudit["tools/files.FileAudit"]
    end
```

---

## 3.1. BashTool and Pseudo-Command Routing

`BashTool` is a high-level executor facade that simplifies command execution for the agent runtime. It processes arbitrary POSIX shell commands as well as pseudo-commands registered in the `CommandRegistry`.

- **Command Token Resolution:** `BashTool` parses the command string into tokens and queries the registry to identify if the leading token is a known pseudo-command.
- **Pseudo-command Interception:** Recognized commands are directly routed to their Go implementations bypassing the shell, avoiding overhead and enabling richer behaviors.
- **Shell Syntax Handling:** If not intercepted, commands execute via shell interpreters, supporting full pipelines, conditionals, background execution, and redirections.
- **Foreground vs Background Execution:** The `wait` and `timeout` semantics enable fine-grained control over command runtime, including detaching and background monitoring.
- **PTY Session Management:** Interactive commands and sessions employ `tmux.Manager` to maintain multiplexed PTY states and incremental output streaming.
- **Background Monitor Pattern:** Long-running background processes are managed via a notification and inbox pattern to safely track and retrieve results asynchronously.

This component ensures seamless integration between shell command richness and the internal tool ecosystem, critical for powering autonomous agent workflows.

For deep dive details, see [BashTool and Pseudo-Command Routing](#3.1).

Sources: `tools/terminal/bash.go:51-216`[], `tools/terminal/bash_syntax.go:17-42`[]

---

## 3.2. File Tools, Glob, and File Audit

File system interaction within command execution is handled by a set of specialized tools:

- **ReadTool, WriteTool, GlobTool, ListTool:** These encapsulate file reading, writing, pattern matching, and directory listing. They support virtual file readers such as skill-injected content and binary detection for safe operations.
- **FileAudit System:** A telemetry component that tracks every file access operation, auditing tool usage, recording snapshots, and publishing file access events on the `aop/file` protocol.

This reliability and observability network ensures all file manipulations are accounted for, vital for secure and auditable autonomous operation.

For full coverage on file manipulation commands, telemetry, mount/path scoping, and protocol integration, see [File Tools, Glob, and File Audit](#3.2).

Sources: `pkg/exts/files/extension.go:12-48`[], (implied file tools from other modules)

---

## 3.3. Tool Registration and Extension Pattern

The framework provides a standardized approach for adding tools and commands:

- **Extension/Load Pattern:** Tools and command sets are declared as extensions implementing lifecycle hooks (`Load`, `Close`) with dependency injection through the harness graph.
- **Capability Contribution via Typed Points:** Each tool registers its capabilities by contributing to typed resource Points such as `Tool`, `Command`, `CommandExecutor`, etc.
- **Dependency Injection:** The `Deps` pattern enables automatic provision of required resources (e.g., hooks registry, egress endpoints, command registry) ensuring tools compose cleanly.
- **Tool Groups:** Predefined groups support modular tool sets including core utilities, scanners, browsers, and proxies, arranged for flexible activation.
- **CommandRegistry and ToolRegistry Abstractions:** These hold command definitions and executor implementations, managing command lifecycles, concurrency safety, and event hooks.

This pattern allows for seamless extensibility of the command ecosystem, enabling developers and modules to introduce new pseudo-commands, shell extensions, and operational verbs that integrate deeply with the aiscan runtime.

For a detailed guide on tool contribution, factory usage, and extension lifecycles, see [Tool Registration and Extension Pattern](#3.3).

Sources: `core/tool/command_registry.go:23-215`[], `pkg/exts/terminal/extension.go:18-131`[], `pkg/exts/files/extension.go:12-48`[]

---

# Summary Diagram: Command Execution Flow Relation

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommandText["Command Text (shell or pseudo)"]
        FileOps["File Operation Requests"]
    end

    subgraph "Code Entity Space"
        BashTool["tools/terminal.BashTool"]
        CommandRegistry["core/tool.CommandRegistry"]
        PseudoCmds["commands.Command (Pseudo-Commands)"]
        FileTools["tools/files.*Tool"]
        FileAudit["tools/files.FileAudit"]
        HooksRegistry["core/hooks.Registry"]
        EgressEndpoint["core/egress.Endpoint"]
    end

    CommandText --> BashTool
    BashTool --> CommandRegistry
    CommandRegistry --> PseudoCmds
    CommandRegistry --> FileTools
    FileTools --> FileAudit
    BashTool --> HooksRegistry
    BashTool --> EgressEndpoint
```

The diagram shows the path from raw command string input through the BashTool facade, command resolution via CommandRegistry, execution of either pseudo-commands or file tools, and finally file access auditing. Supports event hooks and egress configuration for network proxying.

---

# References to Child Pages

| Section | Description |
|---------|-------------|
| [BashTool and Pseudo-Command Routing](#3.1) | Focuses on `BashTool.Execute`, routing logic, shell syntax handling, pipeline/foreground/background execution, PTY via `tmux.Manager`, incremental streaming, and inbox monitor pattern. |
| [File Tools, Glob, and File Audit](#3.2) | Details specific file tools (`ReadTool`, `WriteTool`, `GlobTool`), virtual file readers, binary detection, file audit telemetry, mount scoping, and protocol messages for file access. |
| [Tool Registration and Extension Pattern](#3.3) | Explains the `Extension` lifecycle, capability points, dependency injection, command/tool grouping, and how to extend aiscan with new tools. Covers core abstractions like `Tool`, `Command`, `Executor`, and registries.|

---

# Summary

This Command Execution Framework is a foundational subsystem bridging the aiscan platform's natural language-driven agent command intents to robust, extensible native tooling and shell execution. Its layered design with `BashTool` for execution, `CommandRegistry` for routing, and tooling/factory patterns for extensibility enable powerful, observable, and maintainable command runtime infrastructure.

For implementation specifics and usage patterns, refer to the linked child pages above.

---

**Sources:**  
- `tools/terminal/bash.go:1-216`  
- `tools/terminal/bash_syntax.go:17-42`  
- `core/tool/command_registry.go:23-215`  
- `pkg/exts/terminal/extension.go:18-131`  
- `pkg/exts/files/extension.go:12-48`

---

# Page: BashTool and Pseudo-Command Routing

# BashTool and Pseudo-Command Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/profile.go](cmd/agent/profile.go)
- [cmd/harness/testdata/neutralhost/main.go](cmd/harness/testdata/neutralhost/main.go)
- [core/tool/command_registry.go](core/tool/command_registry.go)
- [docs/developer/command-runtime.md](docs/developer/command-runtime.md)
- [pkg/exts/files/extension.go](pkg/exts/files/extension.go)
- [pkg/exts/terminal/extension.go](pkg/exts/terminal/extension.go)
- [third_party/proc/winpty_windows.go](third_party/proc/winpty_windows.go)
- [tools/terminal/bash.go](tools/terminal/bash.go)
- [tools/terminal/bash_syntax.go](tools/terminal/bash_syntax.go)
- [tools/terminal/bash_syntax_test.go](tools/terminal/bash_syntax_test.go)
- [tools/terminal/bash_test.go](tools/terminal/bash_test.go)
- [tools/terminal/foreground_windows_test.go](tools/terminal/foreground_windows_test.go)
- [tools/terminal/tmux_test.go](tools/terminal/tmux_test.go)

</details>



## Purpose and Scope
This page provides a detailed technical explanation of the command execution subsystem centered on `BashTool` (defined in `tools/terminal/bash.go`) and its interaction with `CommandRegistry` (`core/tool/command_registry.go`). We cover the complete lifecycle of command execution, including command token resolution, how internal pseudo-commands are intercepted, shell syntax stripping, pipeline handling scenarios for combinations of builtins and shell commands, execution in foreground and background modes, PTY session management through the `tmux.Manager` abstraction, incremental output streaming using tmux capture features, and the background monitor inbox pattern that integrates with the agent runtime.

Sources:  
`tools/terminal/bash.go`, `core/tool/command_registry.go`, `tools/terminal/bash_syntax.go`, `tools/terminal/bash_test.go`, `tools/terminal/tmux_test.go`, `pkg/exts/terminal/extension.go`

---

## 1. BashTool Architecture and Execution Lifecycle

`BashTool` implements the primary shell interface combining Unix shell semantics and in-process "pseudo-commands." These pseudo-commands represent internal capabilities exposed as first-class commands, such as security scanners (`gogo`, `spray`) or `tmux` session management commands. The tool allows calling either standard shell commands or intercepting and executing internal commands directly.

The lifecycle starts with the `BashTool.Execute` method, which accepts a JSON argument string, parses it into the typed `BashArgs` struct, then validates the arguments and command [tools/terminal/bash.go:207-216]().  
`BashArgs` supports:

- `Command` string: full shell command or pseudo-command invocation.  
- `Wait` int: foreground waiting seconds (0 means wait until completion), >0 means wait that many seconds then background the command without canceling.  
- `Timeout` int: maximum runtime seconds, with `0` meaning unlimited (if explicitly set), otherwise default 600 seconds timeout.  

The parsing preserves the distinction between explicit zero timeout and omitted timeout using the internal `timeoutSet` flag [tools/terminal/bash.go:168-187]().

After parsing, `BashTool.Execute` processes the command string by:

1. Handling blank or comment-only commands as no-op successful results.  
2. Parsing the command into a shell AST (`mvdan.cc/sh/v3/syntax`) for tokenization and pipeline splitting.  
3. Inspecting for pseudo-command usage or falling back to full shell execution.  

```mermaid
graph TD
    NL["Natural Language Command Input (JSON argv)"]
    ParseArgs["coretool.ParseArgs[BashArgs](arguments)"]
    Validate["BashArgs.Validate()"]
    CheckBlank["Is Command Blank or Comment?"]
    ExitOk["Return success Result"]
    ParseAST["Parse Shell AST (mvdan.cc/sh/v3/syntax)"]
    ResolveCmd["Resolve First Token: Pseudo-Command?"]
    ExecuteCmd["Execute (builtin/registered) or shell command"]
    ForegroundOrBackground["Foreground/Background Execution"]
    TmuxSession["Manage PTY Session via tmux.Manager"]

    NL --> ParseArgs --> Validate --> CheckBlank
    CheckBlank -- No --> ParseAST --> ResolveCmd --> ExecuteCmd --> ForegroundOrBackground --> TmuxSession
    CheckBlank -- Yes --> ExitOk
```
*Figure 1.1: BashTool Execution Lifecycle*

Sources:  
`tools/terminal/bash.go:207-216`  
`tools/terminal/bash.go:160-201`  
`tools/terminal/bash_syntax.go:11-65`

---

## 2. Command Token Resolution and Pseudo-Command Interception

When the shell AST is parsed, `BashTool` attempts to resolve the first command token to an internal pseudo-command registered in the `CommandRegistry` or else treats the invocation as a shell command. One key recognition step is the `resolve` function, which maps a token string to a registered command, if any.

- If resolved to a pseudo-command, `BashTool` bypasses running it in the shell interpreter and calls `CommandRegistry.Execute` directly with the tokenized argument vector [core/tool/command_registry.go:196-214, 130-194]().  
- If not found in the registry, the command is executed by the shell interpreter subprocess.

Pseudo-commands benefit from being able to execute in-process, avoid shell quoting headaches, and are more efficient, while full shell commands run as external processes.

Additionally, the execution path for pseudo-commands includes a recovery mechanism; panics during `Command.Run` are caught and logged (including stack traces) without crashing the entire agent runtime [core/tool/command_registry.go:158-174]().

```mermaid
graph TD
    CmdInput["Input command line tokens (bash -> args array)"]
    RegistryGet["CommandRegistry.Get(name)"]
    Found["Found Command?"]
    CmdRun["Invoke Command.Run(ctx, execution)"]
    ShellExec["Invoke shellCommandAdapter.Execute()"]
    ReturnResult["Return command Result"]

    CmdInput --> RegistryGet --> Found
    Found -- Yes --> CmdRun --> ReturnResult
    Found -- No --> ShellExec --> ReturnResult
```
*Figure 2.1: Pseudo-Command Interception vs Shell Execution*

Sources:  
`core/tool/command_registry.go:196-214, 130-194`  
`tools/terminal/bash.go:207-216`

---

## 3. Shell Syntax Stripping and Pipeline Handling

Because shell syntax can be complex, when executing pseudo-commands, `BashTool` restricts allowed shell syntax constructs. It uses syntax parsing to extract and validate whether commands are "literal" invocations without complex shell expansions or redirections.

### Shell Syntax Stripping

`BashTool` applies functions like `literalBuiltin` and `literalExternal` to parse commands:

- `literalBuiltin`: Recognizes a single plain command statement without environment assignments or expansions and resolves if its first token maps to a pseudo-command [tools/terminal/bash_syntax.go:17-42]().  
- `literalExternal`: Used when the command is not a pseudo-command but is a single literal external command without shell expansions, suitable for direct external execution.  

These helpers reject compound statements with negation, backgrounding, coprocesses, disowns, and any redirections [tools/terminal/bash_syntax.go:67-69]().

### Pipeline Handling: Builtin|Shell and Shell|Builtin

`BashTool` supports limited pipeline formations between pseudo-commands and shell commands, specifically:

- Pseudo-command output can pipe into shell commands (e.g., `gogo -p 80 | grep open`).  
- Shell commands can pipe into pseudo-commands (less common) but complex pipelines mixing multiple pseudo-commands connected with shell logic (`&&`, `||`) are rejected.

### Rejected Syntax Cases

The following shell operator usage is rejected with explicit error messages during validation in tests:

| Operator / Construct | Status  | Enforcement / Handling                                  |
| -------------------- | ------- | ----------------------------------------------------- |
| Single Pipe (`|`)     | Supported | Allowed as the sole pipe between pseudo-command and shell |
| Double Pipe (`||`)    | Rejected | Command chaining error returned; shell pipes hint [tools/terminal/bash_test.go:186-189]() |
| Redirections (`>`, `>>`, `2>`, `&>`) | Rejected | Fails with file redirection error [tools/terminal/bash_test.go:187-190]() |
| Command chaining (`&&`, `;`) | Rejected | Command chaining not permitted for pseudo-commands [tools/terminal/bash_test.go:191-192]() |

This enforces the command is a simple pipeline from pseudo-command to shell command and not a complex shell expression to avoid quoting/evaluation ambiguities.

Sources:  
`tools/terminal/bash_syntax.go:17-70`  
`tools/terminal/bash_test.go:150-206`

---

## 4. Foreground/Background Execution and PTY Session Management

`BashTool` manages command execution sessions through the `tmux.Manager` abstraction that wraps OS PTY sessions. This layer allows foreground execution with blocking or incremental streaming and background execution with process continuation.

Key parameters:

- `BashArgs.Wait` governs execution mode:
  - `Wait = 0`: Foreground, block until command completion or cancellation.  
  - `Wait > 0`: Block for `Wait` seconds, then background the process, returning session info without killing the process.  

- `Timeout` limits maximum runtime for foreground or background jobs.

`tmux.Manager` provides:

- Session creation when launching commands in a PTY (using `newSession` in `tmux` command).  
- Tracking PTY process lifecycle with real IDs, input, resize handling, and terminal signals.  
- Detached sessions that continue after backgrounding pass cancellation control to the process manager.  
- Logical exit code management updated in `proc.Info.Status` and maintained for both interpreter-style and literal PTY processes.  

The foreground execution blocks on `tmux.Manager.Done(sessionID)` which monitors PTY session completion or cancellation triggered by context [tools/terminal/bash.go:26-32], [tools/terminal/tmux_test.go:145-177]().

```mermaid
graph TD
    StartExec["BashTool.Start(ctx, ... , BashExecOptions)"]
    TmuxSession["tmux.Manager.NewSession() creates PTY"]
    SpawnProc["Spawn PTY process"]
    WaitCondition{"Wait parameter > 0?"}
    WaitTimeout["Wait with timeout period"]
    Detach["Detach session, run in background"]
    ReturnInfo["Return execution info with session ID"]

    StartExec --> TmuxSession --> SpawnProc --> WaitCondition
    WaitCondition -- Yes --> WaitTimeout --> ReturnInfo
    WaitCondition -- No --> Detach --> ReturnInfo
```
*Figure 4.1: Foreground/Background Execution Flow with PTY via tmux.Manager*

Sources:  
`tools/terminal/bash.go:26-35`  
`tools/terminal/tmux_test.go:130-190`

---

## 5. Incremental Output Streaming and Background Monitor Inbox Pattern

To efficiently handle long-running background commands without saturating the agent's context window, `BashTool` integrates with incremental output streaming via `tmux.Manager` capturing mechanisms.

- `tmux.Manager` captures PTY session output through `capture-pane` commands with options to read only new output since the last cursor position (`--new`) or the entire buffer (`--full`) [tools/terminal/tmux.go:225-239]().

- Output retrieval can be limited by number of lines `-n N` or bytes `-c C`.

- This incremental capture allows streaming command output progressively to the frontend or activity monitor and supports graceful session termination.

- Further, when combined with `FileAudit` extensions, `BashTool` captures filesystem delta snapshots before and after command execution to track file creation/modification by shell script commands not internal to the pseudo-command system [tools/terminal/bash.go:52-74]().

- Background jobs periodically send status updates back into the agent's inbox every 10 seconds via a monitor goroutine (`monitorInterval = 10s`) [tools/terminal/bash.go:26-32]() to maintain live state in the agent runtime during asynchronous command execution.

Sources:  
`tools/terminal/bash.go:26-74`  
`tools/terminal/tmux.go:225-239`  
`pkg/exts/terminal/extension.go:40-96`  

---

# Summary Diagram: From Natural Language Scripts to PTY Sessions and Output

```mermaid
flowchart TB
    NLInput["Natural Language Command (JSON)"]
    BashExec["BashTool.Execute(ctx, args)"]
    ParseArgs["Parse & Validate BashArgs"]
    ASTParse["Parse Shell Syntax (mvdan.cc/sh)"]
    CommandResolve["Resolve First Token (pseudo-command?)"]
    PseudoCommand["Execute Internal Command (CommandRegistry.Execute)"]
    ShellCommand["Run shellCommandAdapter.Execute"]
    TmuxMgr["-> tmux.Manager <PTY Session>"]
    WaitHandling["Foreground / Background Wait Handling"]
    OutputStream["Incremental Output Capture (tmux capture)"]
    FileAudit["Optional: FileAudit Snapshot Diff"]
    RuntimeInbox["Background Monitor Inbox Updates"]

    NLInput --> BashExec --> ParseArgs --> ASTParse --> CommandResolve
    CommandResolve -- PseudoCmd --> PseudoCommand --> TmuxMgr --> WaitHandling --> OutputStream --> RuntimeInbox
    CommandResolve -- ShellCmd --> ShellCommand --> TmuxMgr --> WaitHandling --> OutputStream --> RuntimeInbox
    WaitHandling --> FileAudit
```
*Figure 6.1: End-to-End Flow from Input Command String to Managed PTY Execution, Output Streaming, and Background Monitoring*

---

# References and Further Reading

- `tools/terminal/bash.go`: Core BashTool implementation and Execute lifecycle, command argument parsing, foreground/background semantics and timeout [lines: 1-216]().  
- `core/tool/command_registry.go`: CommandRegistry pseudo-command resolution and safe execution [lines: 24-215]().  
- `tools/terminal/bash_syntax.go`: Shell command AST parsing utilities and literal command detection [lines: 11-70]().  
- `tools/terminal/bash_test.go`: Extensive behavior and syntax tests covering pseudo-command restrictions, proxy injection, and pipeline validation [lines: 1-206]().  
- `tools/terminal/tmux.go` and `tools/terminal/tmux_test.go`: PTY session management implementation and tests (not shown fully, consult for `tmux.Manager`) [test lines: 1-219]().  
- `pkg/exts/terminal/extension.go`: How BashTool is composed into extension graphs with egress and registry integration [lines: 19-132]().

---

# Summary

`BashTool` is a sophisticated command execution facade blending classic shell semantics and extended pseudo-command execution. It manages careful resolution of commands to internal or external execution, enforces strict shell syntax rules for internal tooling pipelines, manages PTY sessions and backgrounding through a `tmux.Manager`, streams output incrementally to avoid resource exhaustion, and integrates with monitoring patterns that keep the agent runtime informed during prolonged asynchronous executions. This design enables a powerful, extensible, and secure runtime for the aiscan penetration testing framework.

Sources:  
`tools/terminal/bash.go`, `core/tool/command_registry.go`, `tools/terminal/bash_syntax.go`, `tools/terminal/bash_test.go`, `tools/terminal/tmux_test.go`, `pkg/exts/terminal/extension.go`

---

# Page: File Tools, Glob, and File Audit

# File Tools, Glob, and File Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/file/protocol.pb.go](aop/file/protocol.pb.go)
- [pkg/exts/files/extension_test.go](pkg/exts/files/extension_test.go)
- [tools/files/README.md](tools/files/README.md)
- [tools/files/fs.go](tools/files/fs.go)
- [tools/files/glob_scope_test.go](tools/files/glob_scope_test.go)
- [tools/files/list.go](tools/files/list.go)
- [tools/files/list_test.go](tools/files/list_test.go)
- [tools/files/mount.go](tools/files/mount.go)
- [tools/files/mount_test.go](tools/files/mount_test.go)
- [tools/files/path_test.go](tools/files/path_test.go)
- [tools/files/range.go](tools/files/range.go)

</details>



This page covers the implementation and integration of file manipulation tools within the `tools/files` package and their exposure through the `pkg/exts/files` extension. It includes the detailed behavior of the core file operations: reading, writing, directory listing, and glob pattern matching, as well as virtual file mounts and the telemetry system capturing file access events (`FileAudit`). Additionally, it describes the protocol messages defined in `aop/file` used for file access synchronization.

---

## 1. Files Resource and Scoped Filesystem Access

At the core lies the `tools/files` package, which implements a bounded filesystem access abstraction under a single root directory. The primary business type is `Files` which exposes methods such as `Read`, `Write`, `List`, and `Glob` with filesystem policy enforcement. A separate `Resource` type owns the lifecycle of the filesystem root handle and the mounted virtual filesystems (skills, runtime docs, etc.) [tools/files/fs.go:4-168]().

### Configuration and Mounts

- `Config` specifies the root absolute directory, size bounds (`MaxBytes`), read-only flags, and a map of read-only virtual mounts (`Mounts`) mapped by URI prefix strings.  
- Mounts allow the system to overlay immutable virtual filesystems (such as embedded skill documents) at URI prefixes like `cyber://skills/`. This enables reading virtual files transparently via the same `Read` API.  
- Mount prefixes require a valid URI scheme with the format `scheme://path/`; the longest matching prefix wins when resolving virtual reads. Attempting to mount over an existing prefix is rejected [tools/files/fs.go:40-89](), [tools/files/mount.go:15-143]().

### Bounded Lifetime and Concurrency

- `Files` supports safe concurrent access with internal mutexes protecting lifetime, usage counts, and active mounts.  
- The root directory handle is opened only by `Resource.Open(ctx)` and closed by `Resource.Close(ctx)`.  
- Calls to `acquire()` and `release()` allow borrowing the root handle safely during file operations, respecting lifecycle cancellation or shutdown [tools/files/fs.go:139-159]().

---

## 2. Key File Operations

### Read

- `Files.Read()` supports reading local or mounted virtual files, rejecting non-regular files or those exceeding size limits.  
- Reads apply path normalization (`slashPath`) that converts system paths to slash-separated root-relative paths and prevents escaping the root or invalid paths.  
- Reads use bounded buffers per `MaxBytes` and can observe and record file access events asynchronously via `FileAudit` [tools/files/fs.go:163-234](), [tools/files/mount.go:85-143]().

### Write

- `Files.Write()` is strictly forbidden in read-only mode.  
- Writes are atomic by writing to a temporary file in the destination directory and renaming it (where supported) to preserve target content on failure.  
- Writes do NOT implicitly create parent directories. Size limits and path validation are strictly enforced.  
- Writes are synchronized with a mutation mutex to serialize concurrent operations.  
- Targeted edits are supported through `Files.Edit()`, which applies multiple textual patches after validating duplicates, overlaps, and old text matches [tools/files/fs.go:239-324](), [tools/files/path_test.go:35-167]().

### List and Glob

- `Files.List()` enumerates directory entries with a limit (`maxListEntries` = 20,000) to mitigate excessive allocations or abuse. It uses `os.Root.Open` and `ReadDir` rather than naive `fs.WalkDir` to enforce partial reads and avoid reading full directories upfront.  
- `Files.Glob()` matches filenames against shell-style patterns using `path.Match` semantics (non-recursive; `**` is disallowed). It walks directory prefixes heuristically based on the pattern segments to reduce unnecessary traversal.  
- Glob results merge filesystem matches with the virtual globbers registered by mounts, capped by `limit` parameters.  
- Glob and List respect path normalization and root scoping, rejecting absolute or escape paths [tools/files/list.go:15-138]().

```mermaid
flowchart TD
    subgraph Filesystem[Filesystem Layer]
        ReadFile[Read(path), Write(path), List, Glob]
        Mount[Mount/Unmount fs.FS]
    end

    subgraph Resource[tools/files.Resource]
        Owns[Open/Close root, Manage mounts]
    end

    Resource -->|opens/closes| Filesystem

    Filesystem -->|normalizes path via| slashPath
    Filesystem -->|enforces bounds| SizeLimits
    Filesystem -->|records| FileAudit

    Filesystem -- Read --> VirtualMount[Virtual filesystem mounts (skills, runtime docs)]
    Filesystem -- Glob/Read --> MountFS[Virtual mounted filesystems]
```
*Figure 1: Files resource lifecycle and delegation to bounded filesystem with virtual mounts.*

Sources: [tools/files/fs.go:4-234](), [tools/files/mount.go:15-143](), [tools/files/list.go:15-138]()

---

## 3. Virtual File Readers and Globbers (Skills and Mounts)

Virtual filesystems are mounted `fs.FS` implementations associated to URI prefixes such as `cyber://skills/`. The `Files.readMount` method handles reading such virtual files by stripping the longest matching prefix and delegating to the mount's `fs.FS` handle, enforcing size and path validity [tools/files/mount.go:85-143]().

The skills system injects static embedded filesystems under `cyber://skills/` for prompts, runtime docs, and agent instructions, accessible transparently via read tool commands [pkg/exts/files/extension_test.go:25-43]().

Similarly, virtual globbing merges results from physical file glob matches with any virtual globbing contributions from these mounts or skills [pkg/commands/glob.go] (not shown).

---

## 4. File Access Scoping and Sanitization

The critical function `slashPath` validates and normalizes all user-supplied file paths, enforcing that paths are local and relative to the root directory and converted into slash-separated form. Paths with attempts to traverse outside the root (`..`) or absolute paths fail [tools/files/fs.go:26-38](), [tools/files/path_test.go:10-33]().

List and glob functions also reject patterns containing recursive wildcards (`**`) or nonlocal paths. These safeguards ensure all file operations stay strictly within the scoped workspace.

---

## 5. ReadTool and WriteTool Implementation Overview

The file tools for manipulation (`read`, `write`, `edit`, `list`, `glob`) are registered via the `pkg/exts/files` extension which owns the lifecycle for the `Files` resource and registers the tool implementations into the command registry [pkg/exts/files/extension_test.go:45-117]().

- `ReadTool` supports reading local or mounted files, detecting binary vs. text content, optionally paginating by lines, and serving embedded skill documents transparently via virtual mounts.  
- `WriteTool` supports full overwrite writes and targeted multi-patch edits with validation stages protecting against overlapping or mismatched patches.  
- `GlobTool` provides pattern matching with directory prefix heuristics and merging with virtual globbers.  
- `ListTool` performs directory listing with entry count bounds.

---

## 6. FileAudit: Asynchronous File Access Telemetry System

The `FileAudit` subsystem records file access operations (read, write, edit, create, delete) asynchronously to avoid blocking the main execution paths. It consumes a buffered channel of access observations with a fixed capacity (`auditQueueDepth = 512`) and drops excess events with an atomic drop count metric to preserve responsiveness [pkg/commands/file_audit.go:25-44, 64-67, 191-196]().

Shell operations trigger snapshot diffing of the work directory state to detect file changes and read footprints that cannot be tracked by fine-grained instrumentation [pkg/commands/file_audit.go:38-41, 123-170, 174-209]().

The recorded data includes file path, operation type (`AccessOp`), source attribution (`AccessSource`), data digests, and timestamps. This feeds into telemetry observability and enables audit trails for file changes in the agent's scope.

---

## 7. Protocol Messages in `aop/file`

The `aop/file` package defines protobuf messages representing file access operations and request/response schemas for remote file access over AOP namespaces.

### Enumerations

- `AccessOp`: Enumerates the type of file operation:

  - READ (1)
  - WRITE (2)
  - EDIT (3)
  - CREATE (4)
  - DELETE (5)
  
- `AccessSource`: Enumerates the origin of the observation:

  - TOOL (1): Directly observed inside the tool performing the action
  - SNAPSHOT (2): Inferred by snapshot diffing of directory state (shell operations)
  - CONTROL (3): Access requested by remote peers (not initiated locally)

### Key Messages

- `ReadRequest`: Requests file reads with optional offset and byte limits for partial reads [aop/file/protocol.pb.go:144-203]().  
- `WriteRequest`: Contains a path and data blob to overwrite the file fully [aop/file/protocol.pb.go:206-262]().

These protocols enable nodes and clients to synchronize file access actions, enforce work directory scoping, and relay file telemetry data reliably using the agent operations protocol namespaces [pkg/node/file_audit_test.go:62-65]().

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### Diagram 1: ReadTool Execution Path with Virtual File Readers and Binary Detection

```mermaid
graph TD
    Args["ReadArgs{Path}"] --> CondVirtual{strings.Contains(Path, "://")}
    CondVirtual -- Yes --> readVirtual["ReadTool.readVirtual()"]
    CondVirtual -- No --> osStat["os.Stat(resolvedPath)"]
    osStat -- Error --> tryVirtual["ReadTool.tryVirtualFallback()"]
    osStat -- OK --> checkImage["detectImageMime()"]
    checkImage -- Matched --> readImage["readImageFile()"]
    checkImage -- None --> checkBinary{"isBinaryFile()"}
    checkBinary -- True --> binaryResult["coretool.TextResult('[binary file]')"]
    checkBinary -- False --> readLines["ReadTool.readFileLines()"]

    readVirtual --> virtualReader["VirtualFileReader.ReadVirtual()"]
    tryVirtual --> virtualReader
```

*Figure 2: `ReadTool.Execute` decision flow including fallback to virtual file readers and handling of binary/image files.*

Sources: [pkg/commands/read.go:24-122](), [pkg/exts/files/extension_test.go:25-43]()

---

### Diagram 2: WriteTool `editFile` Patch Validation and Application Pipeline

```mermaid
graph TD
    Input["WriteArgs{Edits}"] --> readFile["Read original file content"]
    readFile --> phase1["Phase 1: Validate each EditPatch"]
    phase1 --> phase2["Phase 2: Detect overlapping edits"]
    phase2 --> Fork{"Overlap detected?"}
    Fork -- Yes --> error["Return coretool.ErrorResult (conflict)"]
    Fork -- No --> phase3["Phase 3: Apply edits (ReplaceAll first, then reverse order)"]
    phase3 --> writeFile["Write new contents, record FileAudit"]
    writeFile --> done["Return success result"]
```

*Figure 3: Validation and ordered application of patches in `WriteTool.editFile`.*

Sources: [pkg/commands/write.go:116-197]()

---

# Summary Table of File Tools and Abstractions

| Component               | Role                                              | Typical Source File(s)              |
|------------------------|--------------------------------------------------|-----------------------------------|
| `tools/files.Files`     | Core bounded filesystem access, path scoping, mounts, concurrency | tools/files/fs.go, mount.go, list.go |
| `ReadTool`              | File reading tool supporting local and virtual files, binary detection | pkg/commands/read.go              |
| `WriteTool`             | File write tool with overwrite and multi-patch edit modes | pkg/commands/write.go             |
| `GlobTool`              | Pattern-based file matching over physical and virtual FS | pkg/commands/glob.go              |
| `ListTool`              | Directory listing with entry count bounds          | tools/files/list.go               |
| `FileAudit`             | Asynchronous telemetry system recording file access operations | pkg/commands/file_audit.go        |
| `aop/file` protobuf     | Protocol definition for file access operations      | aop/file/protocol.pb.go           |
| `Mount FS`              | Virtual readonly FS mounts under URI prefixes       | tools/files/mount.go, pkg/exts/files/extension.go |

---

# Conclusion

The file tools subsystem tightly integrates bounded, scoped filesystem access with protocol-level telemetry and virtual filesystem mounts to support secure and extensible file read/write/list/glob operations within aiscan's agent ecosystem. Its design ensures safe operation within scoped roots, observes detailed access events asynchronously, and exposes a unified interface for both native and embedded file content consumption.

---

Sources:  
- tools/files/fs.go:4-234  
- tools/files/mount.go:15-143  
- tools/files/list.go:15-138  
- tools/files/path_test.go:10-33  
- pkg/exts/files/extension_test.go:25-117  
- pkg/commands/read.go:24-122  
- pkg/commands/write.go:116-197  
- pkg/commands/file_audit.go:25-44, 64-67, 123-170, 174-209, 191-196  
- aop/file/protocol.pb.go:25-262  
- pkg/node/file_audit_test.go:62-65

---

# Page: Tool Registration and Extension Pattern

# 3.3. Tool Registration and Extension Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/session/commands.go](agent/session/commands.go)
- [agent/session/runtime.go](agent/session/runtime.go)
- [agent/types.go](agent/types.go)
- [cmd/aiscan/bundle_test.go](cmd/aiscan/bundle_test.go)
- [cmd/aiscan/extensions.go](cmd/aiscan/extensions.go)
- [core/extension/README.md](core/extension/README.md)
- [core/extension/extension.go](core/extension/extension.go)
- [core/extension/func.go](core/extension/func.go)
- [pkg/cli/registry.go](pkg/cli/registry.go)
- [pkg/cli/registry_test.go](pkg/cli/registry_test.go)
- [pkg/config/flags.go](pkg/config/flags.go)
- [pkg/exts/arsenal/extension.go](pkg/exts/arsenal/extension.go)
- [pkg/exts/proton/extension.go](pkg/exts/proton/extension.go)
- [pkg/exts/scanner/available.go](pkg/exts/scanner/available.go)
- [pkg/exts/scanner/edition_full.go](pkg/exts/scanner/edition_full.go)
- [pkg/exts/scanner/edition_standard.go](pkg/exts/scanner/edition_standard.go)
- [pkg/exts/scanner/extension.go](pkg/exts/scanner/extension.go)
- [tools/proton/command.go](tools/proton/command.go)

</details>



This page explains the mechanism of tool registration and extension within the AIScan platform, focusing on the Extension/Load pattern, capability contribution via typed resource Points, the `Deps` dependency injection system, tool groups, extension activation, and how to extend the AIScan framework with new tools. It also covers core tool abstractions including `Tool`, `Command`, `Executor`, `CommandExecutor`, `ToolRegistry`, and `CommandRegistry`.

---

## Purpose and Scope

AIScan's architecture is highly modular. Its tools and capabilities are composed by registering Extensions that expose tool implementations and related commands. These Extensions declare their dependencies on shared runtime services and contribute resource Points — typed capabilities or configuration — to the global Scope, which are then made available to dependent Extensions.

This page details:

- The linear Extension loading lifecycle and the pivotal `Scope` and `Load()` interfaces.
- How Extensions contribute typed resources (Points) to the Scope.
- The `Deps` dependency injection bag used by tool factories.
- Distinct tool groups and their separation by capability IDs.
- The activation of Extensions and contribution of capabilities.
- How to extend AIScan with new tools by implementing core interfaces and registering factories.
- Core tool model abstractions: `Tool`, `Command`, `Executor`, `CommandExecutor`, `ToolRegistry`, and `CommandRegistry`.

---

## The Extension / Load Pattern

### Extension Interface and Scope

The core `Extension` interface from `core/extension` is minimalistic:

```go
type Extension interface {
    Load(*Scope) error
}
```

An Extension receives a pointer to a `Scope` on `Load()`. The Scope represents a linear lifecycle-bound registry of typed resource Points providing capabilities and shared services. There are no DAGs, dependencies with cycles, or hierarchical replacement. The order of Extension loading is fixed by the order of composition and implies dependency ordering: each Extension can borrow Points from prior Extensions but cannot affect later ones.

Resources declared via typed Points, using `extension.Define[T]` and contributed via `extension.Add[T]`, are registered within the Scope. Successfully loaded Extensions have their Points made available to those that follow, enabling dependency injection and extension composition.

Typical lifecycle:

1. Extensions are composed linearly and instantiated.
2. The `Set.Load(ctx)` method calls each Extension's `Load()` in sequence.
3. Resource Points are registered or borrowed from the Scope.
4. Load failure triggers rollback and cleanup.
5. After all Extensions load successfully, the system activates and becomes consistent.

The inverse order is used for Closing Extensions — cleaning up resources.

This design anchors capability contributions while minimizing complexity and runtime overhead.

---

### Typed Resource Points

A typed Point represents a capability or resource exposed by an Extension. Extensions can:

- **Define** a Point — declaring one type of resource.
- **Add** a resource instance to the Scope under a Point.
- **Use** a resource from the Scope (borrowing dependency).

For example, an Extension might:

- Define a typed Point for `telemetry.Logger`.
- Add a concrete Logger to the Scope.
- Other Extensions can subsequently `Use[telemetry.Logger]` to depend on that Logger.

This pattern replaces traditional interface registries or dependency injection frameworks with a simple, type-safe, lifecycle-scoped mechanism.

---

### Data Flow Illustration

```mermaid
graph LR
    Ext1["Extension A: Defines Point Logger, adds Logger instance"]
    Ext2["Extension B: Load() -> Uses Logger from Scope"]
    Ext3["Extension C: Adds Tool implementations"]

    subgraph Scope
        PointLogger["Point: telemetry.Logger"]
        PointTools["Point: coretool.Executor"]
        PointCommands["Point: coretool.CommandExecutor"]
    end

    Ext1 -->|extension.Add(logger)| PointLogger
    Ext2 -->|extension.Use(logger)| PointLogger
    Ext3 -->|extension.Add(tools, commands)| PointTools & PointCommands
```

Sources:  
* [core/extension/extension.go:6-20]()  
* [core/extension/README.md:1-34]()  
* [pkg/exts/scanner/extension.go:65-207]()  
* [cmd/aiscan/extensions.go:27-77]()

---

## Core Tool Abstractions

### Tool, Command, Executor, CommandExecutor

The AIScan tool system distinguishes a few principal interfaces:

| Interface          | Description                                                              |
|--------------------|--------------------------------------------------------------------------|
| `Tool`             | Represents a runnable tool. Includes metadata and an `Execute()` method. |
| `Command`          | Represents a pseudo-command or internal command with handler metadata.    |
| `Executor`         | Interface to execute tools by name or command line.                      |
| `CommandExecutor`  | A registry to manage `Command` and dispatch commands.                    |

These abstractions allow AIScan to uniformly treat standalone tools (external binaries or native Go tools) and internal commands (pseudo-commands implemented in Go).

- `Tool` abstractions typically come from the `core/tool` package.
- `Command` objects allow binding Go handlers directly to commands recognizable by the CLI or interactive sessions.
- `Executor` and `CommandExecutor` abstractions enable extensible and pluggable routing of command execution to multiple underlying tools or handler implementations.

The `CommandRegistry` and `ToolRegistry` implement these interfaces to maintain the lifecycle of commands and tools.

Sources:  
* [pkg/commands/command.go:14-49]()  
* [pkg/commands/command.go:54-99]()  
* [pkg/commands/factory.go:25-55]()

---

## The `Deps` Dependency Injection Bag

`Deps` is a central struct used during tool instantiation to provide tools with their runtime dependencies, configuration, and environment.

Fields commonly include:

- `WorkDir string` — current execution directory.
- `BashTimeout time.Duration` — default timeout for shell executions.
- `SkillStore *skills.Store` — skill definitions for AI reasoning.
- `RunnerMode bool` — True if the environment is runner (single command mode).
- `Provider agent.Provider` — LLM model provider.
- `ScannerProxy string, ScannerProxyCA string` — proxy configuration.
- `Logger telemetry.Logger` — logging.
- `Events aop.EventEmitter` — event bus for artifacts, loot, and telemetry.
- `Hooks *hooks.Registry` — lifecycle event hooks.
- `FileAudit *files.FileAudit` — auditing file accesses.

This bag is passed into Factory build functions to allow each tool to extract what it needs without global state coupling.

Example snippet that initializes the `Deps` bag if nil:

```go
func Provide(name string, val interface{}, deps *Deps) error {
    if deps.Bag == nil {
        deps.Bag = make(map[string]interface{})
    }
    if _, found := deps.Bag[name]; found {
        return fmt.Errorf("duplicate dependency %s", name)
    }
    deps.Bag[name] = val
    return nil
}
```

Sources:  
* [pkg/commands/factory.go:30-55]()  
* [pkg/commands/factory.go:56-67]()

---

## Tool Groups and Capability IDs

AIScan organizes tools into capability groups, used to enable or disable tools at build or runtime. Capability IDs uniquely identify tools or groups.

Common groups:

- **core**: Fundamental tools such as `bash`, `read`, `write`, `glob`.
- **scanner**: Security scanning engines like `gogo`, `spray`, `neutron`, `zombie`, and `proton`.
- **search**: Search-oriented tools.
- **browser**: Headless browser automation (e.g., `playwright`).
- **ioa**: Internet-of-Agents subsystem tools.
- **proxy**: MITM proxy functionality.

Tools register by their capability ID and are selectively loaded by `BuildPlan` based on an active `capability.Plan`.

Sources:  
* [pkg/exts/scanner/available.go:14-76]()  
* [cmd/aiscan/extensions.go:27-77]()

---

## Extension Activation via `Load()`

Each Extension implements `Load(*extension.Scope) error`.

During `Load`, an Extension:

- Borrows required Points via `extension.Use[T](scope)`.
- Adds its own Points to the scope via `extension.Add(scope, resource)`.
- Builds and registers its tools and commands into passed registries.
- Sets up any long-lived resources or background workers.
- Returns an error if initialization fails, triggering rollback.

The linear loading guarantees that dependencies are available before dependent Extensions load.

For example, the `scanner` Extension loads the scanning engines, borrows the logger, proxy config, skill store, and registers scanner-related commands and subagents.

Sources:  
* [pkg/exts/scanner/extension.go:65-207]()  
* [pkg/exts/proton/extension.go:32-59]()  
* [pkg/exts/arsenal/extension.go:18-23]()  
* [cmd/aiscan/extensions.go:27-77]()

---

## `BuildPlan` Function and Tool Initialization

The core function that triggers tool initialization is `BuildPlan`.

```go
func BuildPlan(plan capability.Plan, deps *Deps, reg *CommandRegistry) error {
    factoryMu.Lock()
    factoriesCopy := make([]Factory, len(factories))
    copy(factoriesCopy, factories)
    factoryMu.Unlock()

    for _, factory := range factoriesCopy {
        if plan.Enabled(factory.Capability) {
            factory.Build(deps, reg)
        }
    }
    return nil
}
```

- It locks the global factory slice to create a snapshot.
- Iterates over each registered Factory.
- Calls `Build()` if the Factory's capability is enabled in the plan.
- The Factory `Build()` function instantiates the tool, injects dependencies (from the `Deps`), and registers it with the `CommandRegistry`.

This function is called from application initialization (`runner.NewApp`) and prepares the full tool set for command dispatch.

---

## Natural Language to Code Entity Mappings

### AIScan Extension Activation Flow

```mermaid
graph TD
  AIScan["AIScan (main entrypoint)"] -->|Load extensions| ExtSequence["Extension Set"]
  ExtSequence --> ExtCore["core Extension"]
  ExtSequence --> ExtScanner["scanner Extension"]
  ExtSequence --> ExtProton["proton Extension"]
  ExtSequence --> ExtBrowser["browser Extension"]

  ExtScanner -->|Load() borrows| Logger["telemetry.Logger"]
  ExtScanner -->|Load() borrows| ProxyURL["egress.Endpoint.ProxyURL"]
  ExtScanner -->|Load() registers| Commands["coretool.CommandRegistry"]
  ExtScanner -->|Load() registers| Tools["coretool.Executor"]

  Logger -.->|Provided in Scope| ExtCore
  ProxyURL -.->|Provided in Scope| ExtCore

  Commands -->|Executes| ToolCmd["Tool.Command"]
  Tools -->|Executes| ToolInstance["Tool.Tool"]
```

### Tool Factory Registration and BuildPlan

```mermaid
graph LR
  BlankImport["Blank Import of 'tools/gogo', 'tools/spray', etc."] --> InitFns["init() functions"]
  InitFns --> RegisterFactories["commands.RegisterFactory(f Factory)"]

  subgraph Tool Initialization
    RegisterFactories --> Factories["Global registered factories slice"]

    RunnerInit["runner.NewApp calls commands.BuildPlan"] --> Factories
    Factories --> BuildPlan["BuildPlan(plan, deps, registry)"]
    BuildPlan --> BuildCalls["Build calls each Factory.Build()"]
    BuildCalls --> RegisterTools["CommandRegistry.RegisterTool(tool)"]
  end
```

Sources:  
* [pkg/commands/factory.go:74-108]()  
* [cmd/aiscan/extensions.go:27-77]()  
* [core/extension/extension.go:5-28]()  
* [pkg/exts/scanner/extension.go:65-207]()  
* [pkg/exts/arsenal/extension.go:17-23]()

---

## Extending AIScan with New Tools

To add a new tool:

1. **Create a new Go package for your tool**, e.g., `tools/mytool`.

2. **Implement the `core/tool.Tool` interface**:

   - Provide methods:
     - `Name() string`
     - `Description() string`
     - `Definition() *aop.ToolDefinition`
     - `Execute(ctx context.Context, exec *coretool.Execution) (*coretool.Result, error)`

   - Optionally embed `toolargs.Base` (from `tools/toolargs/base.go`), which provides:
     - Logger injection
     - Proxy and event emission helpers
     - Command-line argument processing

3. **Define an `init()` function** in your tool package, which calls `commands.RegisterFactory()` with a `Factory` struct:

   ```go
   func init() {
       commands.RegisterFactory(commands.Factory{
           Capability: capability.MyTool,
           Build: func(deps *commands.Deps, reg *commands.CommandRegistry) {
               tool := NewMyTool(deps.Logger, deps.Events, ...dependencies...)
               reg.RegisterTool(tool)
           },
       })
   }
   ```

4. **Optionally implement the `commands.LoggerAware` interface** by providing `InitLogger(logger telemetry.Logger)`. The `CommandRegistry` automatically injects loggers to tools that implement this interface on `SetLogger()`.

5. **Add a blank import to your tool package** in `core/resources/tools.go` to ensure registration on startup.

6. **Extend the central `capability.ID` enum** if your tool provides a new distinct capability.

7. **Update configuration** in `pkg/runner/application_config.go` to allow enabling or configuring your tool.

This pattern ensures your tool is integrated into build-time composition, dependency injection, and command dispatch with minimal coupling.

Sources:  
* [pkg/commands/factory.go:85-92]()  
* [pkg/commands/command.go:33-60]()  
* [tools/toolargs/base.go:18-38]()  
* [core/resources/tools.go]()  
* [cmd/aiscan/extensions.go:27-77]()

---

## Summary Table: Core Types and Responsibilities

| Type                | Package           | Role                                                   |
|---------------------|-------------------|--------------------------------------------------------|
| `Tool`              | core/tool         | Interface for pluggable tools with execution logic    |
| `Command`           | agent/session     | Metadata and handler for pseudo-commands               |
| `Executor`          | core/tool         | Interface to execute tools or commands                  |
| `CommandExecutor`   | core/tool         | Registry for Commands and Tools                         |
| `ToolRegistry`      | core/tool         | Registry for Tools only (subset of CommandExecutor)    |
| `Factory`           | pkg/commands      | Factory struct for creating tools dynamically          |
| `Deps`              | pkg/commands      | Dependency injection bag used by Factory build funcs    |
| `Extension`         | core/extension    | Lifecycle-managed unit contributing capabilities        |
| `Scope`             | core/extension    | Contextual resource registry used by Extensions         |

---

## Conclusion

AIScan leverages a robust, extensible plugin architecture based on linear Extension loading combined with typed resource Points and dependency injection via the `Deps` bag. Tools register factories that are conditionally loaded by capabilities. This design enables flexible binary profiles and runtime configurations while maximizing modularity and minimizing tight coupling.

Developers extending AIScan relate natural language tool concepts (scan engines, proxies, browsers) to code entities like `Extension`, `Factory`, and `CommandRegistry`, which manage lifecycle, dependencies, and execution dispatch.

---

Sources:  
* [pkg/exts/scanner/extension.go:36-209]()  
* [agent/session/runtime.go:27-210]()  
* [cmd/aiscan/extensions.go:24-77]()  
* [pkg/exts/scanner/available.go:1-76]()  
* [pkg/exts/proton/extension.go:20-69]()  
* [pkg/exts/arsenal/extension.go:1-23]()  
* [agent/session/commands.go:13-148]()  
* [core/extension/README.md:1-34]()  
* [pkg/commands/factory.go:14-108]()  
* [pkg/commands/command.go:13-99]()  
* [agent/types.go:1-179]()

---

# Page: Security Scanning Tools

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

# Page: Scan Pipeline and Orchestration

# Scan Pipeline and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/aop_emit_test.go](agent/aop_emit_test.go)
- [agent/session/attached_test.go](agent/session/attached_test.go)
- [agent/subagent/sessionexec/subagent_test.go](agent/subagent/sessionexec/subagent_test.go)
- [pkg/exts/scanner/subagents_test.go](pkg/exts/scanner/subagents_test.go)
- [pkg/exts/subagent/README.md](pkg/exts/subagent/README.md)
- [tools/scan/adapter.go](tools/scan/adapter.go)
- [tools/scan/capability.go](tools/scan/capability.go)
- [tools/scan/collector.go](tools/scan/collector.go)
- [tools/scan/command.go](tools/scan/command.go)
- [tools/scan/command_test.go](tools/scan/command_test.go)
- [tools/scan/engine/neutron.go](tools/scan/engine/neutron.go)
- [tools/scan/engine/set.go](tools/scan/engine/set.go)
- [tools/scan/engine/set_uncover_recon.go](tools/scan/engine/set_uncover_recon.go)
- [tools/scan/engine/spray.go](tools/scan/engine/spray.go)
- [tools/scan/engine/spray_test.go](tools/scan/engine/spray_test.go)
- [tools/scan/engine/stream.go](tools/scan/engine/stream.go)
- [tools/scan/engine/uncover.go](tools/scan/engine/uncover.go)
- [tools/scan/engine/uncover_test.go](tools/scan/engine/uncover_test.go)
- [tools/scan/engine/zombie.go](tools/scan/engine/zombie.go)
- [tools/scan/execution_test.go](tools/scan/execution_test.go)
- [tools/scan/http_auth.go](tools/scan/http_auth.go)
- [tools/scan/options.go](tools/scan/options.go)
- [tools/scan/pipeline/pipeline.go](tools/scan/pipeline/pipeline.go)
- [tools/scan/pipeline/pipeline_test.go](tools/scan/pipeline/pipeline_test.go)
- [tools/scan/report.go](tools/scan/report.go)
- [tools/scan/scan_options.go](tools/scan/scan_options.go)
- [tools/scan/verify.go](tools/scan/verify.go)
- [tools/scan/verify_test.go](tools/scan/verify_test.go)

</details>



This page provides a detailed technical explanation of the `scan` command's multi-stage pipeline and orchestration within the aiscan framework. It covers the capability chaining from primitive network reconnaissance (`gogo`) to advanced template-driven vulnerability detection (`neutron`), the event bus and pipeline observation mechanism, scan profiles (quick/full), AI enhancement passes (`--verify`, `--sniper`, `--deep`), as well as structured output and artifact emission. The orchestration emphasizes extensibility, modularity, and event-driven reactive scanning optimized for adaptive exploration.

---

## Overview

The `scan` command is the primary built-in penetration testing tool of aiscan. It orchestrates multiple scanning capabilities in a staged, event-driven pipeline that chains different reconnaissance and exploitation phases automatically based on discoveries detected upstream.

The capability chain is:

- **gogo**: Port scanning, service discovery, banners, and host alive detection.
- **spray**: Web probing, HTTP fingerprinting, plugins, and crawling.
- **zombie**: Weak credential and login brute force checks on authenticated services.
- **neutron**: Template-based proof-of-concept vulnerability scanning (nuclei-style).

This sequential but event-driven chaining allows the scan pipeline to dynamically spawn downstream jobs triggered by the actual findings discovered. For example, downstream fingerprint identification by `spray` uses outputs from `gogo`; successful fingerprints then trigger specific PoC scans in `neutron`.

Additional AI-enhanced passes integrate after the core pipeline to verify, search for CVEs, or perform deep dynamic vulnerability testing if enabled.

Outputs are structured as streams of events and artifacts that can be rendered live, saved as JSON Lines, or formatted into markdown reports.

---

## Capability Chaining and Pipeline

The core idea of the scan process is to compose multiple scanning capabilities into a reactive pipeline. This pipeline is implemented as an event-driven system where each stage emits events that may cause the invocation of further capabilities.

### High-Level Flow

```mermaid
graph TD
  InputTargets["Input Targets"]
  GOGO[gogo Port Scan]
  SPRAY[spray HTTP Fingerprinting]
  ZOMBIE[zombie Weak Credential Testing]
  NEUTRON[neutron PoC Scanning]
  AI["AI Enhancement Passes:\n--verify, --sniper, --deep"]
  Output["Output Streams:\nTerminal / JSONL / Markdown / Artifacts"]

  InputTargets --> GOGO
  GOGO -- HTTP service found --> SPRAY
  GOGO -- Auth-capable services --> ZOMBIE
  SPRAY -- Fingerprint found --> NEUTRON
  NEUTRON -- Vuln discovery --> AI
  SPRAY -- Fingerprint found --> AI
  AI --> Output
  NEUTRON --> Output
  ZOMBIE --> Output
  SPRAY --> Output
  GOGO --> Output
```

The pipeline is realized via the generic `pipeline.Pipeline` construct that consumes and produces domain events representing scan findings. Each capability registers event handlers that filter and transform discovered data into new events or artifacts routed to subsequent capabilities.

---

## Event Bus and Pipeline Observations

The scan pipeline communicates through a typed generic event bus established at scan start that carries `pipeline.Observation[event]` events. Subscribers attach consumers to this event bus to observe scan progress and react dynamically.

The event bus facilitates loose coupling between stages, concurrency control, and lifecycle management.

A dedicated `collector` subscribes to this bus to aggregate scan results and handle terminal or JSON output. It also supports trace/debug modes where internal event flows are logged verbosely.

---

## Capability Representation and Chaining

The core scanning logic defines capabilities as named, concurrent components with input event filters and handlers.

| Capability Name   | Purpose                                     | Trigger Condition                                     |
|-------------------|---------------------------------------------|------------------------------------------------------|
| `gogo_portscan`   | Network port and service discovery           | Initial input targets                                 |
| `spray_check`     | Web probing, fingerprint checks, crawling   | HTTP services discovered by `gogo`                   |
| `zombie_weakpass` | Weak credential brute forcing on services   | Auth-capable services found by `gogo`                |
| `neutron_poc`     | Nuclei-style PoC template vulnerability scan | Web fingerprints found by `spray`                    |

Capabilities are created and configured in `buildCapabilities(flags, profile)` method of `Command`. This method allocates concurrency budgets across engines, instantiates capability structs with routing rules, and sets the worker count per capability.

Each capability defines:

- **Name**: A unique capability identifier string.
- **Routes**: Event routes specifying upstream capability outputs (event sources) and event acceptance predicates.
- **Worker Count**: Concurrent goroutines running this capability.
- **Run Function**: The actual scanner invocation which receives events and emits new events when discoveries arise.

Capability chaining is implemented via `pipeline.Pipeline` that dispatches emitted events from one capability to the input queues of subsequent capabilities based on routes and accepts filters.

---

## Scan Profiles: Quick and Full

Scan profiles are predefined sets of capability enablements and parameters optimized for different scanning objectives and performance tradeoffs.

| Profile | Description                                            | Enabled Capabilities                                                                                   | Notes                                                |
|---------|--------------------------------------------------------|------------------------------------------------------------------------------------------------------|------------------------------------------------------|
| **quick** (default) | Fast exposure discovery and baseline scanning. Suitable for daily inspections and fast assessments. | `gogo_portscan`, `spray_check`, `core_web`, `spray_plugins`, `spray_crawl`, `zombie_weakpass`, `neutron_poc` | Crawling depth default 2; no path brute forcing.    |
| **full**            | A more thorough scan including path brute forcing and deeper explorations.                     | All quick capabilities plus `spray_brute`                                                            | Longer runtime; includes dictionary-based path brute forcing. |

These profiles determine enabled capabilities, crawl depths, concurrency defaults, and path/dictionary brute forcing options. The profile is resolved early in the `scan` execution based on the `--mode` flag.

---

## AI Enhancement Passes

The `scan` pipeline supports multiple AI-enhanced post-processing stages after the core capability pipeline completes. These are enabled via scan command flags:

| Flag       | Description                                                                                                       |
|------------|-------------------------------------------------------------------------------------------------------------------|
| `--verify` | Runs LLM-based verification to confirm vulnerabilities and reduce false positives.                                |
| `--sniper` | Performs AI-driven public CVE and exploit searches for identified technology fingerprints.                        |
| `--deep`   | Runs deeper AI-guided dynamic vulnerability testing on discovered web assets, beyond rule/template-based detection. |

These AI passes integrate tightly with the results aggregated by the collector and execute asynchronously post pipeline execution, conditioned on LLM provider availability and flags.

---

## Structured Output and Artifact Emission

Scan results are collected and output in several structured formats:

- **Streaming Terminal Output**: Default mode with colored, plain text logs of findings and progress.
- **JSON Lines (`-j`)**: Serialized individual scanner outputs in structured JSON Lines format.
- **Persisted Artifact Files**: Protocol buffer JSONL streams capturing structured artifacts and findings.
- **Markdown Reports**: Aggregated human-readable reports with enriched vulnerability detail.

Under the hood, capabilities emit `aop.tool.Artifact` protobuf messages encapsulating native tool results and derived SC (Structured Cyber Object) records for fingerprints, vulnerabilities, or credential loots.

This emissions model enables flexible integration with the aiscan event-driven ecosystem and external tooling.

---

## Implementation Details

### Command Structure and Execution Flow

The main `scan` command struct (`tools/scan/command.go:22-29`) contains references to scanning engines (`engine.Set`), configuration flags, concurrency settings, and AI worker callbacks.

The main entrypoint is the `Run(ctx, execution)` method which:

- Parses CLI flags into a `flags` struct.
- Validates input targets and creates initial seed events.
- Resolves the scan profile (`quick` or `full`) to determine enabled capabilities.
- Constructs the capability set via `buildCapabilities(flags, profile)` using registered engines and options.
- Instantiates an event bus (`eventbus.New[pipeline.Observation[event]]()`) to publish scan observations.
- Creates a `pipeline.Pipeline[event]` instance with capabilities and bus observation.
- Starts pipeline execution with seed input events.
- Collects intermediate scan results via a `collector`, subscribing to the event bus.
- Runs optional AI passes (`runVerifyPass`, `runSniperPass`) on collected results post pipeline scan termination.
- Emits final output summaries and structured artifacts via the collector.

If JSON output is enabled, output streams are suppressed from terminal output and redirected to JSON Lines.

The detailed execution logic can be found in the `execute()` method of `Command` in the first ~170 lines of `tools/scan/command.go`.

---

### Building Capabilities

Capabilities are constructed by composing individual scanner engines wrapped into the pipeline model (in `buildCapabilities(flags, profile)`), for example:

- `gogo_portscan` capability wraps `runPortDiscoveryCapability` which calls `engine.GogoScanStream()` asynchronously to scan ports across targets.
- `spray_check` capability wraps `runSprayCapability` which invokes `engine.SprayCheckStream()` to perform web probing and fingerprinting.
- `zombie_weakpass` capability wraps `runWeakpassCapability` launching weak credential attacks via Zombie engine.
- `neutron_poc` capability wraps `runPOCCapability` which runs nuclei-style template POC scans.

Each capability receives an event containing the target and emits further events when findings arise (e.g., web targets discovered by `gogo` cause `spray` scans).

Concurrency per engine is apportioned from the requested thread pool size with defaults and soft limits enforced.

---

### Pipeline and Observation Model

The `pipeline.Pipeline[event]` type implements the event-driven scanning pipeline orchestration. Key features:

- Accepts initial seed events (targets).
- Dispatches events across capabilities based on routing rules.
- Deduplicates inputs per capability to avoid redundant scans.
- Supports concurrency by spawning workers per capability.
- Emits pipeline observations to subscribers (`ActionEmit`, `ActionAccept`, `ActionDispatch`, etc.).
- Observers like the `collector` can monitor every event and accumulate results.

This design enables a clean separation between scanning stages and allows dynamic, adaptive scanning reacting to prior discoveries.

---

## Diagrams

### Scan Command Architecture and Component Relations

```mermaid
graph TD
  SC["scan.Command"]
  ENG["engine.Set"]
  BUS["eventbus.Bus[pipeline.Observation[event]]"]
  PIPE["pipeline.Pipeline[event]"]
  COLL["collector (scan results aggregator)"]
  GOGO["gogo engine (port scan)"]
  SPRAY["spray engine (web probing)"]
  ZOMBIE["zombie engine (weakpass)"]
  NEUTRON["neutron engine (poc scan)"]
  AI["AI passes (--verify, --sniper, --deep)"]

  SC -->|holds reference| ENG
  SC -->|creates| BUS
  BUS -->|observed by| COLL
  SC -->|builds| PIPE
  PIPE -->|runs| GOGO
  PIPE -->|runs| SPRAY
  PIPE -->|runs| ZOMBIE
  PIPE -->|runs| NEUTRON
  PIPE -->|publishes observations| BUS
  SC -->|runs post-pipeline| AI
  AI --> BUS
```

### Scan Event Routing and Capability Triggering

```mermaid
flowchart TD
  seed["Input seed events (targets)"]
  gogo["gogo_portscan"]
  spray_check["spray_check"]
  spray_plugins["spray_plugins"]
  spray_crawl["spray_crawl"]
  spray_brute["spray_brute"]
  zombie["zombie_weakpass"]
  neutron["neutron_poc"]
  core_web["core_web"]
  http_basic_auth["http_basic_auth"]

  seed --> gogo

  gogo -- HTTP services --> spray_check
  gogo -- Auth-capable --> zombie

  spray_check -- HTTP probe results --> core_web
  spray_check -- HTTP results --> spray_crawl
  spray_check -- HTTP results --> spray_plugins
  spray_check -- HTTP results --> spray_brute
  spray_plugins --> core_web
  spray_brute --> core_web

  core_web --> neutron
  spray_crawl --> spray_brute

  core_web -- 401 HTTP --> http_basic_auth
  http_basic_auth --> zombie

  zombie -- credentials results --> (final output)
  neutron -- poc results --> (final output)
```

---

## Key Classes, Types, and Functions

### `Command` struct (`tools/scan/command.go:22-29`)

- Core CLI command implementation supporting all scan features.
- Embeds engine set and worker hooks for AI verification/sniper passes.
- Implements flags parsing, pipeline setup, and orchestration.

### Flags Struct (`tools/scan/command.go:31-57`)

- Represents command line options such as inputs, scan mode, threads, verification flags, dictionaries, users/passwords, and debug options.

### `buildCapabilities(flags, profile) []pipeline.Capability[event]` (`tools/scan/capability.go:45-168`)

- Dynamically constructs and returns a list of enabled capabilities for the scan pipeline by instantiating capability structs with appropriate event routes, concurrency, and run functions.

### Capability Runner Functions (`tools/scan/adapter.go:19-208`)

- `runPortDiscoveryCapability`: Invokes Gogo engine asynchronously for port and service enumeration.
- `runSprayCapability`: Invokes Spray engine to perform web probing and fingerprints asynchronously.
- `runWeakpassCapability`: Executes Zombie engine for weak credential brute forcing.
- `runPOCCapability`: Runs Neutron engine nuclei-style template POCs asynchronously.
- They consume specific event types (targets) and produce new events to feed downstream stages.

### `collector` (`tools/scan/collector.go:14-144`)

- Subscribes to the pipeline event bus.
- Aggregates scan events into internal collections by type (e.g., `gogoResults`, `sprayResults`, artifacts).
- Handles debug trace logs and terminal/JSON output line streaming.
- Produces scan summary statistics and event formatted lines.
- Ensures thread-safe concurrency using Mutex synchronization.

---

## Scan Profiles and Option Resolution

Profiles are defined and resolved to configure the capability set and scanning parameters appropriately:

- `profileForMode(flags.Mode string)` returns a `profile` struct (enabled capabilities, crawl depth, other scan options).
- `buildCapabilities()` uses this profile to determine which scanners to include and concurrency distribution.
- Defaults ensure balanced resource use and progressive scan depth between quick and full.

---

## AI Enhancement Passes

After the pipeline completes, the scan command optionally runs AI passes if enabled and if AI model is configured:

- `runVerifyPass(ctx, worker, collector, logger)` invokes an AI worker over detected vulnerabilities or weak pass results to confirm or reject findings.
- `runSniperPass(ctx, worker, collector, logger)` performs intelligence gathering using AI for exposed fingerprints.
- An optional `runDeepPass` (not detailed here) may perform advanced AI-driven testing.

These are executed synchronously after pipeline execution and update the collector's stored results with verification/research statuses.

---

## Conclusion

The `scan` command in aiscan implements a sophisticated, modular, event-driven multi-stage pipeline for automated penetration testing. The architecture combines:

- Capability chaining from raw network discovery (`gogo`) to fingerprinting (`spray`), credential testing (`zombie`), and vulnerability exploits (`neutron`).
- An extensible pipeline processing model driven by observations on a typed event bus.
- Scan profile presets to balance coverage and speed.
- AI augmentation passes for verification and intelligence enrichment.
- Flexible structured output and artifact emission enabling downstream automation and reporting.

This flexible orchestration model ensures well-structured scans adaptive to target findings while enabling advanced AI-driven improvements.

---

## Sources

- [tools/scan/command.go:20-172]()
- [tools/scan/adapter.go:19-208]()
- [tools/scan/collector.go:14-143]()
- [tools/scan/capability.go:10-168]()
- [tools/scan/pipeline/pipeline.go:1-286]()
- [tools/scan/verify.go:1-111]()
- [tools/scan/engine/spray.go:1-172]()
- [tools/scan/command_test.go:41-195]()

---

# Page: Individual Scanner Engines

# Individual Scanner Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/tool/artifact.go](aop/tool/artifact.go)
- [aop/tool/protocol.pb.go](aop/tool/protocol.pb.go)
- [audit/cmd/cyber-audit/bundle.yaml](audit/cmd/cyber-audit/bundle.yaml)
- [audit/internal/toolchain/bundle_spec_generated.go](audit/internal/toolchain/bundle_spec_generated.go)
- [audit/internal/toolchain/tools_test.go](audit/internal/toolchain/tools_test.go)
- [audit/pkg/exts/audit/skills/tools.md](audit/pkg/exts/audit/skills/tools.md)
- [pkg/exts/scanner/config.go](pkg/exts/scanner/config.go)
- [pkg/exts/scanner/config_test.go](pkg/exts/scanner/config_test.go)
- [pkg/exts/scanner/defaults.go](pkg/exts/scanner/defaults.go)
- [pkg/exts/scanner/recon.go](pkg/exts/scanner/recon.go)
- [pkg/exts/scanner/scanconfig.go](pkg/exts/scanner/scanconfig.go)
- [pkg/exts/search/config.go](pkg/exts/search/config.go)
- [tools/arsenal/arsenal.yaml](tools/arsenal/arsenal.yaml)
- [tools/arsenal/catalog_test.go](tools/arsenal/catalog_test.go)
- [tools/gogo/gogo.go](tools/gogo/gogo.go)
- [tools/katana/katana.go](tools/katana/katana.go)
- [tools/katana/katana_test.go](tools/katana/katana_test.go)
- [tools/neutron/neutron.go](tools/neutron/neutron.go)
- [tools/neutron/neutron_test.go](tools/neutron/neutron_test.go)
- [tools/playwright/browser.go](tools/playwright/browser.go)
- [tools/playwright/recorder.go](tools/playwright/recorder.go)
- [tools/playwright/recorder_test.go](tools/playwright/recorder_test.go)
- [tools/proton/command_test.go](tools/proton/command_test.go)
- [tools/proton/register.go](tools/proton/register.go)
- [tools/resources/resources.go](tools/resources/resources.go)
- [tools/resources/template.go](tools/resources/template.go)
- [tools/resources/templates_gen.go](tools/resources/templates_gen.go)
- [tools/scan/adapter.go](tools/scan/adapter.go)
- [tools/scan/capability_katana.go](tools/scan/capability_katana.go)
- [tools/scan/capability_katana_test.go](tools/scan/capability_katana_test.go)
- [tools/scan/engine/neutron.go](tools/scan/engine/neutron.go)
- [tools/scan/engine/spray.go](tools/scan/engine/spray.go)
- [tools/scan/engine/spray_test.go](tools/scan/engine/spray_test.go)
- [tools/scan/engine/stream.go](tools/scan/engine/stream.go)
- [tools/scan/engine/zombie.go](tools/scan/engine/zombie.go)
- [tools/scan/scan_options.go](tools/scan/scan_options.go)
- [tools/search/fetch.go](tools/search/fetch.go)
- [tools/spray/help.go](tools/spray/help.go)
- [tools/spray/spray.go](tools/spray/spray.go)
- [tools/spray/spray_test.go](tools/spray/spray_test.go)
- [tools/zombie/zombie.go](tools/zombie/zombie.go)
- [tools/zombie/zombie_test.go](tools/zombie/zombie_test.go)
- [web/frontend/e2e/rc6-issues.spec.ts](web/frontend/e2e/rc6-issues.spec.ts)

</details>



This page provides a detailed technical overview of the individual scanner engines integrated into the `aiscan` platform. These engines are specialized tools designed for specific security scanning tasks, ranging from network reconnaissance to vulnerability exploitation. They operate as pseudo-commands within the `aiscan` framework, often orchestrated by the `scan` pipeline.

The engines covered include:
*   **gogo**: Port scanning and service discovery.
*   **spray**: Web probing, HTTP fingerprinting, and content discovery.
*   **zombie**: Weak credential testing.
*   **neutron**: Template-based Proof-of-Concept (POC) execution.
*   **proton**: Sensitive information scanning.
*   **katana**: Web crawling.
*   **passive**: OSINT reconnaissance using external services like FOFA, Hunter, and Shodan.
*   **arsenal**: A package manager for external security tools.

Each section will delve into the implementation details, data flow, key functions, and relevant code entities.

## gogo: Port Scanning and Service Discovery

`gogo` is the primary engine for host and port discovery, service identification, and banner grabbing. It's integrated as a command-line tool within `aiscan` and leverages the `github.com/chainreactors/gogo/v2` library.

### Implementation Details

The `gogo` command is defined by the `gogo.Command` struct [tools/gogo/gogo.go:20-23](). It wraps a `gogo.Engine` from the `github.com/chainreactors/sdk/gogo` package [tools/gogo/gogo.go:22]().

The `Run` method [tools/gogo/gogo.go:77-115]() is the entry point for executing `gogo` scans. It handles argument parsing, proxy injection, and output redirection.

### Data Flow

1.  **Input**: `gogo` receives target specifications (IPs, CIDRs, or URLs) via command-line arguments (`-i`, `--input`) or a list file (`-l`, `--list`) [tools/gogo/gogo.go:55-56]().
2.  **Argument Normalization**: The `normalizeArgs` method [tools/gogo/gogo.go:141-179]() adapts agent-generated arguments to `gogo`'s native flag format, particularly for JSON output (`-j` to `-o jl`) and file paths.
3.  **Proxy Injection**: The `injectProxyURL` method [tools/gogo/gogo.go:126-134]() ensures that the `aiscan`'s configured proxy is passed to `gogo` if not already specified.
4.  **Execution**: `gogocore.RunWithArgs` [tools/gogo/gogo.go:109]() is called to execute the scan.
5.  **Result Handling**: The `OnResult` callback [tools/gogo/gogo.go:105-107]() is invoked for each discovered service. It emits an `ArtifactKindService` event via `c.EmitArtifactCtx` [tools/gogo/gogo.go:106]() containing the `parsers.GOGOResult`.
6.  **Output**: Raw `gogo` output is buffered and then printed to `execution.Stdout` [tools/gogo/gogo.go:110, 113]().

### Key Functions and Classes

*   `gogo.Command`: The `aiscan` wrapper for the `gogo` scanner [tools/gogo/gogo.go:20-23]().
*   `gogo.New(engine *gogo.Engine)`: Constructor for the `gogo.Command` [tools/gogo/gogo.go:25-28]().
*   `Run(ctx context.Context, execution *commands.Execution)`: Executes the `gogo` scan [tools/gogo/gogo.go:77-115]().
*   `normalizeArgs(args []string)`: Pre-processes command-line arguments for `gogo` [tools/gogo/gogo.go:141-179]().
*   `injectProxyURL(args []string, proxy string)`: Injects proxy settings into `gogo` arguments [tools/gogo/gogo.go:126-134]().
*   `gogocore.RunWithArgs`: The underlying `gogo` library function for running scans [tools/gogo/gogo.go:109]().
*   `gogocore.RunOptions.OnResult`: Callback for processing scan results [tools/gogo/gogo.go:105-107]().

### gogo Data Flow
```mermaid
graph TD
    A[User Input: -i IP/CIDR, -l file] --> B{gogo.Command.Run};
    B --> C{Resolve Execution Egress};
    C --> D{Inject Proxy URL};
    D --> E{Normalize Arguments};
    E --> F[gogocore.RunWithArgs];
    F -- Discovered Service (parsers.GOGOResult) --> G{gogo.Command.OnResult};
    G --> H[Emit Artifact (ArtifactKindService)];
    F -- Raw Output --> I[Buffer Output];
    I --> J[Print to Stdout];
```
Sources:
* [tools/gogo/gogo.go:20-23]()
* [tools/gogo/gogo.go:25-28]()
* [tools/gogo/gogo.go:55-56]()
* [tools/gogo/gogo.go:77-115]()
* [tools/gogo/gogo.go:105-107]()
* [tools/gogo/gogo.go:109]()
* [tools/gogo/gogo.go:126-134]()
* [tools/gogo/gogo.go:141-179]()

## spray: Web Probing and HTTP Fingerprinting

`spray` is designed for web asset discovery, HTTP fingerprinting, and common file enumeration. It integrates the `github.com/chainreactors/spray` library.

### Implementation Details

The `spray` command is represented by the `spray.Command` struct [tools/spray/spray.go:20-23](), which holds a `spray.Engine` from `github.com/chainreactors/sdk/spray`.

The `Run` method [tools/spray/spray.go:68-128]() orchestrates the execution of `spray`. It handles argument resolution, proxy configuration, and result processing. The `spray` engine's global logger and resource providers are managed to avoid mutation across runs [tools/scan/engine/spray.go:156-172](). A mutex `sprayExecution` [tools/scan/engine/spray.go:156-172]() ensures only one `spray` invocation runs at a time due to its upstream global options.

### Data Flow

1.  **Input**: `spray` takes target URLs via `-u` or a list file via `-l` [tools/spray/spray.go:64-65]().
2.  **Acquire Lock**: `scanengine.AcquireSpray` [tools/spray/spray.go:83]() is called to acquire a lock, ensuring exclusive access to the `spray` engine.
3.  **Argument Resolution**: `toolargs.ResolveRelativePaths` [tools/spray/spray.go:88]() resolves any relative file paths in the arguments.
4.  **Proxy Injection**: `c.injectProxyURL` [tools/spray/spray.go:95]() injects the `aiscan` proxy into `spray`'s arguments.
5.  **Execution**: `spraycore.RunWithArgs` [tools/spray/spray.go:134]() executes the `spray` scan.
6.  **Resource Provider**: `c.engine.InstallResourceProvider()` [tools/spray/spray.go:90, 100]() ensures `spray` can access its internal resources.
7.  **Result Handling**: The `OnResult` callback [tools/spray/spray.go:124-131]() is triggered for each discovered web asset. It emits an `ArtifactKindWeb` event via `c.EmitArtifactCtx` [tools/spray/spray.go:125]() and optionally writes the result to `stdout` [tools/spray/spray.go:130]().
8.  **Output**: Results are either emitted as artifacts or written to `execution.Stdout` [tools/spray/spray.go:134, 137]().
9.  **Release Lock**: The deferred `release()` call [tools/spray/spray.go:86]() releases the `spray` engine lock.

### Key Functions and Classes

*   `spray.Command`: The `aiscan` wrapper for the `spray` scanner [tools/spray/spray.go:20-23]().
*   `spray.New(engine *spray.Engine)`: Constructor for `spray.Command` [tools/spray/spray.go:25-28]().
*   `Run(ctx context.Context, execution *coretool.Execution)`: Executes the `spray` scan [tools/spray/spray.go:68-128]().
*   `injectProxyURL(args []string, proxy string)`: Injects proxy settings [tools/spray/spray.go:152-159]().
*   `toolargs.ResolveRelativePaths`: Resolves relative file paths [tools/spray/spray.go:88]().
*   `scanengine.AcquireSpray(ctx context.Context)`: Acquires a lock for exclusive `spray` engine execution [tools/scan/engine/spray.go:156-172]().
*   `spraycore.RunWithArgs`: The core `spray` library function [tools/spray/spray.go:134]().
*   `spraycore.RunOptions.OnResult`: Callback for processing `spray` results [tools/spray/spray.go:124-131]().
*   `buildSprayOption(opts SprayCheckOptions)`: Constructs `spray.Option` from `SprayCheckOptions`, handling debug, quiet, and plugin settings [tools/scan/engine/spray.go:114-146]().

### spray Data Flow
```mermaid
graph TD
    A[User Input: -u URL, -l file] --> B{spray.Command.Run};
    B --> C{scanengine.AcquireSpray};
    C -- Lock Acquired --> D{toolargs.ResolveRelativePaths};
    D --> E{Resolve Execution Egress};
    E --> F{Inject Proxy URL};
    F --> G[spraycore.RunWithArgs];
    G -- Discovered Web Asset (parsers.SprayResult) --> H{spray.Command.OnResult};
    H --> I[Emit Artifact (ArtifactKindWeb)];
    H --> J[Write Result to Stdout (if not debug)];
    G -- Raw Output --> K[Buffer Output];
    K --> L[Print to Stdout];
    L --> M{Release Lock};
```
Sources:
* [tools/spray/spray.go:20-23]()
* [tools/spray/spray.go:25-28]()
* [tools/spray/spray.go:64-65]()
* [tools/spray/spray.go:68-128]()
* [tools/spray/spray.go:83]()
* [tools/spray/spray.go:86]()
* [tools/spray/spray.go:88]()
* [tools/spray/spray.go:90]()
* [tools/spray/spray.go:95]()
* [tools/spray/spray.go:100]()
* [tools/spray/spray.go:124-131]()
* [tools/spray/spray.go:125]()
* [tools/spray/spray.go:130]()
* [tools/spray/spray.go:134]()
* [tools/spray/spray.go:137]()
* [tools/spray/spray.go:152-159]()
* [tools/scan/engine/spray.go:114-146]()
* [tools/scan/engine/spray.go:156-172]()
* [web/frontend/e2e/rc6-issues.spec.ts:57-65]()

## zombie: Weak Credential Testing

`zombie` is a weak credential testing tool, designed to identify common or default credentials on various services. It integrates the `github.com/chainreactors/zombie` library.

### Implementation Details

The `zombie` command is defined by the `zombie.Command` struct [tools/zombie/zombie.go:20-23](), which wraps an `sdkzombie.Engine`.

The `Run` method [tools/zombie/zombie.go:54-81]() handles the execution, argument processing, and proxy configuration for `zombie`.

### Data Flow

1.  **Input**: `zombie` takes target specifications and credential lists via command-line arguments (e.g., `-I` for IPs, `-U` for usernames, `-P` for passwords) [tools/zombie/zombie.go:113-117]().
2.  **Argument Resolution**: `c.resolveRelativePaths` [tools/zombie/zombie.go:120-122]() resolves relative file paths for credential lists.
3.  **Output Drain**: `ensureOutputDrain` [tools/zombie/zombie.go:106-111]() ensures that `zombie`'s internal result consumer is always active, preventing deadlocks, especially when no file output is specified. It does this by appending `--file /dev/null` if no output file is provided.
4.  **Proxy Configuration**: `proxyDialFor` [tools/zombie/zombie.go:84-101]() creates a `zombiepkg.DialFunc` using `proxyclient.NewClient` if a proxy URL is provided.
5.  **Execution**: `zombiecore.RunWithArgs` [tools/zombie/zombie.go:71]() executes the `zombie` scan.
6.  **Output**: Any output from `zombie` is buffered and then printed to `execution.Stdout` [tools/zombie/zombie.go:75, 80]().

### Key Functions and Classes

*   `zombie.Command`: The `aiscan` wrapper for the `zombie` scanner [tools/zombie/zombie.go:20-23]().
*   `zombie.New(engine *sdkzombie.Engine)`: Constructor for `zombie.Command` [tools/zombie/zombie.go:25-28]().
*   `Run(ctx context.Context, execution *commands.Execution)`: Executes the `zombie` scan [tools/zombie/zombie.go:54-81]().
*   `proxyDialFor(proxyURL string)`: Configures proxy dialing for `zombie` [tools/zombie/zombie.go:84-101]().
*   `ensureOutputDrain(args []string)`: Ensures `zombie`'s output consumer is active [tools/zombie/zombie.go:106-111]().
*   `resolveRelativePaths(args []string)`: Resolves relative file paths for arguments [tools/zombie/zombie.go:120-122]().
*   `zombiecore.RunWithArgs`: The core `zombie` library function [tools/zombie/zombie.go:71]().

### zombie Data Flow
```mermaid
graph TD
    A[User Input: -I IP, -U user, -P pwd] --> B{zombie.Command.Run};
    B --> C{Resolve Relative Paths};
    C --> D{Ensure Output Drain (add --file /dev/null)};
    D --> E{Resolve Execution Egress};
    E --> F{Configure Proxy Dial Function};
    F --> G[zombiecore.RunWithArgs];
    G -- Raw Output --> H[Buffer Output];
    H --> I[Print to Stdout];
```
Sources:
* [tools/zombie/zombie.go:20-23]()
* [tools/zombie/zombie.go:25-28]()
* [tools/zombie/zombie.go:54-81]()
* [tools/zombie/zombie.go:71]()
* [tools/zombie/zombie.go:75]()
* [tools/zombie/zombie.go:80]()
* [tools/zombie/zombie.go:84-101]()
* [tools/zombie/zombie.go:106-111]()
* [tools/zombie/zombie.go:113-117]()
* [tools/zombie/zombie.go:120-122]()

## neutron: Template POC Execution

`neutron` is a template-based Proof-of-Concept (POC) execution engine. It allows for the execution of predefined vulnerability templates against discovered assets, often triggered by fingerprints identified by `spray`.

### Implementation Details

The `neutron` command is defined by the `neutron.Command` struct [tools/neutron/neutron.go:28-32](), which wraps an `sdkneutron.Engine` and an `association.Index`.

The `Run` method [tools/neutron/neutron.go:118-164]() handles argument parsing, proxy configuration, and execution of `neutron` scans. It supports various filtering options like templates, IDs, tags, and severity [tools/neutron/neutron.go:34-62]().

### Data Flow

1.  **Input**: `neutron` receives targets via `-u`, `-i`, or `-l` [tools/neutron/neutron.go:34-36](). Templates can be specified via `-t` or filtered by `--id`, `--finger`, `--tags`, `--severity` [tools/neutron/neutron.go:38-46]().
2.  **Argument Resolution**: `toolargs.ResolveRelativePaths` [tools/neutron/neutron.go:121]() resolves relative paths for template files.
3.  **Proxy Resolution**: `coretool.ResolveExecutionEgress` [tools/neutron/neutron.go:160]() determines the proxy URL for the execution.
4.  **Template Loading**: `loadTemplates` [tools/neutron/neutron.go:200-219]() loads templates based on provided flags, merging with embedded templates unless `RestrictTemplates` is set.
5.  **Execution**: `c.engine.Execute` [tools/neutron/neutron.go:260]() runs the templates against the targets.
6.  **Result Handling**: The `OnResult` callback [tools/neutron/neutron.go:266-271]() emits `ArtifactKindVulnerability` events via `c.EmitArtifactCtx` [tools/neutron/neutron.go:268]() for matched templates.
7.  **Output**: Results are written to `execution.Stdout` or an output file, optionally in JSONL format [tools/neutron/neutron.go:51-53, 272-277]().

### Key Functions and Classes

*   `neutron.Command`: The `aiscan` wrapper for the `neutron` engine [tools/neutron/neutron.go:28-32]().
*   `neutron.New(engine *sdkneutron.Engine, index *association.Index)`: Constructor for `neutron.Command` [tools/neutron/neutron.go:72-75]().
*   `Run(ctx context.Context, execution *coretool.Execution)`: Executes the `neutron` scan [tools/neutron/neutron.go:118-164]().
*   `neutronFlags`: Defines the command-line flags for `neutron` [tools/neutron/neutron.go:34-62]().
*   `loadTemplates(ctx context.Context, flags neutronFlags, proxyURL string)`: Loads and filters templates [tools/neutron/neutron.go:200-219]().
*   `readNeutronTargets(inputs []string, input, listFile string)`: Reads targets from arguments or a file [tools/neutron/neutron.go:170-198]().
*   `sdkneutron.Engine.Execute`: The core `neutron` library function for running templates [tools/neutron/neutron.go:260]().

### neutron Data Flow
```mermaid
graph TD
    A[User Input: -u target, -t template, --finger, --tags] --> B{neutron.Command.Run};
    B --> C{toolargs.ResolveRelativePaths};
    C --> D{readNeutronTargets};
    D --> E{coretool.ResolveExecutionEgress};
    E --> F{loadTemplates};
    F --> G[sdkneutron.Engine.Execute];
    G -- Matched Template (sdktypes.Result) --> H{neutron.Command.OnResult};
    H --> I[Emit Artifact (ArtifactKindVulnerability)];
    G -- Raw Output --> J[Write to Stdout/OutputFile];
```
Sources:
* [tools/neutron/neutron.go:28-32]()
* [tools/neutron/neutron.go:34-62]()
* [tools/neutron/neutron.go:51-53]()
* [tools/neutron/neutron.go:72-75]()
* [tools/neutron/neutron.go:118-164]()
* [tools/neutron/neutron.go:121]()
* [tools/neutron/neutron.go:160]()
* [tools/neutron/neutron.go:170-198]()
* [tools/neutron/neutron.go:200-219]()
* [tools/neutron/neutron.go:260]()
* [tools/neutron/neutron.go:266-271]()
* [tools/neutron/neutron.go:268]()
* [tools/neutron/neutron.go:272-277]()

## proton: Sensitive Info Scanning

`proton` is a scanner dedicated to identifying sensitive information. It is integrated into the `cyber-audit` distribution and can be used to find content leaks.

### Implementation Details

`proton` is listed as a tool in the `cyber-audit` bundle [audit/cmd/cyber-audit/bundle.yaml:3](). Its usage is described in the `audit/pkg/exts/audit/skills/tools.md` skill document [audit/pkg/exts/audit/skills/tools.md:76-83]().

The `proton` tool is expected to be installed and managed by `arsenal` within the `cyber-audit` context.

### Data Flow (conceptual)

1.  **Input**: `proton` takes an input directory (`-i .`) and a content type (`-c keys`) [audit/pkg/exts/audit/skills/tools.md:76-77]().
2.  **Scanning Logic**: It scans the specified input for patterns matching sensitive information, such as API keys, based on its templates.
3.  **Output**: Results are output in JSONL format (`-j`) to a specified output file (`-o <output>/proton.jsonl`) [audit/pkg/exts/audit/skills/tools.md:76-77]().
4.  **Result Aggregation**: Results aggregate by rule and path, and all events are inspected to preserve multiple occurrences [audit/pkg/exts/audit/skills/tools.md:80-81]().
5.  **Exclusions**: The assigned report directory and `.git` are excluded when applicable [audit/pkg/exts/audit/skills/tools.md:81-82]().

### Key Concepts

*   **Content Leak Evidence**: `proton` is specifically used to find evidence of sensitive content leaks [audit/pkg/exts/audit/skills/tools.md:74]().
*   **Templates**: It uses templates to define patterns for sensitive information [audit/pkg/exts/audit/skills/tools.md:77]().
*   **Audit Integration**: It's a key tool in the `cyber-audit` toolchain for static analysis.

Sources:
* [audit/cmd/cyber-audit/bundle.yaml:3]()
* [audit/pkg/exts/audit/skills/tools.md:74]()
* [audit/pkg/exts/audit/skills/tools.md:76-77]()
* [audit/pkg/exts/audit/skills/tools.md:80-81]()
* [audit/pkg/exts/audit/skills/tools.md:81-82]()

## katana: Web Crawling

`katana` is a web crawling tool used for deep discovery of web assets, including JavaScript-rendered pages and parameter discovery. It integrates the `github.com/projectdiscovery/katana` library.

### Implementation Details

The `katana.Command` struct [tools/katana/katana.go:35-37]() wraps the `katana` functionality. It's designed to be used both as a standalone command and as a capability within the `scan` pipeline.

The `Run` method [tools/katana/katana.go:127-200]() handles argument parsing, proxy injection, and execution of the `katana` crawler.

### Data Flow

1.  **Input**: `katana` takes a target URL (`-u`) or a list of URLs (`-list`) [tools/katana/katana.go:67]().
2.  **Argument Resolution**: `toolargs.ResolveRelativePaths` [tools/katana/katana.go:130]() resolves relative paths.
3.  **Default Options**: `katana` forces agent-friendly defaults like `Silent`, `NoColors`, and `DisableUpdateCheck` [tools/katana/katana.go:143-145]().
4.  **Proxy Injection**: `coretool.ResolveExecutionEgress` and `options.Proxy` [tools/katana/katana.go:149-152]() ensure the `aiscan` proxy is used.
5.  **Browser Configuration**: `configureBrowserOptions` [tools/katana/katana.go:153]() configures headless browser settings, potentially discovering system browsers via `browserutil.Discover()` [tools/scan/capability_katana.go:140-147]().
6.  **Execution**: Depending on `options.ChromeWSUrl`, `options.Headless`, or `options.HeadlessHybrid`, `katana` uses either `headless.New`, `hybrid.New`, or `standard.New` to create the crawler engine [tools/katana/katana.go:198-200]().
7.  **Result Handling**: The `OnResult` callback [tools/katana/katana.go:178-183]() collects results and emits `ArtifactKindWeb` events via `c.EmitArtifactCtx` [tools/katana/katana.go:181]().
8.  **Output**: Results are collected by a `resultCollector` [tools/katana/katana.go:176]() and processed.

### Key Functions and Classes

*   `katana.Command`: The `aiscan` wrapper for the `katana` crawler [tools/katana/katana.go:35-37]().
*   `katana.New()`: Constructor for `katana.Command` [tools/katana/katana.go:39-42]().
*   `Run(ctx context.Context, execution *coretool.Execution)`: Executes the `katana` crawl [tools/katana/katana.go:127-200]().
*   `readFlags(args []string)`: Parses command-line arguments into `katanatypes.Options` [tools/katana/katana.go:138]().
*   `configureBrowserOptions(options *katanatypes.Options)`: Configures browser settings for headless crawling [tools/katana/katana.go:153]().
*   `resultCollector`: Collects `katana` output results [tools/katana/katana.go:176]().
*   `engine.Engine`: Interface for `katana`'s crawling engines (`standard`, `headless`, `hybrid`) [tools/katana/katana.go:198-200]().

### katana Integration in Scan Pipeline

`katana` is integrated into the `scan` pipeline as `katana_crawl` and `katana_deep` capabilities [tools/scan/capability_katana.go:26-27]().

*   **`katana_crawl`**: Enabled in both `quick` and `full` modes, with a default depth of 2 (or 1 in `quick` if `p.CrawlDepth` is not set) [tools/scan/capability_katana.go:34-38, 50-52]().
*   **`katana_deep`**: Enabled only in `full` mode, with a depth of 3 and `jsMode` enabled for JavaScript crawling [tools/scan/capability_katana.go:40-42, 62-68](). This capability leverages headless browser features for dynamic content.

The `runKatanaCrawl` function [tools/scan/capability_katana.go:76-183]() is responsible for executing `katana` within the `scan` pipeline. It sets up `katanatypes.Options`, handles result emission, and manages the crawler lifecycle. It also uses `browserutil.Discover()` to find a system browser for headless mode [tools/scan/capability_katana.go:140-147]().

### katana Capability Data Flow
```mermaid
graph TD
    A[scan pipeline: webTarget event] --> B{runKatanaCrawl};
    B -- depth, jsMode --> C[katanatypes.Options];
    C -- if jsMode --> D{browserutil.Discover};
    D -- SystemChromePath --> C;
    C --> E[katana engine (headless/standard)];
    E -- Crawl(URL) --> F[katanaoutput.Result];
    F --> G{handleResult};
    G --> H[Emit targetEvent (new webTarget)];
```
Sources:
* [tools/katana/katana.go:35-37]()
* [tools/katana/katana.go:39-42]()
* [tools/katana/katana.go:67]()
* [tools/katana/katana.go:127-200]()
* [tools/katana/katana.go:130]()
* [tools/katana/katana.go:138]()
* [tools/katana/katana.go:143-145]()
* [tools/katana/katana.go:149-152]()
* [tools/katana/katana.go:153]()
* [tools/katana/katana.go:176]()
* [tools/katana/katana.go:178-183]()
* [tools/katana/katana.go:181]()
* [tools/katana/katana.go:198-200]()
* [tools/scan/capability_katana.go:26-27]()
* [tools/scan/capability_katana.go:34-38]()
* [tools/scan/capability_katana.go:40-42]()
* [tools/scan/capability_katana.go:50-52]()
* [tools/scan/capability_katana.go:62-68]()
* [tools/scan/capability_katana.go:76-183]()
* [tools/scan/capability_katana.go:140-147]()

## passive: FOFA/Hunter/Shodan Recon

`passive` refers to the capability of performing OSINT (Open Source Intelligence) reconnaissance using external services like FOFA, Hunter, and Shodan. This is typically done by querying these platforms for information related to discovered assets or targets.

### Implementation Details

The `pkg/exts/scanner/recon.go` file defines the configuration for passive reconnaissance. The `ReconOptions` struct [pkg/exts/scanner/recon.go:12-17]() holds API keys for FOFA, Hunter, and Tavily, as well as proxy settings and a query limit.

The `ReconSection()` function [pkg/exts/scanner/recon.go:23-48]() declares the configuration section, including environment variable mappings for API keys (`FOFA_KEY`, `HUNTER_API_KEY`, `TAVILY_API_KEY`) and proxy (`RECON_PROXY`).

### Data Flow (conceptual)

1.  **Configuration**: `ReconOptions` are loaded from the `cyber.yaml` configuration file or environment variables [pkg/exts/scanner/recon.go:51-71]().
2.  **Trigger**: A `passive` scan might be triggered by initial target input or by `gogo`/`spray` discovering domains/IPs.
3.  **Query External Services**: The `passive` engine uses the configured API keys to send queries to FOFA, Hunter, or Shodan.
4.  **Receive and Parse Results**: It receives responses and extracts relevant information (e.g., open ports, associated domains, technologies).
5.  **Artifact Emission**: The extracted data is converted into `aiscan` artifacts (e.g., `ArtifactKindHost`, `ArtifactKindWeb`) and emitted to the event bus.
6.  **Output**: The gathered reconnaissance data is presented to the user.

### Key Functions and Classes

*   `ReconOptions`: Struct holding configuration for passive reconnaissance [pkg/exts/scanner/recon.go:12-17]().
*   `ReconSection()`: Defines the configuration section and environment variable mappings [pkg/exts/scanner/recon.go:23-48]().
*   `ReadRecon(option *cfg.Option)`: Decodes the `recon` section from parsed options [pkg/exts/scanner/recon.go:51-71]().
*   `ReconFlagGroup()`: Contributes `recon` flags to a command, hidden if not a full edition build [pkg/exts/scanner/recon.go:73-76]().

### Passive Recon Configuration
```mermaid
graph TD
    A[cyber.yaml] --> B{ReadRecon};
    C[Environment Variables (FOFA_KEY, HUNTER_API_KEY)] --> B;
    B --> D[ReconOptions];
    D -- API Keys, Proxy, Limit --> E[Passive Recon Engine];
    E -- Queries --> F[FOFA/Hunter/Shodan APIs];
    F -- Results --> E;
    E --> G[Emit Artifacts];
```
Sources:
* [pkg/exts/scanner/recon.go:12-17]()
* [pkg/exts/scanner/recon.go:23-48]()
* [pkg/exts/scanner/recon.go:51-71]()
* [pkg/exts/scanner/recon.go:73-76]()

## arsenal: Package Manager for External Tools

`arsenal` acts as a package manager within `aiscan` for external security tools. This allows `aiscan` to extend its capabilities by integrating and managing tools that are not natively built into the `aiscan` binary.

### Implementation Details

`arsenal` is used within the `cyber-audit` toolchain to manage external tools like `ast-grep`, `osv-scanner`, and `rg` [audit/cmd/cyber-audit/bundle.yaml:3](). The `audit/pkg/exts/audit/skills/tools.md` skill document provides examples of using `arsenal` to search for and install reverse engineering plugins [audit/pkg/exts/audit/skills/tools.md:90-97]().

The `audit/internal/toolchain/bundle_spec_generated.go` file defines the `ToolSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-18]() which lists the tools and their versions managed by `arsenal` for the `cyber-audit` bundle.

### Data Flow

1.  **Tool Definition**: `ToolSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-18]() defines the required tools, their versions, repositories, and platform-specific assets.
2.  **User Command**: A user or an agent might issue an `arsenal` command (e.g., `arsenal search reverse`, `arsenal install goresym`) [audit/pkg/exts/audit/skills/tools.md:90-97]().
3.  **Tool Discovery/Resolution**: `arsenal` uses its catalog (e.g., `arsenal.yaml`) to find information about the requested tool.
4.  **Installation**: If a tool is missing or needs updating, `arsenal` downloads the correct binary for the current platform and installs it in the `BinPath` [audit/internal/toolchain/tools_test.go:91-101]().
5.  **Validation**: After installation, `arsenal` can validate the installed tool (e.g., by checking its version) [audit/internal/toolchain/tools_test.go:91-101]().
6.  **Execution Context**: `arsenal` ensures that the installed tools are available in the execution environment for other `aiscan` commands or agents.

### Key Functions and Classes

*   `crtm.BundleSpec`: Defines a bundle of tools, including their IDs, versions, and definitions [audit/internal/toolchain/bundle_spec_generated.go:10-18]().
*   `registry.ToolEntry`: Represents a single tool with its name, version, repository, and platform assets [audit/internal/toolchain/bundle_spec_generated.go:17]().
*   `ToolSpec`: The generated bundle specification for `cyber-audit` [audit/internal/toolchain/bundle_spec_generated.go:10-18]().
*   `crtm.Manager`: The core `arsenal` manager responsible for tool installation and lookup [audit/internal/toolchain/tools_test.go:143-148]().
*   `Manager.Check(ctx context.Context)`: Checks the status of required tools [audit/internal/toolchain/tools_test.go:56]().
*   `Manager.Ensure(ctx context.Context, w io.Writer)`: Ensures all required tools are installed, installing missing ones [audit/internal/toolchain/tools_test.go:103]().

### Arsenal Tool Management
```mermaid
graph TD
    A[arsenal.yaml / ToolSpec] --> B{crtm.Manager};
    C[User Command: arsenal install <tool>] --> B;
    B -- Tool Definition --> D[registry.ToolEntry];
    D -- Platform-specific Asset --> E[Download Tool Binary];
    E --> F[Install to BinPath];
    F --> G{Validate Tool Version};
    G -- Success --> H[Tool Available for Use];
    G -- Failure --> I[Error Report];
```
Sources:
* [audit/cmd/cyber-audit/bundle.yaml:3]()
* [audit/internal/toolchain/bundle_spec_generated.go:10-18]()
* [audit/internal/toolchain/bundle_spec_generated.go:17]()
* [audit/internal/toolchain/tools_test.go:56]()
* [audit/internal/toolchain/tools_test.go:91-101]()
* [audit/internal/toolchain/tools_test.go:103]()
* [audit/internal/toolchain/tools_test.go:143-148]()
* [audit/pkg/exts/audit/skills/tools.md:90-97]()

---

# Page: Curl Tool and HTTP Client

# Curl Tool and HTTP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/curl/client.go](tools/curl/client.go)
- [tools/curl/client_test.go](tools/curl/client_test.go)
- [tools/curl/curl.go](tools/curl/curl.go)
- [tools/curl/parse.go](tools/curl/parse.go)
- [tools/curl/parse_test.go](tools/curl/parse_test.go)
- [tools/curl/proxy_routing_test.go](tools/curl/proxy_routing_test.go)
- [tools/curl/routing.go](tools/curl/routing.go)
- [tools/curl/routing_test.go](tools/curl/routing_test.go)
- [tools/proxy/curl_routing_test.go](tools/proxy/curl_routing_test.go)

</details>



This page provides a deep dive into `aiscan`'s pure-Go `curl` replacement, detailing its command parsing, browser naturalization headers, evidence-first artifact emission, ASCII wire tracing, resolve mapping, cookie jar management, proxy and egress integration, and TLS configuration. This `curl` implementation aims to provide a familiar interface while integrating seamlessly with `aiscan`'s security scanning and evidence collection capabilities.

## Overview and Purpose

The `curl` tool in `aiscan` is a custom implementation designed to mimic the behavior of the standard `curl` command-line utility. Its primary purpose is to enable HTTP requests within the `aiscan` ecosystem, but with several key enhancements tailored for security testing:

*   **Browser Naturalization**: Requests are automatically augmented with browser-like headers to appear as legitimate web traffic, reducing the likelihood of detection by WAFs or other security controls [tools/curl/client.go:37-54]().
*   **Evidence-First Artifact Emission**: Every request and response is captured and emitted as an `aop/tool.Artifact` [tools/curl/client_test.go:56-99](), providing a detailed record for analysis and reporting.
*   **Proxy and Egress Integration**: All requests are routed through `aiscan`'s MITM (Man-in-the-Middle) proxy infrastructure, allowing for traffic interception, modification, and attribution [tools/curl/client.go:67-81]().
*   **ASCII Wire Tracing**: Supports detailed logging of the raw request and response bytes for debugging and deeper analysis [tools/curl/client.go:87-93]().
*   **Resolve Mapping**: Allows mapping hostnames to specific IP addresses, useful for testing internal services or bypassing DNS [tools/curl/parse.go:78]().
*   **Cookie Management**: Includes a cookie jar for persistent session management across requests [tools/curl/client.go:123-127,200-204]().
*   **TLS Configuration**: Provides options for insecure TLS connections (`-k`) and integrates with the proxy's CA certificates [tools/curl/client.go:71-75]().

This `curl` implementation shadows the system `curl` binary, ensuring that agents can use it without modification while benefiting from `aiscan`'s specialized features [tools/curl/curl.go:14-19]().

Sources:
* [tools/curl/client.go:37-54]()
* [tools/curl/client.go:67-81]()
* [tools/curl/client.go:71-75]()
* [tools/curl/client.go:87-93]()
* [tools/curl/client.go:123-127]()
* [tools/curl/client.go:200-204]()
* [tools/curl/client_test.go:56-99]()
* [tools/curl/curl.go:14-19]()
* [tools/curl/parse.go:78]()

## Command Parsing

The `curl` tool parses command-line arguments into a structured `Request` object [tools/curl/parse.go:43-82](). This parsing logic is designed to be compatible with a subset of standard `curl` flags, rejecting unsupported flags to prevent silent misbehavior [tools/curl/parse.go:109-110,119-126]().

The `Parse` function [tools/curl/parse.go:110-199]() iterates through the provided arguments, identifying short flags (e.g., `-X`, `-H`) and long flags (e.g., `--request`, `--header`). It handles bundled short flags (e.g., `-sSL`) [tools/curl/parse.go:200-204]() and flags that take values, either inline (`--flag=value`) or as the next argument (`--flag value`) [tools/curl/parse.go:123-140]().

Key structures involved in parsing:
*   `Header`: Represents a single HTTP header, supporting value setting, empty values, and removal [tools/curl/parse.go:13-17]().
*   `DataPart`: Describes a part of the request body, handling file uploads (`@file`), binary data, raw data, and URL encoding [tools/curl/parse.go:22-29]().
*   `FormPart`: Represents a multipart form field, supporting plain fields, file uploads, and content from files [tools/curl/parse.go:34-40]().
*   `ResolveEntry`: Defines a host-to-IP mapping for `--resolve` [tools/curl/parse.go:87-92]().
*   `ConnectToEntry`: Defines a connection mapping for `--connect-to` [tools/curl/routing.go:20-23]().

The parser also infers the HTTP method (e.g., `POST` if `-d` or `-F` is used without `-G`) [tools/curl/parse.go:176-184]() and applies default behaviors like including headers for HEAD requests [tools/curl/parse.go:185-187](). It explicitly rejects combinations of flags that are mutually exclusive, such as `-d` and `-F` [tools/curl/parse.go:191-193]().

### Command Parsing Flow

```mermaid
graph TD
    A[Start: `curl` command with args] --> B{Call `Parse(args)`};
    B --> C{Iterate through args};
    C -- arg starts with "--" --> D{Handle long flag};
    D -- name="request", value --> D1[Set `Request.Method`];
    D -- name="header", value --> D2[Add `Header` to `Request.Headers`];
    D -- name="data", value --> D3[Add `DataPart` to `Request.Data`];
    D -- name="resolve", value --> D4[Add `ResolveEntry` to `Request.Resolve`];
    D -- name="connect-to", value --> D5[Add `ConnectToEntry` to `Request.ConnectTo`];
    D -- other long flags --> D6[Set corresponding `Request` fields];
    C -- arg starts with "-" --> E{Handle short flag bundle};
    E -- iterate chars in bundle --> E1{Check `valueShort` or `boolShort`};
    E1 -- value-taking flag --> E2[Get value from next arg or inline];
    E2 --> D[Handle as long flag];
    E1 -- boolean flag --> D[Handle as long flag];
    C -- other arg --> F[Add to `urls` list];
    C -- end of args --> G{Post-processing};
    G -- `Request.URL` empty and `urls` has one entry --> G1[Set `Request.URL`];
    G -- `Request.Method` empty --> G2[Infer method based on `Head`, `Data`, `Form`, `Get`];
    G -- `Head` is true --> G3[Set `Include` to true];
    G -- validate flag combinations --> G4[Reject invalid combinations];
    G --> H[Return `Request` object or error];
```

Sources:
* [tools/curl/parse.go:13-17]()
* [tools/curl/parse.go:22-29]()
* [tools/curl/parse.go:34-40]()
* [tools/curl/parse.go:43-82]()
* [tools/curl/parse.go:87-92]()
* [tools/curl/parse.go:109-110]()
* [tools/curl/parse.go:110-199]()
* [tools/curl/parse.go:119-126]()
* [tools/curl/parse.go:123-140]()
* [tools/curl/parse.go:176-184]()
* [tools/curl/parse.go:185-187]()
* [tools/curl/parse.go:191-193]()
* [tools/curl/parse.go:200-204]()
* [tools/curl/routing.go:20-23]()

## Browser Naturalization Headers

To make requests appear as if they originate from a standard web browser, the `curl` tool automatically injects a set of default HTTP headers. This "browser naturalization" helps in evading detection by systems that might block or flag requests from known automation tools.

The `chromeUserAgent` constant [tools/curl/client.go:37]() defines a stable Chrome User-Agent string. The `browserDefaults` variable [tools/curl/client.go:43-54]() holds a slice of `Header` structs, specifying common browser headers like `Accept`, `Accept-Language`, `Sec-Ch-Ua`, `Sec-Fetch-Dest`, etc. These headers are applied by the `applyHeaders` function [tools/curl/client.go:121]() to the `http.Request` object.

Crucially, these default headers are only added if the user has not explicitly set them via `-H` or `-A` flags [tools/curl/client_test.go:134-148](). This ensures that user-specified headers always take precedence, allowing for fine-grained control when needed. The `User-Agent` is also set to `chromeUserAgent` unless overridden [tools/curl/client_test.go:121-131]().

Sources:
* [tools/curl/client.go:37]()
* [tools/curl/client.go:43-54]()
* [tools/curl/client.go:121]()
* [tools/curl/client_test.go:121-131]()
* [tools/curl/client_test.go:134-148]()

## Evidence-First Artifact Emission

A core feature of `aiscan`'s `curl` is its "evidence-first" approach to artifact emission. Every HTTP exchange performed by the `curl` tool is captured and emitted as a `toolpb.Artifact` [tools/curl/client_test.go:56-99](). This artifact contains structured data about the request and response, which is then processed by `aiscan`'s event bus and stored for later analysis.

The `capturingTransport` [tools/curl/client.go:89]() wraps the underlying `http.RoundTripper` and is responsible for intercepting the `http.Response` before it's returned. It stores the response in a slice (`responses`) [tools/curl/client.go:88]() and later, the `dumpResponseHeaders` function [tools/curl/client.go:161]() and `persistResponseCookies` function [tools/curl/client.go:200]() contribute to the artifact generation.

The `toolpb.Artifact` includes metadata such as `Tool` (set to "spray" for web summaries), `Kind` (e.g., `toolpb.ArtifactKindWeb`), and `Target` URL [tools/curl/client_test.go:83-86](). The `Data` field of the artifact contains a JSON summary of the HTTP exchange, including the URL, status code, content type, and body length [tools/curl/client_test.go:87-98](). This structured data allows `aiscan` to normalize and store web-related findings as SCO (Structured Cyber Objects) nodes.

### Artifact Emission Flow

```mermaid
graph TD
    A[HTTP Request Initiated] --> B{`client.Do(httpReq)`};
    B --> C{`capturingTransport.RoundTrip`};
    C --> D[Execute actual HTTP request];
    D --> E[Receive `http.Response`];
    E --> F[Store `http.Response` in `capturingTransport.responses`];
    F --> G[Return `http.Response` to `client.Do`];
    G --> H[`do` function continues processing];
    H --> I{`dumpResponseHeaders`};
    I --> J{`persistResponseCookies`};
    J --> K{`c.emitArtifact(ctx, traffic.FlowFromHTTP(...))`};
    K --> L[Event Bus (`aop.EventPublisher`)];
    L --> M[Artifact Ingestor];
    M --> N[Normalize to SCO nodes];
    N --> O[Store in `artifactTestStore` (example)];
```

Sources:
* [tools/curl/client.go:88]()
* [tools/curl/client.go:89]()
* [tools/curl/client.go:161]()
* [tools/curl/client.go:200]()
* [tools/curl/client.go:208]()
* [tools/curl/client_test.go:56-99]()
* [tools/curl/client_test.go:83-86]()
* [tools/curl/client_test.go:87-98]()

## ASCII Wire Tracing

The `curl` tool supports ASCII wire tracing via the `--trace-ascii` flag [tools/curl/curl.go:72](). This feature allows users to capture a detailed log of the raw bytes exchanged during the HTTP request and response, including headers and body content. This is invaluable for debugging network issues, understanding protocol interactions, or verifying the exact content sent and received.

The `openASCIITrace` function [tools/curl/client.go:82]() initializes a `traceWriter` if `--trace-ascii` is specified. This `traceWriter` then integrates with the `httptrace.ClientTrace` [tools/curl/client.go:128-142]() to log connection events and with the `capturingTransport` [tools/curl/client.go:89]() to capture the raw request and response data. The `traceWriter` writes the captured data to the specified file, or to `stdout`/`stderr` if special filenames (`-` or `%`) are used.

Sources:
* [tools/curl/client.go:82]()
* [tools/curl/client.go:89]()
* [tools/curl/client.go:128-142]()
* [tools/curl/curl.go:72]()

## Resolve Mapping and Connect-To

The `curl` tool provides two mechanisms for controlling connection routing: `--resolve` and `--connect-to`.

*   **`--resolve`**: The `--resolve` flag [tools/curl/curl.go:87]() allows users to specify custom DNS mappings for specific hostnames and ports. This is particularly useful in penetration testing scenarios where one might need to:
    *   Test internal services that are not publicly resolvable.
    *   Bypass DNS-based load balancing to target a specific server.
    *   Test applications with hardcoded IP addresses.
    A `ResolveEntry` struct [tools/curl/parse.go:87-92]() captures the host, port, and a list of IP addresses for a given mapping. These entries are collected in the `Request.Resolve` slice [tools/curl/parse.go:78]().

*   **`--connect-to`**: The `--connect-to` flag [tools/curl/curl.go:88]() allows redirecting a connection for a given `host:port` pair to a different `target_host:target_port` while preserving the original URL's host and TLS SNI name. This is useful for scenarios like port forwarding or testing services behind a proxy without altering the application's perceived destination. A `ConnectToEntry` struct [tools/curl/routing.go:20-23]() captures these mappings.

Both `--resolve` and `--connect-to` are handled by the `mappedDialer` function [tools/curl/routing.go:91-153](). This custom dialer intercepts connection attempts, applies the specified mappings, and then uses the underlying `net.Dialer` or proxy dialer to establish the connection.

A critical constraint is that these connection mappings are applied *before* routing through a proxy. If a proxy is active, the `mappedDialer` ensures that the `CONNECT` request (for HTTP/HTTPS proxies) or SOCKS request carries the *mapped* destination, not the original one [tools/curl/routing.go:94-112](). The proxy endpoint itself is never subject to destination mappings.

Sources:
* [tools/curl/client.go:75-81]()
* [tools/curl/curl.go:87]()
* [tools/curl/curl.go:88]()
* [tools/curl/parse.go:78]()
* [tools/curl/parse.go:87-92]()
* [tools/curl/routing.go:20-23]()
* [tools/curl/routing.go:91-153]()
* [tools/curl/routing.go:94-112]()
* [tools/proxy/curl_routing_test.go:53-63]()

## Cookie Jar

The `curl` tool provides robust cookie management capabilities, essential for maintaining session state across multiple requests. It supports both sending cookies with a request and persisting received cookies.

*   **Sending Cookies**: The `-b` or `--cookie` flag [tools/curl/curl.go:65]() allows specifying cookies to be sent with the request. This can be a simple `key=value` string or a path to a file containing cookies. The `seedCookies` function [tools/curl/client.go:123]() is responsible for parsing these inputs and populating the `http.Client`'s `cookiejar.Jar`.
*   **Persisting Cookies**: The `-c` or `--cookie-jar` flag [tools/curl/curl.go:66]() specifies a file where cookies received during the exchange should be written. The `persistResponseCookies` function [tools/curl/client.go:200]() handles writing the contents of the `cookiejar.Jar` to the specified file after the HTTP exchange is complete.

The `http.Client` is initialized with a `cookiejar.Jar` [tools/curl/client.go:694-696]() to automatically handle cookie storage and retrieval for subsequent requests within the same client instance.

Sources:
* [tools/curl/client.go:123]()
* [tools/curl/client.go:200]()
* [tools/curl/client.go:694-696]()
* [tools/curl/curl.go:65]()
* [tools/curl/curl.go:66]()

## Proxy and Egress Integration

The `aiscan` `curl` tool is designed to integrate tightly with the platform's MITM proxy infrastructure. By default, all requests are routed through the `aiscan` runner's proxy, which enables traffic capture, modification, and attribution.

*   **Default Proxy Routing**: The `do` function [tools/curl/client.go:61]() receives an `egress` parameter, which contains the `ProxyURL` and `CAPath` provided by the `aiscan` runner [tools/curl/client.go:67](). This `egress` is resolved by `coretool.ResolveExecutionEgress` [tools/curl/curl.go:134]() based on the execution environment.
*   **Proxy Override**: Users can explicitly override the injected proxy for a specific invocation using the `-x` or `--proxy` flag [tools/curl/curl.go:82](). If this flag is used, the `proxyURL` for the request is set to the user-provided value [tools/curl/client.go:69-74]().
*   **TLS Integration**: When routing through the `aiscan` MITM proxy, the proxy's CA certificate is used to establish trust. The `buildClient` function [tools/curl/client.go:75]() loads the CA certificate from `egress.CAPath` and adds it to the `x509.CertPool` for the `tls.Config` [tools/curl/client.go:71-75](). This ensures that TLS connections through the MITM proxy are properly validated.
*   **Attribution**: Requests routed through the runner's proxy are attributed by their tool-call ID and captured as `http.exchange` evidence, providing a clear audit trail [tools/proxy/curl_routing_test.go:96-99]().

Sources:
* [tools/curl/client.go:61]()
* [tools/curl/client.go:67]()
* [tools/curl/client.go:69-74]()
* [tools/curl/client.go:71-75]()
* [tools/curl/client.go:75]()
* [tools/curl/curl.go:82]()
* [tools/curl/curl.go:134]()
* [tools/proxy/curl_routing_test.go:96-99]()

## TLS Configuration

The `curl` tool provides options for configuring TLS behavior, particularly relevant in security testing scenarios.

*   **Insecure TLS**: The `-k` or `--insecure` flag [tools/curl/curl.go:81]() disables TLS certificate verification. When this flag is set, the `tls.Config` for the `http.Client` is configured with `InsecureSkipVerify: true` [tools/curl/client.go:71-75](), allowing connections to servers with invalid or self-signed certificates.
*   **CA Certificate Integration**: As mentioned in the proxy section, if a `CAPath` is provided by the `egress` (typically from the `aiscan` MITM proxy), the certificate at that path is loaded and added to the `RootCAs` of the `tls.Config` [tools/curl/client.go:71-75](). This allows the `curl` client to trust the MITM proxy's generated certificates.
*   **HTTP/2 and HTTP/1.1**: The `--http2` and `--http1.1` flags [tools/curl/curl.go:85-86]() allow specifying the preferred or required HTTP protocol version. These flags influence the `NextProtos` field of the `tls.Config` [tools/curl/client.go:71-75]().

Sources:
* [tools/curl/client.go:71-75]()
* [tools/curl/curl.go:81]()
* [tools/curl/curl.go:85-86]()

## `curl` Command Registration

The `curl` tool is registered as a capability within the `aiscan` framework, making it available for use by agents and other components.

The `init` function in `tools/curl/register.go` [tools/curl/register.go:8-16]() performs the registration:
1.  It registers a `capability.Descriptor` with the ID "curl", marking it as a `KindScanner` and part of the "scanner" group [tools/curl/register.go:9-13](). This descriptor provides metadata like its CLI name, summary, and usage information.
2.  It registers a `commands.Factory` [tools/curl/register.go:14-16]() for the "curl" capability. This factory defines how to build an instance of the `curl.Command`.
    *   The `Build` method [tools/curl/register.go:16]() creates a new `curl.Command` instance using `New()` [tools/curl/register.go:16]().
    *   It then configures the command with a logger, the scanner proxy, and an event emitter, all retrieved from the `commands.Deps` dependency bag [tools/curl/register.go:16]().
    *   Finally, it registers the `curl.Command` with the `commands.CommandRegistry`, providing its name, usage, quick reference, description path (linking to `skills/aiscan/okf/easm/curl.md`), and its `Run` method [tools/curl/register.go:16]().

This registration process ensures that `curl` is discoverable and executable within the `aiscan` environment, allowing it to be invoked like any other `aiscan` command.

### `curl` Command Registration Diagram

```mermaid
graph TD
    A[tools/curl/register.go:init()] --> B{`capability.Register`};
    B --> C[Register "curl" `capability.Descriptor`];
    C -- ID: "curl", Kind: "Scanner", Group: "scanner" --> D[Capability Registry];

    A --> E{`commands.RegisterFactory`};
    E --> F[Register `commands.Factory` for "curl"];
    F -- `Build` method --> G{`curl.New()`};
    G --> H[Configure `curl.Command` with `Logger`, `Proxy`, `Events` from `commands.Deps`];
    H --> I{`commands.CommandRegistry.Register`};
    I -- Name, Usage, QuickReference, DescriptionPath, Run --> J[Command Registry];

    subgraph `aiscan` Binary
        K[cmd/aiscan/imports.go] --> L[import _ "github.com/chainreactors/cyber/tools/curl"];
        L --> A;
    end
```

Sources:
* [tools/curl/curl.go:29-33]()
* [tools/curl/register.go:8-16]()
* [tools/curl/register.go:9-13]()
* [tools/curl/register.go:14-16]()
* [tools/curl/register.go:16]()
* [tools/curl/register.go:16]()
* [tools/curl/register.go:16]()
* [tools/curl/register.go:16]()

## `curl` Execution Flow

The `Run` method of the `curl.Command` [tools/curl/curl.go:118-135]() is the entry point for executing a `curl` request.

1.  **Argument Parsing**: It first calls `Parse(execution.Args)` [tools/curl/curl.go:121]() to convert the command-line arguments into a `Request` object.
2.  **Version Check**: If the `--version` flag is present, it prints the compatibility version and exits [tools/curl/curl.go:125-128]().
3.  **Working Directory**: Determines the working directory for file operations (e.g., cookie jars, output files) [tools/curl/curl.go:130-133]().
4.  **Egress Resolution**: Resolves the `coretool.Egress` (proxy URL and CA path) for the execution [tools/curl/curl.go:134]() using `coretool.ResolveExecutionEgress`.
5.  **Execution**: Calls the internal `do` method [tools/curl/curl.go:134]() with the parsed `Request`, resolved `Egress`, working directory, and `stdout`/`stderr` writers.

The `do` method [tools/curl/client.go:61-209]() orchestrates the actual HTTP request:
1.  **Proxy/Resolve Handling**: Configures the proxy and handles `--resolve` and `--connect-to` mappings [tools/curl/client.go:67-81]().
2.  **Client Building**: Calls `c.buildClient` [tools/curl/client.go:75]() to create an `http.Client` with appropriate transport, TLS configuration, and cookie jar.
3.  **ASCII Trace**: Initializes ASCII wire tracing if requested [tools/curl/client.go:82-86]().
4.  **Request Preparation**: Parses the URL, builds the request body (from `-d`, `-F` flags) [tools/curl/client.go:99-102](), and creates an `http.Request` object [tools/curl/client.go:117-120]().
5.  **Header Application**: Applies browser naturalization headers and user-specified headers [tools/curl/client.go:121]().
6.  **Cookie Seeding**: Seeds the cookie jar with cookies from `-b` [tools/curl/client.go:123-127]().
7.  **Request Execution**: Executes the `http.Request` using `client.Do(httpReq)` [tools/curl/client.go:149]().
8.  **Response Handling**:
    *   Dumps response headers if `-D` is used [tools/curl/client.go:161]().
    *   Handles `--fail` logic for HTTP 4xx/5xx responses [tools/curl/client.go:164-169]().
    *   Writes the response body to `stdout` or a file specified by `-o` [tools/curl/client.go:171-176]().
    *   Includes response headers in output if `-i` is used [tools/curl/client.go:178-181]().
    *   Persists cookies to a file if `-c` is used [tools/curl/client.go:200-204]().
    *   Emits `toolpb.Artifact` for the HTTP exchange [tools/curl/client.go:208]().

### `curl` Execution Data Flow

```mermaid
graph TD
    A[User executes `aiscan curl <args>`] --> B[`curl.Command.Run(ctx, execution)`];
    B --> C[`Parse(execution.Args)`];
    C -- `Request` object --> D[`curl.Command.do(ctx, req, egress, workDir, stdout, stderr)`];

    subgraph `do` function
        D --> D1{Resolve Egress & Proxy};
        D1 --> D2{Build `http.Client`};
        D2 -- `http.Client` with `cookiejar.Jar`, `tls.Config`, `capturingTransport` --> D3{Prepare `http.Request`};
        D3 -- `http.Request` with URL, Method, Body, Headers --> D4{Apply Browser Naturalization Headers};
        D4 --> D5{Seed Cookies from `-b`};
        D5 --> D6{Execute `client.Do(httpReq)`};
        D6 -- `http.Response` --> D7{Capture Response & Emit `toolpb.Artifact`};
        D7 --> D8{Handle Output: `-o`, `-D`, `-i`, `-w`};
        D8 --> D9{Persist Cookies to `-c`};
        D9 --> D10{Return result};
    end

    D7 --> E[Event Bus];
    E --> F[Artifact Ingestor];
    F --> G[SCO Node Storage];
    D8 --> H[Stdout/Stderr];
    D8 --> I[Output Files];
```

Sources:
* [tools/curl/client.go:61-209]()
* [tools/curl/client.go:67-81]()
* [tools/curl/client.go:75]()
* [tools/curl/client.go:82-86]()
* [tools/curl/client.go:99-102]()
* [tools/curl/client.go:117-120]()
* [tools/curl/client.go:121]()
* [tools/curl/client.go:123-127]()
* [tools/curl/client.go:149]()
* [tools/curl/client.go:161]()
* [tools/curl/client.go:164-169]()
* [tools/curl/client.go:171-176]()
* [tools/curl/client.go:178-181]()
* [tools/curl/client.go:200-204]()
* [tools/curl/client.go:208]()
* [tools/curl/curl.go:118-135]()
* [tools/curl/curl.go:121]()
* [tools/curl/curl.go:125-128]()
* [tools/curl/curl.go:130-133]()
* [tools/curl/curl.go:134]()

---

# Page: MITM Proxy and Traffic Infrastructure

# MITM Proxy and Traffic Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/traffic/exchange.go](aop/traffic/exchange.go)
- [aop/traffic/exchange_test.go](aop/traffic/exchange_test.go)
- [tools/curl/cookies.go](tools/curl/cookies.go)
- [tools/proxy/hub.go](tools/proxy/hub.go)
- [tools/proxy/hub_auth_test.go](tools/proxy/hub_auth_test.go)
- [tools/proxy/hub_test.go](tools/proxy/hub_test.go)
- [tools/proxy/hub_traffic.go](tools/proxy/hub_traffic.go)
- [tools/proxy/hub_traffic_test.go](tools/proxy/hub_traffic_test.go)
- [tools/proxy/mitm.go](tools/proxy/mitm.go)
- [tools/proxy/mitm_test.go](tools/proxy/mitm_test.go)
- [tools/proxy/traffic_handler.go](tools/proxy/traffic_handler.go)

</details>



This page provides a high-level overview of the traffic infrastructure within the `aiscan` platform, focusing on the ProxyHub, traffic capture mechanisms, and flow management. This subsystem is crucial for observing and analyzing network interactions initiated by `aiscan` tools and agents.

The core components include:
*   **ProxyHub**: The central MITM proxy that all `aiscan` tools route their traffic through.
*   **FlowStore**: A ring-buffer storage for captured HTTP flows, including body persistence.
*   **TrafficHandler**: An AOP namespace handler for configuring and querying the traffic infrastructure.
*   **Exchange Model**: The canonical representation of an HTTP request/response pair.

This page will introduce these components and their interrelationships. For detailed technical specifications and implementation specifics, please refer to the linked child pages.

## ProxyHub: The Central Traffic Interception Point

The ProxyHub (`proxy.ProxyHub` [tools/proxy/hub.go:31-65]()) acts as the stable, long-lived Man-in-the-Middle (MITM) proxy for all network traffic originating from `aiscan` tools. It is designed to be the single egress point, allowing for consistent traffic observation and control.

The ProxyHub supports two primary modes of operation:
*   **Capture Mode (mitm on)**: In this mode, the ProxyHub intercepts and records both HTTP and HTTPS traffic. For HTTPS, it performs MITM decryption, requiring clients to trust its generated CA certificate. This mode is essential for detailed traffic analysis.
*   **Relay Mode (mitm off)**: When capture is disabled, the ProxyHub acts as a pure relay. It routes traffic without interception, decryption, or recording. This mode is useful when only routing capabilities are needed, and no traffic observation is desired.

The ProxyHub's address and CA certificate path are injected into child processes and in-process HTTP clients, ensuring all traffic passes through it. The actual egress proxy chain, which can be dynamically swapped, is managed by the `proxy.State` [tools/proxy/hub.go:71-76]() component, allowing for live changes without restarting the hub or child processes.

For details on the ProxyHub's lifecycle, capture mechanisms, tool attribution, and routing modes, see [ProxyHub and MITM Capture](#5.1).

### ProxyHub Architecture

```mermaid
graph TD
    subgraph "aiscan Runtime"
        A[Tool/Agent HTTP Client] --> B(ProxyHub)
        B -- "Routes traffic via" --> C(proxy.State)
        C -- "Dynamically selects" --> D{Egress Proxy Chain}
        B -- "Captures traffic (if enabled)" --> E(proxy.FlowStore)
        E -- "Publishes events" --> F(core.eventbus)
        F -- "Subscribed by" --> G(proxy.TrafficHandler)
        G -- "AOP Namespace" --> H(aop.NamespaceMux)
    end

    subgraph "ProxyHub Internals"
        B -- "Uses mitmproxy.Proxy" --> I[mitmproxy.Proxy]
        I -- "Configured with" --> J(mitmproxy.Options)
        J -- "Custom Dialer" --> K(hub.dial)
        K -- "Resolves egress via" --> C
        I -- "Addon for capture" --> L(proxy.captureAddon)
        L -- "Ingests flows to" --> E
    end

    subgraph "Traffic Management"
        G -- "Handles aop/traffic messages" --> M(traffic.ProtocolMessage)
        M -- "Configures Hub/State" --> B
        M -- "Queries FlowStore" --> E
        M -- "Streams flows" --> N[AOP Client]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [tools/proxy/hub.go:31-65]()
- [tools/proxy/hub.go:71-76]()
- [tools/proxy/hub.go:173-184]()
- [tools/proxy/hub_traffic.go:14-30]()
- [tools/proxy/traffic_handler.go:33-35]()

## FlowStore and Exchange Model

The `proxy.FlowStore` is responsible for storing captured HTTP flows. It operates as a ring-buffer, retaining a configurable number of recent flows in memory. For larger request and response bodies, the FlowStore can persist them to disk, preventing unbounded memory usage.

Each captured HTTP interaction is represented by an `aop/traffic.Flow` [aop/traffic/exchange.go:13-42]() object. This is the canonical in-memory representation of an HTTP request and its optional response. The `Flow` model includes details such as the HTTP method, URL, headers, and body content. It also tracks whether the exchange was `Complete` and any `Error` that occurred. The `FlowFromHTTP` function [aop/traffic/exchange.go:13-42]() converts standard library HTTP requests and responses into this canonical format.

The `FlowStore` provides methods for querying stored flows based on various criteria (e.g., host, status code, content type) and for retrieving detailed information about individual flows, including their full request and response bodies.

For a deeper dive into the `FlowStore`'s implementation, body persistence, resource budgeting, and the `Flow` model, see [FlowStore, TrafficHandler, and Exchange Model](#5.2).

### FlowStore and Exchange Interaction

```mermaid
classDiagram
    class FlowStore {
        +Add(Flow)
        +Query(QueryOpts) []Flow
        +Get(int) Flow
        +SetBodyDir(string) error
        +flowToProto(Flow) traffic.Flow
    }

    class Flow {
        +Id string
        +Operation operationpb.Ref
        +Host string
        +ContentType string
        +Timestamp timestamppb.Timestamp
        +Request HttpRequest
        +Response HttpResponse
        +Error string
        +TLS bool
        +Complete bool
    }

    class HttpRequest {
        +Method string
        +Url string
        +Protocol string
        +Headers []Header
        +Body []byte
    }

    class HttpResponse {
        +StatusCode int32
        +ReasonPhrase string
        +Headers []Header
        +Body []byte
    }

    class Header {
        +Name string
        +Value string
    }

    FlowStore "1" -- "0..*" Flow : stores
    Flow "1" -- "1" HttpRequest : has
    Flow "1" -- "0..1" HttpResponse : has
    HttpRequest "1" -- "0..*" Header : has headers
    HttpResponse "1" -- "0..*" Header : has headers
```
Sources:
- [tools/proxy/mitm.go:169-170]()
- [tools/proxy/mitm.go:175-178]()
- [tools/proxy/hub_traffic.go:99-113]()
- [aop/traffic/exchange.go:13-42]()
- [aop/traffic/exchange.go:20-27]()
- [aop/traffic/exchange.go:32-37]()
- [aop/traffic/exchange.go:15-18]()
- [tools/proxy/hub_traffic.go:113]()

## TrafficHandler and AOP Integration

The `proxy.trafficHandler` [tools/proxy/traffic_handler.go:21-22]() is a crucial component for integrating the traffic infrastructure with the Agent Operations Protocol (AOP). It registers itself with the `aop.NamespaceMux` [tools/proxy/traffic_handler.go:39-47]() to handle messages within the `aop/traffic` namespace.

This handler allows external clients (such as the `aiscan` web UI or other agents) to:
*   **Configure** the ProxyHub's routing and capture settings (`traffic.ProtocolMessage_Configure` [tools/proxy/traffic_handler.go:54-56]()).
*   **Query** the current state of the traffic infrastructure and retrieve captured flows (`traffic.ProtocolMessage_Query` [tools/proxy/traffic_handler.go:57-59]()).
*   **Stream** captured flows in real-time, providing a live feed of network activity (`sendFlow` [tools/proxy/traffic_handler.go:84-95]()).

The `trafficHandler` translates AOP messages into actions on the `proxy.State` [tools/proxy/traffic_handler.go:55-58]() and `proxy.ProxyHub` [tools/proxy/traffic_handler.go:60-63]() components, and formats responses back into AOP messages. This enables programmatic control and observation of the `aiscan` network traffic.

For more details on the `trafficHandler`'s role, its integration with the AOP namespace, and the protobuf definitions for traffic messages, see [FlowStore, TrafficHandler, and Exchange Model](#5.2).

## MitmCommand: CLI for Traffic Inspection

The `proxy.MitmCommand` [tools/proxy/mitm.go:30-34]() provides a command-line interface (CLI) for interacting with the traffic infrastructure. It allows users to inspect, analyze, and manage captured flows directly from the `aiscan` terminal.

Key functionalities of the `mitm` command include:
*   `mitm flows`: Lists captured flows, with options for filtering by host, status, content type, and quantity (`queryFlows` [tools/proxy/mitm.go:134-141]()).
*   `mitm flow <id>`: Displays detailed information (headers and bodies) for a specific captured flow (`flowDetail` [tools/proxy/mitm.go:143-156]()).
*   `mitm analyze`: Provides a summary analysis of captured traffic (`analyze` [tools/proxy/mitm.go:158-168]()).
*   `mitm clear`: Clears the entire flow capture store (`clear` [tools/proxy/mitm.go:94-95]()).
*   `mitm <command> [args...]`: Executes another `aiscan` command and reports the flows captured during its execution (`execWithCapture` [tools/proxy/mitm.go:109-125]()).

The `MitmCommand` is initialized with a shared `FlowStore` and `ProxyHub` [tools/proxy/mitm.go:37-42](), ensuring that CLI operations reflect the traffic captured by all `aiscan` tools.

Sources:
- [tools/proxy/mitm.go:30-34]()
- [tools/proxy/mitm.go:134-141]()
- [tools/proxy/mitm.go:143-156]()
- [tools/proxy/mitm.go:158-168]()
- [tools/proxy/mitm.go:94-95]()
- [tools/proxy/mitm.go:109-125]()
- [tools/proxy/mitm.go:37-42]()

---

# Page: ProxyHub and MITM Capture

# ProxyHub and MITM Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/traffic/exchange.go](aop/traffic/exchange.go)
- [aop/traffic/exchange_test.go](aop/traffic/exchange_test.go)
- [tools/curl/cookies.go](tools/curl/cookies.go)
- [tools/proxy/capture_lifecycle_test.go](tools/proxy/capture_lifecycle_test.go)
- [tools/proxy/flow_store.go](tools/proxy/flow_store.go)
- [tools/proxy/flow_store_test.go](tools/proxy/flow_store_test.go)
- [tools/proxy/hub.go](tools/proxy/hub.go)
- [tools/proxy/hub_auth_test.go](tools/proxy/hub_auth_test.go)
- [tools/proxy/hub_test.go](tools/proxy/hub_test.go)
- [tools/proxy/hub_traffic.go](tools/proxy/hub_traffic.go)
- [tools/proxy/hub_traffic_test.go](tools/proxy/hub_traffic_test.go)
- [tools/proxy/mitm.go](tools/proxy/mitm.go)
- [tools/proxy/mitm_test.go](tools/proxy/mitm_test.go)
- [tools/proxy/traffic_handler.go](tools/proxy/traffic_handler.go)

</details>



This page details the `ProxyHub` subsystem, which acts as a central MITM proxy for all traffic generated by `aiscan` tools. It covers the lifecycle of `ProxyHub` (starting and shutting down), how it passively intercepts traffic using `captureAddon`, the mechanism for attributing traffic to specific tools via proxy username injection, different routing modes (`RELAY`/`RECORD`), capture modes, egress resolution, and the `MitmCommand` CLI verbs (`flows`, `flow`, `analyze`, `clear`).

## ProxyHub Lifecycle

The `ProxyHub` [tools/proxy/hub.go:33]() is a long-lived MITM proxy that all `aiscan` tools route their traffic through. It is initialized once during the application startup and remains active throughout the `aiscan` session.

### Initialization and Start

The `ProxyHub` is created by `NewProxyHub` [tools/proxy/hub.go:100-115]() which takes a `State` object (for egress configuration), a `FlowStore` (for storing captured traffic), a `caRootPath` (for MITM certificate generation), a `capture` boolean, and a `hooks.Registry`. The `capture` boolean determines the initial operating mode:
*   `capture=true` (MITM on): The hub intercepts and records HTTPS (MITM) and HTTP flows.
*   `capture=false` (MITM off): The hub acts as a pure relay, with no interception, recording, or CA needed. Routing still functions, but no traffic is decrypted or stored.

The `Start` method [tools/proxy/hub.go:117-147]() brings up the MITM listener on an ephemeral loopback port and exports the CA certificate. This CA certificate is crucial for external processes to trust intercepted HTTPS traffic. The `Start` method is idempotent, meaning it can be called multiple times without adverse effects, returning the result of the first successful start.

During startup, `ProxyHub` configures a `mitmproxy.Proxy` [tools/proxy/hub.go:200-201]() with several options:
*   `Addr: "127.0.0.1:0"`: Binds to an ephemeral port on the loopback interface.
*   `SslInsecure: true`: Allows insecure SSL connections.
*   `StreamLargeBodies`: Configures a threshold (64KB) [tools/proxy/hub.go:86]() for streaming large request/response bodies to disk rather than holding them in memory.
*   `CaRootPath`: Specifies the directory for MITM certificate generation.
*   `Dialer: h.dial`: Overrides the default dialer to use the `ProxyHub`'s custom dial logic, which dynamically resolves the upstream egress proxy based on the current `State`.

### Shutdown

The `Close` method of the `Resource` [tools/proxy/hub.go:309-320]() gracefully stops the `ProxyHub`. It ensures that all pending captures are finalized, the underlying `mitmproxy.Proxy` server is shut down, and all resources are released. This includes closing the `FlowStore` [tools/proxy/hub.go:316]() and waiting for any active subscribers to finish.

### ProxyHub and Code Entities

```mermaid
graph TD
    A[aiscan Application Startup] --> B{InstallInfra}
    B -- "capture=true/false, caRootPath" --> C[NewProxyHub]
    C -- "hub instance" --> D[Resource.Start()]
    D -- "mitmproxy.Proxy configured" --> E[ProxyHub Running]
    E -- "Traffic from tools" --> F[captureAddon]
    F -- "Flows to FlowStore" --> G[FlowStore]
    G -- "Flows to Subscribers" --> H[TrafficHandler]
    H -- "AOP Traffic Messages" --> I[NamespaceMux]
    I -- "Shutdown signal" --> J[Resource.Close()]
    J -- "Resources released" --> K[ProxyHub Stopped]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef codeEntity fill:#add8e6,stroke:#333,stroke-width:2px;

    class B codeEntity;
    class C codeEntity;
    class D codeEntity;
    class F codeEntity;
    class G codeEntity;
    class H codeEntity;
    class I codeEntity;
    class J codeEntity;
```
**Diagram: ProxyHub Lifecycle and Key Components**
Sources: [tools/proxy/hub.go:33](), [tools/proxy/hub.go:100-115](), [tools/proxy/hub.go:117-147](), [tools/proxy/hub.go:200-201](), [tools/proxy/hub.go:86](), [tools/proxy/hub.go:309-320](), [tools/proxy/hub.go:316]()

## CaptureAddon for Passive Traffic Interception

The `captureAddon` [tools/proxy/mitm.go:185-189]() is a `mitmproxy.BaseAddon` that passively intercepts HTTP traffic flowing through the `ProxyHub`. It's responsible for converting `mitmproxy.Flow` objects into `aiscan`'s internal `Flow` representation and storing them in the `FlowStore`.

### Data Flow through CaptureAddon

```mermaid
graph TD
    A[mitmproxy.Proxy] -- "HTTP/HTTPS Traffic" --> B[captureAddon.Requestheaders()]
    B -- "Request Headers/Body" --> C{captureState}
    C -- "Request processed" --> D[captureAddon.Responseheaders()]
    D -- "Response Headers/Body" --> C
    C -- "Complete Flow" --> E[ProxyHub.ingestFiles()]
    E -- "Flow and Body Files" --> F[FlowStore.addFiles()]
    F -- "Stored Flow" --> G[FlowStore Ring Buffer]
    G -- "Body Files" --> H[Temporary Disk Storage]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef codeEntity fill:#add8e6,stroke:#333,stroke-width:2px;

    class B codeEntity;
    class C codeEntity;
    class D codeEntity;
    class E codeEntity;
    class F codeEntity;
    class G codeEntity;
    class H codeEntity;
```
**Diagram: CaptureAddon Data Flow**
Sources: [tools/proxy/mitm.go:185-189](), [tools/proxy/mitm.go:191-195](), [tools/proxy/mitm.go:200-201](), [tools/proxy/mitm.go:300-301](), [tools/proxy/mitm.go:174-181](), [tools/proxy/mitm.go:179](), [tools/proxy/hub_traffic.go:18-29]()

The `captureAddon` implements the `Requestheaders` and `Responseheaders` methods of the `mitmproxy.Addon` interface.
*   `Requestheaders(f *mitmproxy.Flow)`: This method is called when a new request is received by the proxy. It initializes a `captureState` [tools/proxy/mitm.go:200-201]() to hold the in-progress flow data, including temporary files for large request bodies. It also extracts the `ProxyAuthUser` from the `mitmproxy.Flow` [tools/proxy/mitm.go:191-195]().
*   `Responseheaders(f *mitmproxy.Flow)`: This method is called when a response is received. It completes the `captureState` by adding response details and then calls `ProxyHub.ingestFiles` [tools/proxy/mitm.go:300-301]() to store the complete `Flow` in the `FlowStore`.

Large request and response bodies are streamed to temporary files on disk to prevent unbounded memory usage [tools/proxy/mitm.go:174-181](). The `maxBodyCaptureBytes` constant [tools/proxy/mitm.go:179]() defines the maximum size of a body that will be captured to disk.

## Tool Attribution via Proxy Username Injection

`aiscan` attributes captured traffic to the specific tool that generated it. This is achieved by injecting the tool's call ID into the proxy username field of the HTTP proxy URL.

When a tool makes an HTTP request through the `ProxyHub`, the `Egress` method [tools/proxy/hub.go:322-339]() is used to construct the proxy URL. This function embeds the `callID` (representing the tool's unique identifier for that execution) into the username part of the proxy URL (e.g., `http://tool-id@127.0.0.1:port`).

The `mitmproxy` library, specifically a patched version used by `aiscan`, extracts this username from the `Proxy-Authorization` header and makes it available in the `mitmproxy.Flow.ConnContext.ProxyAuthUser` field.

The `correlationTokenOf` function [tools/proxy/mitm.go:187-190]() in `captureAddon` reads this `ProxyAuthUser` to determine the correlation token for the captured flow. This token is then stored as part of the `Flow` metadata [tools/proxy/hub_traffic.go:26]() in the `FlowStore`, allowing for later filtering and analysis of traffic by the originating tool.

This mechanism is tested by `TestHubStampsToolID` [tools/proxy/hub_traffic_test.go:71-86]().

## Routing Modes (RELAY/RECORD) and Capture Modes

The `ProxyHub` supports different routing and capture modes, controlled by the `CaptureMode` and `RoutingMode` enums [aop/traffic/protocol.pb.go:27-33, 78-88]().

### Capture Modes

The `ProxyHub` can operate in two primary capture modes:
*   `CAPTURE_MODE_RELAY` [aop/traffic/protocol.pb.go:32](): In this mode, the `ProxyHub` acts as a pure relay. It forwards traffic without interception or recording. HTTPS traffic is not decrypted. This mode is useful when only routing is required, and no traffic analysis is needed.
*   `CAPTURE_MODE_RECORD` [aop/traffic/protocol.pb.go:33](): In this mode, the `ProxyHub` intercepts and records all HTTP and HTTPS traffic. For HTTPS, it performs MITM interception, decrypting the traffic using dynamically generated certificates. This mode is essential for detailed traffic analysis and inspection.

The `SetCapture` method [tools/proxy/hub.go:176-183]() allows toggling these capture modes at runtime without restarting the proxy listener. The `decryptHTTPS` parameter controls whether HTTPS traffic is decrypted.

### Routing Modes

The `RoutingMode` enum [aop/traffic/protocol.pb.go:78-88]() defines how the egress chain is configured:
*   `ROUTING_MODE_DIRECT`: Reverts to direct egress, bypassing any configured proxies.
*   `ROUTING_MODE_PROXY`: Configures a single upstream proxy URL.
*   `ROUTING_MODE_SUBSCRIBE`: Loads a Clash subscription URL, but does not automatically switch nodes.
*   `ROUTING_MODE_AUTO`: Loads a Clash subscription and enables adaptive load balancing among the nodes.
*   `ROUTING_MODE_SWITCH`: Switches the active node within an already loaded subscription.
*   `ROUTING_MODE_CLEAR`: Clears any active subscription and reverts to the original egress configuration.

These routing modes are applied by the `applyRouting` function [tools/proxy/traffic_handler.go:132-157]() based on `RoutingConfig` messages received via the AOP traffic namespace.

## Egress Resolution

Egress resolution refers to how the `ProxyHub` determines where to forward outgoing traffic. The `ProxyHub` is designed to be the stable front hop, meaning its local address is injected into child processes and in-process HTTP clients and remains constant. The dynamic back hop, which is the actual egress proxy chain, is managed by the `State` object [tools/proxy/hub.go:34]() and can be swapped live.

The `hub.dial` function [tools/proxy/hub.go:200-201]() is installed as the `mitmproxy.Options.Dialer`. This custom dialer reads the current egress configuration from the `State` object on every connection. This allows for live changes to the upstream proxy chain (e.g., via `proxy switch` commands) to take effect immediately for subsequent connections without requiring restarts of `aiscan` or its tools.

The `InstallInfra` function [pkg/commands/egress.go:100-144]() sets up the initial egress configuration. If an `originalProxy` (from `Deps.ScannerProxy`) is a Clash subscription URL, it's activated as the auto dialer, enabling load balancing. The `EgressResolver` [pkg/commands/egress.go:139-142]() is also configured to tag proxy URLs with the `tool-call id` for attribution.

## MitmCommand CLI Verbs

The `MitmCommand` [tools/proxy/mitm.go:30-34]() provides CLI verbs for interacting with the `ProxyHub`'s captured traffic. It is initialized with a shared `FlowStore` and `ProxyHub` [tools/proxy/mitm.go:39-43](), allowing it to query traffic captured from any tool.

The `Run` method [tools/proxy/mitm.go:67-109]() dispatches to different sub-commands based on the arguments:

*   **`mitm flows [--host X] [--status 2xx] [--type json] [--last N]`**: Lists captured flows.
    *   `queryFlows` [tools/proxy/mitm.go:129-135]() parses the filtering flags (`--host`, `--status`, `--type`, `--last`) and queries the `FlowStore` using `QueryOpts`. The results are then formatted and printed.
    *   Example: `mitm flows --host example.com --last 20`
*   **`mitm flow <id>`**: Shows the detailed headers and bodies of a single captured flow.
    *   `flowDetail` [tools/proxy/mitm.go:137-151]() retrieves a specific flow by its ID from the `FlowStore` and formats its details.
*   **`mitm analyze [--host X] [--last N]`**: Provides a summary analysis of captured traffic.
    *   `analyze` [tools/proxy/mitm.go:153-163]() queries the `FlowStore` with host and last N filters and then formats the analysis.
*   **`mitm clear`**: Clears all captured flows from the `FlowStore`.
    *   This directly calls `c.store.Clear()` [tools/proxy/mitm.go:96]().
*   **`mitm <command> [args...]`**: Executes a command and reports the flows it added.
    *   `execWithCapture` [tools/proxy/mitm.go:111-127]() wraps the execution of another command. It records the number of flows in the `FlowStore` before and after the command's execution and reports the delta, providing a summary of traffic generated by that specific command.

```mermaid
graph TD
    A[MitmCommand.Run()] --> B{Argument Dispatch}
    B -- "flows" --> C[queryFlows]
    B -- "flow <id>" --> D[flowDetail]
    B -- "analyze" --> E[analyze]
    B -- "clear" --> F[FlowStore.Clear()]
    B -- "<command> [args...]" --> G[execWithCapture]

    C -- "QueryOpts" --> H[FlowStore.Query()]
    D -- "Flow ID" --> I[FlowStore.Get()]
    E -- "QueryOpts" --> J[FlowStore.Query()]
    G -- "Before/After Count" --> K[FlowStore.Count()]
    G -- "Execute Command" --> L[CommandExecutor]

    H --> M[Formatted Flow List]
    I --> N[Formatted Flow Detail]
    J --> O[Formatted Analysis]
    K --> P[Flows Captured Report]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef codeEntity fill:#add8e6,stroke:#333,stroke-width:2px;

    class A codeEntity;
    class C codeEntity;
    class D codeEntity;
    class E codeEntity;
    class F codeEntity;
    class G codeEntity;
    class H codeEntity;
    class I codeEntity;
    class J codeEntity;
    class K codeEntity;
    class L codeEntity;
```
**Diagram: MitmCommand CLI Verbs**
Sources: [tools/proxy/mitm.go:30-34](), [tools/proxy/mitm.go:39-43](), [tools/proxy/mitm.go:67-109](), [tools/proxy/mitm.go:129-135](), [tools/proxy/mitm.go:137-151](), [tools/proxy/mitm.go:153-163](), [tools/proxy/mitm.go:96](), [tools/proxy/mitm.go:111-127]()

Sources:
- [tools/proxy/mitm.go:1-195]()
- [tools/proxy/hub_traffic.go:1-113]()
- [tools/proxy/hub_test.go:1-216]()
- [tools/proxy/mitm_test.go:1-216]()
- [aop/traffic/exchange.go:1-81]()
- [aop/traffic/exchange_test.go:1-80]()
- [tools/proxy/hub.go:1-184]()
- [tools/curl/cookies.go:1-99]()
- [tools/proxy/traffic_handler.go:1-208]()
- [tools/proxy/hub_traffic_test.go:1-146]()
- [pkg/commands/egress.go:100-144]()
- [aop/traffic/protocol.pb.go:27-33, 78-88]()

---

# Page: FlowStore, TrafficHandler, and Exchange Model

# FlowStore, TrafficHandler, and Exchange Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/traffic/exchange.go](aop/traffic/exchange.go)
- [aop/traffic/exchange_test.go](aop/traffic/exchange_test.go)
- [pkg/profile/profile.go](pkg/profile/profile.go)
- [tools/curl/cookies.go](tools/curl/cookies.go)
- [tools/proxy/capture_lifecycle_test.go](tools/proxy/capture_lifecycle_test.go)
- [tools/proxy/flow_store.go](tools/proxy/flow_store.go)
- [tools/proxy/flow_store_lifecycle_test.go](tools/proxy/flow_store_lifecycle_test.go)
- [tools/proxy/flow_store_test.go](tools/proxy/flow_store_test.go)
- [tools/proxy/hub.go](tools/proxy/hub.go)
- [tools/proxy/hub_auth_test.go](tools/proxy/hub_auth_test.go)
- [tools/proxy/hub_lifecycle_test.go](tools/proxy/hub_lifecycle_test.go)
- [tools/proxy/hub_test.go](tools/proxy/hub_test.go)
- [tools/proxy/hub_traffic.go](tools/proxy/hub_traffic.go)
- [tools/proxy/hub_traffic_test.go](tools/proxy/hub_traffic_test.go)
- [tools/proxy/mitm.go](tools/proxy/mitm.go)
- [tools/proxy/mitm_test.go](tools/proxy/mitm_test.go)
- [tools/proxy/traffic_handler.go](tools/proxy/traffic_handler.go)

</details>



This page details the core components responsible for capturing, storing, and managing HTTP traffic within the `aiscan` platform. It covers the `FlowStore` for ring-buffer storage and file-backed body persistence, resource budgeting, the canonical `Exchange` HTTP representation, `TrafficHandler` for AOP namespace integration, real-time flow subscriptions with backpressure, and the protobuf definitions for the traffic protocol.

## Exchange: Canonical HTTP Representation

The `FlowFromHTTP` function [aop/traffic/exchange.go:10-42]() converts standard library `http.Request` and `http.Response` objects into the canonical `traffic.Flow` protobuf message. This `traffic.Flow` serves as the canonical in-memory representation of a single captured HTTP exchange. It encapsulates both the `HttpRequest` [aop/traffic/exchange.go:20-26]() and an optional `HttpResponse` [aop/traffic/exchange.go:28-38](). This model is designed to be independent of the wire format.

Key characteristics of `traffic.Flow` (as populated by `FlowFromHTTP`):
*   **`Request`**: Contains the HTTP method, URL, protocol, headers, and body of the request [aop/traffic/exchange.go:20-26]().
*   **`Response`**: An optional field containing the status code, reason phrase, headers, and body of the response [aop/traffic/exchange.go:28-38](). It is `nil` if no response was received (e.g., timeout, connection refused).
*   **`Complete`**: A boolean indicating whether the exchange completed successfully [aop/traffic/exchange.go:39]().

Headers are represented as a slice of `Header` structs [aop/traffic/protocol.pb.go](), which preserves order and allows for duplicate header names, unlike standard Go `http.Header` maps. The `HeadersFromHTTP` function [aop/traffic/exchange.go:46-62]() converts `http.Header` into this deterministic sequence. Notably, `HeadersFromHTTPWithHost` [aop/traffic/exchange.go:75-81]() ensures the `Host` header, which `net/http` stores separately, is correctly included in the canonical representation [aop/traffic/exchange_test.go:37-44]().

The `flowToProto` function [tools/proxy/hub_traffic.go:99-113]() is responsible for rendering a stored `Flow` into its protobuf representation, hydrating body content from disk if necessary.

```mermaid
classDiagram
    class Flow {
        <<protobuf message>>
        +string Id
        +HttpRequest Request
        +HttpResponse Response
        +bool Complete
        +string Error
    }
    class HttpRequest {
        <<protobuf message>>
        +string Method
        +string Url
        +string Protocol
        +Header[] Headers
        +bytes Body
    }
    class HttpResponse {
        <<protobuf message>>
        +int32 StatusCode
        +string ReasonPhrase
        +Header[] Headers
        +bytes Body
    }
    class Header {
        <<protobuf message>>
        +string Name
        +string Value
    }

    Flow "1" *-- "1" HttpRequest : contains
    Flow "1" *-- "0..1" HttpResponse : contains
    HttpRequest "1" *-- "*" Header : has
    HttpResponse "1" *-- "*" Header : has

    class "http.Request" as HTTPRequestLib
    class "http.Response" as HTTPResponseLib
    class "FlowFromHTTP(req, resp, reqBody, respBody)" as FlowFromHTTPFunc

    HTTPRequestLib --> FlowFromHTTPFunc
    HTTPResponseLib --> FlowFromHTTPFunc
    FlowFromHTTPFunc --> Flow : converts to
```
**Exchange Model**
Sources: [aop/traffic/exchange.go:10-42](), [aop/traffic/exchange.go:20-26](), [aop/traffic/exchange.go:28-38](), [aop/traffic/exchange.go:39](), [aop/traffic/protocol.pb.go](), [aop/traffic/exchange.go:46-62](), [aop/traffic/exchange.go:75-81](), [aop/traffic/exchange_test.go:37-44](), [tools/proxy/hub_traffic.go:99-113]()

## FlowStore: Ring-Buffer and Body Persistence

The `FlowStore` [tools/proxy/flow_store.go:30-34]() is responsible for storing captured HTTP `Flow` objects. It acts as a ring-buffer for flow metadata and manages the persistence of large request/response bodies to disk.

### Ring-Buffer Storage
The `FlowStore` maintains a fixed-size ring-buffer of `Flow` metadata. When the buffer is full, adding a new flow evicts the oldest one [tools/proxy/flow_store.go:128-130](). This ensures that the store does not consume unbounded memory. The `NewFlowStore(capacity int)` function [tools/proxy/mitm.go:41]() initializes a `FlowStore` with a specified capacity.

### File-Backed Body Persistence
To handle potentially large request and response bodies without exhausting memory, `FlowStore` persists bodies to temporary files on disk.
*   **`maxBodyCaptureBytes`**: Defines the maximum size of a body that will be captured to disk. Bodies exceeding this limit are truncated [tools/proxy/mitm.go:178]().
*   **`maxBodySnip`**: A smaller limit for the "preview" of the body that is kept in memory within the `Flow` metadata itself. This allows for quick inspection without hydrating the full body from disk [tools/proxy/mitm.go:174]().
*   **`SetBodyDir(dir string)`**: Configures the directory where body files are stored. If not set, bodies are not persisted to disk [tools/proxy/flow_store.go:100-106]().
*   **`addFiles(flow Flow, files [2]*os.File)`**: This internal method is called by the `ProxyHub` to associate temporary body files with a `Flow` [tools/proxy/hub_traffic.go:28](). It moves the temporary files to the `FlowStore`'s designated body directory and updates internal tracking.
*   **`hydrate(flow *Flow)`**: When a `Flow` is retrieved from the store (e.g., for detailed inspection or streaming), this method reads the full body content from the associated disk files into the `Flow` object [tools/proxy/flow_store.go:200-214]().

### Resource Budgeting
The `FlowStore` implements resource budgeting to prevent excessive disk usage for body files.
*   **`NewFlowStoreWithLimits(capacity int, maxBodyBytes int64)`**: Allows initializing the store with both a flow capacity and a maximum total size for all stored body files [tools/proxy/flow_store.go:89-96]().
*   **`bodyBytes`**: Tracks the total size of all body files currently managed by the store [tools/proxy/flow_store.go:119]().
*   **Eviction**: When the `maxBodyBytes` limit is exceeded, the `FlowStore` automatically evicts the oldest body files to stay within budget. This process also removes the corresponding files from disk [tools/proxy/mitm_test.go:166-208]().
*   **Startup Pruning**: On startup, the `FlowStore` prunes any body files in its directory that are not referenced by its current metadata index, cleaning up orphaned files from previous runs [tools/proxy/mitm_test.go:210-216]().

```mermaid
graph TD
    subgraph "ProxyHub"
        A[captureAddon] --> B{Ingest Flow}
    end

    subgraph "FlowStore"
        B -- "Flow + Temp Files" --> C{addFiles(Flow, [2]*os.File)}
        C --> D{Add Flow Metadata to Ring Buffer}
        D --> E{Persist Large Bodies to Disk}
        E -- "Body File Paths" --> F[Body File Index]
        F -- "Total Size" --> G{Resource Budgeting (bodyBytes)}
        G -- "Evict Oldest" --> D
        G -- "Delete Files" --> H[Disk Storage]
        I[Query Flow] --> J{Retrieve Flow Metadata}
        J -- "If Body Needed" --> K{hydrate(Flow) from Disk}
        K --> L[Return Full Flow]
    end

    subgraph "Disk"
        H
    end

    subgraph "AOP Traffic Handler"
        M[Subscribe to Flows] --> N{Receive Flow Metadata}
        N -- "If Body Needed" --> K
    end

    L -- "Flow with Hydrated Body" --> M
```
**FlowStore Data Flow and Body Persistence**
Sources: [tools/proxy/mitm.go:174-183](), [tools/proxy/flow_store.go:89-106](), [tools/proxy/hub_traffic.go:28](), [tools/proxy/flow_store.go:200-214](), [tools/proxy/mitm_test.go:166-208](), [tools/proxy/mitm_test.go:210-216](), [tools/proxy/flow_store.go:30-34](), [tools/proxy/mitm.go:41](), [tools/proxy/flow_store.go:128-130]()

## TrafficHandler: AOP Namespace Integration

The `trafficHandler` [tools/proxy/traffic_handler.go:25-29]() integrates the proxy and traffic capture infrastructure with the Agent Operations Protocol (AOP) namespace. It allows agents and other components to interact with the traffic system via protobuf messages.

### Registration and Message Handling
The `TrafficNamespace` function [tools/proxy/traffic_handler.go:27-39]() registers the `traffic` namespace on an `aop.NamespaceMux`. It defines a handler function that processes `traffic.ProtocolMessage` envelopes.

The `handle` method [tools/proxy/traffic_handler.go:41-50]() dispatches incoming `ProtocolMessage` types to specific handlers:
*   **`handleConfigure`**: Processes `traffic.ProtocolMessage_Configure` messages [tools/proxy/traffic_handler.go:52-66](). This allows remote clients to dynamically configure the proxy's routing and capture settings.
    *   **Routing**: Calls `applyRouting` [tools/proxy/traffic_handler.go:130-157]() to update the `ProxyHub`'s egress configuration (e.g., direct, proxy URL, or subscription).
    *   **Capture**: Toggles recording and HTTPS decryption on the `ProxyHub` via `SetCapture` [tools/proxy/hub.go:180-183]() and applies capture filters via `SetCaptureFilter` [tools/proxy/hub.go:185-192]().
*   **`handleQuery`**: Processes `traffic.ProtocolMessage_Query` messages [tools/proxy/traffic_handler.go:68-81](). This allows clients to request a snapshot of the current proxy state or query historical flows from the `FlowStore`.

### Real-time Flow Subscriptions with Backpressure
The `TrafficHandler` supports real-time streaming of captured flows to subscribers.
*   **`sendFlow`**: Formats a captured `Flow` into an AOP `Envelope` and sends it to the subscriber [tools/proxy/traffic_handler.go:84-95]().
*   The `ProxyHub` itself manages the event bus for flow events. The `ingestFiles` method [tools/proxy/hub_traffic.go:17-47]() emits `toolhooks.FlowCompletedControl` and `toolhooks.FlowCompletedObserved` events, which can be subscribed to by the `TrafficHandler` or other components. The `FlowCompletedControl` hook allows for cancellation of the operation that generated the flow [tools/proxy/hub_traffic.go:38-43]().

```mermaid
graph TD
    A[AOP NamespaceMux] --> B{TrafficNamespace(hub)}
    B --> C[trafficHandler]

    subgraph "AOP Client"
        D[Send ProtocolMessage_Configure] --> C
        E[Send ProtocolMessage_Query] --> C
    end

    subgraph "trafficHandler"
        C --> F{handleConfigure}
        C --> G{handleQuery}
        F -- "Update Routing" --> H[ProxyHub.State]
        F -- "Toggle Capture/Decrypt" --> I[ProxyHub.SetCapture()]
        F -- "Set Filter" --> J[ProxyHub.SetCaptureFilter()]
        G -- "Query State" --> H
        G -- "Query Flows" --> L[FlowStore.Query()]
        L -- "Flow" --> N[sendFlow()]
        N -- "AOP Envelope (FlowRecord)" --> O[AOP Client]
        F -- "Reply State" --> P[replyState()]
        G -- "Reply State" --> P
        P -- "AOP Envelope (State)" --> O
    end

    subgraph "ProxyHub"
        H
        I
        J
        Q[ingestFiles]
    end

    subgraph "FlowStore"
        L
    end

    Q -- "Emit toolhooks.FlowCompletedObserved" --> R[Event Bus]
    R -- "Flow Event" --> N
```
**TrafficHandler AOP Integration**
Sources: [tools/proxy/traffic_handler.go:25-29](), [tools/proxy/traffic_handler.go:27-39](), [tools/proxy/traffic_handler.go:41-50](), [tools/proxy/traffic_handler.go:52-66](), [tools/proxy/traffic_handler.go:130-157](), [tools/proxy/hub.go:180-183](), [tools/proxy/hub.go:185-192](), [tools/proxy/traffic_handler.go:68-81](), [tools/proxy/traffic_handler.go:84-95](), [tools/proxy/hub_traffic.go:17-47](), [tools/proxy/hub_traffic.go:38-43]()

## Traffic Protocol Protobuf Definitions

The communication within the `traffic` namespace of AOP is defined using Protocol Buffers. These definitions ensure a structured and efficient wire format for exchanging traffic-related messages. The primary message is `traffic.ProtocolMessage` [aop/traffic/protocol.pb.go](), which acts as a wrapper for various specific traffic messages.

Key protobuf messages include:

*   **`traffic.Flow`**: Represents a single captured HTTP flow on the wire. It includes the `HttpRequest` and `HttpResponse` details, along with attribution metadata like `Id`, `Operation` (which contains `CallId`), `Host`, `ContentType`, `Error`, and `Complete` [aop/traffic/protocol.pb.go]().
    *   **`traffic.HttpRequest`**: Details of the HTTP request, including method, URL, protocol, headers, and body [aop/traffic/protocol.pb.go]().
    *   **`traffic.HttpResponse`**: Details of the HTTP response, including status code, reason phrase, headers, and body [aop/traffic/protocol.pb.go]().
    *   **`traffic.Header`**: A key-value pair for HTTP headers, preserving order and allowing duplicates [aop/traffic/protocol.pb.go]().
*   **`traffic.Configure`**: Used by clients to send configuration updates to the `TrafficHandler`. It can specify routing settings (`RoutingConfig`) and capture settings (`CaptureConfig`) [aop/traffic/protocol.pb.go]().
    *   **`traffic.RoutingConfig`**: Defines how traffic should be routed (e.g., direct, through a proxy URL, or via a subscription) [aop/traffic/protocol.pb.go]().
    *   **`traffic.CaptureConfig`**: Controls whether traffic is recorded, if HTTPS should be decrypted, and if flows should be streamed back to the client [aop/traffic/protocol.pb.go]().
    *   **`traffic.FlowFilter`**: Allows specifying criteria (host, status, content type) for filtering captured flows [aop/traffic/protocol.pb.go]().
*   **`traffic.Query`**: Sent by clients to request information from the `TrafficHandler`, such as the current proxy state or historical flows matching a filter [aop/traffic/protocol.pb.go]().
*   **`traffic.State`**: Sent by the `TrafficHandler` in response to queries or configuration changes, providing a snapshot of the current routing and capture status [aop/traffic/protocol.pb.go]().
    *   **`traffic.RoutingState`**: Current routing configuration, including the active node, egress URL, and auto-mode status [aop/traffic/protocol.pb.go]().
    *   **`traffic.CaptureState`**: Current capture mode and whether capturing is active [aop/traffic/protocol.pb.go]().
*   **`traffic.FlowRecord`**: A message used to encapsulate a `traffic.Flow` along with its `operationpb.Ref` for attribution when sent as part of a stream or query response [aop/traffic/protocol.pb.go]().

The `flowToProto` function [tools/proxy/hub_traffic.go:99-113]() converts an internal `Flow` object into the `traffic.Flow` protobuf message for transmission. This involves hydrating bodies from disk if necessary and stamping attribution metadata like `Operation`.

```mermaid
classDiagram
    class ProtocolMessage {
        <<protobuf message>>
        +oneof Message
        +Configure Configure
        +Query Query
        +FlowRecord FlowRecord
        +State State
    }

    class Configure {
        <<protobuf message>>
        +RoutingConfig Routing
        +CaptureConfig Capture
    }

    class Query {
        <<protobuf message>>
        +bool Flows
        +bool State
        +FlowFilter Filter
    }

    class FlowRecord {
        <<protobuf message>>
        +operation.Ref Operation
        +Flow Flow
    }

    class Flow {
        <<protobuf message>>
        +string Id
        +operation.Ref Operation
        +string Host
        +string ContentType
        +HttpRequest Request
        +HttpResponse Response
        +bool Complete
        +string Error
    }

    class State {
        <<protobuf message>>
        +RoutingState Routing
        +CaptureState Capture
        +string Error
    }

    class HttpRequest {
        <<protobuf message>>
        +string Method
        +string Url
        +string Protocol
        +Header[] Headers
        +bytes Body
    }

    class HttpResponse {
        <<protobuf message>>
        +int32 StatusCode
        +string ReasonPhrase
        +Header[] Headers
        +bytes Body
    }

    class Header {
        <<protobuf message>>
        +string Name
        +string Value
    }

    class RoutingConfig {
        <<protobuf message>>
        +RoutingMode Mode
        +string Url
        +string Selector
        +string Strategy
        +string Type
        +string Name
        +string Country
    }

    class CaptureConfig {
        <<protobuf message>>
        +CaptureMode Mode
        +bool DecryptHttps
        +FlowFilter Filter
    }

    class FlowFilter {
        <<protobuf message>>
        +string Host
        +string Status
        +string Type
    }

    class RoutingState {
        <<protobuf message>>
        +string ActiveNode
        +string EgressUrl
        +bool Auto
    }

    class CaptureState {
        <<protobuf message>>
        +CaptureMode Mode
        +bool Capturing
    }

    ProtocolMessage o-- Configure
    ProtocolMessage o-- Query
    ProtocolMessage o-- FlowRecord
    ProtocolMessage o-- State

    Configure o-- RoutingConfig
    Configure o-- CaptureConfig
    Query o-- FlowFilter
    FlowRecord o-- operation.Ref
    FlowRecord o-- Flow
    Flow o-- operation.Ref
    Flow o-- HttpRequest
    Flow o-- HttpResponse
    HttpRequest o-- Header
    HttpResponse o-- Header
    CaptureConfig o-- FlowFilter
    State o-- RoutingState
    State o-- CaptureState

    enum RoutingMode {
        ROUTING_MODE_UNSPECIFIED
        ROUTING_MODE_DIRECT
        ROUTING_MODE_PROXY
        ROUTING_MODE_SUBSCRIBE
        ROUTING_MODE_AUTO
        ROUTING_MODE_SWITCH
        ROUTING_MODE_CLEAR
    }

    enum CaptureMode {
        CAPTURE_MODE_UNSPECIFIED
        CAPTURE_MODE_RELAY
        CAPTURE_MODE_RECORD
    }
```
**Traffic Protocol Protobuf Definitions**
Sources: [aop/traffic/protocol.pb.go](), [tools/proxy/hub_traffic.go:99-113]()

---

# Page: Web UI and Frontend

# 6. Web UI and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/web/handler.go](pkg/web/handler.go)
- [pkg/web/service.go](pkg/web/service.go)
- [web/frontend/e2e/goal-rounds.spec.ts](web/frontend/e2e/goal-rounds.spec.ts)
- [web/frontend/src/App.tsx](web/frontend/src/App.tsx)
- [web/frontend/src/api.ts](web/frontend/src/api.ts)
- [web/frontend/src/components/ChatPanel.tsx](web/frontend/src/components/ChatPanel.tsx)
- [web/frontend/src/hooks/useChatSession.ts](web/frontend/src/hooks/useChatSession.ts)
- [web/frontend/src/i18n/locales/en/chat.ts](web/frontend/src/i18n/locales/en/chat.ts)
- [web/frontend/src/i18n/locales/zh/chat.ts](web/frontend/src/i18n/locales/zh/chat.ts)

</details>



The AIScan platform includes a comprehensive web-based user interface, providing an interactive environment for managing scans, agents, and configurations. This page offers a high-level overview of the web interface architecture, which is built using React and TypeScript, leveraging a Vite build pipeline. The frontend integrates with a Go backend web service layer and utilizes several `@cyber/*` submodule packages for shared UI components and protocol definitions.

The web UI serves as the primary interactive console for the AIScan application, allowing users to initiate and monitor security scans, interact with autonomous agents, and review findings. It provides a rich, dynamic experience, abstracting the underlying command-line and protocol interactions into an intuitive graphical interface.

## Web UI Architecture Overview

The web UI is structured around a React/TypeScript frontend application, built and optimized using Vite. It communicates with the Go backend through a well-defined API layer, primarily using ConnectRPC for service calls and WebSockets for real-time event streaming.

The frontend codebase is located in the `web/frontend/` directory [web/frontend/src/api.ts:1-537](). Key architectural components include:
- **React/TypeScript Frontend**: The core application logic and UI components are written in TypeScript using the React framework.
- **Vite Build Pipeline**: Vite is used for fast development and optimized production builds, including features like hot module replacement and efficient asset bundling.
- **`@cyber/*` Submodule Packages**: The frontend consumes several shared UI and protocol packages from the `cyber-ui` submodule. These packages provide standardized components, styling, and protocol definitions, ensuring consistency across different Cyber projects.
- **Backend Web Service Layer**: A Go-based HTTP server handles API requests, authentication, and WebSocket connections, acting as the bridge between the frontend and the core AIScan services.

The following diagram illustrates the high-level architecture of the Web UI and its interaction with the backend:

```mermaid
graph TD
    subgraph "Web UI (Frontend)"
        A[React/TypeScript Application] --> B(Vite Build Pipeline)
        B --> C(Browser)
        C --> D(ConnectRPC Client)
        C --> E(WebSocket Client)
        D --> F(api.ts Facade)
        E --> F
        F --> G(Cyber UI Packages)
    end

    subgraph "AIScan Backend (Go)"
        H[HTTP Server]
        I(ConnectRPC Services)
        J(WebSocket Handlers)
        K(Auth Middleware)
        L(Core AIScan Services)
    end

    F -- "HTTP/ConnectRPC" --> H
    F -- "WebSocket" --> H
    H -- "Routes" --> I
    H -- "Routes" --> J
    H -- "Middleware" --> K
    I -- "Calls" --> L
    J -- "Streams" --> L
    K -- "Authenticates" --> I
    K -- "Authenticates" --> J
```
Sources:
- [web/frontend/src/api.ts:1-537]()
- [pkg/web/handler.go:1-52]()
- [pkg/web/service.go:1-34]()

## 6.1. Web Service Layer and API Transport

The backend web service layer, implemented in Go, is responsible for exposing AIScan's functionalities to the frontend. It defines `Service` [pkg/web/service.go:28-34]() and `Auth` [pkg/web/service.go:17-23]() interfaces to abstract the core business logic and authentication mechanisms. The `NewHandler` function [pkg/web/handler.go:18-54]() sets up the HTTP multiplexer, handling routing, CORS, and integrating various service handlers.

Communication between the frontend and backend primarily uses ConnectRPC for structured API calls and WebSockets for real-time event streaming. The `api.ts` file [web/frontend/src/api.ts:1-537]() in the frontend acts as a facade, providing a convenient interface to interact with the backend services. It uses `@connectrpc/connect` and `@connectrpc/connect-web` to create RPC clients for services like `SessionService`, `ScanService`, `ConfigService`, `AgentService`, `SystemService`, and `ArtifactService` [web/frontend/src/api.ts:73-78]().

The `Handler` struct [pkg/web/handler.go:10-10]() in the backend manages HTTP requests, including setting CORS headers [pkg/web/handler.go:57-60]() and routing requests to the appropriate handlers. WebSocket paths for application and node communication are defined as `ApplicationWebSocketPath` and `NodeWebSocketPath` [pkg/web/service.go:11-14]().

For details, see [Web Service Layer and API Transport](#6.1).

## 6.2. Agent Pool and Remote Session Management

The `AgentPool` component (backend) is crucial for managing connections to remote agent nodes and orchestrating tasks. It handles task dispatch, convergence of results, and PTY subscriptions for interactive agent sessions. The `NamespaceMux` is used for routing agent envelopes, ensuring that messages are directed to the correct handlers. The system also tracks `nodeState` and manages the lifecycle of agent sessions (open, close, cancel), with session data often backed by an SQLite store.

For details, see [Agent Pool and Remote Session Management](#6.2).

## 6.3. Frontend Components and Chat UI

The frontend is composed of various React components that provide a rich user experience. A central part of the UI is the `ChatPanel` [web/frontend/src/components/ChatPanel.tsx:1-191](), which displays the interaction history with agents. This panel utilizes `reduceAOPToTimeline` [web/frontend/src/components/ChatPanel.tsx:34]() from the `@cyber/viewer` package to process AOP events and render them as a coherent timeline, including clock skew harmonization and sub-agent run encapsulation. The `ChatPanel` also handles the display of system messages, evaluator details (`EvalDetailSchema`), compaction details (`CompactDetailSchema`), and token budget warnings (`BudgetWarningSchema`) by translating AOP events into extension timeline items [web/frontend/src/components/ChatPanel.tsx:117-169]().

Other significant UI components, as seen in `App.tsx` [web/frontend/src/App.tsx:1-544](), include:
- `AgentPanel`: For managing and monitoring agents [web/frontend/src/App.tsx:7]().
- `SessionList`: Displays active and historical agent sessions [web/frontend/src/App.tsx:4]().
- `AgentTerminal`: Provides an interactive terminal experience for agents.
- `AssetPanel`, `FindingsPanel`, `ConfigPanel`: For viewing and managing assets, scan findings, and system configurations, respectively [web/frontend/src/App.tsx:6-9]().
- `IOAConsole`: For interacting with the Internet of Agents (IOA) framework [web/frontend/src/App.tsx:14]().
- Scan result views: Dedicated interfaces for visualizing and analyzing scan outcomes.
- `i18n` localization: The UI supports internationalization for a global user base, with locales such as English [web/frontend/src/i18n/locales/en/chat.ts:1-147]() and Chinese [web/frontend/src/i18n/locales/zh/chat.ts:1-143]().

The frontend extensively integrates with `@cyber/*` packages, such as `@cyber/aop` for protocol definitions [web/frontend/src/api.ts:17](), `@cyber/ui` for common UI elements, and `@cyber/viewer` for chat and timeline rendering [web/frontend/src/components/ChatPanel.tsx:33-49](). The `useChatSession` hook [web/frontend/src/hooks/useChatSession.ts:1-839]() manages the state and logic for chat sessions, including message handling, session lifecycle, and agent interactions.

For details, see [Frontend Components and Chat UI](#6.3).

---

# Page: Web Service Layer and API Transport

# Web Service Layer and API Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gen/main.go](cmd/gen/main.go)
- [pkg/rpc/scan.connect.go](pkg/rpc/scan.connect.go)
- [pkg/rpc/scan.pb.go](pkg/rpc/scan.pb.go)
- [pkg/web/api/config.go](pkg/web/api/config.go)
- [pkg/web/api/config_health_test.go](pkg/web/api/config_health_test.go)
- [pkg/web/api/session_test.go](pkg/web/api/session_test.go)
- [pkg/web/connect.go](pkg/web/connect.go)
- [pkg/web/handler.go](pkg/web/handler.go)
- [pkg/web/scan/scan.pb.go](pkg/web/scan/scan.pb.go)
- [pkg/web/service.go](pkg/web/service.go)
- [pkg/web/service/application_dispatch.go](pkg/web/service/application_dispatch.go)
- [pkg/web/service/application_dispatch_test.go](pkg/web/service/application_dispatch_test.go)
- [pkg/web/service/auth.go](pkg/web/service/auth.go)
- [pkg/web/service/auth_test.go](pkg/web/service/auth_test.go)
- [pkg/web/service/broker.go](pkg/web/service/broker.go)
- [pkg/web/service/config.go](pkg/web/service/config.go)
- [pkg/web/service/config_lifecycle_test.go](pkg/web/service/config_lifecycle_test.go)
- [pkg/web/service/node_config.go](pkg/web/service/node_config.go)
- [pkg/web/service/node_config_test.go](pkg/web/service/node_config_test.go)
- [pkg/web/service/service.go](pkg/web/service/service.go)
- [web/frontend/src/api.ts](web/frontend/src/api.ts)
- [web/frontend/src/components/LLMHealth.tsx](web/frontend/src/components/LLMHealth.tsx)
- [web/frontend/src/hooks/useChatSession.ts](web/frontend/src/hooks/useChatSession.ts)

</details>



This page details the web service layer of the Cyber platform, focusing on the Go backend's HTTP handling, API interfaces, and the communication mechanisms with the frontend. It covers the `pkg/web` package, including the `Service` and `Auth` interfaces, the `NewHandler` HTTP multiplexer, CORS configuration, ConnectRPC service bindings, WebSocket endpoints for real-time communication, and the TypeScript RPC facade in `web/frontend/src/api.ts`.

## Go Backend Service and Auth Interfaces

The `pkg/web` package defines the core interfaces for the web service layer. The `Service` interface [pkg/web/service.go:28-34]() abstracts the backend's capabilities, providing access to the API, authentication, and WebSocket handlers. The `Auth` interface [pkg/web/service.go:18-23]() encapsulates the authentication mechanism, including enabling/disabling authentication, authenticating requests, applying middleware, and registering authentication routes.

```go
// Auth is the authentication mechanism required by Web transports. The
// concrete policy and credential state are owned by the service package.
type Auth interface {
	Enabled() bool
	Authenticate(*http.Request) bool
	Middleware(http.Handler) http.Handler
	RegisterRoutes(*http.ServeMux)
}

// Service is the single transport-facing abstraction for Cyber Web. The root
// package owns only this contract and transport mechanisms; business runtime,
// persistence, agents and authentication live in pkg/web/service.
type Service interface {
	API() *managementapi.API
	Auth() Auth
	ServeApplication(context.Context, aop.EnvelopeStream) error
	ApplicationWebSocketHandler() http.Handler
	NodeWebSocketHandler() http.Handler
}
```

The `pkg/web/api` package provides the protocol-neutral Web management API, consuming and returning generated protobuf messages. The `API` struct [pkg/web/service/service.go:94-100]() aggregates various service components like `Sessions`, `Config`, `Scans`, `Artifacts`, and `Status`.

Sources:
- [pkg/web/service.go:18-23]()
- [pkg/web/service.go:28-34]()
- [pkg/web/service/service.go:94-100]()

## NewHandler HTTP Multiplexer and CORS Handling

The `NewHandler` function [pkg/web/handler.go:18-54]() in `pkg/web` is responsible for setting up the main HTTP multiplexer (`http.ServeMux`) for the web server. It registers various routes, including authentication routes, ConnectRPC services, WebSocket endpoints, and a health check endpoint.

```go
func NewHandler(auth Auth, static http.Handler, routes ...Route) (handler *Handler, err error) {
	if auth == nil {
		return nil, fmt.Errorf("HTTP authentication policy is required")
	}
	pattern := "authentication routes"
	defer func() {
		if value := recover(); value != nil {
			handler = nil
			err = fmt.Errorf("register HTTP route %s: %v", pattern, value)
		}
	}()
	mux := http.NewServeMux()
	auth.RegisterRoutes(mux)
	selected := []Route{
		{Pattern: "GET /health", Handler: http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
			writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
		})},
		{Pattern: "/api/", Handler: http.NotFoundHandler()},
	}
	if static != nil {
		selected = append(selected, Route{Pattern: "/", Handler: static})
	}
	selected = append(selected, routes...)
	patterns := map[string]bool{}
	for _, route := range selected {
		pattern = route.Pattern
		if strings.TrimSpace(pattern) == "" || route.Handler == nil {
			return nil, fmt.Errorf("HTTP route requires pattern and handler")
		}
		if patterns[pattern] {
			return nil, fmt.Errorf("duplicate HTTP route %q", pattern)
		}
		mux.Handle(pattern, route.Handler)
		patterns[pattern] = true
	}
	return &Handler{handler: auth.Middleware(mux)}, nil
}
```

The `Handler.ServeHTTP` method [pkg/web/handler.go:56-66]() implements Cross-Origin Resource Sharing (CORS) by setting appropriate `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers`, and `Access-Control-Expose-Headers` headers. It also handles `OPTIONS` preflight requests by immediately returning a `200 OK` status.

### HTTP Request Flow
```mermaid
graph TD
    A[Client Request] --> B{HTTP Method?}
    B -- OPTIONS --> C[Set CORS Headers]
    C --> D[200 OK]
    B -- Other --> E[Set CORS Headers]
    E --> F[Auth Middleware]
    F --> G[ServeMux]
    G -- /api/aop/application/ws --> H[Application WebSocket Handler]
    G -- /api/aop/node/ws --> I[Node WebSocket Handler]
    G -- /connect/* --> J[ConnectRPC Service Handlers]
    G -- /health --> K[Health Check Handler]
    G -- / --> M[Static File Server]
    G -- Other /api/ --> N[404 Not Found]
```
Sources:
- [pkg/web/handler.go:18-54]()
- [pkg/web/handler.go:56-66]()

## ConnectRPC Service Bindings

The Cyber backend exposes several services via ConnectRPC, which are registered with the HTTP multiplexer. These services are defined using protobuf and provide a structured way for the frontend to interact with the backend's business logic. The `cmd/gen/main.go` file defines the protobuf files used to generate the RPC services [cmd/gen/main.go:49-57]().

The primary ConnectRPC services include:
*   **SessionService**: Manages chat sessions, including listing, retrieving, deleting, and resetting sessions.
*   **ScanService**: Handles security scans, such as submitting, canceling, listing, and retrieving scan reports.
*   **ConfigService**: Manages application configuration, allowing retrieval, updates, and LLM profile activation.
*   **AgentService**: Provides information about connected agents.
*   **SystemService**: Offers system-wide status information.
*   **ArtifactService**: Manages artifacts.

### ConnectRPC Service Diagram
```mermaid
graph TD
    subgraph Frontend
        FE[web/frontend/src/api.ts]
    end

    subgraph Backend (Go)
        direction LR
        SvcS[pkg/rpc/chat.connect.go]
        SvcSc[pkg/rpc/scan.connect.go]
        SvcC[pkg/rpc/config.connect.go]
        SvcA[pkg/rpc/agent.connect.go]
        SvcSy[pkg/rpc/system.connect.go]
        SvcAr[pkg/rpc/artifact.connect.go]
        SvcImpl[pkg/web/service/service.go]
        Handler[pkg/web/handler.go]
        Connect[pkg/web/connect.go]
    end

    FE -- createClient(SessionService) --> SvcS
    FE -- createClient(ScanService) --> SvcSc
    FE -- createClient(ConfigService) --> SvcC
    FE -- createClient(AgentService) --> SvcA
    FE -- createClient(SystemService) --> SvcSy
    FE -- createClient(ArtifactService) --> SvcAr

    SvcS -- "Implements SessionService" --> SvcImpl
    SvcSc -- "Implements ScanService" --> SvcImpl
    SvcC -- "Implements ConfigService" --> SvcImpl
    SvcA -- "Implements AgentService" --> SvcImpl
    SvcSy -- "Implements SystemService" --> SvcImpl
    SvcAr -- "Implements ArtifactService" --> SvcImpl

    Connect -- "Registers services with mux" --> Handler
    SvcImpl -- "Provides API implementation" --> Connect
```
Sources:
- [cmd/gen/main.go:49-57]()
- [pkg/web/service/service.go:94-100]()
- [pkg/web/connect.go]()

## WebSocket Endpoints

Cyber utilizes WebSockets for real-time, bidirectional communication, primarily for agent operations protocol (AOP) messages. Two main WebSocket endpoints are exposed:

*   `/api/aop/application/ws`: This endpoint is for client applications (like the web UI) to interact with the Cyber application. It handles session lifecycle, turn management, and real-time event streaming [pkg/web/service.go:12](). The `ServeApplication` function [pkg/web/service.go:32]() in `pkg/web` serves this connection, dispatching AOP envelopes to the appropriate backend handlers. The `serveApplication` method [pkg/web/service/application_dispatch.go:23-24]() handles the incoming AOP messages and dispatches them to the relevant session management functions.
*   `/api/aop/node/ws`: This endpoint is for remote agent nodes to connect to the Cyber server. It facilitates communication between the server and connected agents, allowing agents to send status updates, receive commands, and stream events [pkg/web/service.go:13](). The `AgentPool` in `pkg/web/service` manages these connections and dispatches agent-specific AOP envelopes.

Both endpoints use binary protobuf for message serialization, with each WebSocket message containing a serialized `aop.Envelope`. The `aop.Envelope` structure includes fields like `id`, `reply_to`, `delivery_cursor`, and a `google.protobuf.Any` payload to carry various AOP protocol messages.

### WebSocket Communication Flow
```mermaid
graph TD
    subgraph Frontend
        F[web/frontend/src/api.ts]
    end

    subgraph Backend (Go)
        H[pkg/web/handler.go]
        S[pkg/web/service.go]
        AD[pkg/web/service/application_dispatch.go]
        AP[pkg/web/service/broker.go]
        AOP[aop/envelope.proto]
    end

    F -- "Connects to /api/aop/application/ws" --> H
    H -- ApplicationWebSocketHandler() --> S
    S -- ServeApplication(context.Context, aop.EnvelopeStream) --> AD
    AD -- "Dispatches AOP Envelopes" --> AP

    RemoteAgent[Remote Agent Node] -- "Connects to /api/aop/node/ws" --> H
    H -- NodeWebSocketHandler() --> S
    S -- NodeWebSocketHandler() --> AP

    AD -- "Sends/Receives aop.Envelope" --> AOP
    AP -- "Sends/Receives aop.Envelope" --> AOP
```
Sources:
- [pkg/web/service.go:12]()
- [pkg/web/service.go:13]()
- [pkg/web/service.go:32]()
- [pkg/web/service/application_dispatch.go:23-24]()

## Frontend `api.ts` RPC Facade

The `web/frontend/src/api.ts` file serves as the primary facade for the frontend to interact with the backend API. It uses `@connectrpc/connect` and `@connectrpc/connect-web` to create ConnectRPC clients for each backend service [web/frontend/src/api.ts:73-78]().

```typescript
const cyberRPC = {
  sessions: createClient(SessionService, connectTransport),
  scans: createClient(ScanService, connectTransport),
  config: createClient(ConfigService, connectTransport),
  agents: createClient(AgentService, connectTransport),
  system: createClient(SystemService, connectTransport),
  artifacts: createClient(ArtifactService, connectTransport),
}
```

This `cyberRPC` object provides typed access to the backend services, allowing the frontend to make RPC calls like `cyberRPC.system.getStatus({})` [web/frontend/src/api.ts:176]() or `cyberRPC.agents.listAgents({})` [web/frontend/src/api.ts:186]().

The `api.ts` file also defines types that are re-exported from the generated protobuf definitions, ensuring a single source of truth for API types across the frontend [web/frontend/src/api.ts:53-57](). It includes utility functions for authentication (`getAuthSession`, `login`, `logout`, `getAgentConnectToken`) [web/frontend/src/api.ts:94-127]() and error handling (`APIError`, `errorMessage`, `connectFailure`).

For WebSocket communication, an `AOPClient` is initialized and registered with various protocol message schemas (Command, Scan, Reload) [web/frontend/src/api.ts:80-82](). This client handles the AOP envelope serialization and deserialization for real-time interactions.

Sources:
- [web/frontend/src/api.ts:73-78]()
- [web/frontend/src/api.ts:176]()
- [web/frontend/src/api.ts:186]()
- [web/frontend/src/api.ts:53-57]()
- [web/frontend/src/api.ts:94-127]()
- [web/frontend/src/api.ts:80-82]()

---

# Page: Agent Pool and Remote Session Management

# 6.2. Agent Pool and Remote Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [cmd/aiscan/config.go](cmd/aiscan/config.go)
- [cmd/aiscan/scanner_mode.go](cmd/aiscan/scanner_mode.go)
- [pkg/exts/scanner/skills/skills.go](pkg/exts/scanner/skills/skills.go)
- [pkg/exts/skills/assets.go](pkg/exts/skills/assets.go)
- [pkg/exts/web/extension.go](pkg/exts/web/extension.go)
- [pkg/web/api/scan.go](pkg/web/api/scan.go)
- [pkg/web/api/session.go](pkg/web/api/session.go)
- [pkg/web/service/agents.go](pkg/web/service/agents.go)
- [pkg/web/service/agents_mux.go](pkg/web/service/agents_mux.go)
- [pkg/web/service/agents_test.go](pkg/web/service/agents_test.go)
- [pkg/web/service/application.go](pkg/web/service/application.go)
- [pkg/web/service/broker_test.go](pkg/web/service/broker_test.go)
- [pkg/web/service/events.go](pkg/web/service/events.go)
- [pkg/web/service/scan.go](pkg/web/service/scan.go)
- [pkg/web/service/scan_store.go](pkg/web/service/scan_store.go)
- [pkg/web/service/scan_test.go](pkg/web/service/scan_test.go)
- [pkg/web/service/service_test.go](pkg/web/service/service_test.go)
- [pkg/web/service/session.go](pkg/web/service/session.go)
- [pkg/web/service/session_test.go](pkg/web/service/session_test.go)
- [pkg/web/service/store_models.go](pkg/web/service/store_models.go)
- [pkg/web/service/store_schema.go](pkg/web/service/store_schema.go)
- [pkg/web/service/store_sqlite.go](pkg/web/service/store_sqlite.go)
- [pkg/web/service/store_sqlite_test.go](pkg/web/service/store_sqlite_test.go)
- [tools/scan/event.go](tools/scan/event.go)
- [tools/toolargs/base.go](tools/toolargs/base.go)

</details>



This page details the `AgentPool` component, which is central to managing connections with remote agent nodes. It covers how tasks are dispatched to agents, how their completion is tracked, the handling of PTY (pseudo-terminal) subscriptions, and the `nodeState` mechanism for monitoring agent activity. It also explains the role of `NamespaceMux` in routing Agent Operations Protocol (AOP) envelopes, the lifecycle of agent sessions (opening, closing, and cancellation), and the persistence of session data using a SQLite-backed store.

## Agent Pool Overview

The `AgentPool` (`pkg/web/service/agents.go` [42-42]()) is responsible for managing connections to remote `aiscan` agents. It acts as a central hub for dispatching tasks, tracking their progress, and handling communication with connected agents. Each connected agent is represented by a `remoteAgent` struct, which maintains its state, capabilities, and ongoing tasks.

The `AgentPool` facilitates:
*   **Task Dispatch and Convergence**: Sending requests to agents and waiting for their results.
*   **PTY Subscriptions**: Managing pseudo-terminal sessions for interactive agent control.
*   **`nodeState` Tracking**: Monitoring the busy status, open sessions, and active tool calls of each agent.
*   **`NamespaceMux` for AOP Envelopes**: Routing incoming AOP messages to appropriate handlers based on their namespace.
*   **Session Lifecycle**: Managing the opening, closing, and cancellation of agent sessions.
*   **SQLite-backed Store**: Persisting session and event data for historical access and recovery.

### Agent Pool Architecture

The `AgentPool` interacts with various components to fulfill its responsibilities:

```mermaid
graph TD
    subgraph "aiscan Web Service"
        Service[Service] --> AgentPool[AgentPool]
        AgentPool --> Hub[Hub (Event Bus)]
        AgentPool --> SQLiteStore[SQLiteStore]
        AgentPool -- "Dispatches tasks" --> remoteAgent[remoteAgent]
        AgentPool -- "Handles AOP Envelopes" --> NamespaceMux[NamespaceMux]
    end

    subgraph "Remote Agent Node"
        remoteAgent -- "WebSocket Connection" <--> AgentNode[Agent Node]
        AgentNode -- "Sends AOP Envelopes" --> NamespaceMux
    end

    Hub --> "Subscribers (e.g., UI, JSONL Recorder)"
    SQLiteStore -- "Persists Session/Event Data" --> "SQLite Database"

    style Service fill:#f9f,stroke:#333,stroke-width:2px
    style AgentPool fill:#bbf,stroke:#333,stroke-width:2px
    style Hub fill:#ccf,stroke:#333,stroke-width:2px
    style SQLiteStore fill:#cfc,stroke:#333,stroke-width:2px
    style remoteAgent fill:#fcc,stroke:#333,stroke-width:2px
    style AgentNode fill:#fcf,stroke:#333,stroke-width:2px
    style NamespaceMux fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- `pkg/web/service/agents.go`
- `pkg/web/service/agents_mux.go`
- `pkg/web/service/service.go`

## Remote Agent (`remoteAgent`)

The `remoteAgent` struct (`pkg/web/service/agents.go` [164-181]()) represents a connected agent node. It encapsulates the agent's identity, capabilities, connection details, and its current operational state.

Key fields of `remoteAgent`:
*   `nodeState`: Tracks tasks, open sessions, and tool calls for the agent.
*   `nodeID`, `name`: Unique identifier and human-readable name for the agent.
*   `capabilities`: List of tools/commands the agent supports.
*   `send`: A function to send AOP envelopes to the agent.
*   `status`, `stats`: Current status and statistics reported by the agent.

The `nodeState` struct (`pkg/web/service/agents.go` [45-68]()) is crucial for managing the agent's workload. It uses maps to keep track of:
*   `tasks`: In-flight operation IDs mapped to channels that wait for results.
*   `turns`: Current turn IDs for ongoing chat sessions.
*   `openSessions`: IDs of sessions currently open on the agent.
*   `toolCalls`: Identifies tasks that originated from a tool call, which converge on a `tool.result` event.
*   `childSessions`: Tracks sub-agent sessions derived from a parent task.

### Task Lifecycle and Convergence

When a task is dispatched to an agent, a `taskResult` channel is created and stored in `nodeState.tasks` (`pkg/web/service/agents.go` [62-62]()). The `finishTask` method (`pkg/web/service/agents.go` [85-103]()) delivers the result to this channel and cleans up the bookkeeping. The `dropTask` method (`pkg/web/service/agents.go` [105-117]()) is used to clear a task's state without delivering a result, typically when a task is canceled or the agent disconnects.

Tasks converge based on the type of operation:
*   **Tool Calls**: Converge on a `tool.result` AOP event, handled by `convergeOnToolResult` (`pkg/web/service/agents.go` [119-136]()).
*   **Chat Turns**: Converge when the root agent session ends, handled by `convergeOnTurnEnd` (`pkg/web/service/service.go` [82-82]()).

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Idle
    Idle --> TaskDispatched: DispatchOpenSession / DispatchRunTurn / DispatchToolCall
    TaskDispatched --> WaitingForResponse: Task ID registered
    WaitingForResponse --> TaskCompleted: Receive AOP Event (ToolResult, TurnEnded, SessionResponse)
    TaskCompleted --> Idle: finishTask()
    WaitingForResponse --> TaskDropped: Agent Disconnect / Timeout / Cancel
    TaskDropped --> Idle: dropTask()

    state TaskDispatched {
        TaskDispatched : "AgentPool.DispatchX()"
        TaskDispatched : "nodeState.tasks[taskID] = channel"
    }

    state WaitingForResponse {
        WaitingForResponse : "AgentPool.handleAgentEnvelope()"
        WaitingForResponse : "NamespaceMux.Dispatch()"
        WaitingForResponse : "handleAgentCoreMessage / handleToolArtifact"
    }

    state TaskCompleted {
        TaskCompleted : "nodeState.finishTask(taskID, result)"
        TaskCompleted : "channel <- result"
        TaskCompleted : "close(channel)"
    }

    state TaskDropped {
        TaskDropped : "nodeState.dropTask(taskID)"
        TaskDropped : "close(channel)"
    }
```
Sources:
- `pkg/web/service/agents.go` [45-68]()
- `pkg/web/service/agents.go` [85-103]()
- `pkg/web/service/agents.go` [105-117]()
- `pkg/web/service/agents.go` [119-136]()
- `pkg/web/service/agents.go` [138-151]()
- `pkg/web/service/service.go` [82-82]()

## NamespaceMux for AOP Envelopes

The `AgentPool` uses an `aop.NamespaceMux` (`pkg/web/service/agents_mux.go` [28-106]()) to route incoming AOP envelopes from agents to specific handlers based on their message type. This multiplexer ensures that different types of AOP messages (e.g., core protocol messages, file operations, PTY messages, tool results) are processed by the correct logic.

The `newAgentNamespaceMux` function (`pkg/web/service/agents_mux.go` [28-106]()) registers handlers for various AOP message types:
*   `aop.ProtocolMessage`: Handled by `handleAgentCoreMessage` (`pkg/web/service/agents_mux.go` [123-203]()), which processes agent status updates, session open/close responses, turn responses, and AOP events.
*   `types.CommandProtocolMessage`: Handled by `handleAgentCommandMessage`.
*   `filepb.ProtocolMessage`: Handled by `handleAgentFileMessage`.
*   `execpb.ProtocolMessage`: Handled by `handleAgentExecMessage`.
*   `types.ReloadProtocolMessage`: Handled by `handleAgentReloadMessage`.
*   `ptypb.ProtocolMessage`: Handled by `forwardPTYMessage` (`pkg/web/service/agents_mux.go` [85-86]()), which forwards PTY messages to relevant subscribers.
*   `toolpb.ProtocolMessage`: Handled by `handleToolProgress` and `handleToolArtifact` (`pkg/web/service/agents_mux.go` [95-100]()), which process tool progress updates and artifacts.

```mermaid
graph TD
    AgentNode["Agent Node"] -- "Sends AOP Envelope" --> AgentPool["AgentPool"]
    AgentPool -- "handleAgentEnvelope()" --> NamespaceMux["aop.NamespaceMux"]
    NamespaceMux -- "Registers Handlers" --> HandlerRegistry
    NamespaceMux -- "Dispatches Message" --> SpecificHandler

    subgraph HandlerRegistry
        H1["handleAgentCoreMessage (aop.ProtocolMessage)"]
        H2["handleAgentCommandMessage (types.CommandProtocolMessage)"]
        H3["handleAgentFileMessage (filepb.ProtocolMessage)"]
        H4["handleAgentExecMessage (execpb.ProtocolMessage)"]
        H5["handleAgentReloadMessage (types.ReloadProtocolMessage)"]
        H6["forwardPTYMessage (ptypb.ProtocolMessage)"]
        H7["handleToolProgress (toolpb.ProtocolMessage)"]
        H8["handleToolArtifact (toolpb.ProtocolMessage)"]
    end

    SpecificHandler --> "Processes Message"
```
Sources:
- `pkg/web/service/agents_mux.go` [28-106]()
- `pkg/web/service/agents_mux.go` [123-203]()
- `pkg/web/service/agents_mux.go` [85-86]()
- `pkg/web/service/agents_mux.go` [95-100]()

## PTY Subscriptions

The `AgentPool` manages PTY (pseudo-terminal) sessions, allowing interactive control of remote agents. When an agent sends a `ptypb.ProtocolMessage`, the `NamespaceMux` routes it to `forwardPTYMessage` (`pkg/web/service/agents_mux.go` [85-86]()). This function then forwards the message to any subscribed clients, typically the web UI, enabling real-time terminal interaction.

The `ptypb.ProtocolMessage` can encapsulate various PTY operations, such as opening a new PTY, sending input, receiving output, resizing the terminal, listing active sessions, attaching to an existing session, detaching, or killing a session (`pkg/web/service/agents_test.go` [86-117]()).

## Session Lifecycle

The `AgentPool` and `Service` components work together to manage the lifecycle of agent sessions.

### Opening a Session

When a client requests to open a session, the `Service.OpenAgentSession` method (`pkg/web/service/session.go` [40-68]()) is called. This method dispatches an `OpenSessionRequest` to the target agent via `AgentPool.DispatchOpenSession`. The agent then responds with an `OpenSessionResponse`, which is processed by `handleAgentCoreMessage` (`pkg/web/service/agents_mux.go` [160-172]()) to update the `remoteAgent`'s `openSessions` state.

```mermaid
sequenceDiagram
    participant Client
    participant WebService as "Web Service (Service)"
    participant AgentPool
    participant RemoteAgent as "Remote Agent (remoteAgent)"

    Client->>WebService: Request Open Session (sessionID, nodeID)
    WebService->>AgentPool: DispatchOpenSession(nodeID, requestID, OpenSessionRequest)
    AgentPool->>RemoteAgent: Send AOP Envelope (OpenSessionRequest)
    RemoteAgent->>RemoteAgent: Process OpenSessionRequest
    RemoteAgent->>AgentPool: Send AOP Envelope (OpenSessionResponse)
    AgentPool->>AgentPool: handleAgentEnvelope()
    AgentPool->>AgentPool: NamespaceMux.Dispatch()
    AgentPool->>AgentPool: handleAgentCoreMessage(OpenSessionResponse)
    AgentPool->>RemoteAgent: Update remoteAgent.openSessions
    AgentPool->>WebService: Return taskResult (success/failure)
    WebService->>Client: Session Opened / Error
```
Sources:
- `pkg/web/service/session.go` [40-68]()
- `pkg/web/service/agents_mux.go` [160-172]()

### Closing and Cancelling Sessions/Turns

Sessions can be explicitly closed via `Service.CloseAgentSession` (`pkg/web/service/session.go` [70-98]()), which dispatches a `CloseSessionRequest` to the agent. Similarly, individual turns within a session can be canceled using `Service.CancelTurn` (`pkg/web/service/session.go` [138-188]()), sending a `CancelTurnRequest`. The agent processes these requests and sends back corresponding responses, which update the `AgentPool`'s state.

## SQLite-backed Store

The `SQLiteStore` (`pkg/web/service/store_sqlite.go` [26-29]()) is responsible for persisting various data related to agent sessions and events. It uses `bun` as an ORM for SQLite.

Key data models persisted:
*   `sessionModel`: Stores metadata about chat sessions (`pkg/web/service/store_models.go` [27-38]()).
*   `aopEventModel`: Stores AOP events, which represent the history of interactions within a session (`pkg/web/service/store_models.go` [40-53]()).
*   `scanModel`: Stores details about security scans (`pkg/web/service/store_models.go` [9-24]()).
*   `sessionScanModel`: Links sessions to scans (`pkg/web/service/store_models.go` [55-62]()).
*   `requestLedgerModel`: Records AOP requests for idempotency and replay protection (`pkg/web/service/store_sqlite.go` [109-139](), `pkg/web/service/store_models.go` [64-72]()).

The store ensures schema versioning (`pkg/web/service/store_sqlite.go` [29-30]()) and rejects unsupported or unversioned schemas (`pkg/web/service/store_sqlite.go` [70-79](), `pkg/web/service/store_sqlite_test.go` [44-64]()). It also handles the serialization and deserialization of protobuf messages to and from JSON for storage (`pkg/web/service/store_sqlite.go` [87-103]()).

AOP events are stored in an append-only manner. The `JSONLRecorder` (`core/output/jsonl.go` [66-75]()) also records AOP events to a JSONL file, providing an alternative, human-readable log. It handles concurrent writes and ensures event idempotency by tracking seen event IDs (`core/output/jsonl.go` [195-198]()).

```mermaid
graph TD
    Service --> SQLiteStore[SQLiteStore]
    SQLiteStore -- "CRUD Operations" --> SQLiteDB["SQLite Database (aiscan.db)"]

    subgraph "SQLite Database"
        T1[chat_sessions (sessionModel)]
        T2[chat_aop_events (aopEventModel)]
        T3[scans (scanModel)]
        T4[session_scans (sessionScanModel)]
        T5[aop_request_journal (requestLedgerModel)]
    end

    T1 -- "1:N" --> T2: session_id
    T1 -- "1:N" --> T4: session_id
    T3 -- "1:N" --> T4: scan_id

    Service -- "Emits AOP Events" --> EventBus[EventBus]
    EventBus -- "Subscribes" --> JSONLRecorder[JSONLRecorder]
    JSONLRecorder -- "Appends Events" --> JSONLFile[events.jsonl]
```
Sources:
- `pkg/web/service/store_sqlite.go` [26-29]()
- `pkg/web/service/store_models.go` [27-38]()
- `pkg/web/service/store_models.go` [40-53]()
- `pkg/web/service/store_models.go` [9-24]()
- `pkg/web/service/store_models.go` [55-62]()
- `pkg/web/service/store_sqlite.go` [109-139]()
- `pkg/web/service/store_models.go` [64-72]()
- `pkg/web/service/store_sqlite.go` [29-30]()
- `pkg/web/service/store_sqlite.go` [70-79]()
- `pkg/web/service/store_sqlite_test.go` [44-64]()
- `pkg/web/service/store_sqlite.go` [87-103]()
- `core/output/jsonl.go` [66-75]()
- `core/output/jsonl.go` [195-198]()

---

# Page: Frontend Components and Chat UI

# Frontend Components and Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/frontend/e2e/goal-rounds.spec.ts](web/frontend/e2e/goal-rounds.spec.ts)
- [web/frontend/index.html](web/frontend/index.html)
- [web/frontend/package-lock.json](web/frontend/package-lock.json)
- [web/frontend/package.json](web/frontend/package.json)
- [web/frontend/src/App.tsx](web/frontend/src/App.tsx)
- [web/frontend/src/components/AgentPanel.tsx](web/frontend/src/components/AgentPanel.tsx)
- [web/frontend/src/components/AiPanel.tsx](web/frontend/src/components/AiPanel.tsx)
- [web/frontend/src/components/AssetPanel.tsx](web/frontend/src/components/AssetPanel.tsx)
- [web/frontend/src/components/AssetResultView.tsx](web/frontend/src/components/AssetResultView.tsx)
- [web/frontend/src/components/ChatPanel.tsx](web/frontend/src/components/ChatPanel.tsx)
- [web/frontend/src/components/ConfigPanel.tsx](web/frontend/src/components/ConfigPanel.tsx)
- [web/frontend/src/components/ErrorBoundary.tsx](web/frontend/src/components/ErrorBoundary.tsx)
- [web/frontend/src/components/FindingsPanel.tsx](web/frontend/src/components/FindingsPanel.tsx)
- [web/frontend/src/components/IOAConsole.tsx](web/frontend/src/components/IOAConsole.tsx)
- [web/frontend/src/components/LanguageToggle.tsx](web/frontend/src/components/LanguageToggle.tsx)
- [web/frontend/src/components/MentionPicker.tsx](web/frontend/src/components/MentionPicker.tsx)
- [web/frontend/src/components/QuickConnect.tsx](web/frontend/src/components/QuickConnect.tsx)
- [web/frontend/src/components/SessionList.tsx](web/frontend/src/components/SessionList.tsx)
- [web/frontend/src/components/chat/ScanSummaryCard.tsx](web/frontend/src/components/chat/ScanSummaryCard.tsx)
- [web/frontend/src/components/chat/ScannerToolCall.tsx](web/frontend/src/components/chat/ScannerToolCall.tsx)
- [web/frontend/src/components/chat/SubagentRunCard.tsx](web/frontend/src/components/chat/SubagentRunCard.tsx)
- [web/frontend/src/components/layout/ToolDrawer.tsx](web/frontend/src/components/layout/ToolDrawer.tsx)
- [web/frontend/src/components/terminal/AgentTerminal.tsx](web/frontend/src/components/terminal/AgentTerminal.tsx)
- [web/frontend/src/components/terminal/TerminalDetails.tsx](web/frontend/src/components/terminal/TerminalDetails.tsx)
- [web/frontend/src/i18n/index.ts](web/frontend/src/i18n/index.ts)
- [web/frontend/src/i18n/locales/en/app.ts](web/frontend/src/i18n/locales/en/app.ts)
- [web/frontend/src/i18n/locales/en/assets.ts](web/frontend/src/i18n/locales/en/assets.ts)
- [web/frontend/src/i18n/locales/en/chat.ts](web/frontend/src/i18n/locales/en/chat.ts)
- [web/frontend/src/i18n/locales/en/config.ts](web/frontend/src/i18n/locales/en/config.ts)
- [web/frontend/src/i18n/locales/en/findings.ts](web/frontend/src/i18n/locales/en/findings.ts)
- [web/frontend/src/i18n/locales/en/ioa.ts](web/frontend/src/i18n/locales/en/ioa.ts)
- [web/frontend/src/i18n/locales/en/scan.ts](web/frontend/src/i18n/locales/en/scan.ts)
- [web/frontend/src/i18n/locales/en/sidebar.ts](web/frontend/src/i18n/locales/en/sidebar.ts)
- [web/frontend/src/i18n/locales/en/table.ts](web/frontend/src/i18n/locales/en/table.ts)
- [web/frontend/src/i18n/locales/zh/app.ts](web/frontend/src/i18n/locales/zh/app.ts)
- [web/frontend/src/i18n/locales/zh/assets.ts](web/frontend/src/i18n/locales/zh/assets.ts)
- [web/frontend/src/i18n/locales/zh/chat.ts](web/frontend/src/i18n/locales/zh/chat.ts)
- [web/frontend/src/i18n/locales/zh/config.ts](web/frontend/src/i18n/locales/zh/config.ts)
- [web/frontend/src/i18n/locales/zh/findings.ts](web/frontend/src/i18n/locales/zh/findings.ts)
- [web/frontend/src/i18n/locales/zh/ioa.ts](web/frontend/src/i18n/locales/zh/ioa.ts)
- [web/frontend/src/i18n/locales/zh/scan.ts](web/frontend/src/i18n/locales/zh/scan.ts)
- [web/frontend/src/i18n/locales/zh/sidebar.ts](web/frontend/src/i18n/locales/zh/sidebar.ts)
- [web/frontend/src/i18n/locales/zh/table.ts](web/frontend/src/i18n/locales/zh/table.ts)
- [web/frontend/src/i18n/useTableLabels.ts](web/frontend/src/i18n/useTableLabels.ts)
- [web/frontend/src/index.css](web/frontend/src/index.css)
- [web/frontend/src/lib/chat-extensions.tsx](web/frontend/src/lib/chat-extensions.tsx)
- [web/frontend/src/lib/cstx-runtime.ts](web/frontend/src/lib/cstx-runtime.ts)
- [web/frontend/src/lib/ioa-navigation.ts](web/frontend/src/lib/ioa-navigation.ts)
- [web/frontend/src/lib/scan-result.ts](web/frontend/src/lib/scan-result.ts)
- [web/frontend/src/main.tsx](web/frontend/src/main.tsx)
- [web/frontend/src/markdown/MarkdownContent.tsx](web/frontend/src/markdown/MarkdownContent.tsx)
- [web/frontend/src/viewer/index.ts](web/frontend/src/viewer/index.ts)
- [web/frontend/tailwind.config.js](web/frontend/tailwind.config.js)
- [web/frontend/tsconfig.json](web/frontend/tsconfig.json)
- [web/frontend/vite.config.ts](web/frontend/vite.config.ts)

</details>



This page details the frontend components that constitute the web user interface of AIScan, focusing on the interactive chat experience and various panels for managing agents, sessions, assets, findings, and configurations. It covers the implementation, data flow, and key functions of components like `ChatPanel`, `AgentPanel`, `SessionList`, `AssetPanel`, `FindingsPanel`, `ConfigPanel`, and `IOAConsole`, along with the integration of the `@cyber/*` UI packages and internationalization (i18n).

## ChatPanel

The `ChatPanel` component [web/frontend/src/components/ChatPanel.tsx]() is the central hub for user interaction, providing a conversational interface with the AIScan agent. It displays messages, tool calls, scan results, and sub-agent activities in a unified timeline.

### Implementation Details

The `ChatPanel` leverages several sub-components and utilities from the `@cyber/viewer` package [web/frontend/src/viewer/index.ts]() for rendering the chat timeline. Key functionalities include:

*   **AOP Timeline Reduction**: The `reduceAOPToTimeline` function [web/frontend/src/components/ChatPanel.tsx:37]() processes raw AOP (Agent Operations Protocol) events into a structured timeline suitable for display. This function filters out internal user events [web/frontend/src/components/ChatPanel.tsx:79-83]() and platform marker events [web/frontend/src/components/ChatPanel.tsx:97-100]() to present a clean conversation flow. The `statusTimelineItem` function [web/frontend/src/components/ChatPanel.tsx:117-169]() translates specific AOP `status` events (like `eval_end`, `compact_end`, `token_budget_warning`) into `ExtensionTimelineItem`s, making agent internal processes visible in the timeline.
*   **Clock Skew Harmonization**: AOP events include `emittedAt` timestamps [web/frontend/src/components/ChatPanel.tsx:106-109](). The frontend normalizes these timestamps to ensure consistent ordering and display across potentially distributed agents.
*   **Sub-agent Run Encapsulation**: The `reduceAOPToTimeline` function identifies and encapsulates sub-agent runs. When an agent delegates a task to another agent, the events related to that sub-agent's execution are grouped and presented as a `SubagentRunCard` [web/frontend/src/components/ChatPanel.tsx:56]() within the main timeline. This provides a clear visual hierarchy for complex multi-agent operations.
*   **IOA Side-rail Notes**: The chat panel integrates with the Internet of Agents (IOA) system. IOA messages can be displayed within the chat, and users can open the `IOAConsole` [web/frontend/src/components/ChatPanel.tsx:57]() directly from these messages for further investigation.
*   **Scan Result Views**: Scan results, which are persisted as SCO (Structured Cyber Objects) nodes, are rendered within the chat timeline using components like `ScannerToolCall` [web/frontend/src/components/ChatPanel.tsx:55]() and `ScanSummaryCard` [web/frontend/src/components/chat/ScanSummaryCard.tsx](). These provide a summary of the scan and allow users to drill down into detailed findings.
*   **Internationalization (i18n)**: The component uses `useTranslation` hook [web/frontend/src/components/ChatPanel.tsx:2]() from `react-i18next` to support multiple languages, with translations defined in files like [web/frontend/src/i18n/locales/en/chat.ts]() and [web/frontend/src/i18n/locales/zh/chat.ts]().

### Data Flow

The `ChatPanel` receives its primary data from the `useChatSession` hook [web/frontend/src/hooks/useChatSession.ts](). This hook manages the active chat session, fetches chat messages and AOP events, and maintains the chat timeline.

```mermaid
graph TD
    UserAction[User Input/Command] --> ChatPanel
    ChatPanel --> useChatSession[useChatSession Hook]
    useChatSession --&gt; API[Backend API (ConnectRPC)]
    API --&gt; Backend[AIScan Backend]
    Backend --&gt; API
    API --&gt; useChatSession
    useChatSession --&gt; ChatPanelRender[ChatPanel Render]
    ChatPanelRender --&gt; ViewerChatPanel[ViewerChatPanel (@cyber/viewer)]
    ViewerChatPanel --&gt; TimelineItems[Timeline Items]
    TimelineItems --&gt; MessageBubble[MessageBubble]
    TimelineItems --&gt; ScannerToolCall[ScannerToolCall]
    TimelineItems --&gt; SubagentRunCard[SubagentRunCard]
    TimelineItems --&gt; IOAConsole[IOAConsole (Lazy Loaded)]
    useChatSession --&gt; AOPEventStream[AOP Event Stream]
    AOPEventStream --&gt; reduceAOPToTimeline[reduceAOPToTimeline]
    reduceAOPToTimeline --&gt; ViewerTimelineItem[ViewerTimelineItem[]]
```

Sources:
*   [web/frontend/src/components/ChatPanel.tsx]()
*   [web/frontend/src/hooks/useChatSession.ts]()
*   [web/frontend/src/viewer/index.ts]()
*   [web/frontend/src/components/chat/ScanSummaryCard.tsx]()
*   [web/frontend/src/i18n/locales/en/chat.ts]()
*   [web/frontend/src/i18n/locales/zh/chat.ts]()

## AgentPanel

The `AgentPanel` [web/frontend/src/components/AgentPanel.tsx]() provides an interface to view and interact with connected agents. It displays a list of agents and allows the user to select an agent to view its terminal output.

### Implementation Details

*   **Agent Listing**: The panel displays a list of `AgentView` objects [web/frontend/src/api]() obtained from the `useChatSession` hook. Agents are sorted by their busy status and then alphabetically by name [web/frontend/src/components/AgentPanel.tsx:138-143]().
*   **Agent Terminal**: When an agent is selected, its terminal output is displayed using the `AgentTerminal` component [web/frontend/src/components/terminal/AgentTerminal.tsx](). This component is lazy-loaded [web/frontend/src/components/AgentPanel.tsx:8-24]() to optimize initial load times. It includes a recovery mechanism to reload the page if the terminal chunk fails to load [web/frontend/src/components/AgentPanel.tsx:15-22]().
*   **Focus on Node**: The panel can be opened with a specific `focusNodeID` [web/frontend/src/components/AgentPanel.tsx:39]() to automatically select and display the terminal of a particular agent, useful when navigating from other parts of the UI.

### Data Flow

The `AgentPanel` receives its agent data from the `useChatSession` hook in `App.tsx` [web/frontend/src/App.tsx:140-143](). The `useAgentDirectory` hook [web/frontend/src/components/AgentPanel.tsx:95-123]() manages the selection and filtering of agents within the panel.

```mermaid
graph TD
    App[App.tsx] --> useChatSession[useChatSession Hook]
    useChatSession --&gt; AgentPanel[AgentPanel]
    AgentPanel --&gt; useAgentDirectory[useAgentDirectory Hook]
    useAgentDirectory --&gt; AgentList[AgentList Component]
    AgentList --&gt; AgentView[AgentView (from API)]
    AgentPanel --&gt; AgentTerminal[AgentTerminal (Lazy Loaded)]
    AgentTerminal --&gt; TerminalDetails[TerminalDetails]
```

Sources:
*   [web/frontend/src/components/AgentPanel.tsx]()
*   [web/frontend/src/App.tsx]()
*   [web/frontend/src/components/terminal/AgentTerminal.tsx]()
*   [web/frontend/src/components/terminal/TerminalDetails.tsx]()

## SessionList

The `SessionList` component [web/frontend/src/components/SessionList.tsx]() displays a list of active and closed chat sessions, allowing users to switch between them, create new ones, or delete existing ones.

### Implementation Details

*   **Session Management**: It interacts with the `useChatSession` hook to list, create, activate, and delete sessions.
*   **Filtering and Sorting**: Sessions can be filtered by name and sorted to improve navigability.
*   **Visual Cues**: Each session entry provides visual cues about its status, such as whether it's active, has unread messages, or is currently running an agent.

Sources:
*   [web/frontend/src/components/SessionList.tsx]()
*   [web/frontend/src/hooks/useChatSession.ts]()

## AgentTerminal

The `AgentTerminal` component [web/frontend/src/components/terminal/AgentTerminal.tsx]() is responsible for rendering the real-time terminal output of a selected agent. It provides an interactive shell-like experience within the web UI.

### Implementation Details

*   **WebSocket Streaming**: It connects to the backend via WebSockets to receive real-time output from the agent's PTY (pseudo-terminal).
*   **Xterm.js Integration**: It likely uses a library like Xterm.js to render the terminal output, supporting ANSI escape codes for colors and formatting.
*   **Input Handling**: It allows users to send commands directly to the agent's terminal.

Sources:
*   [web/frontend/src/components/terminal/AgentTerminal.tsx]()
*   [web/frontend/src/components/AgentPanel.tsx:24]()

## AssetPanel

The `AssetPanel` [web/frontend/src/components/AssetPanel.tsx]() provides a view of discovered assets (SCO nodes) and allows for their management, including importing new assets.

### Implementation Details

*   **SCO Node Listing**: It fetches and displays `SCONode` objects [web/frontend/src/api]() using `listSCONodes` [web/frontend/src/components/AssetPanel.tsx:4]().
*   **Data Table**: Assets are presented in a sortable and filterable table, leveraging the `@cyber/cstx` package [web/frontend/src/components/AssetPanel.tsx:6]().
*   **Import Functionality**: Users can import new assets via the `CstxImportDialog` [web/frontend/src/components/AssetPanel.tsx:7](), which supports various artifact formats. The `getSupportedCSTXArtifacts` [web/frontend/src/components/AssetPanel.tsx:4]() and `importCSTXArtifact` [web/frontend/src/components/AssetPanel.tsx:4]() API calls handle the backend interaction for imports.
*   **Chat Integration**: Selected assets can be sent to the chat composer [web/frontend/src/components/AssetPanel.tsx:23]() as context for agent interactions.
*   **Mentionables**: The `assetMentionables` function [web/frontend/src/components/AssetPanel.tsx:9]() prepares asset data for the chat composer's `@` mention picker.

Sources:
*   [web/frontend/src/components/AssetPanel.tsx]()
*   [web/frontend/src/api]()
*   [web/frontend/src/i18n/locales/en/assets.ts]()
*   [web/frontend/src/i18n/locales/zh/assets.ts]()

## FindingsPanel

The `FindingsPanel` [web/frontend/src/components/FindingsPanel.tsx]() displays security findings derived from scan results.

### Implementation Details

*   **Finding Extraction**: It uses the `buildFindingsFromSCO` function [web/frontend/src/lib/scan-result.ts:52-78]() to transform `SCOResultModel` data into a list of `FindingItem` objects.
*   **Prioritization**: Findings are categorized by priority (critical, high, medium, low, info) and sorted accordingly [web/frontend/src/lib/scan-result.ts:20-21, 78]().
*   **Navigable Targets**: The `findingTargetURL` function [web/frontend/src/lib/scan-result.ts:42-46]() determines if a finding's target is a navigable URL, allowing direct links to affected resources.
*   **Scan Result Views**: The panel utilizes `AssetResultView` [web/frontend/src/components/AssetResultView.tsx]() to render detailed scan results, including hosts, ports, and vulnerabilities.

Sources:
*   [web/frontend/src/components/FindingsPanel.tsx]()
*   [web/frontend/src/lib/scan-result.ts]()
*   [web/frontend/src/components/AssetResultView.tsx]()
*   [web/frontend/src/i18n/locales/en/findings.ts]()
*   [web/frontend/src/i18n/locales/zh/findings.ts]()

## ConfigPanel

The `ConfigPanel` [web/frontend/src/components/ConfigPanel.tsx]() allows users to view and modify the AIScan platform's configuration, including LLM provider settings, Cyberhub integration, reconnaissance tools, and agent parameters.

### Implementation Details

*   **Configuration State**: It manages the configuration using a `ConfigFormState` interface [web/frontend/src/components/ConfigPanel.tsx:31-39]() which is then converted to a `DistributeConfig` protobuf message [web/frontend/src/components/ConfigPanel.tsx:41-70]() for saving.
*   **LLM Provider Management**: Users can configure multiple LLM providers, set the active profile, and test LLM connectivity [web/frontend/src/components/ConfigPanel.tsx:18-20](). Presets for common providers like OpenAI, Anthropic, and Ollama are available [web/frontend/src/components/ConfigPanel.tsx:107-118]().
*   **Dynamic Forms**: The panel uses a tabbed interface [web/frontend/src/components/ConfigPanel.tsx:93-103]() to organize different configuration sections (LLM, Cyberhub, Recon, Scan, Search, IOA, Agent).
*   **API Interaction**: It uses `getConfigStatus` [web/frontend/src/api]() to load the current configuration and `saveConfig` [web/frontend/src/api]() to persist changes.

Sources:
*   [web/frontend/src/components/ConfigPanel.tsx]()
*   [web/frontend/src/api]()
*   [web/frontend/src/i18n/locales/en/config.ts]()
*   [web/frontend/src/i18n/locales/zh/config.ts]()

## IOAConsole

The `IOAConsole` component [web/frontend/src/components/IOAConsole.tsx]() provides a dedicated interface for monitoring and interacting with the Internet of Agents (IOA) system. It is lazy-loaded [web/frontend/src/App.tsx:14]() to reduce the initial bundle size.

### Implementation Details

*   **IOA Overview**: It displays an overview of IOA nodes and messages, fetched via `getIOAOverview` [web/frontend/src/api]().
*   **Message and Node Details**: Users can inspect details of individual IOA messages and nodes.
*   **Targeting**: It can be opened with a specific `IOAConsoleTarget` [web/frontend/src/lib/ioa-navigation.ts]() to focus on a particular message or node.

Sources:
*   [web/frontend/src/components/IOAConsole.tsx]()
*   [web/frontend/src/App.tsx]()
*   [web/frontend/src/api]()
*   [web/frontend/src/lib/ioa-navigation.ts]()
*   [web/frontend/src/i18n/locales/en/ioa.ts]()
*   [web/frontend/src/i18n/locales/zh/ioa.ts]()

## Scan Result Views

The frontend provides dedicated views for displaying scan results, primarily through `AssetResultView` [web/frontend/src/components/AssetResultView.tsx](). This component renders a structured overview of discovered hosts, ports, applications, and vulnerabilities.

### Implementation Details

*   **SCO Model Rendering**: It takes an `SCOResultModel` [web/frontend/src/lib/scan-result.ts:1]() as input and renders it hierarchically.
*   **Host and Port Panels**: Hosts are displayed in `SCOHostList` [web/frontend/src/components/AssetResultView.tsx:75-81](), and each host can be expanded to show its `SCOPortNode`s [web/frontend/src/components/AssetResultView.tsx:122-170]().
*   **Vulnerability and Sitemap Tabs**: For each port, tabs can display associated vulnerabilities (`SCOVulnsBlock`) and discovered URLs (`SCOSitemapBlock`) [web/frontend/src/components/AssetResultView.tsx:131-152]().
*   **Metrics Grid**: A `SCOMetricsGrid` [web/frontend/src/components/AssetResultView.tsx:53-72]() provides a summary of the scan's findings, such as the number of IPs, ports, apps, and vulnerabilities.

Sources:
*   [web/frontend/src/components/AssetResultView.tsx]()
*   [web/frontend/src/lib/scan-result.ts]()
*   [web/frontend/src/i18n/locales/en/findings.ts]()

## i18n Localization

The frontend extensively uses `react-i18next` for internationalization.

### Implementation Details

*   **`useTranslation` Hook**: Components use the `useTranslation` hook [web/frontend/src/components/ChatPanel.tsx:2]() to access translated strings.
*   **Locale Files**: Translations are organized into locale files, such as `en/chat.ts` [web/frontend/src/i18n/locales/en/chat.ts]() and `zh/chat.ts` [web/frontend/src/i18n/locales/zh/chat.ts](), for different languages and domains (e.g., `chat`, `agent`, `assets`, `config`, `findings`, `ioa`, `scan`).
*   **Dynamic Content**: Placeholders like `{{count}}` [web/frontend/src/i18n/locales/en/chat.ts:5]() are used for dynamic content within translated strings.

Sources:
*   [web/frontend/src/i18n/index.ts]()
*   [web/frontend/src/i18n/locales/en/chat.ts]()
*   [web/frontend/src/i18n/locales/zh/chat.ts]()
*   [web/frontend/src/i18n/locales/en/app.ts]()
*   [web/frontend/src/i18n/locales/zh/app.ts]()
*   [web/frontend/src/i18n/locales/en/assets.ts]()
*   [web/frontend/src/i18n/locales/zh/assets.ts]()
*   [web/frontend/src/i18n/locales/en/config.ts]()
*   [web/frontend/src/i18n/locales/zh/config.ts]()
*   [web/frontend/src/i18n/locales/en/findings.ts]()
*   [web/frontend/src/i18n/locales/zh/findings.ts]()
*   [web/frontend/src/i18n/locales/en/ioa.ts]()
*   [web/frontend/src/i18n/locales/zh/ioa.ts]()
*   [web/frontend/src/i18n/locales/en/scan.ts]()
*   [web/frontend/src/i18n/locales/zh/scan.ts]()
*   [web/frontend/src/i18n/locales/en/sidebar.ts]()
*   [web/frontend/src/i18n/locales/zh/sidebar.ts]()
*   [web/frontend/src/i18n/locales/en/table.ts]()
*   [web/frontend/src/i18n/locales/zh/table.ts]()

## @cyber/* Package Integration

The frontend leverages a set of internal UI packages prefixed with `@cyber/` to maintain a consistent design system and share common functionalities. These packages are defined in the `cyber-ui` submodule.

### Key Packages and Their Roles

*   **`@cyber/theme`**: Provides styling utilities, Tailwind CSS configuration, and theme providers [web/frontend/src/App.tsx:16](). Used for consistent look and feel across components.
*   **`@cyber/ui`**: Contains a library of reusable UI components like `Button`, `Input`, `Select`, `Badge`, `Tooltip`, `Callout`, `EmptyState`, etc. [web/frontend/src/components/ChatPanel.tsx:28]().
*   **`@cyber/viewer`**: Essential for the `ChatPanel`, providing core chat UI components like `AssistantResponse`, `ChatPanel`, `ChatThinking`, `MessageBubble`, and utilities for AOP timeline reduction [web/frontend/src/components/ChatPanel.tsx:34-49]().
*   **`@cyber/cstx`**: Used by `AssetPanel` for displaying and managing SCO nodes in a table format, including the `CSTXTable` and `CstxImportDialog` [web/frontend/src/components/AssetPanel.tsx:6-7]().
*   **`@cyber/cstx-easm`**: Provides TypeScript types and schemas for SCO (Structured Cyber Objects) data models, used throughout the asset and findings panels [web/frontend/src/lib/scan-result.ts:1]().
*   **`@cyber/markdown`**: Used for rendering Markdown content within the chat or other informational displays [web/frontend/src/components/ChatPanel.tsx:31]().
*   **`@cyber/terminal`**: Provides components and utilities for rendering interactive terminal interfaces, used by `AgentTerminal`.
*   **`@cyber/aop`**: Provides types and utilities related to the Agent Operations Protocol, crucial for processing AOP events.
*   **`@cyber/ioa`**: Provides types and utilities related to the Internet of Agents, used by `IOAConsole`.

### Integration

The `tsconfig.json` [web/frontend/tsconfig.json]() file defines path aliases for these packages, allowing them to be imported directly using the `@cyber/` prefix.

```mermaid
graph TD
    FrontendApp[web/frontend/src/App.tsx] --> CyberTheme[@cyber/theme]
    FrontendApp --> CyberUI[@cyber/ui]
    FrontendApp --> ChatPanel[ChatPanel]
    FrontendApp --> AgentPanel[AgentPanel]
    FrontendApp --> AssetPanel[AssetPanel]
    FrontendApp --> FindingsPanel[FindingsPanel]
    FrontendApp --> ConfigPanel[ConfigPanel]
    FrontendApp --> IOAConsole[IOAConsole]

    ChatPanel --> CyberViewer[@cyber/viewer]
    ChatPanel --> CyberAOP[@cyber/aop]
    ChatPanel --> CyberMarkdown[@cyber/markdown]

    AgentPanel --> CyberTerminal[@cyber/terminal]

    AssetPanel --> CyberCSTX[@cyber/cstx]
    AssetPanel --> CyberCSTXEASM[@cyber/cstx-easm]

    FindingsPanel --> CyberCSTXEASM

    IOAConsole --> CyberIOA[@cyber/ioa]

    subgraph CyberPackages [Internal @cyber/* Packages]
        CyberTheme
        CyberUI
        CyberViewer
        CyberCSTX
        CyberCSTXEASM
        CyberMarkdown
        CyberTerminal
        CyberAOP
        CyberIOA
    end
```

Sources:
*   [web/frontend/tsconfig.json]()
*   [web/frontend/src/components/ChatPanel.tsx]()
*   [web/frontend/src/components/AssetPanel.tsx]()
*   [web/frontend/src/components/ConfigPanel.tsx]()
*   [web/frontend/src/components/AgentPanel.tsx]()
*   [web/frontend/src/App.tsx]()
*   [web/frontend/src/lib/scan-result.ts]()
*   [web/frontend/src/viewer/index.ts]()

---

# Page: TUI — Terminal User Interface

# TUI — Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/console/format.go](pkg/console/format.go)
- [pkg/console/model_picker.go](pkg/console/model_picker.go)
- [pkg/console/model_picker_test.go](pkg/console/model_picker_test.go)
- [pkg/console/output_test.go](pkg/console/output_test.go)

</details>



The Terminal User Interface (TUI) provides an interactive console experience for `aiscan`, enabling users to interact with the agent, view output, and control execution directly from their terminal. This page offers a high-level overview of the TUI's components, including the interactive console, output rendering mechanisms, and the run controller. Detailed explanations of each component are provided in linked child pages.

The TUI is designed to offer a rich, interactive experience, displaying agent activity, tool calls, and LLM responses in real-time, along with live status updates and prompt management features.

## AgentConsole and REPL

The `AgentConsole` [pkg/console/console.go:49-76]() is the core component responsible for handling user input and managing the Read-Eval-Print Loop (REPL). It supports various input modes, including a full `readline`-based interactive mode and a fast input mode for non-interactive scenarios. The console integrates with Cobra commands, allowing users to execute slash commands (e.g., `/status`, `/model`, `/provider`, `/compact`, `/eval`) to control the agent's behavior and query its state. Prompt submissions are managed by an `interactiveRunController` [pkg/console/controller.go:30-47](), which handles asynchronous execution and maintains a queue of pending prompts. The console also monitors context usage and implements a 3-stage Ctrl+C signal handling mechanism for graceful interruption.

For details, see [AgentConsole and REPL](#7.1).

Sources:
- [pkg/console/console.go:49-76]()
- [pkg/console/controller.go:30-47]()

## AgentOutput, Rendering, and Live Status

The `AgentOutput` [pkg/console/output.go:99-114]() component is responsible for processing and rendering all agent-generated events to the terminal. It handles AOP (Agent Operations Protocol) events, including tool calls, message deltas, token usage, and turn boundaries. `AgentOutput` supports different output presets (quiet, default, thinking, full) to control the verbosity of the displayed information. It also manages live terminal status animations, stream rendering of LLM responses, and accumulation of message deltas. A prompt inbox preview feature shows upcoming queued prompts. For web-connected sessions, a remote console adapter ensures consistent output rendering.

For details, see [AgentOutput, Rendering, and Live Status](#7.2).

Sources:
- [pkg/console/output.go:99-114]()

## Interactive Run Controller

The `interactiveRunController` [pkg/console/controller.go:30-47]() is a crucial part of the TUI, managing the asynchronous execution of agent runs. It allows for submitting prompts and continuing agent execution, handling the queuing of multiple prompts if the agent is already busy. This controller ensures that agent runs are executed in a FIFO (First-In, First-Out) order and provides mechanisms to stop ongoing runs and clear pending queues. It also integrates with the `AgentOutput` to provide live status updates and manage the display of pending prompts.

The controller's primary responsibilities include:
- **Prompt Submission**: Accepting user prompts and initiating agent runs.
- **Asynchronous Execution**: Running agent tasks in the background without blocking the TUI.
- **Pending Prompt Queue**: Managing a queue of prompts submitted while an agent run is in progress.
- **Run Lifecycle**: Starting, stopping, and signaling the completion of agent runs.
- **Context Usage Monitoring**: Checking the agent's context window usage and signaling when it's nearing capacity.

The following diagram illustrates the high-level interaction between the `AgentConsole`, `interactiveRunController`, and `AgentOutput`.

```mermaid
graph TD
    User["User Input (AgentConsole)"] --> A[/"SubmitPrompt" or "Continue"/]
    A --> B{interactiveRunController}
    B -- "Queues or Starts Run" --> C[Agent.Run()]
    C -- "AOP Events" --> D[AgentOutput]
    D -- "Renders to Terminal" --> Terminal[Terminal Display]
    B -- "Updates Live Status" --> D
    D -- "Live Status Updates" --> Terminal
    B -- "Pending Prompts" --> D
    D -- "Inbox Preview" --> Terminal
```
Sources:
- [pkg/console/controller.go:30-47]()
- [pkg/console/console.go:153-154]()
- [pkg/console/controller.go:56-64]()
- [pkg/console/controller.go:81-99]()
- [pkg/console/controller.go:115-134]()
- [pkg/console/controller.go:153]()
- [pkg/console/controller.go:153]()

## Output Formatting and Live Status Animations

The TUI employs sophisticated output formatting to present information clearly and concisely. This includes:
- **Markdown Rendering**: Agent responses are rendered with markdown support for improved readability [pkg/console/format.go:234-246](). The `renderAgentMarkdown` function [pkg/console/format.go:234-246]() uses `glamour.TermRenderer` to convert markdown to ANSI escape codes for terminal display.
- **Colorization**: Output is colorized to distinguish different types of information, such as agent responses, tool calls, and errors [pkg/console/output.go:101]().
- **Live Status**: A `LiveStatus` [pkg/console/output.go:111]() component provides real-time feedback on the agent's activity, including a "thinking" spinner, "tooling" status during tool execution, and "talking" when the agent is generating a response. It also displays token usage and context window information, formatted by `formatTokenUsage` [pkg/console/format.go:186-197]().
- **Tool Call Previews**: When tools are executed, the TUI provides a preview of the tool's arguments and results, often truncating long outputs for brevity. The `buildToolResultPreview` function [pkg/console/format.go:31-57]() handles this formatting, with specific logic for tools like `fetch`, `read`, `write`, and `bash`.

The `LiveView` [pkg/console/render.go:70-101]() component is responsible for managing the transient status output, including the animated spinner and dynamic status lines. It can render directly to the terminal or delegate to an external inline-composer footer (e.g., for `readline` integration) [pkg/console/render.go:108-116]().

```mermaid
graph TD
    subgraph "AgentOutput (pkg/console/output.go)"
        AO[AgentOutput] --> H[HandleEvent]
        H --> DA{deltaAccumulator}
        H --> LS[LiveStatus]
        H --> SW[StreamWriter]
    end

    subgraph "LiveStatus (pkg/console/live.go)"
        LS --> LV[LiveView]
        LS -- "Status (thinking, tooling, talking)" --> LV
        LS -- "Tool Events" --> LV
        LS -- "Inbox Preview" --> LV
        LS -- "Token Usage (formatTokenUsage)" --> LV
    end

    subgraph "StreamWriter (pkg/console/stream.go)"
        SW -- "Content Deltas" --> Markdown[Markdown Rendering (renderAgentMarkdown)]
        SW -- "Reasoning Deltas" --> Stderr[Stderr (Dimmed)]
        Markdown --> Stdout[Stdout]
    end

    subgraph "LiveView (pkg/console/render.go)"
        LV -- "Animated Frames" --> Terminal[Terminal Display]
        LV -- "Status Sink (Readline)" --> Readline[Readline Composer]
    end

    Terminal --> User
    Readline --> User
```
Sources:
- [pkg/console/format.go:234-246]()
- [pkg/console/output.go:101]()
- [pkg/console/output.go:111]()
- [pkg/console/format.go:186-197]()
- [pkg/console/format.go:31-57]()
- [pkg/console/render.go:70-101]()
- [pkg/console/render.go:108-116]()

---

# Page: AgentConsole and REPL

# 7.1. AgentConsole and REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompt/prompt.go](agent/prompt/prompt.go)
- [agent/prompt/prompt_test.go](agent/prompt/prompt_test.go)
- [cmd/aiscan/modes.go](cmd/aiscan/modes.go)
- [cmd/aiscan/modes_test.go](cmd/aiscan/modes_test.go)
- [pkg/console/format.go](pkg/console/format.go)
- [pkg/console/local_repl.go](pkg/console/local_repl.go)
- [pkg/console/model_picker.go](pkg/console/model_picker.go)
- [pkg/console/model_picker_test.go](pkg/console/model_picker_test.go)
- [pkg/console/output_test.go](pkg/console/output_test.go)
- [pkg/console/remote_repl.go](pkg/console/remote_repl.go)
- [pkg/exts/okf/extension.go](pkg/exts/okf/extension.go)
- [pkg/exts/prompt/defaults.go](pkg/exts/prompt/defaults.go)
- [pkg/exts/prompt/extension_test.go](pkg/exts/prompt/extension_test.go)
- [pkg/exts/scanner/prompt_cyber.go](pkg/exts/scanner/prompt_cyber.go)
- [pkg/exts/scanner/prompt_cyber_test.go](pkg/exts/scanner/prompt_cyber_test.go)
- [pkg/host/host.go](pkg/host/host.go)
- [pkg/host/host_test.go](pkg/host/host_test.go)
- [pkg/host/lifecycle_test.go](pkg/host/lifecycle_test.go)
- [tools/scan/prompt.go](tools/scan/prompt.go)

</details>



The `AgentConsole` provides an interactive Read-Eval-Print Loop (REPL) for interacting with the AI agent. It handles user input, dispatches commands, manages the agent's execution, and displays output. This page details its initialization, input modes, command routing, asynchronous execution, and signal handling.

## AgentConsole Initialization

The `AgentConsole` is initialized via `NewAgentConsole` or `NewAgentConsoleWithTerminal` [pkg/console/local_repl.go:39](). It sets up the terminal, output writers, and the `console.Console` instance from the `github.com/chainreactors/tui/console` library.

Key aspects of initialization include:
*   **Terminal Setup**: It determines if the console is running in an interactive terminal (`rlterm.Local()` [pkg/console/local_repl.go:39]()) or a non-interactive stream (`rlterm.Stream` [pkg/console/local_repl.go:39]()).
*   **Output Handling**: An `AgentOutput` instance is created to manage how agent responses and system messages are displayed. This can be configured for interactive (readline) or static (non-interactive) modes [pkg/console/local_repl.go:39]().
*   **Readline Configuration**: The `configureAgentReadline` function [pkg/console/local_repl.go:39]() sets up various readline behaviors like autocompletion, history, and keybindings [pkg/console/local_repl.go:39]().
*   **Menu and Prompt**: A `console.Menu` is created, and its primary prompt function is set to `agentComposerPrompt` [pkg/console/local_repl.go:39](), which dynamically includes live status information.
*   **Interactive Run Controller**: An `interactiveRunController` is instantiated to manage asynchronous agent runs and their lifecycle [pkg/console/local_repl.go:39]().

```mermaid
graph TD
    A[NewAgentConsole / NewAgentConsoleWithTerminal] --> B{Is Terminal?}
    B -- Yes --> C[rlterm.Local()]
    B -- No --> D[rlterm.Stream()]
    C --> E[console.NewWithTerminal]
    D --> E
    E --> F[configureAgentReadline]
    E --> G[NewAgentOutput / NewAgentOutputWithWriters]
    G --> H[Set readline mode if interactive]
    E --> I[console.Menu]
    I --> J[Set agentComposerPrompt]
    J --> K[newInteractiveRunController]
    K --> L[Configure Keybindings]
    L --> M[AgentConsole Instance]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: AgentConsole Initialization Flow**
Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39]()

## Readline vs. Fast Input Modes

The `AgentConsole` supports two primary input modes:

1.  **Readline Mode**: This is the default for interactive terminals. It uses `github.com/chainreactors/tui/readline` for advanced features like command history, autocompletion, and dynamic prompt updates. The `readlineConsoleBridge` [pkg/console/local_repl.go:39]() acts as an intermediary, allowing asynchronous agent output to refresh the prompt without interfering with the input buffer.
2.  **Fast Input Mode (Non-interactive)**: For non-interactive environments (e.g., when piping input or running in a web context), a simpler `rlterm.Stream` [pkg/console/local_repl.go:39]() is used. This mode bypasses readline's interactive features, providing direct input/output streams.

A critical step in interactive mode is `resetTerminalInputModes` [pkg/console/local_repl.go:39](), which sends ANSI escape sequences to reset potentially problematic terminal input modes that could interfere with readline.

Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39]()

## Slash Command Routing

The `AgentConsole` interprets user input, distinguishing between natural language prompts and special "slash commands" (e.g., `/status`, `/model`). These commands are handled internally by `cobra.Command` instances [pkg/console/local_repl.go:39]().

The `rootCommand` function [pkg/console/local_repl.go:39]() defines the top-level Cobra command, which then registers subcommands for various functionalities.

```mermaid
graph TD
    A[User Input] --> B{Starts with '/'?}
    B -- Yes --> C[Parse as Slash Command]
    C --> D[Cobra Command Dispatch]
    D -- "/status" --> E["Display StatusInfo"]
    D -- "/model" --> F["Change/List Models"]
    D -- "/provider" --> G["Change/List Providers"]
    D -- "/compact" --> H["Compact Agent Context"]
    D -- "/eval" --> I["Set Evaluation Criteria"]
    D -- "/exit" --> J["Exit Console"]
    D -- "/help" --> K["Display Help"]
    D -- "/skill:<name>" --> L["Invoke Skill"]
    B -- No --> M[Submit as Agent Prompt]
```
**Diagram: Slash Command Routing**
Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39]()

### Cobra Command Integration

The `AgentConsole` leverages `spf13/cobra` for defining and dispatching its internal commands. Each slash command corresponds to a Cobra subcommand.

Example commands and their functions:

*   `/status`: Displays `StatusInfo` [pkg/console/local_repl.go:39]() about the current agent session, including provider, model, mode, task status, IOA connection, and active skills.
*   `/model`: Allows listing available models or switching the active model. This often involves a `modelPicker` [pkg/console/model_picker.go:41]() for interactive selection.
*   `/provider`: Similar to `/model`, but for switching LLM providers.
*   `/compact`: Triggers the agent to compact its conversation history to manage context window usage.
*   `/eval [criteria]`: Sets or clears evaluation criteria for agent responses.
*   `/exit`: Terminates the console.
*   `/help`: Displays a list of available commands.
*   `/skill:<name> [args]`: Invokes a specific skill defined in the `skills.Store` [pkg/console/local_repl.go:39]().

Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/model_picker.go:41]()

## Prompt Submission and `interactiveRunController`

When a user enters a natural language prompt (or a slash command that results in an agent prompt), it's submitted to the `interactiveRunController` [pkg/console/local_repl.go:39]().

The `interactiveRunController` [pkg/console/local_repl.go:30]() is responsible for:
*   **Asynchronous Execution**: It runs agent tasks in a separate goroutine, preventing the UI from blocking [pkg/console/local_repl.go:39]().
*   **Pending Prompt Queue**: If an agent run is already in progress, new prompts are added to a `pending` queue [pkg/console/local_repl.go:39](). These queued prompts are executed in FIFO order once the current run completes [pkg/console/local_repl.go:39]().
*   **Context Management**: It monitors the agent's context window usage and can trigger compaction if the context approaches its limit [pkg/console/local_repl.go:39]().
*   **Evaluation**: If evaluation criteria are set (via `/eval`), the controller wraps the agent's `Run` call with `evaluator.RunWithEval` [pkg/console/local_repl.go:39]().

```mermaid
graph TD
    A[User Input] --> B{Is Agent Running?}
    B -- Yes --> C[Add to Pending Queue]
    C --> D[Update Live Status with Inbox]
    B -- No --> E[Start New Agent Run]
    E --> F[Agent.Run / Evaluator.RunWithEval]
    F --> G[AgentOutput.Start / Final / Error / Stopped]
    G --> H[Check Context Usage]
    H --> I{Context Near Limit?}
    I -- Yes --> J[Set Compact Flags]
    G --> K[Run Finished]
    K --> L[Drain Pending Queue]
    L -- If Empty --> M[Controller Idle]
    L -- If Not Empty --> E
```
**Diagram: Prompt Submission and Interactive Run Controller**
Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:30](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39]()

## Context Usage Monitoring

The `interactiveRunController` actively monitors the agent's context window. After each agent run, `checkContextUsage` [pkg/console/local_repl.go:39]() is called. If the `result.ContextTokens` [pkg/console/local_repl.go:39]() exceeds 80% of the `contextWindow` [pkg/console/local_repl.go:39](), the controller records this, which can inform the agent or UI about the need for compaction.

Sources: [pkg/console/local_repl.go:39]()

## Signal Handling (3-stage Ctrl+C)

The `AgentConsole` implements a robust 3-stage Ctrl+C (SIGINT) handling mechanism [pkg/console/local_repl.go:39]():

1.  **First Ctrl+C**: If an agent run is active, it attempts to interrupt the current run (`InterruptCurrentRun` [pkg/console/local_repl.go:39]()). If successful, a hint is displayed to press Ctrl+C again to exit.
2.  **Second Ctrl+C**: If the agent run was interrupted and Ctrl+C is pressed again within a short timeout (5 seconds), the console exits gracefully.
3.  **Third Ctrl+C (or first if idle)**: If no agent run is active, or if the timeout for the second Ctrl+C expires, the first Ctrl+C clears the current readline input and displays a hint to press Ctrl+C again to exit. A subsequent Ctrl+C within 3 seconds triggers a `forceExit` [pkg/console/local_repl.go:39]().

This staged approach prevents accidental exits while providing a clear path to terminate the application.

Sources: [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39](), [pkg/console/local_repl.go:39]()

---

# Page: AgentOutput, Rendering, and Live Status

# AgentOutput, Rendering, and Live Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audit/README.md](audit/README.md)
- [audit/internal/app/app.go](audit/internal/app/app.go)
- [audit/internal/app/lifecycle_test.go](audit/internal/app/lifecycle_test.go)
- [audit/internal/app/output_contract_test.go](audit/internal/app/output_contract_test.go)
- [audit/internal/app/preflight_test.go](audit/internal/app/preflight_test.go)
- [audit/internal/app/startup_output_test.go](audit/internal/app/startup_output_test.go)
- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/aiscan/agent_transport.go](cmd/aiscan/agent_transport.go)
- [cmd/aiscan/mode_profile.go](cmd/aiscan/mode_profile.go)
- [pkg/config/tool_runtime_test.go](pkg/config/tool_runtime_test.go)
- [pkg/console/format.go](pkg/console/format.go)
- [pkg/console/machine_output.go](pkg/console/machine_output.go)
- [pkg/console/machine_output_test.go](pkg/console/machine_output_test.go)
- [pkg/console/model_picker.go](pkg/console/model_picker.go)
- [pkg/console/model_picker_test.go](pkg/console/model_picker_test.go)
- [pkg/console/output_test.go](pkg/console/output_test.go)
- [pkg/console/task.go](pkg/console/task.go)

</details>



This page details the `AgentOutput` component within the `pkg/console` package, focusing on how it handles Agent Operations Protocol (AOP) events, renders agent responses, manages output verbosity, and provides live status updates in the terminal. It covers the mechanisms for processing tool calls, message deltas, token usage, and turn boundaries, as well as the different output presets and the live terminal status animations. The page also touches upon stream rendering, delta accumulation, prompt inbox preview, and the remote console adapter for web-connected sessions.

## AgentOutput Core Functionality

The `AgentOutput` struct [pkg/console/output.go:46-79]() is the central component for managing and rendering agent output in the terminal user interface. It acts as an event handler for AOP events, translating them into human-readable output based on configured verbosity and rendering modes.

### Initialization and Configuration

An `AgentOutput` instance is created using `NewAgentOutput` [pkg/console/output.go:81-86]() or `NewAgentOutputWithWriters` [pkg/console/output.go:94-96](). During initialization, it configures:
*   **Coloring**: Based on `NoColor` option and terminal capabilities [pkg/console/output.go:137]().
*   **Debugging**: Controlled by the `Debug` option [pkg/console/output.go:126]().
*   **Verbosity**: Determined by the `OutputPolicy` [pkg/console/output.go:132-135](), which can be `Quiet`, `Default`, `Thinking`, or `Full`.
*   **StreamWriter**: An internal component (`StreamWriter` [pkg/console/stream.go:10-40]()) responsible for token-by-token content streaming and markdown buffering.
*   **LiveStatus**: Manages transient status output and animations [pkg/console/output.go:149-150]().

```mermaid
graph TD
    A[NewAgentOutput / NewAgentOutputWithWriters] --> B{Option Config}
    B -- NoColor --> C{Color Enabled?}
    B -- Debug --> D[Debug Flag]
    B -- RenderMode --> E[Resolve RenderMode]
    B -- OutputPolicy --> F[Resolve OutputPolicy]
    C -- Yes --> G[output.NewColor(true)]
    C -- No --> H[output.NewColor(false)]
    G & H --> I[AgentOutput.color]
    D --> J[AgentOutput.debug]
    F --> K[AgentOutput.policy]
    F --> L[AgentOutput.verbosity]
    E --> M[AgentOutput.mode]
    I & J & K & L & M --> N[NewStreamWriter]
    N --> O[AgentOutput.stream]
    O --> P[NewLiveStatus]
    P --> Q[AgentOutput.live]
```
**Diagram: AgentOutput Initialization Flow**
Sources: [pkg/console/output.go:81-156]()

### AOP Event Handling

The `AgentOutput` processes AOP events via the `HandleEvent` method [pkg/console/output.go:290-291](). This method dispatches events to specific handlers based on their payload type:
*   `TurnStarted`: Resets live status and starts the thinking spinner [pkg/console/output.go:300-301]().
*   `TurnEnded`: Records context token usage and stops the live status [pkg/console/output.go:302-303]().
*   `MessageDelta`: Accumulates content and reasoning deltas, and updates the live status [pkg/console/output.go:304-305]().
*   `Message`: Handles complete messages, flushing any pending deltas [pkg/console/output.go:306-307]().
*   `ToolCall`: Starts a new tool execution entry in the live status [pkg/console/output.go:308-309]().
*   `ToolResult`: Updates the tool execution status, marking it as done or error [pkg/console/output.go:310-311]().
*   `Usage`: Updates token usage statistics for the current turn [pkg/console/output.go:312-313]().
*   `EvalRound`: Shows the current evaluation round in the live status [pkg/console/output.go:314-315]().

```mermaid
graph TD
    A[HandleEvent(event *aop.Event)] --> B{Event Type?}
    B -- TurnStarted --> C[handleTurnStarted]
    B -- TurnEnded --> D[handleTurnEnded]
    B -- MessageDelta --> E[handleMessageDelta]
    B -- Message --> F[handleMessage]
    B -- ToolCall --> G[handleToolCall]
    B -- ToolResult --> H[handleToolResult]
    B -- Usage --> I[handleUsage]
    B -- EvalRound --> J[handleEvalRound]

    C --> K[live.BeginTurn]
    D --> L[live.FinishTurn]
    E --> M[deltaAccumulator]
    M --> N[stream.Delta]
    N --> O[live.NoteDelta]
    F --> P[stream.Flush]
    P --> Q[stream.NewTurn]
    G --> R[live.StartTool]
    H --> S[live.UpdateTool]
    I --> T[live.SetTurnUsage]
    J --> U[live.ShowEvalRound]
```
**Diagram: AOP Event Handling in AgentOutput**
Sources: [pkg/console/output.go:290-315]()

### Output Presets and Verbosity

`AgentOutput` supports different output presets, controlling the level of detail displayed:
*   **Quiet (0)**: Minimal output, primarily agent responses.
*   **Default (1)**: Standard output, including agent responses and basic tool information.
*   **Thinking (2)**: Shows agent's internal reasoning and more detailed tool output.
*   **Full (3)**: All available information, including debug details.

The `SetVerbosity` [pkg/console/output.go:195-202]() and `CycleOutputPreset` [pkg/console/output.go:204-216]() methods allow dynamic adjustment of the output level. The `outputPolicyLevel` function [pkg/console/output.go:135]() maps the `cfg.OutputPolicy` to an integer verbosity level.

## Live Status and Animations

The `LiveStatus` struct [pkg/console/live.go:34-76]() manages the transient status line displayed in the terminal, providing real-time feedback on agent activity.

### LiveView and Animation

`LiveStatus` uses a `LiveView` [pkg/console/render.go:87-116]() to render animated status lines.
*   `LiveView` handles cursor control sequences (`syncBegin`, `syncEnd`, `eraseLine`, `carriage`, `cursorUp` [pkg/console/render.go:43-48]()) to redraw the status line without affecting scrollback.
*   It uses a spinner (`bspinner.Dot` [pkg/console/render.go:80]()) to indicate ongoing activity.
*   The `tick` goroutine [pkg/console/render.go:187-207]() updates the spinner frame at a fixed interval (e.g., `readlineFooterInterval` [pkg/console/render.go:81]()).

### Status Indicators

The `LiveStatus` displays various indicators:
*   **Status**: `thinking`, `tooling`, `talking` [pkg/console/live.go:15-17]().
*   **Note**: Additional context, e.g., "eval · round 1" [pkg/console/live.go:178]().
*   **Tool Calls**: Lists active tool executions with their names, arguments, and results [pkg/console/live.go:23-32]().
*   **Token Usage**: Shows input, output, and total tokens, along with cache hit ratio [pkg/console/format.go:217-228]().
*   **Context Window**: Displays current context token usage against the model's context window [pkg/console/live.go:44-45]().
*   **Inbox Preview**: Shows a truncated list of pending prompts [pkg/console/live.go:161-171]().

```mermaid
graph TD
    A[LiveStatus] --> B[LiveView]
    B -- Updates --> C[Terminal Output]
    A -- Status (thinking, tooling, talking) --> B
    A -- Note (e.g., eval round) --> B
    A -- Tool Calls (name, args, result) --> B
    A -- Token Usage (input, output, cache) --> B
    A -- Context Window (current/max) --> B
    A -- Inbox Preview (pending prompts) --> B
    B -- Animation Frames --> C
    B -- Cursor Control --> C
```
**Diagram: Live Status Components and Rendering**
Sources: [pkg/console/live.go:34-76](), [pkg/console/render.go:87-116]()

## Stream Rendering and Delta Accumulation

The `StreamWriter` [pkg/console/stream.go:10-40]() is responsible for incrementally rendering agent responses.
*   It buffers markdown content and flushes it paragraph by paragraph [pkg/console/stream.go:91-95]().
*   Reasoning deltas are streamed directly to `stderr` in a dimmed color [pkg/console/stream.go:58-68]().
*   The `deltaAccumulator` [pkg/console/output.go:41-44]() struct helps join `MessageDelta` fragments into complete content and reasoning strings before being passed to the `StreamWriter`.

### Markdown Rendering

When markdown rendering is enabled (`stream.markdown` [pkg/console/stream.go:19]()), the `StreamWriter` uses `renderAgentMarkdown` [pkg/console/stream.go:192]() to convert markdown to ANSI-formatted text before printing. This ensures proper formatting of agent responses in the terminal.

## Prompt Inbox Preview

The `AgentConsole` maintains a queue of pending prompts (`pending` field in `interactiveRunController` [pkg/console/controller.go:41]()). When the agent is busy, new prompts are added to this queue. The `AgentOutput` displays a preview of these pending prompts in the live status line using `SetInbox` [pkg/console/live.go:161-171](). This provides users with feedback on what the agent will process next. The `pendingDisplayTexts` function [pkg/console/controller.go:153]() extracts user-facing previews from the pending runs.

## Remote Console Adapter

The `pkg/console/remote_console.go` file provides functionality for adapting the TUI console for remote or web-connected sessions.
*   `RunRemoteAgentConsoleWithControl` [pkg/console/remote_console.go:23-29]() adapts a byte-stream terminal, ensuring event rendering is scoped to the attached agent session.
*   `subscribeAgentOutput` [pkg/console/remote_console.go:45-60]() filters AOP events by session ID, preventing a remote REPL from rendering events from other sessions or sub-agents.
*   The `remoteTerminalWriter` [pkg/console/remote_console.go:72-78]() ensures proper newline handling (`\r\n`) for remote terminals.

This mechanism allows the web UI to connect to an agent and receive the same rich, live-updating output as a local terminal session, by forwarding AOP events and adapting terminal control sequences. The `docs/mechanisms.md` document mentions "Typed broker reliability grading" [docs/mechanisms.md:23-32]() which ensures that critical events (like `TurnEnded`) are not dropped even when the live buffer is full, maintaining UI consistency for remote sessions.

Sources:
*   [pkg/console/console.go:49-76]()
*   [pkg/console/output.go:41-79]()
*   [pkg/console/output.go:81-86]()
*   [pkg/console/output.go:94-96]()
*   [pkg/console/output.go:120-156]()
*   [pkg/console/output.go:195-202]()
*   [pkg/console/output.go:204-216]()
*   [pkg/console/output.go:290-315]()
*   [pkg/console/output_test.go:154-187]()
*   [pkg/console/controller.go:41]()
*   [pkg/console/controller.go:153]()
*   [pkg/console/live.go:15-17]()
*   [pkg/console/live.go:23-32]()
*   [pkg/console/live.go:34-76]()
*   [pkg/console/live.go:44-45]()
*   [pkg/console/live.go:161-171]()
*   [pkg/console/live.go:178]()
*   [pkg/console/render.go:43-48]()
*   [pkg/console/render.go:80]()
*   [pkg/console/render.go:81]()
*   [pkg/console/render.go:87-116]()
*   [pkg/console/render.go:187-207]()
*   [pkg/console/stream.go:10-40]()
*   [pkg/console/stream.go:19]()
*   [pkg/console/stream.go:58-68]()
*   [pkg/console/stream.go:91-95]()
*   [pkg/console/stream.go:192]()
*   [pkg/console/format.go:217-228]()
*   [pkg/console/remote_console.go:23-29]()
*   [pkg/console/remote_console.go:45-60]()
*   [pkg/console/remote_console.go:72-78]()
*   [docs/mechanisms.md:23-32]()

---

# Page: IOA — Internet of Agents

# IOA — Internet of Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/embed_test.go](agent/skills/embed_test.go)
- [cmd/aiscan/ioa_composition.go](cmd/aiscan/ioa_composition.go)
- [docs/README.md](docs/README.md)
- [docs/architecture/composition.md](docs/architecture/composition.md)
- [docs/architecture/context.md](docs/architecture/context.md)
- [docs/architecture/execution.md](docs/architecture/execution.md)
- [docs/ioa.md](docs/ioa.md)
- [docs/user/knowledge.md](docs/user/knowledge.md)
- [docs/user/tools.md](docs/user/tools.md)
- [pkg/exts/ioa/client/declare.go](pkg/exts/ioa/client/declare.go)
- [pkg/exts/ioa/client/declare_test.go](pkg/exts/ioa/client/declare_test.go)
- [pkg/exts/ioa/client/options.go](pkg/exts/ioa/client/options.go)
- [pkg/exts/ioa/client/options_test.go](pkg/exts/ioa/client/options_test.go)
- [pkg/exts/ioa/client/view.go](pkg/exts/ioa/client/view.go)
- [pkg/exts/ioa/server/declare.go](pkg/exts/ioa/server/declare.go)

</details>





The Internet of Agents (IOA) is `aiscan`'s distributed multi-agent collaboration framework. It enables multiple `aiscan` instances to work together as autonomous agents, coordinating through shared message spaces. This page provides a high-level overview of the IOA server, spaces, nodes, messages, task routing, and the worker lifecycle. Detailed explanations of each component and their interactions are provided in the linked child pages.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [IOA Server, Spaces, and Message Routing](#8.1) — Covers the IOA HTTP server (ioa serve), Space data model, Node registration, SwarmMessage structure, Ref-based routing (refs.nodes, refs.messages), task dispatch, SSE polling, heartbeat mechanism, and peer messaging patterns.
- [IOA Worker Nodes and Multi-Agent Collaboration](#8.2) — Covers IOA worker lifecycle (join → poll → execute → report), multi-worker collaboration patterns, IOA tool commands (space/send/read), IOA safety mechanisms, subagent handoff, and integration with the agent loop for autonomous task execution.

## Overview of IOA

The IOA framework facilitates collaboration among multiple `aiscan` agents. At its core, the IOA system consists of a central IOA server and various worker nodes. The server acts as a message bus, while the intelligence and decision-making reside within the LLM agents running on each node. This architecture allows agents to exchange intelligence, assign tasks, and report results in a coordinated manner.

Sources: [docs/ioa.md:17-18]()

### Core Concepts

The IOA framework is built around several core concepts:

-   **Space**: A collaborative environment, similar to a chatroom, where agents exchange messages. A single penetration test or target network can be represented as a Space.
-   **Node**: An autonomous worker registered with the IOA server. Each `aiscan agent --ioa-url <url>` instance operates as a Node, equipped with its own LLM agent and toolset.
-   **Message**: The fundamental unit of communication within a Space, structured as a `SwarmMessage`. Messages can represent task assignments, intelligence sharing, result reports, or coordination instructions.
-   **Ref**: A mechanism for message routing and threading. `refs.nodes` enables directed messages to specific nodes, while `refs.messages` establishes conversational threads.
-   **Task**: A message explicitly marked as a task, which a receiving Node will automatically execute using its agent.

Sources: [docs/ioa.md:44-52]()

### Architecture Diagram

```mermaid
graph TD
    subgraph "IOA Server (HTTP API + SSE + SQLite)"
        Space["Space: case-1"]
    end

    Space -- "SSE + Poll" --- NodeA["Node: scanner-1 (LLM Agent, gogo, zombie)"]
    Space -- "SSE + Poll" --- NodeB["Node: recon-1 (LLM Agent, spray, neutron)"]

    NodeA -- "ioa send" --> Space
    NodeB -- "ioa send" --> Space

    Space -- "Task Routing (refs.nodes, refs.messages)" --> NodeA
    Space -- "Task Routing (refs.nodes, refs.messages)" --> NodeB

    NodeA -- "Task Execution" --> AgentA["LLM Agent (scanner-1)"]
    NodeB -- "Task Execution" --> AgentB["LLM Agent (recon-1)"]

    AgentA -- "Tool Calls (gogo, zombie)" --> ToolsA["Tools"]
    AgentB -- "Tool Calls (spray, neutron)" --> ToolsB["Tools"]

    ToolsA -- "Results" --> AgentA
    ToolsB -- "Results" --> AgentB

    AgentA -- "ioa send (Report)" --> Space
    AgentB -- "ioa send (Report)" --> Space

    style Space fill:#fff,stroke:#333,stroke-width:2px
    style NodeA fill:#f9f,stroke:#333,stroke-width:2px
    style NodeB fill:#f9f,stroke:#333,stroke-width:2px
    style AgentA fill:#ccf,stroke:#333,stroke-width:2px
    style AgentB fill:#ccf,stroke:#333,stroke-width:2px
    style ToolsA fill:#cfc,stroke:#333,stroke-width:2px
    style ToolsB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: IOA Architecture Overview
Sources: [docs/ioa.md:17-18]()

## IOA Server, Spaces, and Message Routing

The IOA server is a lightweight HTTP server that manages communication between agents. It provides the infrastructure for creating and managing `Space`s, handling `Node` registrations, and routing `SwarmMessage`s. The server itself is stateless in terms of intelligence; all decision-making logic resides within the LLM agents on the nodes. The `ioa serve` command starts this server [docs/ioa.md:17]().

For details, see [IOA Server, Spaces, and Message Routing](#8.1).

Sources: [docs/ioa.md:17](), [pkg/exts/ioa/server/declare.go:1-17]()

## IOA Worker Nodes and Multi-Agent Collaboration

An `aiscan` instance can operate as an IOA worker node by connecting to an IOA server using the `--ioa-url` flag [docs/ioa.md:17](). These nodes register their capabilities and continuously poll the server for new messages and tasks. Upon receiving a task, the node's LLM agent executes it using its available toolset and reports the results back to the shared space. The framework supports various collaboration patterns, from manual task assignment to automated coordination via heartbeat mechanisms.

For details, see [IOA Worker Nodes and Multi-Agent Collaboration](#8.2).

Sources: [docs/ioa.md:17](), [pkg/exts/ioa/client/options.go:18-23]()

## IOA Tool Commands

When an agent connects to the IOA server, a set of specialized `ioa` tool commands become available to its LLM. These commands allow the agent to interact with the IOA system, enabling it to send messages, read messages, and manage spaces.

```mermaid
graph TD
    Agent["LLM Agent"] --> ioa_send["ioa send"]
    Agent --> ioa_read["ioa read"]
    Agent --> ioa_space["ioa space"]
    Agent --> inbox_wait["inbox_wait"]

    ioa_send -- "Send SwarmMessage" --> IOServer["IOA Server"]
    ioa_read -- "Read SwarmMessage" --> IOServer
    ioa_space -- "Switch Space" --> IOServer
    inbox_wait -- "Wait for new messages" --> IOServer

    style Agent fill:#ccf,stroke:#333,stroke-width:2px
    style ioa_send fill:#cfc,stroke:#333,stroke-width:2px
    style ioa_read fill:#cfc,stroke:#333,stroke-width:2px
    style ioa_space fill:#cfc,stroke:#333,stroke-width:2px
    style inbox_wait fill:#cfc,stroke:#333,stroke-width:2px
    style IOServer fill:#fff,stroke:#333,stroke-width:2px
```
Title: IOA Tool Commands for LLM Agents
Sources: [docs/ioa.md:8-13]()

The `ioa` pseudo-command provides subcommands like `send`, `read`, and `space` for agent coordination. For example, `ioa send <session-id-or-name> "消息"` allows an agent to broadcast messages or direct them to specific nodes using `--ref-nodes <node_id>` [docs/ioa.md:9](). The `inbox_wait` tool allows an agent to wait for new messages without polling [docs/ioa.md:11]().

Sources: [docs/ioa.md:8-13](), [docs/ioa.md:47-48]()

## Heartbeat Mechanism

The IOA client extension includes a connection test function `testConnection` [pkg/exts/ioa/client/declare.go:40-94]() which can be used to verify connectivity and registration with the IOA server. This mechanism ensures that the client can successfully register and list spaces, acting as a form of heartbeat.

Sources: [pkg/exts/ioa/client/declare.go:40-94]()

## Peer Messaging

When an IOA worker is busy executing a task, non-task messages from other nodes are injected into its current agent context. This allows agents to receive real-time intelligence and adjust their behavior dynamically without interrupting their ongoing work. The `ioa send` command can be used with `--ref-messages <message-id>` to reply and associate records, establishing conversational threads [docs/ioa.md:10]().

Sources: [docs/ioa.md:10]()

---

# Page: IOA Server, Spaces, and Message Routing

# IOA Server, Spaces, and Message Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/embed_test.go](agent/skills/embed_test.go)
- [cmd/aiscan/ioa_composition.go](cmd/aiscan/ioa_composition.go)
- [docs/README.md](docs/README.md)
- [docs/architecture/composition.md](docs/architecture/composition.md)
- [docs/architecture/context.md](docs/architecture/context.md)
- [docs/architecture/execution.md](docs/architecture/execution.md)
- [docs/ioa.md](docs/ioa.md)
- [docs/user/knowledge.md](docs/user/knowledge.md)
- [docs/user/tools.md](docs/user/tools.md)
- [pkg/exts/ioa/client/declare.go](pkg/exts/ioa/client/declare.go)
- [pkg/exts/ioa/client/declare_test.go](pkg/exts/ioa/client/declare_test.go)
- [pkg/exts/ioa/client/options.go](pkg/exts/ioa/client/options.go)
- [pkg/exts/ioa/client/options_test.go](pkg/exts/ioa/client/options_test.go)
- [pkg/exts/ioa/client/view.go](pkg/exts/ioa/client/view.go)
- [pkg/exts/ioa/server/declare.go](pkg/exts/ioa/server/declare.go)

</details>



This page details the Internet of Agents (IOA) framework, focusing on the IOA HTTP server, the core data models (Space, Node, SwarmMessage), message routing mechanisms, task dispatch, and communication patterns. It covers how `aiscan` instances collaborate as agents within a shared environment.

## IOA Server Overview

The IOA server is a lightweight HTTP server that acts as a message bus for `aiscan` instances to coordinate [docs/ioa.md:17-19](). It does not make decisions; all intelligence resides within the LLM agents running on the nodes [docs/ioa.md:63-64](). The server provides an HTTP API for managing spaces, nodes, and messages, and uses Server-Sent Events (SSE) for real-time message delivery. Data is persisted using SQLite [docs/ioa.md:130-131]().

The `aiscan ioa serve` command starts the standalone IOA server [docs/ioa.md:17-17](). The server extension (`pkg/exts/ioa/server`) is responsible for providing the `Server()` capability, which includes the Store, Service, authentication, and HTTP/SSE handling [docs/ioa.md:24-25]().

### IOA Console (Web UI)

The web frontend includes an `IOAConsole` component [web/frontend/src/components/IOAConsole.tsx:35-35]() that provides a visual interface for monitoring and interacting with the IOA server. It fetches an `IOAOverview` [web/frontend/src/components/IOAConsole.tsx:37-37]() which includes lists of nodes, spaces, and messages. The console uses polling to refresh its state [web/frontend/src/components/IOAConsole.tsx:72-72]().

**Diagram: IOA Server and Web Console Interaction**
```mermaid
graph TD
    subgraph "AIScan Web Frontend"
        IOAConsole[("IOAConsole Component")]
        PollingLoop(Polling Loop)
        getIOAOverview(getIOAOverview API Call)
    end

    subgraph "AIScan Backend (ioa serve)"
        HTTPServer(HTTP Server)
        SQLiteDB(SQLite Database)
    end

    IOAConsole -- "Triggers refresh()" --> PollingLoop
    PollingLoop -- "Every 3s" --> getIOAOverview
    getIOAOverview -- "HTTP Request" --> HTTPServer
    HTTPServer -- "Reads/Writes" --> SQLiteDB
    HTTPServer -- "Returns IOAOverview" --> getIOAOverview
    getIOAOverview -- "Updates State" --> IOAConsole
```
Sources:
- [web/frontend/src/components/IOAConsole.tsx:35-35]()
- [web/frontend/src/components/IOAConsole.tsx:37-37]()
- [web/frontend/src/components/IOAConsole.tsx:72-72]()
- [docs/ioa.md:130-131]()
- [docs/ioa.md:63-64]()

## Space Data Model

A `Space` is a container for messages, analogous to a chat room, representing a single collaborative task or penetration test [docs/ioa.md:102-102](). All participating nodes within a space exchange messages there. The default space is named "default" [pkg/exts/ioa/client/options.go:16-16]().

**Diagram: Space and Node Relationship**
```mermaid
erDiagram
    Space {
        string id PK
        string name
        string description
    }
    Node {
        string id PK
        string space_id FK
        string client
        string hostname
        string capabilities JSON
        string name
        string description
        string tags JSON
    }
    Message {
        string id PK
        string space_id FK
        string sender_node_id FK
        string content
        string content_type
        json refs
        json metadata
        bool is_task
        timestamp created_at
    }

    Space ||--o{ Node : "contains"
    Space ||--o{ Message : "contains"
    Node ||--o{ Message : "sends"
```
Sources:
- [docs/ioa.md:102-102]()
- [pkg/exts/ioa/client/options.go:16-16]()

## Node Registration

A `Node` is an autonomous worker registered with the IOA Server. Each `aiscan agent --ioa-url <url>` instance registers as a node, bringing its own LLM agent and toolset [docs/ioa.md:17-19](). During registration, a node publishes its profile, including its name, intent, skills, and hostname, allowing other nodes to understand its capabilities [docs/ioa.md:125-126]().

Node metadata includes:
- `client`: The client type (e.g., "cyber") [pkg/exts/ioa/client/options.go:87-87]()
- `hostname`: The hostname of the machine running the node
- `capabilities`: A list of tools or skills the node possesses (e.g., "scan", "gogo", "spray")

Each node executes only one task at a time, with others queued.

## SwarmMessage Structure

`Message` is the communication unit within a `Space`. The `SwarmMessage` structure is defined in the `ioa/protocols` package.

Key fields of a `SwarmMessage` include:
- `content`: The primary message text, which can be a natural language task description or a result [docs/ioa.md:53-55](). For raw sends, this must be a JSON object with a `"content"` key [docs/ioa.md:53-55]().
- `refs`: A JSON object containing references for routing and threading [docs/ioa.md:53-55]().

## Ref-based Routing (`refs.nodes`, `refs.messages`)

`Ref` (reference) is central to message routing and threading [docs/ioa.md:53-55]().

- `refs.nodes`: Used for directed messaging. Messages can be sent to specific nodes using `--ref-nodes <node_id>` [docs/ioa.md:48-48]().
- `refs.messages`: Establishes conversational threads by referencing prior messages using `--ref-messages <message-id>` [docs/ioa.md:10-10]().

**Diagram: Message Routing Logic**
```mermaid
flowchart TD
    A[Message Arrives at IOA Server] --> B{Is refs.nodes specified?}
    B -- Yes --> C[Route to specific Node(s)]
    B -- No --> D[Broadcast to all Nodes in Space]

    C --> E[Node receives message]
    D --> E

    E --> F{Is refs.messages specified?}
    F -- Yes --> G[Associate with existing conversation thread]
    F -- No --> H[Start new conversation thread]
```
Sources:
- [docs/ioa.md:10-10]()
- [docs/ioa.md:48-48]()
- [docs/ioa.md:53-55]()

## Task Dispatch

When a node receives a message intended for it, it processes it. The `ioa send` command is used to dispatch tasks [docs/ioa.md:9-9](). If a node is busy, new tasks are added to a queue. The `inbox_wait` tool allows an agent to wait for new messages without polling [docs/ioa.md:11-11]().

The `ioa send` command can also include an `--interrupt` flag to request an explicit interruption of the target agent's current work [docs/ioa.md:13-13](). The IOA server only saves and maps this flag; the notification is managed by the Inbox [docs/ioa.md:62-62]().

## SSE Polling and Heartbeat Mechanism

IOA workers use Server-Sent Events (SSE) for real-time message pushes. Additionally, a periodic polling mechanism acts as a fallback to compensate for potential SSE message loss.

The `--heartbeat` mechanism allows a worker to proactively engage with the collaboration context even when not assigned a specific task. This is useful for coordinator roles, continuous monitoring, or self-healing scenarios.

## Peer Messaging Patterns

When a worker is actively executing a task, non-task messages from other nodes can be injected into the current agent's context as "Peer Messages." This allows agents to receive real-time intelligence from peers and adjust their behavior accordingly.

## IOA Tool Commands

When an agent connects to IOA, specific tools are automatically registered for interaction with the IOA server [docs/ioa.md:23-24]().

| Tool          | Description                                                              |
| ------------- | ------------------------------------------------------------------------ |
| `ioa send`    | Sends messages to the Space (task dispatch, intelligence sharing, results) [docs/ioa.md:9-9]() |
| `ioa read`    | Reads messages from the Space (supports filtering) [docs/ioa.md:12-12]() |
| `inbox_wait`  | Waits for new messages to arrive in the agent's inbox [docs/ioa.md:11-11]() |
| `ioa space`   | Switches command namespaces and automatically subscribes [docs/ioa.md:58-58]() |

The `ioa send` command returns the saved message ID [docs/ioa.md:15-15]().

**Diagram: IOA Client Extension and Tooling**
```mermaid
graph TD
    A[Agent / Session] -- "Sync SessionStart / SessionEnd Hooks" --> B(IOA ext)
    B -- "Borrowed delivery function" --> C[Agent Inbox]
    D[ioa send/read CLI] -- "SDK ClientAPI / StreamAPI" --> E{Memory Service or External Server}

    subgraph "pkg/exts/ioa/client"
        B
        D
        E
    end
```
Sources:
- [docs/ioa.md:28-32]()
- [docs/ioa.md:9-9]()
- [docs/ioa.md:11-11]()
- [docs/ioa.md:12-12]()
- [docs/ioa.md:15-15]()
- [docs/ioa.md:58-58]()

## Multi-Agent Collaboration Patterns

The IOA framework supports various collaboration patterns. The `ioa serve` command allows for cross-process collaboration [docs/ioa.md:17-17]().

### Coordinator + Executor
One `aiscan agent` instance can be designated as a coordinator using the `--heartbeat` flag. This coordinator periodically reviews the global context and dispatches tasks to other executor nodes.

**Diagram: Multi-Agent Collaboration (Coordinator Pattern)**
```mermaid
graph TD
    subgraph "IOA Server"
        SpaceA[Space: pentest-001]
    end

    subgraph "Coordinator Node"
        CoordAgent[("aiscan agent --heartbeat")]
        CoordLLM(LLM Agent)
        CoordIOASend(ioa send)
        CoordIOARead(ioa read)
    end

    subgraph "Executor Node 1"
        Exec1Agent[("aiscan agent --ioa-url ... --space ...")]
        Exec1LLM(LLM Agent)
        Exec1Gogo(gogo tool)
    end

    subgraph "Executor Node 2"
        Exec2Agent[("aiscan agent --ioa-url ... --space ...")]
        Exec2LLM(LLM Agent)
        Exec2Spray(spray tool)
        Exec2Neutron(neutron tool)
    end

    CoordAgent -- "Registers" --> SpaceA
    Exec1Agent -- "Registers" --> SpaceA
    Exec2Agent -- "Registers" --> SpaceA

    CoordAgent -- "Heartbeat (reads messages)" --> SpaceA
    CoordLLM -- "Analyzes context" --> CoordIOASend
    CoordIOASend -- "Dispatches Task (refs.nodes: Exec1Agent)" --> SpaceA
    SpaceA -- "Task Message" --> Exec1Agent
    Exec1Agent -- "Executes Task" --> Exec1Gogo
    Exec1Gogo -- "Results" --> Exec1Agent
    Exec1Agent -- "Sends Result (ioa send)" --> SpaceA

    CoordLLM -- "Analyzes context" --> CoordIOASend
    CoordIOASend -- "Dispatches Task (refs.nodes: Exec2Agent)" --> SpaceA
    SpaceA -- "Task Message" --> Exec2Agent
    Exec2Agent -- "Executes Task" --> Exec2Spray
    Exec2Spray -- "Results" --> Exec2Agent
    Exec2Agent -- "Sends Result (ioa send)" --> SpaceA
```
Sources:
- [docs/ioa.md:17-17]()
- [docs/ioa.md:9-9]()
- [docs/ioa.md:12-12]()

## Configuration and Extension

The IOA client and server functionalities are provided as extensions (`pkg/exts/ioa/client` and `pkg/exts/ioa/server`) [docs/ioa.md:23-24]().

The client extension (`pkg/exts/ioa/client`) defines the `Options` struct for configuration, including `URL`, `Token`, `NodeName`, and `Space` [pkg/exts/ioa/client/options.go:18-23](). These options can be set via CLI flags, environment variables, or the configuration file (`cyber.yaml`) [docs/ioa.md:101-101](). The `ConfigKey` for the client extension is `"ioa.client"` [pkg/exts/ioa/client/options.go:12-12]().

The `Declare` function in `pkg/exts/ioa/client/declare.go` contributes client resources, including CLI flags and configuration sections, before argument parsing [pkg/exts/ioa/client/declare.go:20-37](). It also registers a connection test function (`testConnection`) to verify connectivity to the IOA server [pkg/exts/ioa/client/declare.go:36-37](). This test involves registering with the server to exchange an access key for a token, then listing spaces [pkg/exts/ioa/client/declare.go:68-71]().

The `accessKeyURL` function folds the configured access key into the endpoint URL as userinfo, as the IOA SDK reads access keys only from URL userinfo [pkg/exts/ioa/client/options.go:90-96]().

The server extension (`pkg/exts/ioa/server`) similarly declares its resources [pkg/exts/ioa/server/declare.go:10-16](). The `cmd/aiscan/ioa_composition.go` file handles the selection of client/server declarations based on parsed arguments [cmd/aiscan/ioa_composition.go:68-84]().

### Skills Integration

The IOA client provides a static `skills.Bundle` that is selected by the `Profile` during distribution graph construction [docs/ioa.md:116-117](). If the client is not installed, IOA usage instructions or protocol skills are not loaded [docs/ioa.md:118-118]().

Skills related to IOA are located at virtual paths like `ioa://skills/<checkpoint|handoff|swarm|team>/SKILL.md` and `ioa://skills/<name>/schema.json` [docs/ioa.md:121-122](). These resources are provided by the installed extensions as bundles or virtual files and are not HTTP download addresses [docs/architecture/context.md:23-23]().

Sources:
- [pkg/exts/ioa/client/options.go:12-12]()
- [pkg/exts/ioa/client/options.go:18-23]()
- [pkg/exts/ioa/client/options.go:90-96]()
- [pkg/exts/ioa/client/declare.go:20-37]()
- [pkg/exts/ioa/client/declare.go:36-37]()
- [pkg/exts/ioa/client/declare.go:68-71]()
- [pkg/exts/ioa/server/declare.go:10-16]()
- [cmd/aiscan/ioa_composition.go:68-84]()
- [docs/ioa.md:23-24]()
- [docs/ioa.md:101-101]()
- [docs/ioa.md:116-117]()
- [docs/ioa.md:118-118]()
- [docs/ioa.md:121-122]()
- [docs/architecture/context.md:23-23]()

---

# Page: IOA Worker Nodes and Multi-Agent Collaboration

# IOA Worker Nodes and Multi-Agent Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/embed_test.go](agent/skills/embed_test.go)
- [agent/subagent/sessionexec/dynamic_test.go](agent/subagent/sessionexec/dynamic_test.go)
- [agent/subagent/sessionexec/execution.go](agent/subagent/sessionexec/execution.go)
- [agent/subagent/sessionexec/tool.go](agent/subagent/sessionexec/tool.go)
- [agent/task_test.go](agent/task_test.go)
- [cmd/aiscan/ioa_composition.go](cmd/aiscan/ioa_composition.go)
- [docs/README.md](docs/README.md)
- [docs/architecture/composition.md](docs/architecture/composition.md)
- [docs/architecture/context.md](docs/architecture/context.md)
- [docs/architecture/execution.md](docs/architecture/execution.md)
- [docs/ioa.md](docs/ioa.md)
- [docs/user/knowledge.md](docs/user/knowledge.md)
- [docs/user/tools.md](docs/user/tools.md)
- [pkg/exts/ioa/client/declare.go](pkg/exts/ioa/client/declare.go)
- [pkg/exts/ioa/client/declare_test.go](pkg/exts/ioa/client/declare_test.go)
- [pkg/exts/ioa/client/options.go](pkg/exts/ioa/client/options.go)
- [pkg/exts/ioa/client/options_test.go](pkg/exts/ioa/client/options_test.go)
- [pkg/exts/ioa/client/view.go](pkg/exts/ioa/client/view.go)
- [pkg/exts/ioa/server/declare.go](pkg/exts/ioa/server/declare.go)
- [pkg/exts/scanner/workers.go](pkg/exts/scanner/workers.go)
- [pkg/exts/scanner/workers_test.go](pkg/exts/scanner/workers_test.go)

</details>



This page details the lifecycle of Internet of Agents (IOA) worker nodes, their interaction patterns for multi-agent collaboration, the specific IOA tool commands available to agents, built-in safety mechanisms, and how IOA integrates with the agent loop for autonomous task execution.

## IOA Worker Lifecycle

An IOA worker node, typically an `aiscan agent` instance configured with `--ioa-url <url>`, follows a defined lifecycle to participate in a shared message space.

### 1. Join
When an `aiscan agent` starts with IOA enabled, it first registers itself as a `Node` with the IOA server and joins a specified `Space`. During this registration, the node publishes its `Profile`, which includes its name, intended role, and the `capabilities` (tools/skills) it possesses. This allows other nodes in the space to understand its potential contributions.

The `pkg/exts/ioa/client.ConfigFromOption` function constructs the `service.Config` for the IOA client, including the URL, node ID, node name, and space [pkg/exts/ioa/client/options.go:79-88](). This configuration is then used to establish the connection.

### 2. Poll and Listen
After joining, an IOA worker continuously monitors the `Space` for new messages. This is achieved through a dual mechanism:
*   **Server-Sent Events (SSE)**: Provides real-time, low-latency push notifications of new messages from the IOA server.
*   **Periodic Polling**: The `inbox_wait` tool allows an agent to wait for new messages without polling history or executing shell sleep [docs/ioa.md:59-62]().

To prevent duplicate processing, a `watermark` (`lastSeenID`) and a `dispatched set` are used to track messages that have already been handled.

### 3. Execute
Upon receiving a `Task` message, the worker's internal agent loop processes it. The `routeIncoming()` function determines if the message is intended for the current node. If so, `startTask()` is invoked, the worker sends an `Accept` confirmation back to the space, and the LLM agent begins execution of the task. The agent has access to its full suite of tools (scanners, file operations, IOA tools, etc.).

During execution, the agent's output and results are published back to the `Space` as new messages, referencing the original `Task` message via `Refs.Messages` to maintain conversation threads [docs/ioa.md:54-55](). A worker node executes only one task at a time; subsequent tasks are queued.

### 4. Report
Once a task is completed, the worker reports its findings or status back to the IOA `Space`. This typically involves sending a message with the results, often using structured formats defined by specific IOA protocol skills like `checkpoint` [docs/ioa.md:120-121]().

### 5. Shutdown
A worker node can be gracefully shut down. The `Close` method of the `sessionexec.Tool` ensures that all running subagent sessions are canceled and resources are released [agent/subagent/sessionexec/tool.go:176-186]().

## Multi-Agent Collaboration Patterns

The IOA framework supports various collaboration patterns, from manual task assignment to fully autonomous swarm coordination.

### Message Routing
Messages in an IOA `Space` are routed based on `Ref` objects [docs/ioa.md:54-55]().
*   **Directed Messages**: Messages with `--ref-nodes <node_id>` explicitly target specific nodes [docs/ioa.md:48](). Only the specified nodes will process these messages.
*   **Broadcast Messages**: Messages without explicit node references enter the main conversation or the unique general session [docs/ioa.md:55-56]().

The routing logic ensures that:
*   A node ignores messages it sent itself.
*   A node ignores messages explicitly directed at other nodes.
*   Historical messages (present before the node joined) are ignored.
*   If a message is a `task` or explicitly directed at the current node, and the node is idle, it executes the task immediately. If busy, the task is queued.
*   Non-task messages received while a node is busy are injected into the agent's current context as `Peer Messages`.

### Heartbeat Mechanism
The `inbox_wait` tool allows an agent to wait for new messages, optionally with a timeout [docs/ioa.md:61-62](). This can be used as part of a heartbeat mechanism where an agent periodically checks for new tasks or updates.

### Peer Messages
When a worker is actively executing a task, non-task messages from other nodes can be injected into its current agent context. This allows agents to receive real-time intelligence from peers and adjust their behavior dynamically without interrupting their current task.

### Collaboration Modes
The `aiscan` platform supports various multi-agent collaboration modes:

#### Manual Division of Labor
Each worker is assigned a specific role and set of skills. A human operator or a separate coordinating agent then sends targeted tasks to these specialized workers.
*   **Example**: A `port-scanner` node with `gogo` skill, a `web-recon` node with `spray` and `neutron` skills, and a `cred-tester` node with `zombie` skill. Tasks are sent via `ioa send` to specific nodes.

#### Coordinator + Executor Pattern
One `Heartbeat Worker` acts as a coordinator, observing the `Space` and automatically dispatching tasks to other available workers.
*   **Coordinator**: Runs with a prompt to coordinate.
*   **Executors**: Run as regular IOA workers, awaiting tasks.

This pattern enables more autonomous task distribution and workflow management.

## IOA Tool Commands

When an agent connects to an IOA server, a set of specialized IOA tools are automatically registered. These tools allow the agent to interact with the IOA `Space`.

### `ioa space`
This command allows agents to manage and inspect the IOA `Space`.
*   `ioa space`: View help for `ioa` commands [docs/ioa.md:15]().
*   `ioa space <space-name>`: Switch command space and automatically subscribe [docs/ioa.md:58]().

### `ioa send`
Used to send messages to the current `Space` [docs/ioa.md:9]().
*   `ioa send <session-id-or-name> "消息"`: Send a message to a specific session or named agent [docs/ioa.md:9]().
*   `ioa send <session-id-or-name> "消息" --ref-messages <message-id>`: Reply to an existing message, creating a thread [docs/ioa.md:10]().
*   `ioa send <session-id-or-name> "remote follow-up" --ref-nodes <node_id>`: Send a message across nodes [docs/ioa.md:47-48]().
*   `ioa send <session-id-or-name> "更新后的要求" --interrupt`: Request an explicit interruption of a task [docs/ioa.md:63]().

### `ioa read`
Allows agents to read messages from the current `Space` [docs/ioa.md:12]().
*   `ioa read --all --after <message-id>`: Read historical messages, optionally after a specific message ID [docs/ioa.md:12]().
*   `ioa read --message <dispatch_message_id>`: Read a specific message [docs/ioa.md:49]().

### `inbox_wait`
This tool allows an agent to wait for new messages without polling history or executing shell sleep [docs/ioa.md:59-62](). It can optionally specify a timeout.

## IOA Safety Mechanisms

The IOA framework incorporates several safety and best-practice guidelines to ensure effective and non-disruptive collaboration:

*   **Read before write**: Agents are encouraged to `ioa read --all` to catch up on history [docs/ioa.md:12]().
*   **No noise**: The `Space` is for structured collaboration, not casual chat.
*   **Interrupt mechanism**: The `--interrupt` flag with `ioa send` allows requesting an explicit interruption of a task [docs/ioa.md:63](). This saves the current state and allows the agent to re-evaluate its next steps.
*   **Worker limitations**: Workers are single-task and cannot respond to messages while busy. Coordinators should dispatch one task per worker and wait for completion.

## Subagent Handoff

The `subagent` tool facilitates delegating tasks to other agents or subagents. The `sessionexec.Tool` provides the implementation for this [agent/subagent/sessionexec/tool.go:22-32]().

*   **`subagent create`**: Delegates an independent task. It can be `sync` (block), `async` (background), or `fork` (background with parent conversation) [agent/subagent/sessionexec/tool.go:45-51]().
*   **`subagent catalog`**: Lists registered subagents [agent/subagent/sessionexec/tool.go:64-72]().
*   **`subagent list`**: Shows running subagent instances [agent/subagent/sessionexec/tool.go:73-74]().
*   **`subagent kill <session_id>`**: Cancels a running subagent session [agent/subagent/sessionexec/tool.go:75-77]().

When a subagent is created, a new session is opened with a unique ID, and its execution is managed by the `session.Runtime` [agent/subagent/sessionexec/tool.go:120-124](). The parent agent's context is preserved, and the subagent operates in its own isolated context [agent/task_test.go:20-28]().

## Integration with the Agent Loop for Autonomous Task Execution

The IOA client and its associated tools are integrated into the `App`'s `CommandRegistry`. This makes `ioa` commands available to the LLM agent as part of its toolset.

### Application Initialization
During the `App` initialization, the `pkg/exts/ioa/client.Declare` function contributes the client resources, including the configuration section and flag groups, before argument parsing [pkg/exts/ioa/client/declare.go:20-38](). This ensures that IOA client options are available for configuration.

### Tool Registration
The `ioa` tools are registered via the extension mechanism. The `pkg/exts/ioa/client` package provides the client-side extension [docs/ioa.md:23](). When the IOA client extension is installed, it registers the necessary commands and services.

### Agent Autonomy
The LLM agent, operating within its `runLoop`, can autonomously decide to use `ioa` commands based on its current goal and the context provided by the `Space`. For example, if the agent's prompt includes instructions for collaboration or if it receives a `Peer Message` suggesting a new task, it can formulate `ioa send` or `ioa read` commands to interact with the `Space`.

The `SKILL.md` for `ioa` [docs/ioa.md:116-117]() explicitly guides the agent on when and how to use the `ioa` pseudo-command for coordination. Skills like `verify` [pkg/exts/scanner/workers.go:18]() and `sniper` [pkg/exts/scanner/workers.go:18]() also mention using `ioa send checkpoint` in collaboration mode instead of the local `finish` tool.

### Diagram: IOA Worker Node Architecture
```mermaid
graph TD
    subgraph "IOA Server (aiscan ioa serve)"
        IOS[("IOA Server")]
        SpaceDB[(SQLite Space DB)]
        IOS -- "Manages" --> SpaceDB
    end

    subgraph "IOA Worker Node (aiscan agent --ioa-url)"
        AN[("aiscan Agent Node")]
        AL[Agent Loop]
        CR[Command Registry]
        IOAC[IOA Client (pkg/exts/ioa/client)]
        EB[Event Bus]
        LLM[LLM Provider]
        Tools[Tools (gogo, spray, etc.)]
        SubagentTool[Subagent Tool (agent/subagent/sessionexec)]

        AN -- "Initializes" --> AL
        AN -- "Initializes" --> CR
        AN -- "Initializes" --> IOAC
        AN -- "Initializes" --> EB
        AL -- "Uses" --> LLM
        AL -- "Executes via" --> CR
        CR -- "Registers" --> Tools
        CR -- "Registers" --> IOAC_Tools[IOA Tools (ioa space, ioa send, ioa read)]
        CR -- "Registers" --> SubagentTool
        IOAC -- "Connects to" --> IOS
        IOAC -- "Sends/Receives Messages" --> EB
        EB -- "Emits AOP Events" --> AL
    end

    IOS -- "SSE / Poll" <--> IOAC
    IOAC_Tools -- "Invokes" --> IOAC
    SubagentTool -- "Manages" --> AL

    style IOS fill:#fff,stroke:#333,stroke-width:2px
    style SpaceDB fill:#fff,stroke:#333,stroke-width:2px
    style AN fill:#fff,stroke:#333,stroke-width:2px
    style AL fill:#fff,stroke:#333,stroke-width:2px
    style CR fill:#fff,stroke:#333,stroke-width:2px
    style IOAC fill:#fff,stroke:#333,stroke-width:2px
    style EB fill:#fff,stroke:#333,stroke-width:2px
    style LLM fill:#fff,stroke:#333,stroke-width:2px
    style Tools fill:#fff,stroke:#333,stroke-width:2px
    style IOAC_Tools fill:#fff,stroke:#333,stroke-width:2px
    style SubagentTool fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [pkg/exts/ioa/client/options.go:79-88](), [pkg/exts/ioa/client/declare.go:20-38](), [agent/subagent/sessionexec/tool.go:22-32]()

### Diagram: IOA Message Flow and Agent Decision
```mermaid
graph TD
    subgraph "IOA Space"
        M1[("Message 1")]
        M2[("Message 2")]
        M3[("Message N")]
    end

    subgraph "IOA Worker Node"
        AN[("aiscan Agent Node")]
        IOAC[IOA Client]
        AL[Agent Loop]
        LLM[LLM Provider]
        CR[Command Registry]
        IOAT[IOA Tools]
        LocalTools[Local Tools]
        SubagentTool[Subagent Tool]
    end

    M1 -- "SSE/Poll" --> IOAC
    M2 -- "SSE/Poll" --> IOAC
    M3 -- "SSE/Poll" --> IOAC

    IOAC -- "Incoming Message" --> AL
    AL -- "Decision (LLM)" --> LLM
    LLM -- "Tool Call (e.g., ioa send, subagent create)" --> CR
    CR -- "Executes" --> IOAT
    CR -- "Executes" --> LocalTools
    CR -- "Executes" --> SubagentTool

    IOAT -- "Outgoing Message" --> IOAC
    IOAC -- "Send to Space" --> M_OUT[("New Message in Space")]

    SubagentTool -- "Delegates Task" --> AL_Sub[Subagent Agent Loop]
    AL_Sub -- "Subagent Result" --> SubagentTool

    AL -- "If Task for self" --> TaskExecution[Task Execution]
    TaskExecution -- "Results" --> AL
    AL -- "If Peer Message" --> ContextUpdate[Update Agent Context]

    subgraph "Heartbeat Mechanism (if enabled)"
        HB_Timer[Timer]
        HB_Read[ioa read --all]
        HB_Prompt[Structured Prompt]
        HB_Decision[Agent Decision]

        HB_Timer -- "Triggers" --> HB_Read
        HB_Read -- "Recent Messages" --> HB_Prompt
        HB_Prompt -- "Input" --> LLM
        LLM -- "Output" --> HB_Decision
        HB_Decision -- "Action" --> IOAT
        HB_Decision -- "Action" --> LocalTools
        HB_Decision -- "Action" --> SubagentTool
    end

    style M1 fill:#fff,stroke:#333,stroke-width:2px
    style M2 fill:#fff,stroke:#333,stroke-width:2px
    style M3 fill:#fff,stroke:#333,stroke-width:2px
    style AN fill:#fff,stroke:#333,stroke-width:2px
    style IOAC fill:#fff,stroke:#333,stroke-width:2px
    style AL fill:#fff,stroke:#333,stroke-width:2px
    style LLM fill:#fff,stroke:#333,stroke-width:2px
    style CR fill:#fff,stroke:#333,stroke-width:2px
    style IOAT fill:#fff,stroke:#333,stroke-width:2px
    style LocalTools fill:#fff,stroke:#333,stroke-width:2px
    style SubagentTool fill:#fff,stroke:#333,stroke-width:2px
    style M_OUT fill:#fff,stroke:#333,stroke-width:2px
    style TaskExecution fill:#fff,stroke:#333,stroke-width:2px
    style ContextUpdate fill:#fff,stroke:#333,stroke-width:2px
    style HB_Timer fill:#fff,stroke:#333,stroke-width:2px
    style HB_Read fill:#fff,stroke:#333,stroke-width:2px
    style HB_Prompt fill:#fff,stroke:#333,stroke-width:2px
    style HB_Decision fill:#fff,stroke:#333,stroke-width:2px
    style AL_Sub fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/ioa.md:9-13](), [docs/ioa.md:47-49](), [docs/ioa.md:59-63](), [agent/subagent/sessionexec/tool.go:45-51](), [agent/task_test.go:20-28]()

Sources:
*   [agent/subagent/sessionexec/tool.go:1-189]()
*   [agent/task_test.go:1-157]()
*   [docs/ioa.md:1-150]()
*   [pkg/exts/ioa/client/declare.go:1-94]()
*   [pkg/exts/ioa/client/options.go:1-108]()
*   [pkg/exts/ioa/client/options_test.go:1-129]()
*   [pkg/exts/scanner/workers.go:1-76]()
*   [agent/skills/embed_test.go:1-219]()

---

# Page: Node Communication and WebSocket Transport

# Node Communication and WebSocket Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aiscan/stdio.go](cmd/aiscan/stdio.go)
- [pkg/node/agent.go](pkg/node/agent.go)
- [pkg/node/connection.go](pkg/node/connection.go)
- [pkg/node/connection_error.go](pkg/node/connection_error.go)
- [pkg/node/connection_error_test.go](pkg/node/connection_error_test.go)
- [pkg/node/proto_connection.go](pkg/node/proto_connection.go)
- [pkg/node/proto_connection_test.go](pkg/node/proto_connection_test.go)
- [pkg/node/reload_test.go](pkg/node/reload_test.go)
- [pkg/node/tool/node.go](pkg/node/tool/node.go)

</details>



This page provides a high-level overview of how `aiscan` components, particularly remote tool nodes, communicate using WebSockets. It covers the core mechanisms for establishing and maintaining connections, data serialization, authentication, and error handling. Detailed explanations of specific protocols and integration examples are deferred to child pages.

## Remote Tool Node Subsystem

The `aiscan` platform supports remote execution of tools via a dedicated tool node subsystem. This allows `aiscan` agents to leverage capabilities provided by external processes or machines. The entry point for running a tool node is the `Run` function [pkg/node/tool/node.go:61-110]().

A `Config` struct [pkg/node/tool/node.go:38-55]() defines the configuration for a tool-only runner, including the server URL, authentication token, executor, and event buses. This configuration enables the tool node to connect to an `aiscan` hub and expose its capabilities.

For details, see [Tool Node and Agent Connection Protocol](#9.1).

Sources:
- [pkg/node/tool/node.go:38-110]()

## WebSocket Envelope Streaming

Communication between `aiscan` components, especially between a tool node and the `aiscan` hub, primarily occurs over WebSockets. Data is exchanged using `aop.Envelope` messages [pkg/node/proto_connection.go:119-120]().

The `aopws.Stream` [pkg/aopws/stream.go:20-20]() manages the WebSocket connection and handles sending and receiving `aop.Envelope` messages. It supports both binary protobuf and ProtoJSON text frames for serialization, configurable via `aopws.Options.Encoding` [pkg/node/tool/node.go:139-141]().

The `Send` method [pkg/aopws/stream.go:100-117]() marshals an `aop.Envelope` into either binary or JSON format and sends it over the WebSocket. Conversely, the `Recv` method [pkg/aopws/stream.go:82-97]() reads incoming messages and unmarshals them into `aop.Envelope` objects.

Sources:
- [pkg/node/proto_connection.go:119-120]()
- [pkg/aopws/stream.go:20-20]()
- [pkg/aopws/stream.go:82-97]()
- [pkg/aopws/stream.go:100-117]()
- [pkg/node/tool/node.go:139-141]()

### Serialization: Binary and ProtoJSON

The `aopws.Stream` [pkg/aopws/stream.go:20-20]() supports two serialization formats for `aop.Envelope` messages:
- **Binary Protobuf**: This is the default and more efficient format, used when `cfg.JSON` is `false` [pkg/node/tool/node.go:139-141]().
- **ProtoJSON**: This human-readable text format is used when `cfg.JSON` is `true` [pkg/node/tool/node.go:140-140]().

The choice of serialization is determined by the `JSON` field in `toolnode.Config` [pkg/node/tool/node.go:45-45]() and `aopws.Options.Encoding` [pkg/node/tool/node.go:139-141]().

Sources:
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/tool/node.go:45-45]()
- [pkg/node/tool/node.go:139-141]()

## Authentication

Authentication for WebSocket connections is handled via an `Authorization` header containing a `Bearer` token [pkg/node/tool/node.go:127-129](). The `dialProtoWebSocket` function [pkg/node/proto_connection.go:35-67]() and `runConnection` [pkg/node/tool/node.go:119-130]() extract the access key from the `ServerURL` or use a provided `Token` [pkg/node/tool/node.go:124-126]() to construct this header during the WebSocket handshake.

If authentication fails, the server returns an HTTP 401 or 403 status code, which is captured and reported by `dialProtoWebSocket` [pkg/node/proto_connection.go:51-52]() and `describeConnectionFailure` [pkg/node/connection_error.go:29]().

Sources:
- [pkg/node/proto_connection.go:35-67]()
- [pkg/node/proto_connection.go:51-52]()
- [pkg/node/connection_error.go:29]()
- [pkg/node/tool/node.go:119-130]()
- [pkg/node/tool/node.go:124-129]()

## Reconnection with Exponential Backoff

To ensure robust communication, `aiscan` tool nodes implement an automatic reconnection mechanism with exponential backoff. The `connect` function [pkg/node/proto_connection.go:73-105]() and `toolnode.Run` [pkg/node/tool/node.go:90-109]() continuously attempt to establish a connection. If a connection is lost, it waits for a calculated `RetryDelay` [pkg/node/tool/node.go:113-116]() before retrying. The backoff is reset if a stable connection is maintained for a sufficient period [pkg/node/proto_connection.go:69-71]().

Sources:
- [pkg/node/proto_connection.go:69-71]()
- [pkg/node/proto_connection.go:73-105]()
- [pkg/node/tool/node.go:90-109]()
- [pkg/node/tool/node.go:113-116]()

## Heartbeats

WebSocket connections maintain liveness through a heartbeat mechanism. The `aopws.Stream` [pkg/aopws/stream.go:20-20]() sends periodic ping frames and expects pong responses. This helps detect and close stale connections, especially in the presence of network proxies or NAT devices that might have idle timeouts [pkg/node/proto_connection.go:25-26]().

The `websocketPingPeriod` [pkg/node/proto_connection.go:25-25]() and `websocketPongWait` [pkg/node/proto_connection.go:31-31]() constants define the intervals for these heartbeats.

Sources:
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/proto_connection.go:25-26]()
- [pkg/node/proto_connection.go:25-25]()
- [pkg/node/proto_connection.go:31-31]()

## Namespace Multiplexing

The `aiscan` communication protocol utilizes `aop.NamespaceMux` [pkg/aop/namespacemux.go:20-20]() for routing messages to appropriate handlers based on their namespace. This allows different types of messages (e.g., core protocol, tool calls, file operations, PTY commands) to share a single WebSocket connection.

During the `serveAgentConnection` handshake [pkg/node/proto_connection.go:107-199](), various handlers are registered with the `NamespaceMux` for namespaces like `toolpb.ProtocolMessage` [pkg/node/proto_connection.go:167-169](), `filepb.ProtocolMessage` [pkg/node/proto_connection.go:170-179](), and `types.ReloadProtocolMessage` [pkg/node/proto_connection.go:180-189](). This ensures that incoming `aop.Envelope` messages are dispatched to the correct processing logic.

For details, see [Tool Node and Agent Connection Protocol](#9.1).

Sources:
- [pkg/aop/namespacemux.go:20-20]()
- [pkg/node/proto_connection.go:107-199]()
- [pkg/node/proto_connection.go:167-169]()
- [pkg/node/proto_connection.go:170-179]()
- [pkg/node/proto_connection.go:180-189]()

## Connection Error Diagnostics

The `aiscan` node communication layer provides detailed diagnostics for connection failures. The `describeConnectionFailure` function [pkg/node/connection_error.go:11-29]() analyzes various error types, including:
- TLS certificate verification failures [pkg/node/connection_error.go:16-19]()
- WebSocket handshake errors, such as authentication rejections (HTTP 401, 403) or missing endpoints (HTTP 404) [pkg/node/proto_connection.go:51-55]()
- WebSocket close errors from the peer [pkg/node/connection_error.go:21-27]()

These diagnostics help users understand and troubleshoot connection issues.

Sources:
- [pkg/node/connection_error.go:11-29]()
- [pkg/node/connection_error.go:16-19]()
- [pkg/node/connection_error.go:21-27]()
- [pkg/node/proto_connection.go:51-55]()

## High-Level Communication Flow

The following diagram illustrates the high-level communication flow between an `aiscan` hub and a remote tool node.

```mermaid
graph TD
    subgraph "AIScan Hub"
        Hub["AIScan Hub (Web Service)"]
        HubWS["WebSocket Endpoint (/api/aop/node/ws)"]
        HubMux["aop.NamespaceMux"]
        HubHandlers["Core, Tool, File, Exec, PTY Handlers"]
    end

    subgraph "Remote Tool Node"
        ToolNode["Tool Node (toolnode.Run)"]
        ToolNodeConfig[toolnode.Config]
        ConnectLoop[connect]
        DialProtoWS[dialProtoWebSocket]
        AOPWSStream[aopws.Stream]
        ServeAgentConnection[serveAgentConnection]
        NodeMux["aop.NamespaceMux"]
        NodeToolHandler[toolnode.CallHandler]
        NodeFileHandler[handleAgentFileMessage]
        NodeReloadHandler[handleAgentReloadMessage]
        CoreToolExecutor[coretool.Executor]
        CoreEventsStream[coreevents.Stream]
    end

    ToolNode -- Configures --> ToolNodeConfig
    ToolNodeConfig -- Initiates --> ConnectLoop
    ConnectLoop -- Dials WS --> DialProtoWS
    DialProtoWS -- Establishes --> AOPWSStream
    AOPWSStream -- Uses --> ServeAgentConnection
    ServeAgentConnection -- Registers Handlers --> NodeMux
    NodeMux -- Dispatches to --> NodeToolHandler
    NodeMux -- Dispatches to --> NodeFileHandler
    NodeMux -- Dispatches to --> NodeReloadHandler
    NodeToolHandler -- Executes --> CoreToolExecutor
    NodeToolHandler -- Publishes --> CoreEventsStream
    NodeFileHandler -- Handles --> CoreToolExecutor
    NodeReloadHandler -- Handles --> CoreToolExecutor

    HubWS -- Receives --> HubMux
    HubMux -- Dispatches to --> HubHandlers

    AOPWSStream -- Sends/Receives "aop.Envelope" --> HubWS
    HubWS -- Sends/Receives "aop.Envelope" --> AOPWSStream

    style Hub fill:#ace,stroke:#333,stroke-width:2px
    style ToolNode fill:#ace,stroke:#333,stroke-width:2px
    style HubWS fill:#f9f,stroke:#333,stroke-width:2px
    style AOPWSStream fill:#f9f,stroke:#333,stroke-width:2px
    style ConnectLoop fill:#f9f,stroke:#333,stroke-width:2px
    style DialProtoWS fill:#f9f,stroke:#333,stroke-width:2px
    style ServeAgentConnection fill:#f9f,stroke:#333,stroke-width:2px
    style HubMux fill:#f9f,stroke:#333,stroke-width:2px
    style NodeMux fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [pkg/node/tool/node.go:61-110]()
- [pkg/node/tool/node.go:38-55]()
- [pkg/node/proto_connection.go:73-105]()
- [pkg/node/proto_connection.go:35-67]()
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/proto_connection.go:107-199]()
- [pkg/node/proto_connection.go:164-165]()
- [pkg/node/proto_connection.go:170-179]()
- [pkg/node/proto_connection.go:180-189]()
- [pkg/node/tool/node.go:199-200]()
- [pkg/node/connection.go:17-17]()

## External Client Integration

`aiscan` also supports integration with external clients using both AOP WebSocket and ConnectRPC protocols. This allows applications written in other languages (e.g., Kotlin, Python, TypeScript) to interact with the `aiscan` hub.

The `examples/` directory contains various integration examples:
- `examples/acp/server`: A headless server demonstrating the Application Control Protocol (ACP).
- `examples/acp/client`: A WebSocket client for ACP.
- `examples/acp/connectrpc`: A ConnectRPC client for ACP.
- `examples/rmcp`: A remote tool node runner.
- `examples/custom`: Demonstrates custom tool composition.
- `examples/session`: Shows an embedded session.

These examples showcase how external applications can generate protobuf schemas and implement the necessary WebSocket and RPC clients to communicate with `aiscan`. The `docs/integration.md` file provides further guidance for non-Go client generation.

For details, see [Integration Examples and External Clients](#9.2).

Sources:
- [docs/integration.md]()

---

# Page: Tool Node and Agent Connection Protocol

# Tool Node and Agent Connection Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aiscan/stdio.go](cmd/aiscan/stdio.go)
- [core/resource/capability_test.go](core/resource/capability_test.go)
- [core/resource/resource.go](core/resource/resource.go)
- [pkg/aopws/stream.go](pkg/aopws/stream.go)
- [pkg/aopws/stream_test.go](pkg/aopws/stream_test.go)
- [pkg/console/remote_repl_test.go](pkg/console/remote_repl_test.go)
- [pkg/exts/search/extension.go](pkg/exts/search/extension.go)
- [pkg/node/agent.go](pkg/node/agent.go)
- [pkg/node/connection.go](pkg/node/connection.go)
- [pkg/node/connection_error.go](pkg/node/connection_error.go)
- [pkg/node/connection_error_test.go](pkg/node/connection_error_test.go)
- [pkg/node/proto_connection.go](pkg/node/proto_connection.go)
- [pkg/node/proto_connection_test.go](pkg/node/proto_connection_test.go)
- [pkg/node/reload_test.go](pkg/node/reload_test.go)
- [pkg/node/tool/node.go](pkg/node/tool/node.go)
- [pkg/web/service/endpoints.go](pkg/web/service/endpoints.go)

</details>



This page details the protocol and implementation for how `cyber-harness` tool nodes connect to and communicate with an `cyber-harness` agent hub. It covers the configuration of tool nodes via `connectionConfig`, the connection retry mechanism in `connect`, the initial handshake using `AgentHello` and `AgentAccepted` messages, event subscription, status updates, PTY routers, and the registration of various AOP namespace handlers.

## Tool Node Configuration (`connectionConfig`)

The `connectionConfig` struct [pkg/node/connection.go:14-32]() defines the configuration parameters for a tool node. This type of node establishes an outbound WebSocket connection to an `cyber-harness` hub, exposing capabilities like command execution, native file RPCs, PTY access, progress updates, and raw tool artifacts. Crucially, a tool node does not include an LLM provider, an agent loop, or an IOA dependency.

Key fields in `connectionConfig` include:
*   `ServerURL`: The WebSocket server URL of the `cyber-harness` hub.
*   `Name`: The name of the node.
*   `Executor`: A `coretool.Executor` instance containing the tools this node offers.
*   `Events`: The runtime's canonical event stream for this connection, of type `*coreevents.Stream`.
*   `Progress`: An `*eventbus.Bus[*toolpb.Progress]` for tool progress updates.
*   `Logger`: A `telemetry.Logger` for logging.
*   `Upload`: A function to handle file upload requests.
*   `ReloadConfig`: A function to handle configuration reload requests.
*   `CommitReload`: A function to commit a pending configuration reload.
*   `NodeID`: A unique identifier for the node.
*   `Runtime`: `*aop.AgentRuntimeInfo` providing details about the node's runtime environment.
*   `Status`: A function to retrieve the current `aop.AgentStatus`.
*   `Menu`: A function to retrieve the list of available `types.CommandSpec`.
*   `RegisterNamespaces`: A function to register additional AOP namespaces on the connection multiplexer, allowing for custom protocol extensions.

The `RunWebSocket` function [pkg/node/agent.go:22-175]() initializes a `connectionConfig` and then calls `connect` to establish and maintain the connection. It also populates runtime metadata such as OS, architecture, CPU cores, and a unique instance ID.

Sources:
*   [pkg/node/connection.go:14-32]()
*   [pkg/node/agent.go:22-175]()

## `connect` Retry Loop

The `connect` function [pkg/node/proto_connection.go:73-104]() is responsible for establishing and maintaining the WebSocket connection to the `cyber-harness` hub. It implements a robust retry mechanism with exponential backoff.

The function operates in an infinite loop, attempting to dial the WebSocket server using `dialProtoWebSocket` [pkg/node/proto_connection.go:35-67](). If the connection is successful, it records the `connectedAt` timestamp, and then calls `serveAgentConnection` [pkg/node/proto_connection.go:107-200]() to handle the communication over the established stream. If `serveAgentConnection` returns an error or the initial dial fails, the connection is considered lost.

Before retrying, `connect` checks if the connection was stable for a sufficient duration (`reconnectStableAfter` [pkg/node/proto_connection.go:33]()). If so, the retry `attempt` counter is reset to 0, preventing excessively long backoff delays after a brief, stable connection. The function then calculates a `delay` using `agent.RetryDelay(attempt)` [pkg/node/proto_connection.go:96]() and waits for this duration before the next connection attempt. Connection failures are logged with `describeConnectionFailure` [pkg/node/proto_connection.go:98](), which provides human-readable diagnostics for various WebSocket and TLS errors [pkg/node/connection_error.go:11-28]().

```mermaid
graph TD
    A[Start connect] --> B{Context Done?};
    B -- Yes --> C[Return Context Error];
    B -- No --> D[Dial WebSocket (dialProtoWebSocket)];
    D -- Success --> E{Connection Established};
    E --> F[Record connectedAt];
    E --> G[Call serveAgentConnection];
    G -- Returns --> H[Close Stream];
    D -- Failure --> I{Connection Failed};
    I --> J{Context Done?};
    J -- Yes --> C;
    J -- No --> K{Should Reset Backoff?};
    K -- Yes --> L[Reset attempt = 0];
    K -- No --> M[Increment attempt];
    L --> N[Calculate Retry Delay];
    M --> N;
    N --> O[Log Connection Loss];
    O --> P[Wait for Delay];
    P --> B;
```
**Diagram: `connect` Retry Loop**

Sources:
*   [pkg/node/proto_connection.go:73-104]()
*   [pkg/node/proto_connection.go:35-67]()
*   [pkg/node/proto_connection.go:33]()
*   [pkg/node/proto_connection.go:96]()
*   [pkg/node/proto_connection.go:98]()
*   [pkg/node/connection_error.go:11-28]()

## `serveAgentConnection` Handshake

The `serveAgentConnection` function [pkg/node/proto_connection.go:107-200]() manages the initial handshake and subsequent message routing for an established WebSocket connection.

### Handshake (AgentHello/AgentAccepted)

1.  **Build `AgentHello`**: The function first constructs an `aop.AgentHello` message using `BuildHello` [pkg/node/proto_connection.go:115](). This message includes the node's name, ID, runtime information, and a list of capabilities.
2.  **Send `AgentHello`**: The `AgentHello` message is wrapped in an `aop.Envelope` and sent to the hub via `stream.Send` [pkg/node/proto_connection.go:119-120]().
3.  **Receive `AgentAccepted`**: The function then waits to receive a reply from the hub using `stream.Recv` [pkg/node/proto_connection.go:123]().
4.  **Validate `AgentAccepted`**: The received envelope is unwrapped, and its content is expected to be an `aop.ProtocolMessage` containing an `aop.AgentAccepted` message. Crucially, the `ReplyTo` field of the received envelope must match the `Id` of the sent `AgentHello` envelope to ensure correlation [pkg/node/proto_connection.go:131-132](). If the message is not `AgentAccepted` or the correlation fails, an error is returned. If the hub sends a `ProtocolError` instead of `AgentAccepted`, that error is propagated [pkg/node/proto_connection.go:136-148]().

```mermaid
sequenceDiagram
    participant N as Tool Node
    participant H as Agent Hub

    N->>H: WebSocket Connection Established
    N->>N: Build AgentHello (Name, NodeId, RuntimeInfo, Capabilities)
    N->>H: Send Envelope (ID: "hello-1", Payload: AgentHello)
    H->>H: Process AgentHello
    H->>N: Send Envelope (ID: "accepted-1", ReplyTo: "hello-1", Payload: AgentAccepted)
    N->>N: Validate AgentAccepted (ReplyTo matches "hello-1")
    N->>N: Handshake Complete
```
**Diagram: Agent Connection Handshake**

Sources:
*   [pkg/node/proto_connection.go:107-200]()
*   [pkg/node/proto_connection.go:115]()
*   [pkg/node/proto_connection.go:119-120]()
*   [pkg/node/proto_connection.go:123]()
*   [pkg/node/proto_connection.go:131-132]()
*   [pkg/node/proto_connection.go:136-148]()

## Event Subscriptions and Status Tickers

After a successful handshake, `serveAgentConnection` sets up various background processes for event handling and status reporting.

### Event Subscriptions

*   **Agent Events**: The node subscribes to its `cc.Events` stream. Any `aop.Event` messages observed are then wrapped in `aop.ProtocolMessage` and sent to the hub [pkg/node/proto_connection.go:196-199]().
*   **Tool Progress**: The `toolnode.CallHandler` is initialized with `cc.Progress` [pkg/node/proto_connection.go:164](). This handler is responsible for forwarding tool progress updates to the hub.

### Status Tickers

*   **Agent Status**: A `NewAgentStatsTracker` [pkg/node/proto_connection.go:195]() is created to observe events and send `aop.AgentStats` messages to the hub when changes occur.

Sources:
*   [pkg/node/proto_connection.go:196-199]()
*   [pkg/node/proto_connection.go:164]()
*   [pkg/node/proto_connection.go:195]()

## PTY Routers

PTY (Pseudo-Terminal) routers are crucial for managing interactive shell sessions and other terminal-based processes on the tool node, allowing the agent hub to interact with them remotely.

The `pkg/console/remote_repl_test.go` file demonstrates how a PTY registry is loaded and how `ptyTransport` dispatches messages to a `aop.NamespaceMux` for PTY operations.

### `loadPTYRegistry`

The `loadPTYRegistry` function [pkg/console/remote_repl_test.go:29-44]() mounts the PTY extension. It creates a `namespaces.Registry` and provides the `tmux.Manager` (from `bash.Manager()`) as `procbus.Sessions` to the PTY extension. This allows the PTY extension to manage and monitor PTY sessions.

### `ptyTransport`

The `ptyTransport` struct [pkg/console/remote_repl_test.go:49-54]() models an AOP connection for PTY testing. It contains an `aop.NamespaceMux` and a channel for `ptypb.ProtocolMessage` messages.
*   `newPTYTransport` [pkg/console/remote_repl_test.go:58-66]() initializes a `ptyTransport`, binds the PTY namespace from the `namespaces.Registry` to its `NamespaceMux`.
*   The `dispatch` method [pkg/console/remote_repl_test.go:73-85]() sends `ptypb.ProtocolMessage` messages through the `NamespaceMux`, simulating incoming AOP envelopes for PTY operations. Replies are captured in the `messages` channel.

This setup allows testing PTY functionality by simulating an AOP connection and dispatching PTY messages to the registered handlers.

Sources:
*   [pkg/console/remote_repl_test.go:29-44]()
*   [pkg/console/remote_repl_test.go:49-54]()
*   [pkg/console/remote_repl_test.go:58-66]()
*   [pkg/console/remote_repl_test.go:73-85]()

## `newAgentConnectionNamespaceMux` Handler Registration

The `serveAgentConnection` function [pkg/node/proto_connection.go:107-200]() creates and configures an `aop.NamespaceMux` to route incoming AOP envelopes to the appropriate handlers based on their namespace. This multiplexer is the core of the protocol handling on the node side.

The function registers handlers for several key namespaces:

### Tool Namespace (`toolpb.ProtocolMessage`)

Handles tool invocation and related messages.
*   A `toolnode.CallHandler` [pkg/node/proto_connection.go:164]() is created, responsible for executing tool calls.
*   This handler is registered for `toolpb.ProtocolMessage` [pkg/node/proto_connection.go:167-169]().

### File Namespace (`filepb.ProtocolMessage`)

Handles file system operations.
*   A handler is registered for `filepb.ProtocolMessage` [pkg/node/proto_connection.go:170-179](). This handler calls `handleAgentFileMessage` [pkg/node/proto_connection.go:175]() to process file-related requests.

### Command Reload Namespace (`types.ReloadProtocolMessage`)

Handles requests to reload the command registry.
*   A handler is registered for `types.ReloadProtocolMessage` [pkg/node/proto_connection.go:180-189](). This handler calls `handleAgentReloadMessage` [pkg/node/proto_connection.go:185]() to trigger a reload of the command registry, allowing the node to update its available tools without a full restart.

### Custom Namespaces

Finally, any `RegisterNamespaces` function provided in the `connectionConfig` is called [pkg/node/proto_connection.go:190-194](), allowing for custom protocol extensions to register their own handlers with the `NamespaceMux`.

```mermaid
graph TD
    A[Incoming AOP Envelope] --> B{NamespaceMux};
    B -- toolpb.ProtocolMessage --> C[toolnode.CallHandler.Handle];
    B -- filepb.ProtocolMessage --> D[handleAgentFileMessage];
    B -- types.ReloadProtocolMessage --> E[handleAgentReloadMessage];
    B -- cc.RegisterNamespaces --> F[Custom Handlers];

    C -- Tool Call --> C1[Execute Tool];
    C -- Tool Cancel --> C2[Cancel Tool];

    D -- File Read/Write/List --> D1[Perform File Operation];

    E -- Reload Request --> E1[Reload Configuration];
```
**Diagram: AOP Namespace Muxing and Handlers in `serveAgentConnection`**

Sources:
*   [pkg/node/proto_connection.go:107-200]()
*   [pkg/node/proto_connection.go:164]()
*   [pkg/node/proto_connection.go:167-169]()
*   [pkg/node/proto_connection.go:170-179]()
*   [pkg/node/proto_connection.go:175]()
*   [pkg/node/proto_connection.go:180-189]()
*   [pkg/node/proto_connection.go:185]()
*   [pkg/node/proto_connection.go:190-194]()

---

# Page: Integration Examples and External Clients

# Integration Examples and External Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/api/README.md](docs/api/README.md)
- [docs/integration.md](docs/integration.md)
- [docs/protocol-architecture.md](docs/protocol-architecture.md)
- [examples/acp/client/client.go](examples/acp/client/client.go)
- [examples/acp/client/client_test.go](examples/acp/client/client_test.go)
- [examples/acp/client/main.go](examples/acp/client/main.go)
- [examples/acp/server/main.go](examples/acp/server/main.go)
- [examples/rmcp/main.go](examples/rmcp/main.go)
- [examples/rmcp/main_test.go](examples/rmcp/main_test.go)
- [pkg/exts/browser/extension_test.go](pkg/exts/browser/extension_test.go)
- [pkg/exts/cstx/extension.go](pkg/exts/cstx/extension.go)
- [pkg/exts/cstx/extension_test.go](pkg/exts/cstx/extension_test.go)
- [pkg/web/api/artifact_test.go](pkg/web/api/artifact_test.go)

</details>





This page details how external applications can integrate with `aiscan` using its defined protocols. We will explore the `examples/` directory, which provides practical implementations of these integrations, including a headless ACP server, an ACP WebSocket client, and an RMCP tool node runner. The `aiscan` platform exposes two primary interfaces for external clients: the Agent Operations Protocol (AOP) over WebSockets for real-time interactions and ConnectRPC for management queries.

## External Client Integration Overview

`aiscan` offers two main API groups for external integration:

1.  **Application WebSocket (AOP)**: This provides a bidirectional, long-lived connection using binary protobufs for real-time session and turn lifecycle management, and event streaming. It's used for creating/opening sessions, sending natural language input, receiving `message_delta` and tool events, and canceling turns [docs/api.md:14-21]().
2.  **ConnectRPC**: This uses unary request/response protobufs for management queries. It's suitable for querying session lists, historical data, submitting/canceling scans, managing configurations, and retrieving agent, system, and SCO data [docs/api.md:22-29]().

Third-party language protobuf generation and integration processes are detailed in `docs/integration.md` [docs/api.md:10]().

### Protocol Schemas

The protobuf schemas for these APIs are located in the `aiscan` repository:

*   **Application/AOP Schema**: `web/frontend/cyber-ui/packages/aop/proto/aop/` [docs/integration.md:17-18]()
*   **ConnectRPC Service and `aiscan` Types**: `proto/rpc/` and `proto/types/` [docs/integration.md:21-22]()

When generating ConnectRPC clients, both include roots (`web/frontend/cyber-ui/packages/aop/proto` and `proto`) must be configured [docs/integration.md:28-32]().

### Diagram: AIScan External Integration Architecture

```mermaid
graph TD
    subgraph "External Clients"
        C1[ACP WebSocket Client]
        C2[ConnectRPC Client]
        C3[RMCP Tool Node]
        C4[Other Applications]
    end

    subgraph "AIScan Server"
        direction LR
        AOPWS["/api/aop/application/ws (AOP WebSocket)"]
        ConnectRPC["/rpc/* (ConnectRPC)"]
        AgentPool[AgentPool]
        RunnerApp[Runner.App]
        EventBus[EventBus]
        SQLiteStore[SQLiteStore]
        ArtifactIngestor[ArtifactIngestor]
        ToolRegistry[ToolRegistry]
    end

    C1 -- "Real-time Chat, Events" --> AOPWS
    C2 -- "Management Queries" --> ConnectRPC
    C3 -- "Tool Execution" --> AOPWS
    C4 -- "AOP / ConnectRPC" --> AOPWS & ConnectRPC

    AOPWS -- "Session/Turn Management" --> AgentPool
    AOPWS -- "Event Streaming" --> EventBus
    ConnectRPC -- "Query/Manage" --> RunnerApp
    ConnectRPC -- "Data Access" --> SQLiteStore
    ConnectRPC -- "Artifacts" --> ArtifactIngestor
    AgentPool -- "Agent Runtime" --> RunnerApp
    RunnerApp -- "Tool Calls" --> ToolRegistry
    EventBus -- "Artifact Events" --> ArtifactIngestor
    ArtifactIngestor -- "Store Artifacts" --> SQLiteStore
```
Sources:
- [docs/api.md:14-29]()
- [docs/integration.md:17-22]()
- [examples/acp/server/main.go:29-45]()
- [examples/acp/client/client.go:17-20]()
- [examples/rmcp/main.go:16-22]()

## ACP Headless Server (`examples/acp/server`)

The `examples/acp/server` application demonstrates a headless `aiscan` instance. It exposes the ConnectRPC and AOP WebSocket interfaces without a UI, and can optionally embed a loopback agent for immediate client interaction [examples/acp/server/main.go:48-50]().

### Implementation Details

The `main` function in `examples/acp/server/main.go` sets up the server:

1.  **Configuration**: It parses command-line flags for the listen address (`--addr`), access token (`--token`), SQLite database path (`--db`), and whether to embed an agent (`--no-agent`) [examples/acp/server/main.go:49-56]().
2.  **Headless Handler**: The `newHeadlessHandler` function wires up the `webext.Extension` which provides the `web.Service` and `web.Routes`. It ensures that only ConnectRPC, AOP WebSockets, and the `/health` endpoint are served, without any static UI content [examples/acp/server/main.go:27-45]().
3.  **HTTP Server**: Starts an `http.Server` to listen for incoming connections [examples/acp/server/main.go:77-99]().

### Data Flow

```mermaid
graph TD
    subgraph "ACP Headless Server"
        main[main()] --> ParseFlags(Parse CLI Flags)
        ParseFlags --> NewHeadlessHandler(newHeadlessHandler)
        NewHeadlessHandler --> WebExtension[webext.Extension]
        WebExtension --> WebService[web.Service()]
        WebExtension --> WebRoutes[web.Routes()]
        NewHeadlessHandler --> HTTPHandler(http.Handler)
        HTTPHandler -- "Serves /api/aop/application/ws" --> AOPWS_Endpoint[AOP WebSocket Endpoint]
        HTTPHandler -- "Serves /rpc/*" --> ConnectRPC_Endpoint[ConnectRPC Endpoint]
        main --> ListenAndServe(http.Server.Serve)
    end

    subgraph "External Clients"
        ACPClient[ACP WebSocket Client]
        ConnectClient[ConnectRPC Client]
    end

    ACPClient -- "AOP WebSocket" --> AOPWS_Endpoint
    ConnectClient -- "ConnectRPC" --> ConnectRPC_Endpoint
```
Sources:
- [examples/acp/server/main.go:27-45]()
- [examples/acp/server/main.go:49-56]()
- [examples/acp/server/main.go:77-99]()
- [examples/acp/server/main.go:48-50]()

## ACP WebSocket Client (`examples/acp/client`)

The `examples/acp/client` application is a minimal Go client demonstrating how to interact with the `aiscan` server via the Application WebSocket (AOP) protocol. It sends a natural language prompt and streams back the agent's events to standard output [examples/acp/client/main.go:16-18]().

### Key Functions and Data Flow

The `Client` struct [examples/acp/client/client.go:20-27]() manages the WebSocket connection and handles message correlation.

1.  **`Dial(ctx, serverURL, wsPath, token string)`**:
    *   Establishes a WebSocket connection to the `aiscan` server's AOP endpoint (`/api/aop/application/ws`) [examples/acp/client/client.go:37-51]().
    *   Sets the `Authorization` header with a Bearer token [examples/acp/client/client.go:53-55]().
    *   Starts a `readLoop` goroutine to continuously process incoming WebSocket messages [examples/acp/client/client.go:66-67]().
2.  **`readLoop()`**:
    *   Reads binary WebSocket messages, unmarshals them into `aop.Envelope` [examples/acp/client/client.go:73-88]().
    *   Unwraps the `aop.Envelope` payload into a protobuf message [examples/acp/client/client.go:89-94]().
    *   If the message is an `aop.Event`, it's dispatched to the appropriate `watch` channel based on `envelope.GetReplyTo()` [examples/acp/client/client.go:96-102]().
    *   Otherwise, it's treated as a response to a pending request and sent to the corresponding `pending` channel [examples/acp/client/client.go:105-109]().
3.  **`call(ctx, message protobuf.Message)`**:
    *   Generates a unique ID for the request [examples/acp/client/client.go:116]().
    *   Wraps the protobuf message in an `aop.Envelope` [examples/acp/client/client.go:117-120]().
    *   Sends the binary `aop.Envelope` over the WebSocket [examples/acp/client/client.go:129-132]().
    *   Waits for a correlated reply on a channel, handling context cancellation and protocol errors [examples/acp/client/client.go:135-148]().
4.  **`OpenSession(ctx, nodeID, title string)`**:
    *   Uses `call` to send an `aop.OpenSessionRequest` [examples/acp/client/client.go:153-155]().
    *   Parses the `aop.OpenSessionResponse` and returns the `aop.Session` or an error if rejected [examples/acp/client/client.go:159-163]().
5.  **`Watch(sessionID, afterCursor string)`**:
    *   Sends an `aop.WatchEventsRequest` to subscribe to events for a given session [examples/acp/client/client.go:188-191]().
    *   Returns a channel where `aop.Event` messages will be streamed by the `readLoop` [examples/acp/client/client.go:194-208]().
6.  **`RunTurn(ctx, sessionID, text string)`**:
    *   Uses `call` to send an `aop.RunTurnRequest` with the user's natural language input [examples/acp/client/client.go:167-173]().
    *   Returns an `aop.TurnReceipt` upon acceptance by the server [examples/acp/client/client.go:177-181]().
7.  **`printEvent(event *aop.Event)`**:
    *   A utility function in `main.go` that processes and prints different types of `aop.Event` payloads, such as `MessageDelta`, `ToolCall`, `ToolResult`, and `TurnEnded` [examples/acp/client/main.go:76-102]().

### Diagram: ACP Client Data Flow

```mermaid
graph TD
    subgraph "ACP Client"
        main_client[main()]
        Dial[Dial()]
        OpenSession[OpenSession()]
        Watch[Watch()]
        RunTurn[RunTurn()]
        readLoop[readLoop()]
        call[call()]
        printEvent[printEvent()]
    end

    subgraph "AIScan Server"
        AOP_WS_Endpoint["/api/aop/application/ws"]
    end

    main_client --> Dial
    Dial -- "WebSocket Upgrade Request (Bearer Token)" --> AOP_WS_Endpoint
    Dial -- "Starts" --> readLoop
    main_client --> OpenSession
    OpenSession -- "OpenSessionRequest (via call)" --> AOP_WS_Endpoint
    AOP_WS_Endpoint -- "OpenSessionResponse" --> readLoop
    readLoop -- "Dispatches to pending channel" --> OpenSession
    OpenSession -- "Returns Session ID" --> main_client

    main_client --> Watch
    Watch -- "WatchEventsRequest (via call)" --> AOP_WS_Endpoint
    AOP_WS_Endpoint -- "Event Stream" --> readLoop
    readLoop -- "Dispatches to watch channel" --> Watch
    Watch -- "Returns Event Channel" --> main_client

    main_client --> RunTurn
    RunTurn -- "RunTurnRequest (via call)" --> AOP_WS_Endpoint
    AOP_WS_Endpoint -- "RunTurnResponse" --> readLoop
    readLoop -- "Dispatches to pending channel" --> RunTurn
    RunTurn -- "Returns TurnReceipt" --> main_client

    readLoop -- "Streams Events" --> printEvent
    printEvent -- "Prints to stdout" --> Console[Console Output]
```
Sources:
- [examples/acp/client/main.go:16-18]()
- [examples/acp/client/client.go:20-27]()
- [examples/acp/client/client.go:37-55]()
- [examples/acp/client/client.go:66-67]()
- [examples/acp/client/client.go:73-111]()
- [examples/acp/client/client.go:115-149]()
- [examples/acp/client/client.go:152-164]()
- [examples/acp/client/client.go:186-209]()
- [examples/acp/client/client.go:166-182]()
- [examples/acp/client/main.go:76-102]()

## RMCP Tool Node Runner (`examples/rmcp`)

The `examples/rmcp` application demonstrates how to run a remote tool node that connects to an `aiscan` hub. This allows `aiscan` agents to execute tools (like `bash`) on a separate machine [examples/rmcp/main.go:16-22]().

### Implementation Details

The `main` function in `examples/rmcp/main.go` performs the following:

1.  **Configuration**: Parses command-line flags for the `aiscan` hub URL (`--server`), access token (`--token`), node ID (`--id`), and WebSocket path (`--ws-path`) [examples/rmcp/main.go:26-31]().
2.  **Command Registry**: The `newRegistry` function creates a `coretool.ToolRegistry` and an `extension.Set`. It registers a `terminalext.Extension` which provides the `bash` tool. This allows the remote node to execute shell commands [examples/rmcp/main.go:22-37]().
3.  **`RunToolNode`**: Calls `toolnode.Run` to connect to the `aiscan` hub. This function handles the WebSocket connection, authentication, and routing of tool calls to the registered tools [examples/rmcp/main.go:67-74]().

### Data Flow

```mermaid
graph TD
    subgraph "RMCP Tool Node"
        main_rmcp[main()] --> ParseFlags_rmcp(Parse CLI Flags)
        ParseFlags_rmcp --> NewRegistry(newRegistry())
        NewRegistry --> TerminalExtension[terminalext.Extension]
        TerminalExtension --> RegisterBashTool(Register BashTool)
        main_rmcp --> RunToolNode(toolnode.Run)
    end

    subgraph "AIScan Hub"
        AOP_WS_Node_Endpoint["/api/aop/node/ws (AOP WebSocket)"]
        AgentPool_Hub[AgentPool]
        RunnerApp_Hub[Runner.App]
    end

    RunToolNode -- "WebSocket Connection (AgentHello, Bearer Token)" --> AOP_WS_Node_Endpoint
    AOP_WS_Node_Endpoint -- "AgentAccepted" --> RunToolNode
    AOP_WS_Node_Endpoint -- "Routes to" --> AgentPool_Hub
    AgentPool_Hub -- "Tool Call Request (e.g., bash)" --> AOP_WS_Node_Endpoint
    AOP_WS_Node_Endpoint -- "Tool Call (toolpb.Call)" --> RunToolNode
    RunToolNode -- "Executes BashTool" --> BashShell[Local Bash Shell]
    BashShell -- "Output" --> RunToolNode
    RunToolNode -- "Tool Result (toolpb.Result)" --> AOP_WS_Node_Endpoint
    AOP_WS_Node_Endpoint -- "Routes to" --> AgentPool_Hub
    AgentPool_Hub -- "Provides result to" --> AIScanAgent[AIScan Agent]
```
Sources:
- [examples/rmcp/main.go:22-37]()
- [examples/rmcp/main.go:26-31]()
- [examples/rmcp/main.go:67-74]()
- [examples/rmcp/main_test.go:69-72]()

## External Application Integration via AOP WebSocket and ConnectRPC

External applications can integrate with `aiscan` by leveraging the AOP WebSocket and ConnectRPC protocols.

### AOP WebSocket Integration

The AOP WebSocket is designed for real-time, interactive communication with `aiscan` agents.

*   **Endpoint**: `ws://host:port/api/aop/application/ws` or `wss://host:port/api/aop/application/ws` [docs/api.md:43-45]().
*   **Authentication**: Uses a Bearer token in the `Authorization` header during the WebSocket upgrade [docs/api.md:38]().
*   **Message Format**: All messages are binary protobuf `aop.Envelope`s [docs/api.md:53]().
*   **Core Workflow**:
    1.  **Connect**: Establish a WebSocket connection [docs/integration.md:109-147]().
    2.  **`OpenSession`**: Create or open a chat session on a specific agent node [docs/api.md:107-118]().
    3.  **`WatchEvents`**: Subscribe to the session's event stream to receive real-time updates (e.g., `message_delta`, `tool_call`, `turn_ended`) [docs/api.md:147-154](). It's recommended to subscribe before sending the first user input [docs/integration.md:230-231]().
    4.  **`RunTurn`**: Send natural language input to the agent [docs/api.md:172-183]().
    5.  **Receive Events**: Process events streamed via the `WatchEvents` subscription [docs/api.md:255-273]().
    6.  **`CancelTurn` / `CloseSession`**: Manage the lifecycle of turns and sessions [docs/api.md:218-240]().
    7.  **`CancelOperation`**: Terminate long-running operations like `WatchEvents` [docs/api.md:244-250]().

### ConnectRPC Integration

ConnectRPC provides a request/response mechanism for managing `aiscan` resources and querying state.

*   **Services**: `aiscan` exposes several ConnectRPC services [docs/protocol-architecture.md:124-131]():
    *   `SystemService`
    *   `ConfigService`
    *   `AgentService`
    *   `SessionService`
    *   `ScanService`
    *   `ArtifactService`
    *   `AOPService/Connect` (for bidirectional streaming)
*   **Message Format**: Uses protobuf unary RPC [docs/integration.md:7-8]().
*   **Code Generation**: Clients can be generated for various languages (TypeScript, Kotlin, Java, Swift, Python) using `protoc` and language-specific Connect client generators [docs/integration.md:88-104](). The protobuf schemas are located in `proto/rpc/` and `proto/types/` [docs/integration.md:92-93]().
*   **Usage**: Typically used for non-real-time operations such as:
    *   Listing existing sessions and their history [docs/api.md:23-24]().
    *   Submitting new scans or checking scan status [docs/api.md:25-26]().
    *   Retrieving or updating `aiscan`'s configuration [docs/api.md:26-27]().
    *   Querying agent and system health [docs/api.md:27-28]().
    *   Managing SCO data [docs/api.md:28]().

### Diagram: AOP WebSocket Message Flow

```mermaid
sequenceDiagram
    participant Client
    participant AIScanServer

    Client->>AIScanServer: WebSocket Upgrade Request (GET /api/aop/application/ws, Authorization: Bearer <token>)
    AIScanServer-->>Client: HTTP 101 Switching Protocols

    Client->>AIScanServer: Envelope{id: "req1", payload: OpenSessionRequest{node_id: "local"}}
    AIScanServer->>Client: Envelope{reply_to: "req1", payload: OpenSessionResponse{accepted: Session{id: "s1"}}}

    Client->>AIScanServer: Envelope{id: "watch1", payload: WatchEventsRequest{session_id: "s1"}}
    Note over AIScanServer: Server starts streaming events

    Client->>AIScanServer: Envelope{id: "req2", payload: RunTurnRequest{session_id: "s1", input: "list files"}}
    AIScanServer->>Client: Envelope{reply_to: "req2", payload: RunTurnResponse{accepted: TurnReceipt{turn_id: "t1"}}}

    AIScanServer->>Client: Envelope{reply_to: "watch1", payload: Event{message_delta: {text: "Thinking..."}}}
    AIScanServer->>Client: Envelope{reply_to: "watch1", payload: Event{tool_call: {name: "bash", args: "ls -F"}}}
    AIScanServer->>Client: Envelope{reply_to: "watch1", payload: Event{tool_result: {output: "file1.txt\nfile2.txt"}}}
    AIScanServer->>Client: Envelope{reply_to: "watch1", payload: Event{message_delta: {text: "Here are the files..."}}}
    AIScanServer->>Client: Envelope{reply_to: "watch1", payload: Event{turn_ended: {stop_reason: "success"}}}

    Client->>AIScanServer: Envelope{id: "req3", payload: CancelOperation{target_id: "watch1", reason: "client_closed"}}
    AIScanServer-->>Client: Envelope{reply_to: "req3", payload: CancelOperationResponse{}}
```
Sources:
- [docs/api.md:34-273]()
- [docs/integration.md:109-277]()
- [docs/protocol-architecture.md:124-131]()

---

# Page: Skills and Prompt Engineering

# Skills and Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompt/prompt.go](agent/prompt/prompt.go)
- [agent/prompt/prompt_test.go](agent/prompt/prompt_test.go)
- [agent/skills/bundle_test.go](agent/skills/bundle_test.go)
- [agent/skills/embed.go](agent/skills/embed.go)
- [cmd/aiscan/modes.go](cmd/aiscan/modes.go)
- [cmd/aiscan/modes_test.go](cmd/aiscan/modes_test.go)
- [internal/architecture/architecture_test.go](internal/architecture/architecture_test.go)
- [pkg/exts/okf/extension.go](pkg/exts/okf/extension.go)
- [pkg/exts/prompt/defaults.go](pkg/exts/prompt/defaults.go)
- [pkg/exts/prompt/extension_test.go](pkg/exts/prompt/extension_test.go)
- [pkg/exts/scanner/prompt_cyber.go](pkg/exts/scanner/prompt_cyber.go)
- [pkg/exts/scanner/prompt_cyber_test.go](pkg/exts/scanner/prompt_cyber_test.go)
- [pkg/exts/skills/library.go](pkg/exts/skills/library.go)
- [pkg/web/service/endpoints_test.go](pkg/web/service/endpoints_test.go)
- [tools/scan/prompt.go](tools/scan/prompt.go)

</details>



The Cyber Harness leverages a sophisticated skills system to guide the behavior of its AI agents. This system uses embedded Markdown documentation to define tool usage strategies, verification standards, and overall agent conduct. These skills are crucial for translating natural language objectives into concrete actions within the codebase, ensuring agents operate effectively and adhere to predefined security testing methodologies.

This page provides a high-level overview of the skills system and its integration with prompt engineering. Detailed explanations of the architecture, specific skill documents, and their functionalities are covered in dedicated child pages.

## Skill Architecture and System Prompt Generation

The skill system is built around a structured directory of Markdown files, primarily located in the `skills/` directory [agent/skills/embed.go:22-22](). Each skill is defined in a `SKILL.md` file, which includes YAML frontmatter for metadata and detailed instructions for the AI agent. These instructions often follow an OKF-style (Open Knowledge Foundation) format for documenting tools and concepts, ensuring consistency and clarity.

The system dynamically generates the AI agent's system prompt by embedding relevant skill documentation. This process involves loading skills, extracting their content, and formatting it into a coherent prompt that guides the agent's decision-making and tool usage. The `agent/prompt.Registry` [agent/prompt/prompt.go:236-237]() and `pkg/exts/prompt.New` [pkg/exts/prompt/extension.go:17-20]() are central to this dynamic prompt generation. The system also handles constraints specific to scanner agent modes and injects loaded skills directly into the prompt body.

For details on the `skills/` directory structure, `SKILL.md` format, OKF-style documentation, skill embedding (`skills.LoadFrom` [agent/skills/embed.go:95-139]()), dynamic system prompt generation (`agent/prompt.Registry` [agent/prompt/prompt.go:236-237](), `pkg/exts/prompt.New` [pkg/exts/prompt/extension.go:17-20]()), `PromptConfig`, loaded skills injection, scanner agent mode constraints, and the verification standard protocol, see [Skill Architecture and System Prompt Generation](#10.1).

### Skill Loading and Prompt Generation Flow

The following diagram illustrates the high-level flow of how skills are loaded and integrated into the system prompt.

```mermaid
graph TD
    A[Skill Markdown Files] --> B{agent/skills.LoadFrom};
    B -- "Parsed Skills (agent/skills.Skill)" --> C[agent/skills.Store];
    C -- "Selected Skills" --> D[agent/prompt.Context];
    D -- "Agent Configuration" --> E{agent/prompt.Registry.Build};
    E -- "Formatted Prompt Data" --> F[System Prompt Template];
    F -- "Final System Prompt" --> G[AI Agent (LLM)];
    G -- "Guides Behavior" --> H[Tool Execution & Task Completion];

    subgraph "Natural Language Space"
        A
        F
        G
        H
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
Sources: [agent/skills/embed.go:71-72](), [agent/skills/embed.go:122-122](), [agent/prompt/prompt.go:46-55](), [agent/prompt/prompt.go:236-237]()

### System Prompt Structure

The system prompt is a critical component that defines the AI agent's identity, environment, available tools, and guiding principles. It is constructed using contributions to the `agent/prompt.Document` [agent/prompt/prompt.go:139-143]() via `agent/prompt.Contribution` [agent/prompt/prompt.go:110-114](). The default contributions are defined in `pkg/exts/prompt/defaults.go` [pkg/exts/prompt/defaults.go:12-54]().

```mermaid
graph TD
    A[pkg/exts/prompt.renderIdentity] --> B{agent/prompt.Document};
    C[pkg/exts/prompt.RenderEnvironment] --> B;
    D[pkg/exts/prompt.RenderTools] --> B;
    E[pkg/exts/prompt.RenderSkills] --> B;
    F[pkg/exts/prompt.RenderLoadedSkills] --> B;
    G[Other Contributions (e.g., OKF policy)] --> B;
    B --> H[Final System Prompt];

    subgraph "Natural Language Space"
        H
    end

    subgraph "Code Entity Space"
        A[agent/prompt.SectionIdentity]
        C[agent/prompt.SectionEnvironment]
        D[agent/prompt.SectionTools]
        E[agent/prompt.SectionSkills]
        F[agent/prompt.SectionLoadedSkills]
        G[pkg/exts/okf.SectionMarkdown]
    end
```
Sources: [agent/prompt/prompt.go:30-43](), [pkg/exts/prompt/defaults.go:57-76](), [pkg/exts/prompt/defaults.go:78-80](), [pkg/exts/prompt/defaults.go:82-106](), [pkg/exts/prompt/defaults.go:110-120](), [pkg/exts/prompt/defaults.go:123-135](), [pkg/exts/prompt/defaults.go:144-152](), [pkg/exts/okf/extension.go:30-31]()

## Scan and IOA Skills Reference

The Cyber Harness includes a comprehensive set of pre-defined skills that cover various aspects of security testing and multi-agent collaboration. These skills are categorized into scan pipeline skills, individual tool skills, IOA (Internet of Agents) skills, and runtime skills.

For example, the `aiscan` skill provides a broad overview of the platform's attack surface management and penetration testing capabilities, detailing general execution tools like `read`, `write`, `glob`, `bash`, `web_search`, `fetch`, and `record`. It also outlines scanner pseudo-commands such as `scan`, `gogo`, `spray`, `zombie`, `neutron`, and `proton`, along with full-build-only scanners like `passive`, `katana`, and `playwright`. Each of these scanners often has its own detailed OKF-style documentation, such as `aiscan://skills/aiscan/okf/easm/scan.md` for the `scan` pipeline and `aiscan://skills/aiscan/okf/easm/gogo.md` for the `gogo` host and service discovery tool.

The `aiscan` skill also defines user tool restrictions, scan output consumption guidelines, report generation standards, and execution environment details, including how `bash` handles pseudo-commands, pipes, and redirections. Specific prompt targets like `scan.ScannerSystemTarget` [tools/scan/prompt.go:7-8]() and `scan.VerifySystemTarget` [tools/scan/prompt.go:9-9]() are used to tailor prompts for scanner-specific agent modes.

For a detailed reference of specific skill documents, including scan pipeline skills (`verify`, `sniper`, `deep`, `fuzz`, `agent`), individual tool skills (`gogo`, `spray`, `neutron`, `zombie`, `proton`, `katana`, `playwright`, `passive`, `curl`), IOA skills, runtime skills, and the `arsenal`/`cyberhub` skill references, see [Scan and IOA Skills Reference](#10.2).

Sources: [tools/scan/prompt.go:7-8](), [tools/scan/prompt.go:9-9]()

---

# Page: Skill Architecture and System Prompt Generation

# Skill Architecture and System Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompt/prompt.go](agent/prompt/prompt.go)
- [agent/prompt/prompt_test.go](agent/prompt/prompt_test.go)
- [agent/skills/bundle_test.go](agent/skills/bundle_test.go)
- [agent/skills/embed.go](agent/skills/embed.go)
- [cmd/aiscan/modes.go](cmd/aiscan/modes.go)
- [cmd/aiscan/modes_test.go](cmd/aiscan/modes_test.go)
- [internal/architecture/architecture_test.go](internal/architecture/architecture_test.go)
- [pkg/exts/okf/extension.go](pkg/exts/okf/extension.go)
- [pkg/exts/prompt/defaults.go](pkg/exts/prompt/defaults.go)
- [pkg/exts/prompt/extension_test.go](pkg/exts/prompt/extension_test.go)
- [pkg/exts/scanner/prompt_cyber.go](pkg/exts/scanner/prompt_cyber.go)
- [pkg/exts/scanner/prompt_cyber_test.go](pkg/exts/scanner/prompt_cyber_test.go)
- [pkg/exts/scanner/skills/cyber/SKILL.md](pkg/exts/scanner/skills/cyber/SKILL.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/curl.md](pkg/exts/scanner/skills/cyber/okf/easm/curl.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md](pkg/exts/scanner/skills/cyber/okf/easm/gogo.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/index.md](pkg/exts/scanner/skills/cyber/okf/easm/index.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/katana.md](pkg/exts/scanner/skills/cyber/okf/easm/katana.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/neutron.md](pkg/exts/scanner/skills/cyber/okf/easm/neutron.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/passive.md](pkg/exts/scanner/skills/cyber/okf/easm/passive.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/proton.md](pkg/exts/scanner/skills/cyber/okf/easm/proton.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md](pkg/exts/scanner/skills/cyber/okf/easm/scan.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/spray.md](pkg/exts/scanner/skills/cyber/okf/easm/spray.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md](pkg/exts/scanner/skills/cyber/okf/easm/zombie.md)
- [pkg/exts/scanner/skills/scan/verify.md](pkg/exts/scanner/skills/scan/verify.md)
- [pkg/exts/skills/library.go](pkg/exts/skills/library.go)
- [pkg/web/service/endpoints_test.go](pkg/web/service/endpoints_test.go)
- [tools/scan/prompt.go](tools/scan/prompt.go)

</details>



This page details the architecture of the skill system within the Cyber Harness, focusing on how skills are structured, embedded, and used to dynamically generate system prompts for LLM agents. It covers the directory structure, the `SKILL.md` format, OKF-style tool documentation, skill embedding mechanisms, dynamic system prompt generation via `BuildSystemPrompt` and `SystemPromptFunc`, the `PromptConfig` structure, injection of loaded skills, constraints in scanner agent mode, and the verification standard protocol.

## Skill Directory Structure and `SKILL.md` Format

Skills are organized within the `skills/` directory. Each skill typically resides in its own subdirectory, containing a `SKILL.md` file that defines the skill's metadata and instructions. This markdown file serves as the primary documentation for the LLM agent, guiding its behavior and tool usage.

The `SKILL.md` files utilize YAML frontmatter for metadata, followed by markdown content for detailed instructions.

```yaml
---
name: cyber
description: Use this skill for AIScan's attack surface management and penetration-testing capabilities...
---

# AIScan ASM and Penetration Testing
...
```
The frontmatter includes:
*   `name`: The unique identifier for the skill (e.g., `cyber`).
*   `description`: A brief summary of the skill's purpose.
*   `internal`: A boolean indicating if the skill is for internal use and should not be exposed directly to the agent [agent/skills/embed.go:30-31]().
*   `agent`, `agent_max_turns`, `agent_model`, `agent_background`: Parameters for configuring sub-agents that might use this skill [agent/skills/embed.go:32-35]().

The main body of the `SKILL.md` provides detailed instructions, tool usage guidelines, and operational procedures. For example, `pkg/exts/scanner/skills/cyber/SKILL.md` describes the general execution tools, ASM and penetration tools, user tool restrictions, scanner pseudo-commands, scan output consumption, report generation, and execution environment.

Sources:
- [pkg/exts/scanner/skills/cyber/SKILL.md:1-4]()
- [agent/skills/embed.go:30-35]()

## OKF-style Tool Documentation

The Cyber Harness adopts a mechanism inspired by the Open Knowledge Foundation (OKF) for documenting tools and concepts. This involves using concept files with YAML frontmatter, `index.md` listings, and bundle-relative links. While not fully OKF spec-compliant, it borrows the structure to organize externally produced markdown. The `pkg/exts/okf` package contributes the OKF prompt policy and validation commands [pkg/exts/okf/extension.go:1-2]().

For instance, detailed flags and usage for scanner pseudo-commands like `scan`, `gogo`, `spray`, `zombie`, `neutron`, and `proton` are documented in OKF-style tool concept files under `cyber://skills/cyber/okf/easm/<command>.md`. These files are loaded automatically when the corresponding pseudo-command is invoked.

Example of an OKF-style tool playbook:
```markdown
---
type: Tool Playbook
title: scan
description: Use this playbook when working with scan for the multi-stage aiscan pipeline...
tags: [easm, pipeline]
status: stable
---

# Scan

Scan is the multi-stage orchestration pipeline in aiscan.
...
```
This structure helps the LLM agent understand the capabilities and usage of each tool. The `okfPolicy` constant defines the guidelines for creating and modifying Markdown files in OKF 0.2 knowledge bundle format [pkg/exts/okf/extension.go:56-60]().

Sources:
- [pkg/exts/scanner/skills/cyber/SKILL.md:47-49]()
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:1-12]()
- [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md:1-11]()
- [pkg/exts/scanner/skills/cyber/okf/easm/index.md:1-3]()
- [pkg/exts/okf/extension.go:1-2]()
- [pkg/exts/okf/extension.go:56-60]()

## Skill Embedding (`agent/skills/embed.go`)

The `agent/skills` package is responsible for loading and managing skills. Skills can be loaded from various sources, including project directories, agent-specific directories, and CLI-specified paths.

The `agent/skills/embed.go` file contains the logic for loading skills at runtime.

The `LoadFrom` function [agent/skills/embed.go:95-140]() resolves project skill directories and relative CLI paths. It iterates through `SkillDir` entries, which pair a project-relative skills directory with its source label [agent/skills/embed.go:87-92]().

```go
type Skill struct {
	Name        string
	Description string
	Location    string
	BaseDir     string
	Internal    bool
	Source      SkillSource

	Agent           bool
	AgentMaxTurns   int
	AgentModel      string
	AgentBackground bool
}
```
The `Skill` struct [agent/skills/embed.go:37-49]() stores metadata like `Name`, `Description`, `Location` (a URI like `cyber://skills/cyber/SKILL.md`), and `Internal` status.

The `LoadFromDir` function [agent/skills/embed.go:143-180]() loads skills from a local directory, where each subdirectory with a `SKILL.md` file is considered a skill. The `LoadFromFile` function [agent/skills/embed.go:183-201]() loads a single skill from a markdown file path.

The `Store` struct [agent/skills/embed.go:69-74]() holds all loaded skills, providing methods to retrieve them by name and read their content. The `ReadVirtual` and `ReadVirtualBody` methods [agent/skills/embed.go:300-319]() allow accessing skill content using virtual URIs (e.g., `cyber://skills/cyber/SKILL.md`), abstracting away the underlying storage mechanism.

Sources:
- [agent/skills/embed.go:37-49]()
- [agent/skills/embed.go:69-74]()
- [agent/skills/embed.go:87-92]()
- [agent/skills/embed.go:95-140]()
- [agent/skills/embed.go:143-180]()
- [agent/skills/embed.go:183-201]()
- [agent/skills/embed.go:300-319]()
- [agent/skills/bundle_test.go:10-42]()

### Skill Loading and Storage
```mermaid
graph TD
    subgraph "Skill Sources"
        C[Project Skills (.cyber/skills)] --> LoadFromDir
        D[Agent Skills (.agent/skills)] --> LoadFromDir
        E[CLI Paths (-s path)] --> LoadFromDir/LoadFromFile
        F[Bundled Skills (pkg/exts/skills)] --> AddBundle
    end

    subgraph "Skill Loading Process"
        LoadFromDir["LoadFromDir(dirPath, source)"]
        LoadFromFile["LoadFromFile(filePath)"]
        LoadFrom["LoadFrom(directory, projectDirs, cliPaths, bundles...)"]
        AddBundle["Store.Add(bundles...)"]
    end

    LoadFrom --> G{Combine and Override}
    G --> NewStore["NewStore(allSkills)"]
    NewStore --> H[SkillStore (byName map)]
    AddBundle --> H

    subgraph "Skill Access"
        H --> I[Store.ByName(name)]
        H --> J[Store.ReadBody(name)]
        H --> K[Store.ReadVirtual(uri)]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style LoadFromDir fill:#ccf,stroke:#333,stroke-width:2px
    style LoadFromFile fill:#ccf,stroke:#333,stroke-width:2px
    style LoadFrom fill:#ccf,stroke:#333,stroke-width:2px
    style AddBundle fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style NewStore fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#eee,stroke:#333,stroke-2px
    style J fill:#eee,stroke:#333,stroke-2px
    style K fill:#eee,stroke:#333,stroke-2px
```
Title: Skill Loading and Storage Architecture

Sources:
- [agent/skills/embed.go:95-140]()
- [agent/skills/embed.go:143-180]()
- [agent/skills/embed.go:183-201]()
- [agent/skills/embed.go:203-207]()
- [agent/skills/embed.go:227-237]()
- [agent/skills/embed.go:300-319]()
- [pkg/exts/skills/library.go:48-62]()

## Dynamic System Prompt Generation

The system prompt is dynamically generated for each LLM agent turn, incorporating various contextual elements, available tools, and loaded skills. This ensures the agent receives up-to-date and relevant instructions.

The core logic for system prompt generation resides in `agent/prompt/prompt.go` and `pkg/exts/prompt/defaults.go`.

### `PromptConfig`

The `agent/prompt.Context` struct [agent/prompt/prompt.go:47-55]() is the typed render input shared by the built-in prompt targets. It contains:
*   `Target`: Identifies the specific prompt being built (e.g., `MainSystem`, `EvaluatorSystem`).
*   `Agent`: `AgentContext` provides details about the agent, its environment, tools, and skills.
*   `Evaluation`: `EvaluationContext` for evaluator prompts.
*   `Compaction`: `CompactionContext` for compaction prompts.
*   `Payload`: Carries target-specific input owned by the contributing extension.

The `AgentContext` struct [agent/prompt/prompt.go:57-72]() includes:
*   `Name`, `Model`, `NodeName`, `CommandName`: Agent identification.
*   `OS`, `Arch`, `Hostname`, `Now`, `Windows`: Environment details.
*   `Tools`: A list of `Tool` structs (Name, Description) [agent/prompt/prompt.go:74-77]().
*   `CommandDocs`: Documentation for commands.
*   `Skills`: A list of `Skill` structs (Name, Description, Location) [agent/prompt/prompt.go:79-83]().
*   `LoadedSkills`: A list of `LoadedSkill` structs (Name, Body) [agent/prompt/prompt.go:85-88](), where the full body of the skill is directly embedded into the prompt.
*   `Instructions`: General instructions for the agent.

Sources:
- [agent/prompt/prompt.go:47-55]()
- [agent/prompt/prompt.go:57-72]()
- [agent/prompt/prompt.go:74-77]()
- [agent/prompt/prompt.go:79-83]()
- [agent/prompt/prompt.go:85-88]()

### `BuildSystemPrompt` and `SystemPromptFunc`

The `agent/prompt.Registry` [agent/prompt/prompt.go:236-239]() manages prompt contributions. The `Build` method [agent/prompt/prompt.go:300-319]() of the `Registry` is responsible for assembling the final system prompt string. It takes an `agent/prompt.Context` as input.

The `pkg/exts/prompt` package provides default contributions to the prompt system. The `buildAgentPrompt` function [pkg/exts/prompt/defaults.go:57-76]() installs the neutral main-system skeleton, which includes sections for identity, environment, tools, skills, and loaded skills. Extensions can then replace or add their own sections.

The prompt is constructed by rendering various sections:
*   **Identity**: `renderIdentity` [pkg/exts/prompt/defaults.go:78-80]() provides a general introduction (e.g., "You are the agent operating inside a cyber-harness runtime.").
*   **Environment**: `RenderEnvironment` [pkg/exts/prompt/defaults.go:83-107]() details the operating system, current time, hostname, node, and shell information.
*   **Available Tools**: `RenderTools` [pkg/exts/prompt/defaults.go:110-120]() lists tools from `input.Agent.Tools`.
*   **Available Skills**: `RenderSkills` [pkg/exts/prompt/defaults.go:123-135]() presents a list of skills from `input.Agent.Skills` in an XML-like `<available_skills>` block.
*   **Loaded Skills**: `RenderLoadedSkills` [pkg/exts/prompt/defaults.go:143-151]() directly embeds the bodies of skills from `input.Agent.LoadedSkills`.

Sources:
- [agent/prompt/prompt.go:236-239]()
- [agent/prompt/prompt.go:300-319]()
- [pkg/exts/prompt/defaults.go:57-76]()
- [pkg/exts/prompt/defaults.go:78-80]()
- [pkg/exts/prompt/defaults.go:83-107]()
- [pkg/exts/prompt/defaults.go:110-120]()
- [pkg/exts/prompt/defaults.go:123-135]()
- [pkg/exts/prompt/defaults.go:143-151]()
- [pkg/exts/prompt/extension_test.go:37-43]()

### System Prompt Generation Flow
```mermaid
graph TD
    A[Agent Loop] --> B{Call Prompt Resolver}
    B --> C[agent/prompt.Registry.Build(ctx, promptCtx)]

    subgraph "Prompt Context (agent/prompt.Context)"
        C --> C1[Target (e.g., MainSystem)]
        C --> C2[AgentContext (Name, OS, Tools, Skills, LoadedSkills)]
        C --> C3[EvaluationContext]
        C --> C4[CompactionContext]
    end

    C --> D[Create agent/prompt.Document]
    D --> E{Apply Contributions (in order)}

    subgraph "Default Contributions (pkg/exts/prompt/defaults.go)"
        E --> E1[prompt.defaults.agent (buildAgentPrompt)]
        E1 --> E1a[SectionIdentity (renderIdentity)]
        E1 --> E1b[SectionEnvironment (RenderEnvironment)]
        E1 --> E1c[SectionTools (RenderTools)]
        E1 --> E1d[SectionSkills (RenderSkills)]
        E1 --> E1e[SectionLoadedSkills (RenderLoadedSkills)]
        E --> E2[prompt.defaults.evaluator.system]
        E --> E3[prompt.defaults.evaluator.request]
        E --> E4[prompt.defaults.compact.system]
        E --> E5[prompt.defaults.compact.request]
        E --> E6[prompt.defaults.compact.prefix]
    end

    subgraph "Extension Contributions (e.g., pkg/exts/okf)"
        E --> F1[okf.markdown (applyPolicy)]
    end

    E --> G[Render Document Sections]
    G --> H[Generated System Prompt String]
    H --> I[LLM Agent]

    style A fill:#afa,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style E1 fill:#eee,stroke:#333,stroke-2px
    style E1a fill:#ddd,stroke:#333,stroke-1px
    style E1b fill:#ddd,stroke:#333,stroke-1px
    style E1c fill:#ddd,stroke:#333,stroke-1px
    style E1d fill:#ddd,stroke:#333,stroke-1px
    style E1e fill:#ddd,stroke:#333,stroke-1px
    style E2 fill:#eee,stroke:#333,stroke-2px
    style E3 fill:#eee,stroke:#333,stroke-2px
    style E4 fill:#eee,stroke:#333,stroke-2px
    style E5 fill:#eee,stroke:#333,stroke-2px
    style E6 fill:#eee,stroke:#333,stroke-2px
    style F1 fill:#eee,stroke:#333,stroke-2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#afa,stroke:#333,stroke-width:2px
```
Title: Dynamic System Prompt Generation

Sources:
- [agent/prompt/prompt.go:300-319]()
- [pkg/exts/prompt/defaults.go:57-76]()
- [pkg/exts/okf/extension.go:40-43]()

## Loaded Skills Injection

The `agent/prompt.Context` allows for two ways of including skills:
1.  **`Skills`**: A list of `agent/prompt.Skill` objects. These are presented to the agent as a list of available skills with their names, descriptions, and locations (URIs). The agent is instructed to use the `read` tool to load the full content of these skills when needed [pkg/exts/prompt/defaults.go:126-127](). This approach saves context window space by not embedding the full skill body unless explicitly requested by the agent.
2.  **`LoadedSkills`**: A list of `agent/prompt.LoadedSkill` objects, where the `Body` field contains the full markdown content of the skill. These skills are directly embedded into the system prompt by `RenderLoadedSkills` [pkg/exts/prompt/defaults.go:143-151](). This is useful for critical skills that the agent needs to have immediately available without an explicit `read` action. For example, the base `cyber` skill is often pre-loaded this way.

The `TestDefaultPromptRendersSkills` test [pkg/exts/prompt/extension_test.go:115-141]() demonstrates how `LoadedSkills` are injected into the prompt.

Sources:
- [agent/prompt/prompt.go:79-83]()
- [agent/prompt/prompt.go:85-88]()
- [pkg/exts/prompt/defaults.go:126-127]()
- [pkg/exts/prompt/defaults.go:143-151]()
- [pkg/exts/prompt/extension_test.go:115-141]()

## Scanner Agent Mode Constraints

When an agent is operating in a specialized scanner mode (e.g., `aiscan gogo --ai`), the system prompt adapts to provide specific instructions. This is handled by setting `agentsession.Config.PromptTarget` to `scan.ScannerSystemTarget` and `agentsession.Config.CommandName` to the scanner command, and `SkipBaseSkills` to true [cmd/aiscan/modes.go:137-141]().

The `pkg/exts/scanner` package contributes specific prompt sections for scanner agents. For example, `pkg/exts/scanner/prompt_cyber.go` defines the `scannerIdentity` [pkg/exts/scanner/prompt_cyber.go:29-31]() and `scannerPrinciples` [pkg/exts/scanner/prompt_cyber.go:33-35]() functions, which replace the default identity and add scanner-specific principles.

The preamble changes to:
```
You are the {{.CommandName}} analysis agent inside AIScan, a Cyber Harness for realistic cybersecurity benchmarks. Execute the requested scanner command using the bash tool, analyze the evidence, and return the results.

Use the selected scanner's documented output flags when you need structured data. Scanner flags are command-specific; do not transfer a flag from another scanner. Without a specific user intent, follow the {{.CommandName}} skill guidelines to decide what analysis to perform.
```
This preamble [pkg/exts/scanner/prompt_cyber.go:37-42]() emphasizes the agent's role as an analysis agent for a specific scanner, instructing it to use `bash` for execution and adhere to scanner-specific output flags and skill guidelines. It also includes a "Scanner Agent Constraints" section [pkg/exts/scanner/prompt_cyber.go:84]() (defined in `scannerConstraints` [pkg/exts/scanner/prompt_cyber.go:84]()).

The `TestDirectScannerAIUsesProfileRuntime` test [cmd/aiscan/modes_test.go:92-118]() verifies that the scanner agent mode correctly sets the prompt target and command name.

Sources:
- [cmd/aiscan/modes.go:137-141]()
- [cmd/aiscan/modes_test.go:92-118]()
- [pkg/exts/scanner/prompt_cyber.go:29-31]()
- [pkg/exts/scanner/prompt_cyber.go:33-35]()
- [pkg/exts/scanner/prompt_cyber.go:37-42]()
- [pkg/exts/scanner/prompt_cyber.go:84]()
- [pkg/exts/scanner/prompt_cyber.go:84]()
- [tools/scan/prompt.go:6-8]()

## Verification Standard Protocol

The `cyber` skill, particularly `cyber://skills/cyber/reference/report.md`, defines a strict verification standard protocol for reporting security findings. This protocol guides the agent on how to categorize, annotate, and report vulnerabilities based on the level of verification.

Key aspects of the verification standard include:
*   **Report Structure**: Reports are structured as OKF-style bundles with an `index.md` and `findings/<result_id>.md` files.
*   **Finding Identity**: Findings are identified by their `result_id`, a content-addressed artifact ID.
*   **Frontmatter for Findings**: Each `findings/<result_id>.md` includes YAML frontmatter with `type`, `title`, `severity`, `status` (confirmed, unverified, dismissed), `verified` (by whom and when), `sources` (e.g., `mitm` flows, PoC templates), and `tags`.
*   **Markdown Annotations**: Specific markdown annotations convey verification status:
    *   `**[verified]**`: Active probing confirmed the loot.
    *   `~~...~~ *(not confirmed)*`: Active probing did not support the claim.
    *   `**[inconclusive]**` or `[ai:inconclusive]`: Verification could not reach a conclusion.
    *   `[sniper]` / `[ai:info]`: CVE intelligence from fingerprints, not proof.
    *   `[fingerprint]`: Technology identification.
    *   Unannotated `[vuln]` / `[risk]`: Scanner lead without active verification.
*   **Non-Negotiable Rules**: A set of strict rules to prevent inflation of severity and ensure evidence-backed reporting. For example, "No executable PoC means no confirmed finding." and "Fingerprint != vulnerability."
*   **Publishing to IOA**: For IOA-bound sessions, confirmed findings are published as `checkpoint` messages using `ioa send checkpoint --kind finding` [pkg/exts/scanner/skills/cyber/okf/runtime/ioa-finding.md:38-43](), citing the `result_id`.

This protocol ensures consistency and reliability in the agent's security assessment reports.

Sources:
- [pkg/exts/scanner/skills/cyber/reference/report.md:1-115]()
- [pkg/exts/scanner/skills/cyber/okf/runtime/ioa-finding.md:38-43]()

---

# Page: Scan and IOA Skills Reference

# Scan and IOA Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/embed_test.go](agent/skills/embed_test.go)
- [docs/README.md](docs/README.md)
- [docs/architecture/composition.md](docs/architecture/composition.md)
- [docs/architecture/context.md](docs/architecture/context.md)
- [docs/architecture/execution.md](docs/architecture/execution.md)
- [docs/ioa.md](docs/ioa.md)
- [docs/user/knowledge.md](docs/user/knowledge.md)
- [docs/user/tools.md](docs/user/tools.md)
- [pkg/exts/scanner/skills/cyber/SKILL.md](pkg/exts/scanner/skills/cyber/SKILL.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/curl.md](pkg/exts/scanner/skills/cyber/okf/easm/curl.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md](pkg/exts/scanner/skills/cyber/okf/easm/gogo.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/index.md](pkg/exts/scanner/skills/cyber/okf/easm/index.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/katana.md](pkg/exts/scanner/skills/cyber/okf/easm/katana.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/neutron.md](pkg/exts/scanner/skills/cyber/okf/easm/neutron.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/passive.md](pkg/exts/scanner/skills/cyber/okf/easm/passive.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/proton.md](pkg/exts/scanner/skills/cyber/okf/easm/proton.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md](pkg/exts/scanner/skills/cyber/okf/easm/scan.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/spray.md](pkg/exts/scanner/skills/cyber/okf/easm/spray.md)
- [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md](pkg/exts/scanner/skills/cyber/okf/easm/zombie.md)
- [pkg/exts/scanner/skills/scan/verify.md](pkg/exts/scanner/skills/scan/verify.md)

</details>



This page details the various skill documents available within the Cyber Harness platform, covering both security scanning capabilities and Inter-Operator Agent (IOA) collaboration. These skills guide the AI agent's behavior, tool usage strategies, and verification standards.

## Scan Pipeline Skills

The scan pipeline skills define the high-level strategies for different phases of a security scan, from initial verification to deep testing and fuzzing.

### Verify Skill

The `verify` skill [pkg/exts/scanner/skills/scan/verify.md:1-80]() is central to validating scanner output. It emphasizes that scanner output provides leads, not proof, and requires independent, reproducible evidence to confirm a finding.

**Core Rule**: Never report a vulnerability as `confirmed` from scanner output alone [pkg/exts/scanner/skills/scan/verify.md:6-6](). A confirmed finding needs independent, reproducible evidence that demonstrates both the behavior and the security impact [pkg/exts/scanner/skills/scan/verify.md:7-8]().

**Evidence Standard**: The skill outlines preferred evidence types, such as captured traffic via `mitm` [pkg/exts/scanner/skills/scan/verify.md:23-26]() and Proof-of-Concept (PoC) as a Nuclei template executed with `neutron` [pkg/exts/scanner/skills/scan/verify.md:27-30](). It also specifies when exceptions are allowed, for example, for non-HTTP protocols or multi-step interactive flows [pkg/exts/scanner/skills/scan/verify.md:31-33]().

**Status Determination**: Findings are classified as `confirmed`, `info`, `not_confirmed`, or `inconclusive` based on the evidence [pkg/exts/scanner/skills/scan/verify.md:61-67]().

**Output Format**: When verification is complete, the `finish` tool is called. The summary must start with a structured header line: `status:<status> | target:<host:port or URL> | <one-sentence title>` [pkg/exts/scanner/skills/scan/verify.md:70-80]().

Sources:
- [pkg/exts/scanner/skills/scan/verify.md:1-80]()

### Sniper Skill

The `sniper` skill (not fully provided in the prompt, but referenced) focuses on identifying known public vulnerabilities based on discovered fingerprints.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:68-68]()
- [pkg/exts/scanner/skills/scan/verify.md:59-59]()

### Deep Testing Skill

The `deep` testing skill (not fully provided in the prompt, but referenced) is used for dynamic assessment after web endpoints or fingerprinted assets are discovered. It guides the agent in deciding which leads require deeper manual or browser-backed validation.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:77-77]()

### Fuzz Skill

The `fuzz` skill (not fully provided in the prompt, but referenced) focuses on post-scan parameter review, identifying inputs that deserve focused validation.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:78-78]()

### Agent Skill

The `agent` skill (not fully provided in the prompt, but referenced) outlines the execution flow for running scanner commands, analyzing results, and reporting findings.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:67-70]()

## Individual Tool Skills

These skills provide detailed guidance on using specific security scanning tools integrated into Cyber Harness.

### Gogo Skill

The `gogo` skill [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md]() is used for host, port, service, and banner discovery. Its output is considered exposure evidence, not a vulnerability [pkg/exts/scanner/skills/scan/verify.md:55-55]().

Sources:
- [pkg/exts/scanner/skills/scan/verify.md:55-55]()
- [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md]()

### Spray Skill

The `spray` skill [pkg/exts/scanner/skills/cyber/okf/easm/spray.md:1-35]() is used for web probing, HTTP fingerprints, exposed paths, and application analysis. Its output (fingerprints and paths) is considered attack-surface intelligence, not proof [pkg/exts/scanner/skills/scan/verify.md:56-56]().

**Capabilities**: It probes URLs, collects status codes, titles, content lengths, redirects, and headers. It matches web fingerprints, components, CMS, and frameworks. It also discovers common files, interesting paths, and exposed resources [pkg/exts/scanner/skills/cyber/okf/easm/spray.md:15-20]().

**Usage**: It is used when the task involves web identity, exposed resources, or HTTP evidence [pkg/exts/scanner/skills/cyber/okf/easm/spray.md:30-31]().

Sources:
- [pkg/exts/scanner/skills/scan/verify.md:56-56]()
- [pkg/exts/scanner/skills/cyber/okf/easm/spray.md:1-35]()

### Neutron Skill

The `neutron` skill [pkg/exts/scanner/skills/cyber/okf/easm/neutron.md]() is used for template-based Proof-of-Concept (PoC) execution. Template matches are considered leads requiring independent validation [pkg/exts/scanner/skills/scan/verify.md:57-57]().

Sources:
- [pkg/exts/scanner/skills/scan/verify.md:57-57]()
- [pkg/exts/scanner/skills/cyber/okf/easm/neutron.md]()

### Zombie Skill

The `zombie` skill [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md:1-69]() is for weak credential testing. A successful `zombie` run requires evidence of valid authentication or authenticated content; an HTTP 200 status alone is not sufficient [pkg/exts/scanner/skills/scan/verify.md:58-58]().

**Capabilities**: It tests supported network services for weak credentials, reporting service URI, protocol, host, port, module, username, password, and authentication results [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md:14-17]().

**Usage**: It provides common usage examples for various services like MySQL, SSH, Redis, RabbitMQ, Tomcat, and Telnet [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md:23-31](). Key flags include `-i` for target, `-s` for service name, `-u` for usernames, `-p` or `--pwd` for passwords, `-I` for target file, `--top N` for common passwords, and `--concurrency N` for concurrent connections [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md:33-45]().

Sources:
- [pkg/exts/scanner/skills/scan/verify.md:58-58]()
- [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md:1-69]()

### Proton Skill

The `proton` skill [pkg/exts/scanner/skills/cyber/okf/easm/proton.md]() is used for sensitive information scanning.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/proton.md]()

### Katana Skill

The `katana` skill [pkg/exts/scanner/skills/cyber/okf/easm/katana.md]() is a parameter-aware web crawler for deep web crawling and full parameter discovery.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/katana.md]()

### Playwright Skill

The `playwright` skill (not fully provided in the prompt, but referenced) provides guidance on using the `playwright` pseudo-command for headless browsing, screenshots, network capture, and interactive vulnerability verification.

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:55-56]()
- [pkg/exts/scanner/skills/cyber/okf/easm/spray.md:40-40]()

### Passive Skill

The `passive` skill [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:1-98]() uses `uncover` for cyberspace search to expand domains/ICPs into IPs, URLs, and ports.

**Sources**: It lists various cyberspace recon sources like FOFA, Hunter, Shodan, Censys, etc., and their corresponding credentials [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:18-35]().

**When to Use**: It's recommended for expanding domains/ICPs into cyberspace assets before active scanners, but skipped if concrete IPs or private ranges are already provided [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:40-45]().

**Usage and Output**: It provides examples of using `passive` with different sources and query strings [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:48-53](), and describes the JSON output formats for FOFA, Hunter, and other sources [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:58-81]().

**Typical Pipeline**: A common pipeline involves using `passive` to get IPs/URLs, then feeding them into `gogo`, `spray`, or `katana` for active scanning [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:84-86]().

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/passive.md:1-98]()

### Curl Tool

The `curl` tool [pkg/exts/scanner/skills/cyber/okf/easm/curl.md:1-54]() is cyber's pure-Go HTTP client. It exposes a curl-shaped flag surface and routes requests through the runner proxy, attributing them by tool-call ID and capturing them as HTTP evidence [pkg/exts/scanner/skills/cyber/okf/easm/curl.md:11-16]().

**Capabilities**: It sends HTTP requests with explicit methods, headers, and bodies. It supports form data, redirects, cookies, and overriding User-Agent and headers. It can include response headers, dump them separately, write the body to a file, and report outcome fields [pkg/exts/scanner/skills/cyber/okf/easm/curl.md:18-31]().

**Usage**: It is used exactly like the system `curl` tool [pkg/exts/scanner/skills/cyber/okf/easm/curl.md:11-12]().

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/curl.md:1-54]()
- [pkg/exts/scanner/skills/scan/verify.md:11-11]()

## IOA Skills

IOA (Inter-Operator Agent) skills facilitate coordination between agents through shared message spaces.

### IOA Client and Server Extensions

The `ioa` documentation [docs/ioa.md:1-150]() describes the client and server extensions for IOA.

**Client Operations**: Agents can send messages (`ioa send`), reply to messages (`--ref-messages`), wait for new messages (`inbox_wait`), read historical messages (`ioa read`), and interrupt current work (`--interrupt`) [docs/ioa.md:9-13]().

**Client Assembly**: The client extension (`pkg/exts/ioa/client`) handles local or external client connections, message reception, session routing, and commands [docs/ioa.md:23-24]().

**Dispatch, Return, and Communication**: Messages are dispatched, and results are returned or notifications sent to parent tasks. Parent and child tasks share a Node ID, distinguished by Session ID [docs/ioa.md:39-46]().

**Skills**: The client provides a static `skills.Bundle` [docs/ioa.md:116-116](). Skill documents include `cyber://skills/ioa/SKILL.md` for usage instructions and `ioa://skills/<checkpoint|handoff|swarm|team>/SKILL.md` for protocol definitions [docs/ioa.md:120-121]().

Sources:
- [docs/ioa.md:1-150]()

## Runtime Skills

The `cyber` skill [pkg/exts/scanner/skills/cyber/SKILL.md:1-111]() provides an overview of the Cyber Harness's built-in attack surface management (ASM) and penetration-testing capabilities, including general execution tools, scanner pseudo-commands, and utilities.

**General Execution Tools**: These include `read`, `write`, `glob` for file operations, `bash` for shell commands and pseudo-commands, `web_search` for web searches, `fetch` for URL content, and `record` (optional) for screen capture [pkg/exts/scanner/skills/cyber/SKILL.md:14-19]().

**ASM and Penetration Tools**:
- **Scanners (all builds)**: `scan` (multi-stage pipeline), `gogo` (host/port/service discovery), `spray` (web probing), `zombie` (weak credential checks), `neutron` (template POC execution), `proton` (sensitive information scanning) [pkg/exts/scanner/skills/cyber/SKILL.md:39-45]().
- **Scanners (full-build only)**: `passive` (cyberspace search), `katana` (deep web crawling), `playwright` (headless Chromium browser) [pkg/exts/scanner/skills/cyber/SKILL.md:49-56]().
- **Utilities**: `arsenal` (security tool package manager), `cyberhub` (fingerprint/POC search), `tmux` (session management), `proxy` (proxy nodes and proxied execution) [pkg/exts/scanner/skills/cyber/SKILL.md:58-63]().

**Execution Environment**: `bash` accepts `command`, `wait`, and `timeout`. Every command runs in a tmux session. Pseudo-commands run in-process, others as shell commands in a PTY [pkg/exts/scanner/skills/cyber/SKILL.md:75-76](). It supports single pipes (`|`) but not redirections (`>`, `>>`), logical OR (`||`), or command chaining (`&&`, `;`) for pseudo-commands [pkg/exts/scanner/skills/cyber/SKILL.md:88-102]().

Sources:
- [pkg/exts/scanner/skills/cyber/SKILL.md:1-111]()

### Arsenal Skill

The `arsenal` skill [pkg/exts/scanner/skills/cyber/SKILL.md:58-59]() refers to the security tool package manager. It allows listing available tools with `arsenal list` [pkg/exts/scanner/skills/cyber/SKILL.md:59-59]().

Sources:
- [pkg/exts/scanner/skills/cyber/SKILL.md:58-59]()

### Cyberhub Skill

The `cyberhub` skill [pkg/exts/scanner/skills/cyber/SKILL.md:60-60]() is used to search fingerprints and POC templates, for example, `cyberhub search --finger <name>` [pkg/exts/scanner/skills/cyber/SKILL.md:60-60]().

Sources:
- [pkg/exts/scanner/skills/cyber/SKILL.md:60-60]()

## Arsenal/Cyberhub Skill References

### Scan Playbook

The `scan` playbook [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:1-89]() describes the multi-stage orchestration pipeline in Cyber Harness.

**Capabilities**: It combines discovery, web probing, weak credential checks, and POC execution. It produces discovered targets, services, web endpoints, fingerprints, weak credentials, POC matches, errors, and final stats [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:16-20]().

**Usage**: It provides common usage examples for single targets (`-i`) and target list files (`-l`), emphasizing the difference between them [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:24-59]().

**AI Features**: It supports AI features like `--verify=on` for AI verification of findings and `--sniper` for fingerprint vulnerability intelligence [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:38-40]().

**Scan Profiles**: `quick` and `full` profiles are available, with `full` adding more comprehensive checks and Katana crawling [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:61-66]().

**AI Sub-Skills**: It references `verify.md`, `sniper.md`, `deep.md`, and `fuzz.md` as independent AI sub-skills [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:74-79]().

Sources:
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md:1-89]()

### Diagram: Scan Pipeline Skills Overview

```mermaid
graph TD
    subgraph "Scan Pipeline Skills"
        A[Verify Skill] --> B{Scanner Output}
        B --> C[Sniper Skill]
        B --> D[Deep Testing Skill]
        B --> E[Fuzz Skill]
        C --> F{Vulnerability Intelligence}
        D --> G{Dynamic Assessment Leads}
        E --> H{Parameter Review Leads}
        F --> I[Report Skill]
        G --> I
        H --> I
        A --> I
    end

    subgraph "Individual Tool Skills"
        J[Gogo Skill]
        K[Spray Skill]
        L[Neutron Skill]
        M[Zombie Skill]
        N[Proton Skill]
        O[Katana Skill]
        P[Playwright Skill]
        Q[Passive Skill]
        R[Curl Tool]
    end

    subgraph "IOA Skills"
        S[IOA Skill Document] --> T[IOA Finding Skill]
    end

    subgraph "Runtime Skills"
        U[Arsenal Skill]
        V[Tmux Skill]
        W[Proxy Skill]
        X[Mitm Skill]
        Y[Cyberhub Skill]
        Z[Fetch Skill]
        AA[Loop Skill]
    end

    subgraph "Arsenal/Cyberhub References"
        I --> BB[Report Generation]
    end

    J -- "Port/Service Discovery" --> B
    K -- "Web Probing/Fingerprinting" --> B
    L -- "Template PoC Execution" --> B
    M -- "Weak Credential Testing" --> B
    N -- "Sensitive Info Scanning" --> B
    O -- "Web Crawling/Parameter Discovery" --> B
    P -- "Headless Browser Automation" --> D
    Q -- "Cyberspace Recon" --> B
    R -- "HTTP/TCP Checks" --> A

    S -- "Agent Coordination" --> T
    T -- "Publish Findings" --> BB

    U -- "Tool Management" --> J
    U -- "Tool Management" --> K
    U -- "Tool Management" --> L
    U -- "Tool Management" --> M
    U -- "Tool Management" --> N
    U -- "Tool Management" --> O
    U -- "Tool Management" --> P
    U -- "Tool Management" --> Q
    U -- "Tool Management" --> R
    U -- "Tool Management" --> Y

    Y -- "Fingerprint/PoC Search" --> C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [pkg/exts/scanner/skills/scan/verify.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/scan.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/gogo.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/spray.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/neutron.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/zombie.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/proton.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/katana.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/passive.md]()
- [pkg/exts/scanner/skills/cyber/okf/easm/curl.md]()
- [pkg/exts/scanner/skills/cyber/SKILL.md]()
- [docs/ioa.md]()

### Diagram: IOA Message Flow and Coordination

```mermaid
graph TD
    subgraph "IOA Collaboration"
        A[Agent 1] -- "ioa send checkpoint" --> B(IOA Space)
        B -- "ioa read --listen" --> C[Agent 2]
        C -- "ioa send checkpoint (reply)" --> B
        B -- "ioa read --listen" --> A
        D[Human Reviewer] -- "ioa send checkpoint (status update)" --> B
    end

    subgraph "Message Structure"
        E[Message Envelope]
        F[Content Type: "checkpoint"]
        G[JSON Content Body]
        H["content" key]
        I[Optional Metadata: "kind", "targets"]
        J[Refs: "reply --to <msg_id>", "to --node <node_id>"]
    end

    subgraph "Coordination Rules"
        K["Read before write"]
        L["Claim before work"]
        M["Share as you go"]
        N["No noise"]
        O["Conflict resolution"]
    end

    A -- "ioa space join" --> B
    C -- "ioa space join" --> B

    E -- "Defines wire protocol" --> B
    F -- "Protocol Type" --> E
    G -- "Main Body" --> E
    H -- "Mandatory Text" --> G
    I -- "Additional Fields" --> G
    J -- "Routing/Context" --> E

    K -- "Guideline" --> A
    L -- "Guideline" --> A
    M -- "Guideline" --> A
    N -- "Guideline" --> A
    O -- "Guideline" --> A
    K -- "Guideline" --> C
    L -- "Guideline" --> C
    M -- "Guideline" --> C
    N -- "Guideline" --> C
    O -- "Guideline" --> C

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [docs/ioa.md:1-150]()

---

# Page: Headless Browser and Playwright

# Headless Browser and Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integration.md](docs/integration.md)
- [examples/acp/client/client.go](examples/acp/client/client.go)
- [examples/acp/client/client_test.go](examples/acp/client/client_test.go)
- [examples/acp/client/main.go](examples/acp/client/main.go)
- [examples/acp/server/main.go](examples/acp/server/main.go)
- [examples/rmcp/main.go](examples/rmcp/main.go)
- [examples/rmcp/main_test.go](examples/rmcp/main_test.go)
- [pkg/exts/browser/extension_test.go](pkg/exts/browser/extension_test.go)
- [tools/katana/katana.go](tools/katana/katana.go)
- [tools/katana/katana_test.go](tools/katana/katana_test.go)
- [tools/playwright/browser.go](tools/playwright/browser.go)
- [tools/playwright/recorder.go](tools/playwright/recorder.go)
- [tools/playwright/recorder_test.go](tools/playwright/recorder_test.go)
- [tools/scan/capability_katana.go](tools/scan/capability_katana.go)
- [tools/scan/capability_katana_test.go](tools/scan/capability_katana_test.go)

</details>



This page provides a high-level overview of the headless browser automation subsystem within the `aiscan` platform. This subsystem is crucial for security testing scenarios that involve client-side JavaScript, dynamic content, and complex user interactions. It comprises two main components: the `pkg/headless` engine, which provides a Go-based API for browser automation, and the `tools/playwright` integration, which offers a command-line interface for interactive browser control, session management, and recording.

The `pkg/headless` engine, built upon the `go-rod` library, enables programmatic control over a Chromium-based browser. It supports a wide range of page actions, request interception, and template-driven automation flows, making it suitable for automated vulnerability scanning and data extraction from web applications.

The `tools/playwright` component extends this capability by providing an interactive shell for browser-based security testing. It allows users to manually control a browser, record actions for later replay or template generation, and manage persistent browser sessions. This integration bridges the gap between automated scanning and manual exploration, offering a powerful environment for web security assessments.

For detailed information on the `pkg/headless` engine, including its architecture, page actions, and template execution, refer to [Headless Engine and Page Actions](#11.1). For specifics on the `tools/playwright` integration, such as session management, recording, and interactive commands, see [Playwright Tool Integration](#11.2).

## Headless Engine (`pkg/headless`)

The `pkg/headless` package provides the core functionality for headless browser automation. It leverages the `go-rod` library, a high-level driver for the Chrome DevTools Protocol (CDP), to interact with a Chromium instance. This engine is designed to execute sequences of browser actions defined in templates, enabling complex web interactions for security testing.

The central component is the `headless.Engine` struct, which manages the lifecycle of the browser instance, including launching, connecting, and closing it [pkg/headless/engine.go:21-32](). It can operate with an internally managed browser or connect to an externally provided one. The `headless.Page` struct wraps a `go-rod` page and is responsible for executing individual actions [pkg/headless/page.go:36-46](). It maintains state, including variables for template interpolation and a history of network requests.

A key feature of the `headless` engine is its ability to intercept and modify network requests and responses. This is achieved through `rod.HijackRouter` for modifications and a native CDP Fetch-domain based `headless.Hijack` for capture-only scenarios [pkg/headless/page.go:48-52](), allowing for advanced manipulation of web traffic during automation flows.

The engine supports a rich set of browser actions, such as navigation, clicking elements, typing text, taking screenshots, executing JavaScript, and waiting for various page events [pkg/headless/action_types.go:15-66](). These actions can be combined into complex sequences within templates, enabling sophisticated automation scenarios. Expressions within action arguments are evaluated using `neutron`'s DSL engine, allowing for dynamic values and functions [pkg/headless/expressions.go:20-26]().

For details on engine initialization, page lifecycle, action types, expression evaluation, and request interception, see [Headless Engine and Page Actions](#11.1).

### Headless Engine Architecture
```mermaid
graph TD
    subgraph "Headless Engine (pkg/headless)"
        E[headless.Engine] --> B(rod.Browser)
        E -- "Manages" --> I(headless.Instance)
        I -- "Creates" --> P(headless.Page)
        P -- "Executes" --> A(headless.Action)
        P -- "Intercepts" --> HR(rod.HijackRouter)
        P -- "Captures" --> H(headless.Hijack)
        A -- "Resolves expressions" --> EX(evaluateExpression)
        A -- "Uses selectors" --> S(selectorBy)
        P -- "Stores" --> HE(HistoryEntry)
        E -- "Configured by" --> HO(HeadlessOptions)
        E -- "Uses" --> HC(HTTP Client)
    end

    subgraph "External Libraries"
        B --> "Chrome DevTools Protocol"
        HR --> "Chrome DevTools Protocol"
        H --> "Chrome DevTools Protocol"
        EX --> "neutron/common.Evaluate"
    end

    style E fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style A fill:#ccf,stroke:#333,stroke-width:2px
    style HR fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style EX fill:#ffc,stroke:#333,stroke-width:2px
    style S fill:#ffc,stroke:#333,stroke-width:2px
    style HE fill:#eee,stroke:#333,stroke-width:1px
    style HO fill:#eee,stroke:#333,stroke-width:1px
    style HC fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
- [pkg/headless/engine.go:21-32]()
- [pkg/headless/page.go:36-46]()
- [pkg/headless/page.go:48-52]()
- [pkg/headless/action_types.go:15-66]()
- [pkg/headless/expressions.go:20-26]()

## Playwright Tool Integration (`tools/playwright`)

The `tools/playwright` package provides a command-line interface for interacting with the headless browser engine, offering capabilities for interactive security testing, session management, and action recording. This tool is designed to be a full-build-only feature, meaning it's available only in `aiscan-full` builds due to its dependency on a Chromium browser binary. The `playwright` command is registered as a tool within the `cyber` framework [pkg/exts/browser/extension_test.go:26-28]().

The `playwright.Command` struct implements the `commands.Command` interface, allowing it to be invoked as a pseudo-command within the `aiscan` agent [tools/playwright/browser.go:34-53](). It manages multiple browser sessions, each represented by a `playwright.Session` struct, enabling multi-step interactive workflows. Users can open, close, list, and attach to browser sessions, controlling them through a rich set of subcommands.

Key functionalities include:
- **Interactive Control**: Commands like `click`, `fill`, `evaluate`, `screenshot`, and `network` allow users to interact with web pages, extract data, and capture visual evidence [tools/playwright/browser.go:135-162]().
- **Session Management**: Persistent browser sessions can be created and managed, allowing for complex, multi-page interactions without losing state [tools/playwright/browser.go:110-124]().
- **Action Recording**: The tool can record user interactions and generate `nuclei`-compatible headless templates, facilitating the conversion of manual testing steps into automated scans [tools/playwright/recorder.go:20-31](). This feature is crucial for creating reproducible test cases and integrating manual findings into automated workflows.
- **Network Interception**: It provides commands to start, dump, and stop network traffic capture for a session, aiding in the analysis of web requests and responses [tools/playwright/browser.go:105]().

The `playwright` tool integrates with the `pkg/headless` engine by using `go-rod` for browser control. It translates user commands into `go-rod` operations and, when recording, maps them to `headless.ActionType` values for template generation [tools/playwright/recorder.go:117-178]().

For a detailed breakdown of browser session management, interactive commands, recording capabilities, and its role as a full-build-only feature, refer to [Playwright Tool Integration](#11.2).

### Playwright Tool Command Flow
```mermaid
graph TD
    subgraph "AIScan Agent"
        A[Agent Loop] --> C(playwright.Command)
        C -- "Executes" --> S(playwright.Session)
    end

    subgraph "Playwright Tool (tools/playwright)"
        C -- "Manages" --> S
        S -- "Wraps" --> P(rod.Page)
        S -- "Records actions" --> R(playwright.recorder)
        R -- "Generates" --> T(headless.Template)
        C -- "Configures" --> B(rod.Browser)
        C -- "Sets proxy" --> B
        C -- "Sets browser mode" --> B
    end

    subgraph "Headless Engine (pkg/headless)"
        T --> HE(headless.Engine)
        HE -- "Executes" --> P
    end

    subgraph "User Interaction"
        U[User Input] --> C
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#cfc,stroke:#333,stroke-width:2px
    style T fill:#ffc,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style HE fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
- [pkg/exts/browser/extension_test.go:26-28]()
- [tools/playwright/browser.go:34-53]()
- [tools/playwright/browser.go:135-162]()
- [tools/playwright/recorder.go:20-31]()
- [tools/playwright/recorder.go:117-178]()

---

# Page: Headless Engine and Page Actions

# Headless Engine and Page Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/katana/katana.go](tools/katana/katana.go)
- [tools/katana/katana_test.go](tools/katana/katana_test.go)
- [tools/playwright/browser.go](tools/playwright/browser.go)
- [tools/playwright/recorder.go](tools/playwright/recorder.go)
- [tools/playwright/recorder_test.go](tools/playwright/recorder_test.go)
- [tools/scan/capability_katana.go](tools/scan/capability_katana.go)
- [tools/scan/capability_katana_test.go](tools/scan/capability_katana_test.go)

</details>



This page details the `pkg/headless` package, which provides a headless browser automation engine based on `go-rod` (a Go driver for Chrome DevTools Protocol). It covers the initialization and management of browser instances, the lifecycle of a browser page, the various action types that can be performed, expression evaluation, selector resolution, HTTP client integration for request interception, and how these components facilitate template-based automation flows.

## Headless Engine Initialization and Management

The `headless` package provides an `Engine` struct [pkg/headless/engine.go:21-32]() to manage the lifecycle of the headless browser. The engine is responsible for launching and controlling the underlying Chrome/Chromium instance.

### Engine Initialization

The `NewEngine` function [pkg/headless/engine.go:76-82]() creates a new `Engine` instance, optionally configured with `EngineOption` functions. The `Init` method [pkg/headless/engine.go:85-131]() starts the browser if one hasn't been provided externally. It uses `go-rod/lib/launcher` to configure and launch a Chrome/Chromium process. Key configurations include:
*   `Leakless(false)`: Disables leakless mode.
*   `Headless(true)`: Runs the browser in headless mode by default, unless `ShowBrowser` option is set.
*   `Set("disable-gpu")`, `Set("no-sandbox")`, `Set("disable-dev-shm-usage")`, etc.: Common flags for headless browser stability and performance.
*   `Set("window-size", "1920,1080")`: Sets the default viewport size.
*   Browser binary discovery: Uses `browserutil.Discover()` [pkg/headless/engine.go:105]() to find the Chrome/Chromium executable.
*   Proxy configuration: If a proxy is specified in `HeadlessOptions`, it's applied via `Set("proxy-server", e.options.Proxy)` [pkg/headless/engine.go:114]().

### Engine Options

The `HeadlessOptions` struct [pkg/headless/engine.go:35-42]() defines various configuration parameters for the engine, such as `Proxy`, `UserAgent`, `Headers`, `ShowBrowser`, `PageTimeout`, and `DisableCookie`. These options can be set during engine creation using `EngineOption` functions like `WithProxy` [pkg/headless/engine.go:56-58]() or `WithOptions` [pkg/headless/engine.go:70-73]().

### Instance Management

For each template execution, an isolated browser context is created using an `Instance` struct [pkg/headless/instance.go:17-24](). This ensures that cookies, local storage, and page state do not leak between different template runs, preventing cross-contamination.

The `NewInstance` method [pkg/headless/instance.go:27-38]() on the `Engine` creates an incognito browser context using `e.browser.Incognito()`. This incognito context is wrapped in an `Instance` struct, which also maintains a `requestLog` [pkg/headless/instance.go:23]() to track template-defined URLs against actual requested URLs.

The `Close` method [pkg/headless/instance.go:46-50]() on `Instance` closes all tabs and pages within its incognito context. The `Engine` itself also has a `Close` method [pkg/headless/engine.go:160-167]() to shut down the main browser process if it was initiated by the engine.

```mermaid
graph TD
    subgraph "Headless Engine Lifecycle"
        A[NewEngine()] --> B{Engine Options}
        B -- WithProxy, WithUserAgent, etc. --> A
        A --> C[Engine.Init()]
        C -- Launches Chrome/Chromium --> D[rod.Browser]
        D -- NewInstance() --> E[Instance (Incognito Context)]
        E -- NewPageWithInstance() --> F[Page]
        F -- ExecuteActions() --> G{Action Execution}
        G -- Page.Close() --> E
        E -- Instance.Close() --> D
        D -- Engine.Close() --> H[Shutdown Browser]
    end
```
**Diagram: Headless Engine and Instance Lifecycle**
Sources: [pkg/headless/engine.go:21-167](), [pkg/headless/instance.go:17-50]()

## Page Lifecycle and Action Execution

The `Page` struct [pkg/headless/page.go:35-47]() wraps a `go-rod` page and is the primary entity for executing headless actions. It holds references to the underlying `rod.Page`, the `Instance`, and the `Engine`.

### Page Creation

A `Page` can be created using `NewPage` [pkg/headless/page.go:65-74]() for a standalone page or `NewPageWithInstance` [pkg/headless/page.go:78-82]() for a page within an isolated `Instance`. The latter is preferred for template execution to ensure isolation.

### Action Execution

The core functionality of the `Page` is the `ExecuteActions` method [pkg/headless/page.go:110-220](), which iterates through a slice of `Action` structs and executes them sequentially. Before execution, it sets up network interception.

Each `Action` [pkg/headless/action.go:13-18]() represents a single browser operation (e.g., navigate, click, type). Actions are defined with an `ActionType` [pkg/headless/action_types.go:12-67]() and a `Data` map containing arguments.

The `ExecuteActions` method uses a `switch` statement [pkg/headless/page.go:126-219]() to dispatch to specific handler methods for each `ActionType`, such as `actionNavigate` [pkg/headless/page_actions.go:25-65](), `actionScript` [pkg/headless/page_actions.go:67-87](), `actionClick` [pkg/headless/page_actions.go:89-98](), etc.

```mermaid
graph TD
    A[Request.ExecuteWithResults] --> B{Engine.NewInstance()}
    B --> C{Instance.browser.Page()}
    C --> D[NewPageWithInstance(rod.Page, Instance, variables)]
    D -- SetInputURL --> E[Page.ExecuteActions(actions)]
    E -- For each Action --> F{Action.Interpolate(variables)}
    F --> G{Resolve Action Arguments}
    G --> H{Dispatch to action handler (e.g., actionNavigate, actionClick)}
    H -- Updates Page state, captures output --> I[ActionData (accumulated output)]
    I --> J{Page.Close()}
    J --> K{Instance.Close()}
    K --> L[Return ActionData and results]
```
**Diagram: Page Action Execution Flow**
Sources: [pkg/headless/page.go:110-220](), [pkg/headless/request.go:167-198](), [pkg/headless/action.go:49-71]()

## Action Types and Execution

The `headless` package supports a wide range of browser actions, many of which are ported from Nuclei's headless protocol and extended with AIScan-specific actions. The `ActionType` enum [pkg/headless/action_types.go:12-67]() defines these actions.

Common action types include:
*   `ActionNavigate`: Navigates to a specified URL [pkg/headless/page_actions.go:25-65]().
*   `ActionScript`: Executes JavaScript code on the page [pkg/headless/page_actions.go:67-87]().
*   `ActionClick`, `ActionRightClick`, `ActionDblClick`: Simulates mouse clicks [pkg/headless/page_actions.go:89-98](), [pkg/headless/page_actions.go:99-108](), [pkg/headless/page_actions.go:400-409]().
*   `ActionTextInput`, `ActionTimeInput`, `ActionSelectInput`, `ActionFilesInput`: Interacts with form elements [pkg/headless/page_actions.go:111-129](), [pkg/headless/page_actions.go:173-190](), [pkg/headless/page_actions.go:192-210](), [pkg/headless/page_actions.go:212-225]().
*   `ActionScreenshot`: Captures a screenshot of the page or an element [pkg/headless/page_actions.go:131-171]().
*   `ActionWaitDOM`, `ActionWaitFCP`, `ActionWaitFMP`, `ActionWaitIdle`, `ActionWaitLoad`, `ActionWaitStable`, `ActionWaitVisible`, `ActionWaitURL`, `ActionWaitRequest`, `ActionWaitResponse`: Various waiting mechanisms for page events, network activity, or element visibility [pkg/headless/page_actions.go:228-233](), [pkg/headless/page_actions.go:235-244](), [pkg/headless/page_actions.go:246-256](), [pkg/headless/page_actions.go:258-266](), [pkg/headless/page_actions.go:268-276](), [pkg/headless/page_actions.go:278-286](), [pkg/headless/page_actions.go:460-468](), [pkg/headless/page_actions.go:470-478](), [pkg/headless/page_actions.go:480-488]().
*   `ActionExtract`: Extracts content from elements [pkg/headless/page_actions.go:288-304]().
*   `ActionSetMethod`, `ActionAddHeader`, `ActionSetHeader`, `ActionDeleteHeader`, `ActionSetBody`: Network request modification actions, handled during hijack setup [pkg/headless/page.go:174-175]().
*   `ActionKeyboard`: Simulates keyboard input [pkg/headless/page_actions.go:379-398]().
*   `ActionDialog`, `ActionWaitDialog`: Handles JavaScript dialogs (alerts, confirms, prompts) [pkg/headless/page_actions.go:411-424](), [pkg/headless/page_actions.go:426-458]().
*   `ActionHover`, `ActionFocus`, `ActionBlur`: Mouse and focus interactions [pkg/headless/page_actions.go:306-315](), [pkg/headless/page_actions.go:317-326](), [pkg/headless/page_actions.go:328-337]().
*   `ActionCheck`, `ActionUncheck`: Manages checkbox/radio button states [pkg/headless/page_actions.go:339-348](), [pkg/headless/page_actions.go:350-359]().
*   `ActionDispatchEvent`: Dispatches custom DOM events [pkg/headless/page_actions.go:361-377]().
*   `ActionSetViewport`: Sets the browser viewport dimensions [pkg/headless/page_actions.go:490-498]().
*   `ActionStorage`, `ActionCookie`: Mutates local storage, session storage, or browser cookies [pkg/headless/page_actions.go:500-514](), [pkg/headless/page_actions.go:516-530]().
*   `ActionAssert`: Asserts conditions on the rendered page state [pkg/headless/page_actions.go:532-548]().

## Expression Evaluation and Selector Resolution

### Expression Evaluation

Action arguments and other string values within the headless templates can contain expressions using the `{{...}}` syntax. These expressions are evaluated using `neutron/common.Evaluate` [pkg/headless/expressions.go:33](), which supports various DSL functions (e.g., `rand_int()`, `replace()`, `base64()`).

The `Action.Interpolate` method [pkg/headless/action.go:49-71]() is responsible for resolving these expressions in an action's `Data` map before execution. The `evaluateExpression` helper [pkg/headless/expressions.go:28-38]() performs the actual evaluation.

### Selector Resolution

Many actions (e.g., `click`, `textinput`, `extract`) require targeting specific elements on the page. This is done using selectors provided in the action's `Data` map. The `pageElementBy` helper function [pkg/headless/page_actions.go:548]() resolves these selectors. It supports:
*   `css`: CSS selectors.
*   `xpath`: XPath expressions.
*   `id`: Element ID.
*   `name`: Element name attribute.
*   `text`: Text content of an element.

The function prioritizes selectors in the order: `css`, `xpath`, `id`, `name`, `text`.

## HTTP Client Integration and Hijack Request Interception

The `headless` package integrates with an HTTP client for specific tasks and provides robust request interception capabilities.

### HTTP Client

A simplified HTTP client is used primarily for the `HijackRouter` to load responses when modifying requests. The `newHTTPClient` function [pkg/headless/http_client.go:17-53]() creates an `http.Client` with:
*   Insecure TLS verification (`InsecureSkipVerify: true`).
*   Configurable timeout.
*   Cookie jar.
*   Optional proxy support.
*   Disables automatic redirects (`http.ErrUseLastResponse`).

This client is lazy-initialized via `Engine.getHTTPClient` [pkg/headless/engine.go:147-156]().

### Hijack Request Interception

The headless engine supports two modes of request interception:

1.  **`HijackRouter` (for modifications):** When actions like `SetMethod`, `AddHeader`, `SetHeader`, `DeleteHeader`, or `SetBody` are present, a `rod.HijackRouter` is used. This allows modifying outgoing requests and loading custom responses. The `collectRules` method [pkg/headless/page.go:404-419]() gathers these modification rules from the actions.
2.  **Native `Fetch` domain hijack (for capture only):** If no modification rules are present, a more efficient native CDP `Fetch` domain hijack is used via the `Hijack` struct [pkg/headless/hijack.go:18-23](). This mode captures all request/response pairs into the `Page.History` [pkg/headless/page.go:54]() for later analysis or use in DSL variables, without modifying them.

The `setupHijack` method [pkg/headless/page.go:380-402]() determines which interception mechanism to use. The `Hijack` struct provides `Start` [pkg/headless/hijack.go:44-66]() and `Stop` [pkg/headless/hijack.go:68-73]() methods to control the interception. Captured requests can have their bodies retrieved using `FetchGetResponseBody` [pkg/headless/hijack.go:76-90]() and can be continued using `FetchContinueRequest` [pkg/headless/hijack.go:92-99]().

```mermaid
graph TD
    A[Page.ExecuteActions()] --> B{actionsContainModifications(actions)}
    B -- Yes --> C[Page.collectRules(actions)]
    C --> D[Page.setupHijack()]
    D -- Initializes rod.HijackRouter --> E[Intercept and Modify Requests/Responses]
    E -- Uses Page.engine.getHTTPClient() for LoadResponse --> F[HTTP Client]
    B -- No --> G[Page.setupHijack()]
    G -- Initializes native headless.Hijack --> H[Intercept and Capture Requests/Responses]
    H -- Stores in Page.History --> I[HistoryEntry]
    I --> J[Action Execution Continues]
```
**Diagram: Request Interception Flow**
Sources: [pkg/headless/page.go:113-117](), [pkg/headless/page.go:380-419](), [pkg/headless/hijack.go:18-99](), [pkg/headless/engine.go:147-156](), [pkg/headless/http_client.go:17-53]()

## Template-Based Automation Flows

The `Request` struct [pkg/headless/request.go:23-39]() defines a headless browser action sequence, typically loaded from a template. It includes:
*   `Steps`: A slice of `Action` structs to be executed.
*   `Payloads`: Optional payloads for iterative testing (e.g., for fuzzing or brute-forcing).
*   `Operators`: Matchers and extractors for analyzing the page content and network traffic.

The `Request.Compile` method [pkg/headless/request.go:45-71]() prepares the request, including setting up a payload generator if `Payloads` are defined and compiling any matchers/extractors.

The `Request.ExecuteWithResults` method [pkg/headless/request.go:86-165]() orchestrates the execution:
1.  It determines the target URL, potentially extracting it from the first navigate action if `SelfContained` is true [pkg/headless/request.go:91-96]().
2.  It builds a map of variables, merging template variables, dynamic values, and payload data [pkg/headless/request.go:99-134]().
3.  If `Payloads` are defined, it iterates through them using `r.generator.NewIterator()` [pkg/headless/request.go:140-157](), calling `executeRequestWithPayloads` for each payload.
4.  `executeRequestWithPayloads` [pkg/headless/request.go:167-198]() creates an isolated `Instance` and `Page`, sets the input URL, executes the actions, and then processes the results.
5.  The `processResults` method (not shown in provided code, but implied by `pkg/headless/request.go:197]`) would apply the compiled `Operators` (matchers and extractors) to the `ActionData` and `Page.History` to determine if the template matched and to extract relevant information.

This structured approach allows for complex, data-driven browser automation flows, making it suitable for security testing scenarios like web vulnerability scanning and reconnaissance.

Sources: [pkg/headless/page.go:3-523](), [pkg/headless/engine.go:3-168](), [pkg/headless/instance.go:3-68](), [pkg/headless/action_types.go:3-189](), [pkg/headless/action.go:3-72](), [pkg/headless/expressions.go:3-65](), [pkg/headless/page_actions.go:3-548](), [pkg/headless/http_client.go:3-53](), [pkg/headless/hijack.go:3-99](), [pkg/headless/request.go:3-368]()

---

# Page: Playwright Tool Integration

# 11.2. Playwright Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integration.md](docs/integration.md)
- [examples/acp/client/client.go](examples/acp/client/client.go)
- [examples/acp/client/client_test.go](examples/acp/client/client_test.go)
- [examples/acp/client/main.go](examples/acp/client/main.go)
- [examples/acp/server/main.go](examples/acp/server/main.go)
- [examples/rmcp/main.go](examples/rmcp/main.go)
- [examples/rmcp/main_test.go](examples/rmcp/main_test.go)
- [pkg/exts/browser/extension_test.go](pkg/exts/browser/extension_test.go)
- [tools/katana/katana.go](tools/katana/katana.go)
- [tools/katana/katana_test.go](tools/katana/katana_test.go)
- [tools/playwright/browser.go](tools/playwright/browser.go)
- [tools/playwright/recorder.go](tools/playwright/recorder.go)
- [tools/playwright/recorder_test.go](tools/playwright/recorder_test.go)
- [tools/scan/capability_katana.go](tools/scan/capability_katana.go)
- [tools/scan/capability_katana_test.go](tools/scan/capability_katana_test.go)

</details>



The `tools/playwright` package provides a powerful interface for headless browser automation within the `aiscan` framework. It enables advanced browser-based security testing, including interactive control, network traffic recording, and session management. This capability is part of the "full" build profile of `aiscan` and is not available in the standard build.

## Purpose and Scope

The `playwright` tool allows agents to interact with web applications as a human user would, executing actions like clicking, typing, navigating, and extracting content. This is crucial for testing modern web applications that heavily rely on JavaScript for rendering and dynamic content. The integration provides:
*   **Browser Session Management**: Persistent browser contexts for multi-step interactions.
*   **Interactive Browser Control**: A rich set of commands to simulate user actions.
*   **Recording Capabilities**: Generation of Nuclei headless templates from recorded interactions, facilitating automated test creation.
*   **Test Harness Infrastructure**: Integration with `pkg/headless` for template execution and `go-rod` for browser automation.
*   **Full-Build-Only Capability**: Explicitly enabled only in the `aiscan-full` binary due to its dependencies.

## Architecture and Implementation

The `playwright` tool is implemented as a `commands.Command` [pkg/commands/command.go]() named "playwright" [tools/playwright/browser.go:89](). It leverages the `go-rod` library for low-level browser control and integrates with `aiscan`'s `pkg/headless` package for template generation and execution.

### Core Components

1.  **`Command` Struct**: The central component, `playwright.Command` [tools/playwright/browser.go:34-53](), manages browser instances, active sessions, and configuration like proxy settings and browser mode (headed/headless).
    *   `browser`: A `*rod.Browser` instance, representing the underlying Chromium browser.
    *   `sessions`: A map of named `*Session` objects, allowing multiple independent browser contexts.
    *   `workDir`: The working directory for storing temporary files, screenshots, etc.
    *   `proxyURL`: Configurable proxy for browser traffic.
    *   `headed`, `cdpURL`: Control whether the browser runs with a GUI or connects to an existing CDP endpoint.

2.  **`Session` Struct**: Represents a single browser page or context.
    *   `Name`: Unique identifier for the session.
    *   `Page`: The `*rod.Page` object, providing methods for page interaction.
    *   `Browser`: Reference to the parent `*rod.Browser`.
    *   `rec`: An optional `*recorder` instance for capturing actions.
    *   `opTimeout`: Per-operation timeout for session commands.
    *   `noSpeedUp`: Disables `setTimeout`/`setInterval` acceleration.

3.  **`recorder` Struct**: Facilitates the generation of Nuclei headless templates by capturing browser actions.
    *   `actions`: A slice of `RecordedAction` structs, storing the sequence of user interactions.
    *   `baseURL`: The base URL of the recorded session, used for portability in generated templates.

### Data Flow and Key Functions

The `playwright` command processes subcommands and arguments to perform browser operations.

**1. Command Execution Flow**

When an agent issues a `playwright` command, the `Execute` method [tools/playwright/browser.go:163-164]() is invoked. This method parses the subcommand and dispatches it to the appropriate handler function.

```mermaid
graph TD
    A[Agent issues "playwright <subcommand> <args>"] --> B{playwright.Execute()};
    B --> C{Parse subcommand and arguments};
    C -- "Subcommand: open" --> D[execOpen()];
    C -- "Subcommand: goto" --> E[execGoto()];
    C -- "Subcommand: click" --> F[execClick()];
    C -- "Subcommand: screenshot" --> G[execScreenshot()];
    C -- "Subcommand: list" --> H[execListSessions()];
    D -- "Launches browser, creates Session" --> I[Session created/managed];
    E -- "Uses existing Session or new stateless page" --> J[Page interaction];
    F -- "Interacts with Session.Page" --> J;
    G -- "Captures screenshot from Session.Page" --> J;
    H -- "Lists active sessions" --> K[Output session info];
    J --> L[Return result to Agent];
```
**Diagram: Playwright Command Execution Flow**
Sources: [tools/playwright/browser.go:163-164]()

**2. Session Management**

*   **`open <url> [--session name]`**: The `execOpen` function [tools/playwright/browser.go:300]() initializes a new browser session. It launches a `go-rod` browser instance if one isn't already running, creates a new page, and stores it in the `Command.sessions` map. Options like `--headed`, `--cdp`, `--record`, `--op-timeout`, and `--no-speed-up` configure the session.
*   **`close <session>`**: The `execClose` function [tools/playwright/browser.go:399]() closes a specific session, releasing its resources.
*   **`close-all`**: The `execCloseAll` function [tools/playwright/browser.go:414]() iterates through all active sessions and closes them.
*   **`kill-all`**: The `execKillAll` function [tools/playwright/browser.go:429]() closes all sessions and then shuts down the underlying `go-rod` browser instance.

**3. Interactive Control**

The `tools/playwright/interact.go` file contains handlers for various interactive commands:
*   **`click <session> <selector>`**: `execClick` [tools/playwright/browser.go:135]() finds an element by selector and simulates a click.
*   **`fill <session> <selector> <value>`**: `execFill` [tools/playwright/browser.go:136]() types a value into an input field.
*   **`select-option <session> <selector> <value>`**: `execSelectOption` [tools/playwright/browser.go:140]() selects an option in a dropdown.
*   **`wait-for <session> <selector|--idle|--stable>`**: `execWaitFor` [tools/playwright/browser.go:147]() waits for an element to appear, network activity to become idle, or the DOM to stabilize.
*   **`evaluate <session> <script>`**: `execEvaluate` [tools/playwright/browser.go:102]() executes arbitrary JavaScript within the page context.

**4. Recording Capabilities**

When a session is opened with the `--record` flag, a `recorder` instance is attached to the `Session` [tools/playwright/browser.go:300](). Each interactive command executed on this session is mapped to a `headless.ActionType` and stored as a `RecordedAction` [tools/playwright/recorder.go:20-24]().

```mermaid
graph TD
    A[playwright open --record <url>] --> B{Session created with recorder};
    B --> C[Agent executes interactive commands (click, fill, etc.)];
    C -- "recordCommand() call" --> D[Map command to RecordedAction];
    D --> E[recorder.record(action)];
    E --> F[RecordedAction stored in recorder.actions];
    F -- "playwright generate-template <session>" --> G[recorder.generateTemplate()];
    G --> H[Nuclei headless Template generated (YAML)];
```
**Diagram: Playwright Recording Workflow**
Sources: [tools/playwright/browser.go:300](), [tools/playwright/recorder.go:20-24](), [tools/playwright/recorder.go:84-89]()

The `recordCommandResult` function [tools/playwright/recorder.go:84-89]() is responsible for translating `playwright` CLI commands into `headless.ActionType` objects. For example, a `click` command maps to `headless.ActionClick` [tools/playwright/recorder.go:101-105](), and a `fill` command maps to `headless.ActionTextInput` [tools/playwright/recorder.go:116-125]().

The `generateTemplate` method [tools/playwright/recorder.go:52-72]() converts the recorded actions into a `headless.Template` struct, which can then be marshaled into a YAML file compatible with Nuclei's headless engine. This allows agents to interactively explore a web application and then automatically generate a reusable security test template.

### Integration with `pkg/headless`

The `playwright` tool uses `pkg/headless` for its underlying browser engine capabilities. While `playwright` provides a direct command-line interface for interactive control, `pkg/headless` is designed for executing predefined automation templates (like those generated by the `playwright` recorder).

The `headless.Engine` [pkg/headless/engine.go]() manages `go-rod` browser instances and provides methods for executing `headless.Template` objects. The `playwright` tool's `Command` struct directly uses `go-rod` for its interactive operations, but the generated templates are designed for `pkg/headless`.

## Full-Build-Only Capability

The `playwright` tool is explicitly marked as a "full-build-only" capability. This means it is only included when `aiscan` is compiled with the `full` build tag.

*   **Build Tag**: The `//go:build full` directive at the top of `tools/playwright/browser.go` [tools/playwright/browser.go:1]() and other `playwright` source files ensures that these files are only compiled when the `full` tag is present.
*   **Import Activation**: The `pkg/exts/browser/extension.go` file contains the `New` function [pkg/exts/browser/extension.go:29-31]() which creates and registers the `playwright.Command`. This `extension` is only built when the `full` tag is present [pkg/exts/browser/extension.go:1]().
*   **Capability Registration**: The `TestModuleOwnsBrowserRegistration` test [pkg/exts/browser/extension_test.go:12-34]() verifies that the "playwright" command is registered when the browser extension is loaded and unregistered when it's closed.
*   **Test Verification**: The `TestModuleOwnsBrowserRegistration` in `pkg/exts/browser/extension_test.go` [pkg/exts/browser/extension_test.go:12-34]() explicitly checks that "playwright" is part of the capabilities available in the full build.

This modular approach ensures that users who do not require browser automation can use a smaller `aiscan` binary without the additional dependencies and compilation time associated with `go-rod` and Chromium.

```mermaid
graph TD
    A[Go Build Command] --> B{Build Tag: `full`?};
    B -- No --> C[Standard aiscan binary];
    B -- Yes --> D[Full aiscan binary];
    D --> E[pkg/exts/browser/extension.go];
    E -- "New() function" --> F[Registers playwright.Command];
    F --> G[playwright tool available in full build];
    C --> H[playwright tool NOT available];
```
**Diagram: Playwright Full Build Integration**
Sources: [tools/playwright/browser.go:1](), [pkg/exts/browser/extension.go:1](), [pkg/exts/browser/extension.go:29-31](), [pkg/exts/browser/extension_test.go:12-34]()

Sources:
*   [pkg/exts/browser/extension_test.go:12-34]()
*   [pkg/exts/browser/extension.go:1]()
*   [pkg/exts/browser/extension.go:29-31]()
*   [tools/playwright/browser.go:1]()
*   [tools/playwright/browser.go:34-53]()
*   [tools/playwright/browser.go:89]()
*   [tools/playwright/browser.go:102]()
*   [tools/playwright/browser.go:135]()
*   [tools/playwright/browser.go:136]()
*   [tools/playwright/browser.go:140]()
*   [tools/playwright/browser.go:147]()
*   [tools/playwright/browser.go:163-164]()
*   [tools/playwright/browser.go:300]()
*   [tools/playwright/browser.go:399]()
*   [tools/playwright/browser.go:414]()
*   [tools/playwright/browser.go:429]()
*   [tools/playwright/recorder.go:20-24]()
*   [tools/playwright/recorder.go:52-72]()
*   [tools/playwright/recorder.go:84-89]()
*   [tools/playwright/recorder.go:101-105]()
*   [tools/playwright/recorder.go:116-125]()

---

# Page: Cyber Audit — Source and Binary Auditing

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

# Page: Audit Application Lifecycle and Toolchain

# Audit Application Lifecycle and Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audit/README.md](audit/README.md)
- [audit/cmd/cyber-audit/bundle.yaml](audit/cmd/cyber-audit/bundle.yaml)
- [audit/internal/app/app.go](audit/internal/app/app.go)
- [audit/internal/app/integration_test.go](audit/internal/app/integration_test.go)
- [audit/internal/app/lifecycle_test.go](audit/internal/app/lifecycle_test.go)
- [audit/internal/app/output_contract_test.go](audit/internal/app/output_contract_test.go)
- [audit/internal/app/preflight_test.go](audit/internal/app/preflight_test.go)
- [audit/internal/app/profile.go](audit/internal/app/profile.go)
- [audit/internal/app/startup_output_test.go](audit/internal/app/startup_output_test.go)
- [audit/internal/toolchain/bundle_spec_generated.go](audit/internal/toolchain/bundle_spec_generated.go)
- [audit/internal/toolchain/tools.go](audit/internal/toolchain/tools.go)
- [audit/internal/toolchain/tools_test.go](audit/internal/toolchain/tools_test.go)
- [audit/pkg/exts/audit/extension.go](audit/pkg/exts/audit/extension.go)
- [audit/pkg/exts/audit/skills/tools.md](audit/pkg/exts/audit/skills/tools.md)
- [audit/pkg/exts/audit/skills/workflow.md](audit/pkg/exts/audit/skills/workflow.md)
- [audit/tests/README.md](audit/tests/README.md)
- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/aiscan/agent_transport.go](cmd/aiscan/agent_transport.go)
- [cmd/aiscan/bundle.yaml](cmd/aiscan/bundle.yaml)
- [cmd/aiscan/bundle_spec_generated.go](cmd/aiscan/bundle_spec_generated.go)
- [cmd/aiscan/mode_profile.go](cmd/aiscan/mode_profile.go)
- [pkg/config/tool_runtime_test.go](pkg/config/tool_runtime_test.go)
- [pkg/console/machine_output.go](pkg/console/machine_output.go)
- [pkg/console/machine_output_test.go](pkg/console/machine_output_test.go)
- [pkg/console/task.go](pkg/console/task.go)
- [tools/arsenal/arsenal.yaml](tools/arsenal/arsenal.yaml)
- [tools/arsenal/catalog_test.go](tools/arsenal/catalog_test.go)

</details>



This page details the application lifecycle and toolchain management within the `cyber-audit` distribution, focusing on the `audit/internal/app` package. It covers application initialization, preflight checks for required tools, installation of tools via Arsenal, LLM provider startup, session management, execution modes (one-shot vs. REPL), machine-readable output formats (JSON/stream-JSON), resuming from previous sessions, and handling timeouts and cancellations. It also describes the `audit/internal/toolchain` bundle specification.

## Application Initialization and Command Line Interface

The `cyber-audit` application's entry point is the `Run` function in `audit/internal/app/app.go` [audit/internal/app/app.go:61-63](). This function orchestrates the entire lifecycle, from parsing command-line arguments to executing the audit task.

The `run` function [audit/internal/app/app.go:64-158]() first processes special commands like `validate` [audit/internal/app/app.go:66-75]() and `configuration` [audit/internal/app/app.go:79-81](). It then parses command-line options into an `options` struct [audit/internal/app/app.go:30-59]() using `go-flags` [audit/internal/app/app.go:82-87](). Key options include:
- `--report-dir`: Specifies the output directory for audit reports.
- `--prompt`, `--input`, `--task-file`: Define the audit task.
- `--skills`: Specifies additional skills to load.
- `--timeout`: Sets an overall execution timeout.
- `--resume`: Allows resuming a session from a JSONL file.
- `--output-format`: Controls output format (text, json, stream-json).
- `--workdir`: Sets the workspace directory for file and bash tools.
- `--data-dir`: Specifies the data directory for the application.
- `--provider`, `--api-key`, `--model`: LLM configuration.

If `--version` is specified, the application prints its version and exits [audit/internal/app/app.go:88-91](). The `workDir` is resolved, defaulting to the current working directory if not specified [audit/internal/app/app.go:104-114]().

### Command Line Options

| Option             | Description                                                              | Default      |
| :----------------- | :----------------------------------------------------------------------- | :----------- |
| `--report-dir`     | New report directory (default: `<workdir>/.cyber/audit/<run-id>`)        |              |
| `-p`, `--prompt`   | Natural language task or existing file path                              |              |
| `-i`, `--input`    | Task input. Can be specified multiple times                              |              |
| `-s`, `--skill`    | Skill name or file path. Can be specified multiple times                 |              |
| `--task-file`      | File containing the task description                                     |              |
| `--heartbeat`      | Heartbeat interval in minutes (0 disables)                               | 0            |
| `--timeout`        | Overall timeout in seconds (0 disables)                                  | 3600         |
| `-e`, `--eval`     | Goal evaluation criteria                                                 |              |
| `--eval-model`     | Goal evaluation model                                                    |              |
| `--eval-rounds`    | How long goal evaluation may keep going: a number (hard ceiling) or plain language the evaluator follows |              |
| `-r`, `--resume`   | Resume from an AOP JSONL session file                                    |              |
| `--capture-provider-frames` | Emit exact provider frames as sensitive events                    |              |
| `-c`, `--config`   | Path to cyber.yaml                                                       |              |
| `--data-dir`       | Data directory                                                           |              |
| `--workdir`        | Workspace exposed to file and bash tools                                 |              |
| `--bash-timeout`   | Default bash timeout in seconds                                          | 600          |
| `--output-format`  | One-shot output: text, json, or stream-json                              | text         |
| `--json`           | Alias for `--output-format=json`                                         |              |
| `--node-name`      | Agent node name                                                          |              |
| `--node-id`        | Existing node ID                                                         |              |
| `--server-url`     | Cyber Web server URL for node enrollment                                 |              |
| `--debug`          | Enable debug logging                                                     |              |
| `-v`, `--verbose`  | Increase output detail                                                   |              |
| `-q`, `--quiet`    | Only show the final result                                               |              |
| `--no-color`       | Disable ANSI colors                                                      |              |
| `--version`        | Print version and exit                                                   |              |

Sources:
- [audit/internal/app/app.go:30-59]()
- [audit/internal/app/app.go:61-63]()
- [audit/internal/app/app.go:64-158]()
- [audit/internal/app/app.go:66-75]()
- [audit/internal/app/app.go:79-81]()
- [audit/internal/app/app.go:82-87]()
- [audit/internal/app/app.go:88-91]()
- [audit/internal/app/app.go:104-114]()

## Preflight Tool Checks and Arsenal-based Installation

A critical step in the `cyber-audit` lifecycle is ensuring that all required external tools are present and correctly configured. This is handled by the `audit/internal/toolchain` package.

The `run` function calls `toolchain.New` [audit/internal/app/app.go:134-135]() to create a `toolchain.Manager` and then `manager.Ensure` [audit/internal/app/app.go:138-141]() to perform the preflight checks and installation.

The `toolchain.Manager` is responsible for:
1.  **Identifying Required Tools**: The `ToolSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-17]() defines the tools required for `cyber-audit`, including `rg` (ripgrep), `ast-grep`, and `osv-scanner`. These are specified in `audit/cmd/cyber-audit/bundle.yaml` [audit/cmd/cyber-audit/bundle.yaml:1-3]().
2.  **Checking Existing Tools**: It checks if the tools are available in the system's PATH or in the `arsenal/bin` directory [audit/README.md:124-126]().
3.  **Version Verification**: It verifies if the found tools meet the minimum version requirements using `compatible` [audit/internal/toolchain/tools_test.go:135-140]().
4.  **Installation/Repair**: If a tool is missing, incompatible, or broken, `manager.Ensure` installs or repairs it using the CRTM (ChainReactors Tool Manager) [audit/README.md:126-129](). This process involves downloading and extracting the tool binaries into the `arsenal/bin` directory.
5.  **Doctor Command**: The `cyber-audit doctor` command [audit/README.md:70]() can be used to check tool statuses without performing installations or requiring a model provider [audit/README.md:132-133](). The `TestDoctorIsReadOnly` test [audit/internal/toolchain/tools_test.go:45-68]() confirms this read-only behavior.
6.  **`tools install` Command**: The `cyber-audit tools install` command [audit/README.md:69]() preprovisions tools without starting a model [audit/README.md:131-132]().

The `ToolSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-17]() is generated from `audit/cmd/cyber-audit/bundle.yaml` [audit/cmd/cyber-audit/bundle.yaml:1-3]() and `tools/arsenal/arsenal.yaml`. This ensures that the `cyber-audit` binary includes the necessary tool definitions and default versions [audit/README.md:19-22]().

### Toolchain Bundle Specification

The `audit/internal/toolchain/bundle_spec_generated.go` file [audit/internal/toolchain/bundle_spec_generated.go:1-18]() contains the `ToolSpec` variable, which is a `crtm.BundleSpec`. This specification lists the required tools, their versions, and platform-specific asset patterns for download.

```mermaid
graph TD
    A[cyber-audit CLI] --> B{Parse Options};
    B --> C{Is 'validate' command?};
    C -- Yes --> D[validateReport];
    C -- No --> E{Is 'configuration' command?};
    E -- Yes --> F[configuration.Run];
    E -- No --> G[Resolve LLM Config & Transport];
    G --> H[Resolve Work Directory];
    H --> I[toolchain.New];
    I --> J[toolchain.Manager.Ensure];
    J -- Tools OK --> K[newAuditProfile];
    J -- Tools Missing/Incompatible --> L[Error and Exit];
    K --> M{One-shot or REPL?};
    M -- One-shot --> N[RunTask];
    M -- REPL --> O[AttachLocalREPL];
    N --> P[Output Result];
    O --> Q[Interactive Session];
```
Title: Audit Application Initialization Flow

Sources:
- [audit/internal/app/app.go:134-135]()
- [audit/internal/app/app.go:138-141]()
- [audit/internal/toolchain/bundle_spec_generated.go:10-17]()
- [audit/cmd/cyber-audit/bundle.yaml:1-3]()
- [audit/README.md:19-22]()
- [audit/README.md:70]()
- [audit/README.md:124-126]()
- [audit/README.md:126-129]()
- [audit/README.md:131-133]()
- [audit/internal/toolchain/tools_test.go:45-68]()
- [audit/internal/toolchain/tools_test.go:135-140]()

## LLM Provider Startup and Session Management

After tool checks, the application resolves the LLM configuration and transport [audit/internal/app/app.go:92-97](). This involves setting up the LLM provider (e.g., OpenAI, Anthropic) based on command-line options, environment variables, and configuration files.

The core of the audit application's execution is managed through an `agentsession.Runtime` [pkg/console/task.go:44](). A new `auditProfile` is created using `newAuditProfile` [audit/internal/app/app.go:154-155](), which encapsulates the runtime environment, including the LLM provider, workspace, and tool manager.

### Session Lifecycle

The `RunTask` function [pkg/console/task.go:44]() in `pkg/console` handles the execution of a single audit task.
1.  **Session Opening**: `rt.OpenSession` [pkg/console/task.go:127]() creates a new session or resumes an existing one if `--resume` is provided [pkg/console/task.go:57-59]().
2.  **Task Execution**: The `session.Run` method [pkg/console/task.go:138]() initiates the agent's execution of the task.
3.  **Event Observation**: The `RunTask` function subscribes to AOP (Agent Operations Protocol) events from the `agentsession.Runtime` using `rt.Observe` [pkg/console/task.go:87](). These events are then processed by either a `textOutput` or `machineOutput` handler [pkg/console/task.go:77-84]().
4.  **Validation and Repair**: If `TaskValidation` is configured, the `RunTask` function can perform checks on deliverables. If validation fails, the agent can attempt to repair the output for a specified number of rounds [pkg/console/task.go:136-162]().
5.  **Session Closure**: Upon completion or error, `rt.CloseSession` [pkg/console/task.go:97]() is called to close the session.

```mermaid
graph TD
    A[cyber-audit Start] --> B[Resolve LLM Config];
    B --> C[Create auditProfile];
    C --> D[profile.Load];
    D --> E{Task Type?};
    E -- One-shot --> F[console.RunTask];
    E -- REPL --> G[console.AttachLocalREPL];
    F --> H[agentsession.Runtime.OpenSession];
    H --> I[agentsession.Session.Run];
    I --> J[Event Stream (AOP)];
    J --> K{Output Format?};
    K -- Text --> L[AgentOutput (Text)];
    K -- JSON/Stream-JSON --> M[machineOutput (JSON)];
    I --> N[agentsession.Session.Wait];
    N --> O{Task Validation?};
    O -- Fail --> P[Repair Loop];
    O -- Pass/No Validation --> Q[agentsession.Runtime.CloseSession];
    Q --> R[Final Output];
    G --> S[Interactive Agent Console];
```
Title: Audit Application Session Flow

Sources:
- [audit/internal/app/app.go:92-97]()
- [audit/internal/app/app.go:154-155]()
- [pkg/console/task.go:44]()
- [pkg/console/task.go:57-59]()
- [pkg/console/task.go:87]()
- [pkg/console/task.go:77-84]()
- [pkg/console/task.go:97]()
- [pkg/console/task.go:127]()
- [pkg/console/task.go:136-162]()
- [pkg/console/task.go:138]()

## One-shot vs. REPL Modes

`cyber-audit` supports two primary execution modes:
1.  **One-shot Mode**: If a task is provided via `--prompt`, `--input`, or `--task-file`, the application runs in one-shot mode [audit/internal/app/app.go:122-125](). In this mode, the agent executes the task, produces output, and then exits. The `console.RunTask` function [pkg/console/task.go:44]() is used for this.
2.  **REPL (Read-Eval-Print Loop) Mode**: If no task is provided, `cyber-audit` starts an interactive REPL session [audit/README.md:75](). This allows users to interact with the agent directly, submitting commands and receiving responses in a conversational manner. This mode is handled by `console.AttachLocalREPL` [cmd/agent/main.go:140-143]().

Sources:
- [audit/internal/app/app.go:122-125]()
- [audit/README.md:75]()
- [cmd/agent/main.go:140-143]()
- [pkg/console/task.go:44]()

## Machine-Readable Output (JSON/stream-JSON)

For automated processing and integration, `cyber-audit` can produce machine-readable output in JSON or stream-JSON formats via the `--output-format` flag [audit/internal/app/app.go:49]().

The `pkg/console/machine_output.go` file [pkg/console/machine_output.go:1-37]() defines the `machineOutput` struct, which handles the serialization of AOP events into these formats.
-   **`stream-json`**: This format outputs each AOP event as a separate JSON line [pkg/console/machine_output.go:101-110](). This is useful for real-time processing of agent activity.
-   **`json`**: This format produces a single JSON object at the end of the run, summarizing the session, including the final result, stop reason, and token usage [pkg/console/machine_output.go:199-212]().

The `WriteStartupError` function [pkg/console/machine_output.go:74-90]() ensures that even startup failures are reported in the chosen machine-readable format, providing consistent error handling for programmatic consumers.

Sources:
- [audit/internal/app/app.go:49]()
- [pkg/console/machine_output.go:1-37]()
- [pkg/console/machine_output.go:74-90]()
- [pkg/console/machine_output.go:101-110]()
- [pkg/console/machine_output.go:199-212]()

## Resume from JSONL

The `--resume` flag [audit/internal/app/app.go:42]() allows `cyber-audit` to restore a previous session from an AOP JSONL file [audit/README.md:68](). This is particularly useful for continuing long-running audits or debugging specific interaction sequences. When resuming, the `agentsession.Runtime` is initialized with the history from the JSONL file, and the session continues from that point. If no new task is provided with `--resume`, it opens the REPL with the restored history [audit/README.md:75]().

Sources:
- [audit/internal/app/app.go:42]()
- [audit/README.md:68]()
- [audit/README.md:75]()

## Timeout and Cancellation

`cyber-audit` provides mechanisms for controlling execution duration and responding to interruptions:
-   **Timeout**: The `--timeout` flag [audit/internal/app/app.go:38]() sets an overall timeout for the audit run. If the execution exceeds this duration, the context is canceled, and the application terminates [audit/internal/app/app.go:126-130]().
-   **Cancellation**: The application listens for OS signals like `Ctrl+C` (SIGINT) and `SIGTERM` [cmd/agent/main.go:8-9](). Upon receiving these signals, the `context.Context` is canceled, gracefully stopping the agent's operations. The `RunTask` function handles the `context.Canceled` and `context.DeadlineExceeded` errors, marking the session as canceled [pkg/console/task.go:92-93]().

Sources:
- [audit/internal/app/app.go:38]()
- [audit/internal/app/app.go:126-130]()
- [cmd/agent/main.go:8-9]()
- [pkg/console/task.go:92-93]()

## `audit/internal/toolchain` Bundle Specification

The `audit/internal/toolchain` package defines the specific set of tools required for the `cyber-audit` distribution. This is managed through a `crtm.BundleSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-17](), which is generated from `audit/cmd/cyber-audit/bundle.yaml` [audit/cmd/cyber-audit/bundle.yaml:1-3]().

The `bundle.yaml` specifies the `id` as `cyber-audit`, points to the `arsenal.yaml` for the tool catalog, and lists the specific tools to include: `rg`, `ast-grep`, and `osv-scanner` [audit/cmd/cyber-audit/bundle.yaml:1-3]().

These tools are crucial for the audit process:
-   **`rg` (ripgrep)**: For text search, filtering, and navigation hints [audit/pkg/exts/audit/skills/tools.md:15-20]().
-   **`ast-grep`**: For structural pattern matching in code [audit/pkg/exts/audit/skills/tools.md:31-32]().
-   **`osv-scanner`**: For dependency advisories and vulnerability scanning [audit/pkg/exts/audit/skills/tools.md:49-50]().
-   **`proton`**: Built-in for content leak detection [audit/pkg/exts/audit/skills/tools.md:75-76]().

Additionally, optional reverse engineering tools like `radare2`, `capa`, and `floss` can be installed on demand using `arsenal install` [audit/pkg/exts/audit/skills/tools.md:91-112](). These are not part of the initial required tool preflight.

The `ToolSpec` [audit/internal/toolchain/bundle_spec_generated.go:10-17]() includes detailed definitions for each tool, such as their repository, asset patterns for different platforms, and executable names. This allows the `crtm.Manager` to reliably download and install the correct versions of these tools.

Sources:
- [audit/internal/toolchain/bundle_spec_generated.go:10-17]()
- [audit/cmd/cyber-audit/bundle.yaml:1-3]()
- [audit/pkg/exts/audit/skills/tools.md:15-20]()
- [audit/pkg/exts/audit/skills/tools.md:31-32]()
- [audit/pkg/exts/audit/skills/tools.md:49-50]()
- [audit/pkg/exts/audit/skills/tools.md:75-76]()
- [audit/pkg/exts/audit/skills/tools.md:91-112]()

---

# Page: Audit Reports, Validation, and Skills

# Audit Reports, Validation, and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audit/internal/app/integration_test.go](audit/internal/app/integration_test.go)
- [audit/internal/app/profile.go](audit/internal/app/profile.go)
- [audit/internal/app/provenance_test.go](audit/internal/app/provenance_test.go)
- [audit/internal/app/report.go](audit/internal/app/report.go)
- [audit/internal/app/report_contract_test.go](audit/internal/app/report_contract_test.go)
- [audit/internal/app/validate.go](audit/internal/app/validate.go)
- [audit/internal/app/validation_test.go](audit/internal/app/validation_test.go)
- [audit/pkg/exts/audit/extension.go](audit/pkg/exts/audit/extension.go)
- [audit/pkg/exts/audit/skills/report.md](audit/pkg/exts/audit/skills/report.md)
- [audit/pkg/exts/audit/skills/workflow.md](audit/pkg/exts/audit/skills/workflow.md)
- [audit/tests/README.md](audit/tests/README.md)
- [docs/audit-functional-validation-20260927.md](docs/audit-functional-validation-20260927.md)
- [tools/okf/empty_log_test.go](tools/okf/empty_log_test.go)
- [tools/okf/validate.go](tools/okf/validate.go)

</details>



This page details the generation of audit reports within the `cyber-audit` distribution, covering the structure of `run.json`, `session.jsonl`, `coverage.json`, `findings.json`, and `index.md`. It explains the Open Knowledge Format (OKF) validation process implemented in `tools/okf/validate.go`, the various states of findings (candidate, confirmed, dismissed, inconclusive), evidence management, and provenance tracking. Finally, it describes the audit workflow skill and the report repair loop.

## Audit Report Generation

The `cyber-audit` application generates a comprehensive set of reports to document the audit process and its findings. These reports are stored in a dedicated directory for each run, ensuring all artifacts are co-located.

### `run.json`

The `run.json` file [audit/internal/app/report.go:21-38]() captures metadata about a specific audit run. This includes a unique ID, the workspace directory, the audit goal, Git revision information (if applicable), the start and end times, the run status, any errors encountered, and the status of the tools used.

```go
type runReport struct {
	Directory       string             `json:"-"`
	ID              string             `json:"id"`
	Workspace       string             `json:"workspace"`
	Goal            string             `json:"goal,omitempty"`
	Revision        string             `json:"revision,omitempty"`
	Dirty           *bool              `json:"dirty,omitempty"`
	GitError        string             `json:"git_error,omitempty"`
	GitRoot         string             `json:"git_root,omitempty"`
	GitSubdir       string             `json:"git_subdir,omitempty"`
	GitTrackedFiles int                `json:"git_tracked_files"`
	Resume          string             `json:"resume,omitempty"`
	Started         time.Time          `json:"started"`
	Finished        *time.Time         `json:"finished,omitempty"`
	Status          string             `json:"status"`
	Error           string             `json:"error,omitempty"`
	Tools           []toolchain.Status `json:"tools"`
}
```

The `captureGit` method [audit/internal/app/report.go:126-170]() is responsible for populating the Git-related fields, providing provenance for the audited codebase. It determines the Git root, subdirectory, tracked files, and the current revision, as well as whether the working tree is "dirty" (has uncommitted changes).

### `session.jsonl`

The `session.jsonl` file [audit/internal/app/profile.go:103-107]() records a stream of AOP (Agent Operations Protocol) events, making the audit run resumable. This file is managed by the `telemetryext.New` extension [audit/internal/app/profile.go:103-107]() and captures the entire interaction history, including tool calls, agent turns, and other significant events.

### `coverage.json`

The `coverage.json` file [audit/internal/app/report.go:39-52]() details the scope of the audit and the status of various checks performed by tools. It includes:
*   `reviewed`: A boolean indicating if the scope has been explicitly reviewed.
*   `scope`: A description of the audit's scope.
*   `examined`: A list of specific paths or entry points that were reviewed.
*   `excluded`: Paths explicitly excluded from the audit.
*   `unsupported`: Areas or technologies that could not be audited due to lack of support.
*   `unresolved`: Limitations or areas that remain unclear.
*   `checks`: A list of `checkRecord` entries, each detailing a tool's status and evidence.

```go
type coverage struct {
	Reviewed    bool          `json:"reviewed"`
	Scope       string        `json:"scope"`
	Examined    []string      `json:"examined"`
	Excluded    []string      `json:"excluded"`
	Unsupported []string      `json:"unsupported"`
	Unresolved  []string      `json:"unresolved"`
	Checks      []checkRecord `json:"checks"`
}
type checkRecord struct {
	Tool     string `json:"tool"`
	Status   string `json:"status"`
	Evidence string `json:"evidence"`
}
```
The `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:18-20]() provides a detailed contract for the `coverage.json` structure, emphasizing that all arrays are required and must contain meaningful text. It also defines valid `status` values for checks: `completed`, `incomplete`, or `not_applicable`.

### `findings.json`

The `findings.json` file [audit/internal/app/report.go:53-66]() is an array of `finding` objects, each representing a potential vulnerability or security issue identified during the audit.

```go
type finding struct {
	ID             string   `json:"id"`
	Title          string   `json:"title"`
	Status         string   `json:"status"`
	Severity       string   `json:"severity"`
	Location       string   `json:"location"`
	Preconditions  string   `json:"preconditions"`
	Trace          []string `json:"trace"`
	Impact         string   `json:"impact"`
	Evidence       []string `json:"evidence"`
	Verification   string   `json:"verification"`
	Reproduction   string   `json:"reproduction"`
	Recommendation string   `json:"recommendation"`
}
```

The `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:31-44]() specifies the allowed `status` values for findings: `candidate`, `confirmed`, `dismissed`, and `inconclusive`. It also defines `verification` states: `static`, `reproduced`, `not_attempted`. Confirmed findings require specific details like location, preconditions, trace, impact, and supporting evidence.

### `index.md` and `log.md`

These Markdown files provide human-readable summaries and logs of the audit.
*   `index.md` [audit/pkg/exts/audit/skills/report.md:46-49]() serves as the final OKF summary, containing frontmatter with `okf_version: "0.2"`. It covers the scope, revision, prioritized findings, reasoning, evidence links, coverage, and unresolved limits.
*   `log.md` [audit/pkg/exts/audit/skills/report.md:49]() is an investigation log, recording dated decisions and actions taken during the audit. It must contain Markdown headings [tools/okf/empty_log_test.go:25-26]().

Both files are created during report initialization [audit/internal/app/report.go:112-119]().

### Evidence Management and Provenance

Evidence files are stored in `raw/` and `evidence/` subdirectories within the report directory [audit/internal/app/report.go:97-101](). The `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:26-30]() mandates that evidence must be report-relative file paths and remain within the report bundle for portability. Absolute symlinks or Windows junctions are disallowed, while relative symlinks are permitted. The `reportEvidence` function [audit/internal/app/report_contract_test.go:68-103]() enforces these rules.

Provenance tracking is primarily handled by the `run.json` file's Git fields [audit/internal/app/report.go:26-31](), which record the codebase's state at the time of the audit.

#### Diagram: Audit Report Structure

```mermaid
graph TD
    subgraph "Audit Report Directory"
        A[run.json] --> B(ID, Workspace, Goal, Git Info, Status, Tools)
        C[session.jsonl] --> D(AOP Events, Resumable History)
        E[coverage.json] --> F(Reviewed, Scope, Examined, Excluded, Unsupported, Unresolved, Checks)
        G[findings.json] --> H(Array of Findings)
        I[index.md] --> J(OKF Summary, Frontmatter)
        K[log.md] --> L(Investigation Log)
        M[raw/] --> N(Raw Tool Outputs)
        O[evidence/] --> P(Supporting Evidence)
    end

    H --> Q(ID, Title, Status, Severity, Location, Preconditions, Trace, Impact, Evidence, Verification, Reproduction, Recommendation)
    F --> R(Tool, Status, Evidence)

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [audit/internal/app/report.go:21-66]()
*   [audit/internal/app/report.go:97-101]()
*   [audit/internal/app/report.go:112-119]()
*   [audit/internal/app/report.go:126-170]()
*   [audit/internal/app/report_contract_test.go:68-103]()
*   [audit/internal/app/profile.go:103-107]()
*   [audit/pkg/exts/audit/skills/report.md:18-49]()
*   [tools/okf/empty_log_test.go:25-26]()

## OKF Validation

The Open Knowledge Format (OKF) validation ensures that audit reports adhere to a defined standard. This is primarily handled by the `tools/okf` package.

### `tools/okf/validate.go`

The `Validate` function [tools/okf/validate.go:67-113]() in `tools/okf/validate.go` is the entry point for OKF validation. It takes a target path (file or directory) and a strictness flag, then walks through Markdown files, parsing their frontmatter and content.

The validation process involves:
1.  **Frontmatter Parsing**: Markdown files can have YAML frontmatter [tools/okf/validate.go:129-140](). The `splitFrontmatter` function [tools/okf/validate.go:171-184]() extracts this metadata.
2.  **Reserved Documents**: `index.md` and `log.md` are considered "reserved" documents [tools/okf/validate.go:127-128]() with specific validation rules.
    *   `index.md` at the bundle root must contain `okf_version` in its frontmatter [tools/okf/validate.go:145-159]().
    *   `log.md` must contain Markdown headings [tools/okf/validate.go:160-160]().
3.  **Concept Documents**: Other Markdown files are treated as "concept" documents and require frontmatter with a non-empty `type` field [tools/okf/validate.go:161-166](). Recommended fields like `title`, `description`, `status`, `stale_after`, `generated`, `verified`, and `sources` are also checked [tools/okf/validate.go:186-226]().
4.  **Link Resolution**: The validator checks for broken internal links within the Markdown files [tools/okf/validate.go:111-111]().
5.  **Issue Reporting**: Validation issues are collected in a `Report` struct [tools/okf/validate.go:40-44](), categorized by `Level` (Error or Warning) and including `Path`, `Rule`, and `Message`.

The `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:54-56]() explicitly states that `audit validate` (which uses `tools/okf/validate.go`) checks `coverage.json`, `findings.json`, enum values, evidence paths, and the OKF together.

#### Diagram: OKF Validation Process

```mermaid
graph TD
    A[Start Validation] --> B{Target: Directory or File?}
    B -- Directory --> C[Walk Directory, Find .md Files]
    B -- File --> D[Process Single .md File]
    C --> E[Collect Markdown Paths]
    D --> E
    E --> F{For each Markdown Path}
    F --> G[Read File Content]
    G --> H{Extract Frontmatter?}
    H -- Yes --> I[Parse YAML Frontmatter]
    H -- No --> J[No Frontmatter]
    I --> K{Check Reserved Docs (index.md, log.md)}
    J --> K
    K -- index.md --> L[Validate okf_version, only_okf_version]
    K -- log.md --> M[Validate Markdown Headings]
    K -- Other --> N[Check Concept Docs (type, title, description, status, etc.)]
    G --> O[Extract Internal Links]
    O --> P[Check Link Resolution]
    L --> Q[Collect Issues]
    M --> Q
    N --> Q
    P --> Q
    Q --> R[Generate Final Report]
    R --> S{Report.Valid()?}
    S -- Yes --> T[Validation Successful]
    S -- No --> U[Validation Failed, Issues Found]
```
Sources:
*   [tools/okf/validate.go:67-113]()
*   [tools/okf/validate.go:127-128]()
*   [tools/okf/validate.go:129-140]()
*   [tools/okf/validate.go:145-159]()
*   [tools/okf/validate.go:160-160]()
*   [tools/okf/validate.go:161-166]()
*   [tools/okf/validate.go:171-184]()
*   [tools/okf/validate.go:186-226]()
*   [audit/pkg/exts/audit/skills/report.md:54-56]()

## Finding States

Findings in `findings.json` can transition through several states, as defined in the `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:38-44]():
*   **candidate**: An initial identification of a potential issue.
*   **confirmed**: The issue has been verified, requiring an exact location, preconditions, trace, impact, and supporting evidence.
*   **dismissed**: The candidate issue was found to be a false positive or mitigated by existing protections. A reason for dismissal must be provided.
*   **inconclusive**: There is insufficient evidence to confirm or dismiss the issue.

The `verification` field for a finding can be `static`, `reproduced`, or `not_attempted`. `reproduced` should only be used if the reproduction steps were actually executed and the predicted security impact observed.

## Audit Workflow Skill

The `audit/pkg/exts/audit/skills/workflow.md` document [audit/pkg/exts/audit/skills/workflow.md:1-45]() outlines the recommended workflow for the `cyber-audit` agent. This skill guides the AI agent through a structured process to discover and report vulnerabilities.

The workflow includes:
1.  **Establish Scope**: Define the local repository, revision, user constraints, entry points, languages, and trust boundaries.
2.  **Form Hypotheses**: Generate potential vulnerability scenarios based on code understanding.
3.  **Trace Definitions and Uses**: Use tools like `rg` (ripgrep) and `ast-grep` to follow data flow and identify semantic links.
4.  **Run SCA and Content Checks**: Utilize tools like `osv-scanner` and `proton` for supporting evidence, checking manifests, lockfiles, and version constraints.
5.  **Construct Input/Preconditions**: For each candidate finding, define the necessary conditions to trigger the vulnerability and inspect the full path to impact.
6.  **Close Candidates**: Mark findings as `confirmed`, `dismissed`, or `inconclusive` with supporting evidence. Update `findings.json` and `coverage.json`, and validate the report using `audit validate`.

This workflow is injected into the agent's system prompt via the `auditext.Extension` [audit/pkg/exts/audit/extension.go:43-59](), ensuring the agent follows these steps during an audit.

## Report Repair Loop

The `cyber-audit` system includes a mechanism for the agent to repair its own reports if they fail validation. This is demonstrated in `TestOneShotReportRepairUsesSameContextAndHasLimit` [audit/internal/app/validation_test.go:78-171]().

When an audit run completes, the `finish` method [audit/internal/app/report.go:172-187]() attempts to validate the generated report. If validation fails, the agent receives feedback about the errors. It can then attempt to modify the report files (e.g., `coverage.json`, `log.md`) using its tools (like `write` or `bash` commands) to correct the issues. This repair process can involve multiple rounds, but it is bounded to prevent infinite loops [docs/audit-functional-validation-20260927.md:55-59](). The agent uses the same context and prior messages during the repair rounds [audit/internal/app/validation_test.go:125-127]().

The `audit/pkg/exts/audit/skills/report.md` skill document [audit/pkg/exts/audit/skills/report.md:57-59]() explicitly instructs the agent to run `audit validate` through bash before completion and mentions that one-shot runs return validation errors to the model for at most two repair rounds. The agent is also advised to repair report formatting and reuse real evidence, rather than inventing results.

#### Diagram: Report Repair Loop

```mermaid
graph TD
    A[Audit Run Completes] --> B{Call r.finish(ctx, runErr)}
    B --> C{Validate Report (r.validate(ctx))}
    C -- Validation Success --> D[Report Status: "completed"]
    C -- Validation Failure --> E[Report Status: "incomplete"]
    E --> F{Agent Receives Validation Errors}
    F --> G[Agent Modifies Report Files (e.g., coverage.json, log.md) using Tools]
    G --> H{Agent Re-submits Report for Validation}
    H -- Validation Success --> D
    H -- Validation Failure & Repair Limit Not Reached --> F
    H -- Validation Failure & Repair Limit Reached --> I[Report Status: "incomplete", Agent Fails to Repair]
```
Sources:
*   [audit/internal/app/report.go:172-187]()
*   [audit/internal/app/validation_test.go:78-171]()
*   [audit/pkg/exts/audit/skills/report.md:57-59]()
*   [docs/audit-functional-validation-20260927.md:55-59]()

---

# Page: CI/CD, Build System, and Development

# CI/CD, Build System, and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/native/sdk.sh](.github/native/sdk.sh)
- [.github/native/versions.env](.github/native/versions.env)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/go-release.yml](.github/workflows/go-release.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [docs/changelog.md](docs/changelog.md)
- [docs/record.md](docs/record.md)
- [docs/v1.0.0.md](docs/v1.0.0.md)

</details>



This page provides a high-level overview of the Continuous Integration/Continuous Deployment (CI/CD) pipelines, the build system, and the development practices for the Cyber Harness project. It outlines how code changes are validated, tested, and released, and introduces the tools and configurations that govern these processes. Detailed information on specific workflows and development guidelines can be found in the linked child pages.

## CI/CD Workflows

The project leverages GitHub Actions for its CI/CD processes, ensuring code quality, functionality, and release readiness. These workflows encompass various stages, from basic checks and unit tests to end-to-end (E2E) and functional scanner tests. The release process is automated and driven by Git tags, facilitating consistent and verifiable builds across multiple platforms and architectures.

For details, see [CI Workflows and Release Pipelines](#13.1).

### CI Workflow Overview

The primary CI workflow, defined in `.github/workflows/ci.yml` [ci.yml:1-504](), includes several jobs:

-   **`checks`**: Performs static analysis, `go mod tidy` verification [ci.yml:35-78](), architectural governance tests [ci.yml:80-82](), `go vet` [ci.yml:133-134](), and `golangci-lint` [ci.yml:156-161](). It also ensures that the standard CLI does not depend on `libcstx` [ci.yml:91-108]() and checks for proper submodule pinning [ci.yml:141-144]().
-   **`test`**: Executes unit tests with race detection and coverage analysis [ci.yml:183-193](), enforcing a minimum coverage floor [ci.yml:194-205](). It also runs tests for the `aop` module [ci.yml:184-188]().
-   **`windows-test`**: Runs native Windows package tests, specifically for `agent`, `pkg/runner`, and `pkg/web` [ci.yml:255-256]().

### Release Pipeline Overview

The release pipeline, orchestrated by `.github/workflows/go-release.yml` [go-release.yml:1-191](), is triggered by Git tags (e.g., `v*.*.*`) or manually via `workflow_dispatch` [go-release.yml:3-23](). It involves:

-   **`prepare`**: Resolves the release tag, verifies that a successful CI run exists for the target commit [go-release.yml:87-95](), and creates the Git tag if it doesn't already exist [go-release.yml:96-101]().
-   **`build`**: Calls the `release-build.yml` workflow [go-release.yml:107-111]() to perform the actual cross-compilation and artifact generation.
-   **`release`**: Downloads the built artifacts, generates a changelog from `docs/changelog.md` [go-release.yml:131-165](), and creates or updates a GitHub release [go-release.yml:168-191]().

#### Release Build Matrix

The `release-build.yml` workflow [release-build.yml:1-372]() defines a comprehensive build matrix for various platforms and architectures, including:

-   **`aiscan` (standard)**: Pure Go builds for Linux, macOS, and Windows (amd64, arm64) [release-build.yml:70-72]().
-   **`aiscan-full`**: Builds for Linux, macOS, and Windows (amd64, arm64 where supported), including features like Web UI, Playwright, and SQLite [release-build.yml:73-75]().
-   **`cyber-audit`**: Builds for Linux, macOS, and Windows (amd64, arm64) [release-build.yml:76-78]().
-   Cross-compilation for macOS on Linux is handled by `goreleaser` [release-build.yml:141-152]().
-   UPX compression is applied to Windows amd64 binaries [release-build.yml:203-209]().

The `.goreleaser.yml` [goreleaser.yml:1-92]() configuration drives the final packaging and checksum generation for these builds. It defines build profiles for `aiscan`, `aiscan-full`, and `cyber-audit`, specifying `CGO_ENABLED=0` for all of them, and uses build tags from `editions.env` [goreleaser.yml:45-46]().

**Release Build Process**
```mermaid
graph TD
    A[Push Tag vX.Y.Z or Workflow Dispatch] --> B(go-release.yml:prepare)
    B --> C{CI Run for Commit Successful?}
    C -- No --> D[Fail]
    C -- Yes --> E(go-release.yml:build)
    E --> F(release-build.yml:frontend)
    F --> G(release-build.yml:build Matrix)
    G -- Builds: aiscan, aiscan-full, cyber-audit --> H(Artifacts Uploaded)
    H --> I(go-release.yml:release)
    I --> J(Generate Changelog)
    J --> K(Create/Update GitHub Release)
    K --> L(Upload Artifacts to Release)
```
Sources:
- [.github/workflows/ci.yml:1-503]()
- [.github/workflows/go-release.yml:1-191]()
- [.github/workflows/release-build.yml:1-371]()
- [.goreleaser.yml:1-91]()
- [docs/changelog.md:1-1151]()

## Build System, Architecture Tests, and Development Guide

The project's build system is primarily managed through `Makefile` [Makefile:1-230]() targets and the `.github/native/sdk.sh` [sdk.sh:1-201]() script. These tools facilitate various build profiles, from standard pure-Go binaries to full-featured versions with CGO-enabled components.

For details, see [Build System, Architecture Tests, and Development Guide](#13.2).

### Build Targets

The `Makefile` [Makefile:1-230]() provides several targets for building different versions of the `aiscan` binary:

-   **`standard`**: Builds the `aiscan` binary with `CGO_ENABLED=0` and specific build tags (e.g., `forceposix`, `emptytemplates`, `noembed`, `osusergo`, `netgo`) [Makefile:50-51](). This results in a pure-Go binary.
-   **`agent`**: Builds the minimal `agent` binary [Makefile:46]().
-   **`full`**: Builds the `aiscan-full` binary with `CGO_ENABLED=0` and additional tags (e.g., `full`, `sqlite`) [Makefile:51-52](). This version includes features like the Web UI, Playwright, and SQLite. It first runs the `frontend` target to build the web assets [Makefile:119]().
-   **`record`**: Builds a `record`-enabled version of `aiscan`, which requires `CGO_ENABLED=1` and the native recorder SDK [Makefile:45](). This target depends on `record-native` to fetch or build the SDK [Makefile:110-112]().
-   **`audit`**: Builds the `cyber-audit` binary, optionally embedding tools [Makefile:174]().
-   **`proto-gen`**: Regenerates all AOP and Cyber protobuf bindings [Makefile:127]().
-   **`frontend`**: Builds the web frontend using `npm` [Makefile:119]().

The `editions.env` file [Makefile:50]() is the source of truth for build tags, which are then used by the `Makefile` and CI workflows. The `record` edition specifically requires `CGO_ENABLED=1` and the native SDK, which is downloaded and verified by `.github/native/sdk.sh` [sdk.sh:1-201]() based on versions pinned in `.github/native/versions.env` [versions.env:1-16]().

### Architectural Governance Tests

The codebase enforces strict architectural rules through tests run during the `checks` CI job [ci.yml:80-82]() and explicitly via `make check-architecture` [Makefile:155-157](). These tests ensure:

-   **Unidirectional Imports**: Prevents circular dependencies between core layers (e.g., `core` should not import `agent` or `tools`) [ci.yml:84-89]().
-   **AOP Isolation**: The `aop` protocol layer must not have runtime dependencies on other first-party modules like `agent`, `core`, or `pkg`.
-   **Runner/Web Boundaries**: The `pkg/runner` module must not depend on `pkg/web` or `pkg/rpc`.
-   **CGO Mode Validation**: Checks that the `aiscan` binary does not unexpectedly depend on `libcstx` [ci.yml:91-108]() and that the full edition builds with and without CGO [ci.yml:128-131]().
-   **Native Extension Ownership**: Ensures native libraries are from pinned modules and `libcstx` is only imported by `pkg/exts/cstx` [ci.yml:110-126]().

**Architectural Governance**
```mermaid
graph TD
    A[aop] --> B[agent]
    A --> C[core]
    A --> D[pkg]
    A --> E[tools]
    A --> F[cmd]

    B --> C
    B --> D
    B --> E
    B --> F

    C --> D
    C --> E
    C --> F

    D --> E
    D --> F

    E --> F

    subgraph "Forbidden Imports"
        B -- X --> A
        C -- X --> A
        C -- X --> B
        D -- X --> A
        D -- X --> B
        D -- X --> C
        E -- X --> A
        E -- X --> B
        E -- X --> C
        E -- X --> D
        F -- X --> A
        F -- X --> B
        F -- X --> C
        F -- X --> D
        F -- X --> E
    end

    subgraph "Specific Rules"
        cmd_agent[cmd/agent] -- X --> product_features[scanner, search, proxy, ioa, browser, record, web]
        aiscan[cmd/aiscan] -- X --> libcstx[github.com/chainreactors/libcstx/go]
        libcstx_imports[github.com/chainreactors/libcstx/go] -- X --> non_pkg_exts_cstx[other than pkg/exts/cstx]
        record_ext[pkg/exts/record] -- X --> direct_ffi[go-astiav, #cgo pkg-config]
    end
```
Sources:
- [ci.yml:84-89]()
- [ci.yml:91-108]()
- [ci.yml:110-126]()
- [ci.yml:128-131]()
- [Makefile:155-157]()

### Development Guide

The development guide covers how to extend `aiscan` with new functionalities:

-   **Pseudo-commands**: These are built-in commands that behave like shell commands but are handled internally by `aiscan`.
-   **Extensions and Skills**: The system uses an extension lifecycle (`core/extension`) and typed resource `Points` for capability contribution. Skills (`SKILL.md`) guide AI agent behavior and tool usage.
-   **Proto/Schema Definitions and Code Generation**: Protocol buffers (`.proto` files) define message schemas, and code generation (`make proto-gen` [Makefile:127]()) creates Go bindings for these definitions.
-   **Linting**: The project uses `golangci-lint` [ci.yml:156-161]() with a configuration defined in `.golangci.yml` to enforce code style and quality.
-   **Integration Tests**: The `cmd/harness` [Makefile:141-154]() package provides infrastructure for running integration tests, including scenarios with real LLMs (`make harness-llm`).

Sources:
- [Makefile:1-230]()
- [Makefile:141-154]()
- [Makefile:127]()
- [ci.yml:156-161]()
- [docs/record.md:58-88]()

---

# Page: CI Workflows and Release Pipelines

# CI Workflows and Release Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/go-release.yml](.github/workflows/go-release.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.github/workflows/scanner-regression.yml](.github/workflows/scanner-regression.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [cmd/aiscan/imports_record_full_test.go](cmd/aiscan/imports_record_full_test.go)
- [cmd/aiscan/manifest_test.go](cmd/aiscan/manifest_test.go)
- [cmd/harness/process_test.go](cmd/harness/process_test.go)
- [docs/changelog.md](docs/changelog.md)
- [docs/v1.0.0.md](docs/v1.0.0.md)
- [editions.env](editions.env)

</details>



This page details the Continuous Integration (CI) workflows and release pipelines used in the `cyber-harness` project. It covers the GitHub Actions configurations for CI checks, testing, end-to-end (E2E) tests, scanner functional tests, and release verification. It also explains the release preparation process driven by Git tags and `goreleaser`, the cross-compilation matrix using Zig, UPX compression, smoke tests, SHA-256 checksum generation, and the build profiles defined in `.goreleaser.yml`.

## GitHub Actions CI Workflows

The project utilizes several GitHub Actions workflows to ensure code quality, functionality, and proper release mechanics. The primary CI workflow is defined in `.github/workflows/ci.yml` [`.github/workflows/ci.yml:1-504`]().

### `ci.yml` Checks

The `checks` job in `ci.yml` [`.github/workflows/ci.yml:18-161`]() performs a series of static analysis and consistency checks:

*   **Checkout**: Recursively checks out the repository and its submodules [`.github/workflows/ci.yml:21-24`]().
*   **Go Module Tidy**: Verifies that `go.mod` and `go.sum` are tidy for both the main module and the `aop` submodule. It retries `go mod tidy` up to three times to handle transient issues [`.github/workflows/ci.yml:33-78`](). If changes are detected, it fails and instructs the developer to run `go mod tidy` locally.
*   **Dependency Layer Checks**: Runs architectural tests to ensure correct dependency layering and prevent circular dependencies or unauthorized imports [`.github/workflows/ci.yml:80-81`](). For example, `cmd/agent` should not reach product features outside the minimal agent graph [`.github/workflows/ci.yml:83-89`]().
*   **`libcstx` Dependency Check**: Ensures that `aiscan` (both standard and full editions, with and without CGO) does not depend on `libcstx` [`.github/workflows/ci.yml:93-108`](). It also enforces that `libcstx` may only be imported by `pkg/exts/cstx` [`.github/workflows/ci.yml:118-121`]().
*   **Native Extension Ownership**: Checks that native libraries are not tracked in Git and that `record` links only through its Extension-owned FFI [`.github/workflows/ci.yml:110-127`]().
*   **Full Edition Build with/without CGO**: Ensures the full edition builds successfully with both `CGO_ENABLED=0` and `CGO_ENABLED=1` [`.github/workflows/ci.yml:129-132`]().
*   **`go vet`**: Runs `go vet` for static analysis [`.github/workflows/ci.yml:134-135`]().
*   **Public Scanner Regressions Compilation**: Compiles public scanner regressions with specific build tags (`FULL_CAPS_TAGS integration`) to catch compilation issues early [`.github/workflows/ci.yml:137-139`]().
*   **Whitespace and Submodule Pins**: Checks for uncommitted whitespace changes and ensures submodule pins are clean [`.github/workflows/ci.yml:141-145`]().
*   **GoReleaser Check**: Validates the `.goreleaser.yml` definition to catch errors before a release [`.github/workflows/ci.yml:147-154`]().
*   **`golangci-lint`**: Executes `golangci-lint` with a timeout [`.github/workflows/ci.yml:156-161`]().

Sources:
- `.github/workflows/ci.yml`
- `editions.env`

### `ci.yml` Tests

The `test` job in `ci.yml` [`.github/workflows/ci.yml:162-396`]() focuses on running unit tests and ensuring code coverage.

*   **Checkout and Go Setup**: Similar to the `checks` job [`.github/workflows/ci.yml:166-179`]().
*   **Generate Embedded Resources**: Runs `go generate ./tools/resources/... ./tools/proton/resources/...` to ensure embedded resources are up-to-date [`.github/workflows/ci.yml:181-182`]().
*   **AOP Module Tests**: Runs tests for the `aop` module with race detection and coverage profiling [`.github/workflows/ci.yml:184-190`]().
*   **Unit Tests with Coverage**: Executes unit tests for the main module with race detection, coverage profiling, and specific build tags (`FULL_CAPS_TAGS`) [`.github/workflows/ci.yml:192-200`]().
*   **Enforce Coverage Floor**: Checks if the total code coverage meets a defined floor (currently 50.0%) [`.github/workflows/ci.yml:202-213`]().
*   **Check Generated Resources**: Verifies that generated resources (e.g., `core/resources/template.go`) are committed [`.github/workflows/ci.yml:215-216`]().
*   **Display Coverage Summary**: Prints a summary of code coverage for both the root and `aop` modules [`.github/workflows/ci.yml:218-232`]().
*   **Upload Coverage Artifact**: Uploads the coverage reports as an artifact [`.github/workflows/ci.yml:234-242`]().

The `windows-test` job [`.github/workflows/ci.yml:244-264`]() specifically runs native Windows package tests for `agent`, `pkg/runner`, and `pkg/web` with `CGO_ENABLED` set to 1 and `re2_cgo`, `re2_static` tags. It also sets up `mingw` for `libcstx` [`.github/workflows/ci.yml:258-260`]().

Sources:
- `.github/workflows/ci.yml`
- `editions.env`

### Scanner Functional Tests (`scanner-regression.yml`)

The `scanner-regression.yml` workflow [`.github/workflows/scanner-regression.yml:1-84`]() is a scheduled workflow that runs weekly to catch regressions in the scanner engines. It includes:

*   **Public Functional Tests**: Runs bounded public scanner regressions for `Test(ScannerPublicIntegration|FullScannerPublicIntegration)$` in the `tools` package with `FULL_CAPS_TAGS integration` tags [`.github/workflows/scanner-regression.yml:16-41`]().
*   **Race Stress Tests**: Repeats concurrency tests for `agent` and `cmd/aiscan` with race detection to identify potential data races [`.github/workflows/scanner-regression.yml:43-65`]().
*   **Web Events, Cancellation, and Reload Concurrency Tests**: Focuses on concurrency tests for web events, cancellation, and reload mechanisms within `pkg/web/service` and `pkg/web/api` [`.github/workflows/scanner-regression.yml:67-75`]().
*   **Fuzz AOP Envelope Decoding**: Fuzzes the AOP envelope binary round trip decoding for 30 seconds to ensure robustness [`.github/workflows/scanner-regression.yml:77-84`]().

Sources:
- `.github/workflows/scanner-regression.yml`
- `editions.env`

### CI Workflow Diagram

The following diagram illustrates the flow of the `ci.yml` workflow.

```mermaid
graph TD
    A[Push/Pull Request/Workflow Dispatch] --> B{ci.yml Trigger}

    subgraph Checks Job
        B --> C1[Checkout]
        C1 --> C2[Set up Go]
        C2 --> C3[Load Build Editions]
        C3 --> C4[Check go mod tidy]
        C4 --> C5[Check AOP module tidy]
        C5 --> C6[Check repository architecture and dependencies]
        C6 --> C7[Build minimal agent]
        C7 --> C8[Ensure aiscan does not depend on libcstx]
        C8 --> C9[Enforce native Extension ownership]
        C9 --> C10[Ensure full edition builds with and without cgo]
        C10 --> C11[Run go vet]
        C11 --> C12[Compile public scanner regressions]
        C12 --> C13[Check whitespace and submodule pins]
        C13 --> C14[Check the release build definition]
        C14 --> C15[Run golangci-lint]
    end

    subgraph Test Job
        C15 --> T1[Checkout]
        T1 --> T2[Set up Go]
        T2 --> T3[Load Build Editions]
        T3 --> T4[Generate embedded resources]
        T4 --> T5[Run AOP module tests]
        T5 --> T6[Run unit tests with coverage]
        T6 --> T7[Enforce coverage floor]
        T7 --> T8[Check generated resources are committed]
        T8 --> T9[Display coverage summary]
        T9 --> T10[Upload coverage artifact]
    end

    subgraph Windows Test Job
        T10 --> W1[Checkout]
        W1 --> W2[Set up Go]
        W2 --> W3[Load Build Editions]
        W3 --> W4[Set up mingw for libcstx]
        W4 --> W5[Run native Windows package tests]
    end

    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
    C8 --> C9
    C9 --> C10
    C10 --> C11
    C11 --> C12
    C12 --> C13
    C13 --> C14
    C14 --> C15

    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> T9
    T9 --> T10

    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
```
Sources:
- `.github/workflows/ci.yml`

## Release Pipelines

The release process is managed by the `go-release.yml` workflow [`.github/workflows/go-release.yml:1-198`]() and relies on `goreleaser` for building and packaging.

### Release Preparation (`go-release.yml`)

The `go-release.yml` workflow is triggered on Git tag pushes (e.g., `v*.*.*`) or manually via `workflow_dispatch` [`.github/workflows/go-release.yml:3-23`]().

*   **`prepare` Job**: This job is responsible for resolving the release tag and verifying that the target commit has a successful CI run.
    *   It checks out the repository at the specified tag or reference [`.github/workflows/go-release.yml:39-44`]().
    *   It resolves the release tag, validating its format (e.g., `v1.2.3`) [`.github/workflows/go-release.yml:46-66`]().
    *   It verifies that the commit associated with the tag has a successful `ci.yml` run. If no successful CI run is found, the release fails [`.github/workflows/go-release.yml:87-94`](). This ensures that only thoroughly tested code is released.
    *   If the tag does not exist (e.g., for a manual dispatch), it creates the tag and pushes it to the repository [`.github/workflows/go-release.yml:96-101`]().

Sources:
- `.github/workflows/go-release.yml`

### Release Build Matrix (`release-build.yml`)

The `build` job in `go-release.yml` calls the reusable `release-build.yml` workflow [`.github/workflows/go-release.yml:106-111`](). This workflow handles the actual compilation and packaging of the binaries across different platforms and architectures.

*   **`frontend` Job**: This job builds the embedded frontend once for all full targets.
    *   It checks out the repository and sets up Node.js [`.github/workflows/release-build.yml:31-44`]().
    *   It builds the frontend using `npm` and verifies that the output files exist [`.github/workflows/release-build.yml:46-50`]().
    *   The built frontend is uploaded as an artifact, which is then downloaded by the `build` jobs that require it [`.github/workflows/release-build.yml:52-57`]().

*   **`build` Job**: This job uses a matrix strategy to build different profiles (`aiscan`, `aiscan-full`, `cyber-audit`) for various operating systems and architectures [`.github/workflows/release-build.yml:61-78`]().
    *   **Standard Build (`aiscan`)**: `CGO_ENABLED=0` for Linux, macOS, and Windows (amd64, arm64) [`.github/workflows/release-build.yml:70-73`](). This build profile includes `agent`, core scanners, proxy, skills, and IOA [docs/changelog.md:74]().
    *   **Full Build (`aiscan-full`)**: `CGO_ENABLED=0` for Linux, macOS, and Windows (amd64, arm64) [`.github/workflows/release-build.yml:74-77`](). This profile adds Web, Chromium reuse, Katana, and passive recon capabilities [docs/changelog.md:75]().
    *   **Cyber Audit Build (`cyber-audit`)**: `CGO_ENABLED=0` for Linux, macOS, and Windows (amd64, arm64) [`.github/workflows/release-build.yml:78-81`](). This is a separate distribution for model-assisted auditing [docs/changelog.md:13]().
    *   **Embedded Resources**: `go generate ./tools/resources ./tools/proton/resources` is run to ensure embedded resources are included [`.github/workflows/release-build.yml:105-106`]().
    *   **Tool Metadata Generation**: `make arsenal-spec audit-arsenal-spec` is run to generate tool metadata [`.github/workflows/release-build.yml:108-109`]().
    *   **Binary Building**: `goreleaser build` is invoked for each target in the matrix, specifying the `id` and `single-target` flag [`.github/workflows/release-build.yml:121-143`]().
    *   **Smoke Tests**: For Linux `amd64` builds, a smoke test is performed by running the binary with `--version` to ensure it's executable and reports the correct version [`.github/workflows/release-build.yml:154-157`]().
    *   **Artifact Upload**: The built binaries are uploaded as artifacts [`.github/workflows/release-build.yml:162-167`]().

*   **`package` Job**: This job collects all built artifacts and performs final packaging steps.
    *   **Download Artifacts**: Downloads all `release-*` artifacts from the `build` jobs [`.github/workflows/release-build.yml:183-188`]().
    *   **Install Pinned UPX**: Downloads and verifies a specific version of UPX [`.github/workflows/release-build.yml:190-201`]().
    *   **UPX Compression**: Binaries for Windows `amd64` are compressed using UPX [`.github/workflows/release-build.yml:203-209`]().
    *   **SHA-256 Checksums**: SHA-256 checksums are generated for all release artifacts [`.github/workflows/release-build.yml:211-216`]().
    *   **Archive Creation**: Creates `.zip` archives for each build, including `README.md` and `docs/*` [`.github/workflows/release-build.yml:218-240`]().
    *   **Smoke Tests**: For Windows builds, a smoke test is performed by extracting the archive and running `aiscan-full.exe --version` to ensure the binary is executable [`.github/workflows/release-build.yml:242-250`]().
    *   **Upload Release Bundle**: Uploads the final packaged archives and checksums as a `release-bundle` artifact [`.github/workflows/release-build.yml:252-257`]().

Sources:
- `.github/workflows/go-release.yml`
- `.github/workflows/release-build.yml`
- `.goreleaser.yml`
- `docs/changelog.md`
- `docs/v1.0.0.md`

### Release Publication (`go-release.yml`)

The `release` job in `go-release.yml` [`.github/workflows/go-release.yml:113-192`]() handles the final publication to GitHub Releases.

*   **Download Release Bundle**: Downloads the artifacts generated by the `package` job [`.github/workflows/go-release.yml:126-129`]().
*   **Generate Changelog**: Extracts release notes from `docs/changelog.md` for the current tag. If no specific entry is found, it generates a changelog from Git commit messages since the previous tag [`.github/workflows/go-release.yml:131-165`]().
*   **Create or Update Release**: Uses the `gh release` CLI to create a new draft release or update an existing one.
    *   It prevents overwriting already published releases [`.github/workflows/go-release.yml:175-178`]().
    *   It uploads the built artifacts and sets the release title and notes [`.github/workflows/go-release.yml:187-188`]().
    *   If `prerelease` input is true, it publishes the release immediately as a prerelease [`.github/workflows/go-release.yml:189-191`]().

Sources:
- `.github/workflows/go-release.yml`
- `docs/changelog.md`

### Release Pipeline Diagram

```mermaid
graph TD
    A[Push Tag vX.Y.Z or Workflow Dispatch] --> B{go-release.yml Trigger}

    subgraph Prepare Job
        B --> P1[Checkout]
        P1 --> P2[Resolve Release Tag]
        P2 --> P3{Verify Successful CI Run for Commit?}
        P3 -- Yes --> P4[Create/Push Tag if not exists]
        P3 -- No --> P5[Fail Release]
        P4 --> P6[Output Tag and Ref]
    end

    subgraph Frontend Build Job
        P6 --> F1[Checkout]
        F1 --> F2[Set up Node.js]
        F2 --> F3[Build Embedded Frontend]
        F3 --> F4[Upload Embedded Frontend Artifact]
    end

    subgraph Build Matrix Job (release-build.yml)
        F4 & P6 --> M1[Checkout]
        M1 --> M2[Set up Go]
        M2 --> M3[Download Embedded Frontend (if aiscan-full)]
        M3 --> M4[Generate Embedded Resources]
        M4 --> M5[Generate Tool Metadata]
        M5 --> M6[Load Build Editions]
        M6 --> M7[Install GoReleaser]
        M7 --> M8{Matrix: aiscan, aiscan-full, cyber-audit}
        M8 --> M9[Build Binary (goreleaser build)]
        M9 --> M10[Run Smoke Tests (Linux amd64)]
        M10 --> M11[Upload Release Artifacts]
    end

    subgraph Package Job
        M11 & P6 --> PK1[Checkout]
        PK1 --> PK2[Download all artifacts]
        PK2 --> PK3[Install Pinned UPX]
        PK3 --> PK4[Compress Windows amd64 binaries with UPX]
        PK4 --> PK5[Generate SHA-256 Checksums]
        PK5 --> PK6[Create Archives (ZIP)]
        PK6 --> PK7[Run Smoke Tests (Windows)]
        PK7 --> PK8[Upload Release Bundle Artifact]
    end

    subgraph Release Job
        PK8 & P6 --> R1[Checkout]
        R1 --> R2[Download Release Bundle]
        R2 --> R3[Generate Changelog]
        R3 --> R4[Create or Update GitHub Release]
    end
```
Sources:
- `.github/workflows/go-release.yml`
- `.github/workflows/release-build.yml`
- `.goreleaser.yml`

## `.goreleaser.yml` Build Profiles

The `.goreleaser.yml` file [`.goreleaser.yml:1-92`]() defines the build process for releases. It is designed to be driven by `goreleaser build --id <id> --single-target` from the `release-build.yml` workflow, rather than `goreleaser release` [`.goreleaser.yml:5-17`]().

*   **`dist`**: Specifies a scratch space for `goreleaser` to build into, which is `.cache/goreleaser` [`.goreleaser.yml:26-27`](). This ensures that the `dist/build` directory used by the workflow for collecting artifacts remains clean.

*   **`builds`**: Defines three main build profiles:
    *   **`aiscan` (Standard)**:
        *   `main: ./cmd/aiscan` [`.goreleaser.yml:29-30`]().
        *   `binary: aiscan` [`.goreleaser.yml:31`]().
        *   `env: CGO_ENABLED=0` [`.goreleaser.yml:32-33`](). This ensures a pure Go build.
        *   Targets Linux, macOS, Windows for `amd64` and `arm64` [`.goreleaser.yml:34-39`]().
        *   `flags`: `-trimpath`, `-buildvcs=false` [`.goreleaser.yml:40-42`]().
        *   `tags`: Uses `{{ .Env.STANDARD_TAGS }}` which are loaded from `editions.env` [`.goreleaser.yml:43-45`]().
        *   `ldflags`: Strips debug information (`-s -w`) and injects the version (`-X github.com/chainreactors/cyber/pkg/config.Version={{ .Version }}`) [`.goreleaser.yml:46-48`]().
    *   **`aiscan-full` (Full)**:
        *   `main: ./cmd/aiscan` [`.goreleaser.yml:50-51`]().
        *   `binary: aiscan-full` [`.goreleaser.yml:52`]().
        *   `env: CGO_ENABLED=0` [`.goreleaser.yml:53-56`](). The full edition also uses a pure-Go backend for RE2 and relies on the TypeScript/WASM package for CSTX in the browser.
        *   Targets Linux, macOS, Windows for `amd64` and `arm64` [`.goreleaser.yml:57-62`]().
        *   `flags`: `-trimpath`, `-buildvcs=false` [`.goreleaser.yml:63-65`]().
        *   `tags`: Uses `{{ .Env.FULL_TAGS }}` from `editions.env` [`.goreleaser.yml:66-68`]().
        *   `ldflags`: Similar to the standard build [`.goreleaser.yml:69-71`]().
    *   **`cyber-audit`**:
        *   `dir: audit` [`.goreleaser.yml:73`]().
        *   `main: ./cmd/cyber-audit` [`.goreleaser.yml:74`]().
        *   `binary: cyber-audit` [`.goreleaser.yml:75`]().
        *   `env: CGO_ENABLED=0`, `GOWORK=off` [`.goreleaser.yml:76-78`]().
        *   Targets Linux, macOS, Windows for `amd64` and `arm64` [`.goreleaser.yml:79-84`]().
        *   `flags`: `-trimpath`, `-buildvcs=false` [`.goreleaser.yml:85-87`]().
        *   `tags`: `arsenal_embed` [`.goreleaser.yml:88-90`]().
        *   `ldflags`: Similar to the other builds [`.goreleaser.yml:91-93`]().

Sources:
- `.goreleaser.yml`
- `editions.env`

---

# Page: Build System, Architecture Tests, and Development Guide

# Build System, Architecture Tests, and Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/native/sdk.sh](.github/native/sdk.sh)
- [.github/native/versions.env](.github/native/versions.env)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [agent/hooks/hooks_test.go](agent/hooks/hooks_test.go)
- [agent/loop_test.go](agent/loop_test.go)
- [agent/skills/bundle_test.go](agent/skills/bundle_test.go)
- [agent/skills/embed.go](agent/skills/embed.go)
- [aop/helpers.go](aop/helpers.go)
- [aop/helpers_test.go](aop/helpers_test.go)
- [cmd/harness/README.md](cmd/harness/README.md)
- [cmd/harness/cli_agent_test.go](cmd/harness/cli_agent_test.go)
- [cmd/harness/configuration_test.go](cmd/harness/configuration_test.go)
- [cmd/harness/llm_test.go](cmd/harness/llm_test.go)
- [cmd/harness/process_windows_test.go](cmd/harness/process_windows_test.go)
- [cmd/harness/scan_test.go](cmd/harness/scan_test.go)
- [core/extension/extension_test.go](core/extension/extension_test.go)
- [docs/record.md](docs/record.md)
- [docs/shared-cli-functional-validation-20260927.md](docs/shared-cli-functional-validation-20260927.md)
- [docs/user/web.md](docs/user/web.md)
- [internal/architecture/architecture_test.go](internal/architecture/architecture_test.go)
- [pkg/exts/skills/library.go](pkg/exts/skills/library.go)
- [pkg/web/service/endpoints_test.go](pkg/web/service/endpoints_test.go)

</details>



This page details the build system, architectural governance tests, and development guidelines for the AIScan codebase. It covers the `Makefile` and `build.sh` targets, the various architectural checks enforced in CI, the process for extending the system with pseudo-commands, factories, and skills, and the tools used for code generation and linting.

## Build System Overview

The AIScan project uses a combination of `Makefile` and `build.sh` for managing its build process. The `Makefile` provides a set of standard targets for building different versions of the `aiscan` binary, while `build.sh` offers a more flexible command-line interface for custom builds, especially for injecting configuration values at compile time.

### Makefile Targets

The `Makefile` defines several targets for building the `aiscan` application and its components.

| Target | Description | Command |
| :----- | :---------- | :------ |
| `standard` | Builds the standard `aiscan` binary (pure Go, `CGO_ENABLED=0`). This is the default target. | `$(GO) build ... -tags "$(STANDARD_TAGS)" -o "$(STANDARD_BIN)" ./cmd/aiscan` [Makefile:200-201]() |
| `agent` | Builds the minimal local agent binary. | `$(GO) build ... -tags "$(AGENT_TAGS)" -o "$(AGENT_BIN)" ./cmd/agent` [Makefile:203-204]() |
| `audit` | Builds the `cyber-audit` binary, optionally embedding all required external tools. | `$(GO) build ... -tags "$(AUDIT_TAGS)" -o "$(AUDIT_BIN)" ./audit/cmd/cyber-audit` [Makefile:174-175]() |
| `full` | Builds frontend, then builds the full edition. | `$(GO) build ... -tags "$(FULL_TAGS)" -o "$(FULL_BIN)" ./cmd/aiscan` [Makefile:206-207]() |
| `record` | Builds the record-enabled edition (supported platforms only). This fetches the native SDK if not present. | `$(RECORD_BUILD_ENV) CGO_ENABLED=1 $(GO) build ... -tags "$(RECORD_TAGS)" -o "$(RECORD_BIN)" ./cmd/aiscan` [Makefile:209-210]() |
| `frontend` | Builds only `web/frontend` into `web/static`. | `$(NPM) --prefix "$(WEB_DIR)" run build` [Makefile:180-180]() |
| `proto-gen` | Regenerates all AOP and Cyber protobuf bindings. | `$(GO) run ./cmd/gen` [Makefile:182-182]() |
| `record-native` | Installs the recorder SDK by downloading and unpacking it. | `$(BASH) ".github/native/sdk.sh" fetch record "$(RECORD_PLATFORM)" "$(RECORD_ARCH)"` [Makefile:212-212]() |
| `web` | Builds the full edition and starts the Web UI. | `"$(FULL_BIN)" web --addr "$(WEB_ADDR)" $(if $(strip $(WEB_TOKEN)),--token "$(WEB_TOKEN)",)` [Makefile:184-184]() |
| `all` | Builds the standard and full editions. | `standard full` [Makefile:186-186]() |
| `clean` | Removes all built binaries. | `rm -f "$(STANDARD_BIN)" "$(FULL_BIN)" "$(RECORD_BIN)" "$(AGENT_BIN)" "$(AUDIT_BIN)"` [Makefile:188-188]()
| `harness` | Runs user scenarios against the real application process. | `$(GO) test -count=1 -v -timeout 5m ./cmd/harness/...` [Makefile:141-141]()
| `harness-llm` | Runs real LLM scenarios (requires explicit credentials). | `$(GO) test -tags live_llm -run '^TestLiveLLM' -count=1 -v -timeout 8m ./cmd/harness/...` [Makefile:144-144]()
| `check-architecture` | Runs static repository and dependency guards. | `$(GO) test -count=1 ./core/extension ./core/registry ./pkg/exts` [Makefile:156-156]()
| `embed-resources` | Generates and embeds resources instead of loading them. | `$(GO) generate ./tools/resources ./tools/proton/resources` [Makefile:164-164]()
| `embed-arsenal` | Downloads tools and generates target-specific embedding for `aiscan`. | `GOOS=$(shell $(GO) env GOHOSTOS) GOARCH=$(shell $(GO) env GOHOSTARCH) $(GO) run github.com/chainreactors/crtm/cmd/crtm-bundle -config "$(ARSENAL_CONFIG)" -target "$(ARSENAL_GOOS)/$(ARSENAL_GOARCH)" -output cmd/aiscan -package main` [Makefile:167-168]()
| `embed-audit` | Downloads tools and generates target-specific embedding for `cyber-audit`. | `GOOS=$(shell $(GO) env GOHOSTOS) GOARCH=$(shell $(GO) env GOHOSTARCH) $(GO) run github.com/chainreactors/crtm/cmd/crtm-bundle -config "$(AUDIT_ARSENAL_CONFIG)" -target "$(ARSENAL_GOOS)/$(ARSENAL_GOARCH)" -output audit/internal/toolchain -package toolchain` [Makefile:171-172]()

The `Makefile` uses `CGO_ENABLED` and build tags to control which features are included in the final binary. For example, `STANDARD_TAGS` includes `forceposix`, `emptytemplates`, `noembed`, `osusergo`, and `netgo` [Makefile:56-56](), while `FULL_TAGS` adds `full`, `sqlite` [Makefile:57-57](). The `RECORD_TAGS` add `record` to the `FULL_TAGS` [Makefile:58-58]().

Sources: [Makefile:1-230]()

### `build.sh` Script

The `build.sh` script provides a more granular control over the build process, allowing developers to specify target platforms, inject configuration values, and choose build profiles.

**Key Features:**

*   **Platform Selection:** Use `-o` to specify target `os/arch` combinations (e.g., `./build.sh -o linux/amd64`).
*   **Configuration Injection:** Supports overriding LLM provider settings, Cyberhub URLs, IOA settings, and scan verification parameters via command-line flags (e.g., `--llm-provider openai`, `--cyberhub-url`). These CLI flags take precedence over values defined in `aiscan.yaml`.
*   **Build Profiles:** Supports `mini` (default) and `full` profiles, similar to `Makefile`'s standard and full builds.
*   **Resource Embedding:** The `--embed` flag allows embedding scan resources by omitting `emptytemplates` and `noembed` tags.
*   **Ldflags Generation:** The `-g` or `--ldflags` option prints the generated `ldflags` without performing a build, useful for custom build commands.

**Configuration Resolution:**
The script resolves configuration values by prioritizing CLI arguments over `aiscan.yaml` entries. The `yaml_val` function extracts values from the `aiscan.yaml` file.

**Example Usage:**

```bash
./build.sh                                  # standard: 编译全部纯 Go 平台
./build.sh -o linux/amd64                   # 快速编译单一平台
./build.sh --config prod.yaml -o linux/amd64  # 使用生产配置编译
./build.sh --llm-provider openai --llm-base-url https://api.deepseek.com/v1 --llm-model deepseek-chat
./build.sh --embed                            # 嵌入资源的完整构建
./build.sh --profile full                     # full: 为当前平台启用 CGO 构建
```

Sources: [build.sh:1-196]()

### Native SDK Management (Record Extension)

The `record` extension provides desktop and window capture capabilities, which require a native SDK. This SDK is prebuilt and published by `chainreactors/native`. The `Makefile` and `.github/native/sdk.sh` script manage its download, verification, and unpacking.

The `record` edition of `aiscan` requires `CGO_ENABLED=1` and statically links a feature-minimal FFmpeg and x264.

**SDK Details:**
*   **Source:** `chainreactors/native` repository.
*   **Version Pinning:** `RECORD_NATIVE_VERSION` and `RECORD_NATIVE_RELEASE` are defined in `.github/native/versions.env` [versions.env:14-15]().
*   **Download Script:** `.github/native/sdk.sh` handles fetching the SDK archive, verifying its SHA-256 checksum, and unpacking it into `.cache/native/record/<os>_<arch>` [sdk.sh:99-101]().
*   **Linking Environment:** The `sdk.sh env record` command prints the `CGO_LDFLAGS` required for linking against the SDK [sdk.sh:117-119](). The `Makefile` automatically sets `RECORD_BUILD_ENV` to include these flags [Makefile:112-112]().

**Build Process:**
1.  `make record-native`: Downloads and installs the SDK [Makefile:212-212]().
2.  `make record`: Builds the `aiscan-record` binary, which implicitly depends on `record-native` [Makefile:209-210]().

```mermaid
graph TD
    A[Makefile "record" target] --> B[make record-native]
    B --> C[sdk.sh fetch record]
    C --> D[Download native-record-<version>-<os>_<arch>.tar.gz]
    D --> E[Verify SHA-256]
    E --> F[Unpack to .cache/native/record/<os>_<arch>]
    F --> G[Set CGO_LDFLAGS for linking]
    G --> H[Go build aiscan-record with CGO_ENABLED=1 and record tags]
```

Sources: [Makefile:98-112](), [docs/record.md:89-118](), [.github/native/sdk.sh:1-200](), [.github/native/versions.env:1-15]()

## Architectural Governance Tests

The project enforces strict architectural rules through automated tests, primarily located in `internal/architecture/architecture_test.go`. These tests ensure that the codebase maintains its layered structure, prevents unwanted dependencies, and adheres to specific design principles.

### Unidirectional Imports

The core principle of the architecture is unidirectional imports, meaning higher-level layers can import lower-level layers, but not vice-versa.

*   **`agent/` package:** The agent runtime is distribution-neutral. It must not contain product identity literals like `"cyber"` or `cyber://` [internal/architecture/architecture_test.go:57-67](). It also must not import `pkg/`, `tools/`, `cmd/`, or `core/extension` [internal/architecture/architecture_test.go:101-105]().
*   **`pkg/config/` or `pkg/cli/configuration/`:** These packages should only import configuration declarations and are forbidden from importing product implementations from `pkg/exts/`, `cmd/`, or `tools/` [internal/architecture/architecture_test.go:83-88]().
*   **`agent/session` or `agent/`:** These should not depend on the optional `agent/subagent` capability [internal/architecture/architecture_test.go:90-92]().
*   **`tools/scan/`:** This package should not bypass the injected scanner `Worker` by directly importing `agent/subagent` or `agent/session` [internal/architecture/architecture_test.go:93-96]().

```mermaid
graph TD
    subgraph "Layered Architecture"
        A[cmd] --> B[tools]
        B --> C[pkg]
        C --> D[core]
        D --> E[agent]
        E --> F[aop]
    end

    F -- "No imports from higher layers" --> E
    E -- "No imports from higher layers" --> D
    D -- "No imports from higher layers" --> C
    C -- "No imports from higher layers" --> B
    B -- "No imports from higher layers" --> A

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#ffb,stroke:#333,stroke-width:2px
    style E fill:#fbb,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
```
Sources: [internal/architecture/architecture_test.go:38-124]()

### AOP Isolation

The `aop` package is a critical protocol layer and is strictly isolated from runtime dependencies. This ensures that the AOP definitions can be used independently without pulling in the entire application's runtime. The `TestRuntimeDependencies` function explicitly checks that `aop` does not import `agent`, `core`, `pkg`, `tools`, or `cmd` [internal/architecture/architecture_test.go:48-54]().

```mermaid
graph TD
    A["aop (Protocol Layer)"]
    B["agent (LLM Loop)"]
    C["core (Shared Libraries)"]
    D["pkg (Runtime Services)"]
    E["tools (Capabilities)"]
    F["cmd (Entrypoints)"]

    A -- "No imports from" --> B
    A -- "No imports from" --> C
    A -- "No imports from" --> D
    A -- "No imports from" --> E
    A -- "No imports from" --> F
```
Sources: [internal/architecture/architecture_test.go:48-54]()

### Runner/Web Boundaries

The `pkg/web/service` and `pkg/web` packages, which handle the web UI and API, have specific installation rules. For instance, `pkg/web/service` is owned by `pkg/exts/web` and its `NewService`, `NewSQLiteStore`, `NewAgentPool`, and `ScanSchema` symbols [internal/architecture/architecture_test.go:168-168](). Similarly, `pkg/web` is owned by `pkg/exts/web` for its routing functions [internal/architecture/architecture_test.go:169-169](). This ensures that web-related components are properly composed through the extension system.

Sources: [internal/architecture/architecture_test.go:168-170]()

### CGO Mode Validation

The `docs/record.md` document explicitly states the CGO requirements for different editions:
*   `standard` and `full` editions use `CGO_ENABLED=0`.
*   `record` edition requires `CGO_ENABLED=1`.

CI checks ensure that the `aiscan` dependency graph does not reach `libcstx` and compiles the full edition with both CGO settings. Official releases use `CGO_ENABLED=0` to avoid C toolchain dependencies, with `record` being the only exception [docs/record.md:84-87]().

Sources: [docs/record.md:60-87]()

## Development Extension Guide

Extending AIScan involves creating new pseudo-commands, extensions, and skills.

### Pseudo-Commands

Pseudo-commands are internal commands that behave like shell commands but are implemented directly in Go. They are registered with the `CommandRegistry` and can be executed by the `BashTool`.

To create a new pseudo-command:
1.  Define a Go function that implements the desired logic.
2.  Register this function with the `CommandRegistry` during application initialization. This typically happens in `pkg/exts` or related initialization logic.
3.  The `BashTool.Execute` function is responsible for resolving command tokens and intercepting pseudo-commands before they are passed to the underlying shell.

### Extensions

Extensions are the primary mechanism for adding functionality to AIScan. They follow a composition model where extensions contribute typed resources to a `Scope`.

*   **`core/extension.Scope`:** Manages the lifecycle and dependencies of extensions.
*   **`extension.Provide`:** Used by an extension to make a resource available to others.
*   **`extension.Define`:** Used by an extension to declare a resource it provides.
*   **`extension.Add`:** Used to add a bundle of resources.

Many core components are provided as extensions, such as `agent/subagent`, `agent/session`, `agent/provider`, `agent/prompt`, `agent/skills`, and various tools like `tools/ioa`, `tools/terminal`, `tools/files`, `tools/proxy`, `tools/arsenal`, `tools/playwright`, `tools/record`, `tools/loop`, `tools/okf`, `tools/curl`, `tools/gogo`, `tools/neutron`, `tools/proton`, `tools/spray`, `tools/zombie`, `tools/katana`, `tools/passive`, `tools/scan`, `tools/scan/engine`, and `tools/search` [internal/architecture/architecture_test.go:134-167]().

```mermaid
graph TD
    A[Extension A] -- "Provides Resource X" --> S[extension.Scope]
    B[Extension B] -- "Requires Resource X" --> S
    S -- "Resolves dependencies" --> C[Application]
    C -- "Uses composed functionality" --> D[Runtime]
```
Sources: [internal/architecture/architecture_test.go:134-167](), [core/extension/extension_test.go:1-100]()

### Skills

Skills are markdown-based documents (`SKILL.md`) embedded within the codebase that guide the AI agent's behavior. They define how to use tools, provide context, and specify verification standards.

*   **`skills/` directory:** Contains the markdown files for various skills.
*   **`SKILL.md` format:** Follows an OKF-style tool documentation format.
*   **`agent/skills/embed.go`:** Handles loading skills from directories and files, parsing their frontmatter, and creating `Skill` objects [agent/skills/embed.go:95-201]().
*   **`agent/skills.Store`:** Manages a collection of `Skill` objects, allowing for overrides and dynamic updates [agent/skills/embed.go:203-237]().
*   **`pkg/exts/skills.Library`:** An extension that loads skills from configured directories and paths, making them available to the agent [pkg/exts/skills/library.go:34-72]().

To add a new skill:
1.  Create a new `SKILL.md` file in a relevant `skills/` directory (e.g., `.cyber/skills/` or `.agent/skills/`).
2.  Document the tool or behavior according to the OKF-style, including a YAML frontmatter for metadata like `name`, `description`, `agent_max_turns`, etc. [agent/skills/embed.go:27-35]().
3.  The `pkg/exts/skills.Library` extension will load these skills during application startup.

Sources: [agent/skills/embed.go:1-582](), [pkg/exts/skills/library.go:1-74]()

## Proto/Schema Definitions and Code Generation

AIScan uses Protocol Buffers for defining its internal and external communication schemas, particularly for the AOP (Agent Operations Protocol) and RPC services.

*   **`proto/` directory:** Contains `.proto` files defining message structures and service interfaces.
*   **`cmd/gen`:** This Go program is responsible for generating Go code from the `.proto` definitions. It's invoked by `make proto-gen` [Makefile:182-182]().
*   **Generated Files:** The `cmd/gen` tool produces `.pb.go` files for message definitions and `.connect.go` files for ConnectRPC service bindings. These files are typically found in `aop/`, `pkg/types/`, and `pkg/rpc/`.

The code generation process ensures that changes to the schema are reflected in the Go codebase, maintaining type safety and consistency across the system.

```mermaid
graph TD
    A[proto/*.proto] --> B[cmd/gen]
    B --> C[aop/*.pb.go]
    B --> D[aop/*.connect.go]
    B --> E[pkg/types/*.pb.go]
    B --> F[pkg/rpc/*.pb.go]
    B --> G[pkg/rpc/*.connect.go]
```

Sources: [Makefile:182-182](), [internal/architecture/architecture_test.go:125-135]()

## Linting (`.golangci.yml`)

AIScan uses `golangci-lint` for static code analysis and linting. The configuration is defined in `.golangci.yml`. This tool aggregates multiple Go linters to enforce code quality, style, and identify potential issues.

The `ci.yml` workflow includes a step to run `golangci-lint` with specific arguments, including a timeout and build tags (`re2_cgo re2_static`). This ensures that all code changes adhere to the project's coding standards before being merged.

Key aspects covered by `golangci-lint` typically include:
*   **Error checking:** `errcheck` [golangci.yml:9-9]()
*   **Code style:** `misspell` [golangci.yml:13-13]()
*   **Performance:** `durationcheck` [golangci.yml:8-8]()
*   **Security:** `gosec` [golangci.yml:10-10]()
*   **Unused code:** `unused` [golangci.yml:16-16]()
*   **Static analysis:** `staticcheck` [golangci.yml:15-15]()

The configuration also includes exclusions for generated files, test files, and specific false positives [golangci.yml:58-81]().

Sources: [.golangci.yml:1-91]()

## `cmd/harness` Integration Test Infrastructure

The `cmd/harness` package provides a repository-level integration test harness for `aiscan`. These tests operate by building the `full` version of `cmd/aiscan` from source, launching it as a real application subprocess, and interacting with it via its public HTTP, Connect JSON, and stdio interfaces [cmd/harness/README.md:3-5]().

**Key Characteristics:**
*   **Real Application Process:** Tests launch actual `aiscan` child processes, ensuring that configurations, process restarts, and resource releases are validated against the real application [cmd/harness/README.md:3-5]().
*   **No Business Implementation Imports:** The harness does not import business implementation packages or inject fake stores, providers, or hosts. Lower-level constructors for extensions are in `internal/testutil/hosttest`, and app-level ones in `internal/testutil/apptest` [cmd/harness/README.md:7-11]().
*   **Isolated Environments:** Each scenario has independent configurations, databases, and data directories [cmd/harness/README.md:35-36]().
*   **LLM Integration:** Real LLM scenarios (`live_llm` tag) inject only explicitly configured `CYBER_API_KEY`, `CYBER_BASE_URL`, `CYBER_MODEL`, `CYBER_PROVIDER` environment variables, without reading personal default model settings [cmd/harness/README.md:37-38]().
*   **Artifacts:** Each run records client request paths, responses, status, and duration, along with application process logs, actual YAML, and databases. Sensitive information is redacted. Artifacts are saved in `.runlogs/harness/<run>/` by default [cmd/harness/README.md:47-49]().
*   **Reproducibility:** Setting `CYBER_HARNESS_SEED=<integer>` allows replaying operation sequences, and `CYBER_HARNESS_STEPS` controls the number of switches [cmd/harness/README.md:45-46]().

**Example Scenarios:**
The `cmd/harness` includes a variety of scenarios, including:
*   `TestUserConfigurationAcrossCrashAndRestart`: Validates configuration persistence and recovery [cmd/harness/README.md:31-31]().
*   `TestUserConcurrentProfileChanges`: Checks concurrent configuration updates from multiple clients [cmd/harness/README.md:32-32]().
*   `TestUserStartupRecoveryAndConfirmedExit`: Verifies application startup with erroneous configs and graceful exit [cmd/harness/README.md:33-33]().
*   `TestUserHubScanRequiresConnectedNode`: Ensures scan functionality requires a connected agent node [cmd/harness/README.md:34-34]().
*   `TestUserAgentOneShotFormatsSkillAndResume`: Tests agent one-shot execution with skill formatting and resume capabilities [cmd/harness/README.md:35-35]().
*   `TestUserIOAMemoryCommandRoundTrip`: Validates in-memory IOA command round trips [cmd/harness/README.md:36-36]().
*   `TestUserIOAExternalProcessesRoundTrip`: Tests IOA communication between independent application processes [cmd/harness/README.md:37-37]().
*   `TestLiveLLMRecoveryAcrossRestart` (with `live_llm` tag): Verifies LLM state recovery across restarts [cmd/harness/README.md:39-39]().
*   `TestLiveLLMMultiAgentIOAThreadAndIsolation` (with `live_llm` tag): Tests multi-agent collaboration and isolation via IOA [cmd/harness/README.md:42-42]().
*   `TestLiveLLMParentDelegatesIOASiblings` / `TestLiveLLMParentDelegatesIOASiblingsMemory` (with `live_llm` tag): Validates parent agent delegating tasks to sub-agents via IOA [cmd/harness/README.md:43-43]().

**Running Tests:**
*   `make harness`: Runs all non-LLM harness tests [Makefile:141-141]().
*   `make harness-llm`: Runs LLM-enabled harness tests [Makefile:144-144]().
*   Specific LLM scenarios can be run using `make harness-llm-ioa` or `make harness-llm-subagent` [Makefile:148-154]().

```mermaid
graph TD
    A[cmd/harness tests] --> B{Build aiscan-full}
    B --> C[Launch aiscan subprocess]
    C --> D[Interact via HTTP/Connect JSON/stdio]
    D --> E[Validate behavior: config, restart, resources]
    E --> F[Record artifacts: logs, configs, DBs]
    F --> G[Report test results]

    subgraph "LLM Scenarios (live_llm tag)"
        H[Inject CYBER_API_KEY, etc.]
        I[Interact with real LLM provider]
        J[Validate LLM state, multi-agent IOA]
    end
    C -- "Optional" --> H
```

Sources: [cmd/harness/README.md:1-197](), [Makefile:141-154](), [cmd/harness/cli_agent_test.go:1-100](), [cmd/harness/configuration_test.go:1-100](), [cmd/harness/llm_test.go:1-100](), [cmd/harness/process_windows_test.go:1-36](), [cmd/harness/scan_test.go:1-100]()

---

# Page: Core Libraries and Shared Utilities

# Core Libraries and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/host/README.md](pkg/host/README.md)
- [pkg/host/process_test.go](pkg/host/process_test.go)
- [tools/proton/command_test.go](tools/proton/command_test.go)
- [tools/proton/register.go](tools/proton/register.go)
- [tools/resources/resources.go](tools/resources/resources.go)
- [tools/resources/template.go](tools/resources/template.go)
- [tools/resources/templates_gen.go](tools/resources/templates_gen.go)
- [tools/toolargs/artifact_budget.go](tools/toolargs/artifact_budget.go)
- [tools/toolargs/artifact_budget_test.go](tools/toolargs/artifact_budget_test.go)

</details>



This page provides a high-level overview of the core libraries and shared utilities within the `cyber-harness` codebase. These components form the foundational building blocks for various functionalities across the platform, including resource management, output formatting, and common helper functions. Understanding these core elements is crucial for comprehending how different parts of `aiscan` interact and maintain consistency.

The core libraries are designed to be reusable and independent, minimizing dependencies on higher-level application logic. They encapsulate common patterns and data structures, ensuring a consistent approach to tasks such as embedding binary data, rendering output, and managing system-level locks.

## Embedded Resources and Template Data

The `core/resources` package is responsible for managing embedded binary data, templates, and fingerprinting data used by various scanning engines. This includes critical files like `neutron.bin`, `found_keys.bin`, `found_filter_dir.bin`, and `found_spray.bin`. It handles the generation of these embedded resources, their loading at runtime, and the registration of these resources with a central registry. This system allows `aiscan` to be distributed as a single binary containing all necessary scanner configurations and data.

The `templates_gen.go` script [tools/resources/templates_gen.go:1-303]() plays a crucial role in this process by compiling various YAML and JSON files into compressed binary data embedded directly into the `aiscan` executable. This script processes different types of data, such as `fingers` (for HTTP and socket fingerprinting), `neutron` (for exploit templates), `spray` (for brute-force rules and dictionaries), and `zombie` (for credential testing keywords and templates). The `loadEmbeddedConfig` function [tools/resources/template.go:56-101]() is then used to decompress and load these embedded resources.

For details, see [Embedded Resources and Template Data](#14.1).

Sources:
- [tools/resources/resources.go:1-352]()
- [tools/resources/templates_gen.go:1-303]()
- [tools/resources/template.go:1-103]()

## Output Formatting and SCO Types

The `core/output` package provides utilities for consistent output formatting across `aiscan`. This includes JSONL (JSON Lines) serialization for structured machine-readable output, terminal rendering for human-readable console output, and color formatting for enhanced readability. It also defines the `SCO` (Structured Cyber Objects) data model, which is a standardized way to represent scan results, vulnerabilities, and assets throughout the platform. This ensures that data generated by different scanning engines and tools can be uniformly processed and displayed.

The `toolargs` package also contributes to output formatting by providing mechanisms to bound artifact data, ensuring that oversized records are truncated gracefully to fit within predefined limits, preventing transport overloads [tools/toolargs/artifact_budget.go:18-25](). This is particularly important for tools like `katana` that can generate large amounts of data [tools/toolargs/artifact_budget.go:26-31](). The `boundArtifactData` function [tools/toolargs/artifact_budget.go:38-63]() handles the truncation and re-encoding of JSON artifacts.

For details, see [Output Formatting and SCO Types](#14.2).

Sources:
- [tools/toolargs/artifact_budget.go:1-355]()
- [tools/toolargs/artifact_budget_test.go:1-238]()

## Core/Tool Abstraction

The `core/tool` package defines the fundamental `Result` type which represents the output of any tool execution within `aiscan`. This `Result` is an alias for `aop.ToolResult`, ensuring a standardized structure for tool outputs that can be processed by the Agent Operations Protocol (AOP). This abstraction allows for consistent handling of tool responses, including text output, media attachments, and error states.

The `Result` type includes methods for extracting text, checking for images or media, and constructing common result types like plain text, error messages, and termination signals. This standardization is critical for the agent's ability to parse and react to tool outputs effectively. The `tools/proton` package, for example, uses this abstraction to define its command structure and run method [tools/proton/register.go:9-20]().

Sources:
- [tools/proton/register.go:1-21]()
- [tools/proton/command_test.go:1-537]()

## Process Management (`pkg/host`)

The `pkg/host` package is responsible for managing inter-process communication (IPC) and in-process calls, primarily using the `aop.NamespaceMux` for routing `aop.Envelope` messages. It supports both inline (in-process) and stdio (inter-process) communication, acting as a bridge for requests and responses without directly involving the Agent or specific tools [pkg/host/README.md:3-5]().

The `Host` object manages the communication context, request admission, dispatch, and ensures exclusive sending. It does not hold additional send objects or provide an intermediate transport layer [pkg/host/README.md:35-37](). The `Stdio` component handles protobuf JSONL encoding and decoding for standard I/O streams [pkg/host/README.md:36-36](). This design ensures that `pkg/host` maintains a single responsibility for communication while delegating business logic to registered handlers.

```mermaid
graph TD
    subgraph "Process Communication (pkg/host)"
        A[Host] --> B(Handle Request)
        A --> C(Serve Stdio Stream)
        B --> D{aop.NamespaceMux}
        C --> D
        D --> E(Registered Handlers)
        E --> F(Send Response)
    end

    subgraph "Stdio Communication Details"
        C1[Stdio] --> C2(Read JSONL from Stdin)
        C2 --> C3(Decode aop.Envelope)
        C3 --> C(Serve Stdio Stream)
        C(Serve Stdio Stream) --> C4(Encode aop.Envelope)
        C4 --> C5(Write JSONL to Stdout)
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C1 fill:#bbf,stroke:#333,stroke-width:2px
```
Sources:
- [pkg/host/README.md:1-77]()
- [pkg/host/process_test.go:1-71]()

## Core Libraries Overview

The following diagram illustrates the high-level relationships between the core libraries and their primary functions.

```mermaid
graph TD
    subgraph "Core Libraries and Shared Utilities"
        A[core/resources] --> A1(Embedded Binary Data)
        A --> A2(Template Generation)
        A --> A3(Fingerprint Data)
        A --> A4(Resource Loading)
        A --> A5(Cyberhub Integration)

        B[core/output] --> B1(JSONL Serialization)
        B --> B2(Terminal Rendering)
        B --> B3(Color Formatting)
        B --> B4(SCO Data Model)

        C[core/tool] --> C1(ToolResult Definition)
        C --> C2(Standardized Tool Output)

        D[tools/toolargs] --> D1(Artifact Data Truncation)
        D --> D2(JSON Budgeting)

        E[pkg/host] --> E1(Inline Process Calls)
        E --> E2(Stdio IPC)
        E --> E3(aop.NamespaceMux Integration)
    end

    A1 --> "neutron.bin"
    A1 --> "found_keys.bin"
    A1 --> "found_filter_dir.bin"
    A1 --> "found_spray.bin"
    A2 --> "templates_gen.go"
    A4 --> "loadEmbeddedConfig()"
    A5 --> "loadRemoteFingers()"
    A5 --> "loadRemoteTemplates()"

    B3 --> "Color.Wrap()"
    B3 --> "Color.Green()"
    B4 --> "aop.SCO"

    C1 --> "aop.ToolResult"
    C2 --> "TextResult()"
    C2 --> "ErrorResult()"
    C2 --> "TerminateResult()"

    D1 --> "boundArtifactData()"
    D2 --> "maxArtifactDataBytes"

    E1 --> "Host.Handle()"
    E2 --> "Host.Serve()"
    E3 --> "aop.NewNamespaceMux()"

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#ffc,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [tools/resources/resources.go:1-352]()
- [tools/resources/templates_gen.go:1-303]()
- [tools/resources/template.go:1-103]()
- [tools/toolargs/artifact_budget.go:1-355]()
- [pkg/host/README.md:1-77]()

## Resource Loading Flow

The `core/resources` package manages the loading and merging of scanner resources, including local embedded data and remote data from Cyberhub. The `Init` function [tools/resources/resources.go:49-150]() orchestrates this process.

```mermaid
graph TD
    subgraph "Resource Initialization (resources.Init)"
        Start(Start Init()) --> LoadLocalFingers(loadLocalFingers())
        LoadLocalFingers --> LoadLocalTemplates(loadLocalTemplates())
        LoadLocalTemplates --> CheckRemoteEnabled{Is Remote Enabled?}

        CheckRemoteEnabled -- Yes --> LoadRemoteFingers(loadRemoteFingers())
        LoadRemoteFingers --> CacheRemoteFingers(saveCachedFingers())
        CacheRemoteFingers --> LoadRemoteTemplates(loadRemoteTemplates())
        LoadRemoteTemplates --> CacheRemoteTemplates(saveCachedTemplates())

        CheckRemoteEnabled -- No --> MergeResources(Merge Local & Remote Resources)
        CacheRemoteTemplates --> MergeResources

        MergeResources --> SplitFingers(splitFingers())
        SplitFingers --> MarshalJSON(marshalJSON())
        MarshalJSON --> SetEngineConfigs(Set scanner.Config for gogo, spray, zombie, proton)
        SetEngineConfigs --> InitFingersEngine(fingers.NewEngineWithFingers())
        SetEngineConfigs --> InitNeutronEngine(neutron.NewEngine())
        InitNeutronEngine --> End(End Init())
    end

    style Start fill:#dff,stroke:#333,stroke-width:2px
    style End fill:#dff,stroke:#333,stroke-width:2px
```
Sources:
- [tools/resources/resources.go:49-150]()
- [tools/resources/resources.go:57-63]()
- [tools/resources/resources.go:72-117]()
- [tools/resources/resources.go:119-128]()
- [tools/resources/resources.go:129-148]()
- [tools/resources/resources.go:199-208]()
- [tools/resources/resources.go:211-220]()

---

# Page: Embedded Resources and Template Data

# 14.1. Embedded Resources and Template Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/proton/command_test.go](tools/proton/command_test.go)
- [tools/proton/register.go](tools/proton/register.go)
- [tools/resources/resources.go](tools/resources/resources.go)
- [tools/resources/template.go](tools/resources/template.go)
- [tools/resources/templates_gen.go](tools/resources/templates_gen.go)

</details>



This page details the `core/resources` package, which is responsible for managing embedded binary data files, generating templates, loading resources, and registering them within the `tools.go` resource registry. These embedded resources are crucial for the operation of various scanning engines like `neutron`, `fingers`, `spray`, and `zombie`, providing them with necessary configurations, rules, and templates.

## Overview of Embedded Resources

The `aiscan` binary includes various data files directly embedded within it. These files are compressed and encoded during the build process and then decompressed and decoded at runtime. This approach ensures that `aiscan` is a self-contained binary, simplifying distribution and deployment.

The primary mechanism for embedding these resources is Go's `//go:embed` directive, as seen in `tools/resources/template.go` [tools/resources/template.go:11-49](). The `tools/resources/templates_gen.go` script [tools/resources/templates_gen.go:1-303]() is responsible for preparing these files for embedding.

### Key Embedded Binary Data Files

The `tools/resources/data/` directory contains the compressed binary data files. Some of the most important ones include:

*   `neutron.bin`: Contains compiled `neutron` templates (Proof-of-Concepts). These templates define how `neutron` identifies and exploits vulnerabilities. [tools/resources/template.go:33]()
*   `found_keys.bin`: This file is not directly embedded in `template.go` but is generated by `templates_gen.go` [tools/resources/templates_gen.go:209]() and would contain patterns or configurations related to sensitive key detection.
*   `found_filter_dir.bin`: This file is not directly embedded in `template.go` but is generated by `templates_gen.go` [tools/resources/templates_gen.go:213]() and would contain filters for directories, used in sensitive information scanning.
*   `found_spray.bin`: This file is not directly embedded in `template.go` but is generated by `templates_gen.go` [tools/resources/templates_gen.go:211]() and would contain configurations or rules for the `spray` engine, possibly related to web probing or credential spraying.
*   `found_filter_ext.bin`: This file is not directly embedded in `template.go` but is generated by `templates_gen.go` [tools/resources/templates_gen.go:212]() and would contain filters for file extensions, also used in sensitive information scanning.
*   `http.bin` and `socket.bin`: Contain fingerprinting data for HTTP and socket services, respectively, used by the `fingers` engine. [tools/resources/template.go:12-15]()
*   `port.bin`: Contains port-related configurations. [tools/resources/template.go:24]()
*   `extract.bin`: Contains data for information extraction. [tools/resources/template.go:27]()
*   `workflow.bin`: Contains workflow definitions. [tools/resources/template.go:30]()
*   `spray_rule.bin`, `spray_dict.bin`, `spray_common.bin`: Specific rules, dictionaries, and common configurations for the `spray` engine. [tools/resources/template.go:36-42]()
*   `zombie_common.bin`, `zombie_default.bin`, `zombie_rule.bin`, `zombie_template.bin`: Common keywords, default configurations, rules, and templates for the `zombie` engine. [tools/resources/template.go:45-50]()

Sources:
* `tools/resources/template.go`
* `tools/resources/templates_gen.go`

## Template Generation Process

The `tools/resources/templates_gen.go` script [tools/resources/templates_gen.go:1-303]() is a critical component of the build system. It automates the process of collecting various configuration files, rules, and templates from the `templates` directory, processing them, and embedding them into the `aiscan` binary.

### Data Flow for Template Generation

The generation process involves the following steps:

1.  **Invocation**: The `templates_gen.go` script is invoked via a `//go:generate` directive in `tools/resources/resources.go` [tools/resources/resources.go:3]().
2.  **Argument Parsing**: It parses command-line arguments for the template repository path (`-t`) and the output filename (`-o`). It also takes a `need` argument to specify which templates to generate, defaulting to "cyber" which includes a comprehensive list of resources [tools/resources/templates_gen.go:239-251]().
3.  **File Walking and Loading**:
    *   `walkFiles(dir string)` [tools/resources/templates_gen.go:39-57]() recursively walks a specified directory within the `templatePath` to find all relevant files.
    *   `loadYAMLFile(filename string)` [tools/resources/templates_gen.go:31-36]() reads a single YAML file.
    *   `loadRawFiles(dir string)` [tools/resources/templates_gen.go:59-73]() reads multiple raw files (e.g., `.rule` files) from a directory, marshals them into a YAML map, and compresses the result.
    *   `recuLoadPoc(dir string)` [tools/resources/templates_gen.go:75-95]() loads Proof-of-Concept (POC) files (e.g., `neutron` templates), unmarshals them, and then marshals the collection into a single YAML byte slice.
    *   `loadZombieTemplates(dir string)` [tools/resources/templates_gen.go:97-130]() specifically loads `neutron` POCs that have a non-empty `info.zombie` field, indicating they are relevant for the `zombie` engine.
    *   `recuLoadFinger(dir string)` [tools/resources/templates_gen.go:132-174]() loads fingerprinting data, processes it to add protocol and tag information, and marshals it into JSON.
4.  **Compression and Encoding**: All loaded data is first compressed using `deflateCompress` [tools/resources/templates_gen.go:23-25]() (which uses `github.com/chainreactors/utils/encode`) and then, for `template.go`, base64 encoded using `encode` [tools/resources/templates_gen.go:27-29]().
5.  **`parser(key string)` Function**: This function [tools/resources/templates_gen.go:176-219]() acts as a dispatcher, calling the appropriate loading function based on the `key` (e.g., "http", "neutron", "spray_rule").
6.  **`generateEmbed(needs []string)` Function**: This function [tools/resources/templates_gen.go:256-303]() orchestrates the generation. For each needed resource, it calls `parser` to get the compressed data, writes this data to a `.bin` file in the `data` subdirectory (e.g., `data/neutron.bin`), and then generates the `template.go` file.
7.  **`template.go` Generation**: The `template.go` file [tools/resources/template.go:1-103]() is generated with `//go:embed` directives for each `.bin` file, making the compressed data available as byte slices (e.g., `neutronData`, `httpData`). It also includes the `loadEmbeddedConfig` function [tools/resources/template.go:56-102]() which decompresses the data based on the requested type.

```mermaid
graph TD
    A[templates_gen.go] --> B{Parse CLI Args: -t, -o, -need};
    B --> C{Determine Resources to Embed};
    C --> D{For Each Resource Key};
    D --> E{Call parser(key)};
    E --> F{Load & Process Files};
    F -- e.g., walkFiles, loadYAMLFile, recuLoadPoc, loadZombieTemplates, recuLoadFinger --> G{Compress Data (deflateCompress)};
    G --> H{Write .bin file to tools/resources/data/};
    H --> I{Generate template.go with //go:embed directives};
    I --> J[aiscan Build Process];
    J --> K[Runtime: tools/resources.Init];
    K --> L{Call loadEmbeddedConfig(type)};
    L --> M{Decompress Embedded Data};
    M --> N[Provide Data to SDK Engines];

    subgraph "Template Generation (Build Time)"
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end

    subgraph "Resource Loading (Run Time)"
        K
        L
        M
        N
    end
```
Diagram: Template Generation and Resource Loading Data Flow
Sources:
* `tools/resources/resources.go`
* `tools/resources/templates_gen.go`
* `tools/resources/template.go`

## Resource Loading and Initialization

The `tools/resources.Init` function [tools/resources/resources.go:51-145]() is the central entry point for loading and preparing all scanner resources within `aiscan`. It handles both locally embedded resources and potentially remote resources from a Cyberhub.

### `tools/resources.Set` Structure

The `Set` struct [tools/resources/resources.go:35-48]() holds the initialized scanner engines and their configurations:

*   `Mode`: Specifies how remote resources are handled ("merge" or "override").
*   `RemoteEnabled`: Boolean indicating if Cyberhub integration is active.
*   `RemoteFingers`, `RemoteNeutron`: Counts of remote fingerprints and Neutron templates loaded.
*   `RemoteFingersErr`, `RemoteNeutronErr`: Errors encountered during remote resource loading.
*   `FingersConfig`, `NeutronConfig`: Configuration objects for the `fingers` and `neutron` SDKs.
*   `Fingers`, `Neutron`: Initialized `fingers.Engine` and `neutron.Engine` instances.
*   `configs`: A map storing raw byte data for various engine configurations, indexed by engine name and configuration type (e.g., `gogo["http"]`).

### `Init` Function Workflow

1.  **Mode Normalization**: The `Mode` (e.g., "merge", "override") is normalized [tools/resources/resources.go:52-55]().
2.  **Local Resource Loading**:
    *   `loadLocalFingers()` [tools/resources/resources.go:195-204]() loads HTTP and socket fingerprints from embedded data.
    *   `loadLocalTemplates()` [tools/resources/resources.go:207-217]() loads `neutron` templates from embedded data.
3.  **Cyberhub Integration (Optional)**: If `CyberhubURL` and `APIKey` are provided in `Options` [tools/resources/resources.go:69]():
    *   It attempts to load cached remote fingerprints and templates [tools/resources/resources.go:73-75, 94-96]().
    *   If not cached, it fetches remote fingerprints via `loadRemoteFingers()` [tools/resources/resources.go:81-83]() and remote templates via `loadRemoteTemplates()` [tools/resources/resources.go:101-103]() from the Cyberhub.
    *   Remote resources are either merged with local ones (`ModeMerge`) or override them (`ModeOverride`) [tools/resources/resources.go:77-80, 87-90, 99-100, 107-110]().
    *   Fetched remote resources are cached locally [tools/resources/resources.go:86, 106]().
4.  **Configuration Preparation**:
    *   The `finalFullFingers` (merged/overridden fingerprints) are split into HTTP and socket-specific data and marshaled to JSON [tools/resources/resources.go:114-117]().
    *   These fingerprint data are then assigned to the `configs` map for `gogo`, `spray`, and `zombie` engines [tools/resources/resources.go:118-121]().
    *   `finalTemplates` are marshaled and assigned to `gogo["neutron"]` [tools/resources/resources.go:122]().
    *   The `defaultConfigs()` function [tools/resources/resources.go:160-169]() initializes the `configs` map with various embedded data for `gogo`, `spray`, `zombie`, and `proton` engines using `loadEngineConfigs()` [tools/resources/resources.go:172-179]() and `mergeConfigs()` [tools/resources/resources.go:182-193]().
5.  **SDK Engine Initialization**:
    *   `fingers.NewConfig()` and `neutron.NewConfig()` are created [tools/resources/resources.go:124-125]().
    *   The `NeutronConfig` is updated with the provided `Proxy` option, ensuring that embedded and remote templates respect the Runner Hub's egress proxy [tools/resources/resources.go:129-134]().
    *   `fingers.NewEngineWithFingers()` and `neutron.NewEngine()` are called to initialize the `Fingers` and `Neutron` SDK engines, respectively [tools/resources/resources.go:136-143]().

```mermaid
graph TD
    A[tools/resources.Init(ctx, opts)] --> B{Normalize Mode};
    B --> C[Load Local Fingers (http.bin, socket.bin)];
    B --> D[Load Local Neutron Templates (neutron.bin)];

    subgraph "Cyberhub Integration (if enabled)"
        E{Check for Cyberhub URL/API Key};
        E -- Yes --> F[Load Cached Remote Fingers];
        E -- No/Cache Miss --> G[Fetch Remote Fingers from Cyberhub];
        G --> H[Save Remote Fingers to Cache];
        F & H --> I{Merge/Override Local Fingers with Remote};

        E -- Yes --> J[Load Cached Remote Templates];
        E -- No/Cache Miss --> K[Fetch Remote Templates from Cyberhub];
        K --> L[Save Remote Templates to Cache];
        J & L --> M{Merge/Override Local Templates with Remote};
    end

    C & I --> N[Prepare Final Fingers Data];
    D & M --> O[Prepare Final Templates Data];

    N & O --> P[Populate Set.configs map];
    P --> Q[Initialize FingersConfig];
    P --> R[Initialize NeutronConfig];
    R --> S[Apply Proxy to NeutronConfig];

    Q --> T[Create fingers.Engine];
    S --> U[Create neutron.Engine];

    T & U --> V[Return Initialized Set];
```
Diagram: `tools/resources.Init` Workflow
Sources:
* `tools/resources/resources.go`
* `tools/proton/command_test.go`

### `loadEmbeddedConfig` Function

The `loadEmbeddedConfig(typ string)` function [tools/resources/template.go:56-102]() is the runtime interface to access the embedded binary data. It takes a string `typ` (e.g., "neutron", "http", "found_keys") and returns the decompressed byte slice corresponding to that resource. This function directly accesses the `//go:embed`'d byte slices (e.g., `neutronData`, `httpData`) and then decompresses them using `encode.MustDeflateDeCompress`.

Sources:
* `tools/resources/template.go`

## `tools.go` Resource Registry

The `tools/resources/tools.go` file [tools/resources/tools.go:1-6]() serves a specific purpose within the Go module system. It uses the `//go:build tools` build tag, which means this file is only included when building tools, not the main `aiscan` application.

Its primary role is to ensure that generator-only dependencies, such as `sigs.k8s.io/yaml` [tools/resources/tools.go:6](), are visible to `go mod tidy` on all platforms. This prevents `go mod tidy` from removing these dependencies, which are essential for the `templates_gen.go` script but not directly imported by the main application code.

Sources:
* `tools/resources/tools.go`

---

# Page: Output Formatting and SCO Types

# Output Formatting and SCO Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/types/agent.pb.go](core/types/agent.pb.go)
- [core/types/chat.pb.go](core/types/chat.pb.go)
- [pkg/web/service/commands.go](pkg/web/service/commands.go)
- [proto/types/agent.proto](proto/types/agent.proto)
- [proto/types/chat.proto](proto/types/chat.proto)
- [tools/toolargs/artifact_budget.go](tools/toolargs/artifact_budget.go)
- [tools/toolargs/artifact_budget_test.go](tools/toolargs/artifact_budget_test.go)
- [web/frontend/src/gen/types/agent_pb.ts](web/frontend/src/gen/types/agent_pb.ts)
- [web/frontend/src/gen/types/chat_pb.ts](web/frontend/src/gen/types/chat_pb.ts)

</details>



This page details the output formatting mechanisms within the `aiscan` platform, focusing on JSONL serialization, terminal rendering, and color formatting. It also covers the Structured Cyber Objects (SCO) data model, which provides a normalized representation for vulnerabilities and assets across the system.

## JSONL Serialization

The `aiscan` platform uses JSONL (JSON Lines) format for persisting and streaming AOP (Agent Operations Protocol) events. This format ensures that each line in a file is a valid JSON object, making it easy to process with standard line-oriented tools.

### `JSONLRecorder`

The `JSONLRecorder` struct [core/output/jsonl.go:66-75]() is responsible for subscribing to the AOP event bus and writing events to a specified JSONL file. It ensures that events are written as complete lines and handles concurrency.

**Key Features:**
*   **Event Subscription:** The recorder subscribes to the `eventbus.Bus[*aop.Event]` [core/output/jsonl.go:86-87]() and processes events as they are emitted.
*   **Idempotency:** It tracks `seen` event IDs within a session to prevent duplicate writes, ensuring that each unique event is recorded only once [core/output/jsonl.go:71-72](). The key for tracking seen events combines `SessionId` and `Id` [core/output/jsonl.go:160]().
*   **File Management:** The `Switch` method [core/output/jsonl.go:130-154]() allows changing the output file dynamically. When switching, it loads previously seen event IDs from the new file to maintain idempotency across file changes.
*   **Error Handling:** It captures and stores any errors encountered during writing, which can be retrieved via `Close` [core/output/jsonl.go:213-235]().

**Core Functions:**
*   `NewJSONLRecorder(bus *eventbus.Bus[*aop.Event], path string) (*JSONLRecorder, error)`: Creates a new recorder that writes all events to the specified path [core/output/jsonl.go:77]().
*   `NewJSONLRecorderWithFilter(bus *eventbus.Bus[*aop.Event], path string, filter func(*aop.Event) bool) (*JSONLRecorder, error)`: Creates a new recorder with a custom filter function to selectively record events [core/output/jsonl.go:81-102]().
*   `Write(event *aop.Event) error`: Marshals an AOP event to JSONL and writes it to the file, ensuring no duplicates for the same `(SessionId, EventId)` pair [core/output/jsonl.go:178-211]().
*   `Close() error`: Closes the underlying file and unsubscribes from the event bus [core/output/jsonl.go:213-235]().

### Reading JSONL Files

The `ScanJSONL` function [core/output/jsonl.go:18-54]() provides a way to iterate over events in a JSONL file, decoding each line into an `aop.Event` protobuf message. It validates that each line is a valid JSON object representing an AOP event with an ID, session ID, and payload.

The `ReadJSONL` function [core/output/jsonl.go:56-63]() is a convenience wrapper around `ScanJSONL` that reads all events into a slice.

**JSONL Event Flow**
```mermaid
graph TD
    A[AOP Event Bus] --> B{JSONLRecorder.Write()};
    B -- Filtered Events --> C{Check if Event ID Seen};
    C -- New Event --> D[Marshal to JSONL];
    D -- Append Line --> E[JSONL File];
    E -- On Recorder Switch/Restart --> F[loadJSONLIDs()];
    F -- Existing IDs --> C;
    G[ScanJSONL()] --> E;
    G -- Decoded Events --> H[Application Logic];
```
**Diagram: JSONL Event Flow**
Sources:
- [core/output/jsonl.go:18-63]()
- [core/output/jsonl.go:66-75]()
- [core/output/jsonl.go:77]()
- [core/output/jsonl.go:81-102]()
- [core/output/jsonl.go:130-154]()
- [core/output/jsonl.go:160]()
- [core/output/jsonl.go:178-211]()
- [core/output/jsonl.go:213-235]()

## Terminal Rendering and Color Formatting

The `core/output/color.go` package provides utilities for applying ANSI color codes to terminal output, enhancing readability and highlighting important information.

### `Color` Struct

The `Color` struct [core/output/color.go:18-20]() encapsulates the state of whether color output is enabled. This allows for conditional colorization based on terminal capabilities or user preferences.

**Key Functions:**
*   `NewColor(enabled bool) Color`: Constructor to create a `Color` instance [core/output/color.go:22-24]().
*   `Wrap(s, code string) string`: Wraps a string `s` with a given ANSI color `code` and `ANSIReset` if color is enabled [core/output/color.go:33-38]().
*   `Green(s string)`, `Red(s string)`, `Yellow(s string)`, `Cyan(s string)`: Convenience methods for common colors [core/output/color.go:40-81]().
*   `Bold(s string)`, `Dim(s string)`: Methods for bold and dim text styles [core/output/color.go:83-94]().
*   `ForPriority(p string) func(string) string`: Returns a color function based on a given priority string (e.g., "critical", "high", "medium", "low", "info") [core/output/color.go:103-118](). This is particularly useful for rendering security findings with appropriate severity colors.

**ANSI Color Codes:**
The package defines constants for various ANSI escape codes [core/output/color.go:8-15]():
*   `ANSIReset`: Resets all text attributes.
*   `ANSIBold`: Sets bold text.
*   `ANSIDim`: Sets dim text.
*   `ANSIRed`, `ANSIGreen`, `ANSIYellow`, `ANSICyan`: Standard foreground colors.

```mermaid
graph TD
    A[Application Output] --> B{Color.Enabled Check};
    B -- True --> C[Apply ANSI Codes];
    B -- False --> D[Return Raw String];
    C --> E[Terminal Display];
    D --> E;

    subgraph Color Functions
        F[Color.Green()] --> C;
        G[Color.Red()] --> C;
        H[Color.ForPriority()] --> C;
    end
```
**Diagram: Color Formatting Logic**
Sources:
- [core/output/color.go:8-15]()
- [core/output/color.go:18-20]()
- [core/output/color.go:22-24]()
- [core/output/color.go:33-38]()
- [core/output/color.go:40-81]()
- [core/output/color.go:83-94]()
- [core/output/color.go:103-118]()

## Structured Cyber Objects (SCO) Data Model

The SCO data model is a critical component for normalizing vulnerability and asset representation across the `aiscan` platform. It provides a structured way to store and retrieve scan results, enabling consistent analysis and reporting. The model is defined in the `@cyber/cstx-easm` package (a protobuf definition, not shown in the provided Go files, but referenced in frontend code).

### Core SCO Types

The frontend code in `web/frontend/src/lib/scan-result.ts` and `web/frontend/src/components/AssetResultView.tsx` provides insight into the SCO structure:

*   `SCOResultModel`: The top-level model for scan results, containing hosts, metrics, and other aggregated data [web/frontend/src/lib/scan-result.ts:1]().
*   `SCOHostGroup`: Represents a group of assets associated with an IP address, including its ports and related vulnerabilities [web/frontend/src/lib/scan-result.ts:3]().
*   `SCOPortNode`: Represents a specific port on a host, including associated URLs and vulnerabilities [web/frontend/src/lib/scan-result.ts:3]().
*   `SCOMetrics`: Provides summary statistics for a scan, such as the number of IPs, ports, applications, URLs, frameworks, and vulnerabilities [web/frontend/src/lib/scan-result.ts:3]().
*   `Vuln`: Represents a detected vulnerability, including details like ID, name, severity, target, and associated request/response data [web/frontend/src/components/AssetResultView.tsx:12]().

### Data Flow and Usage

Scan results are persisted as SCO nodes in the SQLite database [pkg/web/service/store_sqlite.go:88-89]() and then retrieved to build the `SCOResultModel` for display in the web UI.

**Frontend Integration:**
*   `AssetResultView`: This React component [web/frontend/src/components/AssetResultView.tsx:34]() renders the `SCOResultModel`, displaying hosts, ports, URLs, and vulnerabilities in a structured, navigable format.
*   `ScanSummaryCard`: This component [web/frontend/src/components/chat/ScanSummaryCard.tsx:17]() uses `buildSCOModel` from `@cyber/cstx-easm` to construct the `SCOResultModel` from raw `SCONode` data [web/frontend/src/components/chat/ScanSummaryCard.tsx:20](). It then uses `buildFindingsFromSCO` [web/frontend/src/lib/scan-result.ts:52-80]() to extract `FindingItem`s from the SCO model.
*   `FindingsPanel`: Displays a filtered and grouped list of `FindingItem`s derived from the SCO model [web/frontend/src/components/FindingsPanel.tsx:12]().

**Finding Prioritization:**
The `PRIORITY_ORDER` constant [web/frontend/src/lib/scan-result.ts:20]() defines the order of vulnerability priorities (`critical`, `high`, `medium`, `low`, `info`), which is used for sorting and filtering findings in the UI. The `normalizePriority` function [web/frontend/src/lib/scan-result.ts:82-86]() ensures consistent priority values.

```mermaid
graph TD
    A[Scanner Engines] --> B(Raw Scan Data);
    B --> C{SCO Data Model Conversion};
    C --> D[SCO Nodes (Protobuf)];
    D -- Persisted --> E[SQLiteStore.scoNodeModel];
    E -- Retrieved --> F[Web Service API];
    F -- buildSCOModel() --> G[SCOResultModel];
    G -- buildFindingsFromSCO() --> H[FindingItem[]];
    G --> I[AssetResultView (UI)];
    H --> J[FindingsPanel (UI)];
```
**Diagram: SCO Data Flow**
Sources:
- [pkg/web/service/store_sqlite.go:88-89]()
- [web/frontend/src/lib/scan-result.ts:1]()
- [web/frontend/src/lib/scan-result.ts:3]()
- [web/frontend/src/lib/scan-result.ts:20]()
- [web/frontend/src/lib/scan-result.ts:52-80]()
- [web/frontend/src/lib/scan-result.ts:82-86]()
- [web/frontend/src/components/AssetResultView.tsx:12]()
- [web/frontend/src/components/AssetResultView.tsx:34]()
- [web/frontend/src/components/chat/ScanSummaryCard.tsx:17]()
- [web/frontend/src/components/chat/ScanSummaryCard.tsx:20]()
- [web/frontend/src/components/FindingsPanel.tsx:12]()

## Artifact Budgeting and Truncation

The `tools/toolargs` package implements a mechanism to bound the size of artifacts (structured JSON data) emitted by tools, ensuring they fit within transport limits and do not overload the system. This is particularly important for tools like `katana` that can generate very large records, such as full HTTP response bodies and raw transcripts.

### `boundArtifactData` Function

The `boundArtifactData` function [tools/toolargs/artifact_budget.go:38-63]() is the primary entry point for this budgeting. It takes raw JSON data as input and returns a bounded version if the original data exceeds `maxArtifactDataBytes` [tools/toolargs/artifact_budget.go:26]().

**Budgeting Constants:**
*   `maxArtifactDataBytes`: The maximum total size for an artifact record (e.g., 4 MiB) [tools/toolargs/artifact_budget.go:26]().
*   `maxArtifactStringBytes`: The maximum size for individual string values within an artifact (e.g., 64 KiB) [tools/toolargs/artifact_budget.go:27]().
*   `maxArtifactProjectedValueBytes`: Budget for "projection fields" (fields that are important for control plane logic) [tools/toolargs/artifact_budget.go:28]().
*   `maxArtifactOtherValueBytes`: Budget for other values [tools/toolargs/artifact_budget.go:29]().
*   `maxArtifactJSONDepth`: Maximum JSON nesting depth to prevent stack overflows [tools/toolargs/artifact_budget.go:30]().
*   `artifactBudgetMetadataField`: A special field (`_cyber_artifact`) added to truncated records to indicate truncation and original size [tools/toolargs/artifact_budget.go:31]().

**Truncation Logic:**
1.  **Initial Check:** If the `data` is within `maxArtifactDataBytes`, it's returned untouched [tools/toolargs/artifact_budget.go:39]().
2.  **Decoding:** Oversized data is decoded into a generic `any` type using `json.NewDecoder(bytes.NewReader(data)).UseNumber()` [tools/toolargs/artifact_budget.go:43-44](), preserving number fidelity.
3.  **Metadata Injection:** The `markArtifactTruncated` function [tools/toolargs/artifact_budget.go:65-83]() adds a `_cyber_artifact` field to the record, indicating that it has been truncated and providing the `original_bytes` and `limit_bytes`.
4.  **Recursive Marshalling:** `marshalBoundedArtifactValue` [tools/toolargs/artifact_budget.go:101-143]() recursively marshals the value, applying limits at each level:
    *   **Strings:** `marshalBoundedArtifactString` [tools/toolargs/artifact_budget.go:145-183]() truncates strings that exceed `maxArtifactStringBytes`, adding a `...[cyber: truncated, N bytes total]` marker. It ensures the marker itself fits within the budget and handles UTF-8 safety.
    *   **Arrays:** `marshalBoundedArtifactArray` [tools/toolargs/artifact_budget.go:185-214]() iterates through array items, applying `maxArtifactOtherValueBytes` to each item, stopping if the overall array budget is exceeded.
    *   **Maps:** `marshalBoundedArtifactMap` [tools/toolargs/artifact_budget.go:216-223]() (partially shown) sorts keys to prioritize "projection fields" (e.g., `endpoint`, `method`, `status_code`) before other data, ensuring critical metadata is preserved even if bulk data is truncated.
5.  **Fallback:** If any error occurs during decoding or bounding, `artifactBudgetFallback` [tools/toolargs/artifact_budget.go:85-95]() returns a minimal JSON object indicating that the payload was omitted.

This budgeting ensures that even if a tool produces an extremely large output, the system can still process a bounded, structured representation, preventing transport layer issues and preserving essential metadata.

```mermaid
graph TD
    A[Raw JSON Artifact Data] --> B{len(data) <= maxArtifactDataBytes?};
    B -- Yes --> C[Return Data Untouched];
    B -- No --> D[json.NewDecoder().UseNumber()];
    D --> E[Decode into generic 'any'];
    E -- Error --> F[artifactBudgetFallback()];
    E --> G[markArtifactTruncated() - Add _cyber_artifact metadata];
    G --> H[marshalBoundedArtifactValue(value, maxArtifactDataBytes, 0)];

    subgraph marshalBoundedArtifactValue
        H -- Type: String --> I[marshalBoundedArtifactString(value, maxArtifactStringBytes)];
        H -- Type: Array --> J[marshalBoundedArtifactArray(items, limit, depth)];
        H -- Type: Map --> K[marshalBoundedArtifactMap(fields, limit, depth)];
        H -- Other Types --> L[json.Marshal(typed)];
    end

    I -- Truncated --> I1[Add "...[cyber: truncated]" marker];
    J -- Budget Exceeded --> J1[Stop adding items];
    K -- Budget Exceeded --> K1[Prioritize projection fields, then truncate others];

    H --> M[Bounded JSON Artifact Data];
```
**Diagram: Artifact Budgeting and Truncation Flow**
Sources:
- [tools/toolargs/artifact_budget.go:26]()
- [tools/toolargs/artifact_budget.go:27]()
- [tools/toolargs/artifact_budget.go:28]()
- [tools/toolargs/artifact_budget.go:29]()
- [tools/toolargs/artifact_budget.go:30]()
- [tools/toolargs/artifact_budget.go:31]()
- [tools/toolargs/artifact_budget.go:38-63]()
- [tools/toolargs/artifact_budget.go:43-44]()
- [tools/toolargs/artifact_budget.go:65-83]()
- [tools/toolargs/artifact_budget.go:85-95]()
- [tools/toolargs/artifact_budget.go:101-143]()
- [tools/toolargs/artifact_budget.go:145-183]()
- [tools/toolargs/artifact_budget.go:185-214]()
- [tools/toolargs/artifact_budget.go:216-223]()

## CSTX WASM ABI for Browser-Side Asset Normalization

The `cyber-harness` platform leverages WebAssembly (WASM) for browser-side asset normalization, specifically through the CSTX (Cyber Structured Taxonomy) WASM ABI. This allows for efficient and consistent processing of structured cyber objects directly within the browser environment, reducing server load and improving responsiveness.

The `web/frontend/src/gen/types/agent_pb.ts` and `web/frontend/src/gen/types/chat_pb.ts` files, generated from protobuf definitions, illustrate the data structures exchanged between the backend and frontend, which are then processed by the WASM module.

For example, `AgentView` [web/frontend/src/gen/types/agent_pb.ts:24-54]() and `SessionRecord` [web/frontend/src/gen/types/chat_pb.ts:70-100]() are protobuf messages that encapsulate agent status, session details, and command specifications. These structured messages are transmitted and then normalized by the CSTX WASM module to ensure a unified representation of cyber assets and vulnerabilities within the frontend.

The `cyber.agent.AgentListEntry` message [proto/types/agent.proto:80-86]() and its corresponding Go type `types.AgentListEntry` [core/types/agent.pb.go:80-86]() are used to represent agents in a list, including their name, node ID, busy status, LLM provider, and model. This information is part of the structured data that the WASM module might process for display or further analysis.

Similarly, `cyber.chat.SessionRecord` [proto/types/chat.proto:23-31]() and `types.SessionRecord` [core/types/chat.pb.go:122-132]() define the structure for chat sessions, including the AOP session, agent name, timestamps, and extensions. The `extensions` field, a map of strings to `google.protobuf.Struct`, allows for flexible inclusion of additional structured data that can be normalized by the WASM module.

The WASM ABI ensures that complex data structures, such as those representing scan results or agent states, are consistently interpreted and rendered across different parts of the application, regardless of their origin. This approach is crucial for maintaining data integrity and enabling advanced filtering, aggregation, and visualization capabilities directly in the browser.

```mermaid
graph TD
    A[Backend Go Services] --> B{Protobuf Serialization};
    B --> C[AOP Events / RPC Messages];
    C -- Transmitted over WebSocket/ConnectRPC --> D[Frontend (TypeScript)];
    D -- Deserialized Protobuf --> E[CSTX WASM Module];
    E -- Normalization Logic --> F[Normalized SCO Data];
    F --> G[Frontend UI Components (e.g., AssetResultView, FindingsPanel)];
```
**Diagram: CSTX WASM ABI Data Flow**
Sources:
- [core/types/agent.pb.go:80-86]()
- [core/types/chat.pb.go:122-132]()
- [proto/types/agent.proto:80-86]()
- [proto/types/chat.proto:23-31]()
- [web/frontend/src/gen/types/agent_pb.ts:24-54]()
- [web/frontend/src/gen/types/chat_pb.ts:70-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [agent/session/resource_test.go](agent/session/resource_test.go)
- [audit/go.mod](audit/go.mod)
- [audit/go.sum](audit/go.sum)
- [cmd/agent/main_test.go](cmd/agent/main_test.go)
- [core/eventbus/README.md](core/eventbus/README.md)
- [docs/agent.md](docs/agent.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/development.md](docs/development.md)
- [docs/reference.md](docs/reference.md)
- [docs/scan.md](docs/scan.md)
- [examples/session/main.go](examples/session/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/exts/README.md](pkg/exts/README.md)
- [pkg/harness/harness.go](pkg/harness/harness.go)
- [pkg/harness/harness_test.go](pkg/harness/harness_test.go)
- [web/static/.gitkeep](web/static/.gitkeep)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the `chainreactors/cyber-harness` project. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used throughout the project, including code pointers for each definition.

## Core Concepts

### AOP (Agent Operations Protocol)
The Agent Operations Protocol is the foundational communication layer for `aiscan`. It defines the wire format for messages exchanged between agents, tools, and the central hub. AOP messages are typically protobuf-encoded `Envelope`s and are routed via `NamespaceMux`.
Sources: [docs/architecture.md:48-51]()

### IOA (Internet of Agents)
IOA is the multi-agent collaboration framework within `aiscan`. It enables distributed agents to coordinate tasks through shared message spaces. IOA workers can join a space, poll for tasks, execute them, and report results.
Sources: [README.md:21](), [README_CN.md:21](), [docs/reference.md:100-104]()

### SCO (Structured Cyber Objects)
SCO refers to Structured Cyber Objects, a data model used across the platform for normalized representation of vulnerability and asset information. This ensures consistency in how security findings are reported and processed.
Sources: [docs/architecture.md:50]() (implied by "CSTX WASM generates canonical asset views"), [docs/reference.md:10-28]() (implied by scanner output)

### CSTX
CSTX refers to the WASM ABI (WebAssembly Application Binary Interface) used for browser-side asset normalization. It's part of the mechanism for generating canonical asset views from raw scan artifacts in the web UI.
Sources: [docs/architecture.md:50]()

### Neutron
Neutron is a scanner engine within `aiscan` focused on template-based Proof-of-Concept (POC) execution. It allows for the automated testing of known vulnerabilities using predefined templates.
Sources: [go.mod:24](), [docs/reference.md:22]()

### Fingers
Fingers is a library used for fingerprinting, likely for identifying technologies and services running on target systems. It's integrated into `aiscan` for reconnaissance purposes.
Sources: [go.mod:19]()

### Spray
Spray is a web probing and HTTP fingerprinting scanner engine. It's used to discover web services, identify their technologies, and find common files.
Sources: [go.mod:32](), [docs/reference.md:20]()

### Zombie
Zombie is a scanner engine designed for weak credential testing. It attempts to authenticate against various services using common or default credentials.
Sources: [go.mod:39](), [docs/reference.md:21]()

### Gogo
Gogo is a port scanning and service discovery engine. It identifies open ports on target hosts and attempts to determine the services running on them, often including banner grabbing.
Sources: [go.mod:20](), [docs/reference.md:19]()

### Proton
Proton is a sensitive information scanning engine. It's used to detect API keys, tokens, credentials, and other secrets within files or piped data.
Sources: [go.mod:25](), [docs/reference.md:23]()

### Katana
Katana is a web crawling tool, used for deep web crawling and parameter discovery. It's typically included in the `aiscan-full` build.
Sources: [go.mod:52](), [docs/reference.md:24]()

### Cyberhub
Cyberhub is a resource service for querying loaded fingerprints and POC templates. It acts as a central repository for security-related knowledge.
Sources: [docs/reference.md:27](), [docs/reference.md:92-96]()

### MITM Hub / ProxyHub
The `ProxyHub` (also referred to as MITM Hub) is the core component for traffic interception and management. It acts as a Man-in-The-Middle proxy, capturing HTTP/HTTPS traffic generated by tools and agents.
Sources: [docs/reference.md:97-98]()

#### ProxyHub Architecture
The `ProxyHub` manages the lifecycle of the proxy, including starting and shutting down the proxy server. It uses a `captureAddon` to passively intercept traffic. The `ProxyHub` also integrates with a `FlowStore` to persist captured traffic.

```mermaid
graph TD
    A[Tool/Agent] -->|HTTP/HTTPS Request| B(ProxyHub)
    B --> C{CaptureAddon}
    C --> D[FlowStore]
    D --> E[Traffic.Flow Event]
    E --> F[EventBus]
    F --> G[Subscribers (e.g., Web UI, TUI)]
    B -->|Forward Request| H[Target Server]
    H -->|Response| B
    B --> A
```
Sources: [docs/reference.md:97-98]()

### FlowStore
The `FlowStore` is a ring-buffer storage mechanism for captured HTTP/HTTPS traffic flows. It manages the persistence of request and response bodies to disk, applying resource budgeting to prevent unbounded disk usage.
Sources: [docs/architecture.md:50]() (implied by "Web path archives raw events")

#### FlowStore Data Flow
The `FlowStore` receives `Flow` objects from the `ProxyHub`'s `captureAddon`. It stores metadata in memory and writes larger request/response bodies to temporary files on disk. It also handles eviction of old flows and their associated body files based on configured limits.

```mermaid
graph TD
    A[CaptureAddon] -->|ingest(Flow, Files)| B(FlowStore)
    B --> C{Ring Buffer (Flow Metadata)}
    B --> D[Body Files (Disk)]
    C --> E[Query(QueryOpts)]
    E --> F[Flow List]
    B --> G[EventBus.Emit(Flow)]
    G --> H[Subscribers]
    H --> I[flowToProto(Flow)]
    I --> J[traffic.Flow (Protobuf)]
```
Sources: [docs/architecture.md:50]()

### Exchange
An `Exchange` represents the canonical in-memory form of a single captured HTTP exchange, comprising a request and an optional response. It's a core data structure for representing network traffic within `aiscan`.
Sources: [docs/architecture.md:50]() (implied by "Web path archives raw events")

#### Exchange Structure
The `Exchange` struct contains `Request` and `Response` fields, along with an `ID`, `Error`, and `Complete` status. Headers are stored as a slice of `Pair` structs to preserve order and duplicate names.

```mermaid
classDiagram
    class Exchange {
        +string ID
        +Request Request
        +Response* Response
        +string Error
        +bool Complete
        +Clone() Exchange
        +MarshalJSON() []byte
        +UnmarshalJSON([]byte) error
    }
    class Request {
        +string Method
        +string URL
        +string Protocol
        +Pair[] Headers
        +[]byte Body
    }
    class Response {
        +int StatusCode
        +string ReasonPhrase
        +Pair[] Headers
        +[]byte Body
    }
    class Pair {
        +string Name
        +string Value
    }

    Exchange "1" *-- "1" Request
    Exchange "1" *-- "0..1" Response
    Request "1" *-- "0..*" Pair : Headers
    Response "1" *-- "0..*" Pair : Headers
```
Sources: [docs/architecture.md:50]()

### Pseudo-Command
Pseudo-commands are commands that appear to be shell commands but are actually intercepted and handled internally by `aiscan`. They provide a way to expose internal functionalities (like scanner engines) through a familiar command-line interface.
Sources: [docs/architecture.md:43]()

### CommandRegistry
The `CommandRegistry` is responsible for registering and dispatching commands, including pseudo-commands. It maps command names to their corresponding execution logic.
Sources: [docs/architecture.md:43](), [docs/architecture.md:64]()

### BashTool
`BashTool` is the component responsible for executing shell commands and pseudo-commands. It handles command token resolution, pseudo-command interception, and manages PTY sessions.
Sources: [pkg/harness/harness.go:99](), [pkg/harness/harness.go:160-166]()

### Extension
An `Extension` is a modular unit of functionality in `cyber-harness`. Extensions contribute capabilities, resources, and services to the system. They follow a lifecycle of `Load` and `Close`.
Sources: [core/extension/extension.go]() (implied by package name), [pkg/harness/harness.go:37]()

### Scope
An `extension.Scope` is a context passed during the `Load` phase of an extension. It allows extensions to borrow capabilities and resources contributed by other extensions.
Sources: [core/extension/extension.go]() (implied by package name), [pkg/harness/harness.go:78]()

### Set
An `extension.Set` is an ordered collection of `Extension`s. The `Set` manages the loading and closing of all extensions in a defined sequence.
Sources: [core/extension/extension.go]() (implied by package name), [pkg/harness/harness.go:45]()

### Point
A `Point` refers to a typed resource or capability that an `Extension` can contribute or borrow from the `extension.Scope`.
Sources: [core/extension/extension.go]() (implied by package name), [pkg/harness/harness.go:80-101]()

### Harness
A `Harness` is a composition root for `cyber-harness`. It owns an `extension.Set` and can be configured as a tool host or a conversational agent by assembling various extensions.
Sources: [pkg/harness/harness.go:1-7](), [pkg/harness/harness.go:44-54]()

### BaseExtensions
`BaseExtensions` is a function that returns a predefined, ordered list of core extensions that form the foundation of any `cyber-harness` application.
Sources: [pkg/harness/harness.go:58]()

### Skills
Skills are embedded markdown documents that guide the AI agent's behavior, tool usage strategies, and verification standards. They provide context and instructions for how the agent should interact with various tools and tasks.
Sources: [docs/agent.md:70]()

### OKF (Open Knowledge Format)
OKF refers to the Open Knowledge Format, a specification for structuring knowledge. `aiscan` borrows mechanisms from OKF for organizing tool documentation, reports, and findings, using concept files with YAML frontmatter.
Sources: [docs/architecture.md:50]() (implied by "CSTX WASM generates canonical asset views")

### Agent Mode
In `Agent Mode`, `aiscan` operates as a natural-language autonomous agent. It plans, scans, analyzes, and reports autonomously based on natural language task descriptions.
Sources: [docs/agent.md:7-19]()

### Scan Mode
`Scan Mode` is a deterministic pipeline for security scanning. It executes a multi-stage process (e.g., port discovery → web probing → weak credentials → POC detection) without requiring an LLM, though AI assistance can be optionally enabled.
Sources: [docs/reference.md:17-18]()

### Goal Evaluation
`Goal Evaluation` is a mechanism in `Agent Mode` where an independent evaluator (often another LLM) judges the completion of a task. This evaluation drives automatic retries and helps ensure the agent achieves its objectives.
Sources: [docs/agent.md:48-59]()

### Envelope
An `Envelope` is the wire format for AOP messages. It encapsulates the actual protobuf message and includes routing information like the namespace.
Sources: [docs/architecture.md:48]()

### NamespaceMux
The `NamespaceMux` is responsible for routing AOP `Envelope`s to the correct handler based on their namespace. It acts as a multiplexer for incoming AOP events.
Sources: [docs/architecture.md:48]()

### Turn
A `Turn` represents a single interaction cycle within the agent loop. It typically involves the agent receiving input, reasoning, performing actions (e.g., tool calls), and generating output.
Sources: [docs/architecture.md:34]()

### Session
A `Session` represents a continuous interaction or task execution context. It holds the dialogue state and input queue for an agent.
Sources: [docs/architecture.md:33](), [pkg/harness/harness.go:39]()

### Run
A `Run` refers to a specific execution instance of an agent or a scan. It encapsulates the entire process from start to finish, including all turns, tool calls, and outputs.
Sources: [examples/session/main.go:92]()

### Transcript
A `Transcript` is a record of an agent's interaction, including its reasoning, tool calls, and outputs. It's used for debugging, auditing, and replaying agent behavior.
Sources: [docs/architecture.md:33]() (implied by "Session holds dialogue state and input queue")

### Auto-Compaction
`Auto-Compaction` is a strategy used by the agent to manage its context window. When the context approaches its limit, the agent automatically compresses or summarizes past interactions to make space for new information.
Sources: [docs/reference.md:185]()

### Arsenal
Arsenal is a security tool package manager integrated into `aiscan`. It allows for easy installation, updating, and removal of external security tools.
Sources: [docs/reference.md:26]()

### CRTm
CRTm is the underlying library used by `arsenal` for managing security tools. It provides the core functionality for package management.
Sources: [go.mod:18]()

### AOP Event
An `AOP Event` is a message transmitted over the AOP protocol. These events carry various types of information, such as tool calls, deltas, token usage, and turn boundaries, facilitating communication and state synchronization.
Sources: [docs/architecture.md:48]()

### Delivery Cursor
A `Delivery Cursor` is a mechanism used in event streaming to track the last successfully processed event. It ensures reliable, ordered delivery of AOP events, allowing consumers to resume from where they left off.
Sources: [docs/architecture.md:48]() (implied by "AOP Event records messages... and lifecycle facts")

### Profile
A `Profile` in `cyber-harness` refers to a specific configuration or set of capabilities. This can include LLM provider settings, scanner configurations, or the overall build profile (e.g., standard vs. full).
Sources: [docs/reference.md:76](), [docs/architecture.md:98]()

### cyber-audit
`cyber-audit` is an independent Go module distribution of `cyber-harness` focused on model-led source code and binary auditing. It integrates various static analysis tools and provides interactive sessions and evidence reports.
Sources: [README.md:25-26](), [README_CN.md:24-25]()

## System Components and Their Code Entities

```mermaid
graph TD
    subgraph "User Interaction"
        CLI[aiscan CLI]
        WebUI[Web UI]
        TUI[Terminal UI]
    end

    subgraph "Agent Core"
        AgentLoop[agent/loop.go]
        Agent[agent/agent.go]
        Skills[skills/]
        PromptConfig[pkg/runner/prompt.go]
        GoalEvaluation[agent/agent.go]
    end

    subgraph "Command Execution"
        BashTool[pkg/commands/bash.go]
        CommandRegistry[core/tool/registry.go]
        PseudoCommand[core/tool/command.go]
        Factory[core/tool/factory.go]
        Capability[core/tool/capability.go]
        Deps[core/tool/deps.go]
    end

    subgraph "Scanning Engines"
        Gogo[github.com/chainreactors/gogo]
        Spray[github.com/chainreactors/spray]
        Zombie[github.com/chainreactors/zombie]
        Neutron[github.com/chainreactors/neutron]
        Proton[github.com/chainreactors/proton]
        Katana[github.com/projectdiscovery/katana]
        Arsenal[github.com/chainreactors/crtm]
        Cyberhub[pkg/cyberhub/cyberhub.go]
    end

    subgraph "Traffic Management"
        ProxyHub[tools/proxy/hub.go]
        FlowStore[tools/proxy/mitm.go]
        Exchange[aop/traffic/exchange.go]
        TrafficHandler[tools/proxy/traffic_handler.go]
    end

    subgraph "Communication Protocol"
        AOP[aop/]
        Envelope[aop/envelope.go]
        NamespaceMux[aop/mux.go]
        AOPEvent[aop/protocol.pb.go]
        DeliveryCursor[aop/cursor.go]
    end

    CLI --> AgentLoop
    WebUI --> AgentLoop
    TUI --> AgentLoop

    AgentLoop --> BashTool
    AgentLoop --> Skills
    AgentLoop --> PromptConfig
    AgentLoop --> GoalEvaluation

    BashTool --> CommandRegistry
    CommandRegistry --> PseudoCommand
    CommandRegistry --> Factory
    Factory --> Capability
    Capability --> Deps

    BashTool --> Gogo
    BashTool --> Spray
    BashTool --> Zombie
    BashTool --> Neutron
    BashTool --> Proton
    BashTool --> Katana
    BashTool --> Arsenal
    BashTool --> Cyberhub

    BashTool --> ProxyHub
    ProxyHub --> FlowStore
    FlowStore --> Exchange
    ProxyHub --> TrafficHandler

    AgentLoop --> AOP
    AOP --> Envelope
    AOP --> NamespaceMux
    AOP --> AOPEvent
    AOP --> DeliveryCursor

    ProxyHub --> AOPEvent
    TrafficHandler --> AOPEvent

    subgraph "IOA Framework"
        IOAServer[cmd/ioa/serve.go]
        IOAWorker[cmd/aiscan/main.go]
        IOASpace[ioa/space.go]
        IOAMessage[ioa/message.go]
    end

    IOAServer --> IOAWorker
    IOAWorker --> IOASpace
    IOASpace --> IOAMessage
    IOAWorker --> AgentLoop
```
Sources: [go.mod](), [README.md](), [README_CN.md](), [docs/reference.md](), [docs/architecture.md](), [docs/agent.md](), [pkg/harness/harness.go](), [examples/session/main.go]()