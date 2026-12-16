# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



Nuclei is a modern, high-performance vulnerability scanner that leverages simple YAML-based templates to design custom vulnerability detection scenarios. It is built to mimic real-world conditions while maintaining a focus on zero false positives and ultra-fast parallel processing.

**Scope**: This page provides a high-level introduction to Nuclei's architecture and purpose. For detailed technical information, refer to the following child pages:
- [Installation and Quick Start](#1.1) — Guide for installing via releases, Docker, or source, and running your first scans.
- [Command-Line Interface](#1.2) — Complete documentation of all CLI flags and configuration categories.

---

## System Architecture

Nuclei follows a modular architecture designed for extensibility across multiple protocols and integration environments. The system is designed around a core `Runner` that coordinates between target input, template loading, and protocol execution.

### High-Level Component Interaction
The following diagram illustrates how the core components coordinate from an entry point (CLI/SDK) down to the protocol execution and output.

**Nuclei Core Architecture**
```mermaid
graph TB
    subgraph "EntryPoints [cmd/nuclei/main.go]"
        CLI["CLI Application<br/>'types.Options'"]
        SDK["Go SDK<br/>'NucleiEngine'"]
    end
    
    subgraph "Orchestration [internal/runner]"
        Runner["'runner.Runner' struct<br/>Main Orchestrator"]
    end
    
    subgraph "TemplateSystem [pkg/catalog/loader]"
        Loader["'loader.Store' struct<br/>Template Management"]
        Parser["'parser.Parser' interface<br/>YAML to Compiled"]
        Catalog["'catalog.Catalog' interface<br/>Disk/Remote Access"]
    end
    
    subgraph "Execution [pkg/protocols]"
        ExecOpts["'protocols.ExecutorOptions' struct<br/>Dependency Container"]
        Executer["'protocols.Executer' interface<br/>Protocol Logic"]
    end

    CLI --> Runner
    SDK --> Runner
    
    Runner --> Loader
    Loader --> Catalog
    Loader --> Parser
    
    Runner --> ExecOpts
    ExecOpts --> Executer
    
    Executer --> Output["'output.Writer' interface<br/>pkg/output/output.go"]
```
**Sources**: [cmd/nuclei/main.go:57-183](), [pkg/catalog/loader/loader.go:78-108](), [pkg/protocols/protocols.go:48-58](), [pkg/protocols/protocols.go:67-152]()

---

## Core Components

### 1. The Runner
The `Runner` is the central orchestrator defined in `internal/runner`. It handles the initialization of the `Options` struct, configures global state (like the `interactsh` client for OAST), and manages the lifecycle of a scan. It bridges the gap between the user's CLI input and the actual engine execution.
**Sources**: [internal/runner/runner.go:82-111](), [internal/runner/runner.go:114-173](), [cmd/nuclei/main.go:177-180]()

### 2. Template System (Loader & Parser)
Nuclei uses a sophisticated template loading pipeline. The `Store` struct manages the collection of templates, utilizing a `metadataIndex` for fast filtering by tags, severity, or protocol without parsing every file on disk. The `Parser` handles YAML validation and compilation into executable units.
**Sources**: [pkg/catalog/loader/loader.go:78-108](), [pkg/catalog/loader/loader.go:174-175](), [DESIGN.md:5-18]()

### 3. Protocol Handlers
Nuclei supports a diverse range of protocols. Each protocol (e.g., `HTTP`, `DNS`, `TCP`, `JavaScript`) implements a standard `Request` and `Executer` interface, allowing the engine to execute checks uniformly.
- **HTTP**: Supports complex request building, raw requests, and fuzzing. [DESIGN.md:85]()
- **DNS**: Handles multiple record types (A, CNAME, TXT, etc.) with recursion control. [DESIGN.md:86]()
- **JavaScript/Code**: Allows for complex logic using the `goja` runtime or external code snippets via `gozero`. [README.md:37]()
- **Headless**: Provides browser automation for DOM-based vulnerability detection. [internal/runner/runner.go:92]()
**Sources**: [README.md:37](), [pkg/protocols/protocols.go:48-58](), [DESIGN.md:44-88]()

### 4. ExecutorOptions (Dependency Injection)
To maintain a clean separation of concerns, Nuclei uses `ExecutorOptions`. This struct acts as a dependency container, passing shared state like the `RateLimiter`, `Output` writer, `Interactsh` client, and `Catalog` to each protocol executor.
**Sources**: [pkg/protocols/protocols.go:67-152](), [DESIGN.md:89-106]()

---

## Purpose and Key Features

Nuclei is designed for security researchers, bug hunters, and system administrators who require a fast and highly customizable tool for:
- **Vulnerability Research**: Quickly turning a PoC into a shareable YAML template.
- **Regression Testing**: Ensuring previously patched vulnerabilities do not reappear. [README.md:36]()
- **Large Scale Scanning**: Utilizing optimized connection pools and parallel processing to scan thousands of targets. [README.md:35]()
- **CI/CD Integration**: Automating security checks within development pipelines. [README.md:36]()

### Feature Matrix
| Feature | Description |
| :--- | :--- |
| **Multi-Protocol** | HTTP, DNS, TCP (Network), SSL, Whois, WebSocket, JavaScript, and Headless. [README.md:37]() |
| **OAST Support** | Integrated `interactsh` for detecting out-of-band interactions. [internal/runner/runner.go:85]() |
| **Fuzzing/DAST** | Advanced parameter fuzzing and dynamic application security testing. [internal/runner/runner.go:109-110]() |
| **Output Formats** | Supports JSON, JSONL, Markdown, and SARIF for integration. [pkg/output/output.go:160-200]() |

**Sources**: [README.md:30-39](), [pkg/output/output.go:159-200](), [pkg/protocols/protocols.go:97-98]()

---

## Next Steps

For more detailed information on getting started or configuring the tool, please see:
- [Installation and Quick Start](#1.1): How to get Nuclei running on your system.
- [Command-Line Interface](#1.2): Detailed breakdown of flags for filtering, output, and performance tuning.

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [internal/runner/options_test.go](internal/runner/options_test.go)
- [internal/runner/preflight_portscan.go](internal/runner/preflight_portscan.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [lib/tests/sdk_test.go](lib/tests/sdk_test.go)
- [pkg/catalog/config/nucleiconfig.go](pkg/catalog/config/nucleiconfig.go)
- [pkg/catalog/config/template.go](pkg/catalog/config/template.go)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/installer/template.go](pkg/installer/template.go)
- [pkg/installer/template_test.go](pkg/installer/template_test.go)
- [pkg/installer/update_lock.go](pkg/installer/update_lock.go)
- [pkg/js/devtools/tsgen/parser.go](pkg/js/devtools/tsgen/parser.go)

</details>



This page guides you through installing Nuclei, understanding its directory structure, and running your first vulnerability scans. Nuclei is a modern, high-performance vulnerability scanner that leverages simple YAML-based templates to design custom detection scenarios [README.md:30-38]().

---

## Installation Methods

Nuclei requires **Go 1.24.2 or later** to install successfully from source [README.md:113-116](). Multiple installation methods are available depending on your environment.

### From Go Toolchain
Install the latest version directly from the Go package repository:
```bash
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
```
This compiles and installs the `nuclei` binary to `$GOPATH/bin` (typically `~/go/bin`).

**Sources:** [README.md:111-117](), [README_CN.md:111-117]()

### Docker Container
Pull the official Docker image from Docker Hub:
```bash
docker pull projectdiscovery/nuclei:latest
```
The container image is built using a multi-stage process defined in the `Dockerfile`. The builder stage uses `golang:1.27-alpine` [Dockerfile:2](), runs `make verify` and `make build` [Dockerfile:7-8](), and the final release image is based on `alpine:latest` [Dockerfile:11](). The release image includes `chromium` (for headless protocol support), `bind-tools` (DNS utilities), and `ca-certificates` [Dockerfile:13]().

Run scans using Docker:
```bash
docker run --rm projectdiscovery/nuclei:latest -u https://example.com
```
**Sources:** [Dockerfile:1-16](), [README.md:119]()

---

## Directory Structure and Configuration

### Installation Flow and File Locations
The following diagram maps the relationship between installation sources and the filesystem entities created during the first run.

**Nuclei Filesystem Initialization**
```mermaid
graph TD
    subgraph "InstallationSources"
        [Go_install] --> [Bin_nuclei]
        [Docker_pull] --> [Bin_nuclei]
    end

    subgraph "CodeEntitySpace"
        [Bin_nuclei] --> [pkg_catalog_config_Config]
        [pkg_catalog_config_Config] --> [pkg_installer_TemplateManager]
    end

    subgraph "Filesystem"
        [pkg_installer_TemplateManager] --> [ConfDir_nuclei]
        [pkg_installer_TemplateManager] --> [TplDir_nuclei_templates]
        [ConfDir_nuclei] --> [IgnoreFile_nuclei_ignore]
        [TplDir_nuclei_templates] --> [IndexFile_templates_index]
    end
```
**Sources:** [pkg/catalog/config/nucleiconfig.go:26-57](), [pkg/catalog/config/template.go:146-150]()

### Configuration Components
Nuclei stores its state and configuration in several key files within the configuration directory.

| File | Code Reference | Purpose |
| :--- | :--- | :--- |
| `.templates-config.json` | `TemplateConfigFileName` | Stores current template version and metadata. |
| `config.yaml` | `CLIConfigFileName` | Default CLI flag configurations. |
| `reporting-config.yaml` | `ReportingConfigFilename` | Configurations for Jira, GitHub, and other trackers [pkg/catalog/config/nucleiconfig.go:173-175](). |
| `.nuclei-ignore` | `NucleiIgnoreFileName` | List of template IDs to exclude from scans [pkg/catalog/config/nucleiconfig.go:178-180](). |
| `.templates-index` | `NucleiTemplatesIndexFileName` | Mapping of template IDs to filesystem paths [pkg/catalog/config/nucleiconfig.go:182-184](). |

**Sources:** [pkg/catalog/config/nucleiconfig.go:157-185](), [pkg/catalog/config/template.go:146-160]()

---

## First Run and Template Installation

### Automatic Template Lifecycle
On the first execution, Nuclei automatically handles the installation of community templates. The `TemplateManager` in `pkg/installer/template.go` orchestrates this flow.

**Template Installation Logic**
```mermaid
sequenceDiagram
    participant CLI as "cmd/nuclei"
    participant TM as "pkg/installer.TemplateManager"
    participant CFG as "pkg/catalog/config.DefaultConfig"
    participant GH as "GitHub API (updateutils)"

    CLI->>TM: FreshInstallIfNotExists()
    TM->>CFG: Check config.DefaultConfig.TemplatesDirectory
    alt Directory Missing
        TM->>GH: NewghReleaseDownloader(OfficialNucleiTemplatesRepoName)
        TM->>TM: writeTemplatesToDisk()
        TM->>TM: installTemplatesAt()
    else Directory Exists
        CLI->>TM: UpdateIfOutdated()
        TM->>CFG: NeedsTemplateUpdate()
        alt IsOutdatedVersion == true
            TM->>GH: Fetch Update
            TM->>TM: updateTemplatesAt()
        end
    end
```
**Sources:** [pkg/installer/template.go:79-124](), [pkg/catalog/config/nucleiconfig.go:127-132]()

### Key Functions
- `FreshInstallIfNotExists()`: Checks if the templates directory exists; if not, triggers `installTemplatesAt` [pkg/installer/template.go:79-91]().
- `UpdateIfOutdated()`: Uses `config.DefaultConfig.NeedsTemplateUpdate()` to check versioning and triggers `updateTemplatesAt` [pkg/installer/template.go:94-124]().
- `IsTemplate()`: Filters files to ensure only supported formats (`.yaml`, `.json`) are loaded as templates [pkg/catalog/config/template.go:69-71]().

---

## Quick Start Examples

### Single Target Scan
Scan a URL using all default templates:
```bash
nuclei -u https://example.com
```
**Sources:** [README.md:126](), [README_CN.md:141]()

### Multiple Targets
Scan a list of targets from a file:
```bash
nuclei -l targets.txt
```
**Sources:** [README_CN.md:142](), [README_KR.md:141]()

### Filtering by Tags and Severity
Execute templates tagged with `cve` that have `critical` or `high` severity:
```bash
nuclei -u https://example.com -tags cve -severity critical,high
```
**Sources:** [README_CN.md:157-170]()

### Automatic Web Scan
Leverage technology detection to automatically map and run relevant templates:
```bash
nuclei -u https://example.com -as
```
**Sources:** [README_CN.md:159](), [README_ID.md:159]()

---

## Updating Nuclei and Templates

### Updating the Binary
If installed via Go, re-run the installation command to fetch the latest source and compile:
```bash
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
```

### Updating Templates
Manually trigger a template update to get the latest community-contributed checks:
```bash
nuclei -ut
```
This triggers the `UpdateIfOutdated()` logic which compares the local `TemplateVersion` against the `LatestNucleiTemplatesVersion` cached in `config.DefaultConfig` [pkg/installer/template.go:94-124](). If the `PDTM` API is unavailable, it falls back to checking the GitHub Release API directly [pkg/installer/template.go:109-118]().

**Sources:** [pkg/installer/template.go:94-124](), [pkg/catalog/config/nucleiconfig.go:127-132]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/banner.go](internal/runner/banner.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This document describes Nuclei's command-line interface (CLI), including all available flags, configuration options, and the system responsible for parsing and processing user input. For information about the overall architecture and how the CLI integrates with the core engine, see [Core Architecture](). For details on template loading and execution, see [Template System]().

## Overview

Nuclei's CLI provides a comprehensive set of command-line flags organized into functional groups. The system supports multiple configuration sources (CLI arguments, configuration files, environment variables) and performs validation before initializing the scanning engine. Nuclei requires **go >= 1.24.2** for successful installation from source [README.md:113-116]().

## Entry Point and Initialization

The CLI entry point is located at [cmd/nuclei/main.go:57-236](), where the `main()` function orchestrates the initialization sequence. Before starting, it sets the application mode to `AppModeCLI` to enable interactive behavior [cmd/nuclei/main.go:67-67]().

Title: Nuclei CLI Initialization Flow
```mermaid
flowchart TD
    Main["main()"]
    ConfigOpts["runner.ConfigureOptions()"]
    ReadConfig["readConfig()"]
    ParseOpts["runner.ParseOptions(options)"]
    NewRunner["runner.New(options)"]
    RunEnum["nucleiRunner.RunEnumeration()"]
    
    Main --> ConfigOpts
    ConfigOpts --> ReadConfig
    ReadConfig --> ParseOpts
    ParseOpts --> NewRunner
    NewRunner --> RunEnum
    
    ParseOpts --> CheckStdin["Check stdin pipe"]
    ParseOpts --> ReadEnv["readEnvInputVars()"]
    ParseOpts --> ConfigOutput["configureOutput()"]
    ParseOpts --> ShowBanner["showBanner()"]
    ParseOpts --> ValidateOpts["ValidateOptions()"]
    ParseOpts --> LoadResolvers["loadResolvers()"]
    ParseOpts --> ProtocolInit["protocolinit.Init()"]
```

**Sources:** [cmd/nuclei/main.go:57-236](), [internal/runner/options.go:45-140]()

The initialization flow follows these steps:

1.  **Configure Options** - Sets up `goflags` behavior for file parsing, specifically ensuring template files aren't treated as input lists [internal/runner/options.go:45-55]().
2.  **Read Config** - Loads configuration from a YAML/JSON file if specified [cmd/nuclei/main.go:72]().
3.  **Parse Options** - Processes all input sources (CLI, Env, File), handles stdin, and initializes logging [internal/runner/options.go:58-140]().
4.  **Create Runner** - Initializes the `Runner` struct, performs version checks, and sets up the template parser [internal/runner/runner.go:112-181]().
5.  **Run Enumeration** - Executes the scanning workflow (invoked via `nucleiRunner.RunEnumeration()`).

## Flag Definition and Categories

Flags are defined using the `goflags` library and organized into functional groups. The flag definition occurs within the `readConfig()` function in `main.go`.

### Flag Groups

| Group | Purpose | Example Flags |
|-------|---------|---------------|
| `TARGET` | Target specification | `-u`, `-l`, `-resume`, `-sa`, `-iv` [README_CN.md:140-147]() |
| `TARGET-FORMAT` | Input mode handling | `-im`, `-ro`, `-sfv` [README_CN.md:148-152]() |
| `TEMPLATES` | Template selection | `-t`, `-nt`, `-as`, `-turl`, `-ai` [README_CN.md:153-160]() |
| `FILTERING` | Template filtering | `-tags`, `-severity`, `-author`, `-id` [pkg/types/types.go:37-80]() |
| `OUTPUT` | Output configuration | `-o`, `-json`, `-silent`, `-sarif-export` [pkg/types/types.go:96-124]() |
| `CONFIGURATIONS` | Runtime configuration | `-H`, `-V`, `-proxy`, `-rate-limit` [pkg/types/types.go:59-104]() |
| `INTERACTSH` | OAST configuration | `-iserver`, `-itoken`, `-no-interactsh` [pkg/types/types.go:85-88]() |
| `FUZZING` | Fuzzing options | `-fuzz`, `-dast`, `-fuzzing-type` [pkg/types/types.go:199-205]() |
| `UNCOVER` | Asset discovery | `-uc`, `-uq`, `-ue` [pkg/types/types.go:215-220]() |
| `RATE-LIMIT` | Concurrency control | `-rl`, `-c`, `-bs`, `-timeout` [pkg/types/types.go:137-155]() |
| `HEADLESS` | Browser automation | `-headless`, `-show-browser`, `-sc` [pkg/types/types.go:230-245]() |
| `DEBUG` | Debugging options | `-debug`, `-proxy`, `-trace-log` [pkg/types/types.go:99-114]() |
| `UPDATE` | Template updates | `-update-templates`, `-disable-update-check` [pkg/types/types.go:280-285]() |
| `CLOUD` | Cloud integration | `-auth`, `-cloud-upload`, `-scan-id` [pkg/types/types.go:345-355]() |

**Sources:** [cmd/nuclei/main.go:57-236](), [pkg/types/types.go:35-357](), [README_CN.md:140-160]()

### Configuration Flow Diagram

Title: Data Flow from Configuration to Options Struct
```mermaid
flowchart LR
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>--flag value"]
        ConfigFile["Config File<br/>.nuclei-config.yaml"]
        EnvVars["Environment Variables<br/>NUCLEI_*"]
        Defaults["Default Values"]
    end
    
    subgraph "Processing Logic"
        FlagSet["goflags.FlagSet"]
        ReadConfig["readConfig()"]
        ReadEnv["readEnvInputVars()"]
        ParseOpts["ParseOptions()"]
    end
    
    subgraph "Code Entity Space"
        Options["types.Options struct"]
    end
    
    CLI --> FlagSet
    ConfigFile --> ReadConfig
    EnvVars --> ReadEnv
    Defaults --> FlagSet
    
    FlagSet --> ParseOpts
    ReadConfig --> ParseOpts
    ReadEnv --> ParseOpts
    
    ParseOpts --> Options
```

**Sources:** [internal/runner/options.go:58-140](), [cmd/nuclei/main.go:57-236]()

## Options Struct

All configuration is stored in the `types.Options` struct defined at [pkg/types/types.go:36-357](). This struct acts as the central data transfer object (DTO) for the engine and protocol executors.

### Core Option Categories

Title: Association of CLI Categories to Options Fields
```mermaid
classDiagram
    class Options {
        +Tags goflags.StringSlice
        +Workflows goflags.StringSlice
        +Templates goflags.StringSlice
        +Severities severity.Severities
        +Targets goflags.StringSlice
        +Output string
        +RateLimit int
        +BulkSize int
        +TemplateThreads int
        +Timeout int
        +Proxy goflags.StringSlice
        +InteractshURL string
        +Headless bool
        +Debug bool
        +Silent bool
        +Verbose bool
        +ExecutionId string
    }
    
    class Severity {
        <<enumeration>>
        INFO
        LOW
        MEDIUM
        HIGH
        CRITICAL
    }
    
    Options o-- Severity : filters
```

**Sources:** [pkg/types/types.go:36-357]()

### Key Option Fields

| Category | Field | Type | Description |
|----------|-------|------|-------------|
| **Targets** | `Targets` | `goflags.StringSlice` | Target URLs/hosts to scan [pkg/types/types.go:90]() |
| | `TargetsFilePath` | `string` | File containing target list [pkg/types/types.go:94]() |
| **Templates** | `Templates` | `goflags.StringSlice` | Templates to execute [pkg/types/types.go:48]() |
| | `Workflows` | `goflags.StringSlice` | Workflows to execute [pkg/types/types.go:44]() |
| **Filtering** | `Tags` | `goflags.StringSlice` | Tags to filter templates [pkg/types/types.go:40]() |
| | `Severities` | `severity.Severities` | Severity levels to include [pkg/types/types.go:64]() |
| **Output** | `Output` | `string` | Output file path [pkg/types/types.go:98]() |
| | `JSONL` | `bool` | JSONL output format [pkg/types/types.go:178]() |
| **Performance** | `RateLimit` | `int` | Requests per second [pkg/types/types.go:150]() |
| | `BulkSize` | `int` | Parallel targets per template [pkg/types/types.go:138]() |
| | `TemplateThreads` | `int` | Concurrent templates [pkg/types/types.go:139]() |

**Sources:** [pkg/types/types.go:36-357]()

## Configuration Validation

Options undergo validation in [internal/runner/options.go:143-332]() through the `ValidateOptions()` function. This ensures that the provided flags are logically consistent and that all required dependencies are met.

Title: Validation Logic and Conflict Detection
```mermaid
flowchart TD
    Start["ValidateOptions(options)"]
    
    Start --> StructValidate["validator.Struct(options)"]
    StructValidate --> CheckConflicts["Check flag conflicts"]
    
    CheckConflicts --> VerboseSilent{"Verbose AND<br/>Silent?"}
    VerboseSilent -->|Yes| Error1["Return error"]
    VerboseSilent -->|No| HeadlessCheck
    
    HeadlessCheck{"Headless options<br/>without -headless?"}
    HeadlessCheck -->|Yes| Error2["Return error"]
    HeadlessCheck -->|No| RedirectCheck
    
    RedirectCheck{"Conflicting<br/>redirect flags?"}
    RedirectCheck -->|Yes| Error3["Return error"]
    RedirectCheck -->|No| ProxyCheck
    
    ProxyCheck --> LoadProxies["loadProxyServers()"]
    LoadProxies --> ValidateTemplates["validateTemplatePaths()"]
    
    ValidateTemplates --> ValidateCerts{"Has client<br/>certificates?"}
    ValidateCerts -->|Yes| CheckAllCerts["Verify all 3 cert<br/>files provided"]
    ValidateCerts -->|No| S3Check
    
    CheckAllCerts --> S3Check
    S3Check{"AWS S3 bucket?"}
    S3Check -->|Yes| ValidateS3["validateMissingS3Options()"]
    S3Check -->|No| Success
    
    ValidateS3 --> Success
    Success["Validation passed"]
```

**Sources:** [internal/runner/options.go:143-332]()

### Validation Rules

1.  **Mutual Exclusion**: `-verbose` and `-silent` cannot be used together [internal/runner/options.go:154-156]().
2.  **Dependency Checks**: Headless arguments like `-show-browser` (`-sb`) require the `-headless` flag [internal/runner/options.go:158-160]().
3.  **Certificate Integrity**: If client certificates are used, `ClientCertFile`, `ClientKeyFile`, and `ClientCAFile` must all be provided [internal/runner/options.go:182-187]().
4.  **Template Path Verification**: When `-validate` is active, the runner checks the existence of provided template paths [internal/runner/options.go:172-174]().

**Sources:** [internal/runner/options.go:143-332]()

## Configuration Sources Priority

Nuclei accepts configuration from multiple sources with a defined priority (highest to lowest):

1.  **Command-Line Flags**: Passed directly to the binary.
2.  **Environment Variables**: Prefixed with `NUCLEI_` (processed in `readEnvInputVars`).
3.  **Configuration File**: Specified with `-config` (processed in `readConfig`).
4.  **Default Values**: Defined in the `types.Options` initialization.

**Sources:** [internal/runner/options.go:58-140](), [cmd/nuclei/main.go:57-236]()

## Flag Parsing Implementation

The flag parsing uses the `goflags` library with custom configurations to distinguish between template paths and input files. This is critical because templates are YAML files, and input lists could also be YAML files in some modes.

```go
// internal/runner/options.go:48-50
isFromFileFunc := func(s string) bool {
    return !config.IsTemplate(s)
}
goflags.FileNormalizedStringSliceOptions.IsFromFile = isFromFileFunc
```

This prevents the engine from attempting to read a `.yaml` template file as a list of targets when parsing comma-separated lists [internal/runner/options.go:45-54]().

**Sources:** [internal/runner/options.go:45-54](), [pkg/catalog/config/config.go:8-50]()

## Special CLI Features

### Template Signing
Nuclei supports signing templates to ensure integrity. The CLI provides the `-sign` flag to sign templates using a crypto engine initialized via `signer.NewTemplateSigner` [cmd/nuclei/main.go:81-116]().

### Resume Capability
Nuclei saves scan state to allow resuming interrupted sessions.
*   **Default Path**: `types.DefaultResumeFilePath()` [cmd/nuclei/main.go:205]().
*   **Logic**: The `Runner` saves the configuration during graceful shutdown (CTRL+C) or when a hang is detected by the `StackMonitor` [cmd/nuclei/main.go:186-213]().

### DAST Server Mode
Enables an HTTP server that accepts requests to be fuzzed by Nuclei templates.
*   **Flag**: `-dast` or `-dast-server`.
*   **Implementation**: If enabled, the runner handles exits differently to ensure the server is properly closed [cmd/nuclei/main.go:214-217]().

### Profiling and Monitoring
Nuclei includes built-in profiling for performance analysis.
*   **Memory/CPU/Trace**: Enabled via `memProfile` flag. It creates `.mem`, `.cpu`, and `.trace` files for analysis [cmd/nuclei/main.go:119-164]().
*   **Hang Monitor**: Uses `monitor.NewStackMonitor()` to detect stuck processes and dump stack traces, automatically creating a crash-resume file [cmd/nuclei/main.go:185-202]().

**Sources:** [cmd/nuclei/main.go:74-217](), [pkg/types/types.go:36-357]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/types/resume.go](pkg/types/resume.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This document describes the overall architecture of Nuclei, focusing on major components and their interactions. It provides a technical overview of how the system is organized and how data flows through it. For detailed information about specific subsystems, see the child pages in this section.

## System Overview

Nuclei's architecture is organized into three primary layers:

1.  **User Interfaces**: CLI (`cmd/nuclei/main.go`), Go SDK (`lib/nuclei.go`), and DAST Server (`internal/server/server.go`).
2.  **Core Orchestration**: The `Runner` struct (`internal/runner/runner.go`) coordinates all subsystems.
3.  **Execution Subsystems**: Template management, protocol handlers, network layer, and output systems.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Application<br/>cmd/nuclei/main.go:57"]
        SDK["Go SDK<br/>lib/nuclei.go"]
        DASTServer["DAST Server<br/>internal/runner/runner.go:110"]
    end
    
    subgraph "Core Orchestration Layer"
        Runner["Runner struct<br/>internal/runner/runner.go:83"]
        Options["types.Options<br/>pkg/types/types.go:36"]
    end
    
    subgraph "Template Management"
        Catalog["catalog.Catalog<br/>pkg/catalog/catalog.go"]
        Parser["templates.Parser<br/>pkg/loader/parser/parser.go"]
    end
    
    subgraph "Execution Engine"
        CoreEngine["core.Engine<br/>pkg/core/engine.go"]
        ExecutorOptions["protocols.ExecutorOptions<br/>pkg/protocols/protocols.go:67"]
        TemplateExecutor["Executer Interface<br/>pkg/protocols/protocols.go:49"]
    end
    
    subgraph "Protocol Layer"
        HTTPProtocol["http.Request<br/>pkg/protocols/http"]
        DNSProtocol["dns.Request<br/>pkg/protocols/dns"]
        NetworkProtocol["network.Request<br/>pkg/protocols/network"]
        OtherProtocols["10+ other protocols"]
    end
    
    subgraph "Network & State Management"
        Dialers["protocolstate.Dialers<br/>pkg/protocols/common/protocolstate"]
        HTTPClientPool["httpclientpool<br/>pkg/protocols/http/httpclientpool"]
        RateLimiter["ratelimit.Limiter<br/>internal/runner/runner.go:93"]
        Interactsh["interactsh.Client<br/>pkg/protocols/common/interactsh"]
    end
    
    subgraph "Output & Reporting"
        OutputWriter["output.Writer<br/>pkg/output/output.go:48"]
        ReportingClient["reporting.Client<br/>pkg/reporting"]
        PDCPUpload["pdcp.UploadWriter<br/>internal/pdcp"]
    end
    
    CLI --> Runner
    SDK --> Runner
    DASTServer --> Runner
    
    Runner --> Options
    Runner --> Catalog
    Runner --> OutputWriter
    Runner --> CoreEngine
    
    CoreEngine --> ExecutorOptions
    CoreEngine --> TemplateExecutor
    
    ExecutorOptions --> HTTPProtocol
    ExecutorOptions --> DNSProtocol
    ExecutorOptions --> NetworkProtocol
    ExecutorOptions --> OtherProtocols
    ExecutorOptions --> OutputWriter
    ExecutorOptions --> Interactsh
    
    HTTPProtocol --> HTTPClientPool
    
    OutputWriter --> ReportingClient
    OutputWriter --> PDCPUpload
```

Sources: [cmd/nuclei/main.go:57-177](), [internal/runner/runner.go:83-111](), [pkg/types/types.go:36-164](), [pkg/protocols/protocols.go:67-152]()

## Core Components

### Runner - Central Orchestrator

The `Runner` struct [internal/runner/runner.go:83-111]() serves as the central orchestrator that owns and coordinates all major subsystems. It is instantiated once per scan via `runner.New(options)` [internal/runner/runner.go:114]() and cleaned up via `runner.Close()` [cmd/nuclei/main.go:194]().

#### Runner Struct Fields

| Field | Type | Location | Purpose |
| :--- | :--- | :--- | :--- |
| `output` | `output.Writer` | [internal/runner/runner.go:84]() | Result writing and formatting |
| `interactsh` | `*interactsh.Client` | [internal/runner/runner.go:85]() | Out-of-band interaction detection |
| `options` | `*types.Options` | [internal/runner/runner.go:86]() | User configuration container |
| `catalog` | `catalog.Catalog` | [internal/runner/runner.go:88]() | Template filesystem abstraction |
| `progress` | `progress.Progress` | [internal/runner/runner.go:89]() | Scan progress and statistics tracking |
| `browser` | `*engine.Browser` | [internal/runner/runner.go:92]() | Headless Chrome engine instance |
| `rateLimiter` | `*ratelimit.Limiter` | [internal/runner/runner.go:93]() | Global request rate limiter |
| `hostErrors` | `hosterrorscache.CacheInterface` | [internal/runner/runner.go:94]() | Tracking and skipping unresponsive hosts |
| `inputProvider` | `provider.InputProvider` | [internal/runner/runner.go:98]() | Target enumeration and normalization |
| `parser` | `parser.Parser` | [internal/runner/runner.go:107]() | Template YAML parsing logic |
| `dastServer` | `*server.DASTServer` | [internal/runner/runner.go:110]() | Dynamic Application Security Testing server |

#### Initialization Sequence

The `runner.New()` function [internal/runner/runner.go:114-170]() performs initialization in this order:

1.  **Health Check** [internal/runner/runner.go:120-123]() - Validate system configuration if requested via `-hc`.
2.  **Version & Template Updates** [internal/runner/runner.go:130-168]() - Check for updates and install templates via `installer.TemplateManager`.
3.  **Parser Setup** [internal/runner/runner.go:175-181]() - Initialize `templates.Parser` with validation settings.
4.  **Protocol Initialization** [internal/runner/options.go:121-124]() - Initialize global protocol states (HTTP, DNS, etc.) via `protocolinit.Init`.
5.  **Option Validation** [internal/runner/options.go:144-195]() - Verify flag combinations and certificate paths.

Sources: [internal/runner/runner.go:83-111](), [internal/runner/runner.go:114-181](), [cmd/nuclei/main.go:57-219](), [internal/runner/options.go:144-195]()

### Template Management Pipeline

The template management system handles the lifecycle from discovery to executable objects. The `catalog.Catalog` [internal/runner/runner.go:88]() interface abstracts template storage.

- **Parser**: The `templates.Parser` handles YAML unmarshaling and verification [internal/runner/runner.go:175-181]().
- **Executer Interface**: Templates are compiled into an `Executer` [pkg/protocols/protocols.go:49](), which defines how to run the protocol-specific logic.
- **Resume System**: The `ResumeCfg` [pkg/types/resume.go:23]() tracks scan progress to allow resuming interrupted scans.

Sources: [pkg/protocols/protocols.go:49-58](), [internal/runner/runner.go:171-181](), [pkg/types/resume.go:23-27]()

### Execution Engine

The `Engine` [pkg/core/engine.go]() orchestrates template execution across targets using a multi-level concurrency model.

**Concurrency Model:**

```mermaid
graph TB
    Engine["core.Engine<br/>pkg/core/engine.go"] --> TargetIter["InputProvider.Iterate<br/>pkg/input/provider"]
    TargetIter --> WorkPool["WorkPool<br/>pkg/core/workpool.go"]
    WorkPool --> TemplateWorkers["TemplateThreads<br/>pkg/types/types.go:139"]
    TemplateWorkers --> InputWorkers["BulkSize<br/>pkg/types/types.go:138"]
    InputWorkers --> ProtocolExecutors["Executer.Execute<br/>pkg/protocols/protocols.go:55"]
```

Key execution methods:
- `executeTemplateWithTargets` [pkg/core/executors.go:50-183](): Executes a single template across multiple targets using the worker pool and handling resume logic [pkg/core/executors.go:65-84]().
- `executeAllSelfContained` [pkg/core/executors.go:22-47](): Executes templates that do not require an external target.
- `executeTemplatesOnTarget` [pkg/core/executors.go:186-215](): Executes a suite of templates against a single target.

Sources: [pkg/core/executors.go:22-215](), [pkg/types/types.go:137-144]()

### ExecutorOptions and Dependencies

The `ExecutorOptions` struct [pkg/protocols/protocols.go:67-152]() is the primary mechanism for dependency injection in Nuclei. It provides protocol handlers with access to shared resources like:
- **RateLimiter**: Global request throttling [internal/runner/runner.go:93]().
- **Interactsh**: OOB interaction client [internal/runner/runner.go:85]().
- **HostErrorsCache**: Host-level error tracking [internal/runner/runner.go:94]().
- **Browser**: Headless engine instance [internal/runner/runner.go:92]().

Sources: [pkg/protocols/protocols.go:67-152](), [internal/runner/runner.go:83-111]()

### Output and Reporting System

Nuclei supports structured output and integration with external platforms.

- **Standard Writer**: Implements the `Writer` interface [pkg/output/output.go:48]() to handle terminal and file output in JSON/SARIF/Markdown formats.
- **Result Events**: Findings are encapsulated in `ResultEvent` [pkg/output/output.go:160]() structs before being processed by the writer.
- **Reporting**: Integrates with issue trackers (Jira, GitHub, etc.) via the `reporting.Client` [internal/runner/runner.go:91]().

Sources: [pkg/output/output.go:48-65](), [pkg/output/output.go:160-200](), [internal/runner/runner.go:83-111]()

## Configuration and Options

The `types.Options` struct [pkg/types/types.go:36]() is the primary container for all CLI flags and configuration settings.

| Category | Key Fields |
| :--- | :--- |
| **Templates** | `Templates`, `Workflows`, `TemplateURLs`, `AITemplatePrompt` [pkg/types/types.go:43-52]() |
| **Filtering** | `Tags`, `ExcludeTags`, `Severities`, `Authors`, `Protocols` [pkg/types/types.go:40-72]() |
| **Targets** | `Targets`, `TargetsFilePath`, `ExcludeTargets` [pkg/types/types.go:90-94]() |
| **Concurrency** | `BulkSize`, `TemplateThreads`, `RateLimit` [pkg/types/types.go:138-150]() |
| **Network** | `Timeout`, `Retries`, `Proxy`, `InternalResolversList` [pkg/types/types.go:81-148]() |

Sources: [pkg/types/types.go:36-164]()

## Subsystem Details

For deep dives into specific components, refer to the following child pages:

- [Runner and Execution Flow](#2.1) — Initialization, target enumeration, and shutdown procedures.
- [Configuration System](#2.2) — Options struct, config files, and AI generation.
- [Protocol State and Shared Resources](#2.3) — Dialers, fastdialer, and network policies.
- [ExecutorOptions and Dependency Injection](#2.4) — How dependencies are provided to protocol executors.

---

# Page: Runner and Execution Flow

# Runner and Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [internal/runner/lazy.go](internal/runner/lazy.go)
- [internal/runner/lazy_test.go](internal/runner/lazy_test.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/runner/templates.go](internal/runner/templates.go)
- [pkg/authprovider/authx/dynamic.go](pkg/authprovider/authx/dynamic.go)
- [pkg/authprovider/authx/dynamic_test.go](pkg/authprovider/authx/dynamic_test.go)
- [pkg/authprovider/file_test.go](pkg/authprovider/file_test.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/protocols/common/automaticscan/automaticscan.go](pkg/protocols/common/automaticscan/automaticscan.go)
- [pkg/protocols/common/automaticscan/util.go](pkg/protocols/common/automaticscan/util.go)
- [pkg/templates/types/cluster_mappings.go](pkg/templates/types/cluster_mappings.go)
- [pkg/types/resume.go](pkg/types/resume.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This document describes the **Runner** component and its role in orchestrating Nuclei's execution lifecycle. The Runner is the central coordinator that initializes all subsystems, manages the scanning workflow, and ensures proper resource cleanup.

For information about template loading and filtering, see [Template Loading and Compilation](#3.2). For protocol execution details, see [Protocol Handlers](#4). For configuration options, see [Configuration System](#2.2).

---

## Purpose and Scope

The `Runner` struct [internal/runner/runner.go:83-111]() serves as Nuclei's main execution orchestrator. It:

- Initializes all subsystems (output, catalog, progress, networking, browser, interactsh) [internal/runner/runner.go:114-400]().
- Loads and validates user configuration [internal/runner/options.go:59-141]().
- Coordinates template loading and compilation [internal/runner/runner.go:635-643]().
- Manages target enumeration and execution [pkg/core/executors.go:50-183]().
- Handles graceful shutdown and resource cleanup [internal/runner/runner.go:410-450]().
- Provides DAST server mode for continuous scanning [internal/runner/runner.go:495-527]().

---

## Runner Structure

### Core Fields

The `Runner` struct contains references to all major subsystems:

| Field | Type | Description |
|-------|------|-------------|
| `output` | `output.Writer` | Interface for writing result events [internal/runner/runner.go:84]() |
| `interactsh` | `*interactsh.Client` | OAST interaction client [internal/runner/runner.go:85]() |
| `catalog` | `catalog.Catalog` | Template file system operations [internal/runner/runner.go:88]() |
| `browser` | `*engine.Browser` | Headless browser engine instance [internal/runner/runner.go:92]() |
| `rateLimiter` | `*ratelimit.Limiter` | Global request throttling [internal/runner/runner.go:93]() |
| `hostErrors` | `hosterrorscache.CacheInterface` | Cache for skipping unresponsive hosts [internal/runner/runner.go:94]() |
| `inputProvider` | `provider.InputProvider` | Target management and iteration [internal/runner/runner.go:98]() |
| `dastServer` | `*server.DASTServer` | Server for receiving external traffic [internal/runner/runner.go:110]() |

**Sources**: [internal/runner/runner.go:83-111]()

---

## Initialization Flow

### High-Level Initialization Sequence

```mermaid
flowchart TD
    Start["runner.New(options)"] --> HealthCheck{"options.HealthCheck?"}
    HealthCheck -->|Yes| DoHealthCheck["DoHealthCheck()<br/>Exit"]
    HealthCheck -->|No| VersionCheck["Version and Template Update Check"]
    
    VersionCheck --> ParseOptions["Parse and Configure Options"]
    ParseOptions --> InitParser["Initialize Template Parser"]
    InitParser --> InitBrowser{"options.Headless?"}
    
    InitBrowser -->|Yes| CreateBrowser["engine.New()<br/>Create Browser"]
    InitBrowser -->|No| CreateCatalog
    CreateBrowser --> CreateCatalog["disk.NewCatalog()<br/>Template Discovery"]
    
    CreateCatalog --> InitReporting["reporting.New()<br/>Issue Tracker Client"]
    InitReporting --> SetupOutput["output.NewStandardWriter()<br/>Result Writer"]
    SetupOutput --> SetupPDCP["setupPDCPUpload()<br/>Cloud Upload Proxy"]
    
    SetupPDCP --> CreateProgress["progress.NewStatsTicker()<br/>Progress Tracking"]
    CreateProgress --> CreateProject{"options.Project?"}
    
    CreateProject -->|Yes| InitProject["projectfile.New()<br/>State Persistence"]
    CreateProject -->|No| LoadResume
    InitProject --> LoadResume{"options.ShouldLoadResume()?"}
    
    LoadResume -->|Yes| ReadResume["Read Resume Config<br/>from JSON"]
    LoadResume -->|No| InitDASTStats
    ReadResume --> InitDASTStats{"options.DASTReport<br/>|| options.DASTServer?"}
    
    InitDASTStats -->|Yes| CreateFuzzStats["fuzzStats.NewTracker()<br/>DAST Statistics"]
    InitDASTStats -->|No| InitInteractsh
    CreateFuzzStats --> InitInteractsh["interactsh.New()<br/>OAST Client"]
    
    InitInteractsh --> InitRateLimit["utils.GetRateLimiter()<br/>Rate Limiting"]
    InitRateLimit --> CreateTmpDir["os.MkdirTemp()<br/>Temporary Directory"]
    CreateTmpDir --> InitInputProvider["provider.NewInputProvider()<br/>Target Management"]
    InitInputProvider --> Return["Return *Runner"]
```

**Sources**: [internal/runner/runner.go:114-400]()

### Key Initialization Steps

#### 1. Version and Template Management
Before execution, the Runner performs update checks via `installer.TemplateManager` [internal/runner/runner.go:126-169](). This includes Nuclei version checks [internal/runner/runner.go:131](), fresh template installation [internal/runner/runner.go:149](), and updating outdated templates [internal/runner/runner.go:152]().

#### 2. Parser Initialization
The template parser is initialized to handle YAML structure and validation [internal/runner/runner.go:171-181](). If `options.Validate` is set, the parser performs schema validation [internal/runner/runner.go:182]().

#### 3. Dynamic Auth Setup
If `options.SecretsFile` is provided, the runner initializes a dynamic auth template store [internal/runner/lazy.go:31-65](). It creates a `LazyFetchSecret` callback that executes auth-templates on-demand to extract secrets (e.g., tokens) before the main scan [internal/runner/lazy.go:68-151]().

**Sources**: [internal/runner/runner.go:126-181](), [internal/runner/lazy.go:31-151]()

---

## Execution Flow

### RunEnumeration Overview

The `RunEnumeration` method [internal/runner/runner.go:492-893]() orchestrates the complete scanning workflow.

```mermaid
flowchart TD
    Start["runner.RunEnumeration()"] --> CheckMode{"Mode Selection"}
    
    CheckMode -->|"options.DASTServer"| DASTMode["Start DAST Server<br/>server.New()"]
    CheckMode -->|"Standard Scan"| PrepareTemplates["Prepare Template List"]
    
    DASTMode --> Listen["dastServer.Start()<br/>Listen for HTTP Requests"]
    
    PrepareTemplates --> NewTemplates{"options.NewTemplates?"}
    NewTemplates -->|Yes| AddNewTemplates["config.GetNewAdditions()<br/>Add Recent Templates"]
    NewTemplates -->|No| VersionTemplates
    AddNewTemplates --> VersionTemplates{"options.NewTemplatesWithVersion?"}
    
    VersionTemplates -->|Yes| AddVersionTemplates["installer.GetNewTemplatesInVersions()<br/>Add Version Templates"]
    VersionTemplates -->|No| ExcludeIgnored
    AddVersionTemplates --> ExcludeIgnored["Read Ignore File<br/>Exclude Tags/Files"]
    
    ExcludeIgnored --> InitFuzzCache["frequency.New()<br/>Fuzzing Frequency Cache"]
    InitFuzzCache --> CreateExecOpts["Create ExecutorOptions<br/>protocols.ExecutorOptions"]
    
    CreateExecOpts --> CheckSecrets{"len(options.SecretsFile) > 0?"}
    CheckSecrets -->|Yes| LoadAuth["GetAuthTmplStore()<br/>authprovider.NewAuthProvider()"]
    CheckSecrets -->|No| CheckHostErrors
    LoadAuth --> CheckHostErrors{"options.ShouldUseHostError()?"}
    
    CheckHostErrors -->|Yes| InitHostErrors["hosterrorscache.New()<br/>Track Host Errors"]
    CheckHostErrors -->|No| InitProtocols
    InitHostErrors --> InitProtocols["protocolinit.Init()<br/>protocolstate.Init()"]
    
    InitProtocols --> LoadTemplates["Template Loading<br/>store.Load()"]
    LoadTemplates --> CheckUncover{"options.Uncover?"}
    
    CheckUncover -->|Yes| UncoverScan["uncover.GetTargetsFromUncover()<br/>Query Search Engines"]
    CheckUncover -->|No| CheckAutomaticScan
    UncoverScan --> CheckAutomaticScan{"options.AutomaticScan?"}
    
    CheckAutomaticScan -->|Yes| SmartWorkflow["automaticscan.New()<br/>Wappalyzer Detection"]
    CheckAutomaticScan -->|No| StandardExec["Engine.Execute()<br/>Standard Execution"]
    
    SmartWorkflow --> DisplayStats["Display Statistics"]
    StandardExec --> DisplayStats
    DisplayStats --> Return["Return Error or nil"]
```

**Sources**: [internal/runner/runner.go:492-893](), [pkg/protocols/common/automaticscan/automaticscan.go:68-119]()

### Automatic Scan Flow
When `-as` (Automatic Scan) is enabled, Nuclei uses `automaticscan.Service` [pkg/protocols/common/automaticscan/automaticscan.go:53-65](). It performs:
1. **Fingerprinting**: Uses Wappalyzer and technology detection templates to identify tech stacks [pkg/protocols/common/automaticscan/automaticscan.go:148-154]().
2. **Dynamic Template Loading**: Maps identified technologies to tags and loads matching templates from the catalog [pkg/protocols/common/automaticscan/automaticscan.go:180-184]().
3. **Targeted Execution**: Executes only the relevant templates against the identified target [pkg/protocols/common/automaticscan/automaticscan.go:191]().

**Sources**: [pkg/protocols/common/automaticscan/automaticscan.go:127-193]()

### Execution Core Logic
Templates are executed against targets using `executeTemplateWithTargets` [pkg/core/executors.go:50-183](). This method:
1. **Concurrency Management**: Uses a `workPool` to manage worker goroutines [pkg/core/executors.go:51-55]().
2. **Scan Resumption**: Checks `ResumeCfg` to skip already processed targets [pkg/core/executors.go:130-144]().
3. **Resilience**: Checks `HostErrorsCache` to skip unresponsive hosts [pkg/core/executors.go:151-169]().

**Sources**: [pkg/core/executors.go:50-183]()

---

## Scan Resumption

The `ResumeCfg` and `ResumeInfo` structs track scan progress to allow resuming interrupted sessions.

```mermaid
classDiagram
    class ResumeCfg {
        +Map ResumeFrom
        +Map Current
        +Lock sync.RWMutex
        +Clone()
        +Compile()
    }
    class ResumeInfo {
        +Bool Completed
        +Map InFlight
        +Uint32 SkipUnder
        +Uint32 DoAbove
        +IsCompleted()
        +GetSkipUnder()
    }
    ResumeCfg "1" *-- "many" ResumeInfo : tracks
```

- **Compile**: Before resuming, `Compile()` calculates `SkipUnder` (minimum in-flight index) and `DoAbove` (maximum in-flight index) to define the sliding window of targets to repeat [pkg/types/resume.go:123-149]().
- **Tracking**: During execution, the engine updates `InFlight` map for every target processed [pkg/core/executors.go:146-149]().

**Sources**: [pkg/types/resume.go:23-149](), [pkg/core/executors.go:65-85]()

---

## Cleanup and Shutdown

The `Close` method [internal/runner/runner.go:410-450]() ensures all resources are released:

1. **Flush Output**: Closes `output.Writer` to ensure all findings are saved [internal/runner/runner.go:422]().
2. **Stop Networking**: Shuts down dialers and connection pools via `protocolinit.Close()` [internal/runner/runner.go:434]().
3. **Terminate Browser**: Closes the headless Chromium instance [internal/runner/runner.go:442]().
4. **Clean Tmp**: Removes the `tmpDir` used for temporary storage [internal/runner/runner.go:446]().

**Sources**: [internal/runner/runner.go:410-450]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [internal/runner/options_test.go](internal/runner/options_test.go)
- [internal/runner/preflight_portscan.go](internal/runner/preflight_portscan.go)
- [lib/tests/sdk_test.go](lib/tests/sdk_test.go)
- [pkg/catalog/config/nucleiconfig.go](pkg/catalog/config/nucleiconfig.go)
- [pkg/catalog/config/nucleiconfig_test.go](pkg/catalog/config/nucleiconfig_test.go)
- [pkg/catalog/config/template.go](pkg/catalog/config/template.go)
- [pkg/catalog/config/template_test.go](pkg/catalog/config/template_test.go)
- [pkg/catalog/disk/find_test.go](pkg/catalog/disk/find_test.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/external/customtemplates/azure_blob.go](pkg/external/customtemplates/azure_blob.go)
- [pkg/external/customtemplates/azure_blob_test.go](pkg/external/customtemplates/azure_blob_test.go)
- [pkg/external/customtemplates/gitlab.go](pkg/external/customtemplates/gitlab.go)
- [pkg/external/customtemplates/gitlab_test.go](pkg/external/customtemplates/gitlab_test.go)
- [pkg/external/customtemplates/s3.go](pkg/external/customtemplates/s3.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/template.go](pkg/installer/template.go)
- [pkg/installer/template_test.go](pkg/installer/template_test.go)
- [pkg/installer/update_lock.go](pkg/installer/update_lock.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/installer/zipslip_unix_test.go](pkg/installer/zipslip_unix_test.go)
- [pkg/js/devtools/tsgen/parser.go](pkg/js/devtools/tsgen/parser.go)
- [pkg/types/resume.go](pkg/types/resume.go)

</details>



The Configuration System in Nuclei manages two distinct but related configuration domains:

1.  **Global Configuration** (`config.DefaultConfig`): Persistent settings for template directories, versions, and Nuclei-wide behavior.
2.  **Runtime Configuration** (`types.Options`): Per-execution settings from CLI flags, config files, and environment variables.

## Configuration Architecture Overview

The following diagram illustrates the flow from persistent storage and user input into the internal configuration structures.

**Configuration Data Flow**
```mermaid
graph TB
    subgraph "Persistent_Configuration"
        DefaultConfig["config.DefaultConfig<br/>Global Singleton"]
        ConfigFile1[".templates-config.json<br/>~/.config/nuclei/"]
        TemplatesDir["TemplatesDirectory<br/>~/.config/nuclei/nuclei-templates/"]
        VersionInfo["TemplateVersion<br/>LatestNucleiVersion"]
    end
    
    subgraph "Runtime_Configuration_Sources"
        CLIFlags["CLI Flags<br/>cmd/nuclei/main.go"]
        YAMLConfig["config.yaml<br/>~/.config/nuclei/"]
        EnvVars["Environment Variables<br/>NUCLEI_*"]
        Defaults["Hardcoded Defaults<br/>types.Options{}"]
    end
    
    subgraph "Configuration_Processing"
        FlagSet["goflags.FlagSet"]
        ParseOpts["runner.ParseOptions()"]
        ValidateOpts["runner.ValidateOptions()"]
        Options["types.Options<br/>Runtime Config Hub"]
    end
    
    DefaultConfig --> ConfigFile1
    DefaultConfig --> TemplatesDir
    DefaultConfig --> VersionInfo
    
    CLIFlags --> FlagSet
    YAMLConfig --> FlagSet
    EnvVars --> ParseOpts
    Defaults --> Options
    
    FlagSet --> ParseOpts
    ParseOpts --> ValidateOpts
    ValidateOpts --> Options
    
    DefaultConfig -.->|"Used by"| Options
    Options -.->|"Can update"| DefaultConfig
```
**Sources:** [pkg/catalog/config/nucleiconfig.go:25-57](), [pkg/catalog/config/template.go:146-181]()

---

## DefaultConfig: Global Configuration Singleton

The `config.DefaultConfig` singleton manages persistent Nuclei configuration that survives across executions. It is initialized and stored in the user's config directory (typically `~/.config/nuclei/`).

### DefaultConfig Structure
The `Config` struct centralizes all global paths and version metadata.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `TemplatesDirectory` | `string` | Primary template directory (default: `nuclei-templates` in config dir) |
| `CustomS3TemplatesDirectory` | `string` | Absolute path to S3 custom templates |
| `CustomGitHubTemplatesDirectory` | `string` | Absolute path to GitHub custom templates |
| `CustomGitLabTemplatesDirectory` | `string` | Absolute path to GitLab custom templates |
| `CustomAzureTemplatesDirectory` | `string` | Absolute path to Azure custom templates |
| `TemplateVersion` | `string` | Current installed template version |
| `LatestNucleiVersion` | `string` | Latest Nuclei version from version check API |
| `LatestNucleiTemplatesVersion` | `string` | Latest templates version from version check API |
| `NucleiIgnoreHash` | `string` | Hash of current `.nuclei-ignore` file |

**Sources:** [pkg/catalog/config/nucleiconfig.go:27-58]()

### DefaultConfig Methods
The singleton provides several helper methods to interact with the filesystem and update state:

*   `GetTemplateDir()`: Returns the absolute path to the templates directory [pkg/catalog/config/nucleiconfig.go:108-111]().
*   `NeedsTemplateUpdate()`: Returns `true` if the local `TemplateVersion` is empty, older than `LatestNucleiTemplatesVersion`, or the directory is missing [pkg/catalog/config/nucleiconfig.go:128-132]().
*   `UpdateNucleiIgnoreHash()`: Calculates the MD5 sum of the ignore file and updates the config [pkg/catalog/config/nucleiconfig.go:142-155]().
*   `IsCustomTemplate(path)`: Determines if a template resides in any of the predefined custom template directories (S3, GitHub, etc.) or outside the main `TemplatesDirectory` [pkg/catalog/config/nucleiconfig.go:66-83]().

---

## Template Directory and Indexing

Nuclei organizes templates hierarchically. To avoid expensive recursive directory walks during execution, it maintains a CSV-based index file named `.templates-index`.

### Template Indexing Logic
The `GetNucleiTemplatesIndex()` function builds a map of `template-id` to `template-file-path`.

**Indexing Flow**
```mermaid
graph TD
    Start["GetNucleiTemplatesIndex()"] --> CheckIndex["FileExists(.templates-index)?"]
    CheckIndex -- "Yes" --> ReadCSV["Read CSV records"]
    ReadCSV --> ValidatePaths["Validate file exists on disk"]
    ValidatePaths --> ReturnMap["Return map[id]path"]
    
    CheckIndex -- "No" --> WalkDir["filepath.WalkDir(TemplatesDirectory)"]
    WalkDir --> Filter["IsTemplateWithRoot()?"]
    Filter -- "Yes" --> GetID["getTemplateID(path)"]
    GetID --> UpdateIndex["Add to map"]
    UpdateIndex --> Loop["Continue Walk"]
    Loop --> ReturnMap
```
**Sources:** [pkg/catalog/config/template.go:146-202](), [pkg/catalog/config/template.go:76-114]()

### Template Identification Rules
The system uses `IsTemplateWithRoot` to filter files. It excludes:
*   Known config files: `cves.json`, `contributors.json`, `TEMPLATES-STATS.json` [pkg/catalog/config/template.go:17-19]().
*   Misc directories: `.git`, `.github`, `helpers` [pkg/catalog/config/template.go:18-19]().
*   Non-supported extensions: Only `.yaml` and `.json` are accepted [pkg/catalog/config/template.go:50-60]().

---

## Version Management and Updates

Nuclei implements an automated update system for templates via the `TemplateManager`.

### Update Orchestration
The `TemplateManager` handles the lifecycle of the template repository, including fresh installs and incremental updates.

| Function | Logic |
| :--- | :--- |
| `FreshInstallIfNotExists` | Installs templates if the directory is missing [pkg/installer/template.go:79-91](). |
| `UpdateIfOutdated` | Checks `NeedsTemplateUpdate()`. If PDTM API data is unavailable, it verifies against GitHub API [pkg/installer/template.go:94-124](). |
| `cleanupOrphanedTemplates` | Removes local files that are no longer present in the latest release [pkg/installer/template.go:185-187](). |
| `regenerateTemplateMetadata` | Regenerates the index and checksums after a cleanup [pkg/installer/template.go:192-197](). |

**Sources:** [pkg/installer/template.go:71-203]()

### Version Check API (PDTM)
Nuclei uses the ProjectDiscovery Tool Manager (PDTM) API to check for updates.
*   **Endpoints**: `https://api.pdtm.sh/api/v1/tools/nuclei` [pkg/installer/versioncheck.go:17]().
*   **Data Handling**: Responses are unmarshaled into `PdtmAPIResponse` and written to the local config via `WriteVersionCheckData` [pkg/installer/versioncheck.go:26-32](), [pkg/installer/versioncheck.go:85-121]().

---

## Scan Progression and Resume System

Nuclei supports resuming interrupted scans by tracking the state of each template-target pair.

### Resume Configuration (`ResumeCfg`)
The `ResumeCfg` struct tracks which templates have been completed and which targets are currently "in-flight".

**Resume State Diagram**
```mermaid
graph LR
    subgraph "ResumeCfg"
        ResumeFrom["ResumeFrom (Loaded from File)"]
        Current["Current (Active Session)"]
    end
    
    subgraph "ResumeInfo"
        Completed["Completed (bool)"]
        InFlight["InFlight (map[uint32]struct{})"]
        SkipUnder["SkipUnder (min index)"]
        DoAbove["DoAbove (max index)"]
    end

    ResumeFrom --> ResumeInfo
    Current --> ResumeInfo
```
**Sources:** [pkg/types/resume.go:23-36]()

### Execution Logic with Resume
During execution in `executeTemplateWithTargets`, the engine checks the `ResumeInfo` to skip already processed targets or repeat failed ones [pkg/core/executors.go:128-144]().

1.  **Skip Completed**: If `IsCompleted()` is true, the template is skipped [pkg/core/executors.go:131-134]().
2.  **Sliding Window**: Uses `GetSkipUnder()` and `GetDoAbove()` to determine if a target index falls within the interrupted execution window [pkg/core/executors.go:134-144]().

**Sources:** [pkg/core/executors.go:65-183](), [pkg/types/resume.go:38-69]()

---

## Speed and Concurrency Control

Configuration of execution speed is handled dynamically through `Options` and reflected in the `WorkPool`.

### Dynamic Adjustment
The engine supports real-time updates to concurrency settings. Functions like `wp.RefreshWithConfig(e.GetWorkPoolConfig())` allow the engine to adjust its internal worker pools if `Options.BulkSize` or `Options.TemplateThreads` are changed during runtime [pkg/core/execute_options.go:125-125]().

**Concurrency Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RateLimit["Rate Limit (req/s)"]
        TThreads["Template Concurrency"]
        HThreads["Host Concurrency"]
    end

    subgraph "Code Entity Space"
        OptRate["Options.RateLimit"]
        OptTemp["Options.TemplateThreads"]
        OptBulk["Options.BulkSize"]
        Limiter["executerOpts.RateLimiter"]
        PoolDefault["WorkPool.Default"]
        PoolInput["WorkPool.InputPool"]
    end

    RateLimit --> OptRate --> Limiter
    TThreads --> OptTemp --> PoolDefault
    HThreads --> OptBulk --> PoolInput
```
**Sources:** [pkg/core/execute_options.go:108-145](), [examples/with_speed_control/main.go:70-105]()

---

# Page: Protocol State and Shared Resources

# Protocol State and Shared Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/file.go](pkg/protocols/common/protocolstate/file.go)
- [pkg/protocols/common/protocolstate/headless.go](pkg/protocols/common/protocolstate/headless.go)
- [pkg/protocols/common/protocolstate/memguardian.go](pkg/protocols/common/protocolstate/memguardian.go)
- [pkg/protocols/common/protocolstate/memguardian_test.go](pkg/protocols/common/protocolstate/memguardian_test.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/utils/filepath/doc.go](pkg/utils/filepath/doc.go)
- [pkg/utils/filepath/filepath.go](pkg/utils/filepath/filepath.go)
- [pkg/utils/filepath/filepath_test.go](pkg/utils/filepath/filepath_test.go)

</details>



## Overview

The protocol state and shared resources system manages global network resources, client pools, and state that must be shared across all protocol executions within a single Nuclei scan. This infrastructure ensures efficient connection reuse, consistent network configuration, and proper network policy enforcement.

This page focuses on the `protocolstate` package, `fastdialer` integration, and client pooling mechanisms. For information about how these resources are injected into protocol executors, see [ExecutorOptions and Dependency Injection](#2.4).

**Sources:** [pkg/protocols/common/protocolstate/state.go:1-230]()

---

## Core Concepts

The protocol state system is built around several key entities that manage the lifecycle of network connections and security policies.

| Concept | Description | Implementation |
|---------|-------------|----------------|
| **`dialers` Map** | Global `SyncLockMap` storing `Dialers` instances per execution ID | [pkg/protocols/common/protocolstate/state.go:24-29]() |
| **`Dialers` Struct** | Container for `Fastdialer`, `NetworkPolicy`, and `HTTPClientPool` | [pkg/protocols/common/protocolstate/dialers.go:12-25]() |
| **`fastdialer`** | High-performance dialer with DNS caching and protocol fallback | [pkg/protocols/common/protocolstate/state.go:194-197]() |
| **`NetworkPolicy`** | Enforcer for IP/Host denylists and local network restrictions | [pkg/protocols/common/protocolstate/state.go:201-206]() |
| **`HTTPPool`** | Two-level cache for `retryablehttp.Client` and shared transports | [pkg/protocols/common/protocolstate/state.go:212-212]() |

### Code Entity Space Mapping

The following diagram bridges the natural language concepts to the specific code entities used in the implementation.

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Global State [pkg/protocols/common/protocolstate/state.go]"
        DialersMap["dialers map<br/>SyncLockMap[string, *Dialers]"]
    end
    
    subgraph "Per-Execution Resources [pkg/protocols/common/protocolstate/dialers.go]"
        DialersStruct["Dialers struct"]
        FD["Fastdialer: *fastdialer.Dialer"]
        NP["NetworkPolicy: *networkpolicy.NetworkPolicy"]
        HP["HTTPClientPool: *HTTPPool"]
    end
    
    subgraph "Initialization Logic [pkg/protocols/common/protocolinit/init.go]"
        InitFunc["Init(options *types.Options)"]
        StateInit["protocolstate.Init(options)"]
        DNSInit["dnsclientpool.Init(options)"]
    end
    
    InitFunc --> StateInit
    InitFunc --> DNSInit
    StateInit --> DialersMap
    DialersMap --> |"executionId"| DialersStruct
    DialersStruct --> FD
    DialersStruct --> NP
    DialersStruct --> HP
```

**Sources:** [pkg/protocols/common/protocolstate/state.go:22-45](), [pkg/protocols/common/protocolinit/init.go:15-35]()

---

## The Dialers Structure

The `Dialers` struct is the central container for all shared network resources for a specific execution ID.

### Fastdialer
The `Fastdialer` ([github.com/projectdiscovery/fastdialer]()) provides low-level network dialing with:
- **DNS Resolution**: Configurable `InternalResolversList` and optional system resolver fallback [pkg/protocols/common/protocolstate/state.go:177-183]().
- **TLS Fallback**: Automatic fallback to `ztls` when standard TLS related errors occur [pkg/protocols/common/protocolstate/state.go:194]().
- **Dial History**: Tracking to retrieve the actual IP address of a host, which is essential for JavaScript protocol libraries [pkg/protocols/common/protocolstate/state.go:187-192]().

### Network Policy Enforcement
The `NetworkPolicy` (via `github.com/projectdiscovery/networkpolicy`) restricts access to sensitive infrastructure.
- **Denylists**: Supports ASN-based blocking via `expand.ASN()` and CIDR ranges [pkg/protocols/common/protocolstate/state.go:97-105]().
- **Local Access**: Restricts local network access by appending `DefaultIPv4DenylistRanges` and `DefaultIPv6DenylistRanges` if `RestrictLocalNetworkAccess` is enabled [pkg/protocols/common/protocolstate/state.go:107-110]().
- **Headless Validation**: Headless requests are intercepted and validated against these policies via `ValidateNFailRequest` [pkg/protocols/common/protocolstate/headless.go:48-64]().

### HTTP Client Pool
Nuclei uses a specialized pool to manage `retryablehttp.Client` instances.
- **Connection Reuse**: Tracks connection reuse globally and per-host via `httptrace` [pkg/protocols/http/httpclientpool/clientpool.go:116-139]().
- **Idle Eviction**: Per-host HTTP clients and transports are evicted after 90 seconds of inactivity (checked every 30 seconds) [pkg/protocols/common/protocolstate/state.go:208-212]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:90-221](), [pkg/protocols/http/httpclientpool/clientpool.go:33-139](), [pkg/protocols/common/protocolstate/headless.go:98-152]()

---

## Initialization and Client Pooling

The protocol state is initialized once per execution ID through `protocolinit.Init()`.

**Client Pool Initialization Flow**
```mermaid
sequenceDiagram
    participant Runner
    participant Init as protocolinit.Init
    participant State as protocolstate.Init
    participant FD as fastdialer.NewDialer
    participant HP as HTTPPool

    Runner->>Init: Init(options)
    Init->>State: Init(options)
    State->>State: initDialers(options)
    State->>FD: NewDialer(opts)
    Note right of State: Configures DNS, Proxy, and NetworkPolicy
    
    State->>HP: NewHTTPPool(90s, 30s)
    Init->>Init: dnsclientpool.Init(options)
    Init->>Init: networkclientpool.Init(options)
    
    Runner-->>State: GetDialers(ctx)
```

### Source IP and Interface Binding
Nuclei allows binding outgoing requests to specific source IPs or network interfaces.
- If `SourceIP` is provided, `protocolstate` validates association with the interface using `isIpAssociatedWithInterface()` [pkg/protocols/common/protocolstate/state.go:117-130]().
- If only `Interface` is provided, it retrieves the IP via `interfaceAddress()` and binds the `net.Dialer.LocalAddr` [pkg/protocols/common/protocolstate/state.go:145-154]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:116-155](), [pkg/protocols/common/protocolinit/init.go:15-35]()

---

## Resource Sharing and Lifecycle

### Shared Resource Persistence
Resources like `Fastdialer` and `HTTPClientPool` are stored in the global `dialers` map keyed by `ExecutionId`. This allows multiple protocol executors (HTTP, DNS, Network) to share the same underlying connection pools and DNS cache [pkg/protocols/common/protocolstate/state.go:24-38]().

### Local File Access (LFA)
The system enforces sandboxing for file-based operations.
- **`NormalizePath`**: Ensures paths are within the `nuclei-templates` directory unless `-lfa` is enabled [pkg/protocols/common/protocolstate/file.go:61-82]().
- **Hard Link Protection**: Rejects hard-linked regular files to prevent inode aliasing outside the templates directory [pkg/protocols/common/protocolstate/file.go:76-79]().

### Memory Management (MemGuardian)
The `MemGuardian` monitors system memory pressure and adjusts resource usage.
- **Thread Reduction**: If memory is low, `GuardThreadsOrDefault()` reduces the effective thread count [pkg/protocols/common/protocolstate/memguardian.go:78-89]().
- **Buffer Scaling**: `GlobalGuardBytesBufferAlloc()` reduces the size of the global `bytes.Buffer` pool managed by `httputil` [pkg/protocols/common/protocolstate/memguardian.go:92-106]().

**Sources:** [pkg/protocols/common/protocolstate/file.go:12-82](), [pkg/protocols/common/protocolstate/memguardian.go:22-106](), [pkg/protocols/common/protocolstate/state.go:57-87]()

---

## Protocol Specific Overrides

### MySQL Dialing
Nuclei registers a custom dialer for MySQL under the name `nucleitcp`. This ensures that even when using standard Go database drivers, the traffic follows the scanner's `Fastdialer` and `NetworkPolicy` [pkg/protocols/common/protocolstate/state.go:225-230]().

### Headless Security
The headless protocol uses `ValidateNFailRequest` to intercept browser requests. It blocks forbidden schemes like `file:` (if LFA is disabled), `ftp:`, and `chrome:` [pkg/protocols/common/protocolstate/headless.go:48-64]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:225-230](), [pkg/protocols/common/protocolstate/headless.go:48-73]()

---

# Page: ExecutorOptions and Dependency Injection

# ExecutorOptions and Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/common/expressions/expressions.go](pkg/protocols/common/expressions/expressions.go)
- [pkg/protocols/common/expressions/expressions_test.go](pkg/protocols/common/expressions/expressions_test.go)
- [pkg/protocols/common/expressions/variables.go](pkg/protocols/common/expressions/variables.go)
- [pkg/protocols/common/expressions/variables_test.go](pkg/protocols/common/expressions/variables_test.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/types/resume.go](pkg/types/resume.go)

</details>



This document describes the `ExecutorOptions` struct and its role as the primary dependency injection mechanism in Nuclei. `ExecutorOptions` provides protocol executors with access to shared resources, configuration, and services required during template execution.

For information about the Runner that creates ExecutorOptions, see [Runner and Execution Flow](). For details on protocol state and shared network resources, see [Protocol State and Shared Resources]().

---

## Overview

The `ExecutorOptions` struct serves as a dependency container that is created during the initialization phase (typically within the `Runner` or `NucleiEngine`) and passed to all protocol executors. It implements a constructor injection pattern, providing protocol handlers with everything they need to execute templates without tight coupling to the runner implementation.

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/protocols/protocols.go:49-58]()

---

## ExecutorOptions Structure

The `ExecutorOptions` struct is defined in the `protocols` package and contains approximately 40+ fields organized into several functional categories.

### Core Components

Title: ExecutorOptions Dependency Graph
```mermaid
graph TB
    ["ExecutorOptions [protocols.ExecutorOptions]"] --> ["Template Context"]
    ["ExecutorOptions [protocols.ExecutorOptions]"] --> ["Output & Reporting"]
    ["ExecutorOptions [protocols.ExecutorOptions]"] --> ["Shared Services"]
    ["ExecutorOptions [protocols.ExecutorOptions]"] --> ["Configuration"]
    ["ExecutorOptions [protocols.ExecutorOptions]"] --> ["Execution Control"]
    
    subgraph "Template Context"
        ["TemplateID [string]"]
        ["TemplatePath [string]"]
        ["TemplateInfo [model.Info]"]
        ["RawTemplate [[]byte]"]
        ["Parser [parser.Parser]"]
    end
    
    subgraph "Output & Reporting"
        ["Output [output.Writer]"]
        ["Progress [progress.Progress]"]
        ["IssuesClient [reporting.Client]"]
        ["Logger [*gologger.Logger]"]
    end
    
    subgraph "Shared Services"
        ["Catalog [catalog.Catalog]"]
        ["Interactsh [*interactsh.Client]"]
        ["Browser [*engine.Browser]"]
        ["RateLimiter [*ratelimit.Limiter]"]
        ["AuthProvider [authprovider.AuthProvider]"]
        ["JsCompiler [*compiler.Compiler]"]
    end
    
    subgraph "Configuration"
        ["Options [*types.Options]"]
        ["Variables [variables.Variable]"]
        ["Constants [map[string]interface{}]"]
        ["StopAtFirstMatch [bool]"]
    end
    
    subgraph "Execution Control"
        ["HostErrorsCache [hosterrorscache.CacheInterface]"]
        ["ExcludeMatchers [*excludematchers.ExcludeMatchers]"]
        ["GlobalMatchers [*globalmatchers.Storage]"]
        ["ResumeCfg [*types.ResumeCfg]"]
    end
```

**Sources:** [pkg/protocols/protocols.go:72-160]()

### Field Categories

| Category | Fields | Purpose |
|----------|--------|---------|
| **Template Metadata** | `TemplateID`, `TemplatePath`, `TemplateInfo`, `TemplateVerifier`, `RawTemplate` | Identity and metadata for the template being executed. |
| **I/O & Reporting** | `Output`, `Progress`, `IssuesClient`, `Logger` | Output writing, progress tracking, issue reporting, logging. |
| **Shared Services** | `Catalog`, `Interactsh`, `Browser`, `RateLimiter`, `AuthProvider`, `JsCompiler` | Singleton services shared across all executions. |
| **Configuration** | `Options`, `Variables`, `Constants`, `Colorizer` | Runtime configuration and template variables. |
| **Execution Control** | `HostErrorsCache`, `ExcludeMatchers`, `GlobalMatchers`, `ResumeCfg`, `StopAtFirstMatch` | Control flow, filtering, error handling, and resume capability. |
| **Utility Services** | `ProjectFile`, `InputHelper`, `TemporaryDirectory`, `FuzzParamsFrequency`, `Parser` | Helper utilities for various operations. |

**Sources:** [pkg/protocols/protocols.go:72-160]()

---

## Dependency Creation Flow

The `ExecutorOptions` instance is created and populated before template loading begins. It is then passed to every `Executer` during its `Compile()` phase to ensure every loaded template has the correct dependencies.

Title: Runner to ExecutorOptions Flow
```mermaid
sequenceDiagram
    participant Runner as "internal/runner/runner.go [Runner]"
    participant ExecOpts as "pkg/protocols/protocols.go [ExecutorOptions]"
    participant Template as "pkg/templates/templates.go [Template]"
    participant Protocol as "Protocol Executors (HTTP/JS/Code)"
    
    Note over Runner: Initialize shared resources<br/>(Output, Interactsh, Browser)
    
    Runner->>ExecOpts: Initialize ExecutorOptions
    Note over ExecOpts: Inject dependencies:<br/>Output, Catalog, Interactsh,<br/>Browser, RateLimiter
    
    Runner->>Template: Compile(executerOpts)
    Template->>Protocol: Compile(executerOpts)
    
    Note over Protocol: Protocol stores ExecOpts pointer
    Protocol->>ExecOpts: Access Output.Write()
    Protocol->>ExecOpts: Access RateLimiter.Take()
```

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/protocols/javascript/js.go:104-105](), [pkg/protocols/code/code.go:86-87]()

---

## Shared Resources Architecture

Several resources in `ExecutorOptions` are shared singletons that must be thread-safe and reusable across all protocol executions.

Title: Resource Sharing via ExecutorOptions
```mermaid
graph TB
    subgraph "Global Singleton Resources"
        ["StandardWriter [pkg/output/output.go]"]
        ["Interactsh Client [pkg/protocols/common/interactsh/interactsh.go]"]
        ["Browser [pkg/protocols/headless/engine/engine.go]"]
        ["RateLimiter [github.com/projectdiscovery/ratelimit]"]
        ["JsCompiler [pkg/js/compiler/compiler.go]"]
    end
    
    subgraph "ExecutorOptions Container"
        ["ExecutorOptions [pkg/protocols/protocols.go]"]
    end
    
    subgraph "Protocol Executors"
        ["HTTP Executor"]
        ["Javascript Executor"]
        ["Code Executor"]
    end
    
    ["StandardWriter [pkg/output/output.go]"] --> ["ExecutorOptions [pkg/protocols/protocols.go]"]
    ["Interactsh Client [pkg/protocols/common/interactsh/interactsh.go]"] --> ["ExecutorOptions [pkg/protocols/protocols.go]"]
    ["Browser [pkg/protocols/headless/engine/engine.go]"] --> ["ExecutorOptions [pkg/protocols/protocols.go]"]
    ["RateLimiter [github.com/projectdiscovery/ratelimit]"] --> ["ExecutorOptions [pkg/protocols/protocols.go]"]
    ["JsCompiler [pkg/js/compiler/compiler.go]"] --> ["ExecutorOptions [pkg/protocols/protocols.go]"]
    
    ["ExecutorOptions [pkg/protocols/protocols.go]"] --> ["HTTP Executor"]
    ["ExecutorOptions [pkg/protocols/protocols.go]"] --> ["Javascript Executor"]
    ["ExecutorOptions [pkg/protocols/protocols.go]"] --> ["Code Executor"]
    
    ["Javascript Executor"] -.->|Compile/Execute JS| ["JsCompiler [pkg/js/compiler/compiler.go]"]
    ["HTTP Executor"] -.->|Acquire token| ["RateLimiter [github.com/projectdiscovery/ratelimit]"]
    ["Code Executor"] -.->|Write result| ["StandardWriter [pkg/output/output.go]"]
```

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/protocols/javascript/js.go:104-105](), [pkg/protocols/code/code.go:86-87]()

### Key Shared Resources

#### Output Writer
- **Type:** `output.Writer`
- **Lifecycle:** Created in the runner, used by all executors to report matches or failures. [pkg/protocols/protocols.go:90]()
- **Access Pattern:** Protocols call `options.Output.Write(event)` after a successful match.

#### Interactsh Client
- **Type:** `*interactsh.Client`
- **Lifecycle:** Managed globally; injected into `ExecutorOptions`. [pkg/protocols/protocols.go:106]()
- **Access Pattern:** Protocols generate OOB URLs via `Interactsh.URL()` and poll for interactions.

#### Rate Limiter
- **Type:** `*ratelimit.Limiter`
- **Thread-Safety:** Built-in synchronization via the `ratelimit` package.
- **Access Pattern:** Protocols call `options.RateLimiter.Take()` before making network requests to honor global throughput limits. [pkg/protocols/protocols.go:98]()

#### Host Errors Cache
- **Type:** `hosterrorscache.CacheInterface`
- **Purpose:** Tracks host unresponsiveness to skip dead targets during a scan. [pkg/protocols/protocols.go:108]()
- **Access Pattern:** Checked by the `Engine` before template execution on a target. [pkg/core/executors.go:151-169]()

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/core/executors.go:151-169]()

---

## Usage in Protocol Executors

Protocol executors receive `ExecutorOptions` during the compilation phase and store them to access shared services during runtime.

### Execution Flow with Options

1. **Compilation**: The `Template.Compile()` method calls `Compile(options)` on each protocol request. [pkg/protocols/javascript/js.go:104-105](), [pkg/protocols/code/code.go:86-87]()
2. **Resource Linking**: The protocol request stores the options pointer to access the `RateLimiter`, `Output`, `JsCompiler`, etc.
3. **Execution**: During `Execute()`, the protocol uses the options to enforce constraints and report findings.

**Common Access Patterns:**

| Operation | Code Pattern | Field Used |
|-----------|--------------|------------|
| Rate limiting | `options.RateLimiter.Take()` | `RateLimiter` |
| Result reporting | `options.Output.Write(event)` | `Output` |
| Progress tracking | `options.Progress.IncrementRequests()` | `Progress` |
| JS Execution | `options.JsCompiler.ExecuteWithOptions()` | `JsCompiler` |
| Headless actions | `options.Browser.NewContext()` | `Browser` |
| Resume State | `options.ResumeCfg.Lock()` | `ResumeCfg` |

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/js/compiler/compiler.go:100-142](), [pkg/core/executors.go:65-77]()

---

## Resume and State Management

`ExecutorOptions` carries the `ResumeCfg`, which tracks the progression of a scan. This is critical for large-scale scans that may be interrupted.

- **`ResumeCfg`**: Contains maps of `ResumeInfo` keyed by template ID. [pkg/types/resume.go:23-27]()
- **`ResumeInfo`**: Tracks `Completed` status and `InFlight` request indexes for specific templates. [pkg/types/resume.go:29-36]()
- **Engine Integration**: The `Engine` checks `resumeFromInfo` in `executeTemplateWithTargets` to skip targets already processed in a previous session. [pkg/core/executors.go:65-77](), [pkg/core/executors.go:131-144]()

**Sources:** [pkg/types/resume.go:23-36](), [pkg/core/executors.go:65-77]()

---

## Summary of Dependency Injection

Nuclei uses a **Service Locator** pattern wrapped in a **Constructor Injection** style:

1. **Service Locator**: `ExecutorOptions` holds references to all available services (Catalog, Output, Interactsh, Browser, JsCompiler, etc.).
2. **Injection**: This locator is passed to every `Executer` during its `Compile()` phase. [pkg/protocols/protocols.go:51]()
3. **Isolation**: By using interfaces (e.g., `output.Writer`, `catalog.Catalog`), the executors remain decoupled from specific filesystem or reporting implementations.

**Sources:** [pkg/protocols/protocols.go:72-160](), [pkg/protocols/javascript/js.go:104-105]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_stats.go](pkg/templates/parser_stats.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/stats.go](pkg/templates/stats.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)
- [pkg/templates/templates_utils.go](pkg/templates/templates_utils.go)
- [pkg/templates/workflows.go](pkg/templates/workflows.go)

</details>



The Template System is the core mechanism in Nuclei that defines vulnerability checks through declarative YAML/JSON files. This document covers template structure, lifecycle, parsing, compilation, and validation. For information about template execution strategies and protocol-specific request handling, see [Protocol Handlers](#4). For information about template installation and updates from the nuclei-templates repository, see [Template Management](#3.3).

## Overview

Templates are declarative configuration files that specify what to test and how to test it. Each template contains:

- **Unique identifier** and metadata describing what it detects.
- **One or more protocol requests** (HTTP, DNS, Network, SSL, etc.).
- **Matchers and extractors** to identify vulnerabilities and extract data from responses.
- **Optional variables, constants, and flow control** for complex detection logic.

Templates follow a standardized YAML/JSON schema defined in [nuclei-jsonschema.json:1-1979]() and documented in [SYNTAX-REFERENCE.md:1-4714](). The template system transforms these declarative definitions into executable protocol handlers through a three-phase pipeline: **loading → parsing → compilation**.

Title: Template Processing Pipeline
```mermaid
graph LR
    YAMLFile["YAML Template File"] --> Parser["Parser<br/>pkg/templates/parser.go"]
    Parser --> ParsedTemplate["Parsed Template<br/>templates.Template struct"]
    ParsedTemplate --> Compiler["Compiler<br/>pkg/templates/compile.go"]
    Compiler --> Executer["Protocol Executer<br/>protocols.Executer"]
    Executer --> Execution["Template Execution"]
    
    Cache1["parsedTemplatesCache"] -.cached.-> Parser
    Cache2["compiledTemplatesCache"] -.cached.-> Compiler
```
Sources: [pkg/templates/compile.go:106-173](), [pkg/templates/parser.go:20-36](), [SYNTAX-REFERENCE.md:5-7]()

## Template Structure

### Basic Template Schema

Every template consists of three mandatory sections: `id`, `info`, and at least one protocol request type.

```yaml
id: example-template-id
info:
  name: Example Template Name
  author: pdteam
  severity: high
  description: Template description
  
http:
  - method: GET
    path:
      - "{{BaseURL}}/vulnerable-path"
    matchers:
      - type: word
        words:
          - "vulnerability indicator"
```

The `Template` struct is defined in [pkg/templates/templates.go:36-164]():

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `string` | Unique identifier matching pattern `^([a-zA-Z0-9]+[-_])*[a-zA-Z0-9]+$` [pkg/templates/templates.go:49]() |
| `Info` | `model.Info` | Metadata block with name, author, severity, tags, etc. [pkg/templates/templates.go:54]() |
| `Flow` | `string` | Optional JavaScript code defining execution flow [pkg/templates/templates.go:66]() |
| `RequestsHTTP` | `[]*http.Request` | HTTP protocol requests [pkg/templates/templates.go:72]() |
| `RequestsDNS` | `[]*dns.Request` | DNS protocol requests [pkg/templates/templates.go:84]() |
| `RequestsNetwork` | `[]*network.Request` | TCP/Network protocol requests [pkg/templates/templates.go:95]() |
| `RequestsFile` | `[]*file.Request` | File system protocol requests [pkg/templates/templates.go:89]() |
| `RequestsHeadless` | `[]*headless.Request` | Browser automation requests [pkg/templates/templates.go:105]() |
| `RequestsSSL` | `[]*ssl.Request` | SSL/TLS protocol requests [pkg/templates/templates.go:108]() |
| `RequestsWebsocket` | `[]*websocket.Request` | WebSocket protocol requests [pkg/templates/templates.go:111]() |
| `RequestsWHOIS` | `[]*whois.Request` | WHOIS protocol requests [pkg/templates/templates.go:114]() |
| `RequestsCode` | `[]*code.Request` | Code execution protocol requests [pkg/templates/templates.go:117]() |
| `RequestsJavascript` | `[]*javascript.Request` | JavaScript protocol requests [pkg/templates/templates.go:120]() |
| `Variables` | `variables.Variable` | Template-scoped variables [pkg/templates/templates.go:143]() |
| `Constants` | `map[string]interface{}` | Template-scoped constants [pkg/templates/templates.go:147]() |
| `SelfContained` | `bool` | Marks template as self-contained [pkg/templates/templates.go:129]() |
| `StopAtFirstMatch` | `bool` | Stop execution on first successful match [pkg/templates/templates.go:133]() |

Sources: [pkg/templates/templates.go:36-164](), [SYNTAX-REFERENCE.md:18-364]()

### Info Block Metadata

The `Info` block contains template metadata used for filtering, classification, and reporting:

Title: Info Metadata Structure
```mermaid
graph TD
    Info["model.Info"] --> Name["name: string<br/>Short descriptive name"]
    Info --> Author["author: StringSlice<br/>Template authors"]
    Info --> Severity["severity: Holder<br/>info/low/medium/high/critical"]
    Info --> Tags["tags: StringSlice<br/>Filterable tags"]
    Info --> Description["description: string<br/>Detailed description"]
    Info --> Reference["reference: RawStringSlice<br/>Related URLs"]
    Info --> Classification["classification: Classification<br/>CVE, CWE, CVSS data"]
    Info --> Metadata["metadata: map[string]interface{}<br/>Custom key-value pairs"]
```
Sources: [pkg/templates/templates_doc.go:59-65](), [SYNTAX-REFERENCE.md:49-71]()

## Template Lifecycle

### Loading and Parsing Pipeline

Templates progress through a multi-stage pipeline from raw YAML/JSON files to executable protocol handlers. The `loader.Store` orchestrates the discovery and high-level filtering of templates [pkg/catalog/loader/loader.go:82-112]().

Title: Template Loading Sequence
```mermaid
sequenceDiagram
    participant File as Template File
    participant Parser as templates.Parser
    participant Cache1 as parsedTemplatesCache
    participant Compiler as templates.compile.go
    participant Cache2 as compiledTemplatesCache
    
    File->>Parser: ParseTemplate(path)
    Parser->>Cache1: Check Cache
    
    alt Cache Hit
        Cache1-->>Parser: Return Template
    else Cache Miss
        Parser->>Parser: yamlutil.Unmarshal
        Parser->>Cache1: Store Template
    end
    
    Parser->>Compiler: Parse(path, options)
    Compiler->>Cache2: Check Cache
    
    alt Cache Hit
        Cache2-->>Compiler: Return Compiled Template
    else Cache Miss
        Compiler->>Compiler: ParseTemplateFromReader
        Compiler->>Compiler: updateRequestOptions
        Compiler->>Cache2: Store Compiled Template
    end
```
Sources: [pkg/templates/compile.go:106-204](), [pkg/templates/parser.go:138-199](), [pkg/catalog/loader/loader.go:145-201]()

### Parser Implementation

The `Parser` struct in [pkg/templates/parser.go:20-36]() maintains two separate caches:

- **parsedTemplatesCache**: Stores lightweight parsed structures used for validation and filtering [pkg/templates/parser.go:27]().
- **compiledTemplatesCache**: Stores fully compiled templates with protocol requests and executors [pkg/templates/parser.go:33]().

The parsing logic in [pkg/templates/parser.go:138-199]() handles both YAML and JSON formats. It supports a `NoStrictSyntax` mode which allows unknown fields in the input [pkg/templates/parser.go:174-184]().

### Workflows

Workflows orchestrate the execution of *multiple* template files. They allow for complex chaining where the output of one template triggers a set of sub-templates. The logic for compiling these is found in [pkg/templates/workflows.go:15-22]().

Title: Workflow Recursive Compilation
```mermaid
graph TD
    Workflow["workflows.Workflow"] --> ParseW["parseWorkflow"]
    ParseW --> SubT["Subtemplates"]
    ParseW --> Matchers["Matchers"]
    Matchers --> SubT2["Subtemplates"]
    SubT --> ParseW
    SubT2 --> ParseW
    ParseW --> ExecuterPair["ProtocolExecuterPair"]
```
Sources: [pkg/templates/workflows.go:24-57](), [pkg/templates/templates.go:124-125]()

## Child Pages
- [Template Structure and Syntax](#3.1) — Detailed documentation of every YAML field and JSON schema.
- [Template Loading and Compilation](#3.2) — Deep dive into the `Parser` and `Compiler` internals.
- [Template Management](#3.3) — Documentation for `TemplateManager` and template providers.
- [Variables, Constants, and DSL](#3.5) — Reference for helper functions and expression evaluation.
- [Workflows](#3.6) — Guide to multi-template orchestration.
- [Flow Orchestration](#3.7) — JavaScript-based logic within a single template.

Sources: [pkg/templates/templates.go:1-164](), [pkg/templates/compile.go:1-229](), [pkg/templates/parser.go:1-222](), [pkg/templates/workflows.go:1-148](), [SYNTAX-REFERENCE.md:1-364]()

---

# Page: Template Structure and Syntax

# Template Structure and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [cmd/docgen/docgen.go](cmd/docgen/docgen.go)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/model/types/userAgent/user_agent.go](pkg/model/types/userAgent/user_agent.go)
- [pkg/operators/extractors/extractor_types.go](pkg/operators/extractors/extractor_types.go)
- [pkg/operators/matchers/matchers_types.go](pkg/operators/matchers/matchers_types.go)
- [pkg/protocols/common/generators/attack_types.go](pkg/protocols/common/generators/attack_types.go)
- [pkg/protocols/common/variables/variables.go](pkg/protocols/common/variables/variables.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/headless/engine/action_types.go](pkg/protocols/headless/engine/action_types.go)
- [pkg/protocols/http/http_method_types.go](pkg/protocols/http/http_method_types.go)
- [pkg/protocols/http/signature.go](pkg/protocols/http/signature.go)
- [pkg/protocols/network/network_input_types.go](pkg/protocols/network/network_input_types.go)
- [pkg/templates/clone.go](pkg/templates/clone.go)
- [pkg/templates/clone_test.go](pkg/templates/clone_test.go)
- [pkg/templates/compile_bench_test.go](pkg/templates/compile_bench_test.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)

</details>



This document describes the complete YAML structure of Nuclei templates, including all supported fields, their types, validation rules, and syntax requirements. Templates are the fundamental unit of input to the Nuclei engine, defining vulnerability detection logic through a declarative YAML format.

For information about template loading, compilation, and caching mechanisms, see [Template Loading and Compilation](#3.2). For details on template discovery and version management, see [Template Management](#3.3). For information about matchers, extractors, and operator logic, see [Matchers and Extractors](#3.4).

---

## Template File Format

Nuclei templates are written in YAML format and stored with a `.yaml` or `.yml` extension. Each template file defines a single template or workflow that specifies:

- Identification and metadata (`id`, `info`) [[pkg/templates/templates_doc.go:52-65]()]
- Execution flow orchestration (`flow`) [[pkg/templates/templates_doc.go:66-70]()]
- One or more protocol-specific request blocks (`http`, `dns`, `tcp`, `ssl`, `websocket`, `headless`, `code`, `javascript`, `file`, `whois`) [[pkg/templates/templates_doc.go:71-143]()]
- Variables and constants for dynamic values [[pkg/templates/templates_doc.go:157-166]()]
- Signature configuration for cloud authentication (deprecated) [[pkg/templates/templates_doc.go:149-156]()]
- Execution control flags (`self-contained`, `stop-at-first-match`) [[pkg/templates/templates_doc.go:144-148]()]

Templates are parsed by `Parser` and compiled by `Template.Compile` during the template loading phase.

**Sources:** [[SYNTAX-REFERENCE.md:1-421]()], [[pkg/templates/templates_doc.go:48-166]()]

---

## Template Structure Hierarchy

The following diagram illustrates the complete structure of a Nuclei template, showing all top-level fields and their relationships:

**Template Field Hierarchy**
```mermaid
graph TB
    Template["Template<br/>(Root)"]
    
    Template --> id["id<br/>(string)"]
    Template --> info["info<br/>(model.Info)"]
    Template --> flow["flow<br/>(string)"]
    Template --> variables["variables<br/>(variables.Variable)"]
    Template --> constants["constants<br/>(map[string]interface{})"]
    Template --> signature["signature<br/>(http.SignatureTypeHolder)"]
    Template --> selfContained["self-contained<br/>(bool)"]
    Template --> stopFirst["stop-at-first-match<br/>(bool)"]
    
    Template --> ProtoBlocks["Protocol Request Blocks"]
    ProtoBlocks --> http["http<br/>([]http.Request)"]
    ProtoBlocks --> dns["dns<br/>([]dns.Request)"]
    ProtoBlocks --> network["network/tcp<br/>([]network.Request)"]
    ProtoBlocks --> ssl["ssl<br/>([]ssl.Request)"]
    ProtoBlocks --> websocket["websocket<br/>([]websocket.Request)"]
    ProtoBlocks --> headless["headless<br/>([]headless.Request)"]
    ProtoBlocks --> code["code<br/>([]code.Request)"]
    ProtoBlocks --> javascript["javascript<br/>([]javascript.Request)"]
    ProtoBlocks --> file["file<br/>([]file.Request)"]
    ProtoBlocks --> whois["whois<br/>([]whois.Request)"]
    
    info --> InfoFields["Info Fields"]
    InfoFields --> name["name<br/>(string)"]
    InfoFields --> author["author<br/>(stringslice.StringSlice)"]
    InfoFields --> severity["severity<br/>(severity.Holder)"]
    InfoFields --> description["description<br/>(string)"]
    InfoFields --> reference["reference<br/>(stringslice.RawStringSlice)"]
    InfoFields --> tags["tags<br/>(stringslice.StringSlice)"]
    InfoFields --> classification["classification<br/>(model.Classification)"]
    InfoFields --> metadata["metadata<br/>(map[string]interface{})"]
    InfoFields --> remediation["remediation<br/>(string)"]
    InfoFields --> impact["impact<br/>(string)"]
```

**Sources:** [[SYNTAX-REFERENCE.md:5-418]()], [[pkg/templates/templates_doc.go:48-166]()], [[nuclei-jsonschema.json:1-100]()]

---

## Core Template Fields

### id (required)

The `id` field uniquely identifies the template. It must be a string that follows these conventions:

- Use lowercase with hyphens as separators [[SYNTAX-REFERENCE.md:28-30]()]
- Should clearly describe what the template detects
- For CVE templates, use format: `CVE-YYYY-NNNNN` [[SYNTAX-REFERENCE.md:39-40]()]
- For generic checks, use descriptive names: `git-config-exposure`, `azure-apps-nxdomain-takeover` [[SYNTAX-REFERENCE.md:28-30]()]

```yaml
id: CVE-2021-19520
```

The `id` field is defined as a string and validated during template parsing. [[pkg/templates/templates_doc.go:52-58]()]

**Sources:** [[SYNTAX-REFERENCE.md:18-43]()], [[pkg/templates/templates_doc.go:52-58]()]

---

### info (required)

The `info` block contains metadata about the template. This structure is defined as `model.Info` and includes the following fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Short summary identifying what the template does [[SYNTAX-REFERENCE.md:63]()] |
| `author` | stringslice | Yes | Template author(s), comma-separated [[SYNTAX-REFERENCE.md:64]()] |
| `severity` | severity.Holder | Yes | One of: `info`, `low`, `medium`, `high`, `critical`, `unknown` [[SYNTAX-REFERENCE.md:67]()] |
| `description` | string | No | Detailed explanation of the vulnerability |
| `reference` | stringslice | No | List of reference URLs [[SYNTAX-REFERENCE.md:66]()] |
| `tags` | stringslice | No | Comma-separated tags for filtering [[SYNTAX-REFERENCE.md:65]()] |
| `classification` | model.Classification | No | CVE/CWE/CVSS metadata |
| `metadata` | map[string]interface{} | No | Custom key-value pairs |
| `remediation` | string | No | Steps to fix the vulnerability |
| `impact` | string | No | Impact description |

Example info block:

```yaml
info:
  name: Argument Injection in Ruby Dragonfly
  author: 0xspara
  severity: high
  tags: cve,cve2021,rce,ruby
  reference: https://zxsecurity.co.nz/research/argunment-injection-ruby-dragonfly/
```

**Sources:** [[SYNTAX-REFERENCE.md:45-680]()], [[pkg/templates/templates_doc.go:168-195]()], [[nuclei-jsonschema.json:1979]()]

---

### classification

The `classification` sub-block within `info` provides structured vulnerability classification data:

| Field | Type | Description |
|-------|------|-------------|
| `cve-id` | stringslice | CVE identifier(s) [[nuclei-jsonschema.json:1979]()] |
| `cwe-id` | stringslice | CWE identifier(s) [[nuclei-jsonschema.json:1979]()] |
| `cvss-metrics` | string | CVSS v3.1 vector string [[nuclei-jsonschema.json:1979]()] |
| `cvss-score` | float64 | CVSS numeric score [[nuclei-jsonschema.json:1979]()] |
| `epss-score` | float64 | EPSS probability score [[nuclei-jsonschema.json:1979]()] |
| `epss-percentile` | float64 | EPSS percentile [[nuclei-jsonschema.json:1979]()] |
| `cpe` | string | Common Platform Enumeration [[nuclei-jsonschema.json:1979]()] |

**Sources:** [[SYNTAX-REFERENCE.md:785-958]()], [[nuclei-jsonschema.json:1979]()]

---

## Protocol Request Blocks

Templates must contain at least one protocol request block. Multiple protocols can be combined in a single template, with execution order controlled by the `flow` field.

### Protocol Block Mapping to Code

**Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "Template YAML"
        httpBlock["http:<br/>- method: GET<br/>  path: {{BaseURL}}"]
        dnsBlock["dns:<br/>- name: {{FQDN}}<br/>  type: A"]
        networkBlock["tcp:<br/>- host: {{Hostname}}<br/>  inputs: data"]
    end
    
    subgraph "Parser Processing"
        parseFunc["Parser.Parse()<br/>pkg/templates/parser.go"]
    end
    
    subgraph "Compiled Go Structures"
        httpReq["http.Request<br/>pkg/protocols/http/request.go"]
        dnsReq["dns.Request<br/>pkg/protocols/dns/dns.go"]
        netReq["network.Request<br/>pkg/protocols/network/request.go"]
    end
    
    subgraph "Protocol Executors"
        httpExec["http.Request.ExecuteWithResults()"]
        dnsExec["dns.Request.ExecuteWithResults()"]
        netExec["network.Request.ExecuteWithResults()"]
    end
    
    httpBlock --> parseFunc
    dnsBlock --> parseFunc
    networkBlock --> parseFunc
    
    parseFunc --> httpReq
    parseFunc --> dnsReq
    parseFunc --> netReq
    
    httpReq --> httpExec
    dnsReq --> dnsExec
    netReq --> netExec
```

**Sources:** [[SYNTAX-REFERENCE.md:99-345]()], [[pkg/templates/templates_doc.go:71-143]()], [[nuclei-jsonschema.json:1-100]()], [[pkg/protocols/dns/dns.go:23-102]()]

---

### http

HTTP protocol blocks define web application requests. Each block is an array element under the `http` key.

**Common HTTP Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Optional identifier for the request [[nuclei-jsonschema.json:1979]()] |
| `method` | HTTPMethodTypeHolder | HTTP method: `GET`, `POST`, `PUT`, `DELETE`, etc. [[nuclei-jsonschema.json:1979]()] |
| `path` | []string | URL paths with variable support [[nuclei-jsonschema.json:1979]()] |
| `raw` | []string | Raw HTTP requests for full control [[nuclei-jsonschema.json:1979]()] |
| `headers` | map[string]string | Custom HTTP headers [[nuclei-jsonschema.json:1979]()] |
| `body` | string | Request body content [[nuclei-jsonschema.json:1979]()] |
| `payloads` | map[string]interface{} | Payload definitions for fuzzing [[nuclei-jsonschema.json:1979]()] |
| `attack` | AttackTypeHolder | Attack type: `sniper`, `pitchfork`, `clusterbomb` [[nuclei-jsonschema.json:1979]()] |
| `threads` | int | Number of concurrent threads [[nuclei-jsonschema.json:1979]()] |
| `matchers` | []matchers.Matcher | Response matching conditions [[nuclei-jsonschema.json:1941]()] |
| `extractors` | []extractors.Extractor | Data extraction rules [[nuclei-jsonschema.json:1958]()] |

**Sources:** [[SYNTAX-REFERENCE.md:963-1683]()], [[nuclei-jsonschema.json:1934-1979]()], [[pkg/templates/templates_doc.go:78-82]()]

---

### dns

DNS protocol blocks perform DNS queries. Nuclei supports various DNS record types and advanced features like tracing and custom resolvers.

**DNS Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Hostname to query (supports variables like `{{FQDN}}`) [[pkg/protocols/dns/dns.go:36]()] |
| `type` | DNSRequestTypeHolder | Query type: `A`, `AAAA`, `CNAME`, `MX`, `TXT`, `DNSKEY`, etc. [[pkg/protocols/dns/dns.go:39]()] |
| `class` | string | DNS class: `inet`, `csnet`, `chaos`, `hesiod`, `none`, `any` [[pkg/protocols/dns/dns.go:51]()] |
| `recursion` | bool | Enable recursive resolution [[pkg/protocols/dns/dns.go:99]()] |
| `retries` | int | Number of retry attempts [[pkg/protocols/dns/dns.go:57]()] |
| `trace` | bool | Perform a trace operation for the target [[pkg/protocols/dns/dns.go:60]()] |
| `resolvers` | []string | Custom resolver list [[pkg/protocols/dns/dns.go:101]()] |

**Supported DNS Types:**
Nuclei supports standard and DNSSEC types including `A`, `NS`, `DS`, `CNAME`, `SOA`, `PTR`, `MX`, `TXT`, `AAAA`, `CAA`, `TLSA`, `ANY`, `SRV`, `RRSIG`, `NSEC`, `DNSKEY`, `NSEC3`, and `NSEC3PARAM`. [[pkg/protocols/dns/dns_types.go:15-53]()]

**Sources:** [[SYNTAX-REFERENCE.md:158-182]()], [[nuclei-jsonschema.json:135-227]()], [[pkg/protocols/dns/dns.go:23-123]()], [[pkg/protocols/dns/dns_types.go:56-75]()]

---

### tcp (network)

Network protocol blocks define TCP/UDP connections. `network` is deprecated in favor of `tcp`. [[SYNTAX-REFERENCE.md:226]()]

**Network Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `host` | []string | Target hosts with port [[nuclei-jsonschema.json:1979]()] |
| `inputs` | []network.Input | Data to send (supports hex encoding) [[nuclei-jsonschema.json:1979]()] |
| `read-size` | int | Bytes to read from response [[nuclei-jsonschema.json:1979]()] |
| `read-all` | bool | Read until connection close [[nuclei-jsonschema.json:1979]()] |

**Sources:** [[SYNTAX-REFERENCE.md:220-265]()], [[nuclei-jsonschema.json:1979]()], [[pkg/templates/templates_doc.go:97-108]()]

---

### flow

The `flow` field enables JavaScript-based conditional execution and request orchestration. This is implemented using the [goja](https://github.com/dop251/goja) backend.

**Flow Orchestration Features**
- **Conditional execution:** `flow: http("check-wp") && http("bruteforce")`
- **Iteration:** `for (let region in regions) { http(0) }` [[SYNTAX-REFERENCE.md:86-88]()]
- **Context access:** Access variables via template context.
- **Logging:** Helpers for debugging flow execution.

The flow is a JavaScript string evaluated at runtime to determine the sequence and logic of protocol requests. [[pkg/templates/templates_doc.go:66-70]()]

**Sources:** [[SYNTAX-REFERENCE.md:76-94]()], [[pkg/templates/templates_doc.go:66-70]()]

---

### code

Code protocol blocks execute scripts using multiple execution engines via the `gozero` engine.

**Code Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `engine` | []string | Execution engines to use (e.g., `sh`, `bash`, `python`) [[nuclei-jsonschema.json:54]()] |
| `source` | string | Code snippet to execute [[nuclei-jsonschema.json:85]()] |
| `args` | []string | Command-line arguments [[nuclei-jsonschema.json:72]()] |
| `pre-condition` | string | Condition evaluated before execution [[nuclei-jsonschema.json:67]()] |
| `sandbox` | code.Sandbox | Configuration for containerized execution [[nuclei-jsonschema.json:62]()] |

**Sources:** [[SYNTAX-REFERENCE.md:323-332]()], [[nuclei-jsonschema.json:22-93]()], [[pkg/templates/templates_doc.go:125-131]()]

---

## Variables and Dynamic Syntax

Nuclei supports dynamic evaluation of variables using DSL expressions. The `Variable` struct handles both static values and expressions that require runtime context (lazy evaluation). [[pkg/protocols/common/variables/variables.go:23-28]()]

**Variable Evaluation Flow**
```mermaid
graph LR
    subgraph "Definition Phase"
        yamlVar["YAML Variables<br/>(key: '{{dsl_func()}}')"]
    end
    
    subgraph "Processing Phase"
        unmarshal["UnmarshalYAML()<br/>pkg/protocols/common/variables/variables.go"]
        lazyCheck["checkForLazyEval()<br/>pkg/protocols/common/variables/variables.go"]
    end
    
    subgraph "Execution Phase"
        eval["Evaluate(runtime_context)<br/>pkg/protocols/common/variables/variables.go"]
        dslEval["expressions.Evaluate()"]
    end
    
    yamlVar --> unmarshal
    unmarshal --> lazyCheck
    lazyCheck -- "Contains Runtime Vars" --> eval
    eval --> dslEval
    dslEval --> final["Final String Value"]
```

**Key Behaviors:**
- **Lazy Evaluation:** If a variable references runtime values (like `BaseURL` or `interactsh-url`), it is flagged for lazy evaluation. [[pkg/protocols/common/variables/variables.go:24-26]()]
- **Interactsh Integration:** Variables can be evaluated with Interactsh URLs for out-of-band detection. [[pkg/protocols/common/variables/variables.go:137-170]()]
- **DSL Evaluation:** Expressions are rendered using `render.Render` which handles DSL functions and variable substitution. [[pkg/protocols/common/variables/variables.go:190-200]()]

**Sources:** [[pkg/protocols/common/variables/variables.go:1-213]()]

---

## JSON Schema Validation

Templates are validated against a JSON schema defined in `nuclei-jsonschema.json`.

### Schema Enforcement
- **Required fields:** Root level requires `id` and `info`. [[nuclei-jsonschema.json:1979]()]
- **Enum validation:** Fields like `severity` [[nuclei-jsonschema.json:1979]()], `attack` type [[nuclei-jsonschema.json:1680]()], and DNS `type` [[nuclei-jsonschema.json:112]()] are strictly checked.
- **Protocol Blocks:** Schema defines separate objects for `code.Request`, `dns.Request`, `http.Request`, etc. [[nuclei-jsonschema.json:22, 135, 1934]()]

**Sources:** [[nuclei-jsonschema.json:1-1979]()]

---

## Syntax Rules and Best Practices

### ID Naming
A good ID uniquely identifies the request's purpose (e.g., `git-config-exposure`). [[SYNTAX-REFERENCE.md:28-30]()]

### Multi-Protocol Logic
Templates can mix protocols. For example, a template can perform an `ssl()` request, then a `dns()` request, and then iterate results to perform `http()` requests using `flow`. [[SYNTAX-REFERENCE.md:85-91]()]

### Deprecations
- Use `http` instead of `requests`. [[SYNTAX-REFERENCE.md:106]()]
- Use `tcp` instead of `network`. [[SYNTAX-REFERENCE.md:226]()]
- Use `code` protocol instead of `signature: AWS`. [[SYNTAX-REFERENCE.md:382]()]

**Sources:** [[SYNTAX-REFERENCE.md:1-400]()], [[pkg/templates/templates_doc.go:1-166]()]

---

# Page: Template Loading and Compilation

# Template Loading and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tests/functional/testdata/testcases.txt](internal/tests/functional/testdata/testcases.txt)
- [pkg/catalog/disk/catalog.go](pkg/catalog/disk/catalog.go)
- [pkg/catalog/disk/errors.go](pkg/catalog/disk/errors.go)
- [pkg/catalog/disk/find.go](pkg/catalog/disk/find.go)
- [pkg/catalog/disk/path.go](pkg/catalog/disk/path.go)
- [pkg/catalog/index/filter.go](pkg/catalog/index/filter.go)
- [pkg/catalog/index/filter_bench_test.go](pkg/catalog/index/filter_bench_test.go)
- [pkg/catalog/index/filter_test.go](pkg/catalog/index/filter_test.go)
- [pkg/catalog/index/index.go](pkg/catalog/index/index.go)
- [pkg/catalog/index/index_test.go](pkg/catalog/index/index_test.go)
- [pkg/catalog/index/metadata.go](pkg/catalog/index/metadata.go)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/protocols/common/generators/validate.go](pkg/protocols/common/generators/validate.go)
- [pkg/protocols/javascript/js_test.go](pkg/protocols/javascript/js_test.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)

</details>



This page documents the template loading and compilation pipeline in Nuclei. It covers how templates are discovered on disk, parsed into data structures, validated, preprocessed, and compiled into executable protocol handlers.

---

## Template Discovery and Path Resolution

Nuclei uses the `DiskCatalog` to resolve template paths provided via CLI or configuration. It supports absolute paths, relative paths, glob patterns, and URLs.

### Template Discovery Flow
The `GetTemplatePath` function evaluates input strings to return a list of absolute file paths.

```mermaid
graph TD
    Input["GetTemplatePath(target)"] --> IsGlob{"Is Glob (*)"}
    IsGlob -- "Yes" --> Glob["findGlobPathMatches()"]
    IsGlob -- "No" --> IsFile{"Is File?"}
    
    IsFile -- "Yes" --> ReturnFile["Return absolute path"]
    IsFile -- "No" --> WalkDir["findDirectoryMatches()"]
    
    Glob --> Results["[]string paths"]
    WalkDir --> Results
    ReturnFile --> Results
```

**Sources:** [pkg/catalog/disk/find.go:68-117](), [pkg/catalog/disk/find.go:134-174]()

---

## Parser and Cache Architecture

The `Parser` is the central component responsible for transforming raw data into `Template` objects. It manages two layers of caching to optimize filtering and execution.

### Parser Structure
```mermaid
classDiagram
    class Parser {
        +bool ShouldValidate
        +bool NoStrictSyntax
        -Cache parsedTemplatesCache
        -Cache compiledTemplatesCache
        +ParseTemplate(path, catalog)
        +LoadTemplate(path, filter, tags, catalog)
        +Purge()
    }
    class Cache {
        -SyncLockMap items
        +Has(key)
        +Store(key, value)
        +Purge()
    }
    Parser --> Cache : uses
```

| Component | Role | Data Lifecycle |
|-----------|------|----------------|
| `parsedTemplatesCache` | Stores clean parsed `Template` structures. | Used for validation, filtering, and engine-local compilation. [pkg/templates/parser.go:24-27]() |
| `compiledTemplatesCache` | Stores fully compiled templates with all protocol requests. | Contains heap-heavy objects; should be purged via `Purge()` when no longer needed. [pkg/templates/parser.go:29-33]() |

**Sources:** [pkg/templates/parser.go:19-63]()

---

## The Compilation Pipeline

The compilation process transforms a YAML/JSON definition into a `tmplexec.TemplateExecuter`.

### Data Flow: From Source to Executor
```mermaid
graph LR
    subgraph "Natural Language Space"
        Source["YAML/JSON File or URL"]
    end

    subgraph "Code Entity Space"
        Reader["utils.ReaderFromPathOrURL"]
        PreProc["yamlutil.PreProcess"]
        Unmarshal["yamlutil.UnmarshalStrict"]
        TemplateStruct["templates.Template Struct"]
        Executer["tmplexec.TemplateExecuter"]
    end

    Source --> Reader
    Reader --> PreProc
    PreProc --> Unmarshal
    Unmarshal --> TemplateStruct
    TemplateStruct --> Executer
```

### 1. Preprocessing and Parsing
For YAML templates, Nuclei reads the source and applies `yamlutil.PreProcess` to handle dynamic syntax before unmarshaling.
- **Strict Syntax**: By default, Nuclei uses strict unmarshaling (`UnmarshalStrict`). Typos or unknown fields cause loading errors unless `NoStrictSyntax` is set. [pkg/templates/parser.go:179-184]()
- **Format Detection**: Nuclei determines the format (JSON or YAML) based on the file extension. [pkg/templates/parser.go:172-187]()

### 2. Validation
Templates undergo mandatory field checks (ID, Info) and metadata matching against filters.
- **Mandatory Fields**: `validateTemplateMandatoryFields` ensures the template has a unique ID and required metadata. [pkg/templates/parser.go:114-118]()
- **Metadata Matching**: The `isTemplateInfoMetadataMatch` function checks if the template matches the provided `TagFilter`. [pkg/templates/parser.go:120-124]()

### 3. Protocol Compilation
After unmarshaling, Nuclei compiles individual protocol requests (HTTP, DNS, etc.) into their executable forms.
- **Option Injection**: `updateRequestOptions` propagates template-level options down to every request object (HTTP, DNS, Code, Network, etc.). [pkg/templates/compile.go:53-104]()
- **Executor Creation**: The `Template` struct is transformed into an executor which coordinates the actual network I/O. [pkg/templates/compile.go:107-173]()

**Sources:** [pkg/templates/parser.go:95-135](), [pkg/templates/compile.go:107-173]()

---

## Signature Verification and Security

Nuclei implements signature verification to ensure template integrity, especially for sensitive protocols like `code` or `javascript`.

### Template Signer
The `TemplateSigner` handles signing and verification using ECDSA.
- **Digest Extraction**: `ExtractSignatureAndContent` splits the template into its content and the `# digest:` signature. [pkg/templates/signer/tmpl_signer.go:29-39]()
- **Content Normalization**: Before signing/verifying, content is normalized and any file imports (e.g., JS helper files) are appended to the buffer to ensure the entire execution unit is verified. [pkg/templates/signer/tmpl_signer.go:208-238]()
- **Executable Protection**: Re-signing executable templates (code/javascript) is restricted for security reasons if the signer fragment does not match. [pkg/templates/signer/tmpl_signer.go:113-133]()

**Sources:** [pkg/templates/signer/tmpl_signer.go:29-238](), [pkg/templates/compile.go:37-50]()

---

## Template Metadata Indexing

To speed up template discovery, Nuclei uses a metadata index.
- **Store Integration**: The `Store` initializes a `metadataIndex` and an `indexFilter` to handle bulk filtering (tags, authors, severities) without parsing every file. [pkg/catalog/loader/loader.go:178-183]()
- **Filtering**: `index.Filter` uses inclusion and exclusion logic to decide if a template should be loaded based on its metadata. [pkg/catalog/index/filter.go:75-91]()

**Sources:** [pkg/catalog/loader/loader.go:178-200](), [pkg/catalog/index/filter.go:13-73]()

---

## Performance Considerations

### Cache Re-use
The `Parse` function checks the `compiledTemplatesCache`. If found, it copies the template, applies new engine options, and re-compiles the protocol executors to ensure thread safety while avoiding re-parsing.
**Sources:** [pkg/templates/compile.go:205-235]()

### Stats Tracking
The parser increments global counters for syntax errors and warnings, which are reported in the Nuclei UI.
- `TemplateSyntaxErrorStats`: Incremented when mandatory fields are missing. [pkg/templates/parser.go:116-117]()
- `TemplateSyntaxWarningStats`: Incremented for optional metadata issues. [pkg/templates/parser.go:128-129]()

**Sources:** [pkg/templates/parser.go:114-133]()

---

# Page: Template Management

# Template Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/options_test.go](internal/runner/options_test.go)
- [internal/runner/preflight_portscan.go](internal/runner/preflight_portscan.go)
- [lib/tests/sdk_test.go](lib/tests/sdk_test.go)
- [pkg/catalog/config/nucleiconfig.go](pkg/catalog/config/nucleiconfig.go)
- [pkg/catalog/config/nucleiconfig_test.go](pkg/catalog/config/nucleiconfig_test.go)
- [pkg/catalog/config/template.go](pkg/catalog/config/template.go)
- [pkg/catalog/config/template_test.go](pkg/catalog/config/template_test.go)
- [pkg/catalog/disk/find_test.go](pkg/catalog/disk/find_test.go)
- [pkg/external/customtemplates/azure_blob.go](pkg/external/customtemplates/azure_blob.go)
- [pkg/external/customtemplates/azure_blob_test.go](pkg/external/customtemplates/azure_blob_test.go)
- [pkg/external/customtemplates/github.go](pkg/external/customtemplates/github.go)
- [pkg/external/customtemplates/github_test.go](pkg/external/customtemplates/github_test.go)
- [pkg/external/customtemplates/gitlab.go](pkg/external/customtemplates/gitlab.go)
- [pkg/external/customtemplates/gitlab_test.go](pkg/external/customtemplates/gitlab_test.go)
- [pkg/external/customtemplates/s3.go](pkg/external/customtemplates/s3.go)
- [pkg/installer/template.go](pkg/installer/template.go)
- [pkg/installer/template_test.go](pkg/installer/template_test.go)
- [pkg/installer/update_lock.go](pkg/installer/update_lock.go)
- [pkg/installer/zipslip_unix_test.go](pkg/installer/zipslip_unix_test.go)
- [pkg/js/devtools/tsgen/parser.go](pkg/js/devtools/tsgen/parser.go)
- [pkg/js/libs/fs/fs.go](pkg/js/libs/fs/fs.go)
- [pkg/protocols/dns/dnsclientpool/clientpool.go](pkg/protocols/dns/dnsclientpool/clientpool.go)

</details>



## Purpose and Scope

This document covers the template management subsystem in Nuclei, which handles the installation, updating, versioning, and organization of vulnerability detection templates. Template management is responsible for downloading templates from the official `nuclei-templates` repository, tracking template versions, computing checksums for change detection, and managing custom templates from external sources (GitHub, GitLab, S3, Azure).

For information about how templates are loaded and compiled for execution, see [Template Loading and Compilation](3.2). For details on template structure and syntax, see [Template Structure and Syntax](3.1).

## Overview

The template management system consists of three primary components:

1.  **TemplateManager**: Orchestrates installation and updates of official templates from GitHub [pkg/installer/template.go:71-75]().
2.  **Configuration System**: Tracks template versions, checksums, and metadata in configuration files [pkg/catalog/config/nucleiconfig.go:27-58]().
3.  **Custom Template Providers**: Downloads templates from external sources like GitHub, GitLab, S3, and Azure [pkg/external/customtemplates/github.go:24-29]().

The system maintains several metadata files in the configuration directory to track template state:
*   `.templates-config.json`: Stores template version and configuration metadata [pkg/catalog/config/constants.go:24-24]().
*   `.checksum`: Contains MD5 checksums of all template files for change detection [pkg/catalog/config/constants.go:29-29]().
*   `.templates-index`: Maps template IDs to file paths for fast lookup [pkg/catalog/config/constants.go:28-28]().
*   `.nuclei-ignore`: Lists templates to exclude from execution [pkg/catalog/config/constants.go:27-27]().

**Architecture Diagram**

```mermaid
graph TB
    subgraph "Template Manager"
        TM["TemplateManager<br/>pkg/installer/template.go"]
        CTM["CustomTemplatesManager<br/>pkg/external/customtemplates"]
    end
    
    subgraph "Configuration"
        DC["DefaultConfig<br/>pkg/catalog/config"]
        Constants["Constants<br/>TemplateConfigFileName<br/>NucleiTemplatesCheckSumFileName<br/>NucleiTemplatesIndexFileName"]
    end
    
    subgraph "Download Sources"
        GH["GitHub Release API<br/>nuclei-templates repo"]
        CustomGH["Custom GitHub Repos"]
        S3["S3 Buckets"]
        Azure["Azure Blob Storage"]
        GitLab["GitLab Repos"]
    end
    
    subgraph "File System"
        TemplateDir["Templates Directory<br/>$HOME/nuclei-templates/"]
        ConfigFiles[".templates-config.json<br/>.checksum<br/>.templates-index<br/>.nuclei-ignore"]
        CustomDirs["Custom Template Dirs<br/>github/<br/>s3/<br/>azure/<br/>gitlab/"]
    end
    
    TM --> GH
    TM --> DC
    TM --> TemplateDir
    TM --> ConfigFiles
    
    CTM --> CustomGH
    CTM --> S3
    CTM --> Azure
    CTM --> GitLab
    CTM --> CustomDirs
    
    DC --> Constants
    DC --> ConfigFiles
```

Sources: [pkg/installer/template.go:71-75](), [pkg/catalog/config/nucleiconfig.go:27-58](), [pkg/catalog/config/constants.go:23-44]()

## Template Installation

### Fresh Installation

The `TemplateManager.FreshInstallIfNotExists()` method performs a fresh installation of templates if they are not already present on the system [pkg/installer/template.go:79-91](). The installation process:

1.  Checks if the templates directory exists via `fileutil.FolderExists` [pkg/installer/template.go:80-82]().
2.  Uses `updateutils.NewghReleaseDownloader` to fetch the latest `nuclei-templates` release [pkg/installer/template.go:137-140]().
3.  Writes templates to disk with proper directory structure using `writeTemplatesToDisk` [pkg/installer/template.go:143-146]().
4.  Generates checksums for all installed files and writes the `.checksum` file [pkg/installer/template.go:323-328]().
5.  Downloads custom templates if a `CustomTemplatesManager` is provided [pkg/installer/template.go:87-89]().

Sources: [pkg/installer/template.go:79-149]()

### Directory Structure and Filtering

Templates are identified by their file extension (`.yaml` or `.json`) [pkg/catalog/config/template.go:50-60](). The `IsTemplateWithRoot` function filters out non-template files and excluded directories like `.git`, `.github`, and `helpers` [pkg/catalog/config/template.go:76-114]().

**Installation Flow**

```mermaid
sequenceDiagram
    participant User
    participant TM as TemplateManager
    participant FS as File System
    participant GH as GitHub API
    participant Config as DefaultConfig
    
    User->>TM: FreshInstallIfNotExists()
    TM->>FS: Check templates directory exists
    
    alt Directory Exists
        TM-->>User: Return (no action)
    else Directory Missing
        TM->>FS: Create directory
        TM->>GH: NewghReleaseDownloader()
        GH-->>TM: Release downloader
        
        TM->>GH: DownloadSourceWithCallback()
        loop For each file in archive
            GH->>TM: File data + metadata
            TM->>TM: getAbsoluteFilePath()
            TM->>FS: Write file to disk
        end
        
        TM->>TM: calculateChecksumMap()
        TM->>FS: Write .checksum file
        
        TM->>Config: WriteTemplatesConfig()
        TM->>TM: regenerateTemplateMetadata()
        
        TM-->>User: Installation complete
    end
```

Sources: [pkg/installer/template.go:79-149](), [pkg/catalog/config/template.go:76-114]()

## Template Updates

### Update Detection

The `TemplateManager.UpdateIfOutdated()` method checks if templates need updating by comparing versions [pkg/installer/template.go:94-124]().

1.  Retrieves local template version from `config.DefaultConfig.TemplateVersion` [pkg/installer/template.go:109-109]().
2.  Fetches latest version from PDTM (ProjectDiscovery Template Manager) API via `config.DefaultConfig.NeedsTemplateUpdate()` [pkg/installer/template.go:104-104]().
3.  If PDTM API is unavailable, queries GitHub API directly using `updateutils.NewghReleaseDownloader` [pkg/installer/template.go:110-118]().
4.  Compares versions using `config.IsOutdatedVersion` [pkg/installer/template.go:113-113]().

Sources: [pkg/installer/template.go:94-124](), [pkg/catalog/config/nucleiconfig.go:128-132]()

### Update Process and Orphan Cleanup

The `updateTemplatesAt()` method performs the following steps:
1.  Reads old checksums from the `.checksum` file [pkg/installer/template.go:158-162]().
2.  Downloads the latest release and writes new templates to disk [pkg/installer/template.go:179-182]().
3.  **Orphan Cleanup**: Removes templates that exist locally but were not in the new release using `cleanupOrphanedTemplates` [pkg/installer/template.go:185-187]().
4.  **Metadata Regeneration**: Rebuilds the template index and checksum file after cleanup [pkg/installer/template.go:192-196]().
5.  Summarizes changes (additions, modifications, deletions) [pkg/installer/template.go:207-207]().

Sources: [pkg/installer/template.go:152-210]()

## Checksum and Index Management

### Template Indexing

The `GetNucleiTemplatesIndex` function creates a map of `template-id` to `template-file-path` [pkg/catalog/config/template.go:146-202]().
1.  Attempts to read the existing `.templates-index` CSV file [pkg/catalog/config/template.go:149-172]().
2.  If the file is missing or invalid, it walks the `TemplatesDirectory` [pkg/catalog/config/template.go:182-201]().
3.  Extracts the ID from each template file using `GetTemplateIDFromReader` [pkg/catalog/config/template.go:121-131]().
4.  Skips custom template directories during indexing [pkg/catalog/config/template.go:187-189]().

### Checksum Calculation

The `calculateChecksumMap()` method walks the templates directory and:
1.  Recursively traverses all subdirectories [pkg/installer/template.go:429-429]().
2.  Skips custom template directories (`github/`, `s3/`, etc.) [pkg/installer/template.go:441-444]().
3.  Calculates MD5 hash for each file using `md5.Sum` [pkg/installer/template.go:451-451]().

Sources: [pkg/catalog/config/template.go:146-202](), [pkg/installer/template.go:425-457]()

## Custom Templates

### Custom Template Providers

The `CustomTemplatesManager` coordinates downloads from multiple providers. Providers implement the `Provider` interface.

| Provider | Local Directory | Implementation |
| :--- | :--- | :--- |
| GitHub | `custom-github-templates-directory` | `customTemplateGitHubRepo` [pkg/external/customtemplates/github.go:24-29]() |
| S3 | `custom-s3-templates-directory` | `customTemplateS3Bucket` [pkg/external/customtemplates/s3.go:24-29]() |
| Azure | `custom-azure-templates-directory` | `customTemplateAzureBlob` [pkg/catalog/config/nucleiconfig.go:35-35]() |
| GitLab | `custom-gitlab-templates-directory` | `customTemplateGitLab` [pkg/catalog/config/nucleiconfig.go:34-34]() |

### GitHub Provider Implementation

The GitHub provider uses `go-git` to clone or pull changes [pkg/external/customtemplates/github.go:166-221]().
*   **Download**: Performs a `git.PlainClone` to the local path [pkg/external/customtemplates/github.go:179-179]().
*   **Update**: Performs a `git.Pull` to fetch the latest changes [pkg/external/customtemplates/github.go:216-216]().
*   **Isolation**: Custom templates are stored in `owner/reponame` subdirectories to prevent collisions [pkg/external/customtemplates/github.go:224-226]().

Sources: [pkg/external/customtemplates/github.go:32-226](), [pkg/catalog/config/nucleiconfig.go:32-35]()

## AI-Generated Templates

Nuclei supports AI-assisted template generation and versioning through the ProjectDiscovery Cloud Platform (PDCP) API integration.
*   **Configuration**: The `Config` struct tracks PDCP-related settings, such as latest versions and ignore hashes fetched from the platform [pkg/catalog/config/nucleiconfig.go:46-48]().
*   **Persistence**: Version check data and template configuration are written to disk using `WriteVersionCheckData` [pkg/catalog/config/nucleiconfig.go:86-105]().

## Code Entity Mapping

The following diagrams map logical template management concepts to specific code entities.

**Template Discovery and Validation**

```mermaid
graph LR
    subgraph "Discovery Logic"
        IsT["IsTemplateWithRoot()<br/>pkg/catalog/config/template.go"]
        GetID["GetTemplateIDFromReader()<br/>pkg/catalog/config/template.go"]
        Walk["filepath.WalkDir"]
    end

    subgraph "Code Entities"
        TID["template struct<br/>pkg/catalog/config/template.go"]
        Ext["extensions.YAML / extensions.JSON<br/>pkg/templates/extensions"]
    end

    Walk --> IsT
    IsT --> Ext
    IsT --> GetID
    GetID --> TID
```

**Template Update Lifecycle**

```mermaid
graph TD
    subgraph "Natural Language"
        Check["Check for Updates"]
        Download["Download Release"]
        Cleanup["Remove Old Files"]
        Metadata["Rebuild Index"]
    end

    subgraph "Code Space"
        NC["NeedsTemplateUpdate()<br/>pkg/catalog/config/nucleiconfig.go"]
        GHR["NewghReleaseDownloader()<br/>pkg/installer/template.go"]
        COT["cleanupOrphanedTemplates()<br/>pkg/installer/template.go"]
        RTM["regenerateTemplateMetadata()<br/>pkg/installer/template.go"]
    end

    Check --> NC
    NC --> GHR
    GHR --> COT
    COT --> RTM
```

Sources: [pkg/catalog/config/template.go:69-143](), [pkg/installer/template.go:104-197](), [pkg/catalog/config/nucleiconfig.go:128-132]()

---

# Page: Variables, Constants, and DSL

# Variables, Constants, and DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docgen/docgen.go](cmd/docgen/docgen.go)
- [cmd/scan-charts/main.go](cmd/scan-charts/main.go)
- [internal/pdcp/utils.go](internal/pdcp/utils.go)
- [internal/pdcp/writer.go](internal/pdcp/writer.go)
- [pkg/model/types/userAgent/user_agent.go](pkg/model/types/userAgent/user_agent.go)
- [pkg/operators/common/dsl/dsl.go](pkg/operators/common/dsl/dsl.go)
- [pkg/operators/extractors/extractor_types.go](pkg/operators/extractors/extractor_types.go)
- [pkg/operators/matchers/matchers_types.go](pkg/operators/matchers/matchers_types.go)
- [pkg/protocols/common/expressions/expressions.go](pkg/protocols/common/expressions/expressions.go)
- [pkg/protocols/common/expressions/expressions_test.go](pkg/protocols/common/expressions/expressions_test.go)
- [pkg/protocols/common/expressions/variables.go](pkg/protocols/common/expressions/variables.go)
- [pkg/protocols/common/expressions/variables_test.go](pkg/protocols/common/expressions/variables_test.go)
- [pkg/protocols/common/generators/attack_types.go](pkg/protocols/common/generators/attack_types.go)
- [pkg/protocols/common/generators/maps.go](pkg/protocols/common/generators/maps.go)
- [pkg/protocols/common/generators/options.go](pkg/protocols/common/generators/options.go)
- [pkg/protocols/common/generators/options_test.go](pkg/protocols/common/generators/options_test.go)
- [pkg/protocols/common/variables/variables.go](pkg/protocols/common/variables/variables.go)
- [pkg/protocols/common/variables/variables_test.go](pkg/protocols/common/variables/variables_test.go)
- [pkg/protocols/headless/engine/action_types.go](pkg/protocols/headless/engine/action_types.go)
- [pkg/protocols/http/http_method_types.go](pkg/protocols/http/http_method_types.go)
- [pkg/protocols/http/request_generator.go](pkg/protocols/http/request_generator.go)
- [pkg/protocols/http/signature.go](pkg/protocols/http/signature.go)
- [pkg/protocols/network/network_input_types.go](pkg/protocols/network/network_input_types.go)
- [pkg/scan/charts/charts.go](pkg/scan/charts/charts.go)
- [pkg/scan/charts/echarts.go](pkg/scan/charts/echarts.go)
- [pkg/scan/events/scan_noop.go](pkg/scan/events/scan_noop.go)
- [pkg/scan/events/stats_build.go](pkg/scan/events/stats_build.go)
- [pkg/scan/events/utils.go](pkg/scan/events/utils.go)
- [pkg/utils/json/doc.go](pkg/utils/json/doc.go)
- [pkg/utils/json/json.go](pkg/utils/json/json.go)
- [pkg/utils/json/json_fallback.go](pkg/utils/json/json_fallback.go)

</details>



## Purpose and Scope

This document explains the variable system, constant definitions, and Domain Specific Language (DSL) expressions used in Nuclei templates. These features enable dynamic value generation, value reuse across requests, and complex conditional logic within templates.

For information about template structure and syntax, see **3.1 Template Structure and Syntax**. For details about matchers and extractors that use DSL expressions, see **3.4 Matchers and Extractors**.

---

## Overview

Nuclei templates support three mechanisms for dynamic value handling:

| Feature | Type | Scope | Evaluation Time | Mutability |
|---------|------|-------|-----------------|------------|
| **Variables** | `variables.Variable` | Template-wide | Runtime, per execution | Can be overridden by extractors |
| **Constants** | `map[string]interface{}` | Template-wide | Template load time | Immutable after load |
| **DSL Expressions** | String expressions | Per matcher/extractor | Runtime, during matching | Evaluated on demand |
| **Preprocessors** | Special syntax `{{name}}` | Template-wide | Template load time | Replaced before parsing |

Sources: [pkg/protocols/common/variables/variables.go:23-28](), [pkg/protocols/common/variables/variables.go:48-64]()

---

## Architecture Overview

The following diagram bridges the Natural Language Space of template definitions to the Code Entity Space where evaluation occurs.

```mermaid
flowchart TB
    subgraph "Natural Language Space (YAML)"
        [TemplateYAML] --> [VarSection]
        [TemplateYAML] --> [ConstSection]
        [TemplateYAML] --> [DSLBlock]
    end
    
    subgraph "Code Entity Space (Implementation)"
        [VariableStruct] --> [DSLEvaluator]
        [HelperFuncs] --> [DSLEvaluator]
        [TemplateCtx] --> [DSLEvaluator]
    end
    
    [VarSection] -- "UnmarshalYAML" --> [VariableStruct]
    [ConstSection] -- "Parsed into" --> [TemplateCtx]
    
    [VariableStruct] -- "EvaluateWithInteractsh" --> [TemplateCtx]
    [DSLBlock] -- "Evaluated by" --> [DSLEvaluator]
    [DSLEvaluator] -- "Uses" --> [HelperFuncs]
    [TemplateCtx] -- "Provides Context to" --> [DSLEvaluator]

    style TemplateYAML fill:none
    style VarSection fill:none
    style ConstSection fill:none
    style DSLBlock fill:none
    style VariableStruct fill:none
    style DSLEvaluator fill:none
    style HelperFuncs fill:none
    style TemplateCtx fill:none
```

**Diagram: Mapping Template Syntax to Implementation Entities**

Sources: [pkg/protocols/common/variables/variables.go:48-64](), [pkg/protocols/common/variables/variables.go:129-170](), [pkg/protocols/common/expressions/expressions.go:17-33](), [pkg/operators/common/dsl/dsl.go:122-124]()

---

## Variables System

### Variable Definition and Evaluation

Variables are defined in the `variables` section of a template. They are represented by the `Variable` struct, which embeds an `InsertionOrderedStringMap` to maintain definition order.

[pkg/protocols/common/variables/variables.go:23-28]()

Variables can be evaluated lazily. The `checkForLazyEval` function determines if a variable contains DSL functions or `interactsh-url` markers, setting the `LazyEval` flag to `true` if runtime context is required.

[pkg/protocols/common/variables/variables.go:215-236]()

### Variable Evaluation Logic

When variables are evaluated, Nuclei merges existing values with the variable definitions. The `Evaluate` method iterates through defined variables and processes them using the DSL expression engine. Chained references are supported where a variable can reference a previously defined one in the same block.

```mermaid
flowchart LR
    subgraph "Variable Evaluation Flow"
        [InputMap] --> [NewScope]
        [NewScope] --> [ForEach]
        [ForEach] --> [EvalVarValue]
        [EvalVarValue] --> [ResultMap]
    end
    
    [ResultMap] -- "Updated Context" --> [ForEach]

    style InputMap fill:none
    style NewScope fill:none
    style ForEach fill:none
    style EvalVarValue fill:none
    style ResultMap fill:none
```

**Diagram: Variable Evaluation and Map Merging**

- **EvaluateScope**: [pkg/protocols/common/variables/variables.go:86-116]()
- **evaluateVariableValueWithMap**: [pkg/protocols/common/variables/variables.go:190-200]()
- **Chained Reference Logic**: [pkg/protocols/common/variables/variables_test.go:192-198]()

### Interactsh Integration

Variables can include the `interactsh-url` placeholder. During evaluation via `EvaluateWithInteractshScope`, these placeholders are replaced with unique URLs generated by the `interactsh.Client`.

[pkg/protocols/common/variables/variables.go:137-170]()

---

## Constants System

### Typed Constants and Enums

Nuclei uses "Holders" to manage typed constants and enums within templates, ensuring type safety during YAML unmarshalling.

| Constant Category | Holder Implementation | Purpose |
|-------------------|-----------------------|---------|
| **Attack Types** | `AttackTypeHolder` | batteringram, pitchfork, clusterbomb |
| **Matcher Types** | `MatcherTypeHolder` | word, regex, dsl, status |
| **Extractor Types** | `ExtractorTypeHolder` | regex, json, dsl, xpath |
| **Headless Actions** | `ActionTypeHolder` | navigate, script, click, etc. |

- **Attack Type Constants**: [pkg/protocols/common/generators/attack_types.go:16-24]()
- **Headless Action Types**: [pkg/protocols/headless/engine/action_types.go:20-107]()
- **ActionTypeHolder**: [pkg/protocols/headless/engine/action_types.go:201-203]()

---

## DSL Expressions

### DSL Evaluation Engine

The DSL system allows templates to execute complex logic. The core evaluation happens in the `expressions` package, while the available functions are defined in the `dsl` package. Nuclei integrates the `github.com/projectdiscovery/dsl` library to provide a rich set of helper functions.

[pkg/operators/common/dsl/dsl.go:8-15]()

When checking if a variable has undefined parameters (requiring runtime context), Nuclei uses `govaluate.NewEvaluableExpressionWithFunctions` combined with `dsl.HelperFunctions`.

[pkg/protocols/common/expressions/expressions.go:17-23]()

### Helper Functions

The `dsl` package registers specialized functions like `resolve` (for DNS lookups) and `getNetworkPort`.

- **resolve**: Performs DNS queries for various types (A, AAAA, CNAME, etc.) using `dnsclientpool`. [pkg/operators/common/dsl/dsl.go:25-101]()
- **getNetworkPort**: Validates and returns network ports with fallback logic. [pkg/operators/common/dsl/dsl.go:102-115]()

### DSL in Matchers and Extractors

Matchers utilize DSL expressions to evaluate boolean conditions against response data. The `expressions.Evaluate` function handles the discovery and execution of these expressions within string data.

- **Evaluate Implementation**: [pkg/protocols/common/expressions/expressions.go:31-33]()
- **Expression Discovery**: [pkg/protocols/common/expressions/expressions.go:204-210]()

```mermaid
flowchart TD
    subgraph "DSL Evaluation Context"
        [ResponseData] --> [GovEngine]
        [TemplateVars] --> [GovEngine]
        [HelperFuncs] --> [GovEngine]
    end
    
    subgraph "Execution"
        [ExprString] --> [GovEngine]
    end
    
    [GovEngine] --> [FinalResult]

    style ResponseData fill:none
    style TemplateVars fill:none
    style HelperFuncs fill:none
    style GovEngine fill:none
    style ExprString fill:none
    style FinalResult fill:none
```

**Diagram: DSL Evaluation Context and Execution**

Sources: [pkg/protocols/common/expressions/expressions.go:17-23](), [pkg/protocols/common/expressions/expressions.go:46-95](), [pkg/operators/common/dsl/dsl.go:122-124]()

---

## Summary of Type Mapping

| Component | Code Entity | Implementation Path |
|-----------|-------------|---------------------|
| **Variable Map** | `Variable` | `pkg/protocols/common/variables/variables.go` |
| **DSL Functions** | `HelperFunctions` | `pkg/operators/common/dsl/dsl.go` |
| **Expression Evaluator** | `expressions.Eval` | `pkg/protocols/common/expressions/expressions.go` |
| **Action Types (Headless)** | `ActionType` | `pkg/protocols/headless/engine/action_types.go` |
| **JSON Utilities** | `json` wrapper | `pkg/utils/json/doc.go` |
| **Stats Events** | `ScanStatsWorker` | `pkg/scan/events/stats_build.go` |

Sources: [pkg/protocols/common/variables/variables.go:23](), [pkg/protocols/headless/engine/action_types.go:13](), [pkg/operators/common/dsl/dsl.go:18](), [pkg/utils/json/doc.go:1-18](), [pkg/scan/events/stats_build.go:22]()

---

# Page: Workflows

# Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tests/integration/testdata/workflow/race-context-share-template-1.yaml](internal/tests/integration/testdata/workflow/race-context-share-template-1.yaml)
- [internal/tests/integration/testdata/workflow/race-context-share-template-2.yaml](internal/tests/integration/testdata/workflow/race-context-share-template-2.yaml)
- [internal/tests/integration/testdata/workflow/race-context-share-workflow.yaml](internal/tests/integration/testdata/workflow/race-context-share-workflow.yaml)
- [internal/tests/integration/workflow_test.go](internal/tests/integration/workflow_test.go)
- [pkg/core/workflow_execute.go](pkg/core/workflow_execute.go)
- [pkg/core/workflow_execute_test.go](pkg/core/workflow_execute_test.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache.go](pkg/protocols/common/hosterrorscache/hosterrorscache.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go](pkg/protocols/common/hosterrorscache/hosterrorscache_test.go)
- [pkg/protocols/file/request.go](pkg/protocols/file/request.go)
- [pkg/protocols/file/request_test.go](pkg/protocols/file/request_test.go)
- [pkg/protocols/http/request_test.go](pkg/protocols/http/request_test.go)
- [pkg/templates/cluster.go](pkg/templates/cluster.go)
- [pkg/templates/cluster_test.go](pkg/templates/cluster_test.go)
- [pkg/templates/parser_stats.go](pkg/templates/parser_stats.go)
- [pkg/templates/stats.go](pkg/templates/stats.go)
- [pkg/templates/templates_utils.go](pkg/templates/templates_utils.go)
- [pkg/templates/workflows.go](pkg/templates/workflows.go)
- [pkg/workflows/workflows.go](pkg/workflows/workflows.go)

</details>



## Purpose and Scope

Workflows enable complex, multi-step vulnerability scanning by chaining multiple templates together with conditional execution logic. A workflow defines the execution order and conditions under which templates are executed, allowing for sophisticated scanning scenarios that require sequential or conditional template execution based on previous results.

For information about individual template structure and compilation, see [Template Structure and Syntax](3.1). For details about the template execution engine, see [Runner and Execution Flow](2.1).

---

## Workflow Definition Structure

Workflows are defined as special templates that contain a list of template references rather than protocol requests. A workflow template includes the standard template metadata (`id`, `info`) but uses the `workflows` field instead of protocol-specific request definitions.

**Key Characteristics:**

| Property | Description |
|----------|-------------|
| **Mutually Exclusive** | Workflows cannot contain protocol requests (HTTP, DNS, etc.) in the same file. |
| **Template References** | Workflows reference other templates by path or tags. |
| **Conditional Execution** | Templates can be executed conditionally based on matcher results. |
| **Nested Support** | Workflows can reference other workflows and subtemplates recursively. |
| **Shared Context** | Workflows maintain a shared `CookieJar` and input variables across steps. |

The `Workflow` structure is defined in `pkg/workflows/workflows.go` and integrated into the main `Template` struct in `pkg/templates/templates.go`:

[pkg/workflows/workflows.go:13-19]()

```yaml
workflows:
  - template: path/to/template.yaml
    subtemplates:
      - template: conditional-template.yaml
  - tags: cve,critical
    matchers:
      - name: high-severity-match
        subtemplates:
          - template: exploitation-template.yaml
```

**Validation Rules:**

- Empty workflows are invalid; they must specify either a `template` or `tags` [pkg/templates/workflows.go:28-30]().
- Code templates within workflows require the `-code` flag and must be verified [pkg/templates/workflows.go:98-103]().
- Unverified templates are skipped if `DisableUnsignedTemplates` is enabled [pkg/templates/workflows.go:92-96]().
- Templates using HTTP Request signatures must be signed and verified [pkg/templates/workflows.go:113-116]().
- Unverified Javascript templates are skipped to prevent arbitrary code execution in workflows [pkg/templates/workflows.go:105-110]().

**Sources:** [pkg/workflows/workflows.go:13-42](), [pkg/templates/workflows.go:28-30](), [pkg/templates/workflows.go:92-116]()

---

## Workflow Compilation Process

The compilation transforms workflow definitions into executable structures (`ProtocolExecuterPair`) that can orchestrate template execution, recursively compiling all subtemplates.

### Compilation Flow

**Figure: Workflow Recursive Compilation Flow**

```mermaid
graph TB
    ParseWorkflow["compileWorkflow()<br/>(pkg/templates/workflows.go:15)"]
    IterateSteps["Iterate workflow.Workflows"]
    ParseStep["parseWorkflow()<br/>(pkg/templates/workflows.go:25)"]
    ResolvePaths["Resolve Template Paths<br/>(model.WorkflowLoader)"]
    CompileTemplate["Parse Template<br/>(pkg/templates/workflows.go:77)"]
    CheckSub["Has Subtemplates?"]
    CheckMatch["Has Matchers?"]
    RecurseSub["Recursive parseWorkflow()"]
    CompileMatcher["matcher.Compile()<br/>(pkg/workflows/workflows.go:87)"]
    CreateExecuter["Create ProtocolExecuterPair<br/>(pkg/templates/workflows.go:140)"]

    ParseWorkflow --> IterateSteps
    IterateSteps --> ParseStep
    ParseStep --> ResolvePaths
    ResolvePaths --> CompileTemplate
    CompileTemplate --> CreateExecuter
    CreateExecuter --> CheckSub
    CheckSub -->|Yes| RecurseSub
    CheckSub -->|No| CheckMatch
    CheckMatch -->|Yes| CompileMatcher
    CompileMatcher --> RecurseSub
```

**Sources:** [pkg/templates/workflows.go:15-57](), [pkg/templates/workflows.go:60-141](), [pkg/workflows/workflows.go:87-98]()

### Compilation Details

1. **Path Resolution**: Templates are resolved using a `model.WorkflowLoader`. If `tags` are provided, it fetches paths via `GetTemplatePathsByTags`. If a `template` string is provided, it uses `GetTemplatePaths` [pkg/templates/workflows.go:63-68]().
2. **Recursive Parsing**: The `parseWorkflow` function calls itself for any entries in `Subtemplates` or `Matchers.Subtemplates` [pkg/templates/workflows.go:37-55]().
3. **Executer Mapping**: Compiled templates are wrapped in a `ProtocolExecuterPair` which stores the `protocols.Executer`, `ExecutorOptions`, and `TemplateType` [pkg/templates/workflows.go:140-144]().
4. **Clustering**: Templates within a workflow step are passed through `ClusterTemplates` to optimize identical requests [pkg/templates/workflows.go:138]().

**Sources:** [pkg/templates/workflows.go:60-148](), [pkg/templates/cluster.go:127-173]()

---

## Workflow Execution Engine

The execution logic resides in `pkg/core/workflow_execute.go`. It handles the recursive execution of steps and the propagation of extracted values.

### Data Flow and Context

When a workflow starts, a global `cookiejar.New` is called to create a jar shared across all steps [pkg/core/workflow_execute.go:23-26](). Each step receives a `scan.ScanContext` which is cloned for subtemplates to prevent parallel execution interference [pkg/core/workflow_execute.go:142]().

### Conditional Logic and Chaining

**Figure: Runtime Step Execution Logic**

```mermaid
graph TD
    StartStep["runWorkflowStep()<br/>(pkg/core/workflow_execute.go:50)"]
    CheckMatchers{"Has Matchers?"}
    ExecuteMain["Execute Template<br/>(executer.Executer.Execute)"]
    CaptureResults["OnResult Callback<br/>(Capture Extracts)"]
    CheckSub{"Has Subtemplates?"}
    MatchCondition{"Matcher.Match()?"}
    RunSub["Run Subtemplate<br/>(Recursive)"]

    StartStep --> CheckMatchers
    CheckMatchers -->|No| ExecuteMain
    ExecuteMain --> CaptureResults
    CaptureResults --> CheckSub
    CheckSub -->|Yes| RunSub

    CheckMatchers -->|Yes| ExecuteMain
    ExecuteMain --> CaptureResults
    CaptureResults --> MatchCondition
    MatchCondition -->|True| RunSub
```

**Sources:** [pkg/core/workflow_execute.go:50-177]()

### Value Sharing and Extraction

Workflows allow templates to share data. Values extracted by a parent template are automatically added to the `ScanContext` for subsequent steps:

1. **Extraction**: The `OnResult` callback in `runWorkflowStep` iterates through `event.OperatorsResult.Extracts` [pkg/core/workflow_execute.go:70-71]().
2. **Normalization**: Single values are set directly; multi-value extracts are set both as slices and indexed keys (e.g., `key0`, `key1`) [pkg/core/workflow_execute.go:72-85]().
3. **Propagation**: The `ctx.Input.Set(k, v)` call ensures these variables are available for the next template's execution [pkg/core/workflow_execute.go:84]().
4. **Syncing**: Before executing a step, `syncWorkflowInputToTemplateCtx` merges all collected workflow values into the template's context [pkg/core/workflow_execute.go:179-190]().

**Sources:** [pkg/core/workflow_execute.go:61-88](), [pkg/core/workflow_execute.go:118-128](), [pkg/core/workflow_execute.go:179-190]()

---

## Advanced Workflow Features

### Host Errors Caching
Workflows integrate with the `hosterrorscache`. If a workflow step fails, the failure is recorded via `MarkFailedOrRemove` to track host health and potentially skip unresponsive targets [pkg/core/workflow_execute.go:97-99]().

### Concurrency Management
Workflows use a `syncutil.AdaptiveWaitGroup` to manage parallel execution of subtemplates. If `TemplateThreads` is set to 1, the engine automatically increases it to 2 to prevent deadlocks when a parent template waits for a subtemplate [pkg/core/workflow_execute.go:30-34]().

### Clustering in Workflows
During compilation, `ClusterTemplates` is called to merge identical HTTP, DNS, or SSL requests from multiple templates into a single `ClusterExecuter` [pkg/templates/cluster.go:127-173](). This optimization saves network resources when a workflow triggers many similar templates [pkg/templates/workflows.go:138]().

**Sources:** [pkg/core/workflow_execute.go:30-34](), [pkg/core/workflow_execute.go:97-99](), [pkg/templates/cluster.go:127-173](), [pkg/templates/workflows.go:138]()

---

## Code Entity Mapping

### Key Classes and Functions

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Engine** | `Engine.executeWorkflow` | Root entry point for starting a workflow execution tree [pkg/core/workflow_execute.go:19](). |
| **Step Runner** | `Engine.runWorkflowStep` | Recursive function that handles template execution, matching, and subtemplate triggers [pkg/core/workflow_execute.go:50](). |
| **Compiler** | `compileWorkflow` | Orchestrates the transformation of YAML definitions into executable protocol pairs [pkg/templates/workflows.go:15](). |
| **Executer Pair** | `ProtocolExecuterPair` | Links a protocol executer with the specific options and type for workflow execution [pkg/workflows/workflows.go:45](). |
| **Matcher** | `workflows.Matcher` | Defines the logic to evaluate if template results should trigger subtemplates [pkg/workflows/workflows.go:52](). |

**Sources:** [pkg/core/workflow_execute.go:19](), [pkg/core/workflow_execute.go:50](), [pkg/templates/workflows.go:15](), [pkg/workflows/workflows.go:45](), [pkg/workflows/workflows.go:52]()

### Execution Logic Diagram

```mermaid
sequenceDiagram
    participant E as core.Engine
    participant W as workflows.Workflow
    participant T as workflows.WorkflowTemplate
    participant EX as protocols.Executer

    E->>W: executeWorkflow(ctx, workflow)
    Note over E,W: Initialize Shared CookieJar (pkg/core/workflow_execute.go:23)
    W->>E: runWorkflowStep(template)
    E->>EX: ExecuteWithResults(ctx)
    EX-->>E: InternalWrappedEvent (pkg/core/workflow_execute.go:118)
    Note over E: OnResult: Extract variables & check Matchers (pkg/core/workflow_execute.go:123)
    alt Matcher Success
        E->>E: runWorkflowStep(subtemplate) (pkg/core/workflow_execute.go:143)
    end
    E-->>W: Return Match Status
```

**Sources:** [pkg/core/workflow_execute.go:19-177]()

---

# Page: Flow Orchestration

# Flow Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/nuclei_sdk.go](internal/server/nuclei_sdk.go)
- [pkg/input/formats/burp/burp.go](pkg/input/formats/burp/burp.go)
- [pkg/input/formats/burp/burp_test.go](pkg/input/formats/burp/burp_test.go)
- [pkg/input/formats/json/json.go](pkg/input/formats/json/json.go)
- [pkg/input/formats/json/json_test.go](pkg/input/formats/json/json_test.go)
- [pkg/input/formats/yaml/multidoc.go](pkg/input/formats/yaml/multidoc.go)
- [pkg/input/formats/yaml/multidoc_test.go](pkg/input/formats/yaml/multidoc_test.go)
- [pkg/input/formats/yaml/ytt.go](pkg/input/formats/yaml/ytt.go)
- [pkg/js/CONTRIBUTE.md](pkg/js/CONTRIBUTE.md)
- [pkg/protocols/offlinehttp/request.go](pkg/protocols/offlinehttp/request.go)
- [pkg/protocols/offlinehttp/request_export_test.go](pkg/protocols/offlinehttp/request_export_test.go)
- [pkg/scan/scan_context.go](pkg/scan/scan_context.go)
- [pkg/tmplexec/exec.go](pkg/tmplexec/exec.go)
- [pkg/tmplexec/flow/README.md](pkg/tmplexec/flow/README.md)
- [pkg/tmplexec/flow/flow_executor.go](pkg/tmplexec/flow/flow_executor.go)
- [pkg/tmplexec/flow/flow_executor_test.go](pkg/tmplexec/flow/flow_executor_test.go)
- [pkg/tmplexec/flow/flow_internal.go](pkg/tmplexec/flow/flow_internal.go)
- [pkg/tmplexec/generic/exec.go](pkg/tmplexec/generic/exec.go)
- [pkg/tmplexec/interface.go](pkg/tmplexec/interface.go)
- [pkg/tmplexec/multiproto/multi.go](pkg/tmplexec/multiproto/multi.go)
- [pkg/tmplexec/multiproto/multi_test.go](pkg/tmplexec/multiproto/multi_test.go)
- [pkg/tmplexec/utils/utils.go](pkg/tmplexec/utils/utils.go)

</details>



Flow orchestration is a JavaScript-based template execution engine introduced in Nuclei v3 that enables conditional execution and multi-protocol request orchestration. It allows template authors to write complex logic for controlling request execution order, iterating over data, and implementing conditional checks using JavaScript (ECMAScript 5.1) via the `goja` runtime. [pkg/tmplexec/exec.go:43-51](), [pkg/tmplexec/flow/flow_executor.go:11-12]()

---

## Overview

The `flow` field in templates contains JavaScript code that orchestrates the execution of protocol requests. Instead of executing all requests sequentially, flow allows templates to:

- **Conditional Logic:** Execute requests based on previous results (e.g., `http(0) && http(1)`). [pkg/tmplexec/flow/flow_executor_test.go:110-150]()
- **Data Iteration:** Loop over extracted values from one protocol and use them as input for another. [pkg/tmplexec/flow/flow_executor.go:172-180]()
- **Multi-Step Chains:** Implement complex attack chains (e.g., DNS lookup -> SSL check -> HTTP exploit). [pkg/tmplexec/flow/flow_executor.go:63-92]()
- **Unified Context:** Share data between requests using a synchronized template context. [pkg/tmplexec/flow/flow_executor.go:157-158]()

**Sources:** [pkg/tmplexec/flow/flow_executor.go:1-107](), [pkg/tmplexec/flow/flow_executor_test.go:51-108]()

---

## Flow Architecture

The following diagram illustrates how the `FlowExecutor` bridges the YAML template definition with the JavaScript execution environment.

**Natural Language to Code Entity Space: Flow Orchestration**
```mermaid
graph TB
    subgraph "YAML Definition"
        Tmpl["Template (pkg/templates.Template)"]
        FlowField["flow (string)"]
        HTTPField["http ([]protocols.Request)"]
        DNSField["dns ([]protocols.Request)"]
    end

    subgraph "Execution Logic (pkg/tmplexec/flow)"
        Exec["FlowExecutor struct"]
        VM["goja.Program (Compiled JS)"]
        ProtoMap["allProtocols map[string][]protocols.Request"]
        Funcs["protoFunctions map[string]goja.Callable"]
    end

    Tmpl --> FlowField
    Tmpl --> HTTPField
    Tmpl --> DNSField

    FlowField -->|"Compiles to"| VM
    HTTPField -->|"Mapped in"| ProtoMap
    DNSField -->|"Mapped in"| ProtoMap
    
    Exec --> VM
    Exec --> ProtoMap
    Exec --> Funcs
    
    Funcs -->|"Invokes"| ProtoMap
```
**Sources:** [pkg/tmplexec/exec.go:41-61](), [pkg/tmplexec/flow/flow_executor.go:38-57](), [pkg/tmplexec/flow/flow_executor.go:163-170]()

---

## Protocol Function Bindings

Protocol functions are JavaScript bindings (e.g., `http()`, `dns()`, `ssl()`, `tcp()`) registered during the `FlowExecutor.Compile()` phase. These functions allow the JS runtime to trigger Nuclei's protocol engines. [pkg/tmplexec/flow/flow_executor.go:161-163]()

**Data Flow: Protocol Invocation**
```mermaid
graph LR
    subgraph "JS Runtime (goja)"
        Call["http('0')"]
    end

    subgraph "FlowExecutor (pkg/tmplexec/flow)"
        Handler["protoFunctions['http']"]
        ReqExec["requestExecutor()"]
    end

    subgraph "Protocol Engine (pkg/protocols)"
        Req["protocols.Request.ExecuteWithResults"]
        Context["scan.ScanContext"]
    end

    Call --> Handler
    Handler --> ReqExec
    ReqExec --> Req
    Req -->|"Result Callback"| Context
    Context -->|"Boolean"| Call
```

### Execution Behavior
1. **ID Resolution:** The executor accepts request IDs (strings) or indices (integers as strings). If no ID is provided, it executes all requests for that protocol in sequence. [pkg/tmplexec/flow/flow_internal.go:33-61]()
2. **Input Transformation:** The `InputHelper` automatically transforms the target input to match the protocol requirements (e.g., stripping `https://` for a DNS request). [pkg/tmplexec/flow/flow_internal.go:39-44]()
3. **Matcher Status:** The function returns `true` if:
    - A matcher was triggered. [pkg/tmplexec/flow/flow_internal.go:117-117]()
    - The request has no matchers but executed successfully (implicit success). [pkg/tmplexec/flow/flow_internal.go:118-122]()
4. **Variable Sync:** After every call, the `template` object in JavaScript is updated with the latest variables from the template context. [pkg/tmplexec/flow/flow_internal.go:19-29]()

**Sources:** [pkg/tmplexec/flow/flow_executor.go:161-170](), [pkg/tmplexec/flow/flow_internal.go:18-94](), [pkg/tmplexec/flow/flow_internal.go:105-145]()

---

## Template Context and Variable Handling

Flow orchestration maintains a unified state across all protocol executions for a single target.

### Initialization
During `FlowExecutor.Compile()`, the engine evaluates and merges:
- **Variables:** Defined in the `variables` block. [pkg/tmplexec/flow/flow_executor.go:126-127]()
- **Constants:** Defined in the `constants` block. [pkg/tmplexec/flow/flow_executor.go:120-120]()
- **Payloads:** Built from CLI options. [pkg/tmplexec/flow/flow_executor.go:118-118]()
- **Files:** If a variable value points to a valid file path, the content is loaded. [pkg/tmplexec/flow/flow_executor.go:132-140]()

### Dynamic Value Extraction
When an extractor with `internal: true` is triggered, its values are added to the template context:
- **Flattening:** If only one value is found, it is stored as a string and marked for potential flattening. [pkg/tmplexec/flow/flow_internal.go:124-130]()
- **Slices:** Multiple values are stored as an array, accessible via `template.variable_name` in JS. [pkg/tmplexec/flow/flow_internal.go:132-133]()

**Sources:** [pkg/tmplexec/flow/flow_executor.go:111-159](), [pkg/tmplexec/flow/flow_internal.go:105-145](), [pkg/tmplexec/multiproto/multi.go:115-136]()

---

## JavaScript Helpers and Global Functions

The Nuclei JS runtime provides several helpers specifically for flow orchestration and debugging.

| Function | Description | Source |
| :--- | :--- | :--- |
| `iterate(val)` | Helper to ensure a value is an array, facilitating loops over extracted data. | [pkg/tmplexec/flow/flow_executor.go:172-180]() |
| `log(msg)` | Prints a message or object to stdout for debugging. | [pkg/tmplexec/flow/flow_executor.go:182-189]() |
| `set(k, v)` | Manually updates the template context. | [pkg/tmplexec/flow/flow_executor.go:191-193]() |
| `template` | Global object containing all current template variables. | [pkg/tmplexec/flow/flow_internal.go:29-29]() |

**Sources:** [pkg/tmplexec/flow/flow_executor.go:161-200](), [pkg/tmplexec/flow/flow_internal.go:19-29]()

---

## Multi-Protocol Intelligence Gathering

Flow orchestration is designed for "Intelligence Gathering" where one protocol discovers data used by another.

### Execution Flow Implementation
1. `FlowExecutor` groups all requests by type into `allProtocols`. [pkg/tmplexec/flow/flow_executor.go:64-93]()
2. For every `Target x Template` pair, a new `FlowExecutor` is instantiated and executed. [pkg/tmplexec/exec.go:197-202]()
3. `ScanContext` tracks events, errors, and warnings across the flow. [pkg/scan/scan_context.go:22-44]()
4. `protocolResultCallback` ensures that if any step matches, the overall template result is updated. [pkg/tmplexec/flow/flow_internal.go:105-115]()

**Sources:** [pkg/tmplexec/exec.go:127-148](), [pkg/tmplexec/flow/flow_executor.go:38-57](), [pkg/tmplexec/flow/flow_internal.go:105-145](), [pkg/scan/scan_context.go:69-90]()

---

# Page: Protocol Handlers

# Protocol Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/dns/operators.go](pkg/protocols/dns/operators.go)
- [pkg/protocols/file/operators.go](pkg/protocols/file/operators.go)
- [pkg/protocols/headless/operators.go](pkg/protocols/headless/operators.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/network/operators.go](pkg/protocols/network/operators.go)
- [pkg/protocols/offlinehttp/operators.go](pkg/protocols/offlinehttp/operators.go)
- [pkg/protocols/offlinehttp/operators_test.go](pkg/protocols/offlinehttp/operators_test.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)

</details>



Protocol Handlers are the core execution units of Nuclei, enabling the engine to communicate over diverse network layers. They provide a unified interface for template execution while encapsulating protocol-specific implementation details, such as connection pooling, handshake logic, and response parsing.

## Overview

Protocol Handlers serve as the bridge between the declarative YAML template syntax and concrete network operations. Each handler translates template fields into protocol-specific requests, manages the lifecycle of those requests, and processes the resulting data through the matchers and extractors defined in the template.

Nuclei supports a wide array of protocols to ensure comprehensive security testing coverage:

- **HTTP/HTTPS**: Comprehensive web testing including raw requests, fuzzing, and pipeline mode.
- **DNS**: Record enumeration and resolver testing for A, AAAA, CNAME, MX, TXT, etc. [pkg/protocols/dns/dns.go:39-39]()
- **Network (TCP/UDP)**: Raw socket communication with hex support and multi-step interactions. [SYNTAX-REFERENCE.md:220-226]()
- **SSL/TLS**: Handshake analysis, certificate extraction, and cipher suite enumeration. [SYNTAX-REFERENCE.md:285-292]()
- **WebSocket**: Full-duplex communication testing and message frame analysis. [SYNTAX-REFERENCE.md:298-305]()
- **WHOIS**: Domain registration data retrieval. [SYNTAX-REFERENCE.md:310-318]()
- **Code**: Multi-engine execution (Python, Shell, etc.) via `gozero`. [pkg/protocols/code/code.go:64-77]()
- **JavaScript**: Embedded JS execution using the `goja` runtime and custom protocol libraries. [pkg/protocols/javascript/js.go:68-69]()
- **Headless**: Browser-based automation and DOM interaction using Chromium. [SYNTAX-REFERENCE.md:272-279]()

Sources: [pkg/protocols/protocols.go:133-143](), [SYNTAX-REFERENCE.md:5-357]()

## Core Interfaces

The protocol system relies on two primary interfaces defined in `pkg/protocols/protocols.go`. These interfaces ensure that the engine can treat different protocols polymorphically.

### The Executer Interface
The `Executer` is responsible for the high-level orchestration of a template's protocol blocks. It handles compilation of the template logic and manages the execution flow across targets.

```mermaid
classDiagram
    class Executer {
        <<interface>>
        +Compile() error
        +Requests() int
        +Execute(ctx *ScanContext) (bool, error)
        +ExecuteWithResults(ctx *ScanContext) ([]*ResultEvent, error)
    }
    note for Executer "Implemented by template executors \nthat manage protocol blocks"
```

### The Request Interface
The `Request` interface (not explicitly defined as a single named interface in the provided snippet but implemented by protocol request structs) defines how an individual request is built and executed. For example, every protocol request must implement a `Compile` and `ExecuteWithResults` logic to be compatible with the engine.

Sources: [pkg/protocols/protocols.go:48-58](), [pkg/protocols/dns/dns.go:140-145](), [pkg/protocols/code/code.go:86-90]()

## Protocol Handler Architecture

The architecture maps declarative template fields to internal Go structures. Each protocol (HTTP, DNS, Code, etc.) defines its own `Request` struct that mirrors the YAML schema.

### From Template to Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace_YAML"
        TPL["Template_YAML"]
        HTTP_B["http_block"]
        DNS_B["dns_block"]
        CODE_B["code_block"]
        JS_B["javascript_block"]
    end

    subgraph "CodeEntitySpace_Go"
        direction TB
        EO["ExecutorOptions_struct"]
        
        subgraph "Implementations"
            HR["http.Request"]
            DR["dns.Request"]
            CR["code.Request"]
            JR["javascript.Request"]
        end
    end

    TPL --> EO
    HTTP_B --> HR
    DNS_B --> DR
    CODE_B --> CR
    JS_B --> JR
    
    EO -- injected_into --> HR
    EO -- injected_into --> DR
    EO -- injected_into --> CR
    EO -- injected_into --> JR
```

Sources: [pkg/protocols/protocols.go:71-160](), [pkg/protocols/dns/dns.go:23-102](), [pkg/protocols/code/code.go:55-83](), [pkg/protocols/javascript/js.go:46-101]()

## Execution Flow

When a template is executed, the protocol handler follows a structured pipeline:

1.  **Compilation**: The `Compile()` method initializes payload generators, compiles regex matchers, and prepares protocol clients. [pkg/protocols/dns/dns.go:140-150]()
2.  **Pre-Condition Evaluation**: For protocols like `code` and `javascript`, a `pre-condition` block may be evaluated before execution. [pkg/protocols/code/code.go:68-68](), [pkg/protocols/javascript/js.go:62-62]()
3.  **Variable Evaluation**: Template variables and constants are merged into the request context. [pkg/js/compiler/compiler.go:58-61]()
4.  **Network I/O**: The handler performs the actual network operation (e.g., DNS lookup or HTTP request).
5.  **Response Transformation**: Raw responses are converted into an `InternalEvent` (DSL Map) for matching and extraction. [pkg/protocols/offlinehttp/operators.go:105-131]()

### Request Pipeline Diagram

```mermaid
sequenceDiagram
    participant E as Executer
    participant R as Request_Handler
    participant P as Payload_Generator
    participant O as Operators_Engine

    E->>R: Compile(ExecutorOptions)
    R->>P: New(Payloads)
    E->>R: ExecuteWithResults(target)
    R->>R: responseToDSLMap()
    R->>O: Match/Extract(InternalEvent)
    O-->>R: Result
    R-->>E: ResultEvent
```

Sources: [pkg/protocols/javascript/js.go:104-135](), [pkg/protocols/offlinehttp/operators.go:21-48]()

## Protocol-Specific Details

For in-depth technical documentation on each protocol's implementation, refer to the following child pages:

- **[HTTP Protocol](#4.1)**: Details on request building, methods, and the `retryablehttp` integration.
- **[DNS Protocol](#4.2)**: Details on `retryabledns` integration and support for various record types like `A`, `CNAME`, `TXT`. [pkg/protocols/dns/dns_types.go:15-53]()
- **[Network and TCP Protocol](#4.3)**: Details on raw socket communication and hex support.
- **[SSL/TLS Protocol](#4.4)**: Details on certificate metadata extraction and handshake analysis.
- **[WebSocket Protocol](#4.5)**: Details on full-duplex message frame analysis.
- **[Code and JavaScript Protocols](#4.6)**: Details on the `gozero` multi-engine execution and `goja` JS runtime with `Init` and `PreCondition` blocks. [pkg/protocols/code/code.go:64-77](), [pkg/protocols/javascript/js.go:58-69]()
- **[Headless Browser Protocol](#4.7)**: Details on Chromium-based browser automation and DOM interaction.

## Shared Resources

Protocol handlers share several critical resources managed via the `ExecutorOptions` struct:
- **Rate Limiter**: Controls the velocity of outgoing requests. [pkg/protocols/protocols.go:98-98]()
- **Interactsh Client**: Facilitates out-of-band interaction detection. [pkg/protocols/protocols.go:106-106]()
- **Host Errors Cache**: Prevents scanning unresponsive hosts. [pkg/protocols/protocols.go:108-108]()
- **Custom Fastdialer**: Provides high-performance DNS resolution and connection dialing. [pkg/protocols/protocols.go:157-157]()
- **AuthProvider**: Manages authentication strategies across requests. [pkg/protocols/protocols.go:145-145]()
- **JS Compiler**: Provides the execution environment for JavaScript-based logic. [pkg/protocols/protocols.go:141-143]()

Sources: [pkg/protocols/protocols.go:72-160]()

---

# Page: HTTP Protocol

# HTTP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/tests/integration/http_test.go](internal/tests/integration/http_test.go)
- [internal/tests/integration/testdata/protocols/http/tls-metadata.yaml](internal/tests/integration/testdata/protocols/http/tls-metadata.yaml)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/dns/cluster.go](pkg/protocols/dns/cluster.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/build_request_test.go](pkg/protocols/http/build_request_test.go)
- [pkg/protocols/http/cluster.go](pkg/protocols/http/cluster.go)
- [pkg/protocols/http/cluster_test.go](pkg/protocols/http/cluster_test.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/httpclientpool/clientpool_test.go](pkg/protocols/http/httpclientpool/clientpool_test.go)
- [pkg/protocols/http/httpclientpool/http_to_https_tracker.go](pkg/protocols/http/httpclientpool/http_to_https_tracker.go)
- [pkg/protocols/http/httpclientpool/http_to_https_tracker_test.go](pkg/protocols/http/httpclientpool/http_to_https_tracker_test.go)
- [pkg/protocols/http/httpclientpool/perhost_ratelimit_pool_close_test.go](pkg/protocols/http/httpclientpool/perhost_ratelimit_pool_close_test.go)
- [pkg/protocols/http/operators.go](pkg/protocols/http/operators.go)
- [pkg/protocols/http/raw/raw.go](pkg/protocols/http/raw/raw.go)
- [pkg/protocols/http/raw/raw_test.go](pkg/protocols/http/raw/raw_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/protocols/http/tls_metadata.go](pkg/protocols/http/tls_metadata.go)
- [pkg/protocols/http/tls_metadata_test.go](pkg/protocols/http/tls_metadata_test.go)
- [pkg/protocols/http/utils.go](pkg/protocols/http/utils.go)
- [pkg/protocols/http/utils_test.go](pkg/protocols/http/utils_test.go)
- [pkg/protocols/http/validate.go](pkg/protocols/http/validate.go)
- [pkg/protocols/http/validate_test.go](pkg/protocols/http/validate_test.go)
- [pkg/templates/parser_purge_test.go](pkg/templates/parser_purge_test.go)

</details>



The HTTP protocol handler is a core component of Nuclei, responsible for executing HTTP-based scanning and vulnerability discovery. This page documents the architecture, components, and capabilities of the HTTP protocol implementation in Nuclei.

## Overview

The HTTP protocol handler enables Nuclei to send HTTP requests to target systems and analyze responses to identify vulnerabilities. It supports a wide range of features including various methods, custom headers, raw requests, advanced execution modes (race, pipeline), and fuzzing.

```mermaid
flowchart TD
    subgraph "HTTP Protocol Handler [pkg/protocols/http]"
        direction LR
        Request["Request Struct"] --> Compile["Compile()"]
        Compile --> Execute["ExecuteWithResults()"]
        Execute --> Generator["requestGenerator"]
        Generator --> Make["Make()"]
        Make --> HTTPClient["httpclientpool"]
    end

    subgraph "Execution Logic"
        Make --> Standard["executeRequest"]
        Make --> Race["executeRaceRequest"]
        Make --> Parallel["executeParallelHTTP"]
    end

    subgraph "External Systems"
        FastDialer["fastdialer"]
        Interactsh["interactsh"]
    end

    HTTPClient --> FastDialer
    Make --> Interactsh
```

Sources: [pkg/protocols/http/http.go:33-125](), [pkg/protocols/http/request.go:70-73](), [pkg/protocols/http/build_request.go:157-195]()

## HTTP Request Structure

The HTTP protocol handler is defined by the `Request` struct, which encapsulates all configuration needed to perform scanning.

### Core Request Attributes

| Attribute | Description |
|-----------|-------------|
| `Path` | URLs or paths to send requests to. Supports variables. |
| `Raw` | HTTP Requests in Raw format for precise control. |
| `Method` | HTTP Request Method (GET, POST, etc.). |
| `Headers` | HTTP Headers to send with the request. |
| `Body` | Optional parameter containing the HTTP Request body. |
| `Payloads` | Dynamic payloads for the current request. |
| `RaceNumberRequests` | Number of times to send a request in Race Condition attacks. |
| `Threads` | Number of threads to use for sending requests (Connection Pooling). |
| `Pipeline` | Enables HTTP Muxing/Pipelining for performance. |

```mermaid
classDiagram
    class Request {
        +Operators Operators
        +Path []string
        +Raw []string
        +ID string
        +AttackType AttackTypeHolder
        +Method HTTPMethodTypeHolder
        +Body string
        +Payloads map[string]interface{}
        +Headers map[string]string
        +RaceNumberRequests int
        +Threads int
        +Unsafe bool
        +Pipeline bool
        +Type() ProtocolType
        +Compile(options) error
        +ExecuteWithResults(input, metadata, previous, callback) error
    }

    class generatedRequest {
        +original *Request
        +request *retryablehttp.Request
        +rawRequest *raw.Request
        +pipelinedClient *rawhttp.PipelineClient
        +dynamicValues map[string]interface{}
        +URL() string
        +ApplyAuth(provider)
    }

    Request ..> generatedRequest : creates via generator
```

Sources: [pkg/protocols/http/http.go:33-125](), [pkg/protocols/http/build_request.go:77-91]()

## Execution Flow and Request Generation

The execution flow starts with `ExecuteWithResults`, which initializes a `requestGenerator`. This generator handles the logic of merging payloads, resolving variables, and creating individual `generatedRequest` objects.

### Request Generator Logic
The `requestGenerator` iterates through all combinations of paths and payloads based on the `AttackType` (batteringram, pitchfork, clusterbomb).

1.  **Variable Resolution**: Replaces `{{BaseURL}}`, `{{Hostname}}`, and custom variables using `expressions.Evaluate` [pkg/protocols/http/build_request.go:195-200]().
2.  **Interactsh Integration**: Replaces `{{interactsh-url}}` placeholders with unique OAST URLs during the `Make` process [pkg/protocols/http/build_request.go:159-165]().
3.  **Auth Application**: Applies `AuthProvider` strategies (Basic, Bearer, etc.) to the generated request, supporting both standard and raw HTTP formats [pkg/protocols/http/build_request.go:120-143]().
4.  **Rate Limiting**: Requests are passed through `rateLimitTake` which handles both global and per-host rate limiting via `httpclientpool` [pkg/protocols/http/request.go:76-89]().

```mermaid
sequenceDiagram
    participant R as Request
    participant G as requestGenerator
    participant M as Make()
    participant C as HTTP Client

    R->>G: newGenerator()
    loop For each payload/path
        G->>M: Make(ctx, input, data, payloads)
        M->>M: Resolve Variables & Interactsh
        M->>M: Apply Auth Strategies
        M-->>G: generatedRequest
        G->>C: executeRequest()
    end
```

Sources: [pkg/protocols/http/request.go:76-89](), [pkg/protocols/http/build_request.go:157-215]()

## Advanced Execution Modes

### Race Condition Testing
Enabled via the `race_count` field. It pre-generates all requests and attempts to fire them simultaneously using a `NonBlockingSPMHandler` (Stop-at-first-match) to manage synchronization and concurrency [pkg/protocols/http/request.go:92-167]().

Sources: [pkg/protocols/http/request.go:92-183]()

### Pipeline Mode
Uses `rawhttp.PipelineClient` to send multiple requests over a single TCP connection. This is highly efficient for large-scale path discovery where the server supports HTTP/1.1 pipelining. The handler manages `PipelineConcurrentConnections` and `PipelineRequestsPerConnection` [pkg/protocols/http/http.go:106-116]().

Sources: [pkg/protocols/http/request.go:318-439](), [pkg/protocols/http/http.go:106-116]()

### Raw and Unsafe Requests
Nuclei allows sending "Unsafe" requests where the HTTP library does not validate or modify the raw bytes. This is crucial for smuggling and malformed request testing.
- **Raw Requests**: Defined in the `raw` field [pkg/protocols/http/http.go:51]().
- **Unsafe Parsing**: The `raw.Parse` function handles merging paths into raw requests while preserving malformed structures if `unsafe: true` [pkg/protocols/http/raw/raw.go:35-126]().
- **Self-Contained Requests**: Handled by `ParseRawRequest`, requiring a `Host` header if the path is relative [pkg/protocols/http/raw/raw.go:163-188]().

Sources: [pkg/protocols/http/raw/raw.go:35-159](), [pkg/protocols/http/http.go:51-59](), [pkg/protocols/http/raw/raw.go:163-188]()

## Resource Management and Performance

### HTTP Client Pool
Nuclei uses a global pool to cache and reuse `retryablehttp.Client` instances. Clients are indexed by a hash of their `Configuration` (threads, redirects, cookie jar settings) to maximize connection reuse [pkg/protocols/http/httpclientpool/clientpool.go:181-228]().

Sources: [pkg/protocols/http/httpclientpool/clientpool.go:181-228](), [pkg/protocols/http/httpclientpool/clientpool.go:100-102]()

### Connection Tracking
The `connTrackingTransport` wraps the standard round tripper to monitor connection reuse. It increments `New` and `Reused` counters globally and per-host using `httptrace.GotConn` [pkg/protocols/http/httpclientpool/clientpool.go:119-139]().

Sources: [pkg/protocols/http/httpclientpool/clientpool.go:43-92](), [pkg/protocols/http/httpclientpool/clientpool.go:119-139]()

### Dialers and Network Policy
All HTTP requests go through `fastdialer.Dialer`. The `protocolstate` package initializes these dialers, enforcing network policies (e.g., denying local network access) and handling custom DNS resolvers [pkg/protocols/common/protocolstate/state.go:90-114]().

Sources: [pkg/protocols/common/protocolstate/state.go:90-212](), [pkg/protocols/http/request.go:22-35]()

## Response Processing and DSL Mapping

Once a response is received, it is converted into a DSL-compatible map for matchers and extractors via `responseToDSLMap` [pkg/protocols/http/operators.go:110-142](). The `MaxBodyRead` constant limits the amount of data read into memory to 10MB by default [pkg/protocols/http/request.go:63]().

| Key | Source |
|-----|--------|
| `body` | Response body (limited by `MaxBodyRead`) |
| `all_headers` | Full raw header string |
| `status_code` | HTTP Status integer |
| `content_length` | Calculated using header or body length [pkg/protocols/http/operators.go:134]() |
| `request` | The raw request sent (generated via `dump` function) |
| `duration` | Request execution time in seconds |

Sources: [pkg/protocols/http/request.go:63](), [pkg/protocols/http/operators.go:110-142](), [pkg/protocols/http/utils.go:14-29]()

---

# Page: DNS Protocol

# DNS Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/external/customtemplates/github.go](pkg/external/customtemplates/github.go)
- [pkg/external/customtemplates/github_test.go](pkg/external/customtemplates/github_test.go)
- [pkg/js/libs/fs/fs.go](pkg/js/libs/fs/fs.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/dns/dnsclientpool/clientpool.go](pkg/protocols/dns/dnsclientpool/clientpool.go)
- [pkg/protocols/dns/request.go](pkg/protocols/dns/request.go)
- [pkg/protocols/network/request.go](pkg/protocols/network/request.go)
- [pkg/protocols/ssl/ssl.go](pkg/protocols/ssl/ssl.go)
- [pkg/protocols/websocket/websocket.go](pkg/protocols/websocket/websocket.go)
- [pkg/protocols/whois/whois.go](pkg/protocols/whois/whois.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)

</details>



## Overview

The DNS protocol handler in Nuclei enables automated DNS queries and validation of DNS records. This protocol allows templates to perform DNS lookups, trace resolution paths, enumerate records, and detect DNS-related misconfigurations or vulnerabilities.

This document covers DNS protocol-specific features. For information about general template structure, see [Template Structure and Syntax](#3.1). For operator usage (matchers/extractors), see [Matchers and Extractors](#3.4).

Sources: [pkg/protocols/dns/dns.go:1-123](), [SYNTAX-REFERENCE.md:158-182]()

## DNS Request Structure

DNS requests are defined in templates using the `dns` key. The `Request` struct [pkg/protocols/dns/dns.go:23-102]() implements the protocol logic and contains all DNS-specific configuration.

### Core DNS Request Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `name` | string | required | Hostname to query (supports variables like `{{FQDN}}`) [pkg/protocols/dns/dns.go:36]() |
| `type` | DNSRequestTypeHolder | required | DNS query type (A, AAAA, CNAME, MX, TXT, etc.) [pkg/protocols/dns/dns.go:39]() |
| `class` | string | `inet` | DNS class: `inet`, `csnet`, `chaos`, `hesiod`, `none`, `any` [pkg/protocols/dns/dns.go:51]() |
| `recursion` | bool | `true` | Enable recursive DNS resolution [pkg/protocols/dns/dns.go:99]() |
| `retries` | int | `3` | Number of retry attempts for failed queries [pkg/protocols/dns/dns.go:57]() |
| `id` | string | empty | Optional identifier for request tracking [pkg/protocols/dns/dns.go:28]() |
| `resolvers` | []string | default pool | Custom DNS resolvers to use [pkg/protocols/dns/dns.go:101]() |
| `trace` | bool | `false` | Enable DNS trace mode [pkg/protocols/dns/dns.go:60]() |
| `trace-max-recursion` | int | `63` | Maximum recursion depth for trace [pkg/protocols/dns/dns.go:66]() |

Sources: [pkg/protocols/dns/dns.go:23-102](), [pkg/protocols/dns/dns_types.go:15-53](), [nuclei-jsonschema.json:110-235]()

## DNS Client and Connection Management

### DNS Client Pool Architecture

The DNS protocol uses a centralized client pool managed by the `dnsclientpool` package [pkg/protocols/dns/dnsclientpool/clientpool.go:1-12](). The pool maintains reusable `retryabledns.Client` instances to avoid repeated initialization overhead.

**Natural Language to Code: Client Management**

```mermaid
graph TB
    subgraph "Natural Language Space"
        "DNS Request Initialization"
        "Client Selection"
        "Connection Reuse"
    end

    subgraph "Code Entity Space"
        ["dns.Request.Compile()"] -- "Calls" --> ["dns.Request.getDnsClient()"]
        ["dns.Request.getDnsClient()"] -- "Requests from" --> ["dnsclientpool.Get()"]
        ["dnsclientpool.Get()"] -- "Check Cache" --> ["clientPool *SyncLockMap"]
        ["dnsclientpool.Get()"] -- "New Client" --> ["retryabledns.NewWithOptions()"]
    end

    "DNS Request Initialization" --> ["dns.Request.Compile()"]
    "Client Selection" --> ["dnsclientpool.Get()"]
    "Connection Reuse" --> ["clientPool *SyncLockMap"]
```

Sources: [pkg/protocols/dns/dns.go:140-160](), [pkg/protocols/dns/dnsclientpool/clientpool.go:15-108]()

### Resolver Configuration

DNS requests support three resolver sources, resolved during the compilation phase [pkg/protocols/dns/dns.go:140-160](). If resolvers contain variables (e.g., `{{resolver_ip}}`), they are resolved dynamically during execution in `execute()` [pkg/protocols/dns/request.go:128-140]().

| Priority | Source | Description |
|----------|--------|-------------|
| 1 | **Template resolvers** | Specified in template's `resolvers` field [pkg/protocols/dns/dns.go:101]() |
| 2 | **CLI resolvers** | Provided via `options.InternalResolversList` [pkg/protocols/dns/dnsclientpool/clientpool.go:41-43]() |
| 3 | **Default resolvers** | Hardcoded trusted resolvers (Cloudflare, Google) [pkg/protocols/dns/dnsclientpool/clientpool.go:22-27]() |

Sources: [pkg/protocols/dns/dns.go:140-160](), [pkg/protocols/retryabledns/client.go:1-50](), [pkg/protocols/dns/dnsclientpool/clientpool.go:82-108](), [pkg/protocols/dns/request.go:128-140]()

## Payloads and Attack Types

### Payload Generator Integration

DNS requests support payload generation for fuzzing and enumeration [pkg/protocols/dns/dns.go:73-87](). The `ExecuteWithResults` method handles the iteration over payloads [pkg/protocols/dns/request.go:39-111]().

### Attack Types

The `AttackType` field [pkg/protocols/dns/dns.go:73]() determines how payloads are combined:
- `batteringram`: Inserts the same payload into all positions.
- `pitchfork`: Combines multiple payload sets in parallel.
- `clusterbomb`: Generates permutations for all payloads.

### Concurrent Execution

The `Threads` field [pkg/protocols/dns/dns.go:86]() specifies the number of concurrent threads for payload iteration. Nuclei uses a `syncutil.AdaptiveWaitGroup` (via `swg`) to manage this concurrency, potentially following global `PayloadConcurrency` settings if configured [pkg/protocols/dns/request.go:61-92]().

Sources: [pkg/protocols/dns/dns.go:69-87](), [pkg/protocols/dns/request.go:61-102]()

## Response Processing and Operators

### DSL Variable Mapping

The protocol maps DNS response data into DSL variables for matching and extraction [pkg/protocols/dns/dns.go:107-123]().

| Variable | Description |
|----------|-------------|
| `host` | Host input to the template [pkg/protocols/dns/dns.go:111]() |
| `matched` | Input which was matched upon [pkg/protocols/dns/dns.go:112]() |
| `request` | DNS request in text format [pkg/protocols/dns/dns.go:113]() |
| `rcode` | Rcode field returned for the DNS request [pkg/protocols/dns/dns.go:116]() |
| `question` | DNS question field [pkg/protocols/dns/dns.go:117]() |
| `answer` | DNS response answer field [pkg/protocols/dns/dns.go:119]() |
| `ns` | DNS response NS field [pkg/protocols/dns/dns.go:120]() |
| `extra` | DNS response extra field [pkg/protocols/dns/dns.go:118]() |
| `raw/body/all` | Raw DNS response [pkg/protocols/dns/dns.go:121]() |
| `trace` | Trace data if enabled [pkg/protocols/dns/dns.go:122]() |

Sources: [pkg/protocols/dns/dns.go:107-123]()

## Request Execution Flow

### Execution Pipeline

The `ExecuteWithResults` method orchestrates the DNS request lifecycle, from input parsing to result callback [pkg/protocols/dns/request.go:39-111]().

**Natural Language to Code: DNS Execution Flow**

```mermaid
sequenceDiagram
    participant Req as "dns.Request"
    participant Pool as "dnsclientpool"
    participant RDNS as "retryabledns.Client"
    participant Ops as "operators.Operators"

    Note over Req: ExecuteWithResults()
    Req->>Req: parseDNSInput()
    Req->>Req: protocolutils.GenerateDNSVariables()
    
    alt Has Payloads
        Req->>Req: swg.Add() (Concurrent Execution)
    end

    Req->>Req: execute()
    Req->>Pool: Get(config)
    Pool-->>Req: *retryabledns.Client
    Req->>Req: Make(domain, vars) [Build dns.Msg]
    Req->>RDNS: Do(compiledRequest)
    RDNS-->>Req: *dns.Msg (Response)
    
    alt Trace Enabled
        Req->>RDNS: Trace(domain, question, depth)
    end

    Req->>Req: responseToDSLMap()
    Req->>Ops: Execute(DSLMap)
    Req->>Req: callback(InternalWrappedEvent)
```

Sources: [pkg/protocols/dns/request.go:39-185](), [pkg/protocols/dns/dns.go:140-160]()

### Request Building

The `Make` process involves constructing a `dns.Msg` based on template fields. It handles the evaluation of variables within the hostname (`Name`), sets the `RecursionDesired` bit based on the `Recursion` boolean, and configures the `Question` block with the appropriate `RequestType` and `Class` [pkg/protocols/dns/dns.go:140-160]().

Sources: [pkg/protocols/dns/dns.go:140-160](), [pkg/protocols/dns/request.go:120-125]()

---

# Page: Network and TCP Protocol

# Network and TCP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/input/provider/list/hmap_test.go](pkg/input/provider/list/hmap_test.go)
- [pkg/protocols/common/contextargs/contextargs.go](pkg/protocols/common/contextargs/contextargs.go)
- [pkg/protocols/common/contextargs/metainput.go](pkg/protocols/common/contextargs/metainput.go)
- [pkg/protocols/common/portutil/portutil.go](pkg/protocols/common/portutil/portutil.go)
- [pkg/protocols/common/portutil/portutil_test.go](pkg/protocols/common/portutil/portutil_test.go)
- [pkg/protocols/dns/request.go](pkg/protocols/dns/request.go)
- [pkg/protocols/network/network.go](pkg/protocols/network/network.go)
- [pkg/protocols/network/network_test.go](pkg/protocols/network/network_test.go)
- [pkg/protocols/network/request.go](pkg/protocols/network/request.go)
- [pkg/protocols/network/request_duration_test.go](pkg/protocols/network/request_duration_test.go)
- [pkg/protocols/ssl/ssl.go](pkg/protocols/ssl/ssl.go)
- [pkg/protocols/ssl/ssl_test.go](pkg/protocols/ssl/ssl_test.go)
- [pkg/protocols/websocket/websocket.go](pkg/protocols/websocket/websocket.go)
- [pkg/protocols/websocket/websocket_test.go](pkg/protocols/websocket/websocket_test.go)
- [pkg/protocols/whois/whois.go](pkg/protocols/whois/whois.go)
- [pkg/protocols/whois/whois_test.go](pkg/protocols/whois/whois_test.go)

</details>



This document describes the Network and TCP protocols functionality in Nuclei, which enables raw socket communication with target systems. Unlike higher-level protocols like HTTP or DNS, the Network protocol allows for direct TCP/UDP socket connections, making it suitable for testing services that communicate over custom protocols or where lower-level network interaction is required.

## Overview

The Network protocol handler provides capabilities for establishing connections with target systems, sending data (text or hex encoded), reading responses, and performing matching/extraction operations. It supports both plain TCP/UDP connections and TLS-encrypted connections.

### Logic Flow Diagram
The following diagram illustrates the relationship between the template definitions and the execution components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Template["YAML Template"]
        InputData["Input Data (Hex/Text)"]
        MatchLogic["Matchers & Extractors"]
    end

    subgraph "Code Entity Space"
        Request["pkg/protocols/network.Request"]
        InputStruct["pkg/protocols/network.Input"]
        FastDialer["github.com/projectdiscovery/fastdialer.Dialer"]
        Generator["pkg/protocols/common/generators.PayloadGenerator"]
    end

    Template --> Request
    InputData --> InputStruct
    Request -->|uses| InputStruct
    Request -->|uses| FastDialer
    Request -->|uses| Generator
    MatchLogic -->|implemented by| Request
```
Sources: [pkg/protocols/network/network.go:22-106](), [pkg/protocols/network/network.go:130-163]()

## Architecture and Components

The Network protocol implementation is centered around the `Request` struct, which orchestrates the connection lifecycle and data exchange.

### Class Relationship Diagram
This diagram maps the internal structures used to manage network requests.

```mermaid
classDiagram
    class Request {
        +ID string
        +Address []string
        +Payloads map[string]interface{}
        +Threads int
        +Inputs []*Input
        +Port string
        +ReadSize int
        +ReadAll bool
        +dialer *fastdialer.Dialer
        +Compile(options) error
        +ExecuteWithResults(address) error
    }

    class Input {
        +Data string
        +Type NetworkInputTypeHolder
        +Read int
        +Name string
    }

    class addressKV {
        +address string
        +tls bool
    }

    Request "1" *-- "many" Input : contains
    Request "1" *-- "many" addressKV : resolves to
    Request --> networkclientpool : gets dialer from
```
Sources: [pkg/protocols/network/network.go:22-106](), [pkg/protocols/network/network.go:124-127](), [pkg/protocols/network/request.go:68-70]()

## Key Features

### 1. Connection Handling and Port Management
Nuclei manages network connections using a `fastdialer.Dialer`. A significant feature is the dynamic handling of ports provided in templates.

*   **Port Resolution**: Templates can specify ports as numeric values or IANA service names (e.g., `ftp`, `ssh`). These are resolved to numeric values during compilation [pkg/protocols/network/network.go:64-66](), [pkg/protocols/network/network_test.go:16-46]().
*   **Open Port Detection**: If multiple ports are provided, Nuclei can check which ports are open before executing the full request logic to reduce redundant dials [pkg/protocols/network/request.go:49-84]().
*   **TLS Support**: Connections can be initiated with TLS by using the `tls://` prefix in the `host` field [pkg/protocols/network/network.go:29-30]().
*   **Connection Pooling**: Enabled via the `threads` field. If `threads` is set, Nuclei manages concurrent execution, which is useful for payload fuzzing over network sockets [pkg/protocols/network/network.go:51-58]().

### 2. Multi-step Protocols
The `Inputs` field allows defining a sequence of interactions on a single connection. This is critical for protocols requiring a handshake or multi-stage authentication.

| Field | Type | Description |
|-------|------|-------------|
| `Data` | `string` | The payload to send. Supports DSL functions like `hex_decode()` [pkg/protocols/network/network.go:132-138](). |
| `Type` | `enum` | `text` (default) or `hex` for raw binary data [pkg/protocols/network/network.go:143-146](). |
| `Read` | `int` | Number of bytes to read immediately after sending this specific input [pkg/protocols/network/network.go:147-157](). |
| `Name` | `string` | Variable name to store the response for use in subsequent inputs or matchers [pkg/protocols/network/network.go:158-162](). |

Sources: [pkg/protocols/network/network.go:130-163]()

### 3. Response Reading Strategies
Nuclei provides control over how much data is read from the socket:

*   **ReadSize**: Specifies a fixed number of bytes to read. The default is 1024 bytes [pkg/protocols/network/network.go:72-77]().
*   **ReadAll**: If set to `true`, the engine reads until the server stops sending or the connection closes [pkg/protocols/network/network.go:79-84]().

## Data Flow: Request Execution

The `ExecuteWithResults` function coordinates the lifecycle of a network request, from port checking to payload iteration.

```mermaid
sequenceDiagram
    participant R as Request.ExecuteWithResults
    participant OP as getOpenPorts
    participant EOT as executeOnTarget
    participant S as Target Socket

    R->>OP: Check ports if > 1 provided
    OP-->>R: List of open ports
    loop For each open port
        R->>EOT: executeOnTarget(input)
        EOT->>S: dialer.Dial(address)
        loop For each Input
            EOT->>S: Write(Data)
            opt If Read > 0
                S-->>EOT: Read(N bytes)
                EOT->>EOT: Store in variables
            end
        end
        EOT->>EOT: Apply Matchers/Extractors
    end
```
Sources: [pkg/protocols/network/request.go:87-135](), [pkg/protocols/network/request.go:137-199]()

## Protocol Specifics and Differences

### Comparison with Other Protocols
Nuclei implements several low-level protocols, each with specialized handlers. For instance, the SSL protocol shares the same network client pool but focuses on certificate extraction and handshake parameters.

| Feature | Network Protocol | DNS Protocol | SSL Protocol | WHOIS Protocol |
|---------|------------------|--------------|--------------|----------------|
| **Core Client** | `fastdialer.Dialer` [pkg/protocols/network/request.go:72]() | `retryabledns.Client` [pkg/protocols/dns/request.go:127]() | `tlsx.Service` [pkg/protocols/ssl/ssl.go:100]() | `rdap.Client` [pkg/protocols/whois/whois.go:50]() |
| **Data Type** | Raw Bytes (Hex/Text) | DNS Questions/Records | TLS Handshake/Certs | RDAP/JSON Objects |
| **Clustering** | Disabled by default [pkg/protocols/network/request.go:193]() | Not supported | Supported via `TmplClusterKey` [pkg/protocols/ssl/ssl.go:106-109]() | Not supported |
| **Duration Tracking** | Supported [pkg/protocols/network/request_duration_test.go:83-85]() | Supported [pkg/protocols/dns/request.go:170]() | Supported [pkg/protocols/ssl/ssl_test.go:42]() | Supported [pkg/protocols/whois/whois.go:155]() |

### Address Resolution and Context
The `contextargs` package provides utility functions to manage target information, such as `UseNetworkPort`, which ensures the correct port is appended to the input based on template requirements and reserved port lists like 80, 443, and 53 [pkg/protocols/common/contextargs/contextargs.go:18-20](), [pkg/protocols/common/contextargs/contextargs.go:137-169]().

Sources: [pkg/protocols/network/network.go:1-106](), [pkg/protocols/dns/request.go:34-180](), [pkg/protocols/ssl/ssl.go:41-102](), [pkg/protocols/whois/whois.go:31-169](), [pkg/protocols/common/contextargs/contextargs.go:1-180]()

---

# Page: SSL/TLS Protocol

# SSL/TLS Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/input/provider/list/hmap_test.go](pkg/input/provider/list/hmap_test.go)
- [pkg/protocols/dns/request.go](pkg/protocols/dns/request.go)
- [pkg/protocols/network/request.go](pkg/protocols/network/request.go)
- [pkg/protocols/network/request_duration_test.go](pkg/protocols/network/request_duration_test.go)
- [pkg/protocols/ssl/ssl.go](pkg/protocols/ssl/ssl.go)
- [pkg/protocols/ssl/ssl_test.go](pkg/protocols/ssl/ssl_test.go)
- [pkg/protocols/websocket/websocket.go](pkg/protocols/websocket/websocket.go)
- [pkg/protocols/websocket/websocket_test.go](pkg/protocols/websocket/websocket_test.go)
- [pkg/protocols/whois/whois.go](pkg/protocols/whois/whois.go)
- [pkg/protocols/whois/whois_test.go](pkg/protocols/whois/whois_test.go)

</details>



This document describes the SSL/TLS protocol handler in Nuclei, which enables certificate analysis, TLS configuration testing, and security assessment of SSL/TLS implementations on target servers.

For information about other network protocols, see [Network and TCP Protocol](#4.3). For general protocol architecture, see [Protocol Handlers](#4).

## Overview

The SSL/TLS protocol handler enables Nuclei templates to:

- Analyze SSL/TLS certificates (validity, issuer, subject, expiration)
- Enumerate supported TLS versions (SSLv3, TLS 1.0-1.3)
- Enumerate supported cipher suites by security level
- Detect security issues (expired, self-signed, revoked, mismatched certificates)
- Test TLS configurations and handshake behavior
- Extract certificate metadata for matching and validation

The implementation leverages the [`tlsx`](https://github.com/projectdiscovery/tlsx) library from ProjectDiscovery, which provides comprehensive TLS/SSL scanning capabilities through multiple scanning modes.

Sources: [pkg/protocols/ssl/ssl.go:1-38]()

## Request Structure

The SSL protocol request is defined by the `Request` struct in `pkg/protocols/ssl/ssl.go`, which contains configuration options for TLS scanning and certificate analysis.

### Code Entity Map: SSL Request Architecture

```mermaid
classDiagram
    class Request {
        +Operators Operators
        +CompiledOperators *Operators
        +ID string
        +Address string
        +MinVersion string
        +MaxVersion string
        +CipherSuites []string
        +ScanMode string
        +TLSVersionsEnum bool
        +TLSCiphersEnum bool
        +TLSCipherTypes []string
        -dialer *fastdialer.Dialer
        -tlsx *tlsx.Service
        -options *ExecutorOptions
        +Compile(options) error
        +ExecuteWithResults(input, metadata, previous, callback) error
        +TmplClusterKey() uint64
    }
    
    class Service {
        <<tlsx>>
        +Connect(host, ip, port) Response
    }
    
    class Dialer {
        <<fastdialer>>
        +Dial(ctx, network, address) net.Conn
    }
    
    Request --> Service : "manages"
    Request --> Dialer : "uses for network"
```

Sources: [pkg/protocols/ssl/ssl.go:41-102]()

### Core Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `Address` | `string` | Target address for SSL/TLS connection (supports template expressions) |
| `MinVersion` | `string` | Minimum TLS version (sslv3, tls10, tls11, tls12, tls13) |
| `MaxVersion` | `string` | Maximum TLS version (sslv3, tls10, tls11, tls12, tls13) |
| `CipherSuites` | `[]string` | Specific cipher suites to test |
| `ScanMode` | `string` | TLS scanning mode (auto, ctls, ztls, openssl) |
| `TLSVersionsEnum` | `bool` | Enable enumeration of supported TLS versions |
| `TLSCiphersEnum` | `bool` | Enable enumeration of supported cipher suites |
| `TLSCipherTypes` | `[]string` | Cipher security levels to enumerate (insecure, weak, secure, all) |

Sources: [pkg/protocols/ssl/ssl.go:41-96]()

## TLS Scanning Modes

The SSL protocol supports multiple scanning modes through the `ScanMode` field, leveraging different TLS implementations via the `tlsx` service.

| Mode | Description | Implementation Detail |
|------|-------------|-----------------------|
| `auto` (default) | Automatically selects best scanning method | Default if `ScanMode` is empty [pkg/protocols/ssl/ssl.go:129-131]() |
| `ctls` | Uses `crypto/tls` from Go standard library | Standard TLS compliance |
| `ztls` | Uses `zcrypto` TLS implementation | Advanced fingerprinting |
| `openssl` | Uses OpenSSL command-line tool | Reverts to `auto` if `openssl.IsAvailable()` is false [pkg/protocols/ssl/ssl.go:135-138]() |

Sources: [pkg/protocols/ssl/ssl.go:74-80](), [pkg/protocols/ssl/ssl.go:127-138]()

## Compilation and Initialization

The `Compile()` method initializes the SSL protocol handler by setting up network clients and configuring the `tlsx` service.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant E as "ExecutorOptions"
    participant R as "ssl.Request"
    participant P as "networkclientpool"
    participant T as "tlsx.Service"
    
    E->>R: "Compile(ExecutorOptions)"
    R->>P: "Get(Options, Configuration)"
    P-->>R: "fastdialer.Dialer"
    Note over R: "Validate ScanMode (auto/ztls/ctls/openssl)"
    Note over R: "Set TLSVersionsEnum=true if TLSCiphersEnum is true"
    R->>T: "tlsx.New(clients.Options)"
    T-->>R: "tlsx.Service"
    R->>R: "Compile Operators (Matchers/Extractors)"
```

Sources: [pkg/protocols/ssl/ssl.go:117-186]()

Key configuration passed to `tlsx` in `Compile()`:
- `Expired`, `SelfSigned`, `Revoked`, `MisMatched`: All set to `true` to ensure comprehensive certificate validation [pkg/protocols/ssl/ssl.go:150-153]().
- `WildcardCertCheck`: Enabled for domain validation [pkg/protocols/ssl/ssl.go:157]().
- `TlsVersionsEnum` and `TlsCiphersEnum`: Mapped directly from the template request [pkg/protocols/ssl/ssl.go:164-165]().

## Execution Flow

The `ExecuteWithResults()` method orchestrates the TLS connection and result processing.

### Data Flow: Handshake to Event

```mermaid
flowchart TD
    subgraph Handshake ["TLS Handshake Phase"]
        A["getAddress(input)"] --> B["Build Variables & Merge Maps"]
        B --> C["replacer.Replace(Address)"]
        C --> D["tlsx.Connect(host, ip, port)"]
    end

    subgraph Processing ["Response Processing"]
        D --> E["Response Received"]
        E --> F["structs.New(Response)"]
        F --> G["Parse Certificate Fields"]
        G --> H["AddTemplateVar (Context)"]
    end

    subgraph Output ["Matching & Results"]
        H --> I["operators.Execute()"]
        I --> J["protocols.OutputEventCallback"]
    end
```

Sources: [pkg/protocols/ssl/ssl.go:203-344]()

### Variable Merging
During execution, variables are merged from multiple sources using `generators.MergeMaps`:
1. DNS Variables via `protocolutils.GenerateDNSVariables` [pkg/protocols/ssl/ssl.go:223]().
2. Payload values from CLI options [pkg/protocols/ssl/ssl.go:225]().
3. Template Context (if multi-protocol) [pkg/protocols/ssl/ssl.go:227-229]().
4. Template Constants [pkg/protocols/ssl/ssl.go:231]().

## Certificate Extraction and DSL Mapping

The handler converts the complex `tlsx.Response` and `CertificateResponse` into a flat map for DSL matching using the `structs` package.

### Key Extraction Logic
- **Field Parsing**: The handler iterates through exported fields of the response and uses JSON tags as keys in the result map [pkg/protocols/ssl/ssl.go:268-285]().
- **Certificate Chain**: Individual certificates in the chain are also parsed into the event data [pkg/protocols/ssl/ssl.go:287-306]().
- **Variable Injection**: Each parsed field is added to the template context via `request.options.AddTemplateVars`, allowing subsequent protocols in a workflow to access certificate data [pkg/protocols/ssl/ssl.go:304]().

Sources: [pkg/protocols/ssl/ssl.go:268-326]()

### Available DSL Fields
Commonly extracted fields available for matchers/extractors include:
- `timestamp_to_unix(not_after)`: Expiration date comparison.
- `issuer_dn`, `subject_dn`: Distinguished names.
- `fingerprint_hash`: Certificate fingerprints.
- `tls_version`, `cipher`: Handshake negotiation results.
- `duration`: The time taken for the SSL handshake [pkg/protocols/ssl/ssl.go:325]().

## SSL-Specific Matchers and Extractors

SSL templates utilize the standard Nuclei operator system but often target the `response` part, which contains the JSON-serialized certificate data.

```go
func (request *Request) Match(data map[string]interface{}, matcher *matchers.Matcher) (bool, []string) {
	return protocols.MakeDefaultMatchFunc(data, matcher)
}

func (request *Request) Extract(data map[string]interface{}, extractor *extractors.Extractor) map[string]struct{} {
	return protocols.MakeDefaultExtractFunc(data, extractor)
}
```

Sources: [pkg/protocols/ssl/ssl.go:379-389]()

### Result Event Generation
The `MakeResultEventItem` function transforms the internal event into a standardized `output.ResultEvent`. It includes logic to normalize ports (e.g., defaulting to 443 if port 80 was provided but an SSL handshake succeeded) [pkg/protocols/ssl/ssl.go:411-414]().

Sources: [pkg/protocols/ssl/ssl.go:406-437]()

## Performance: Clustering

The SSL protocol supports template clustering to minimize redundant handshakes. A unique cluster key is generated based on the address, scan mode, and enumeration settings.

```go
func (request *Request) TmplClusterKey() uint64 {
	inp := fmt.Sprintf("%s-%s-%t-%t-%s", request.Address, request.ScanMode, request.TLSCiphersEnum, request.TLSVersionsEnum, strings.Join(request.TLSCipherTypes, ","))
	return xxhash.Sum64String(inp)
}
```

Requests are considered "clusterable" only if they do not specify custom `CipherSuites` or specific `MinVersion`/`MaxVersion` constraints [pkg/protocols/ssl/ssl.go:111-114]().

Sources: [pkg/protocols/ssl/ssl.go:106-114]()

---

# Page: WebSocket Protocol

# WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/input/provider/list/hmap_test.go](pkg/input/provider/list/hmap_test.go)
- [pkg/protocols/dns/request.go](pkg/protocols/dns/request.go)
- [pkg/protocols/network/request.go](pkg/protocols/network/request.go)
- [pkg/protocols/network/request_duration_test.go](pkg/protocols/network/request_duration_test.go)
- [pkg/protocols/ssl/ssl.go](pkg/protocols/ssl/ssl.go)
- [pkg/protocols/ssl/ssl_test.go](pkg/protocols/ssl/ssl_test.go)
- [pkg/protocols/websocket/websocket.go](pkg/protocols/websocket/websocket.go)
- [pkg/protocols/websocket/websocket_test.go](pkg/protocols/websocket/websocket_test.go)
- [pkg/protocols/whois/whois.go](pkg/protocols/whois/whois.go)
- [pkg/protocols/whois/whois_test.go](pkg/protocols/whois/whois_test.go)

</details>



## Purpose and Scope

This document describes the WebSocket protocol handler in Nuclei, which enables template authors to create vulnerability checks that require WebSocket communication. The WebSocket protocol allows bidirectional message exchange with servers over a persistent connection, supporting both text and binary message frames.

For HTTP-based protocols, see [HTTP Protocol](#4.1). For raw TCP/network protocols, see [Network and TCP Protocol](#4.3). For general protocol architecture, see [Protocol Handlers](#4).

Sources: [pkg/protocols/websocket/websocket.go:1-37]()

## Overview

The WebSocket protocol handler ([pkg/protocols/websocket/websocket.go]()) implements the `protocols.Request` interface to provide WebSocket connectivity for Nuclei templates. It uses the `gobwas/ws` library for WebSocket protocol implementation and integrates with Nuclei's payload generation, operator system, and output pipeline.

**Key Features:**
- WebSocket connection establishment with HTTP upgrade.
- Bidirectional message exchange (text and binary).
- Payload support with attack types (sniper, pitchfork, clusterbomb).
- Named inputs for multi-step message sequences.
- Custom header support.
- TLS/SSL support for secure WebSocket (`wss://`).
- Integration with matchers, extractors, and template context.

Sources: [pkg/protocols/websocket/websocket.go:39-76](), [pkg/protocols/websocket/websocket.go:101-129]()

## Request Structure

### Core Components

The `Request` struct defines a WebSocket protocol request:

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `string` | Optional identifier for the request [pkg/protocols/websocket/websocket.go:46]() |
| `Address` | `string` | WebSocket server address (supports DSL expressions) [pkg/protocols/websocket/websocket.go:49]() |
| `Inputs` | `[]*Input` | Sequence of messages to send and receive [pkg/protocols/websocket/websocket.go:52]() |
| `Headers` | `map[string]string` | HTTP headers for WebSocket handshake [pkg/protocols/websocket/websocket.go:55]() |
| `AttackType` | `AttackTypeHolder` | Payload combination strategy [pkg/protocols/websocket/websocket.go:62]() |
| `Payloads` | `map[string]interface{}` | Payloads for fuzzing/scanning [pkg/protocols/websocket/websocket.go:69]() |
| `CompiledOperators` | `*operators.Operators` | Compiled matchers and extractors [pkg/protocols/websocket/websocket.go:43]() |

**Internal Fields:**
- `dialer` - `fastdialer.Dialer` instance for network connections [pkg/protocols/websocket/websocket.go:74]()
- `generator` - `PayloadGenerator` for attack types [pkg/protocols/websocket/websocket.go:71]()
- `options` - `ExecutorOptions` containing shared resources [pkg/protocols/websocket/websocket.go:75]()

Sources: [pkg/protocols/websocket/websocket.go:39-76]()

### Input Structure

The `Input` struct defines individual message exchanges:

| Field | Type | Description |
|-------|------|-------------|
| `Data` | `string` | Message data to send (supports DSL) [pkg/protocols/websocket/websocket.go:87]() |
| `Name` | `string` | Optional name for captured response data [pkg/protocols/websocket/websocket.go:92]() |

Named inputs allow capturing response data for use in matchers/extractors or subsequent messages through internal extractors.

Sources: [pkg/protocols/websocket/websocket.go:79-93]()

## Execution Flow

```mermaid
flowchart TB
    Start["ExecuteWithResults()"]
    GetAddr["getAddress(input)"]
    HasPayloads{"Has Payloads?"}
    IterPayloads["Iterate Payloads"]
    ExecWithPayload["executeRequestWithPayloads()"]
    PrepareHeaders["Prepare HTTP Headers<br/>Evaluate DSL Expressions"]
    CreateDialer["Create ws.Dialer<br/>with TLS Config"]
    EvalAddress["Evaluate Address<br/>DSL Expressions"]
    DialWS["websocketDialer.Dial()"]
    ReadWrite["readWriteInputWebsocket()"]
    SendMsg["wsutil.WriteClientMessage()"]
    ReadMsg["wsutil.ReadServerData()"]
    ExtractData["Execute Internal Extractors"]
    BuildEvent["Build Output Event"]
    Callback["callback(event)"]
    
    Start --> GetAddr
    GetAddr --> HasPayloads
    HasPayloads -->|Yes| IterPayloads
    HasPayloads -->|No| ExecWithPayload
    IterPayloads --> ExecWithPayload
    ExecWithPayload --> PrepareHeaders
    PrepareHeaders --> CreateDialer
    CreateDialer --> EvalAddress
    EvalAddress --> DialWS
    DialWS --> ReadWrite
    ReadWrite --> SendMsg
    SendMsg --> ReadMsg
    ReadMsg --> ExtractData
    ExtractData -->|More Inputs?| SendMsg
    ExtractData -->|Done| BuildEvent
    BuildEvent --> Callback
```

Sources: [pkg/protocols/websocket/websocket.go:145-170](), [pkg/protocols/websocket/websocket.go:173-292]()

## Connection Establishment

### Address Resolution

The `getAddress()` function validates and extracts the hostname from the input URL. It supports both `ws` and `wss` schemes.

```mermaid
flowchart LR
    Input["Input URL"]
    Parse["urlutil.Parse()"]
    ValidateScheme{"Scheme = ws/wss?"}
    ExtractHost["Extract parsed.Host"]
    Error["Return Error"]
    Success["Return Hostname"]
    
    Input --> Parse
    Parse --> ValidateScheme
    ValidateScheme -->|Yes| ExtractHost
    ValidateScheme -->|No| Error
    ExtractHost --> Success
```

The logic ensures that if the template address has no path, the path from the input URL is used [pkg/protocols/websocket/websocket_test.go:40-42]().

Sources: [pkg/protocols/websocket/websocket.go:345-360](), [pkg/protocols/websocket/websocket_test.go:31-44]()

### WebSocket Dialer Configuration

The dialer is configured in `executeRequestWithPayloads()` [pkg/protocols/websocket/websocket.go:173]().

| Configuration | Source | Description |
|--------------|--------|-------------|
| `Header` | `request.Headers` | HTTP headers for upgrade request [pkg/protocols/websocket/websocket.go:174]() |
| `Timeout` | `options.Options.Timeout` | Connection timeout [pkg/protocols/websocket/websocket.go:199]() |
| `NetDial` | `request.dialer.Dial` | Network dialer from pool [pkg/protocols/websocket/websocket.go:203]() |
| `TLSConfig` | Created inline | TLS configuration with SNI support [pkg/protocols/websocket/websocket.go:205-210]() |

Sources: [pkg/protocols/websocket/websocket.go:198-211]()

## Message Exchange

### Read-Write Cycle

The `readWriteInputWebsocket()` method handles the message exchange sequence [pkg/protocols/websocket/websocket.go:295]().

```mermaid
sequenceDiagram
    participant T as Template
    participant RW as readWriteInputWebsocket
    participant Eval as Expression Evaluator
    participant WS as WebSocket Connection
    participant Ops as CompiledOperators
    
    loop For Each Input
        T->>RW: Input{Data, Name}
        RW->>Eval: EvaluateByte(input.Data, payloadValues)
        Eval-->>RW: finalData
        RW->>WS: WriteClientMessage(OpText, finalData)
        WS-->>RW: Message Sent
        RW->>WS: ReadServerData()
        WS-->>RW: msg, opCode
        
        alt opCode == OpText || OpBinary
            RW->>RW: Append to responseBuilder
            alt input.Name != ""
                RW->>RW: Store in inputEvents[name]
                RW->>Ops: ExecuteInternalExtractors(data)
                Ops-->>RW: Extracted values
                RW->>RW: Merge into inputEvents
            end
        end
    end
    
    RW-->>T: inputEvents, request, nil
```

Sources: [pkg/protocols/websocket/websocket.go:295-343]()

### Internal Extractors

Named inputs enable extraction of data from intermediate responses:

1. **Capture Response:** When `input.Name` is set, the response is stored in `inputEvents` [pkg/protocols/websocket/websocket.go:332]().
2. **Execute Extractors:** `CompiledOperators.ExecuteInternalExtractors()` runs extractors on the captured data [pkg/protocols/websocket/websocket.go:335]().
3. **Merge Values:** Extracted values are merged into `inputEvents` for use in subsequent inputs [pkg/protocols/websocket/websocket.go:338]().

Sources: [pkg/protocols/websocket/websocket.go:331-340]()

## Payload Support

### Payload Generation

The WebSocket protocol supports payload-based fuzzing through the `PayloadGenerator` [pkg/protocols/websocket/websocket.go:71]().

| Attack Type | Description |
|-------------|-------------|
| `sniper` | Each payload once [pkg/protocols/websocket/websocket.go:62]() |
| `pitchfork` | Combine multiple sets [pkg/protocols/websocket/websocket.go:62]() |
| `clusterbomb` | All combinations [pkg/protocols/websocket/websocket.go:62]() |

**Compilation:**
The generator is initialized during the `Compile` phase [pkg/protocols/websocket/websocket.go:113-117]().

Sources: [pkg/protocols/websocket/websocket.go:112-118]()

### Payload Iteration

When payloads are configured, `ExecuteWithResults` iterates through all payload combinations using an iterator [pkg/protocols/websocket/websocket.go:152-162]().

```mermaid
flowchart TB
    Start["ExecuteWithResults()"]
    HasGen{"generator != nil?"}
    NewIter["iterator = generator.NewIterator()"]
    IterLoop["iterator.Value()"]
    HasValue{"ok?"}
    ExecReq["executeRequestWithPayloads(value)"]
    Done["Return"]
    
    Start --> HasGen
    HasGen -->|Yes| NewIter
    HasGen -->|No| ExecReq
    NewIter --> IterLoop
    IterLoop --> HasValue
    HasValue -->|Yes| ExecReq
    HasValue -->|No| Done
    ExecReq --> IterLoop
```

Sources: [pkg/protocols/websocket/websocket.go:151-163]()

## Variable Evaluation

### Variable Hierarchy

Variables are evaluated and merged in the following order:

1. **Default Variables:** Generated from the address [pkg/protocols/websocket/websocket.go:182]().
2. **Dynamic Values:** From the payload generator [pkg/protocols/websocket/websocket.go:183]().
3. **Template Context:** Variables from workflow context [pkg/protocols/websocket/websocket.go:185]().
4. **Constants:** Template constants [pkg/protocols/websocket/websocket.go:186]().

Sources: [pkg/protocols/websocket/websocket.go:182-186]()

### Variable Dumping

When `vardump.EnableVarDump` is enabled, all variables used in the request are logged for debugging [pkg/protocols/websocket/websocket.go:213-215]().

Sources: [pkg/protocols/websocket/websocket.go:213-215]()

## Operators and Matching

### Matcher Integration

The `Match()` method delegates to the default matching function `protocols.MakeDefaultMatchFunc` [pkg/protocols/websocket/websocket.go:366]().

**Available Data Fields:**
- `type`: Protocol type ("websocket") [pkg/protocols/websocket/websocket.go:266]()
- `success`: Connection success ("true") [pkg/protocols/websocket/websocket.go:267]()
- `request`: Request data sent [pkg/protocols/websocket/websocket.go:268]()
- `response`: Response data received [pkg/protocols/websocket/websocket.go:269]()
- `host`: Original input [pkg/protocols/websocket/websocket.go:270]()
- `matched`: Actual address connected [pkg/protocols/websocket/websocket.go:271]()
- `ip`: Resolved IP address [pkg/protocols/websocket/websocket.go:274]()

Sources: [pkg/protocols/websocket/websocket.go:265-281](), [pkg/protocols/websocket/websocket.go:365-367]()

### Extractor Integration

The `Extract()` method uses the default extraction function `protocols.MakeDefaultExtractFunc` [pkg/protocols/websocket/websocket.go:371]().

Sources: [pkg/protocols/websocket/websocket.go:370-372]()

## Result Generation

### Event Creation

The result event is built from the connection data and operator results using `eventcreator.CreateEventWithAdditionalOptions` [pkg/protocols/websocket/websocket.go:290]().

```mermaid
flowchart TB
    Data["Build data map"]
    AddMeta["Add metadata<br/>(type, success, host, matched)"]
    AddReqResp["Add request/response"]
    AddIP["Add resolved IP"]
    AddContext["Add template context"]
    MergePrev["Merge previous event"]
    MergeInputs["Merge input events"]
    CreateEvent["eventcreator.CreateEventWithAdditionalOptions()"]
    Callback["callback(event)"]
    
    Data --> AddMeta
    AddMeta --> AddReqResp
    AddReqResp --> AddIP
    AddIP --> AddContext
    AddContext --> MergePrev
    MergePrev --> MergeInputs
    MergeInputs --> CreateEvent
    CreateEvent --> Callback
```

Sources: [pkg/protocols/websocket/websocket.go:265-292]()

### ResultEvent Structure

The `MakeResultEventItem()` method converts internal events to the final `output.ResultEvent` format [pkg/protocols/websocket/websocket.go:396]().

Sources: [pkg/protocols/websocket/websocket.go:396-421]()

## Compilation Process

### Compile Steps

The `Compile()` method prepares the request for execution by initializing the dialer, generator, and operators [pkg/protocols/websocket/websocket.go:101]().

```mermaid
flowchart TB
    Start["Compile(options)"]
    StoreOpts["Store options reference"]
    GetDialer["Get network client from pool"]
    HasPayloads{"len(Payloads) > 0?"}
    CreateGen["Create payload generator"]
    HasOps{"Matchers or Extractors?"}
    CompileOps["Compile operators"]
    Done["Return nil"]
    
    Start --> StoreOpts
    StoreOpts --> GetDialer
    GetDialer --> HasPayloads
    HasPayloads -->|Yes| CreateGen
    HasPayloads -->|No| HasOps
    CreateGen --> HasOps
    HasOps -->|Yes| CompileOps
    HasOps -->|No| Done
    CompileOps --> Done
```

Sources: [pkg/protocols/websocket/websocket.go:101-128]()

### Network Client Pool

The dialer is obtained from `networkclientpool.Get()` with configuration passed via `ExecutorOptions` [pkg/protocols/websocket/websocket.go:104-109]().

Sources: [pkg/protocols/websocket/websocket.go:104-110]()

## Integration Points

### Template Context

The protocol integrates with the template context system to share variables across multi-protocol templates [pkg/protocols/websocket/websocket.go:185](), [pkg/protocols/websocket/websocket.go:276]().

Sources: [pkg/protocols/websocket/websocket.go:185](), [pkg/protocols/websocket/websocket.go:276-277]()

### Type System

The protocol implements the `templateTypes.ProtocolType` interface, returning `WebsocketProtocol` [pkg/protocols/websocket/websocket.go:425]().

Sources: [pkg/protocols/websocket/websocket.go:424-426]()

---

# Page: Code and JavaScript Protocols

# Code and JavaScript Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tests/integration/code_test.go](internal/tests/integration/code_test.go)
- [internal/tests/integration/goexec_samba_local_test.go](internal/tests/integration/goexec_samba_local_test.go)
- [internal/tests/integration/javascript_krbroast_test.go](internal/tests/integration/javascript_krbroast_test.go)
- [internal/tests/integration/matcher-status_test.go](internal/tests/integration/matcher-status_test.go)
- [internal/tests/integration/runner_test.go](internal/tests/integration/runner_test.go)
- [internal/tests/integration/testdata/protocols/code/dast-unsigned.yaml](internal/tests/integration/testdata/protocols/code/dast-unsigned.yaml)
- [internal/tests/integration/testdata/protocols/javascript/goexec-modules.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-modules.yaml)
- [internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml)
- [internal/tests/integration/testdata/protocols/javascript/goexec-samba-ntlm.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-samba-ntlm.yaml)
- [internal/tests/integration/testdata/protocols/javascript/wmi-command.yaml](internal/tests/integration/testdata/protocols/javascript/wmi-command.yaml)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/compiler_test.go](pkg/js/compiler/compiler_test.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/js/compiler/non-pool.go](pkg/js/compiler/non-pool.go)
- [pkg/js/compiler/pool.go](pkg/js/compiler/pool.go)
- [pkg/js/compiler/pool_test.go](pkg/js/compiler/pool_test.go)
- [pkg/js/compiler/session.go](pkg/js/compiler/session.go)
- [pkg/js/generated/go/libbytes/bytes.go](pkg/js/generated/go/libbytes/bytes.go)
- [pkg/js/generated/go/libfs/fs.go](pkg/js/generated/go/libfs/fs.go)
- [pkg/js/libs/goexec/auth.go](pkg/js/libs/goexec/auth.go)
- [pkg/js/libs/goexec/auth_test.go](pkg/js/libs/goexec/auth_test.go)
- [pkg/js/libs/goexec/options.go](pkg/js/libs/goexec/options.go)
- [pkg/js/libs/goexec/options_test.go](pkg/js/libs/goexec/options_test.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)

</details>



This page documents the code execution and JavaScript protocols in Nuclei, which enable executing custom code as part of vulnerability detection templates. The Code Protocol uses the `gozero` engine for multi-language script execution (Python, Bash, etc.), while the JavaScript Protocol uses the `goja` runtime for JavaScript execution with access to specialized protocol libraries.

## Overview

Nuclei provides two distinct protocols for code execution within templates:

| Protocol | Engine | Purpose | Template Key |
|----------|--------|---------|--------------|
| **Code Protocol** | [gozero](https://github.com/projectdiscovery/gozero) | Execute multi-language scripts (Python, Bash, PowerShell, etc.) | `code` |
| **JavaScript Protocol** | [Goja](https://github.com/projectdiscovery/goja) | Execute JavaScript with protocol-specific libraries (LDAP, SSH, SMB, etc.) | `javascript` |

Both protocols share common features:
- **Pre-condition** evaluation before execution.
- **Template variable** support with DSL expressions.
- Integration with Nuclei's **operator system** (matchers/extractors).
- Access to **Interactsh** for OAST testing.

**Architecture Overview:**

```mermaid
graph TB
    subgraph "Template Layer"
        CodeTemplate["Code Template YAML"]
        JSTemplate["JavaScript Template YAML"]
    end
    
    subgraph "Protocol Layer"
        CodeRequest["code.Request"]
        JSRequest["javascript.Request"]
    end
    
    subgraph "Execution Engines"
        Gozero["gozero.Gozero"]
        GojaCompiler["compiler.Compiler"]
        GojaRuntime["goja.Runtime"]
    end
    
    subgraph "JavaScript Libraries"
        LDAPLib["libldap"]
        SSHLib["libssh"]
        SMBLib["libsmb"]
        MySQLLib["libmysql"]
    end
    
    subgraph "Shared Infrastructure"
        Operators["operators.Operators"]
        TemplateCtx["Template Context"]
        Interactsh["Interactsh Client"]
    end
    
    CodeTemplate --> CodeRequest
    JSTemplate --> JSRequest
    
    CodeRequest --> Gozero
    
    JSRequest --> GojaCompiler
    JSRequest --> GojaRuntime
    
    GojaRuntime --> LDAPLib
    GojaRuntime --> SSHLib
    GojaRuntime --> SMBLib
    GojaRuntime --> MySQLLib
    
    CodeRequest --> Operators
    JSRequest --> Operators
    CodeRequest --> TemplateCtx
    JSRequest --> TemplateCtx
```

Sources: `[pkg/protocols/code/code.go:55-83]()`, `[pkg/protocols/javascript/js.go:45-101]()`, `[pkg/js/compiler/compiler.go:21-24]()`

---

## Code Protocol

The Code Protocol enables execution of scripts written in multiple languages through the `gozero` engine. It supports Python, Bash, PowerShell, and other languages installed on the host system.

### Request Structure

The `code.Request` struct defines a code execution request:

```mermaid
graph LR
    Request["code.Request"]
    Request --> Operators["operators.Operators"]
    Request --> Engine["Engine []string"]
    Request --> Sandbox["*Sandbox"]
    Request --> PreCondition["PreCondition string"]
    Request --> Args["Args []string"]
    Request --> Source["Source string"]
    Request --> gozero["*gozero.Gozero"]
    Request --> src["*gozero.Source"]
    
    Sandbox --> WorkingDir["WorkingDir string"]
    Sandbox --> Image["Image string"]
```

| Field | Type | Purpose | Template Key |
|-------|------|---------|--------------|
| `Engine` | `[]string` | List of supported engines (e.g., `["python3", "bash"]`) | `engine` |
| `Args` | `[]string` | Command-line arguments passed to the engine | `args` |
| `Source` | `string` | The script source code to execute | `source` |
| `PreCondition` | `string` | JS code evaluated before script execution | `pre-condition` |
| `Sandbox` | `*Sandbox` | Optional sandbox configuration (Docker) | `sandbox` |

Sources: `[pkg/protocols/code/code.go:55-83]()`

### Compilation and Execution

The `Compile` method initializes the `gozero` engine and prepares the request. It validates engine availability on the host unless in validation mode `[pkg/protocols/code/code.go:100-126]()`.

**Key steps in `code.Request.ExecuteWithResults()`:**
1. **Variable Generation**: Generates variables using `protocolutils.GenerateVariables` `[pkg/protocols/code/code.go:193-195]()`.
2. **Pre-condition Evaluation**: If `PreCondition` is present, it is compiled via `compiler.SourceAutoMode` and executed. If it returns `false`, the request is skipped `[pkg/protocols/code/code.go:214-233]()`.
3. **Script Execution**: The source is executed via `gozero.Eval` within a specified timeout `[pkg/protocols/code/code.go:244-267]()`.
4. **Output Capture**: Captures `stdout` (mapped to `response`) and `stderr` `[pkg/protocols/code/code.go:305-310]()`.

Sources: `[pkg/protocols/code/code.go:86-167]()`, `[pkg/protocols/code/code.go:180-346]()`

---

## JavaScript Protocol

The JavaScript Protocol provides a runtime environment based on `goja` with access to specialized protocol libraries for network, authentication, and service-specific testing.

### Runtime and Pooling

Nuclei uses an optimized runtime management system for JavaScript:
- **Adaptive Pooling**: `gojapool` (a `sync.Pool`) manages `goja.Runtime` instances to reduce allocation overhead `[pkg/js/compiler/pool.go:90-94]()`.
- **Concurrency Control**: Execution is regulated by an `AdaptiveWaitGroup` (`pooljsc`) to prevent resource exhaustion `[pkg/js/compiler/pool.go:76-87]()`.
- **IIFE Mode**: Scripts are often wrapped in Immediately Invoked Function Expressions (IIFE) to isolate execution `[pkg/js/compiler/compiler.go:150-174]()`.

### Request Structure

The `javascript.Request` struct includes features for JS-based protocol testing:

| Field | Type | Purpose | Template Key |
|-------|------|---------|--------------|
| `Init` | `string` | JS code executed once during compilation | `init` |
| `PreCondition` | `string` | JS evaluated before each target | `pre-condition` |
| `Code` | `string` | Main JS code to execute per target | `code` |
| `Payloads` | `map[string]interface{}` | Payload definitions for fuzzing | `payloads` |
| `Threads` | `int` | Concurrency for payload execution | `threads` |

Sources: `[pkg/protocols/javascript/js.go:46-101]()`, `[pkg/js/compiler/pool.go:114-166]()`

### Three-Phase Execution Model

```mermaid
sequenceDiagram
    participant T as Template
    participant J as javascript.Request
    participant Cmp as compiler.Compiler
    participant Pay as PayloadGenerator
    
    T->>J: Compile()
    Note over J: Phase 1: Init Code
    alt Has Init
        J->>Cmp: Execute Init Code
        Note right of Cmp: Register set() & updatePayload()
    end
    
    T->>J: ExecuteWithResults(target)
    Note over J: Phase 2: PreCondition
    alt Has PreCondition
        J->>Cmp: Execute PreCondition
        alt PreCondition == false
            J-->>T: Skip Target
        end
    end
    
    Note over J: Phase 3: Main Execution
    loop For Each Payload Combination
        J->>Cmp: Execute Main Code
        J-->>T: ResultEvent
    end
```

**Phase 1: Init Block**
The `Init` block executes during `Compile`. It provides two special callback functions:
- `set(name, value)`: Stores a variable in `request.Args` for later phases `[pkg/protocols/javascript/js.go:166-185]()`.
- `updatePayload(name, value)`: Dynamically updates payload sets `[pkg/protocols/javascript/js.go:190-211]()`.

**Phase 2: PreCondition**
Evaluated for each target. It has access to all template variables. If it returns `false`, execution for that target is halted `[pkg/protocols/javascript/js.go:337-391]()`.

**Phase 3: Main Code**
Executes the `Code` block. If `Payloads` are defined, it iterates through combinations (Sniper, Pitchfork, or Clusterbomb) using a `WorkPool` if `Threads > 1` `[pkg/protocols/javascript/js.go:436-504]()`.

Sources: `[pkg/protocols/javascript/js.go:104-257]()`, `[pkg/protocols/javascript/js.go:283-434]()`, `[pkg/js/compiler/compiler.go:100-142]()`

---

## Operator Integration

Both protocols integrate with Nuclei's `Operators` for matching and extraction.

| Protocol | Default Matcher Part | Data Source |
|----------|----------------------|-------------|
| **Code** | `response` | Captured `stdout` of the script `[pkg/protocols/code/code.go:143-148]()`. |
| **JS** | `response` | The value returned by the JS script `[pkg/protocols/javascript/js.go:121-125]()`. |

In the JavaScript protocol, `Export()` and `ExportAs()` functions can be used to manually append data to the script output or export specific key-value pairs to the final result `[pkg/js/compiler/pool.go:168-190]()`.

Sources: `[pkg/protocols/code/code.go:136-156]()`, `[pkg/protocols/javascript/js.go:117-135]()`, `[pkg/js/compiler/pool.go:168-175]()`

## Built-in Helpers and Libraries

The JS runtime includes a significant number of native Go libraries exposed to JavaScript via the `compiler` package and `gojs` bindings.

**Protocol Libraries include:**
- `libssh`, `libsmb`, `libldap`, `libmysql`, `libpostgres`, `libredis`, `libmssql`, `liboracle`.
- `libnet`, `libfs`, `libhttp`, `libbytes`, `libstructs`.
- Windows-specific: `libwmi`, `libdcerpc`, `libdcom`, `libscmr`, `libtsch`.

Sources: `[pkg/js/compiler/pool.go:18-50]()`

**Native Console:**
Nuclei registers a native module for `console` that uses `goconsole.NewGoConsolePrinter()` to route JavaScript `console.log()` calls through the Nuclei `gologger` backend `[pkg/js/compiler/pool.go:72-75]()`.

Sources: `[pkg/js/compiler/pool.go:72-75]()`, `[pkg/js/compiler/compiler_test.go:23-47]()`

---

# Page: Headless Browser Protocol

# Headless Browser Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/proxy.go](internal/runner/proxy.go)
- [internal/tests/integration/testdata/protocols/javascript/redis-lua-script.yaml](internal/tests/integration/testdata/protocols/javascript/redis-lua-script.yaml)
- [pkg/js/generated/ts/redis.ts](pkg/js/generated/ts/redis.ts)
- [pkg/js/libs/redis/redis.go](pkg/js/libs/redis/redis.go)
- [pkg/protocols/common/protocolstate/file.go](pkg/protocols/common/protocolstate/file.go)
- [pkg/protocols/common/protocolstate/headless.go](pkg/protocols/common/protocolstate/headless.go)
- [pkg/protocols/headless/engine/engine.go](pkg/protocols/headless/engine/engine.go)
- [pkg/protocols/headless/engine/http_client.go](pkg/protocols/headless/engine/http_client.go)
- [pkg/protocols/headless/engine/instance.go](pkg/protocols/headless/engine/instance.go)
- [pkg/protocols/headless/engine/page.go](pkg/protocols/headless/engine/page.go)
- [pkg/protocols/headless/engine/page_actions.go](pkg/protocols/headless/engine/page_actions.go)
- [pkg/protocols/headless/engine/page_actions_test.go](pkg/protocols/headless/engine/page_actions_test.go)
- [pkg/protocols/headless/engine/rules.go](pkg/protocols/headless/engine/rules.go)
- [pkg/protocols/headless/headless.go](pkg/protocols/headless/headless.go)
- [pkg/protocols/headless/request.go](pkg/protocols/headless/request.go)
- [pkg/reporting/trackers/linear/linear.go](pkg/reporting/trackers/linear/linear.go)
- [pkg/utils/filepath/doc.go](pkg/utils/filepath/doc.go)
- [pkg/utils/filepath/filepath.go](pkg/utils/filepath/filepath.go)
- [pkg/utils/filepath/filepath_test.go](pkg/utils/filepath/filepath_test.go)

</details>



## Purpose and Scope

The Headless Browser Protocol enables automated browser-based testing of web applications within Nuclei. This protocol uses a real browser engine (Chromium via the [Rod library](https://github.com/go-rod/rod)) to execute JavaScript, render pages, and perform complex user interactions that cannot be achieved with standard HTTP requests alone.

This protocol is distinct from the HTTP protocol which operates at the raw HTTP level. The headless protocol is designed for scenarios requiring full browser rendering, JavaScript execution, DOM manipulation, and complex multi-step browser interactions.

**Sources:** [pkg/protocols/headless/request.go:35-38](), [pkg/protocols/headless/engine/engine.go:20-32]()

## Architecture Overview

The headless browser protocol integrates into Nuclei's protocol execution engine as a first-class protocol handler. It translates YAML-defined actions into browser commands executed via the Chrome DevTools Protocol (CDP).

```mermaid
graph TB
    subgraph "Template Layer"
        HeadlessTemplate["Headless Template<br/>(YAML)"]
    end
    
    subgraph "Protocol Execution"
        HeadlessRequest["pkg/protocols/headless.Request"]
        BrowserEngine["pkg/protocols/headless/engine.Browser"]
        Instance["pkg/protocols/headless/engine.Instance"]
    end
    
    subgraph "Action Execution"
        Page["pkg/protocols/headless/engine.Page"]
        Actions["ExecuteActions()"]
        RodPage["rod.Page"]
    end
    
    subgraph "Browser Backend"
        Launcher["rod/lib/launcher"]
        ChromeProcess["Chromium Process"]
    end
    
    HeadlessTemplate --> HeadlessRequest
    HeadlessRequest --> BrowserEngine
    BrowserEngine --> Instance
    Instance --> Page
    
    HeadlessRequest -- "Steps []*Action" --> Actions
    Actions --> Page
    Page --> RodPage
    RodPage -- "CDP" --> ChromeProcess
    Launcher --> ChromeProcess
```

**Diagram: Headless Protocol Component Architecture**

The architecture consists of three main layers:

| Layer | Components | Purpose |
|-------|-----------|---------|
| **Request Layer** | `Request` struct | Handles template variables, payloads, and fuzzing logic. [pkg/protocols/headless/request.go:30-40]() |
| **Engine Layer** | `Browser`, `Instance` | Manages the Chromium process and creates isolated browser contexts. [pkg/protocols/headless/engine/engine.go:21-32]() |
| **Action Layer** | `Page`, `ExecuteActions` | Orchestrates the sequence of DOM interactions (click, input, navigate). [pkg/protocols/headless/engine/page_actions.go:49-187]() |

**Sources:** [pkg/protocols/headless/request.go:30-40](), [pkg/protocols/headless/engine/engine.go:21-32](), [pkg/protocols/headless/engine/page_actions.go:49-187]()

## Browser Engine Integration

The engine is initialized during runner setup. It manages the lifecycle of the Chromium process, including temporary data directories and proxy configuration.

### Initialization and Lifecycle

The `engine.New` function configures the browser launcher with security flags and performance optimizations.

```mermaid
sequenceDiagram
    participant R as Request
    participant B as engine.Browser
    participant L as rod/launcher
    participant C as Chromium
    
    R->>B: NewInstance()
    B->>L: New()
    Note over L: Set Flags: --no-sandbox, --disable-gpu, --incognito
    L->>C: Launch()
    C-->>B: DevTools URL
    B-->>R: *Instance
```

**Diagram: Browser Engine Initialization Flow**

Key initialization logic:
- **Sandbox Handling**: Automatically detects if `--no-sandbox` is required (e.g., on Linux). [pkg/protocols/headless/engine/engine.go:137-141]()
- **Proxy Support**: Supports upstream proxies via `options.AliveHttpProxy`. [pkg/protocols/headless/engine/engine.go:85-87]()
- **Custom Headers**: Merges global custom headers (via `-H` flag) into the browser context. [pkg/protocols/headless/engine/engine.go:105-122]()
- **Chromium Discovery**: Fallback to installed Chrome if on Musl-based systems (e.g., Alpine) or if `UseInstalledChrome` is set. [pkg/protocols/headless/engine/engine.go:71-78]()
- **HTTP Client**: Uses a custom `http.Client` for CDP communication, integrating with Nuclei's `fastdialer` and TLS impersonation settings. [pkg/protocols/headless/engine/http_client.go:23-63]()

**Sources:** [pkg/protocols/headless/engine/engine.go:35-134](), [pkg/protocols/headless/engine/engine.go:137-141](), [pkg/protocols/headless/engine/http_client.go:23-63]()

## Action Sequences

Headless templates execute a list of `Action` steps. Each step corresponds to a specific browser operation.

### Execution Flow

The `ExecuteActions` function iterates through template steps and maps them to `Page` methods.

[pkg/protocols/headless/engine/page_actions.go:73-185]():
```go
for _, act := range actions {
    switch act.ActionType.ActionType {
    case ActionNavigate:
        err = p.NavigateURL(act, outData)
    case ActionScript:
        err = p.RunScript(act, outData)
    case ActionClick:
        err = p.ClickElement(act, outData)
    case ActionTextInput:
        err = p.InputElement(act, outData)
    case ActionWaitLoad:
        event := proto.PageLifecycleEventNameLoad
        err = p.WaitPageLifecycleEvent(act, outData, event)
    // ...
    }
}
```

### Supported Action Types

| Action | Implementation Method | Description |
|--------|-----------------------|-------------|
| `navigate` | `NavigateURL` | Navigates to a URL, supporting template variables. |
| `script` | `RunScript` | Executes JavaScript in the page context. |
| `click` | `ClickElement` | Clicks an element identified by a CSS/XPath selector. |
| `rightclick` | `RightClickElement` | Right-clicks an element. [pkg/protocols/headless/engine/page_actions.go:104]() |
| `waitevent` | `WaitEvent` | Waits for specific CDP events (e.g., `Page.loadEventFired`). [pkg/protocols/headless/engine/page_actions.go:139-144]() |
| `screenshot` | `Screenshot` | Captures a page screenshot. [pkg/protocols/headless/engine/page_actions.go:107-108]() |
| `filesinput` | `FilesInput` | Uploads files (requires `AllowLocalFileAccess`). [pkg/protocols/headless/engine/page_actions.go:147-157]() |
| `keyboard` | `KeyboardAction` | Simulates keyboard input. [pkg/protocols/headless/engine/page_actions.go:168-169]() |
| `waitvisible` | `WaitVisible` | Waits until a specific element appears in the DOM. [pkg/protocols/headless/engine/page_actions.go:203-210]() |

**Sources:** [pkg/protocols/headless/engine/page_actions.go:73-185](), [pkg/protocols/headless/engine/page_actions.go:147-157](), [pkg/protocols/headless/engine/page_actions.go:203-210]()

## Request Orchestration

The `Request.ExecuteWithResults` method manages the lifecycle of a single headless execution, from variable evaluation to result callback.

### Data Flow

1. **Variable Evaluation**: Merges dynamic variables, payloads, and constants into a `scope`. [pkg/protocols/headless/request.go:54-69]()
2. **Instance Creation**: Obtains a new browser instance from the pool. [pkg/protocols/headless/request.go:135-140]()
3. **Cookie Synchronization**: Injects cookies from the Nuclei `CookieJar` into the browser before execution [pkg/protocols/headless/engine/page.go:158-184]() and extracts updated cookies after execution. [pkg/protocols/headless/engine/page.go:191-208]()
4. **Response Capture**: Captures the final HTML state, status code, and response headers for matching. [pkg/protocols/headless/engine/page.go:220-228]()

### Network Hijacking and Security

To provide detailed logs and manipulate requests, Nuclei uses two types of hijacking:
- **Global Hijacking**: Uses `rod.HijackRouter` for modification actions (SetHeader, SetMethod, SetBody). [pkg/protocols/headless/engine/page.go:122-128]()
- **Native Hijacking**: Uses `proto.Fetch` for passive response observation and security enforcement. [pkg/protocols/headless/engine/page.go:130-140]()

**Security Enforcement**: The `protocolstate.ValidateNFailRequest` function is called during hijacking to block unauthorized protocols (e.g., `file://` unless `-lfa` is set) or restricted hosts. [pkg/protocols/common/protocolstate/headless.go:48-64]()

**Sources:** [pkg/protocols/headless/request.go:54-69](), [pkg/protocols/headless/engine/page.go:122-140](), [pkg/protocols/headless/engine/page.go:158-208](), [pkg/protocols/common/protocolstate/headless.go:48-64]()

## Execution Flow and Error Handling

Headless execution is wrapped in recovery logic to handle potential browser crashes or Rod library panics.

```mermaid
graph TD
    Start["ExecuteWithResults()"]
    Sub["executeRequestWithPayloads()"]
    Run["instance.Run()"]
    Actions["ExecuteActions()"]
    Cleanup["Defer instance.Close()"]
    
    Start --> Sub
    Sub --> Run
    Run --> Actions
    Actions -- "Error/Success" --> Sub
    Sub --> Cleanup
```

**Diagram: Execution and Cleanup Flow**

- **Timeout Management**: Operations are governed by `PageTimeout` and individual action deadlines. [pkg/protocols/headless/request.go:152-156]()
- **Resource Cleanup**: Browser pages and temporary directories are aggressively cleaned up via `defer` blocks to prevent memory leaks. [pkg/protocols/headless/request.go:141-143](), [pkg/protocols/headless/engine/engine.go:188-196]()

**Sources:** [pkg/protocols/headless/request.go:135-170](), [pkg/protocols/headless/engine/page_actions.go:63-71](), [pkg/protocols/headless/engine/engine.go:188-196]()

## Matching and Extraction

The Headless protocol implements the `protocols.Request` interface, providing specific logic for matching against browser-rendered data.

| Part | Description |
|------|-------------|
| `body` / `data` | The final rendered HTML of the page. [pkg/protocols/headless/request.go:79-89]() |
| `header` | HTTP response headers captured during navigation. [pkg/protocols/headless/request.go:79-89]() |
| `status_code` | The HTTP status code of the main navigation request. [pkg/protocols/headless/request.go:79-89]() |
| `history` | A record of raw request/response pairs captured during the session. [pkg/protocols/headless/engine/page.go:45-49]() |

**Sources:** [pkg/protocols/headless/request.go:79-89](), [pkg/protocols/headless/engine/page.go:45-49]()

## Integration Testing

The headless protocol is verified through a suite of integration tests that spin up local HTTP servers and validate DOM interactions.

| Test Case | Purpose |
|-----------|---------|
| `TestActionNavigate` | Verifies navigation and basic title matching. [pkg/protocols/headless/engine/page_actions_test.go:156-176]() |
| `TestActionScript` | Ensures JavaScript execution and value extraction. [pkg/protocols/headless/engine/page_actions_test.go:178-200]() |
| `TestPageElementByRendersLocatorArguments` | Validates element selection via CSS, XPath, and JS. [pkg/protocols/headless/engine/page_actions_test.go:77-128]() |
| `TestLocatorInteractshTracking` | Ensures OAST interactions are tracked during DOM operations. [pkg/protocols/headless/engine/page_actions_test.go:130-154]() |

**Sources:** [pkg/protocols/headless/engine/page_actions_test.go:77-200]()

---

# Page: Authentication and Secrets

# Authentication and Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/lazy.go](internal/runner/lazy.go)
- [internal/runner/lazy_test.go](internal/runner/lazy_test.go)
- [pkg/authprovider/authx/dynamic.go](pkg/authprovider/authx/dynamic.go)
- [pkg/authprovider/authx/dynamic_test.go](pkg/authprovider/authx/dynamic_test.go)
- [pkg/authprovider/file.go](pkg/authprovider/file.go)
- [pkg/authprovider/file_test.go](pkg/authprovider/file_test.go)
- [pkg/authprovider/interface.go](pkg/authprovider/interface.go)
- [pkg/authprovider/multi.go](pkg/authprovider/multi.go)
- [pkg/protocols/common/automaticscan/automaticscan.go](pkg/protocols/common/automaticscan/automaticscan.go)
- [pkg/protocols/common/automaticscan/util.go](pkg/protocols/common/automaticscan/util.go)
- [pkg/templates/types/cluster_mappings.go](pkg/templates/types/cluster_mappings.go)

</details>



## Purpose and Scope

This document describes Nuclei's authentication and secrets management system, which enables templates to access credentials and perform dynamic authentication. The system supports both static secrets loaded from files and dynamic authentication via executable templates.

**Key capabilities:**
- Loading credentials from secrets files (YAML/JSON format) via `FileAuthProvider` [pkg/authprovider/file.go:16-21]().
- Dynamic authentication through authentication templates using the `authx` package [pkg/authprovider/authx/dynamic.go:32-43]().
- Thread-safe lazy credential fetching to execute auth templates only when needed [pkg/authprovider/authx/dynamic.go:17-22]().
- Integration with protocol handlers via `ExecutorOptions` [pkg/protocols/common/automaticscan/automaticscan.go:46]().
- Support for complex authentication flows where one template extracts values (e.g., tokens) for use in subsequent requests [internal/runner/lazy_test.go:49-63]().

For details on the underlying interfaces and file loading, see [Auth Provider System](#5.1). For details on dynamic strategies and lazy fetching, see [Dynamic Authentication Strategies](#5.2).

---

## Architecture Overview

The authentication system is initialized within the `Runner` and injected into the `ExecutorOptions` used by all protocol executors.

Title: Authentication System Initialization Flow
```mermaid
graph TB
    subgraph "Configuration Layer"
        CLI["CLI Options<br/>-sf / --secrets-file"]
        TypesOpts["types.Options<br/>pkg/types/types.go"]
        SecretsFiles["Secrets Files<br/>(YAML/JSON)"]
    end
    
    subgraph "Runner Initialization"
        Runner["Runner.New()<br/>internal/runner/runner.go"]
        AuthTmplStore["Auth Template Store<br/>GetAuthTmplStore()"]
        LazyFetch["LazyFetchSecret<br/>GetLazyAuthFetchCallback()"]
    end
    
    subgraph "Auth Provider System"
        AuthProvider["AuthProvider Interface<br/>pkg/authprovider"]
        FileAuthProvider["FileAuthProvider<br/>pkg/authprovider"]
        MultiAuthProvider["MultiAuthProvider<br/>pkg/authprovider"]
    end
    
    subgraph "Executor Integration"
        ExecutorOpts["ExecutorOptions<br/>pkg/protocols/protocols.go"]
        Protocols["Protocol Handlers<br/>HTTP/DNS/Network/Code"]
    end
    
    CLI --> TypesOpts
    SecretsFiles --> TypesOpts
    
    TypesOpts --> Runner
    Runner --> AuthTmplStore
    AuthTmplStore --> LazyFetch
    
    LazyFetch --> AuthProvider
    Runner --> AuthProvider
    
    AuthProvider --> ExecutorOpts
    ExecutorOpts --> Protocols
    
    style AuthProvider fill:#f9f9f9
    style ExecutorOpts fill:#f9f9f9
```
**Sources:** [internal/runner/lazy.go:31-65](), [pkg/authprovider/interface.go:49-59](), [pkg/protocols/common/automaticscan/automaticscan.go:46-54]()

---

## Core Components

### AuthProvider Interface
The `AuthProvider` is the central abstraction for authentication. It manages secrets and provides credentials to templates via `LookupAddr`, `LookupURL`, and `LookupURLX` methods [pkg/authprovider/interface.go:22-38]().

### Secrets Files
Secrets files contain static and dynamic credentials. They are processed by `FileAuthProvider`, which maps secrets to specific domains or regex patterns [pkg/authprovider/file.go:57-90]().

### Dynamic Authentication (authx)
The `authx` package provides logic for dynamic credential retrieval. A `Dynamic` struct defines the template path and variables required to generate a secret [pkg/authprovider/authx/dynamic.go:32-43](). It uses a `fetchState` to ensure that even under high concurrency, the authentication template is executed exactly once [pkg/authprovider/authx/dynamic_test.go:190-226]().

Title: Code Entity Space - Auth System
```mermaid
classDiagram
    class ExecutorOptions {
        +AuthProvider AuthProvider
        +Options *types.Options
    }
    class AuthProvider {
        <<interface>>
        +LookupAddr(addr string) []AuthStrategy
        +PreFetchSecrets() error
        +GetTemplatePaths() []string
    }
    class Dynamic {
        +TemplatePath string
        +Variables []KV
        +Extracted map[string]interface{}
        +Fetch(isFatal bool) error
    }
    class AuthStrategy {
        <<interface>>
        +Apply(req *http.Request)
    }
    class FileAuthProvider {
        +Path string
        +domains map[string][]AuthStrategy
        +compiled map[*regexp.Regexp][]AuthStrategy
    }

    ExecutorOptions --> AuthProvider : uses
    Dynamic --> AuthStrategy : generates
    FileAuthProvider ..|> AuthProvider : implements
    MultiAuthProvider ..|> AuthProvider : implements
```
**Sources:** [pkg/authprovider/interface.go:22-38](), [pkg/authprovider/authx/dynamic.go:32-43](), [pkg/authprovider/file.go:16-21]()

---

## Lazy Fetch Mechanism

Nuclei implements a thread-safe "lazy" fetching strategy for secrets using `sync.Once` inside a `fetchState` struct [pkg/authprovider/authx/dynamic.go:17-22]().

1. **Detection**: An executor identifies a missing required secret for a target during request preparation.
2. **Trigger**: The `AuthProvider` invokes `Fetch()` on a `Dynamic` secret [pkg/authprovider/authx/dynamic.go:214-222]().
3. **Execution**: The `GetLazyAuthFetchCallback` executes the specified auth template using a specialized `loader.Store` [internal/runner/lazy.go:31-65](), [internal/runner/lazy.go:137-140]().
4. **Extraction**: Values are captured from `OperatorsResult.DynamicValues` (picking the longest match) and `OperatorsResult.Extracts` [internal/runner/lazy.go:118-133]().
5. **Injection**: Extracted values are applied to the secret's headers, cookies, or query parameters using a `replacer` [pkg/authprovider/authx/dynamic.go:131-190]().

For details, see [Dynamic Authentication Strategies](#5.2).

---

## Protocol Integration

Authentication is integrated into the protocol execution flow via `ExecutorOptions`. 

| Feature | Implementation |
|----------|------------------|
| **Multi-Provider** | `MultiAuthProvider` wraps multiple sources and returns the first matching strategy [pkg/authprovider/multi.go:13-20](). |
| **Address Lookup** | Normalizes `host:port` (stripping 80/443) to match defined secrets [pkg/authprovider/file.go:128-150](). |
| **Pre-Fetching** | `PreFetchSecrets()` allows resolving all dynamic secrets before starting the main scan [pkg/authprovider/interface.go:37](). |
| **Automatic Scanning** | `automaticscan.Service` uses `ExecutorOptions` to maintain state across target fingerprinting [pkg/protocols/common/automaticscan/automaticscan.go:53-65](). |

**Sources:** [pkg/authprovider/multi.go:13-29](), [pkg/authprovider/file.go:128-150](), [pkg/protocols/common/automaticscan/automaticscan.go:44-65]()

---

## Child Pages

- [Auth Provider System](#5.1) — Detailed documentation of the `AuthProvider` interface, `FileAuthProvider`, `MultiAuthProvider`, and address-based lookup strategies.
- [Dynamic Authentication Strategies](#5.2) — Deep dive into the `authx` package, pre-fetch modes, template-based secret retrieval, and the `LazyFetchSecret` implementation.

**Sources:** [pkg/authprovider/interface.go:1-59](), [pkg/authprovider/authx/dynamic.go:1-222](), [internal/runner/lazy.go:1-151]()

---

# Page: Auth Provider System

# Auth Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/authprovider/authx/file.go](pkg/authprovider/authx/file.go)
- [pkg/authprovider/file.go](pkg/authprovider/file.go)
- [pkg/authprovider/interface.go](pkg/authprovider/interface.go)
- [pkg/authprovider/multi.go](pkg/authprovider/multi.go)
- [pkg/fuzz/component/path.go](pkg/fuzz/component/path.go)
- [pkg/fuzz/component/path_test.go](pkg/fuzz/component/path_test.go)
- [pkg/fuzz/frequency/tracker.go](pkg/fuzz/frequency/tracker.go)
- [pkg/protocols/common/generators/generators.go](pkg/protocols/common/generators/generators.go)
- [pkg/protocols/common/generators/generators_test.go](pkg/protocols/common/generators/generators_test.go)
- [pkg/reporting/exporters/mongo/mongo.go](pkg/reporting/exporters/mongo/mongo.go)

</details>



The **Auth Provider System** in Nuclei is a centralized infrastructure designed to manage and inject authentication credentials into protocol requests. It abstracts the complexity of credential management by providing a unified interface for resolving secrets based on the target's address or URL. This system supports static file-based secrets, dynamic authentication strategies (e.g., Bearer tokens, API keys), and multi-provider resolution.

## Core Interface: AuthProvider

The `AuthProvider` interface is the primary contract for all authentication management within Nuclei. It is defined to allow protocol executors to retrieve relevant secrets for a specific target during the scan lifecycle.

### Interface Definition
The interface requires implementation of methods to look up secrets based on network addresses or full URLs.

| Method | Description |
|--------|-------------|
| `LookupAddr(addr string)` | Retrieves secrets associated with a specific host/address (e.g., `scanme.sh` or `scanme.sh:443`). [pkg/authprovider/interface.go:25-25]() |
| `LookupURL(u *url.URL)` | Retrieves secrets associated with a standard Go URL struct. [pkg/authprovider/interface.go:28-28]() |
| `LookupURLX(u *urlutil.URL)` | Retrieves secrets associated with a ProjectDiscovery `urlutil.URL` struct. [pkg/authprovider/interface.go:31-31]() |
| `GetTemplatePaths()` | Returns paths to templates used for dynamic secret fetching. [pkg/authprovider/interface.go:34-34]() |
| `PreFetchSecrets()` | Triggers immediate authentication for dynamic secrets instead of lazy-loading. [pkg/authprovider/interface.go:37-37]() |

**Sources:** [pkg/authprovider/interface.go:22-38]()

---

## System Architecture and Data Flow

The Auth Provider system is initialized during the runner setup. When a template is executed, the protocol handler queries the provider to enrich the request.

### Auth Resolution Flow
The following diagram illustrates how the system resolves authentication for a specific request, specifically highlighting the interaction between the `Runner` and the `authx` dynamic engine.

**Diagram: Auth Resolution Data Flow**
```mermaid
graph TD
    subgraph "Initialization Space"
        A["Runner"] --> B["authprovider.NewAuthProvider()"]
        B --> C["MultiAuthProvider"]
    end

    subgraph "Execution Space (Code Entity Space)"
        D["protocols.Executer.ExecuteWithResults()"] --> E["AuthProvider.LookupURL(target)"]
        E --> F{"MultiAuthProvider.LookupAddr()"}
        F --> G["FileAuthProvider"]
    end

    subgraph "Secret Retrieval"
        G --> H{"Strategy Type"}
        H -- "Static" --> I["authx.Secret.GetStrategy()"]
        H -- "Dynamic" --> J["authx.DynamicAuthStrategy"]
        J --> K["Dynamic.Fetch()"]
        K --> L["authx.LazyFetchSecret (Callback)"]
    end

    L --> M["Request Enrichment"]
```
**Sources:** [pkg/authprovider/interface.go:49-59](), [pkg/authprovider/multi.go:22-30](), [pkg/authprovider/file.go:128-150](), [pkg/authprovider/authx/file.go:68-82]()

---

## Provider Implementations

### 1. FileAuthProvider
The `FileAuthProvider` loads secrets from a local YAML/JSON file via `authx.GetAuthDataFromFile`. It maintains an internal mapping of domains and compiled regular expressions to `AuthStrategy` objects. [pkg/authprovider/file.go:16-21]()

* **Lookup Logic:** It normalizes addresses (stripping default ports like 80/443) and performs lookups against both literal domain strings and compiled regexes. [pkg/authprovider/file.go:131-147]()
* **Initialization:** During `init()`, it iterates through all secrets and dynamic configurations to build the lookup maps. [pkg/authprovider/file.go:57-125]()

### 2. MultiAuthProvider
The `MultiAuthProvider` acts as a convenience wrapper for multiple `AuthProvider` instances. [pkg/authprovider/multi.go:13-15]()
* It returns the first matching auth strategy found across its internal list of providers. [pkg/authprovider/multi.go:22-30]()

### 3. Dynamic Authentication (authx)
The `authx` package handles complex authentication flows where a secret (like a Bearer token) must be retrieved by executing a template (e.g., a login request).

* **Strategy Resolution:** The `Secret.GetStrategy()` method maps the `AuthType` (BasicAuth, BearerToken, etc.) to a specific implementation like `NewBasicAuthStrategy`. [pkg/authprovider/authx/file.go:68-82]()
* **Supported Types:** The system supports `BasicAuth`, `BearerToken`, `Header`, `Cookie`, and `Query` authentication types. [pkg/authprovider/authx/file.go:19-25]()
* **Validation:** Each secret is validated for required fields (e.g., username/password for BasicAuth, tokens for Bearer) before the provider is initialized. [pkg/authprovider/authx/file.go:84-148]()

**Sources:** [pkg/authprovider/file.go:16-54](), [pkg/authprovider/multi.go:10-20](), [pkg/authprovider/authx/file.go:1-148]()

---

## Entity Relationship Diagram

This diagram maps the authentication concepts to the specific Go structs and interfaces found in the `authprovider` and `authx` packages.

**Diagram: Auth System Code Entities**
```mermaid
classDiagram
    class AuthProvider {
        <<interface>>
        +LookupAddr(string)
        +LookupURL(*url.URL)
        +PreFetchSecrets()
    }

    class FileAuthProvider {
        -store *authx.Authx
        -compiled map[*regexp.Regexp][]AuthStrategy
        -domains map[string][]AuthStrategy
        +init()
    }

    class Authx {
        +ID string
        +Secrets []Secret
        +Dynamic []Dynamic
    }

    class Secret {
        +Type string
        +Domains []string
        +Username string
        +Password string
        +GetStrategy() AuthStrategy
    }

    class AuthStrategy {
        <<interface>>
        +Apply(*http.Request)
    }

    class MultiAuthProvider {
        +Providers []AuthProvider
        +LookupAddr(string)
    }

    AuthProvider <|-- FileAuthProvider
    AuthProvider <|-- MultiAuthProvider
    FileAuthProvider o-- Authx
    Authx o-- Secret
```
**Sources:** [pkg/authprovider/interface.go:22-38](), [pkg/authprovider/file.go:16-21](), [pkg/authprovider/authx/file.go:39-65](), [pkg/authprovider/multi.go:13-15]()

---

## Key Functions and Methods

| Function | File Path | Description |
|----------|-----------|-------------|
| `NewAuthProvider` | `pkg/authprovider/interface.go` | Factory function that creates a `MultiAuthProvider` from a list of secret files. [pkg/authprovider/interface.go:49-59]() |
| `NewFileAuthProvider` | `pkg/authprovider/file.go` | Initializes a file-based provider, parsing YAML/JSON and validating secrets. [pkg/authprovider/file.go:24-54]() |
| `LookupAddr` | `pkg/authprovider/file.go` | Performs the core matching logic, checking if a host matches a static domain or a regex pattern. [pkg/authprovider/file.go:128-150]() |
| `GetAuthDataFromFile` | `pkg/authprovider/authx/file.go` | Reads and unmarshals the auth data from disk (JSON or YAML). [pkg/authprovider/authx/file.go:207-220]() |
| `PreFetchSecrets` | `pkg/authprovider/file.go` | Iterates through strategies and triggers dynamic fetching for all dynamic strategies immediately. [pkg/authprovider/file.go:174-194]() |

**Sources:** [pkg/authprovider/interface.go:49-59](), [pkg/authprovider/file.go:128-150](), [pkg/authprovider/authx/file.go:207-220](), [pkg/authprovider/file.go:174-194]()

---

# Page: Dynamic Authentication Strategies

# Dynamic Authentication Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/lazy.go](internal/runner/lazy.go)
- [internal/runner/lazy_test.go](internal/runner/lazy_test.go)
- [pkg/authprovider/authx/dynamic.go](pkg/authprovider/authx/dynamic.go)
- [pkg/authprovider/authx/dynamic_test.go](pkg/authprovider/authx/dynamic_test.go)
- [pkg/authprovider/file.go](pkg/authprovider/file.go)
- [pkg/authprovider/file_test.go](pkg/authprovider/file_test.go)
- [pkg/authprovider/interface.go](pkg/authprovider/interface.go)
- [pkg/authprovider/multi.go](pkg/authprovider/multi.go)
- [pkg/protocols/common/automaticscan/automaticscan.go](pkg/protocols/common/automaticscan/automaticscan.go)
- [pkg/protocols/common/automaticscan/util.go](pkg/protocols/common/automaticscan/util.go)
- [pkg/templates/types/cluster_mappings.go](pkg/templates/types/cluster_mappings.go)

</details>



The **Dynamic Authentication Strategy** system in Nuclei, implemented primarily within the `authx` package, provides a mechanism for handling complex authentication flows where secrets are not static but must be retrieved or generated at runtime. This system supports "lazy fetching," where authentication tokens or sessions are only retrieved when a template matching a specific domain is executed.

## 1. Architecture and Data Flow

The dynamic authentication system bridges the gap between static secret storage and active template execution. It allows Nuclei to execute a "pre-flight" template to obtain credentials (like a JWT or session cookie) and then inject those credentials into subsequent requests.

### Core Components

*   **`authx.Dynamic`**: The primary structure representing a dynamic secret. It contains a reference to an authentication template, variables required for that template, and the resulting static `Secret` once resolved. [[pkg/authprovider/authx/dynamic.go:32-43]]()
*   **`LazyFetchSecret`**: A callback function type used to trigger the execution of an authentication template to resolve a secret. [[pkg/authprovider/authx/dynamic.go:15-15]]()
*   **`fetchState`**: A thread-safe mechanism using `sync.Once` to ensure that a dynamic secret is only fetched once, even if multiple templates attempt to use it simultaneously. [[pkg/authprovider/authx/dynamic.go:19-22]]()

### Logic Flow: Dynamic Secret Resolution

The following diagram illustrates how a dynamic secret is resolved from a template and applied to the execution context.

**Dynamic Auth Resolution Flow**
```mermaid
sequenceDiagram
    participant R as "Runner"
    participant LP as "GetLazyAuthFetchCallback"
    participant TS as "loader.Store (AuthStoreId)"
    participant E as "Template.Executer"
    participant D as "authx.Dynamic"

    R->>D: "Fetch(isFatal)"
    D->>D: "check fetchState.once"
    Note over D: If not already fetched
    D->>LP: "Invoke callback(d)"
    LP->>TS: "LoadTemplates(d.TemplatePath)"
    TS-->>LP: "Compiled Template"
    LP->>E: "ExecuteWithResults(ctx)"
    E-->>LP: "InternalWrappedEvent (with Extracted values)"
    LP->>D: "Update d.Extracted map"
    LP->>D: "applyValuesToSecret()"
    Note over D: Replaces {{vars}} in Headers/Cookies
    D-->>R: "Success"
```
Sources: [pkg/authprovider/authx/dynamic.go:214-230](), [internal/runner/lazy.go:68-151](), [internal/runner/lazy.go:59-59]()

## 2. Template-Based Secret Retrieval

Nuclei can use standard Nuclei templates to perform authentication. This is configured via the `template` field in a secrets file.

### Implementation Details
The `internal/runner` package initializes a specialized `loader.Store` specifically for authentication templates using `loader.AuthStoreId`. [[internal/runner/lazy.go:31-65]]()

1.  **Variable Injection**: Variables defined in the secrets file (e.g., `username`, `password`) are passed into the authentication template. Environment variables starting with `$` are expanded using `env.ExpandWithEnv`, and CLI variables are replaced using `replacer.Replace`. [[internal/runner/lazy.go:93-107]]()
2.  **Extraction**: The authentication template must use `extractors` to capture the required token or cookie. The `LazyFetchCallback` listens for `e.OperatorsResult.Extracts` and `DynamicValues` to populate the `d.Extracted` map. [[internal/runner/lazy.go:110-133]]()
3.  **Substitution**: Once extracted, these values are substituted into the `Secret` structure's headers, cookies, or query parameters using the `{{variable_name}}` syntax via `applyValuesToSecret`. [[pkg/authprovider/authx/dynamic.go:131-190]]()
4.  **Flow Template Support**: The callback is designed to handle complex templates, such as those using the `flow` field (e.g., `http(1) && http(2)`), where only the final request might contain the required extractors. [[internal/runner/lazy_test.go:69-75]]()

### Supported Auth Types
The system supports several authentication types:
*   **BasicAuth**: Username and Password. [[pkg/authprovider/authx/dynamic_test.go:26-30]]()
*   **BearerToken**: Custom bearer tokens (e.g., `Authorization: Bearer {{token}}`). [[pkg/authprovider/authx/dynamic.go:175-177]]()
*   **Header**: Custom headers (e.g., `X-API-Key: {{key}}`). [[pkg/authprovider/authx/dynamic.go:133-141]]()
*   **Cookie**: Session cookies retrieved and parsed dynamically. [[pkg/authprovider/authx/dynamic.go:144-155]]()
*   **Query**: Parameters appended to the URL. [[pkg/authprovider/authx/dynamic.go:158-166]]()

Sources: [pkg/authprovider/authx/dynamic_test.go:14-115](), [pkg/authprovider/authx/dynamic.go:131-190](), [internal/runner/lazy.go:93-133]()

## 3. Thread Safety and Concurrency

Because Nuclei runs templates concurrently, multiple templates might require the same dynamic secret at the same time. The `authx` package handles this using a shared `fetchState`.

**Code Entity Mapping: Concurrency Control**
```mermaid
classDiagram
    class "authx.Dynamic" {
        +Secret Secret
        +string TemplatePath
        +KV[] Variables
        +fetchState* fetchState
        +Fetch(bool) error
        +Validate() error
    }
    class "authx.fetchState" {
        +sync.Once once
        +error err
    }
    class "authx.LazyFetchSecret" {
        <<closure>>
    }

    "authx.Dynamic" --> "authx.fetchState" : "shares state across copies"
    "authx.Dynamic" ..> "authx.LazyFetchSecret" : "executes on first Fetch()"
```
Sources: [pkg/authprovider/authx/dynamic.go:17-43](), [pkg/authprovider/authx/dynamic_test.go:132-227]()

Key behaviors:
*   **Blocking Waiters**: If one goroutine starts a `Fetch()`, all other goroutines calling `Fetch()` for the same secret will block on `d.fetchState.once.Do` until the first one completes. [[pkg/authprovider/authx/dynamic_test.go:133-188]]()
*   **Single Execution**: The `fetchCallback` is guaranteed to run exactly once per secret definition. [[pkg/authprovider/authx/dynamic_test.go:190-226]]()
*   **Non-Fatal Errors**: Errors during dynamic fetching are stored in `d.fetchState.err`. Subsequent calls return this cached error without re-attempting the fetch, preventing redundant network traffic. [[pkg/authprovider/authx/dynamic.go:193-201]]()

## 4. Integration with Protocol Executors

The `AuthProvider` is typically initialized within the `Runner` and passed into `ExecutorOptions`, making it available to all protocol handlers.

| Function | Role |
| :--- | :--- |
| `GetLazyAuthFetchCallback` | Creates the bridge between the Runner and the `authx` package, defining how to execute the auth template. [[internal/runner/lazy.go:68]]() |
| `applyValuesToSecret` | Performs the final template-variable substitution into request headers, cookies, and query params. [[pkg/authprovider/authx/dynamic.go:131]]() |
| `GetStrategies` | Triggers `Fetch()` and returns the list of resolved `AuthStrategy` objects (e.g., `DynamicAuthStrategy`). [[pkg/authprovider/authx/dynamic.go:193]]() |
| `GetAuthTmplStore` | Configures a dedicated `loader.Store` for auth templates, isolating them from vulnerability templates. [[internal/runner/lazy.go:31]]() |

### Validation and Lifecycle
Before a dynamic secret can be used, it must be validated via `Validate()`, which initializes the `fetchState`. [[pkg/authprovider/authx/dynamic.go:79-103]]() During validation of dynamic secrets, cookie parsing is temporarily skipped (`skipCookieParse = true`) because the actual cookie values often contain DSL placeholders like `{{token}}` that would fail standard cookie format validation. [[pkg/authprovider/authx/dynamic.go:90-91]]()

### Pre-Fetch Mode
While the system defaults to lazy fetching, the `AuthProvider` interface also supports `PreFetchSecrets()`. This method iterates through all registered dynamic secrets and triggers their `Fetch()` logic immediately, which is useful for environments where network access for authentication must be confirmed before the main scan starts. [[pkg/authprovider/file.go:174-194]](), [[pkg/authprovider/interface.go:35-37]]()

Sources: [internal/runner/lazy.go:31-151](), [pkg/authprovider/authx/dynamic.go:79-210](), [pkg/authprovider/file.go:174-194](), [pkg/authprovider/interface.go:19-38]()

---

# Page: Output and Reporting

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/output/multi_writer.go](pkg/output/multi_writer.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/output/output_stats.go](pkg/output/output_stats.go)
- [pkg/output/stats/stats.go](pkg/output/stats/stats.go)
- [pkg/output/stats/stats_test.go](pkg/output/stats/stats_test.go)
- [pkg/output/stats/waf/regexes.json](pkg/output/stats/waf/regexes.json)
- [pkg/output/stats/waf/waf.go](pkg/output/stats/waf/waf.go)
- [pkg/output/stats/waf/waf_test.go](pkg/output/stats/waf/waf_test.go)
- [pkg/progress/progress.go](pkg/progress/progress.go)
- [pkg/progress/progress_test.go](pkg/progress/progress_test.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This page describes the output and reporting system of Nuclei, which handles how scan results are processed, formatted, and exported to various destinations. This includes standard output formats like JSON and Markdown, as well as integrations with issue tracking systems and cloud dashboards.

## Overview of Output System

The output and reporting system in Nuclei is responsible for processing scan results from template executions and delivering them through multiple channels. It provides flexible output options, from simple console output to structured formats like JSON or SARIF, and can forward findings to issue trackers like GitHub, GitLab, and Jira.

The system is architected around the `Writer` interface for local output and the `ReportingClient` for external destinations. It also includes a statistics tracking sub-system for monitoring status codes, errors, and WAF detections.

### System Architecture Diagram
The following diagram illustrates the flow from a `ResultEvent` to various output destinations.

```mermaid
flowchart TD
    subgraph "InternalEngine[pkg/core]"
        RE["output.ResultEvent"]
        IWE["output.InternalWrappedEvent"]
    end

    subgraph "OutputSystem[pkg/output]"
        MW["output.MultiWriter"]
        SW["output.StandardWriter"]
        STW["output.StatsOutputWriter"]
    end

    subgraph "ReportingSystem[pkg/reporting]"
        RC["reporting.Client"]
        T["reporting.Tracker"]
        E["reporting.Exporter"]
    end

    RE --> MW
    MW --> SW
    MW --> STW
    
    RE --> RC
    RC --> T
    RC --> E

    SW --> Console["Stdout / Console"]
    SW --> File["Local File (txt/json/sarif)"]
    
    STW --> Tracker["stats.Tracker"]
    Tracker --> WAF["waf.WafDetector"]

    T --> GitHub["GitHub Issues"]
    T --> Jira["Jira Tickets"]

    E --> ES["Elasticsearch"]
    E --> PDF["PDF Report"]
```

Sources: [pkg/output/output.go:48-65](), [pkg/output/multi_writer.go:7-9](), [pkg/output/output_stats.go:9-12](), [internal/runner/runner.go:83-111]()

## Output Writers

The `Writer` interface [pkg/output/output.go:48-65]() is the core component for result delivery. The `StandardWriter` [pkg/output/output.go:68-95]() handles the majority of CLI-based output tasks, including colorization via the `aurora` library and file-based logging.

### Writer Interface and Implementations

| Entity | Path | Responsibility |
| :--- | :--- | :--- |
| `Writer` | [pkg/output/output.go:48-65]() | Interface defining `Write`, `WriteFailure`, and `RequestStatsLog` methods. |
| `StandardWriter` | [pkg/output/output.go:68-95]() | Primary implementation for console and file output. Supports JSON, JSONL, and SARIF. |
| `MultiWriter` | [pkg/output/multi_writer.go:7-9]() | Wraps multiple writers to broadcast events to several destinations simultaneously. |
| `StatsOutputWriter` | [pkg/output/output_stats.go:9-12]() | Specialized writer that updates a `stats.Tracker` with status codes and WAF hits. |

For details on configuration and specific formats, see [Output Formats and Writers](#6.1).

Sources: [pkg/output/output.go:48-95](), [pkg/output/multi_writer.go:7-40](), [pkg/output/output_stats.go:9-54]()

## Statistics and WAF Detection

Nuclei includes a dedicated `stats` package to track the health and impact of a scan. This system monitors:
- **Status Codes**: Distribution of HTTP response codes [pkg/output/stats/stats.go:41-43]().
- **Error Kinds**: Classification of request failures [pkg/output/stats/stats.go:46-48]().
- **WAF Detection**: Identifying Web Application Firewalls using a regex-based `WafDetector` [pkg/output/stats/waf/waf.go:10-13]().

The `WafDetector` utilizes an embedded JSON of signatures [pkg/output/stats/waf/waf.go:27-28]() to identify providers like Cloudflare, Akamai, or ModSecurity during the scan [pkg/output/stats/waf/waf_test.go:14-50]().

Sources: [pkg/output/stats/stats.go:20-38](), [pkg/output/stats/waf/waf.go:10-71](), [pkg/output/output_stats.go:48-51]()

## Reporting System

The reporting system (found in `pkg/reporting`) allows Nuclei to integrate with SDLC workflows by automatically managing tickets or exporting data to centralized databases.

### Issue Tracker Integration
Nuclei interacts with platforms like GitHub, GitLab, Jira, and Linear. It supports:
- **Automatic Creation**: Opening new issues when a vulnerability is found.
- **Deduplication**: Checking if an issue already exists before creating a duplicate.
- **State Management**: Closing issues if a subsequent scan shows the vulnerability is resolved.

For details, see [Issue Tracker Integration](#6.2).

### Data Exporters
Exporters are designed for high-volume data storage or document generation. Supported destinations include:
- **Databases**: Elasticsearch, MongoDB, Splunk.
- **Documents**: PDF, Markdown.
- **Cloud**: ProjectDiscovery Cloud Platform (PDCP).

For details, see [Data Exporters](#6.3).

Sources: [internal/runner/runner.go:91-91](), [pkg/types/types.go:115-124]()

## Result Event Transformation

Every finding is encapsulated in an `output.ResultEvent`. This struct contains metadata about the template, the target, and the specific match found.

### ResultEvent Code Entity Map
This diagram maps the `ResultEvent` fields to the logical concepts used during reporting.

```mermaid
classDiagram
    class ResultEvent {
        +String TemplateID
        +model.Info Info
        +String Type
        +String Host
        +String Matched
        +String Request
        +String Response
        +List ExtractedResults
        +Map Metadata
    }
    note for ResultEvent "Defined in pkg/output/output.go"

    ResultEvent --> Info : Contains Metadata
    class Info {
        +String Name
        +severity.Severity Severity
        +List Tags
        +model.Classification Classification
    }
```

Sources: [pkg/output/output.go:160-210](), [pkg/output/output.go:173-173]()

## ProjectDiscovery Cloud Platform (PDCP)

Nuclei features native integration with the ProjectDiscovery Cloud Platform. This allows users to stream results directly to a cloud dashboard for team collaboration and historical tracking using the `--cloud` flag or the `UploadResultsToCloud` function [cmd/nuclei/main.go:170-175]().

For details, see [ProjectDiscovery Cloud Platform (PDCP)](#6.4).

## Configuration and Options

The reporting and output behavior is controlled via `types.Options`. Key configurations include:
- **Output Files**: `Output`, `SarifExport`, and `MarkdownExportDirectory` [pkg/types/types.go:97-124]().
- **Reporting Config**: `ReportingConfig` path for issue tracker credentials [pkg/types/types.go:117-118]().
- **Redaction**: `KeysToRedact` to mask sensitive data in output [pkg/output/output.go:88]().
- **JSON Control**: `JSON` and `JSONRequests` for structured logging [pkg/output/output.go:69-70]().

Sources: [pkg/types/types.go:97-124](), [pkg/output/output.go:68-95](), [cmd/nuclei/main.go:168-175]()

---

# Page: Output Formats and Writers

# Output Formats and Writers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/output/multi_writer.go](pkg/output/multi_writer.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/output/output_stats.go](pkg/output/output_stats.go)
- [pkg/output/stats/stats.go](pkg/output/stats/stats.go)
- [pkg/output/stats/stats_test.go](pkg/output/stats/stats_test.go)
- [pkg/output/stats/waf/regexes.json](pkg/output/stats/waf/regexes.json)
- [pkg/output/stats/waf/waf.go](pkg/output/stats/waf/waf.go)
- [pkg/output/stats/waf/waf_test.go](pkg/output/stats/waf/waf_test.go)
- [pkg/progress/progress.go](pkg/progress/progress.go)
- [pkg/progress/progress_test.go](pkg/progress/progress_test.go)
- [pkg/protocols/common/helpers/responsehighlighter/hexdump.go](pkg/protocols/common/helpers/responsehighlighter/hexdump.go)
- [pkg/protocols/common/helpers/responsehighlighter/response_highlighter_test.go](pkg/protocols/common/helpers/responsehighlighter/response_highlighter_test.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This page documents the internal architecture and implementation of Nuclei's output system, focusing on `StandardWriter`, supported export formats (JSON, JSONL, Markdown, SARIF), and the data flow from result generation to final report.

## Overview

Nuclei employs a modular output system designed to transform internal `ResultEvent` structures into various human-readable and machine-parseable formats. The primary engine for this is the `StandardWriter`, which coordinates console output, file logging, and metadata enrichment. For complex integrations, the `reporting.Client` manages specialized exporters and issue trackers.

## Output System Architecture

The output system bridges the gap between the execution engine and external consumers. When a template matcher or extractor triggers, an internal event is generated and passed to the writer.

### Data Flow: Event to Output
The following diagram illustrates how a `ResultEvent` is processed by the `StandardWriter` and dispatched to various destinations.

Title: Nuclei Output Data Flow
```mermaid
flowchart TD
    subgraph "Execution_Space"
        Executor["protocols.Executer"] -- "ExecuteWithResults" --> Event["output.ResultEvent"]
    end

    subgraph "Code_Entity_Space_StandardWriter"
        Event --> SW["StandardWriter.Write(event)"]
        SW --> Redact["Redaction (KeysToRedact)"]
        Redact --> Format{"Format Logic"}
        
        Format -- "Text/Console" --> Color["aurora.Aurora"]
        Format -- "JSON/JSONL" --> JSON["pkg/utils/json"]
    end

    subgraph "Output_Destinations"
        Color --> Stdout["os.Stdout"]
        JSON --> File["outputFile (io.WriteCloser)"]
        SW --> MW["output.MultiWriter"]
    end

    subgraph "Reporting_and_Exporting"
        MW --> Trackers["reporting.Client (Issue Trackers)"]
        MW --> Exporters["reporting.Exporter (SARIF, Markdown)"]
    end
```
Sources: [pkg/output/output.go:48-65](), [pkg/output/output.go:159-200](), [pkg/output/multi_writer.go:7-16]()

## StandardWriter Implementation

The `StandardWriter` is the core implementation of the `Writer` interface. It handles the complexities of concurrent writes, colorization, and multi-file output (trace, error, and result files).

### Key Components and Logic
- **Thread Safety**: Uses a `sync.Mutex` to prevent interleaved output during concurrent template execution [pkg/output/output.go:77-77]().
- **Colorization**: Utilizes the `aurora` library to provide severity-based coloring via `severityColors` [pkg/output/output.go:78-82]().
- **Result Counting**: Maintains an atomic counter `resultCount` to track the total number of findings across the scan [pkg/output/output.go:99-99]().
- **Redaction**: Supports redacting sensitive keys from output using `KeysToRedact` and `redactPatterns` regexes [pkg/output/output.go:88-93]().
- **Binary Content**: When binary data is encountered, Nuclei can generate highlighted hexdumps using `HighlightableHexDump` to visualize matches within non-printable data [pkg/protocols/common/helpers/responsehighlighter/hexdump.go:21-25]().

### WAF Detection and Stats
The `outputstats.Tracker` monitors network-level events that do not necessarily result in a vulnerability match but are critical for scan health.
- **WAF Detection**: The `WafDetector` uses embedded regexes (loaded from `regexes.json`) to identify security intermediaries like Cloudflare, Wordfence, or ModSecurity in HTTP responses [pkg/output/stats/waf/waf.go:27-53]().
- **Status Tracking**: `Tracker` maintains `SyncLockMap` instances for status codes, error kinds, and detected WAFs [pkg/output/stats/stats.go:20-25]().
- **Integration**: The `Runner` initializes the `httpStats` tracker which is then used by protocol executors to log status codes via `TrackStatusCode` and WAF hits via `TrackWAFDetected` [internal/runner/runner.go:100-100](), [pkg/output/stats/stats.go:41-61]().

Sources: [pkg/output/output.go:68-100](), [pkg/output/stats/stats.go:31-61](), [pkg/output/stats/waf/waf.go:55-66](), [pkg/protocols/common/helpers/responsehighlighter/hexdump.go:43-59]()

## Supported Formats and Exporters

Nuclei distinguishes between "Standard Output" (handled by `StandardWriter`) and "Reporting/Exporting" (handled by the reporting module).

### 1. JSON and JSONL
- **JSONL (JSON Lines)**: Each `ResultEvent` is serialized and written as a single line. This is enabled via the `json` field in `StandardWriter` [pkg/output/output.go:69-69]().
- **Request/Response**: Full request and response data can be included in JSON output via the `jsonReqResp` toggle [pkg/output/output.go:70-70]().

### 2. Markdown, SARIF, and PDF
These formats are handled via exporters defined in the `reporting` package and configured during runner initialization [internal/runner/options.go:26-30]().
- **Markdown**: Formats results into organized reports, often sorted by severity or host [pkg/types/types.go:119-122]().
- **SARIF**: Static Analysis Results Interchange Format for integration with GitHub Code Scanning and other CI/CD platforms [pkg/types/types.go:123-124]().
- **PDF**: Generates visual reports of the scan results [internal/runner/options.go:29-29]().

### 3. Deduplication
Deduplication ensures that if a vulnerability is found multiple times on the same host/template combination, it is only reported once to external trackers. This is typically managed via the `ReportingDB` or the `reporting` module logic [pkg/types/types.go:115-116]().

## Result Event Structure

The `ResultEvent` is the primary data structure passed to writers. It contains comprehensive metadata about the finding.

| Field | Type | Description |
|-------|------|-------------|
| `TemplateID` | `string` | The ID of the template that triggered [pkg/output/output.go:167](). |
| `Info` | `model.Info` | Metadata block (Name, Author, Severity, Tags) [pkg/output/output.go:173](). |
| `MatcherName` | `string` | Name of the specific matcher that matched [pkg/output/output.go:175](). |
| `Type` | `string` | The protocol type (http, dns, tcp, etc.) [pkg/output/output.go:179](). |
| `Host` | `string` | The host input on which match was found [pkg/output/output.go:181](). |
| `Matched` | `string` | The actual URL or input that triggered the match [pkg/output/output.go:191](). |
| `Metadata` | `map[string]interface{}` | Dynamic metadata extracted during execution [pkg/output/output.go:200](). |

Sources: [pkg/output/output.go:160-205]()

## Progress Tracking

The `Progress` interface and `StatsTicker` implementation provide real-time CLI feedback during scans.

Title: Progress and Statistics Interaction
```mermaid
sequenceDiagram
    participant E as protocols.Executer
    participant P as progress.StatsTicker
    participant S as clistats.StatisticsClient

    E->>P: IncrementRequests()
    P->>S: IncrementCounter("requests", 1)
    E->>P: IncrementMatched()
    P->>S: IncrementCounter("matched", 1)
    Note over P,S: Periodic Callback (StatsInterval)
    S->>P: makePrintCallback()
    P->>os.Stderr: [Duration] | RPS: X | Matched: Y | Requests: A/B
```
Sources: [pkg/progress/progress.go:17-35](), [pkg/progress/progress.go:118-131](), [pkg/progress/progress.go:145-211]()

- **Initialization**: `Init()` sets up counters for templates, hosts, and total expected requests using the `clistats` library [pkg/progress/progress.go:80-88]().
- **Dynamic Calculation**: RPS (Requests Per Second) and percentage completion are calculated dynamically during the `makePrintCallback` execution [pkg/progress/progress.go:175-205]().
- **Metrics Server**: Nuclei can start a local metrics server (default port 63636) to expose these statistics via an API [pkg/progress/progress.go:59-69]().

Sources: [pkg/progress/progress.go:40-77](), [pkg/progress/progress.go:113-143]()

---

# Page: Issue Tracker Integration

# Issue Tracker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/issue-tracker-config.yaml](cmd/nuclei/issue-tracker-config.yaml)
- [internal/runner/proxy.go](internal/runner/proxy.go)
- [internal/tests/integration/testdata/protocols/javascript/redis-lua-script.yaml](internal/tests/integration/testdata/protocols/javascript/redis-lua-script.yaml)
- [pkg/js/generated/ts/redis.ts](pkg/js/generated/ts/redis.ts)
- [pkg/js/libs/redis/redis.go](pkg/js/libs/redis/redis.go)
- [pkg/model/types/severity/severities.go](pkg/model/types/severity/severities.go)
- [pkg/model/types/severity/severity_test.go](pkg/model/types/severity/severity_test.go)
- [pkg/protocols/headless/engine/engine.go](pkg/protocols/headless/engine/engine.go)
- [pkg/protocols/headless/engine/http_client.go](pkg/protocols/headless/engine/http_client.go)
- [pkg/protocols/headless/engine/instance.go](pkg/protocols/headless/engine/instance.go)
- [pkg/protocols/headless/engine/page.go](pkg/protocols/headless/engine/page.go)
- [pkg/protocols/headless/engine/page_actions.go](pkg/protocols/headless/engine/page_actions.go)
- [pkg/protocols/headless/engine/page_actions_test.go](pkg/protocols/headless/engine/page_actions_test.go)
- [pkg/protocols/headless/engine/rules.go](pkg/protocols/headless/engine/rules.go)
- [pkg/protocols/headless/headless.go](pkg/protocols/headless/headless.go)
- [pkg/protocols/headless/request.go](pkg/protocols/headless/request.go)
- [pkg/reporting/format/format_utils.go](pkg/reporting/format/format_utils.go)
- [pkg/reporting/options.go](pkg/reporting/options.go)
- [pkg/reporting/reporting.go](pkg/reporting/reporting.go)
- [pkg/reporting/trackers/filters/filters.go](pkg/reporting/trackers/filters/filters.go)
- [pkg/reporting/trackers/gitea/gitea.go](pkg/reporting/trackers/gitea/gitea.go)
- [pkg/reporting/trackers/github/github.go](pkg/reporting/trackers/github/github.go)
- [pkg/reporting/trackers/gitlab/gitlab.go](pkg/reporting/trackers/gitlab/gitlab.go)
- [pkg/reporting/trackers/jira/jira.go](pkg/reporting/trackers/jira/jira.go)
- [pkg/reporting/trackers/jira/jira_test.go](pkg/reporting/trackers/jira/jira_test.go)
- [pkg/reporting/trackers/linear/linear.go](pkg/reporting/trackers/linear/linear.go)

</details>



## Purpose and Overview

Nuclei's issue tracker integration system provides an automated bridge between vulnerability discovery and remediation workflows. It allows the scanner to automatically create, update, and close issues in external tracking platforms based on scan results.

The system currently supports five major issue trackers:
- **Jira** (Cloud and On-Premise)
- **GitHub Issues**
- **GitLab Issues**
- **Gitea Issues**
- **Linear**

Key capabilities include:
- **Automated Lifecycle:** Creating issues for new findings and closing them when vulnerabilities are resolved.
- **Deduplication:** Searching existing issues by title or summary to prevent ticket flooding.
- **State Management:** Reopening closed issues if a vulnerability reappears.
- **Rich Context:** Injecting detailed finding metadata (CVEs, CVSS, Host, Evidence) into tracker fields using templates.
- **Granular Filtering:** Controlling which findings trigger issue creation via severity, tag, or template-based filters.

**Sources:** [pkg/reporting/reporting.go:40-50](), [pkg/reporting/trackers/jira/jira.go:1-178](), [pkg/reporting/trackers/github/github.go:1-55](), [pkg/reporting/trackers/gitlab/gitlab.go:1-53]()

---

## Architecture Overview

The reporting system is built around a pluggable interface architecture. The `ReportingClient` acts as a central dispatcher that receives `ResultEvent` objects from the Nuclei output system and routes them to configured `Tracker` and `Exporter` implementations.

### Data Flow and Entity Mapping

The following diagram bridges the natural language concepts of issue tracking to the specific code entities used in the Nuclei implementation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ScanResult["Vulnerability Finding"]
        Deduplication["Duplicate Check"]
        IssueTracker["Issue Tracker"]
        Config["YAML Configuration"]
    end

    subgraph "Code Entity Space"
        ResultEvent["output.ResultEvent<br/>(pkg/output/output.go)"]
        ReportingClient["reporting.ReportingClient<br/>(pkg/reporting/reporting.go)"]
        TrackerInterface["reporting.Tracker Interface<br/>(pkg/reporting/reporting.go)"]
        DedupeStorage["dedupe.Storage<br/>(pkg/reporting/dedupe/dedupe.go)"]
        ReportingOptions["reporting.Options<br/>(pkg/reporting/options.go)"]
        
        JiraIntegration["jira.Integration<br/>(pkg/reporting/trackers/jira/jira.go)"]
        GitHubIntegration["github.Integration<br/>(pkg/reporting/trackers/github/github.go)"]
        GitLabIntegration["gitlab.Integration<br/>(pkg/reporting/trackers/gitlab/gitlab.go)"]
        LinearIntegration["linear.Integration<br/>(pkg/reporting/trackers/linear/linear.go)"]
    end

    ScanResult -.-> ResultEvent
    Deduplication -.-> DedupeStorage
    IssueTracker -.-> TrackerInterface
    Config -.-> ReportingOptions

    ResultEvent --> ReportingClient
    ReportingClient --> DedupeStorage
    ReportingClient --> TrackerInterface
    
    TrackerInterface -- implements --- JiraIntegration
    TrackerInterface -- implements --- GitHubIntegration
    TrackerInterface -- implements --- GitLabIntegration
    TrackerInterface -- implements --- LinearIntegration
```

**Sources:** [pkg/reporting/reporting.go:40-68](), [pkg/reporting/reporting.go:76-183](), [pkg/reporting/trackers/jira/jira.go:170-177](), [pkg/reporting/trackers/github/github.go:23-26](), [pkg/reporting/trackers/linear/linear.go:25-29]()

---

## Tracker Interface

All issue tracker integrations must implement the `Tracker` interface defined in `pkg/reporting/reporting.go`. This ensures that the core engine can interact with any provider without knowing its internal API details.

### Tracker Class Diagram

```mermaid
classDiagram
    class Tracker {
        <<interface>>
        +Name() string
        +CreateIssue(event *output.ResultEvent) (*filters.CreateIssueResponse, error)
        +CloseIssue(event *output.ResultEvent) error
        +ShouldFilter(event *output.ResultEvent) bool
    }

    class JiraIntegration {
        -jira *jira.Client
        -options *jira.Options
        +CreateIssue(event)
        +CloseIssue(event)
        -evaluateCustomFieldValue(value, ctx, event)
    }

    class GitLabIntegration {
        -client *gitlab.Client
        -options *gitlab.Options
        +CreateIssue(event)
        +CloseIssue(event)
        -findIssueByTitle(title)
    }

    class GitHubIntegration {
        -client *github.Client
        -options *github.Options
        +CreateIssue(event)
        +CloseIssue(event)
    }

    Tracker <|.. JiraIntegration
    Tracker <|.. GitLabIntegration
    Tracker <|.. GitHubIntegration
```

### Interface Methods

| Method | Purpose |
|--------|---------|
| `Name()` | Returns the unique name of the tracker (e.g., "jira", "github"). [pkg/reporting/reporting.go:43]() |
| `CreateIssue()` | Handles the logic for checking duplicates and creating/updating issues. [pkg/reporting/reporting.go:45]() |
| `CloseIssue()` | Logic for transitioning an issue to a closed state. [pkg/reporting/reporting.go:47]() |
| `ShouldFilter()` | Checks if the event matches tracker-specific `allow-list` or `deny-list`. [pkg/reporting/reporting.go:49]() |

**Sources:** [pkg/reporting/reporting.go:40-50](), [pkg/reporting/trackers/jira/jira.go:170-177](), [pkg/reporting/trackers/gitlab/gitlab.go:76-133](), [pkg/reporting/trackers/github/github.go:86-146]()

---

## Jira Integration and Custom Fields

The Jira integration provides extensive customization through dynamic field mapping. It supports mapping Nuclei finding data to Jira's standard and custom fields using a template-based evaluation system.

### Template Evaluation Logic

The `evaluateCustomFieldValue` function in `pkg/reporting/trackers/jira/jira.go` processes field values. It prioritizes Go `text/template` syntax for flexibility but maintains legacy `$variable` support for backward compatibility.

```mermaid
sequenceDiagram
    participant J as jira.Integration
    participant T as text/template
    participant C as TemplateContext
    
    J->>J: evaluateCustomFieldValue(rawString)
    alt contains "{{"
        J->>C: buildTemplateContext(event)
        J->>T: evaluateTemplate(rawString, ctx)
        T-->>J: Rendered String
    else starts with "$"
        J->>J: Resolve legacy variable ($Host, $Severity, etc.)
    else plain string
        J-->>J: Return as-is
    end
```

### Available Template Variables

The `TemplateContext` struct provides access to the following fields for use in templates like `{{.Host}}` or `{{.Severity}}`:

| Field | Source Data |
|-------|-------------|
| `Host` | The target URL or IP. [pkg/reporting/trackers/jira/jira.go:47]() |
| `Name` | The name of the Nuclei template. [pkg/reporting/trackers/jira/jira.go:48]() |
| `Severity` | The severity level (Critical, High, etc.). [pkg/reporting/trackers/jira/jira.go:53]() |
| `CVSSScore` | Extracted from template classification. [pkg/reporting/trackers/jira/jira.go:56]() |
| `CVEID` | Comma-separated CVE identifiers. [pkg/reporting/trackers/jira/jira.go:57]() |
| `CWEID` | Comma-separated CWE identifiers. [pkg/reporting/trackers/jira/jira.go:58]() |

**Sources:** [pkg/reporting/trackers/jira/jira.go:33-63](), [pkg/reporting/trackers/jira/jira.go:101-144]()

---

## Duplicate Checking and Lifecycle Management

To prevent duplicate tickets for the same vulnerability across different scan runs, trackers implement search-based deduplication.

### The Create/Update Workflow

When `CreateIssue` is called:
1. **Deduplication Check:** If `DuplicateIssueCheck` is enabled, the tracker searches the platform for an existing issue with a matching summary/title. [pkg/reporting/trackers/gitlab/gitlab.go:91](), [pkg/reporting/trackers/linear/linear.go:89]()
2. **Existing Issue Found:**
    - A comment is added to the existing issue with the new finding details. [pkg/reporting/trackers/github/github.go:137](), [pkg/reporting/trackers/linear/linear.go:127]()
    - If the issue was `closed`, it is transitioned back to `open` or `reopened`. [pkg/reporting/trackers/gitlab/gitlab.go:106](), [pkg/reporting/trackers/linear/linear.go:106]()
3. **No Issue Found:** A new issue is created with the full report in the description. [pkg/reporting/trackers/github/github.go:110](), [pkg/reporting/trackers/gitlab/gitlab.go:120]()

### Issue Closing

The `CloseIssue` method is invoked by the `ReportingClient` if a previously tracked vulnerability is not detected in a subsequent scan. 
- **GitHub/GitLab/Gitea:** API calls are made to set the issue state to `closed`. [pkg/reporting/trackers/github/github.go:160](), [pkg/reporting/trackers/gitlab/gitlab.go:150]()
- **Jira:** Uses the configured `transitionID` to move the ticket to a terminal state. [pkg/reporting/trackers/jira/jira.go:275]()

**Sources:** [pkg/reporting/trackers/gitlab/gitlab.go:76-157](), [pkg/reporting/trackers/github/github.go:86-167](), [pkg/reporting/trackers/linear/linear.go:79-148]()

---

## Configuration and Filtering

Trackers are configured via a centralized YAML file (e.g., `issue-tracker-config.yaml`). This file defines authentication credentials, project destinations, and filtering rules.

### Global vs. Tracker Filters

Nuclei supports two layers of filtering:
1. **Global Filters:** Defined at the top level of `reporting.Options`, these apply to all trackers and exporters. [pkg/reporting/options.go:25-27]()
2. **Tracker Filters:** Defined within a specific tracker's configuration (e.g., `github.allow-list`), these only affect that specific integration. [pkg/reporting/trackers/github/github.go:41-44]()

### Configuration Example

```yaml
# Global Allow List
allow-list:
  severity: high, critical

github:
  username: "nuclei-bot"
  owner: "org-name"
  token: "ghp_XXXX"
  project-name: "vulnerabilities"
  duplicate-issue-check: true
  # Tracker-specific Deny List
  deny-list:
    tags: info, dos
```

**Sources:** [cmd/nuclei/issue-tracker-config.yaml:1-142](), [pkg/reporting/options.go:23-61](), [pkg/reporting/trackers/gitlab/gitlab.go:203-213]()

---

# Page: Data Exporters

# Data Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/issue-tracker-config.yaml](cmd/nuclei/issue-tracker-config.yaml)
- [pkg/model/types/severity/severities.go](pkg/model/types/severity/severities.go)
- [pkg/model/types/severity/severity_test.go](pkg/model/types/severity/severity_test.go)
- [pkg/reporting/exporters/es/elasticsearch.go](pkg/reporting/exporters/es/elasticsearch.go)
- [pkg/reporting/exporters/es/elasticsearch_test.go](pkg/reporting/exporters/es/elasticsearch_test.go)
- [pkg/reporting/exporters/jsonexporter/jsonexporter.go](pkg/reporting/exporters/jsonexporter/jsonexporter.go)
- [pkg/reporting/exporters/jsonl/jsonl.go](pkg/reporting/exporters/jsonl/jsonl.go)
- [pkg/reporting/exporters/markdown/markdown.go](pkg/reporting/exporters/markdown/markdown.go)
- [pkg/reporting/exporters/pdf/pdf.go](pkg/reporting/exporters/pdf/pdf.go)
- [pkg/reporting/exporters/pdf/pdf_test.go](pkg/reporting/exporters/pdf/pdf_test.go)
- [pkg/reporting/exporters/splunk/splunkhec.go](pkg/reporting/exporters/splunk/splunkhec.go)
- [pkg/reporting/format/format_utils.go](pkg/reporting/format/format_utils.go)
- [pkg/reporting/options.go](pkg/reporting/options.go)
- [pkg/reporting/reporting.go](pkg/reporting/reporting.go)
- [pkg/reporting/trackers/filters/filters.go](pkg/reporting/trackers/filters/filters.go)
- [pkg/reporting/trackers/gitea/gitea.go](pkg/reporting/trackers/gitea/gitea.go)
- [pkg/reporting/trackers/github/github.go](pkg/reporting/trackers/github/github.go)
- [pkg/reporting/trackers/gitlab/gitlab.go](pkg/reporting/trackers/gitlab/gitlab.go)
- [pkg/reporting/trackers/jira/jira.go](pkg/reporting/trackers/jira/jira.go)
- [pkg/reporting/trackers/jira/jira_test.go](pkg/reporting/trackers/jira/jira_test.go)

</details>



## Purpose and Scope

This document describes the Data Exporters subsystem in Nuclei, which provides integrations for writing vulnerability scan results to external data platforms and storage systems. Exporters are distinct from Issue Trackers (covered in [Issue Tracker Integration](#6.2)): while trackers create and manage tickets/issues, exporters persist raw result data to databases and analytics platforms for storage, querying, and analysis.

For information about output formats (JSON, JSONL, SARIF, Markdown) written to local files or stdout, see [Output Formats and Writers](#6.1). For cloud-based result storage, see [ProjectDiscovery Cloud Platform (PDCP)](#6.4).

**Sources:** [pkg/reporting/reporting.go:1-37](), [pkg/reporting/options.go:1-61]()

---

## Exporter Architecture

### Core Interface

All exporters implement the `Exporter` interface defined in the `reporting` package. This interface ensures a consistent contract for result persistence across different backends:

```go
// Exporter is an interface implemented by an issue exporter
type Exporter interface {
	// Close closes the exporter after operation
	Close() error
	// Export exports an issue to an exporter
	Export(event *output.ResultEvent) error
}
```

The `Export` method is invoked for every unique vulnerability finding that passes configured filters. The `Close` method is responsible for flushing buffered data and terminating connections to external services.

**Sources:** [pkg/reporting/reporting.go:52-58]()

### Integration with Reporting System

The `ReportingClient` acts as the orchestrator for all active exporters. During initialization in the `New` function, it populates an internal slice of `Exporter` objects based on the provided `Options`.

```mermaid
graph TB
    ResultEvent["output.ResultEvent<br/>Vulnerability Finding"]
    ReportingClient["ReportingClient<br/>pkg/reporting/reporting.go"]
    
    subgraph "Exporter Interface"
        ExporterInterface["Exporter Interface<br/>Export(event) error<br/>Close() error"]
    end
    
    subgraph "Data Platform Exporters"
        ESExporter["Exporter<br/>pkg/reporting/exporters/es/elasticsearch.go"]
        MongoExporter["Exporter<br/>pkg/reporting/exporters/mongo"]
        SplunkExporter["Exporter<br/>pkg/reporting/exporters/splunk/splunkhec.go"]
    end
    
    subgraph "File Format Exporters"
        MarkdownExporter["Exporter<br/>pkg/reporting/exporters/markdown/markdown.go"]
        SarifExporter["Exporter<br/>pkg/reporting/exporters/sarif"]
        JSONExporter["Exporter<br/>pkg/reporting/exporters/jsonexporter/jsonexporter.go"]
        JSONLExporter["Exporter<br/>pkg/reporting/exporters/jsonl/jsonl.go"]
        PDFExporter["Exporter<br/>pkg/reporting/exporters/pdf/pdf.go"]
    end
    
    ResultEvent --> ReportingClient
    ReportingClient --> ExporterInterface
    
    ExporterInterface -.implements.-> ESExporter
    ExporterInterface -.implements.-> MongoExporter
    ExporterInterface -.implements.-> SplunkExporter
    ExporterInterface -.implements.-> MarkdownExporter
    ExporterInterface -.implements.-> SarifExporter
    ExporterInterface -.implements.-> JSONExporter
    ExporterInterface -.implements.-> JSONLExporter
    ExporterInterface -.implements.-> PDFExporter
```

**Exporter Integration Flow**

**Sources:** [pkg/reporting/reporting.go:60-68](), [pkg/reporting/reporting.go:76-183]()

---

### Result Flow Through Exporters

The following sequence illustrates how a finding moves from the protocol executor to the external data platforms.

```mermaid
sequenceDiagram
    participant Protocol as Protocol Executor
    participant Output as Output Writer
    participant Reporting as ReportingClient
    participant Dedupe as Dedupe Storage
    participant Exporters as Exporter[]
    participant DataPlatform as External Platform
    
    Protocol->>Output: Write ResultEvent
    Output->>Reporting: CreateIssue(event)
    
    alt Deduplication Enabled
        Reporting->>Dedupe: Index(event)
        Dedupe-->>Reporting: unique=true
    end
    
    opt Global Filters Pass
        Note over Reporting: AllowList/DenyList Check
        
        loop For Each Exporter
            Reporting->>Exporters: Export(event)
            Exporters->>Exporters: Transform Data
            Exporters->>DataPlatform: Write to External System
            DataPlatform-->>Exporters: Success
            Exporters-->>Reporting: nil
        end
    end
    
    Note over Reporting: Scan Complete
    Reporting->>Exporters: Close()
    Exporters->>DataPlatform: Flush Buffered Data
```

**Data Export Sequence**

**Sources:** [pkg/reporting/reporting.go:284-338]()

---

## Available Exporters

### Elasticsearch Exporter

Exports scan results to an Elasticsearch index. It utilizes `protocolstate.Fastdialer` for network communication, ensuring consistency with Nuclei's global network policies.

**Configuration (`es.Options`):**

| Field | Type | Description |
|-------|------|-------------|
| `host` | string | Elasticsearch hostname |
| `ip` | string | Elasticsearch instance IP address |
| `port` | int | Elasticsearch port |
| `index-name` | string | Name of the index to write results |
| `ssl` | bool | Enable SSL/TLS for connection |
| `ssl-verification` | bool | Verify SSL certificates |
| `username` | string | Authentication username |
| `password` | string | Authentication password |

**Implementation:** The exporter wraps the `output.ResultEvent` into a `data` struct that adds a `@timestamp` field before JSON marshaling.

**Sources:** [pkg/reporting/exporters/es/elasticsearch.go:22-47](), [pkg/reporting/exporters/es/elasticsearch.go:126-133]()

---

### MongoDB Exporter

Writes findings to a MongoDB collection. It is designed for high-performance ingestion using batching.

**Key Features:**
- **Batching**: Buffers results in memory and performs bulk inserts when the `BatchSize` is reached.
- **Data Reduction**: Supports `OmitRaw` to exclude bulky request/response data from the database.
- **Lifecycle**: Automatically flushes any remaining buffered rows when the `Close()` method is called.

**Sources:** [pkg/reporting/options.go:55](), [pkg/reporting/reporting.go:177-183]()

---

### Splunk Exporter

Integrates with Splunk via the HTTP Event Collector (HEC). It automatically sets the `sourcetype` to `nuclei:splunk-hec:exporter:json`.

**Configuration (`splunk.Options`):**

| Field | Type | Description |
|-------|------|-------------|
| `host` | string | Splunk HEC endpoint URL |
| `port` | int | Splunk port |
| `token` | string | HEC authentication token |
| `index-name` | string | Target Splunk index |
| `ssl` | bool | Enable SSL/TLS |

**Sources:** [pkg/reporting/exporters/splunk/splunkhec.go:21-35](), [pkg/reporting/exporters/splunk/splunkhec.go:88-90]()

---

### PDF Exporter

Generates a visual report of all findings in PDF format using the `fpdf` library.

**Implementation Details:**
- **Sanitization**: The `safeStr` function replaces characters outside ISO-8859-1 with `?` to prevent rendering errors.
- **Omit Raw**: If `OmitRaw` is true, request/response strings are cleared; otherwise, they are truncated to `maxRawLen` (4096 characters).
- **Batch Generation**: Results are collected in a slice and the actual PDF file is generated only during the `Close()` call.

**Sources:** [pkg/reporting/exporters/pdf/pdf.go:17-28](), [pkg/reporting/exporters/pdf/pdf.go:53-73](), [pkg/reporting/exporters/pdf/pdf.go:228-238]()

---

### File-Based Structured Exporters

Nuclei provides several file-based exporters that implement the `Exporter` interface to allow simultaneous writing to multiple file formats.

| Exporter | Implementation | Behavior |
|----------|----------------|----------|
| **JSON** | `jsonexporter` | Buffers all events in memory and writes a single JSON array on `Close()`. |
| **JSONL** | `jsonl` | Supports `BatchSize`. Writes newline-delimited JSON objects to the file periodically or on `Close()`. |
| **SARIF** | `sarif` | Exports results in Static Analysis Results Interchange Format. |
| **Markdown** | `markdown` | Generates human-readable Markdown reports. |

**Sources:** [pkg/reporting/exporters/jsonexporter/jsonexporter.go:12-23](), [pkg/reporting/exporters/jsonl/jsonl.go:19-28](), [pkg/reporting/reporting.go:124-151]()

---

## Configuration and Initialization

### Initialization Logic

The `reporting.New` function acts as a factory, instantiating the requested exporters and appending them to the `ReportingClient`. It injects dependencies like the `HttpClient` and `ExecutionId` into exporters that require network access (Elasticsearch, Splunk).

```mermaid
graph TB
    NewFunc["reporting.New(options, db, doNotDedupe)"]
    CreateClient["ReportingClient{}"]
    
    subgraph "Exporter Initialization"
        CheckMD["options.MarkdownExporter != nil?"]
        InitMD["markdown.New(options.MarkdownExporter)"]
        
        CheckES["options.ElasticsearchExporter != nil?"]
        SetESDeps["Set HttpClient & ExecutionId"]
        InitES["es.New(options.ElasticsearchExporter)"]
        
        CheckJSONL["options.JSONLExporter != nil?"]
        InitJSONL["jsonl.New(options.JSONLExporter)"]
    end
    
    AppendList["Append to exporters []Exporter"]
    
    NewFunc --> CreateClient
    CreateClient --> CheckMD
    CheckMD -->|Yes| InitMD --> AppendList
    CheckMD -->|No| CheckES
    CheckES -->|Yes| SetESDeps --> InitES --> AppendList
    CheckES -->|No| CheckJSONL
    CheckJSONL -->|Yes| InitJSONL --> AppendList
```

**Sources:** [pkg/reporting/reporting.go:76-183]()

---

## Data Transformation and Lifecycle

### Global Filtering and Deduplication

Before any exporter receives a `ResultEvent`, the `ReportingClient` performs several checks:
1. **AllowList/DenyList**: Filters events based on YAML configuration defined in `reporting.Options`.
2. **ValidatorCallback**: Executes a user-defined function for programmatic filtering.
3. **Deduplication**: If enabled, the `dedupe.Storage` checks if a similar finding has already been reported.

**Sources:** [pkg/reporting/options.go:23-29](), [pkg/reporting/reporting.go:284-338]()

### Cleanup and Shutdown

When the Nuclei scan completes, the `ReportingClient.Close()` method is called. This triggers the `Close()` method on every active exporter. This is critical for file-based exporters (like `JSONExporter` and `PDFExporter`) which perform the actual file writing during this phase.

**Sources:** [pkg/reporting/reporting.go:253-281](), [pkg/reporting/exporters/jsonexporter/jsonexporter.go:54-70](), [pkg/reporting/exporters/pdf/pdf.go:77-93]()

---

# Page: ProjectDiscovery Cloud Platform (PDCP)

# ProjectDiscovery Cloud Platform (PDCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [cmd/scan-charts/main.go](cmd/scan-charts/main.go)
- [internal/pdcp/utils.go](internal/pdcp/utils.go)
- [internal/pdcp/writer.go](internal/pdcp/writer.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/operators/common/dsl/dsl.go](pkg/operators/common/dsl/dsl.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/scan/charts/charts.go](pkg/scan/charts/charts.go)
- [pkg/scan/charts/echarts.go](pkg/scan/charts/echarts.go)
- [pkg/scan/events/scan_noop.go](pkg/scan/events/scan_noop.go)
- [pkg/scan/events/stats_build.go](pkg/scan/events/stats_build.go)
- [pkg/scan/events/utils.go](pkg/scan/events/utils.go)
- [pkg/types/types.go](pkg/types/types.go)
- [pkg/utils/json/doc.go](pkg/utils/json/doc.go)
- [pkg/utils/json/json.go](pkg/utils/json/json.go)
- [pkg/utils/json/json_fallback.go](pkg/utils/json/json_fallback.go)

</details>



## Purpose and Scope

This document describes Nuclei's integration with the ProjectDiscovery Cloud Platform (PDCP). This integration enables automatic streaming of scan results to a cloud-based dashboard for centralized management, visualization, and team collaboration. It covers the implementation of the `UploadWriter`, data flow from the scanner to the cloud API, and the authentication mechanisms used to secure these communications.

For information about output formats and local result storage, see [Output Formats and Writers](6.1). For issue tracker integrations (Jira, GitHub, etc.), see [Issue Tracker Integration](6.2).

## Overview

PDCP integration is implemented via a specialized `output.Writer` that wraps the standard JSON output and streams it to the ProjectDiscovery API. This allows users to view real-time scan progress and historical data through a web interface.

**Key Features:**
- **Asynchronous Streaming**: Results are buffered and uploaded in chunks to minimize performance impact on the scan [internal/pdcp/writer.go:98-100]().
- **Automatic Retries**: Uses `retryablehttp` to handle transient network failures during upload [internal/pdcp/writer.go:94-95]().
- **Team Support**: Supports `X-Team-Id` headers for multi-tenant or organizational scan management [internal/pdcp/writer.go:34-36]().
- **CLI Integration**: PDCP uploading can be triggered via the `-up` flag or by using the `UploadResultsToCloud` function for post-scan uploads [cmd/nuclei/main.go:171-175]().
- **Real-time Feedback**: Provides a direct URL to the cloud dashboard upon scan initiation [internal/pdcp/writer.go:154-155]().

**Sources:** [internal/pdcp/writer.go:1-60](), [cmd/nuclei/main.go:171-175]()

## Architecture

### Data Flow and Code Entities

The following diagram maps the natural language concept of "Cloud Streaming" to the specific code entities and functions responsible for the data lifecycle.

**Title: PDCP Streaming Data Flow**
```mermaid
graph TD
    subgraph "Nuclei Execution"
        Runner["internal/runner.Runner"]
        Main["cmd/nuclei.main"]
        ResultEvent["pkg/output.ResultEvent"]
    end

    subgraph "PDCP Integration Layer"
        UploadWriter["internal/pdcp.UploadWriter"]
        AutoCommit["autoCommit()"]
        UploadChunk["uploadChunk()"]
        GetRequest["getRequest()"]
    end

    subgraph "External Systems"
        CloudAPI["PDCP API<br/>/v1/scans/import"]
        Dashboard["Cloud Dashboard"]
    end

    Runner -->|"Write(event)"| UploadWriter
    Main -->|"UploadResultsToCloud()"| UploadWriter
    UploadWriter -->|"JSON Marshal"| AutoCommit
    AutoCommit -->|"Buffer & Ticker"| UploadChunk
    UploadChunk -->|"Retryable HTTP"| GetRequest
    GetRequest -->|"POST/PUT"| CloudAPI
    CloudAPI -.->|"View Results"| Dashboard

    subgraph "Logic Entities"
        WriterStruct["UploadWriter Struct<br/>internal/pdcp/writer.go:47-59"]
        FlushTimer["flushTimer (1m)<br/>internal/pdcp/writer.go:31"]
        MaxChunk["MaxChunkSize (4MB)<br/>internal/pdcp/writer.go:32"]
    end
```
**Sources:** [internal/pdcp/writer.go:28-59](), [internal/pdcp/writer.go:126-197](), [cmd/nuclei/main.go:171-175]()

### Implementation Details

The `UploadWriter` manages the lifecycle of a cloud-synced scan. It utilizes a `io.Pipe` to bridge the standard output writer (which generates JSON) with a background `autoCommit` routine.

1.  **Initialization**: `NewUploadWriter` initializes a `StandardWriter` configured for JSON output and starts the `autoCommit` goroutine [internal/pdcp/writer.go:62-101]().
2.  **Buffering**: Data is read from the pipe and stored in a `bytes.Buffer` [internal/pdcp/writer.go:158]().
3.  **Flushing Logic**: The buffer is flushed to the cloud API under three conditions:
    *   The buffer exceeds `MaxChunkSize` (4 MB) [internal/pdcp/writer.go:187-191]().
    *   The `flushTimer` (1 minute) triggers [internal/pdcp/writer.go:171-177]().
    *   The context is cancelled or the scan finishes [internal/pdcp/writer.go:163-170]().
4.  **API Interaction**: The `upload` method handles the actual HTTP request. If no `scanID` exists, it performs a `POST` to `/v1/scans/import` to create a new scan and retrieves the ID from the response [internal/pdcp/writer.go:211-238](). Subsequent chunks are appended via `PUT` to `/v1/scans/{id}/import` [internal/pdcp/writer.go:243-250]().

**Sources:** [internal/pdcp/writer.go:28-32](), [internal/pdcp/writer.go:62-101](), [internal/pdcp/writer.go:126-197](), [internal/pdcp/writer.go:211-250]()

## Authentication and Configuration

### PDCP Credentials

Authentication is handled via the `pdcpauth` package. The `Runner` and CLI entry point interact with PDCP credentials to authorize uploads and API requests.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `PDCPCredentials` | Struct holding API server and token | `github.com/projectdiscovery/utils/auth/pdcp` |
| `pdcpauth.PDCPCredentials` | Used by `UploadWriter` to sign requests | [internal/pdcp/writer.go:49]() |
| `PDCP_TEAM_ID` | Environment variable for organizational context | [internal/pdcp/writer.go:42]() |
| `EnableCloudUpload` | Global toggle for cloud integration | [internal/runner/runner.go:79]() |

**Sources:** [internal/pdcp/writer.go:41-43](), [internal/pdcp/writer.go:49](), [internal/runner/runner.go:78-80]()

### Scan Metadata

The `UploadWriter` allows associating metadata with the cloud scan:
*   **Scan ID**: Can be pre-set using `SetScanID`. It must match the `xid` regex format `^[a-z0-9]{20}$` [internal/pdcp/writer.go:33-39](), [internal/pdcp/writer.go:105-111]().
*   **Scan Name**: A human-readable label for the dashboard [internal/pdcp/writer.go:114-116]().
*   **Team ID**: Used to assign the scan to a specific team within PDCP. Defaults to `none` if not specified [internal/pdcp/writer.go:35](), [internal/pdcp/writer.go:118-124]().

**Sources:** [internal/pdcp/writer.go:33-36](), [internal/pdcp/writer.go:105-124]()

## Visualization and Analytics

### Cloud Dashboard URL

Upon successful upload of the first chunk, Nuclei generates a dashboard URL. This URL is constructed using the scan ID and optional team ID.

**Title: Dashboard URL Construction Logic**
```mermaid
graph LR
    subgraph "Input Parameters"
        ID["Scan ID (xid)"]
        TID["Team ID"]
    end

    subgraph "pdcp.getScanDashBoardURL"
        Base["pdcpauth.DashBoardURL"]
        Path["Path: /scans/{id}"]
        Query["Param: team_id={tid}"]
    end

    ID --> Path
    TID --> Query
    Base --> Path
    Path --> Query
    Query --> Result["Full Dashboard URL"]

    subgraph "Code Implementation"
        Utils["internal/pdcp/utils.go"]
        DefaultNone["NoneTeamID = 'none'"]
    end
```
**Sources:** [internal/pdcp/writer.go:154-155](), [internal/pdcp/writer.go:35]()

### Local Scan Statistics (Experimental)

While PDCP provides cloud-based analytics, Nuclei also contains a `ScanStatsWorker` (enabled via build tags) that can track performance metrics locally in JSONL format. This includes tracking total requests over time and identifying slow templates [pkg/scan/events/stats_build.go:19-28]().

These local events can be visualized using the `ScanEventsCharts` system, which generates interactive HTML charts (via `go-echarts`) showing:
*   **Total Requests vs. Time**: A line chart showing request volume per protocol over the scan duration [pkg/scan/charts/echarts.go:66-123]().
*   **Top Slow Templates**: A Kline chart identifying templates with the highest execution time [pkg/scan/charts/echarts.go:131-206]().
*   **Concurrency vs. Time**: Visualizes the engine's thread utilization during the scan [pkg/scan/charts/echarts.go:50]().

**Sources:** [pkg/scan/events/stats_build.go:1-52](), [pkg/scan/charts/echarts.go:40-57](), [pkg/scan/charts/echarts.go:66-123](), [pkg/scan/charts/echarts.go:131-206]()

---

# Page: JavaScript Runtime and Extensions

# JavaScript Runtime and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/advanced/advanced.go](examples/advanced/advanced.go)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/compiler_test.go](pkg/js/compiler/compiler_test.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/js/compiler/non-pool.go](pkg/js/compiler/non-pool.go)
- [pkg/js/compiler/pool.go](pkg/js/compiler/pool.go)
- [pkg/js/compiler/pool_test.go](pkg/js/compiler/pool_test.go)
- [pkg/js/compiler/session.go](pkg/js/compiler/session.go)
- [pkg/js/devtools/scrapefuncs/README.md](pkg/js/devtools/scrapefuncs/README.md)
- [pkg/js/generated/go/libbytes/bytes.go](pkg/js/generated/go/libbytes/bytes.go)
- [pkg/js/generated/go/libfs/fs.go](pkg/js/generated/go/libfs/fs.go)
- [pkg/js/global/helpers.go](pkg/js/global/helpers.go)
- [pkg/js/global/scripts.go](pkg/js/global/scripts.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/code/helpers.go](pkg/protocols/code/helpers.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/tmplexec/flow/vm.go](pkg/tmplexec/flow/vm.go)

</details>



## Purpose and Scope

This document describes Nuclei's JavaScript integration capabilities, including the JavaScript protocol for template execution, the Goja runtime environment, and the built-in protocol library system (LDAP, SSH, SMB, Kerberos, MySQL, etc.). This page covers the JavaScript protocol (`pkg/protocols/javascript`), the Code protocol (`pkg/protocols/code`), and the underlying `compiler` package that manages the execution lifecycle.

For information about protocol handlers in general, see [Protocol Handlers](#4). For details on template structure and syntax, see [Template Structure and Syntax](#3.1).

---

## Architecture Overview

Nuclei's JavaScript runtime provides two distinct protocol execution mechanisms: the **JavaScript Protocol** for pure ECMAScript 5.1 execution via Goja, and the **Code Protocol** for multi-language script execution via Gozero (which may include JavaScript as one of its engines). Both leverage a shared runtime pooling infrastructure and protocol library ecosystem.

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "Protocol Implementations"
        JSRequest["javascript.Request"]
        CodeRequest["code.Request"]
    end
    
    subgraph "Compilation Layer"
        Compiler["compiler.Compiler"]
        SourceAutoMode["SourceAutoMode()"]
        SourceIIFEMode["SourceIIFEMode()"]
        GojaProgram["*goja.Program"]
    end
    
    subgraph "Runtime Pooling"
        SyncPool["sync.Pool (gojapool)"]
        SizedPool["pooljsc (AdaptiveWaitGroup)"]
        PoolingConcurrency["PoolingJsVmConcurrency"]
    end
    
    subgraph "Execution Delegation"
        ExecuteProgram["ExecuteProgram()"]
        PooledExec["executeWithPoolingProgram()"]
        NonPooledExec["executeWithoutPooling()"]
    end
    
    subgraph "Goja Runtime"
        Runtime["*goja.Runtime"]
        RequireRegistry["require.RegisterNativeModule"]
        NativeModules["Native Modules (lib*)"]
    end
    
    subgraph "Protocol Libraries"
        LibLDAP["libldap"]
        LibMySQL["libmysql"]
        LibPostgres["libpostgres"]
        More["20+ more libraries"]
    end
    
    JSRequest --> Compiler
    CodeRequest --> Compiler
    
    Compiler --> SourceAutoMode
    Compiler --> SourceIIFEMode
    SourceAutoMode --> GojaProgram
    SourceIIFEMode --> GojaProgram
    
    GojaProgram --> ExecuteProgram
    ExecuteProgram --> PooledExec
    ExecuteProgram --> NonPooledExec
    
    PooledExec --> SizedPool
    NonPooledExec --> SyncPool
    
    SizedPool --> SyncPool
    SyncPool --> Runtime
    
    PooledExec --> Runtime
    NonPooledExec --> Runtime
    
    Runtime --> RequireRegistry
    RequireRegistry --> NativeModules
    
    NativeModules --> LibLDAP
    NativeModules --> LibMySQL
    NativeModules --> LibPostgres
    NativeModules --> More
    
    PoolingConcurrency -.configures.-> SizedPool
```

**Sources:** [pkg/js/compiler/pool.go:18-111](), [pkg/js/compiler/compiler.go:21-30](), [pkg/js/compiler/compiler.go:163-174]()

---

## Runtime Pooling Architecture

Nuclei uses a two-tier pooling strategy to manage JavaScript runtimes: an unbounded `sync.Pool` (`gojapool`) for recycling `goja.Runtime` objects and an `AdaptiveWaitGroup` (`pooljsc`) for strict concurrency control.

### Dual-Pool Design

The system distinguishes between scripts that use the `Export` or `ExportAs` tokens and those that do not. Scripts with these tokens are eligible for the pooled execution path, which uses a sized workpool to prevent resource exhaustion.

```mermaid
graph TB
    subgraph "Execution Logic"
        ExecuteProgram["ExecuteProgram()"]
        TokenCheck{{"Has Export/ExportAs?"}}
    end

    subgraph "Pooled Path"
        SizedPoolAdd["pooljsc.AddWithContext()"]
        SyncPoolGet1["gojapool.Get()"]
        ExecutePooled["executeWithPoolingProgram()"]
        SizedPoolDone["pooljsc.Done()"]
    end
    
    subgraph "Non-Pooled Path"
        SyncPoolGet2["gojapool.Get()"]
        ExecuteNonPooled["executeWithoutPooling()"]
    end
    
    subgraph "Resources"
        GojaPool["gojapool (sync.Pool)"]
        AdaptiveWG["pooljsc (AdaptiveWaitGroup)"]
    end
    
    ExecuteProgram --> TokenCheck
    
    TokenCheck -->|"Yes"| SizedPoolAdd
    SizedPoolAdd --> AdaptiveWG
    AdaptiveWG --> SyncPoolGet1
    
    TokenCheck -->|"No"| SyncPoolGet2
    
    SyncPoolGet1 --> GojaPool
    SyncPoolGet2 --> GojaPool
    
    GojaPool --> ExecutePooled
    GojaPool --> ExecuteNonPooled
    
    ExecutePooled --> SizedPoolDone
```

**Sources:** [pkg/js/compiler/pool.go:90-94](), [pkg/js/compiler/pool.go:96-111](), [pkg/js/compiler/pool.go:114-165](), [pkg/js/compiler/non-pool.go:18-37]()

### Concurrency Management

| Component | File Reference | Purpose |
|----------|----------------|---------|
| `gojapool` | [pkg/js/compiler/pool.go:90]() | `sync.Pool` that stores and reuses `*goja.Runtime` instances. |
| `pooljsc` | [pkg/js/compiler/pool.go:76]() | `AdaptiveWaitGroup` used to limit the number of concurrent JS VMs. |
| `ephemeraljsc` | [pkg/js/compiler/non-pool.go:12]() | Separate concurrency limiter for non-pooled (legacy) JS execution. |

**Sources:** [pkg/js/compiler/pool.go:76-94](), [pkg/js/compiler/non-pool.go:11-16]()

---

## JavaScript Protocol

The JavaScript Protocol enables execution of ECMAScript code directly within templates. It supports initialization, pre-conditions, and main execution phases.

### Request Structure

The `javascript.Request` struct defines the template fields:

| Field | YAML Key | Description |
|-------|----------|-------------|
| `Init` | `init` | JS code executed after compilation but before target execution [pkg/protocols/javascript/js.go:58](). |
| `PreCondition` | `pre-condition` | Condition evaluated before sending the request [pkg/protocols/javascript/js.go:62](). |
| `Code` | `code` | The main JavaScript logic to execute [pkg/protocols/javascript/js.go:69](). |
| `Args` | `args` | Map of arguments passed into the JS environment [pkg/protocols/javascript/js.go:66](). |

**Sources:** [pkg/protocols/javascript/js.go:45-101]()

### Execution Lifecycle

1. **Compile**: The `Compile` method prepares payloads and compiles the JS code into `goja.Program` [pkg/protocols/javascript/js.go:104-182]().
2. **Init**: If `Init` code exists, it is executed once to prepare payloads or setup [pkg/protocols/javascript/js.go:147-165]().
3. **Execute**: The `ExecuteWithResults` method runs the compiled script against a target, using the pooling system [pkg/protocols/javascript/js.go:275-300]().

---

## Code Protocol (Multi-Engine)

The Code protocol (`pkg/protocols/code`) allows running external scripts (Python, Bash, etc.) using the `gozero` sandbox engine, while still supporting JavaScript pre-conditions.

### Component Relationship

```mermaid
graph LR
    subgraph "code.Request"
        Source["Source (Snippet/File)"]
        Engine["Engine (python3, sh, etc)"]
        PreCond["PreCondition (JS)"]
    end
    
    subgraph "Execution"
        Gozero["gozero.Gozero"]
        JSCompiler["compiler.SourceAutoMode"]
    end
    
    Source --> Gozero
    Engine --> Gozero
    PreCond --> JSCompiler
```

**Sources:** [pkg/protocols/code/code.go:55-83](), [pkg/protocols/code/code.go:86-126](), [pkg/protocols/code/code.go:159-165]()

---

## Protocol Library System

Nuclei provides a robust set of "native" libraries that bridge the Goja runtime to Go's network and system capabilities. These are registered as native modules and can be accessed via `require()`.

### Library Registration

Libraries are imported as blank imports in the compiler pool to trigger their `init()` functions, which register them with the Goja `require` system.

| Category | Example Libraries | Source Reference |
|----------|-------------------|------------------|
| **Databases** | `libmysql`, `libpostgres`, `libmssql`, `libredis`, `liboracle` | [pkg/js/compiler/pool.go:29-36]() |
| **Network/Auth** | `libssh`, `libldap`, `libkerberos`, `libsmb`, `libikev2` | [pkg/js/compiler/pool.go:24-42]() |
| **System** | `libfs`, `libbytes`, `libstructs` | [pkg/js/compiler/pool.go:18-43]() |

**Sources:** [pkg/js/compiler/pool.go:18-47]()

### Global Helpers

Beyond libraries, Nuclei injects global functions into every JS runtime:
- `log(msg)`: Prints debugging information to stdout [pkg/js/global/scripts.go:74-92]().
- `Rand(n)`: Generates random bytes [pkg/js/global/scripts.go:47-58]().
- `isPortOpen(host, port)`: Checks TCP port status using the Nuclei dialer [pkg/js/global/scripts.go:114-143]().
- `ExportAs(key, value)`: Maps a value to the template results [pkg/js/compiler/pool.go:170-185]().

**Sources:** [pkg/js/global/scripts.go:45-143](), [pkg/js/compiler/pool.go:168-185]()

---

## Child Pages

For more detailed information, see:
- [JavaScript Protocol Libraries](#7.1) — Detailed API reference for the 20+ protocol libraries, including networking and filesystem APIs.
- [Writing JavaScript Templates](#7.2) — A practical guide for template authors on how to use protocol functions, handle results, and use the `Export` system.

---

# Page: JavaScript Protocol Libraries

# JavaScript Protocol Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/healthcheck.go](internal/runner/healthcheck.go)
- [internal/tests/integration/javascript_grpc_test.go](internal/tests/integration/javascript_grpc_test.go)
- [internal/tests/integration/javascript_http_test.go](internal/tests/integration/javascript_http_test.go)
- [internal/tests/integration/javascript_mssql_test.go](internal/tests/integration/javascript_mssql_test.go)
- [internal/tests/integration/javascript_test.go](internal/tests/integration/javascript_test.go)
- [internal/tests/integration/testdata/protocols/javascript/grpc-denied.yaml](internal/tests/integration/testdata/protocols/javascript/grpc-denied.yaml)
- [internal/tests/integration/testdata/protocols/javascript/grpc-health.yaml](internal/tests/integration/testdata/protocols/javascript/grpc-health.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml](internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-denied.yaml](internal/tests/integration/testdata/protocols/javascript/http-denied.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-get.yaml](internal/tests/integration/testdata/protocols/javascript/http-get.yaml)
- [internal/tests/integration/testdata/protocols/javascript/mssql-fingerprint.yaml](internal/tests/integration/testdata/protocols/javascript/mssql-fingerprint.yaml)
- [internal/tests/integration/testdata/protocols/javascript/mysql-fingerprint.yaml](internal/tests/integration/testdata/protocols/javascript/mysql-fingerprint.yaml)
- [pkg/fuzz/analyzers/time/time_delay.go](pkg/fuzz/analyzers/time/time_delay.go)
- [pkg/js/compiler/grpc_integration_test.go](pkg/js/compiler/grpc_integration_test.go)
- [pkg/js/devtools/bindgen/cmd/bindgen/main.go](pkg/js/devtools/bindgen/cmd/bindgen/main.go)
- [pkg/js/devtools/bindgen/generator.go](pkg/js/devtools/bindgen/generator.go)
- [pkg/js/devtools/bindgen/templates/go_class.tmpl](pkg/js/devtools/bindgen/templates/go_class.tmpl)
- [pkg/js/devtools/scrapefuncs/main.go](pkg/js/devtools/scrapefuncs/main.go)
- [pkg/js/devtools/tsgen/cmd/tsgen/main.go](pkg/js/devtools/tsgen/cmd/tsgen/main.go)
- [pkg/js/generated/go/libgrpc/grpc.go](pkg/js/generated/go/libgrpc/grpc.go)
- [pkg/js/generated/go/libhttp/http.go](pkg/js/generated/go/libhttp/http.go)
- [pkg/js/generated/go/libkerberos/kerberos.go](pkg/js/generated/go/libkerberos/kerberos.go)
- [pkg/js/generated/go/libldap/ldap.go](pkg/js/generated/go/libldap/ldap.go)
- [pkg/js/generated/go/libmssql/mssql.go](pkg/js/generated/go/libmssql/mssql.go)
- [pkg/js/generated/go/libmysql/mysql.go](pkg/js/generated/go/libmysql/mysql.go)
- [pkg/js/generated/go/liboracle/oracle.go](pkg/js/generated/go/liboracle/oracle.go)
- [pkg/js/generated/go/libpop3/pop3.go](pkg/js/generated/go/libpop3/pop3.go)
- [pkg/js/generated/go/librdp/rdp.go](pkg/js/generated/go/librdp/rdp.go)
- [pkg/js/generated/go/librsync/rsync.go](pkg/js/generated/go/librsync/rsync.go)
- [pkg/js/generated/go/libsmtp/smtp.go](pkg/js/generated/go/libsmtp/smtp.go)
- [pkg/js/generated/go/libtelnet/telnet.go](pkg/js/generated/go/libtelnet/telnet.go)
- [pkg/js/generated/go/libvnc/vnc.go](pkg/js/generated/go/libvnc/vnc.go)
- [pkg/js/generated/ts/grpc.ts](pkg/js/generated/ts/grpc.ts)
- [pkg/js/generated/ts/http.ts](pkg/js/generated/ts/http.ts)
- [pkg/js/generated/ts/index.ts](pkg/js/generated/ts/index.ts)
- [pkg/js/generated/ts/kerberos.ts](pkg/js/generated/ts/kerberos.ts)
- [pkg/js/generated/ts/ldap.ts](pkg/js/generated/ts/ldap.ts)
- [pkg/js/generated/ts/mssql.ts](pkg/js/generated/ts/mssql.ts)
- [pkg/js/generated/ts/mysql.ts](pkg/js/generated/ts/mysql.ts)
- [pkg/js/generated/ts/oracle.ts](pkg/js/generated/ts/oracle.ts)
- [pkg/js/generated/ts/rdp.ts](pkg/js/generated/ts/rdp.ts)
- [pkg/js/generated/ts/rsync.ts](pkg/js/generated/ts/rsync.ts)
- [pkg/js/generated/ts/smb.ts](pkg/js/generated/ts/smb.ts)
- [pkg/js/generated/ts/ssh.ts](pkg/js/generated/ts/ssh.ts)
- [pkg/js/generated/ts/telnet.ts](pkg/js/generated/ts/telnet.ts)
- [pkg/js/generated/ts/vnc.ts](pkg/js/generated/ts/vnc.ts)
- [pkg/js/libs/http/http.go](pkg/js/libs/http/http.go)
- [pkg/js/libs/http/http_test.go](pkg/js/libs/http/http_test.go)
- [pkg/js/libs/kerberos/kerberosx.go](pkg/js/libs/kerberos/kerberosx.go)
- [pkg/js/libs/kerberos/sendtokdc.go](pkg/js/libs/kerberos/sendtokdc.go)
- [pkg/js/libs/ldap/adenum.go](pkg/js/libs/ldap/adenum.go)
- [pkg/js/libs/ldap/ldap.go](pkg/js/libs/ldap/ldap.go)
- [pkg/js/libs/ldap/ldap_test.go](pkg/js/libs/ldap/ldap_test.go)
- [pkg/js/libs/ldap/utils.go](pkg/js/libs/ldap/utils.go)
- [pkg/js/libs/mssql/fingerprint.go](pkg/js/libs/mssql/fingerprint.go)
- [pkg/js/libs/mssql/fingerprint_test.go](pkg/js/libs/mssql/fingerprint_test.go)
- [pkg/js/libs/mssql/memo.fingerprint.go](pkg/js/libs/mssql/memo.fingerprint.go)
- [pkg/js/libs/mssql/memo.mssql.go](pkg/js/libs/mssql/memo.mssql.go)
- [pkg/js/libs/mssql/mssql.go](pkg/js/libs/mssql/mssql.go)
- [pkg/js/libs/mssql/mssql_test.go](pkg/js/libs/mssql/mssql_test.go)
- [pkg/js/libs/mysql/fingerprint.go](pkg/js/libs/mysql/fingerprint.go)
- [pkg/js/libs/mysql/fingerprint_test.go](pkg/js/libs/mysql/fingerprint_test.go)
- [pkg/js/libs/mysql/mysql.go](pkg/js/libs/mysql/mysql.go)
- [pkg/js/libs/mysql/mysql_fingerprint_client_test.go](pkg/js/libs/mysql/mysql_fingerprint_client_test.go)
- [pkg/js/libs/mysql/mysql_private.go](pkg/js/libs/mysql/mysql_private.go)
- [pkg/js/libs/mysql/mysql_private_test.go](pkg/js/libs/mysql/mysql_private_test.go)
- [pkg/js/libs/oracle/memo.oracle.go](pkg/js/libs/oracle/memo.oracle.go)
- [pkg/js/libs/oracle/oracle.go](pkg/js/libs/oracle/oracle.go)
- [pkg/js/libs/oracle/oracle_test.go](pkg/js/libs/oracle/oracle_test.go)
- [pkg/js/libs/oracle/oracledialer.go](pkg/js/libs/oracle/oracledialer.go)
- [pkg/js/libs/pop3/memo.pop3.go](pkg/js/libs/pop3/memo.pop3.go)
- [pkg/js/libs/pop3/pop3.go](pkg/js/libs/pop3/pop3.go)
- [pkg/js/libs/postgres/memo.postgres.go](pkg/js/libs/postgres/memo.postgres.go)
- [pkg/js/libs/postgres/postgres.go](pkg/js/libs/postgres/postgres.go)
- [pkg/js/libs/postgres/postgres_test.go](pkg/js/libs/postgres/postgres_test.go)
- [pkg/js/libs/rdp/memo.rdp.go](pkg/js/libs/rdp/memo.rdp.go)
- [pkg/js/libs/rdp/rdp.go](pkg/js/libs/rdp/rdp.go)
- [pkg/js/libs/redis/memo.redis.go](pkg/js/libs/redis/memo.redis.go)
- [pkg/js/libs/rsync/memo.rsync.go](pkg/js/libs/rsync/memo.rsync.go)
- [pkg/js/libs/rsync/rsync.go](pkg/js/libs/rsync/rsync.go)
- [pkg/js/libs/smb/memo.smb.go](pkg/js/libs/smb/memo.smb.go)
- [pkg/js/libs/smb/memo.smb_private.go](pkg/js/libs/smb/memo.smb_private.go)
- [pkg/js/libs/smb/memo.smb_share.go](pkg/js/libs/smb/memo.smb_share.go)
- [pkg/js/libs/smb/memo.smbghost.go](pkg/js/libs/smb/memo.smbghost.go)
- [pkg/js/libs/smb/smb.go](pkg/js/libs/smb/smb.go)
- [pkg/js/libs/smb/smb_private.go](pkg/js/libs/smb/smb_private.go)
- [pkg/js/libs/smb/smb_test.go](pkg/js/libs/smb/smb_test.go)
- [pkg/js/libs/smb/smbghost.go](pkg/js/libs/smb/smbghost.go)
- [pkg/js/libs/smtp/msg.go](pkg/js/libs/smtp/msg.go)
- [pkg/js/libs/smtp/smtp.go](pkg/js/libs/smtp/smtp.go)
- [pkg/js/libs/ssh/ssh.go](pkg/js/libs/ssh/ssh.go)
- [pkg/js/libs/telnet/memo.telnet.go](pkg/js/libs/telnet/memo.telnet.go)
- [pkg/js/libs/telnet/telnet.go](pkg/js/libs/telnet/telnet.go)
- [pkg/js/libs/vnc/vnc.go](pkg/js/libs/vnc/vnc.go)
- [pkg/js/utils/nucleijs.go](pkg/js/utils/nucleijs.go)
- [pkg/protocols/javascript/testcases/oracle-auth-test.yaml](pkg/protocols/javascript/testcases/oracle-auth-test.yaml)
- [pkg/utils/telnetmini/doc.go](pkg/utils/telnetmini/doc.go)
- [pkg/utils/telnetmini/ntlm.go](pkg/utils/telnetmini/ntlm.go)
- [pkg/utils/telnetmini/ntlm_test.go](pkg/utils/telnetmini/ntlm_test.go)
- [pkg/utils/telnetmini/smb.go](pkg/utils/telnetmini/smb.go)
- [pkg/utils/telnetmini/telnet.go](pkg/utils/telnetmini/telnet.go)
- [pkg/utils/utils.go](pkg/utils/utils.go)

</details>



This page documents the JavaScript protocol libraries available in Nuclei's JavaScript runtime. These libraries provide programmatic access to 20+ network protocols and utilities, enabling template authors to write complex multi-protocol vulnerability detection logic in JavaScript.

---

## Purpose and Architecture

JavaScript protocol libraries (referred to as "node_modules" internally) are Go-based packages that expose network protocol implementations to the JavaScript runtime. Each library provides a focused API for interacting with a specific protocol (SSH, MySQL, LDAP, etc.) or utility functionality (byte operations, filesystem access, network utilities).

These libraries are automatically registered with the `goja` JavaScript runtime and are available for import in JavaScript code without requiring external dependencies. All libraries enforce network policies to prevent unauthorized access to restricted networks.

### Library Registration Architecture

The following diagram illustrates how Go-based protocol libraries are bridged into the JavaScript `goja` runtime.

**Natural Language to Code Entity Space: Registration Flow**
```mermaid
graph TB
    subgraph "Go Code Space (Initialization)"
        Init["pkg/js/compiler/pool.go"]
        Imports["Blank Imports<br/>(e.g., _ libldap)"]
        Registry["require.Registry"]
    end
    
    subgraph "Goja Bridge Space"
        NewModule["gojs.NewGojaModule('nuclei/ldap')"]
        Register["module.Register()"]
        Enable["module.Enable(runtime)"]
    end
    
    subgraph "JavaScript Space (Execution)"
        Require["const ldap = require('nuclei/ldap')"]
        JSClient["new ldap.Client(...)"]
    end
    
    Init -->|imports| Imports
    Imports -->|init()| NewModule
    NewModule -->|binds Go funcs| Register
    Register -->|adds to| Registry
    Registry -->|provides to| Enable
    Enable -->|exposes to| Require
    Require -->|instantiates| JSClient
```
Sources: [pkg/js/generated/go/libldap/ldap.go:10-63]()

Libraries are registered through blank imports. Each library's `init()` function registers itself as a native module in the `goja` bridge, making it available for import in JavaScript code via the `require()` function.

Sources: [pkg/js/generated/go/libldap/ldap.go:14-64](), [pkg/js/generated/go/libmysql/mysql.go:14-30]()

---

## Available Protocol Libraries

The following table lists the primary protocol libraries available in Nuclei:

| Library Name | Import Name | Purpose | Key Classes/Functions |
|--------------|-------------|---------|-----------------------|
| **libldap** | `nuclei/ldap` | LDAP protocol | `Client`, `Search`, `Authenticate`, `GetADUsers` |
| **libssh** | `nuclei/ssh` | SSH protocol | `SSHClient`, `Connect`, `Run`, `ConnectSSHInfoMode` |
| **libmysql** | `nuclei/mysql` | MySQL protocol | `MySQLClient`, `Connect`, `ExecuteQuery`, `FingerprintMySQL` |
| **libpostgres** | `nuclei/postgres` | PostgreSQL | `PGClient`, `Connect`, `ExecuteQuery`, `IsPostgres` |
| **libvnc** | `nuclei/vnc` | VNC protocol | `VNCClient`, `Connect`, `IsVNC` |
| **libmssql** | `nuclei/mssql` | MS SQL protocol | `MSSQLClient`, `Connect`, `ExecuteQuery`, `IsMssql` |
| **libsmtp** | `nuclei/smtp` | SMTP protocol | `SMTPClient`, `IsSMTP`, `SendMail` |

Sources: [pkg/js/generated/go/libldap/ldap.go:15-62](), [pkg/js/generated/go/libmysql/mysql.go:15-28](), [pkg/js/generated/go/libmssql/mssql.go:15-28]()

---

## Detailed Library Implementations

### LDAP Library (`nuclei/ldap`)
The LDAP library provides comprehensive support for interacting with LDAP servers, with specialized helpers for Active Directory (AD) enumeration.

**Key Components:**
- `Client`: The main entry point for LDAP operations. It supports `ldap://`, `ldaps://`, `ldapi://` (Unix sockets), and `cldap://` (UDP) [pkg/js/libs/ldap/ldap.go:65-69]().
- `Authenticate`: Supports NTLM Bind and standard Bind operations [pkg/js/libs/ldap/ldap.go:167-190]().
- `AD Enumeration`: Includes pre-defined filters for finding disabled accounts, admins, computers, etc. [pkg/js/libs/ldap/adenum.go:20-47]().
- `JoinFilters`: Helper to combine multiple LDAP filters into an AND group [pkg/js/libs/ldap/adenum.go:57-65]().
- `DecodeADTimestamp`: Utility to convert Windows Filetime timestamps to human-readable strings [pkg/js/libs/ldap/utils.go:183-189]().

Sources: [pkg/js/libs/ldap/ldap.go:33-43](), [pkg/js/libs/ldap/adenum.go:86-119](), [pkg/js/libs/ldap/utils.go:20-27]()

### SSH Library (`nuclei/ssh`)
The SSH library allows for connection testing, authentication, and command execution.

**Key Components:**
- `Connect`: Establishes a connection using username/password [pkg/js/libs/ssh/ssh.go:58-73]().
- `ConnectWithKey`: Connects using a private key [pkg/js/libs/ssh/ssh.go:86-102]().
- `Run`: Executes a command on the remote server [pkg/js/libs/ssh/ssh.go:139-157]().
- `ConnectSSHInfoMode`: Retrieves the SSH handshake log without authenticating, useful for banner grabbing and fingerprinting [pkg/js/libs/ssh/ssh.go:117-124]().

Sources: [pkg/js/libs/ssh/ssh.go:25-29](), [pkg/js/libs/ssh/ssh.go:205-230]()

### Database Libraries (MySQL, Postgres, MSSQL)
Database libraries provide service detection and query execution capabilities.

**Key Components:**
- `IsMySQL` / `IsPostgres` / `IsMssql`: Fingerprints the service using specialized probes or protocol-specific detection [pkg/js/libs/mysql/mysql.go:34-38](), [pkg/js/libs/postgres/postgres.go:38-42](), [pkg/js/libs/mssql/mssql.go:107-110]().
- `ExecuteQuery`: Runs a SQL query and returns a structured `SQLResult` [pkg/js/libs/mysql/mysql.go:202-220](), [pkg/js/libs/postgres/postgres.go:106-118](), [pkg/js/libs/mssql/mssql.go:140-185]().
- `ConnectWithDSN`: Allows connecting using a raw Data Source Name string. MySQL implementation includes a sandbox to prevent unauthorized local file access via `LOAD DATA LOCAL INFILE` unless explicitly allowed [pkg/js/libs/mysql/mysql_private.go:83-92](), [pkg/js/libs/mysql/mysql.go:186-189]().

Sources: [pkg/js/libs/mysql/mysql.go:23-23](), [pkg/js/libs/postgres/postgres.go:27-27](), [pkg/js/libs/mssql/mssql.go:25-25]()

### VNC Library (`nuclei/vnc`)
The VNC library supports server identification and password brute-forcing.

**Key Components:**
- `IsVNC`: Checks if a host is running a VNC server and returns the version banner [pkg/js/libs/vnc/vnc.go:121-124]().
- `Connect`: Attempts to authenticate with a VNC server using a provided password [pkg/js/libs/vnc/vnc.go:51-54]().
- `isAuthError`: Helper that parses VNC error strings to distinguish between connection failures and authentication failures [pkg/js/libs/vnc/vnc.go:102-110]().

Sources: [pkg/js/libs/vnc/vnc.go:38-38](), [pkg/js/libs/vnc/vnc.go:127-154]()

---

## Network Policy Enforcement

All protocol libraries must strictly adhere to Nuclei's network policy to prevent SSRF and unauthorized internal scanning.

**Natural Language to Code Entity Space: Network Enforcement Data Flow**
```mermaid
graph LR
    subgraph "JavaScript Runtime"
        JS["JS Script"]
    end
    
    subgraph "Library Implementation"
        Lib["libpostgres.go"]
        Check["protocolstate.IsHostAllowed(executionId, host)"]
    end
    
    subgraph "Core Networking"
        FD["Fastdialer.Dial()"]
        Policy["Network Policy (Deny List)"]
    end
    
    JS -->|Connect(host)| Lib
    Lib -->|Validate| Check
    Check -->|Lookup| Policy
    Check -->|Allowed| FD
    FD -->|Connection| Target["Remote Target"]
```

Implementation details:
- **Validation**: Before any connection is made, libraries call `protocolstate.IsHostAllowed(executionId, host)` [pkg/js/libs/postgres/postgres.go:122-125](), [pkg/js/libs/mysql/mysql.go:62-65](), [pkg/js/libs/vnc/vnc.go:61-64]().
- **Dialing**: Connections are established using `dialers.Fastdialer.Dial`, which is retrieved via the `executionId` from the context [pkg/js/libs/ldap/ldap.go:92-96](), [pkg/js/libs/mysql/mysql.go:134-139]().
- **Denial**: If a host is restricted (e.g., localhost or private IP), the library throws or returns an error defined in `protocolstate.ErrHostDenied` [pkg/js/libs/postgres/postgres.go:124-124](), [pkg/js/libs/mssql/mssql.go:65-65]().

Sources: [pkg/js/libs/postgres/postgres.go:187-195](), [pkg/js/libs/mysql/mysql.go:128-132](), [pkg/js/libs/ssh/ssh.go:194-197]()

---

## Memoization System

To optimize performance and avoid redundant network calls, many library functions use a memoization system.

- **Memoizer**: Functions like `isPostgres`, `isMySQL`, and `isMssql` are wrapped in memoized versions to cache results of expensive operations (like service fingerprinting or database connection attempts) [pkg/js/libs/postgres/postgres.go:41-41](), [pkg/js/libs/mysql/mysql.go:37-37](), [pkg/js/libs/mssql/mssql.go:109-109]().
- **Fingerprint Reuse**: For example, `IsMySQL` and `FingerprintMySQL` share the same memoized probe to ensure only one dial is performed for both checks [pkg/js/libs/mysql/mysql.go:41-48]().

Sources: [pkg/js/libs/postgres/postgres.go:38-42](), [pkg/js/libs/mysql/mysql.go:34-38](), [pkg/js/libs/mssql/mssql.go:113-117]()

---

## Integration Testing

Protocol libraries are verified using an integration test suite that utilizes Docker containers to provide real services (Redis, SSH, MySQL, Postgres, etc.) for testing.

- **Test Registry**: The `jsTestcases` slice defines YAML templates and their corresponding Go test structures [internal/tests/integration/javascript_test.go:32-57]().
- **Docker Specs**: Tests use `newJavascriptDockerSpec` to define container images, environment variables, and readiness checks [internal/tests/integration/javascript_test.go:80-100]().
- **Readiness Checks**: Custom logic like `postgresReadyCheck` ensures the database is fully initialized before the JS template executes [internal/tests/integration/javascript_test.go:169-169]().

Sources: [internal/tests/integration/javascript_test.go:32-57](), [internal/tests/integration/javascript_test.go:112-170]()

---

# Page: Writing JavaScript Templates

# Writing JavaScript Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/advanced/advanced.go](examples/advanced/advanced.go)
- [internal/tests/integration/goexec_samba_local_test.go](internal/tests/integration/goexec_samba_local_test.go)
- [internal/tests/integration/javascript_http_test.go](internal/tests/integration/javascript_http_test.go)
- [internal/tests/integration/javascript_test.go](internal/tests/integration/javascript_test.go)
- [internal/tests/integration/testdata/protocols/javascript/goexec-modules.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-modules.yaml)
- [internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml)
- [internal/tests/integration/testdata/protocols/javascript/goexec-samba-ntlm.yaml](internal/tests/integration/testdata/protocols/javascript/goexec-samba-ntlm.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml](internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-denied.yaml](internal/tests/integration/testdata/protocols/javascript/http-denied.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-get.yaml](internal/tests/integration/testdata/protocols/javascript/http-get.yaml)
- [internal/tests/integration/testdata/protocols/javascript/wmi-command.yaml](internal/tests/integration/testdata/protocols/javascript/wmi-command.yaml)
- [pkg/js/CONTRIBUTE.md](pkg/js/CONTRIBUTE.md)
- [pkg/js/devtools/bindgen/cmd/bindgen/main.go](pkg/js/devtools/bindgen/cmd/bindgen/main.go)
- [pkg/js/devtools/bindgen/generator.go](pkg/js/devtools/bindgen/generator.go)
- [pkg/js/devtools/bindgen/templates/go_class.tmpl](pkg/js/devtools/bindgen/templates/go_class.tmpl)
- [pkg/js/devtools/scrapefuncs/README.md](pkg/js/devtools/scrapefuncs/README.md)
- [pkg/js/generated/go/libhttp/http.go](pkg/js/generated/go/libhttp/http.go)
- [pkg/js/generated/go/libkerberos/kerberos.go](pkg/js/generated/go/libkerberos/kerberos.go)
- [pkg/js/generated/ts/http.ts](pkg/js/generated/ts/http.ts)
- [pkg/js/generated/ts/index.ts](pkg/js/generated/ts/index.ts)
- [pkg/js/global/helpers.go](pkg/js/global/helpers.go)
- [pkg/js/global/scripts.go](pkg/js/global/scripts.go)
- [pkg/js/libs/goexec/auth.go](pkg/js/libs/goexec/auth.go)
- [pkg/js/libs/goexec/auth_test.go](pkg/js/libs/goexec/auth_test.go)
- [pkg/js/libs/goexec/options.go](pkg/js/libs/goexec/options.go)
- [pkg/js/libs/goexec/options_test.go](pkg/js/libs/goexec/options_test.go)
- [pkg/js/libs/http/http.go](pkg/js/libs/http/http.go)
- [pkg/js/libs/http/http_test.go](pkg/js/libs/http/http_test.go)
- [pkg/js/libs/kerberos/kerberosx.go](pkg/js/libs/kerberos/kerberosx.go)
- [pkg/js/libs/kerberos/sendtokdc.go](pkg/js/libs/kerberos/sendtokdc.go)
- [pkg/js/libs/ssh/ssh.go](pkg/js/libs/ssh/ssh.go)
- [pkg/js/utils/nucleijs.go](pkg/js/utils/nucleijs.go)
- [pkg/protocols/code/helpers.go](pkg/protocols/code/helpers.go)
- [pkg/tmplexec/flow/README.md](pkg/tmplexec/flow/README.md)
- [pkg/tmplexec/flow/vm.go](pkg/tmplexec/flow/vm.go)

</details>



This document explains how to write templates using JavaScript in Nuclei. JavaScript templates enable complex vulnerability detection logic through scripting, providing conditional execution, multi-protocol orchestration, and dynamic data manipulation during template execution.

For information about the 20+ protocol libraries available in JavaScript (libbytes, libnet, libssh, etc.), see [7.1 JavaScript Protocol Libraries](). For the overall JavaScript runtime architecture, see [7. JavaScript Runtime and Extensions]().

---

## Overview

Nuclei supports two primary ways to use JavaScript in templates:

1. **JavaScript Protocol** - Direct JavaScript code execution in `javascript` protocol blocks [pkg/protocols/javascript/js.go:44-100]().
2. **Flow Orchestration** - JavaScript-based request orchestration using the `flow` field in a template [pkg/tmplexec/flow/README.md]().

Both approaches use the [goja](https://github.com/dop251/goja) JavaScript engine (ECMAScript 5.1) and share the same runtime environment, providing access to protocol libraries, helper functions, and template context [pkg/js/compiler/compiler.go:21-24]().

**Sources:** [pkg/protocols/javascript/js.go:44-100](), [pkg/js/compiler/compiler.go:21-24](), [pkg/tmplexec/flow/README.md]()

---

## JavaScript Protocol Templates

### Basic Structure

A JavaScript protocol template consists of standard template metadata plus one or more `javascript` protocol blocks.

```yaml
id: example-js-template
info:
  name: Example JavaScript Template
  author: pdteam
  severity: info

javascript:
  - id: example-request
    code: |
      const ssh = require('nuclei/ssh');
      const client = new ssh.SSHClient();
      const connected = client.Connect(Host, Port, User, Pass);
      ExportAs("connected", connected);
    args:
      Host: "{{Host}}"
      Port: 22
      User: "admin"
      Pass: "password"
```

**Template Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Optional ID for the JavaScript request [pkg/protocols/javascript/js.go:52-52]() |
| `init` | string | JavaScript code executed once during template compilation [pkg/protocols/javascript/js.go:57-57]() |
| `pre-condition` | string | JavaScript condition evaluated before executing the request [pkg/protocols/javascript/js.go:61-61]() |
| `code` | string | Main JavaScript code to execute [pkg/protocols/javascript/js.go:68-68]() |
| `args` | map[string]interface{} | Arguments passed to the JavaScript code [pkg/protocols/javascript/js.go:65-65]() |
| `attack` | string | Payload combination type (sniper, pitchfork, clusterbomb) [pkg/protocols/javascript/js.go:77-77]() |
| `payloads` | map[string]interface{} | Payloads for the request [pkg/protocols/javascript/js.go:90-90]() |
| `threads` | int | Number of concurrent threads for payload execution [pkg/protocols/javascript/js.go:83-83]() |

**Sources:** [pkg/protocols/javascript/js.go:44-100](), [pkg/js/libs/ssh/ssh.go:56-57]()

---

### JavaScript Execution Lifecycle

```mermaid
graph TB
    TemplateLoad["Template Loaded"]
    CompileInit["Compile Init Block"]
    ExecuteInit["Execute Init (Once)"]
    SetupVars["Setup Variables & Args"]
    EvalPreCond["Evaluate PreCondition"]
    PreCondPass{"PreCondition\nPassed?"}
    CompileCode["Compile Main Code"]
    ExecuteCode["Execute Code Block"]
    GeneratePayloads["Generate Payloads"]
    ExecuteWithPayloads["Execute With Payloads"]
    CollectResults["Collect Results"]
    ExportData["Export/ExportAs Called"]
    MatchExtract["Apply Matchers & Extractors"]
    OutputEvent["Generate Output Event"]
    
    TemplateLoad --> CompileInit
    CompileInit --> ExecuteInit
    ExecuteInit --> SetupVars
    SetupVars --> EvalPreCond
    EvalPreCond --> PreCondPass
    PreCondPass -->|Yes| CompileCode
    PreCondPass -->|No| OutputEvent
    CompileCode --> ExecuteCode
    ExecuteCode --> GeneratePayloads
    GeneratePayloads --> ExecuteWithPayloads
    ExecuteWithPayloads --> CollectResults
    CollectResults --> ExportData
    ExportData --> MatchExtract
    MatchExtract --> OutputEvent
```

**Sources:** [pkg/protocols/javascript/js.go:103-240](), [pkg/js/compiler/session.go:86-129]()

---

## Accessing Template Context

JavaScript templates have access to the template context through the `args` field and global helper functions.

### Arguments and Variables
Values passed in `args` are available as global variables within the script [pkg/protocols/javascript/js.go:65-68]().

```yaml
javascript:
  - code: |
      log("Target: " + Host);
    args:
      Host: "{{Host}}"
```

### Global Helpers
The runtime provides several built-in functions without requiring imports:

*   `log(msg)`: Prints to stdout with `[JS]` prefix [pkg/js/global/scripts.go:74-92]().
*   `Rand(n)`: Returns a random byte slice of length `n` [pkg/js/global/scripts.go:47-58]().
*   `ToBytes(val)`: Converts input to a byte slice [pkg/js/global/scripts.go:176-205]().
*   `isPortOpen(host, port, timeout)`: Checks if a TCP port is open [pkg/js/global/scripts.go:114-143]().

**Sources:** [pkg/js/global/scripts.go:44-223](), [pkg/protocols/javascript/js.go:65-68]()

---

## Runtime Management and Pooling

Nuclei manages JavaScript execution using a `sync.Pool` of `goja.Runtime` instances to optimize performance [pkg/js/compiler/pool.go:88-92]().

### Execution Modes

The `Compiler` selects an execution strategy based on the script content [pkg/js/compiler/pool.go:94-109]():

| Mode | Trigger | Implementation |
|------|---------|----------------|
| **Pooled** | Script contains `Export` or `ExportAs` | Reuses runtimes from `gojapool` [pkg/js/compiler/pool.go:112-164]() |
| **Ephemeral** | Standard scripts without specific export tokens | Creates a new runtime per execution via `executeWithoutPooling` [pkg/js/compiler/non-pool.go:18-37]() |

### Resource Safety
*   **Network Policy**: All network operations in JS (e.g., `ssh.Connect`, `http.Get`) are validated against `protocolstate.IsHostAllowed` to prevent unauthorized network access [pkg/js/libs/ssh/ssh.go:194-197](), [pkg/js/CONTRIBUTE.md:54-62]().
*   **Execution Deadlines**: Scripts respect the execution context timeout to prevent infinite loops from hanging the scanner [pkg/js/compiler/compiler.go:118-119]().

**Sources:** [pkg/js/compiler/pool.go:88-164](), [pkg/js/libs/ssh/ssh.go:194-197](), [pkg/js/CONTRIBUTE.md:54-62]()

---

## Exporting Results

JavaScript templates use `Export()` and `ExportAs()` functions to return data to the Nuclei engine. These are registered as helper functions in the runtime [pkg/js/compiler/pool.go:166-187]().

### Export Function
Appends a string representation of the value to the script output [pkg/js/compiler/pool.go:168-175]().

```javascript
Export("Found sensitive data");
```

### ExportAs Function
Exports data with a specific key, allowing it to be used in matchers and extractors [pkg/js/compiler/pool.go:177-187]().

```javascript
ExportAs("token", "secret-value");
```

**Sources:** [pkg/js/compiler/pool.go:166-187]()

---

## Devtools: Extending the Library

Nuclei includes tools to automate the generation of JavaScript bindings and documentation.

### bindgen (Go Binding Generator)
The `bindgen` tool uses Go's `ast` and `types` packages to parse Go source code in `pkg/js/libs/` and generate Goja-compatible bindings [pkg/js/devtools/bindgen/generator.go:117-162]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Doc["JSDoc Documentation\n(pkg/js/generated/js/*)"]
    end
    
    subgraph "Code Entity Space"
        GoLib["Go Library Source\n(pkg/js/libs/ssh/ssh.go)"]
        BindGen["bindgen Tool\n(pkg/js/devtools/bindgen)"]
        GoGenerated["Generated Go Bindings\n(pkg/js/generated/go/libssh/*)"]
        TSGen["tsgen Tool\n(pkg/js/devtools/tsgen)"]
        TSGenerated["TypeScript Definitions\n(pkg/js/generated/ts/ssh.ts)"]
    end
    
    GoLib --> BindGen
    BindGen --> GoGenerated
    BindGen --> Doc
    GoLib --> TSGen
    TSGen --> TSGenerated
```

### tsgen (TypeScript Definition Generator)
Generates TypeScript definition files (`.d.ts`) from Go libraries to provide IntelliSense and type checking for template authors [pkg/js/generated/ts/index.ts:1-31]().

**Sources:** [pkg/js/devtools/bindgen/generator.go:1-188](), [pkg/js/generated/ts/index.ts:1-31](), [pkg/js/CONTRIBUTE.md:10-33]()

---

## Best Practices

1.  **Network Policy Compliance**: Always use `protocolstate.Dialer` (fastdialer) when extending libraries to ensure proxy support and network policy enforcement [pkg/js/CONTRIBUTE.md:54-57]().
2.  **Use ExportAs for Matchers**: Always use `ExportAs` when you want to match against specific extracted values in your template's `matchers` block [pkg/js/compiler/pool.go:177-187]().
3.  **Handle Context**: JavaScript execution is context-aware. Use the provided `ctx` for network operations to ensure they respect Nuclei's global timeouts [pkg/js/compiler/session.go:141-141]().
4.  **Redaction**: Be aware that sensitive data (like credentials) should be handled carefully. Nuclei attempts to redact known sensitive fields in debug output [internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml:34-39]().

**Sources:** [pkg/js/CONTRIBUTE.md:54-72](), [pkg/js/compiler/pool.go:177-187](), [internal/tests/integration/testdata/protocols/javascript/goexec-redaction.yaml:34-39]()

---

# Page: SDK and Library Usage

# SDK and Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [DEBUG.md](DEBUG.md)
- [lib/README.md](lib/README.md)
- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [pkg/js/DESIGN.md](pkg/js/DESIGN.md)
- [pkg/js/devtools/README.md](pkg/js/devtools/README.md)
- [pkg/js/devtools/bindgen/README.md](pkg/js/devtools/bindgen/README.md)

</details>



This document provides a high-level introduction to using Nuclei programmatically via its Go SDK. The SDK allows developers to integrate Nuclei's powerful template-based scanning engine directly into their own Go applications, bypassing the CLI for automated workflows, security platforms, and custom tooling.

## 1. SDK Overview

The Nuclei SDK provides a structured way to initialize the scanning engine, load templates from various sources, define targets, and handle results via callbacks. It abstracts the complexity of the internal `Runner` and `Core Engine` into a developer-friendly API.

### SDK Architecture to Code Mapping

The following diagram bridges the natural language concepts of the SDK to the specific code entities found in the `lib` and `pkg/core` packages.

```mermaid
graph TD
    subgraph "Consumer Space"
        App["Go Application"]
    end

    subgraph "SDK Entry Space [package nuclei]"
        NE["NucleiEngine (struct)"]
        TSNE["ThreadSafeNucleiEngine (struct)"]
        SDKOpts["NucleiSDKOptions (func)"]
    end

    subgraph "Core Execution Space [package core]"
        CoreEng["Engine (struct)"]
        ExecOpts["ExecutorOptions (struct)"]
    end

    App -->|NewNucleiEngineCtx| NE
    App -->|NewThreadSafeNucleiEngineCtx| TSNE
    NE -->|Configures via| SDKOpts
    TSNE -->|Spawns Ephemeral| CoreEng
    CoreEng -->|Consumes| ExecOpts
    CoreEng -->|Emits| ResultEvent["ResultEvent (struct)"]
    ResultEvent -->|Callback| App
```

Sources: [lib/sdk.go:60-106](), [lib/multi.go:109-111](), [lib/multi.go:24-26](), [pkg/core/engine.go:41-62]()

## 2. NucleiEngine Initialization

The `NucleiEngine` is the primary entry point for programmatic usage. It is typically initialized using `NewNucleiEngineCtx`, which accepts a context and a variadic list of functional options (`NucleiSDKOptions`).

### Key Initialization Steps:
1. **Options Configuration**: Functional options like `WithTemplateFilters` [lib/config.go:68-99]() or `WithConcurrency` [lib/config.go:129-162]() are applied to the internal `types.Options` struct.
2. **Protocol Initialization**: The engine automatically initializes required protocol states (HTTP, DNS, etc.) via `protocolinit.Init` [lib/sdk_private.go:184-186]().
3. **Component Setup**: It sets up internal dependencies including the `catalog.Catalog` for template management [lib/sdk_private.go:238-241](), `interactsh.Client` for OOB testing [lib/sdk_private.go:115-120](), and `ratelimit.Limiter` [lib/sdk_private.go:122-132]().

For details on the engine struct and methods, see [NucleiEngine SDK](#8.1).

Sources: [lib/sdk.go:60-106](), [lib/sdk_private.go:146-240](), [lib/config.go:39-49]()

## 3. Configuration and Filtering

The SDK uses a functional options pattern to configure the scanner. This allows for granular control over template selection, network behavior, and performance tuning without manually constructing complex configuration objects.

| Option Category | Examples | Source Reference |
| :--- | :--- | :--- |
| **Template Selection** | `WithTemplatesOrWorkflows`, `WithTemplateFilters` | [lib/config.go:39-99]() |
| **Performance** | `WithConcurrency`, `WithGlobalRateLimit` | [lib/config.go:129-182]() |
| **Network** | `WithProxy`, `WithNetworkConfig` | [lib/config.go:228-261]() |
| **Output** | `UseOutputWriter`, `EnableStatsWithOpts` | [lib/config.go:339-410]() |

For a complete list of available SDK options, see [SDK Configuration Options](#8.2).

Sources: [lib/config.go:1-521]()

## 4. Execution Patterns

Nuclei supports two primary execution modes in the SDK:

### Single Instance Mode (`NucleiEngine`)
Best for simple, sequential tasks where a single set of templates is run against a set of targets. It maintains a stateful `InputProvider` and `loader.Store`.
- **Target Loading**: Targets can be loaded from slices [lib/sdk.go:166-174](), readers [lib/sdk.go:177-186](), or complex HTTP data formats (Burp, OpenAPI) via `LoadTargetsWithHttpData` [lib/sdk.go:191-202]().
- **Execution**: Triggered via `ExecuteWithCallback` or `ExecuteCallbackWithCtx` [lib/sdk.go:235-261]().

### Concurrent Mode (`ThreadSafeNucleiEngine`)
Designed for high-throughput environments where multiple different scans need to run simultaneously. It manages shared global resources while creating ephemeral `unsafeOptions` for each execution.

```mermaid
sequenceDiagram
    participant App as Go Application
    participant TSNE as ThreadSafeNucleiEngine
    participant Ephem as Ephemeral Objects (unsafeOptions)
    participant Core as core.Engine

    App->>TSNE: ExecuteNucleiWithOptsCtx(targets, opts)
    TSNE->>Ephem: createEphemeralObjects(ctx, base, opts)
    Note over Ephem: Creates local ExecutorOptions & RateLimiter
    TSNE->>Core: ExecuteScanWithOpts(...)
    Core-->>App: ResultEvent (via Isolated Callback)
    TSNE->>Ephem: closeEphemeralObjects(u)
    Note over Ephem: Cleanup local RateLimiter
```

- **Shared Resources**: Reuses the template `Catalog`, `Parser`, and `Interactsh` client [lib/multi.go:30-52]().
- **Ephemeral Objects**: Creates isolated `ExecutorOptions` for every `ExecuteNucleiWithOptsCtx` call to prevent race conditions on output writers [lib/multi.go:30-65]().

For details on concurrent execution, see [ThreadSafe Engine](#8.3).

Sources: [lib/sdk.go:166-202](), [lib/multi.go:24-65](), [lib/multi.go:156-187]()

## 5. Result Handling and Extensions

Programmatic usage relies on callbacks to process findings in real-time. The `ResultEvent` struct provides rich metadata, including the template ID, matched values, and full request/response pairs.

### Custom Extensions
Developers can extend the SDK by providing custom implementations of:
- **`output.Writer`**: Redirect results to databases or custom logging systems via `UseOutputWriter` [lib/config.go:339-345]().
- **`authprovider.AuthProvider`**: Integrate with enterprise secret managers via `WithAuthProvider` [lib/config.go:466-471]().
- **Cloud Integration**: Enable PDCP upload for centralized dashboard reporting via `WithPDCPUpload` [lib/config.go:512-521]().

For a guide on extending Nuclei, see [Custom Extensions](#8.4).

Sources: [pkg/output/output.go:156-200](), [lib/config.go:339-345](), [lib/config.go:466-471](), [lib/config.go:512-521]()

## Child Pages
- [NucleiEngine SDK](#8.1) — Document NucleiEngine struct, initialization, template/target loading, and execution methods.
- [SDK Configuration Options](#8.2) — Document all NucleiSDKOptions (Templates, Filters, Concurrency, Headless, etc.).
- [ThreadSafe Engine](#8.3) — Document ThreadSafeNucleiEngine, ephemeral objects, and concurrent execution patterns.
- [Custom Extensions](#8.4) — Guide for extending Nuclei with custom protocols, writers, and the DAST server API.

---

# Page: NucleiEngine SDK

# NucleiEngine SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [lib/sdk_test.go](lib/sdk_test.go)
- [pkg/utils/template_path.go](pkg/utils/template_path.go)

</details>



## Purpose and Scope

This document describes the `NucleiEngine` SDK, which provides a programmatic Go interface for embedding Nuclei's vulnerability scanning capabilities into custom applications. The SDK enables developers to initialize a scanning engine, load templates, configure targets, and execute scans with callback-based result handling.

For configuration options available during engine initialization, see [lib/config.go:36-174](). For concurrent, thread-safe engine usage, see [lib/multi.go:107-183]().

**Sources**: [lib/sdk.go:1-106](), [lib/config.go:1-174]()

---

## NucleiEngine Structure

The `NucleiEngine` struct is the primary SDK interface. It encapsulates all resources required for template-based vulnerability scanning.

### Core Components

```mermaid
graph TB
    subgraph "NucleiEngine Structure"
        Engine["NucleiEngine<br/>(lib/sdk.go)"]
        
        subgraph "Core Resources"
            Opts["opts<br/>*types.Options"]
            ExecOpts["executerOpts<br/>*protocols.ExecutorOptions"]
            CoreEngine["engine<br/>*core.Engine"]
            Parser["parser<br/>*templates.Parser"]
            CompiledParser["compiledParser<br/>*templates.Parser"]
        end
        
        subgraph "Template System"
            Catalog["catalog<br/>catalog.Catalog"]
            Store["store<br/>*loader.Store"]
            MetadataIdx["metadataIndex<br/>*metadataindex.Index"]
        end
        
        subgraph "Network & Runtime"
            Interactsh["interactshClient<br/>*interactsh.Client"]
            Browser["browserInstance<br/>*engine.Browser"]
            RateLimiter["rateLimiter<br/>*ratelimit.Limiter"]
            HttpxClient["httpxClient<br/>InputLivenessProbe"]
        end
        
        subgraph "I/O & Results"
            InputProv["inputProvider<br/>provider.InputProvider"]
            Writer["customWriter<br/>output.Writer"]
            Progress["customProgress<br/>progress.Progress"]
            RC["rc<br/>reporting.Client"]
        end
        
        subgraph "Caching & State"
            HostCache["hostErrCache<br/>*hosterrorscache.Cache"]
            TmpDir["tmpDir<br/>string"]
        end
        
        subgraph "Callbacks"
            ResultCB["resultCallbacks<br/>[]func(*output.ResultEvent)"]
            FailureCB["onFailureCallback<br/>func(*output.InternalEvent)"]
        end
    end
    
    Engine --> Opts
    Engine --> ExecOpts
    Engine --> CoreEngine
    Engine --> Parser
    Engine --> CompiledParser
    Engine --> Catalog
    Engine --> Store
    Engine --> Interactsh
    Engine --> Browser
    Engine --> RateLimiter
    Engine --> HttpxClient
    Engine --> InputProv
    Engine --> Writer
    Engine --> Progress
    Engine --> RC
    Engine --> HostCache
    Engine --> TmpDir
    Engine --> ResultCB
    Engine --> FailureCB
    Engine --> MetadataIdx
```

**Diagram: NucleiEngine component architecture showing primary fields and their types**

The engine maintains two execution modes via the `mode` field (type `engineMode`):
- `singleInstance` (default): Sequential execution with persistent resources. [lib/sdk.go:54-54]()
- `threadSafe`: Concurrent execution with ephemeral per-scan objects. [lib/sdk.go:55-55]()

**Sources**: [lib/sdk.go:58-106](), [lib/multi.go:53-56]()

### Field Categories

| Category | Fields | Purpose |
|----------|--------|---------|
| **User Configuration** | `resultCallbacks`, `onFailureCallback`, `enableStats` | User-provided callbacks and preferences. [lib/sdk.go:62-66]() |
| **Ready Status** | `templatesLoaded` | Tracks whether templates have been loaded. [lib/sdk.go:69-69]() |
| **Core Resources** | `opts`, `executerOpts`, `engine`, `parser`, `compiledParser` | Primary execution and parsing components. [lib/sdk.go:79-99]() |
| **Template System** | `catalog`, `store`, `metadataIndex` | Template discovery, storage, and indexing. [lib/sdk.go:74-88]() |
| **Network Resources** | `interactshClient`, `browserInstance`, `httpClient`, `rateLimiter` | Network clients and limiters. [lib/sdk.go:73-82]() |
| **I/O Resources** | `inputProvider`, `customWriter`, `customProgress`, `rc` | Input/output handlers. [lib/sdk.go:78-97]() |
| **State Management** | `hostErrCache`, `tmpDir`, `mode`, `ctx` | Runtime state and lifecycle. [lib/sdk.go:72-105]() |

**Sources**: [lib/sdk.go:58-106]()

---

## Engine Initialization

### NewNucleiEngineCtx Function

The `NewNucleiEngineCtx` function is the primary constructor for creating a `NucleiEngine` instance with a context. [lib/sdk.go:321-342]()

```mermaid
graph LR
    Start["NewNucleiEngineCtx(ctx, options...)"] --> CreateDefault["Create Default Engine<br/>types.DefaultOptions()"]
    CreateDefault --> SetID["Set ExecutionId<br/>xid.New().String()"]
    SetID --> ApplyOpts["Apply NucleiSDKOptions"]
    ApplyOpts --> Init["Call e.init(ctx)"]
    Init --> Return["Return *NucleiEngine"]
    
    subgraph "init(ctx) Steps"
        Init --> ValidateOpts["runner.ValidateOptions"]
        ValidateOpts --> InitProtocol["protocolinit.Init"]
        InitProtocol --> SetupProgress["Setup Progress Tracker"]
        SetupProgress --> InitInteractsh["Initialize Interactsh"]
        InitInteractsh --> InitBrowser["Initialize Browser (if enabled)"]
        InitBrowser --> InitCatalog["Initialize Catalog"]
        InitCatalog --> CreateExecOpts["Create ExecutorOptions"]
        CreateExecOpts --> CreateEngine["Create core.Engine"]
    end
```

**Diagram: NucleiEngine initialization flow from NewNucleiEngineCtx through init()**

**Sources**: [lib/sdk.go:321-342](), [lib/sdk_private.go:146-291]()

### Initialization Sequence

The initialization process involves several distinct phases:

1. **Default Setup** ([lib/sdk.go:323-332]())
   - Creates default `types.Options` via `types.DefaultOptions()`.
   - Generates unique execution ID.
   - Sets `mode` to `singleInstance`.
   - Initializes default logger.

2. **Option Application** ([lib/sdk.go:333-337]())
   - Applies each `NucleiSDKOptions` function sequentially.
   - Options can modify `opts`, set fields, or return errors.

3. **Initialization Phase** ([lib/sdk_private.go:146-291]())
   - Validates options via `runner.ValidateOptions`. [lib/sdk_private.go:161-163]()
   - Sets up the `parser`. If a custom parser isn't provided, it creates a new one and handles `compiledParser` cache isolation. [lib/sdk_private.go:171-182]()
   - Initializes protocol state via `protocolinit.Init`. [lib/sdk_private.go:184-186]()
   - Creates HTTP client if proxy configuration requires it. [lib/sdk_private.go:188-194]()
   - Applies required defaults via `applyRequiredDefaults`. [lib/sdk_private.go:196-196]()
   - Sets up progress tracking (statistics if enabled). [lib/sdk_private.go:200-207]()
   - Initializes reporting client via `reporting.New`. [lib/sdk_private.go:213-218]()
   - Creates Interactsh client for OAST detection. [lib/sdk_private.go:220-225]()
   - Initializes headless browser if `opts.Headless` is true. [lib/sdk_private.go:227-236]()
   - Creates catalog for template discovery. [lib/sdk_private.go:238-240]()
   - Sets up temporary directory for SDK operations. [lib/sdk_private.go:242-248]()
   - Builds `ExecutorOptions` struct with all dependencies. [lib/sdk_private.go:250-265]()
   - Initializes `AuthProvider` if secrets files are provided. [lib/sdk_private.go:269-285]()
   - Creates `core.Engine` instance. [lib/sdk_private.go:294-294]()

**Sources**: [lib/sdk.go:321-342](), [lib/sdk_private.go:146-291]()

### Default Behaviors

The `applyRequiredDefaults` method establishes essential defaults: [lib/sdk_private.go:44-143]()

- **Output Writer**: Creates mock output writer with callback support. It also wires up PDCP cloud upload if enabled. [lib/sdk_private.go:45-104]()
- **Progress Tracker**: Initializes mock progress client if not provided. [lib/sdk_private.go:106-108]()
- **Host Error Cache**: Creates cache with default capacity (30 errors, default max hosts). [lib/sdk_private.go:110-112]()
- **Interactsh Options**: Sets up default OAST client configuration. [lib/sdk_private.go:115-120]()
- **Rate Limiter**: Creates default rate limiter if not specified, respecting `RateLimitMinute` or `RateLimit`. [lib/sdk_private.go:122-132]()
- **Exclude Tags**: Loads ignore file tags to disable templates with weak matchers. [lib/sdk_private.go:134-140]()
- **Input Provider**: Initializes `SimpleInputProvider`. [lib/sdk_private.go:142-142]()

**Sources**: [lib/sdk_private.go:44-143]()

---

## Template Management

### Loading Templates

```mermaid
graph TB
    LoadAll["LoadAllTemplates()"] --> CreateWorkflow["workflow.NewLoader(executerOpts)"]
    CreateWorkflow --> CreateStore["loader.New(config)"]
    CreateStore --> CallLoad["store.Load()"]
    CallLoad --> SetFlag["Set templatesLoaded = true"]
    
    subgraph "loader.Store Operations"
        CallLoad --> Discover["Discover Templates<br/>(catalog)"]
        Discover --> Parse["Parse Templates<br/>(parser)"]
        Discover --> Filter["Apply Filters<br/>(severity, tags, etc)"]
        Discover --> Compile["Compile Templates<br/>(to executors)"]
        Compile --> CacheTemplates["Cache in store"]
    end
```

**Diagram: Template loading pipeline from LoadAllTemplates() through loader.Store**

The `LoadAllTemplates` method orchestrates template discovery, parsing, filtering, and compilation: [lib/sdk.go:127-147]()

1. Creates workflow loader via `workflow.NewLoader`. [lib/sdk.go:128-132]()
2. Instantiates `loader.Store` with configuration. In `threadSafe` mode, it also loads the `MetadataIndex`. [lib/sdk.go:134-141]()
3. Calls `store.Load()` to execute the full pipeline. [lib/sdk.go:142-144]()
4. Sets `templatesLoaded` flag to `true`. [lib/sdk.go:145-145]()

**Sources**: [lib/sdk.go:108-124](), [lib/sdk.go:127-147]()

### Retrieving Templates and Workflows

Templates and workflows can be retrieved separately; both methods trigger an automatic load if needed. [lib/sdk.go:150-163]()

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GetTemplates()` | `[]*templates.Template` | Returns all loaded templates. [lib/sdk.go:150-155]() |
| `GetWorkflows()` | `[]*templates.Template` | Returns all loaded workflow templates. [lib/sdk.go:158-163]() |

**Sources**: [lib/sdk.go:150-163]()

### Parsing and Signing

- **ParseTemplate**: Parses raw YAML data into a template object using the engine's `ExecutorOptions`. [lib/sdk.go:211-213]()
- **SignTemplate**: Signs a template using a provided `signer.TemplateSigner`. [lib/sdk.go:216-235]()

**Sources**: [lib/sdk.go:211-235]()

---

## Target Management

### Target Loading Methods

The SDK provides three primary methods for loading scan targets: [lib/sdk.go:166-202]()

1. **LoadTargets**: Loads a slice of target strings (URLs/IPs/Domains). [lib/sdk.go:166-174]()
2. **LoadTargetsFromReader**: Loads targets line-by-line from an `io.Reader`. [lib/sdk.go:177-186]()
3. **LoadTargetsWithHttpData**: Loads targets from files containing complex HTTP data (Burp XML, OpenAPI, etc.) by creating a specific input provider. [lib/sdk.go:191-202]()

**Sources**: [lib/sdk.go:166-202]()

---

## Execution

### ExecuteCallbackWithCtx Method

The primary execution method runs templates against loaded targets with callback-based result handling. [lib/sdk.go:282-322]()

```mermaid
sequenceDiagram
    participant User
    participant Engine as NucleiEngine
    participant Store as loader.Store
    participant CoreEngine as core.Engine
    participant Callbacks as Result Callbacks
    
    User->>Engine: ExecuteCallbackWithCtx(ctx, callbacks...)
    Engine->>Engine: Check templatesLoaded
    alt Not loaded
        Engine->>Engine: LoadAllTemplates()
    end
    
    Engine->>Store: Check Templates() and Workflows()
    alt No templates
        Store-->>Engine: Empty
        Engine-->>User: ErrNoTemplatesAvailable
    end
    
    Engine->>Engine: Check inputProvider.Count()
    alt No targets
        Engine-->>User: ErrNoTargetsAvailable
    end
    
    Engine->>Engine: Register callbacks
    Engine->>CoreEngine: ExecuteScanWithOpts(ctx, templates, inputProvider)
    
    loop For each result
        CoreEngine->>Callbacks: callback(ResultEvent)
    end
```

**Diagram: ExecuteCallbackWithCtx execution flow and callback invocation**

**Execution Details**:
- **Callback Registration**: User-provided callbacks are appended to `resultCallbacks`. [lib/sdk.go:293-299]()
- **Template Merging**: Templates and workflows are merged for execution. [lib/sdk.go:301-304]()
- **Core Execution**: Invokes `engine.ExecuteScanWithOpts`. [lib/sdk.go:310-310]()
- **Context Handling**: Respects `ctx.Done()` to stop execution. [lib/sdk.go:314-320]()

**Sources**: [lib/sdk.go:282-322]()

---

## Lifecycle Management

### Close Method

The `Close()` method must be called to release all engine resources, including network clients, rate limiters, and temporary directories. [lib/sdk.go:275-278]()

The internal cleanup sequence in `closeInternal()`: [lib/sdk.go:237-272]()
1. Closes `interactshClient`, `rc`, and `customWriter`. [lib/sdk.go:238-242]()
2. Stops `customProgress` and `hostErrCache`. [lib/sdk.go:247-249]()
3. Stops `rateLimiter` and `executerOpts.RateLimiter`. [lib/sdk.go:253-257]()
4. Closes `inputProvider`, `browserInstance`, and `httpxClient`. [lib/sdk.go:259-266]()
5. Removes the temporary directory `tmpDir`. [lib/sdk.go:268-270]()

**Sources**: [lib/sdk.go:237-278]()

---

## SDK Error Types

The SDK defines specific error types for common failure scenarios: [lib/sdk.go:40-49]()

| Error | Definition |
|-------|------------|
| `ErrNoTemplatesAvailable` | Returned when no templates are loaded for execution. [lib/sdk.go:44-44]() |
| `ErrNoTargetsAvailable` | Returned when no targets are provided for scanning. [lib/sdk.go:46-46]() |
| `ErrOptionsNotSupported` | Returned when an option is invalid for thread-safe mode. [lib/sdk.go:48-48]() |

**Sources**: [lib/sdk.go:40-49]()

---

# Page: SDK Configuration Options

# SDK Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [lib/sdk_test.go](lib/sdk_test.go)
- [pkg/utils/template_path.go](pkg/utils/template_path.go)

</details>



This page documents the configuration options available when initializing a `NucleiEngine` or `ThreadSafeNucleiEngine` programmatically using the Nuclei SDK. These options control all aspects of engine behavior including template loading, execution parameters, network settings, authentication, and output formatting.

For information about the core SDK interfaces and initialization, see [NucleiEngine SDK](8.1). For thread-safe concurrent execution patterns, see [ThreadSafe Engine](8.3). For implementing custom extensions, see [Custom Extensions](8.4).

## Functional Options Pattern

The Nuclei SDK uses the functional options pattern for configuration. Each configuration option is a function that modifies a `NucleiEngine` instance during initialization.

**Type Definition**

The `NucleiSDKOptions` type is defined as a function that takes a pointer to `NucleiEngine` and returns an error:

[lib/sdk.go:37-38]()
```go
type NucleiSDKOptions func(e *NucleiEngine) error
```

**Usage Pattern**

Options are passed as variadic arguments to the engine constructor:

[lib/multi.go:116-128]()
```go
engine, err := nuclei.NewThreadSafeNucleiEngineCtx(ctx,
    nuclei.WithTemplatesOrWorkflows(sources),
    nuclei.WithConcurrency(concurrency),
)
```

Each option function modifies internal fields of the engine, primarily the `e.opts` field (type `*types.Options`) which serves as the central configuration hub.

**Sources:** [lib/sdk.go:37-38](), [lib/multi.go:116-132]()

## Configuration Option Categories

The SDK provides configuration options organized into logical categories. The following diagram shows the high-level categorization:

### SDK Configuration Taxonomy
```mermaid
graph TB
    SDKOptions["NucleiSDKOptions<br/>Functional Options"]
    
    subgraph "Template Configuration"
        TemplateSources["WithTemplatesOrWorkflows"]
        TemplateFilters["WithTemplateFilters"]
        TemplateFeatures["EnableCodeTemplates<br/>EnableFileTemplates<br/>EnableSelfContainedTemplates<br/>EnableGlobalMatchersTemplates"]
        TemplateCaching["DisableTemplateCache"]
        TemplateUpdates["WithTemplateUpdateCallback"]
        TemplateMode["DASTMode<br/>SignedTemplatesOnly"]
    end
    
    subgraph "Execution Control"
        Concurrency["WithConcurrency"]
        RateLimit["WithGlobalRateLimit"]
        ResponseSize["WithResponseReadSize"]
        ScanStrategy["WithScanStrategy"]
        Resume["WithResumeFile"]
    end
    
    subgraph "Network Configuration"
        NetworkConfig["WithNetworkConfig"]
        Proxy["WithProxy"]
        Sandbox["WithSandboxOptions"]
    end
    
    subgraph "Protocol Features"
        Headless["EnableHeadlessWithOpts"]
        Interactsh["WithInteractshOptions"]
    end
    
    subgraph "Authentication"
        AuthProvider["WithAuthProvider"]
        Secrets["LoadSecretsFromFile"]
    end
    
    subgraph "Output & Reporting"
        OutputWriter["UseOutputWriter"]
        StatsWriter["UseStatsWriter"]
        Stats["EnableStatsWithOpts"]
        Verbosity["WithVerbosity"]
        MatcherStatus["EnableMatcherStatus"]
        PassiveMode["EnablePassiveMode"]
        PDCP["WithPDCPUpload"]
    end
    
    SDKOptions --> TemplateSources
    SDKOptions --> TemplateFilters
    SDKOptions --> TemplateFeatures
    SDKOptions --> TemplateCaching
    SDKOptions --> TemplateUpdates
    SDKOptions --> TemplateMode
    SDKOptions --> Concurrency
    SDKOptions --> RateLimit
    SDKOptions --> ResponseSize
    SDKOptions --> ScanStrategy
    SDKOptions --> Resume
    SDKOptions --> NetworkConfig
    SDKOptions --> Proxy
    SDKOptions --> Sandbox
    SDKOptions --> Headless
    SDKOptions --> Interactsh
    SDKOptions --> AuthProvider
    SDKOptions --> Secrets
    SDKOptions --> OutputWriter
    SDKOptions --> StatsWriter
    SDKOptions --> Stats
    SDKOptions --> Verbosity
    SDKOptions --> MatcherStatus
    SDKOptions --> PassiveMode
    SDKOptions --> PDCP
```

**Sources:** [lib/config.go:28-561]()

## Template Configuration Options

### WithTemplatesOrWorkflows

Specifies the templates and workflows to load and execute.

| Field | Type | Description |
|-------|------|-------------|
| `Templates` | `[]string` | Local template file/directory paths |
| `Workflows` | `[]string` | Local workflow file/directory paths |
| `RemoteTemplates` | `[]string` | Remote template URLs |
| `RemoteWorkflows` | `[]string` | Remote workflow URLs |
| `TrustedDomains` | `[]string` | Trusted domains for remote templates/workflows |

**Function Signature:**
[lib/config.go:39-39]()
```go
func WithTemplatesOrWorkflows(sources TemplateSources) NucleiSDKOptions
```

**Internal Mapping:**
- Sets `e.opts.Templates`, `e.opts.Workflows` [lib/config.go:42-43]()
- Sets `e.opts.TemplateURLs`, `e.opts.WorkflowURLs` [lib/config.go:44-45]()
- Appends to `e.opts.RemoteTemplateDomainList` [lib/config.go:46-46]()

**Sources:** [lib/config.go:30-49]()

### WithTemplateFilters

Filters which templates to load based on various criteria.

| Field | Type | Description |
|-------|------|-------------|
| `Severity` | `string` | CSV of severities: info, low, medium, high, critical |
| `ExcludeSeverities` | `string` | CSV of severities to exclude |
| `ProtocolTypes` | `string` | Filter by protocol types |
| `ExcludeProtocolTypes` | `string` | Exclude protocol types |
| `Authors` | `[]string` | Filter by template authors |
| `Tags` | `[]string` | Filter by template tags |
| `ExcludeTags` | `[]string` | Exclude templates with these tags |
| `IDs` | `[]string` | Filter by template IDs |
| `TemplateCondition` | `[]string` | DSL condition/expression for filtering |

**Function Signature:**
[lib/config.go:68-68]()
```go
func WithTemplateFilters(filters TemplateFilters) NucleiSDKOptions
```

**Sources:** [lib/config.go:52-98]()

## Execution Control Options

### WithConcurrency

Configures concurrency limits for different execution contexts.

| Field | Type | Description | Default Requirement |
|-------|------|-------------|---------------------|
| `TemplateConcurrency` | `int` | Templates to run concurrently per host | ≥ 1 |
| `HostConcurrency` | `int` | Hosts to scan concurrently per template | ≥ 1 |
| `HeadlessHostConcurrency` | `int` | Hosts for headless templates concurrently | ≥ 1 |
| `JavascriptTemplateConcurrency` | `int` | JavaScript templates concurrently per host | ≥ 1 |
| `TemplatePayloadConcurrency` | `int` | Max concurrent payloads per template | ≥ 1 |
| `ProbeConcurrency` | `int` | Max concurrent HTTP probes | ≥ 1 |

**Function Signature:**
[lib/config.go:129-129]()
```go
func WithConcurrency(opts Concurrency) NucleiSDKOptions
```

**Internal Mapping:**
- `e.opts.TemplateThreads = opts.TemplateConcurrency` [lib/config.go:153-153]()
- `e.opts.BulkSize = opts.HostConcurrency` [lib/config.go:154-154]()
- `e.opts.JsConcurrency = opts.JavascriptTemplateConcurrency` [lib/config.go:157-157]()
- `e.opts.PayloadConcurrency = opts.TemplatePayloadConcurrency` [lib/config.go:158-158]()

**Sources:** [lib/config.go:118-162]()

### WithGlobalRateLimit

Sets a global rate limit across all hosts.

**Function Signature:**
[lib/config.go:177-177]()
```go
func WithGlobalRateLimit(maxTokens int, duration time.Duration) NucleiSDKOptions
```

**Sources:** [lib/config.go:177-183]()

## Option Application Flow

The following diagram illustrates how SDK options are applied during engine initialization:

### Engine Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant NewNucleiEngineCtx as "NewNucleiEngineCtx"
    participant NucleiEngine as "NucleiEngine"
    participant OptionsFunc as "NucleiSDKOptions"
    participant TypesOptions as "pkg/types.Options"
    participant Init as "init()"
    
    User->>NewNucleiEngineCtx: Call with options...
    NewNucleiEngineCtx->>NucleiEngine: Create Instance
    NewNucleiEngineCtx->>TypesOptions: Initialize e.opts
    
    loop For each option
        NewNucleiEngineCtx->>OptionsFunc: option(e)
        OptionsFunc->>NucleiEngine: Modify e.opts or e.* fields
        OptionsFunc-->>NewNucleiEngineCtx: Return error or nil
    end
    
    NewNucleiEngineCtx->>Init: e.init(ctx)
    Init->>NucleiEngine: ValidateOptions(e.opts)
    Init->>NucleiEngine: protocolinit.Init(e.opts)
    Init->>NucleiEngine: applyRequiredDefaults(ctx)
    
    Init-->>NewNucleiEngineCtx: Return nil or error
    NewNucleiEngineCtx-->>User: Return *NucleiEngine
```

**Sources:** [lib/sdk.go:58-106](), [lib/sdk_private.go:146-273](), [lib/sdk_private.go:44-143]()

## Configuration Data Flow

This diagram shows how SDK options map to internal engine components:

### SDK Data Flow to Code Entities
```mermaid
graph TB
    subgraph "SDK Layer"
        SDKOpts["NucleiSDKOptions Functions"]
    end
    
    subgraph "NucleiEngine Instance"
        EngineOpts["e.opts (pkg/types.Options)"]
        EngineCustomWriter["e.customWriter (output.Writer)"]
        EngineRateLimiter["e.rateLimiter (ratelimit.Limiter)"]
        EngineHostErrCache["e.hostErrCache (hosterrorscache.Cache)"]
        EngineInteractshOpts["e.interactshOpts (interactsh.Options)"]
        EngineCatalog["e.catalog (catalog.Catalog)"]
        EngineParser["e.parser (templates.Parser)"]
    end
    
    subgraph "Executor Layer"
        ExecuterOpts["e.executerOpts (protocols.ExecutorOptions)"]
    end
    
    subgraph "Core Execution"
        CoreEngine["e.engine (pkg/core.Engine)"]
    end
    
    SDKOpts -->|"Modify fields"| EngineOpts
    SDKOpts -->|"Set custom writer"| EngineCustomWriter
    SDKOpts -->|"Configure rate limit"| EngineRateLimiter
    SDKOpts -->|"Configure network"| EngineHostErrCache
    SDKOpts -->|"Configure interactsh"| EngineInteractshOpts
    SDKOpts -->|"Set catalog"| EngineCatalog
    SDKOpts -->|"Configure parser"| EngineParser
    
    EngineOpts -->|"Aggregated in"| ExecuterOpts
    EngineCustomWriter -->|"Aggregated in"| ExecuterOpts
    EngineRateLimiter -->|"Aggregated in"| ExecuterOpts
    EngineHostErrCache -->|"Aggregated in"| ExecuterOpts
    EngineCatalog -->|"Aggregated in"| ExecuterOpts
    EngineParser -->|"Aggregated in"| ExecuterOpts
    
    EngineOpts -->|"Used to create"| CoreEngine
    ExecuterOpts -->|"Set on"| CoreEngine
```

**Sources:** [lib/sdk.go:60-106](), [lib/sdk_private.go:146-273](), [lib/multi.go:30-65]()

## Thread-Safety Considerations

Several configuration options are **not supported** in thread-safe mode (`ThreadSafeNucleiEngine`) when used as global initializers. These options will return `ErrOptionsNotSupported` if attempted on an already initialized engine.

### Unsupported Options in Thread-Safe Mode

The following options check for thread-safe mode and return an error:

| Option Function | Reason for Restriction |
|-----------------|------------------------|
| `WithInteractshOptions` | Interactsh client is shared globally [lib/config.go:108-110]() |
| `EnableStatsWithOpts` | Stats collection uses global state [lib/config.go:234-236]() |
| `WithVerbosity` | Logging configuration is global [lib/config.go:262-264]() |
| `WithNetworkConfig` | Host error cache is shared globally [lib/config.go:295-297]() |
| `WithProxy` | Proxy configuration affects global HTTP clients [lib/config.go:325-327]() |
| `UseOutputWriter` | Output writer is shared globally [lib/config.go:350-353]() |

**Sources:** [lib/config.go:108-353](), [lib/sdk.go:47-49]()

## Complete Configuration Example

Here is an example demonstrating various SDK configuration options:

```go
ctx := context.Background()

// Configure template filters
filters := nuclei.TemplateFilters{
    Severity: "high,critical",
    Tags:     []string{"rce", "sqli"},
}

// Configure concurrency
concurrency := nuclei.Concurrency{
    TemplateConcurrency:        25,
    HostConcurrency:           50,
    TemplatePayloadConcurrency: 25,
    ProbeConcurrency:          50,
}

// Create engine with all options
engine, err := nuclei.NewNucleiEngineCtx(ctx,
    nuclei.WithTemplateFilters(filters),
    nuclei.WithConcurrency(concurrency),
    nuclei.WithGlobalRateLimit(150, time.Second),
    nuclei.EnableMatcherStatus(),
    nuclei.WithPDCPUpload("scan-id-123", "team-id-abc"),
)
if err != nil {
    log.Fatal(err)
}
defer engine.Close()
```

**Sources:** [lib/example_test.go:81-94](), [lib/config.go:129-162](), [lib/sdk_test.go:18-22]()

---

# Page: ThreadSafe Engine

# ThreadSafe Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/multi_bench_test.go](lib/multi_bench_test.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)

</details>



The ThreadSafe Engine is a concurrent-safe variant of the Nuclei Engine designed for programmatic usage in multi-threaded environments. While the standard `NucleiEngine` is optimized for single-instance lifecycle management, `ThreadSafeNucleiEngine` allows multiple goroutines to trigger scans simultaneously by isolating execution state into ephemeral objects.

## Architecture and Code Entities

The ThreadSafe Engine achieves concurrency by wrapping a base `NucleiEngine` and generating transient `unsafeOptions` for every execution call. This prevents race conditions on shared fields like `ExecutorOptions` or `RateLimiter`.

### Structural Overview

| Entity | Role | Location |
| :--- | :--- | :--- |
| `ThreadSafeNucleiEngine` | High-level thread-safe wrapper for `NucleiEngine`. | [lib/multi.go:109-111]() |
| `NucleiEngine` | The core SDK engine containing global shared resources (Catalog, Parser). | [lib/sdk.go:60-106]() |
| `unsafeOptions` | Ephemeral container for non-thread-safe objects like `ExecutorOptions`. | [lib/multi.go:24-26]() |
| `engineMode` | Enum (`singleInstance` vs `threadSafe`) determining engine behavior. | [lib/sdk.go:51-56]() |

### Natural Language to Code Entity Mapping

The following diagram maps high-level architectural concepts to the specific structs and functions implemented in the Go SDK.

**Diagram: SDK Architecture Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Thread-Safe Wrapper"]
        B["Shared Resources"]
        C["Scan Instance"]
        D["Execution Context"]
    end

    subgraph "CodeEntitySpace"
        A1["ThreadSafeNucleiEngine struct"]
        B1["NucleiEngine (base)"]
        C1["core.Engine struct"]
        D1["unsafeOptions struct"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"wraps"| B1
    D1 -->|"contains"| C1
    B1 -->|"generates"| D1
```
Sources: [lib/multi.go:24-26](), [lib/multi.go:109-111](), [lib/sdk.go:60-106]()

## Execution Flow and Ephemeral Objects

The core mechanism of the ThreadSafe Engine is the "Ephemeral Object" pattern. When `ExecuteNucleiWithOptsCtx` is called, the engine clones the base options and initializes a temporary environment.

### Data Flow Diagram

**Diagram: Concurrent Execution Logic**
```mermaid
sequenceDiagram
    participant User as "Caller Goroutine"
    participant TS as "ThreadSafeNucleiEngine"
    participant Creator as "createEphemeralObjects()"
    participant Core as "pkg/core.Engine"

    User->>TS: ExecuteNucleiWithOptsCtx(targets, opts)
    TS->>TS: "baseOpts.Copy()"
    TS->>Creator: "New ephemeral context"
    activate Creator
    Creator->>Creator: "New ExecutorOptions"
    Note over Creator: "DoNotCache: true"
    Creator->>Creator: "New RateLimiter (per-call)"
    Creator-->>TS: "unsafeOptions"
    deactivate Creator
    TS->>Core: "ExecuteScanWithOpts()"
    Core-->>TS: "Result Stream"
    TS->>TS: "closeEphemeralObjects()"
    TS-->>User: "Execution Finished"
```
Sources: [lib/multi.go:156-189](), [lib/multi.go:30-65](), [lib/sdk.go:79-79]()

### Key Functions
- `NewThreadSafeNucleiEngineCtx`: Initializes the engine in `threadSafe` mode [lib/multi.go:116-133]().
- `createEphemeralObjects`: Allocates a fresh `protocols.ExecutorOptions` for a single call. Crucially sets `DoNotCache: true` to prevent template mutation races [lib/multi.go:30-65]().
- `resolveEphemeralOutput`: Combines the global engine writer with per-call result callbacks [lib/multi.go:69-89]().
- `closeEphemeralObjects`: Cleans up per-scan rate limiters and dereferences shared objects to prevent leaks [lib/multi.go:92-105]().

## Resource Sharing vs. Isolation

The engine distinguishes between resources that are safe to share globally and those that must be isolated per scan.

| Resource Type | Component | Management Strategy |
| :--- | :--- | :--- |
| **Shared** | `catalog.Catalog` | One instance shared across all scans [lib/sdk.go:74](). |
| **Shared** | `templates.Parser` | Shared instance; `compiledParser` uses the same `ParsedCache` [lib/sdk_private.go:171-182](). |
| **Shared** | `metadataindex.Index` | Shared via `getMetadataIndex` to optimize concurrent loading [lib/sdk.go:108-124](). |
| **Isolated** | `ratelimit.Limiter` | Created per execution call to honor specific scan limits [lib/multi.go:63](). |
| **Isolated** | `output.Writer` | Per-call writers are merged with global writers via `MultiWriter` [lib/multi.go:88](). |

Sources: [lib/multi.go:30-65](), [lib/sdk.go:60-106](), [lib/sdk_private.go:171-182]()

## Implementation Constraints

The `ThreadSafeNucleiEngine` enforces strict validation. Some options that modify global state or are inherently stateful are prohibited during concurrent execution.

### Unsupported Options in Thread-Safe Mode
The engine returns `ErrOptionsNotSupported` if the following are attempted during an active scan:
- `WithInteractshOptions`: Interactsh options cannot be changed after the `ThreadSafeNucleiEngine` is initialized [lib/config.go:108-110]().
- **Dynamic Rate Limiting**: While `WithGlobalRateLimit` is supported at initialization, dynamic adjustment during concurrent execution is restricted to the ephemeral limiter [lib/multi.go:56-63]().

### Host Error Caching
The `hosterrorscache.Cache` is shared across all concurrent scans if enabled. This allows one scan to "learn" that a host is down and prevent other concurrent scans from wasting resources on the same target [lib/sdk_private.go:110-112]().

**Diagram: Shared Host Error Cache**
```mermaid
graph LR
    subgraph "Execution_A"
        E1["core.Engine"]
    end
    subgraph "Execution_B"
        E2["core.Engine"]
    end
    
    Cache["hosterrorscache.Cache (Shared)"]
    
    E1 -->|"MarkFailed()"| Cache
    E2 -->|"Check()"| Cache
    Cache -->|"SkipTarget"| E2
```
Sources: [lib/sdk_private.go:110-112](), [lib/multi.go:53-55]()

## Technical Usage Example

When using the SDK, global setup must be performed before entering concurrent blocks.

1. **Initialize**: Use `NewThreadSafeNucleiEngineCtx` [lib/multi.go:116]().
2. **Global Load**: Call `GlobalLoadAllTemplates` once to warm the cache [lib/multi.go:142-144]().
3. **Concurrent Execute**: Call `ExecuteNucleiWithOptsCtx` from multiple goroutines [lib/multi.go:156]().

```go
// Logic found in lib/multi.go
func (e *ThreadSafeNucleiEngine) ExecuteNucleiWithOptsCtx(ctx context.Context, targets []string, opts ...NucleiSDKOptions) error {
    // 1. Copy base options to ensure isolation
    baseOpts := e.eng.opts.Copy() 
    
    // 2. Create ephemeral context for this specific scan
    unsafeOpts, _ := createEphemeralObjects(ctx, e.eng, tmpEngine.opts, resolveEphemeralOutput(e.eng, tmpEngine))
    
    // 3. Initialize per-call loader and store
    loaderConfig := loader.NewConfig(tmpEngine.opts, e.eng.catalog, unsafeOpts.executerOpts)
    store, _ := loader.New(loaderConfig)
    
    // 4. Run scan
    return e.eng.engine.ExecuteScanWithOpts(ctx, store.Templates(), e.eng.inputProvider, false)
}
```
Sources: [lib/multi.go:156-189](), [lib/example_test.go:36-76]()

## Summary of Key Differences

| Feature | SingleInstance Mode | ThreadSafe Mode |
| :--- | :--- | :--- |
| **Engine Creation** | `NewNucleiEngine` | `NewThreadSafeNucleiEngine` |
| **State Management** | Persistent in `NucleiEngine` | Ephemeral in `unsafeOptions` |
| **Concurrency** | Single execution path | Multiple concurrent `Execute` calls |
| **Result Handling** | Engine-wide callbacks | Global + Per-call Isolated callbacks |
| **Template Loading** | `LoadAllTemplates` | `GlobalLoadAllTemplates` |

Sources: [lib/sdk.go:51-56](), [lib/multi.go:109-111](), [lib/multi.go:156-189]()

---

# Page: Custom Extensions

# Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [internal/server/nuclei_sdk.go](internal/server/nuclei_sdk.go)
- [internal/server/server.go](internal/server/server.go)
- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [pkg/input/formats/burp/burp.go](pkg/input/formats/burp/burp.go)
- [pkg/input/formats/burp/burp_test.go](pkg/input/formats/burp/burp_test.go)
- [pkg/input/formats/json/json.go](pkg/input/formats/json/json.go)
- [pkg/input/formats/json/json_test.go](pkg/input/formats/json/json_test.go)
- [pkg/input/formats/yaml/multidoc.go](pkg/input/formats/yaml/multidoc.go)
- [pkg/input/formats/yaml/multidoc_test.go](pkg/input/formats/yaml/multidoc_test.go)
- [pkg/input/formats/yaml/ytt.go](pkg/input/formats/yaml/ytt.go)
- [pkg/model/workflow_loader.go](pkg/model/workflow_loader.go)
- [pkg/protocols/offlinehttp/request.go](pkg/protocols/offlinehttp/request.go)
- [pkg/protocols/offlinehttp/request_export_test.go](pkg/protocols/offlinehttp/request_export_test.go)
- [pkg/tmplexec/flow/flow_internal.go](pkg/tmplexec/flow/flow_internal.go)

</details>



This document describes the extension interfaces available in the Nuclei SDK, enabling developers to implement custom protocols, preprocessors, output writers, and integration hooks. These extension points allow integration of Nuclei into custom workflows, SIEM systems, issue management platforms, and authentication infrastructures.

For information about using the SDK itself, see [8.1 NucleiEngine SDK]() and [8.2 SDK Configuration Options](). For information about JavaScript protocol extensions, see [7.1 JavaScript Protocol Libraries]().

---

## Extension Architecture

Nuclei provides primary extension interfaces that allow custom implementations to be injected into the scanning engine. These are typically configured via `NucleiSDKOptions` or the `ExecutorOptions` struct.

| Extension Type | Interface | Purpose | SDK Method / Field |
|----------------|-----------|---------|--------------------|
| Output Writer | `output.Writer` | Handle scan results | `UseOutputWriter()` |
| Progress Tracker | `progress.Progress` | Report progress and statistics | `UseStatsWriter()` |
| Auth Provider | `authprovider.AuthProvider` | Manage authentication secrets | `WithAuthProvider()` |
| Issue Tracker | `reporting.Tracker` | Create issues in tracking systems | `RegisterTracker()` |
| Data Exporter | `reporting.Exporter` | Export results to data stores | `RegisterExporter()` |
| Input Provider | `provider.InputProvider` | Custom target discovery/loading | `e.inputProvider` |

### Extension Points Architecture

```mermaid
graph TB
    SDK["nuclei.NucleiEngine"]
    
    subgraph "Configuration_Phase"
        ConfigOpts["NucleiSDKOptions"]
        UseOutputWriter["UseOutputWriter()"]
        UseStatsWriter["UseStatsWriter()"]
        WithAuthProvider["WithAuthProvider()"]
    end
    
    subgraph "Runtime_Phase"
        ReportingClient["reporting.Client"]
        ExecutorOptions["protocols.ExecutorOptions"]
    end
    
    subgraph "Custom_Implementations"
        CustomOutput["output.Writer"]
        CustomStats["progress.Progress"]
        CustomAuth["authprovider.AuthProvider"]
        CustomInput["provider.InputProvider"]
    end
    
    SDK --> ConfigOpts
    ConfigOpts --> UseOutputWriter
    ConfigOpts --> UseStatsWriter
    ConfigOpts --> WithAuthProvider
    
    UseOutputWriter --> CustomOutput
    UseStatsWriter --> CustomStats
    WithAuthProvider --> CustomAuth
    
    SDK --> ReportingClient
    SDK --> ExecutorOptions
    ExecutorOptions --> CustomOutput
    ExecutorOptions --> CustomStats
    
    SDK --> CustomInput
```

**Sources:** [lib/sdk.go:60-106](), [lib/sdk_private.go:44-76](), [lib/multi.go:30-52]()

---

## OutputWriter Interface

The `output.Writer` interface allows custom handling of scan results. This is used to integrate Nuclei results into custom logging systems, databases, or message queues.

### Interface Definition

The `output.Writer` interface must implement `Write` and `Close`. In the SDK, `applyRequiredDefaults` wraps the user's writer in a `MultiWriter` if multiple output destinations (like PDCP cloud upload) are configured [lib/sdk_private.go:72-76]().

### Result Event Flow

When a template match occurs, the `ResultEvent` is passed through the `Writer` chain. In the SDK, a `MockOutputWriter` is used to capture these events and trigger user-defined callbacks [lib/sdk_private.go:45-54]().

```mermaid
graph LR
    subgraph "Execution_Engine"
        Executer["protocols.Executer"]
        Flow["flow.FlowExecutor"]
    end
    
    subgraph "Output_Processing"
        MultiWriter["output.MultiWriter"]
        MockWriter["testutils.MockOutputWriter"]
        Callback["e.resultCallbacks"]
    end
    
    subgraph "Data_Entities"
        Event["output.ResultEvent"]
        TmplID["event.TemplateID"]
        Matched["event.Matched"]
    end
    
    Executer --> Flow
    Flow -->|InternalWrappedEvent| MultiWriter
    MultiWriter --> MockWriter
    MockWriter -->|WriteCallback| Callback
    Callback --> Event
    Event --> TmplID
    Event --> Matched
```

**Sources:** [lib/sdk_private.go:45-76](), [pkg/tmplexec/flow/flow_internal.go:105-145]()

---

## Input and Format Extensions

Nuclei supports extending how targets and raw requests are parsed through the `formats.Format` interface. This is critical for DAST operations where raw traffic (Burp, Proxify) is ingested.

### Supported Formats
*   **Burp XML**: Parsed via `BurpFormat`, which decodes base64 requests and responses from Burp Suite exports [pkg/input/formats/burp/burp.go:14-68]().
*   **YAML Multi-Doc**: `YamlMultiDocFormat` handles files with multiple YAML documents separated by `---`, supporting `ytt` text templating for dynamic variable injection into raw requests [pkg/input/formats/yaml/multidoc.go:17-100]().
*   **Offline HTTP**: The `offlinehttp.Request` protocol allows running matchers against pre-captured response bodies found in input files rather than making live network requests [pkg/protocols/offlinehttp/request.go:40-62]().

### Format Parsing Flow
```mermaid
graph TD
    Input["io.Reader (File/Stream)"]
    
    subgraph "Format_Parsers"
        Burp["burp.BurpFormat"]
        Yaml["yaml.YamlMultiDocFormat"]
        JSON["json.JSONFormat"]
    end
    
    subgraph "Data_Conversion"
        ParseRaw["types.ParseRawRequestWithURL"]
        ReqResp["types.RequestResponse"]
    end
    
    Input --> Burp
    Input --> Yaml
    Input --> JSON
    
    Burp --> ParseRaw
    Yaml --> ParseRaw
    JSON --> ParseRaw
    
    ParseRaw --> ReqResp
    ReqResp -->|Callback| SDK["nuclei.NucleiEngine"]
```

**Sources:** [pkg/input/formats/burp/burp.go:36-68](), [pkg/input/formats/yaml/multidoc.go:56-100](), [pkg/protocols/offlinehttp/request.go:40-62]()

---

## Custom Protocol Initialization

The SDK ensures that all protocol states are initialized globally before any execution starts. This is handled by `protocolinit.Init(e.opts)` within the engine's internal `init` method [lib/sdk_private.go:184-186]().

### Initialization Sequence
1.  **Dialers**: Sets up the `fastdialer` and network policies [lib/sdk_private.go:33]().
2.  **Client Pools**: Initializes the `httpclientpool` for connection reuse [lib/sdk_private.go:35]().
3.  **Interactsh**: Configures the OAST client with the provided `InteractshOpts` [lib/sdk_private.go:115-120]().

**Sources:** [lib/sdk_private.go:184-194](), [pkg/protocols/common/protocolinit/init.go:15-35]()

---

## DAST Server and Fuzzing API

Nuclei supports a DAST mode where external HTTP traffic is received for fuzzing. This is integrated into the SDK via `LoadTargetsWithHttpData`, which allows the engine to ingest complex request/response pairs from external tools [lib/sdk.go:191-202]().

### DAST Input Handling
When raw HTTP data is provided (e.g., from a Burp export), the `SimpleInputProvider` or a specialized `InputProvider` is used to feed these complex objects into the template executors [lib/sdk.go:17-18]().

### Flow Orchestration Extension
The `flow` package allows JavaScript-based orchestration of protocols. Extensions can interact with the `FlowExecutor` to evaluate variables after each protocol execution and merge them into the template context [pkg/tmplexec/flow/flow_internal.go:18-30]().

**Sources:** [lib/sdk.go:191-202](), [pkg/tmplexec/flow/flow_internal.go:18-60]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/types/resume.go](pkg/types/resume.go)

</details>



This document describes Nuclei's performance optimization architecture and systems. It covers rate limiting, concurrency control, connection pooling, caching strategies, host error management, and dynamic memory management.

For information about template processing and compilation, see [Template System](#3). For details on protocol execution, see [Protocol Handlers](#4).

---

## Performance Architecture Overview

Nuclei employs multiple optimization strategies to maximize scanning throughput while respecting resource constraints. The system dynamically adjusts resource usage based on memory availability and implements intelligent caching, pooling, and error handling to minimize wasted work.

### Performance Component Interaction
```mermaid
graph TB
    subgraph "Request Flow [pkg/protocols/http/request.go]"
        Input["Context Input"]
        RateLimit["Rate Limiter<br/>rateLimitTake()"]
        Execution["executeRequest()"]
    end
    
    subgraph "Optimization Layers"
        ConcControl["Concurrency Control<br/>Threads/BulkSize"]
        SPMHandler["SPM Handler<br/>NewNonBlockingSPMHandler"]
        MemGuard["Memory Guardian<br/>ActiveMemGuardian"]
        HostErrors["Host Error Cache<br/>HostErrorsCache"]
    end
    
    subgraph "Resource Pools [pkg/protocols/http/httpclientpool]"
        HTTPPool["HTTP Client Pool<br/>NewHTTPPool"]
        ConnStats["Connection Stats<br/>ConnectionStats"]
    end
    
    Input --> RateLimit
    RateLimit --> HostErrors
    HostErrors --> ConcControl
    ConcControl --> MemGuard
    ConcControl --> SPMHandler
    SPMHandler --> Execution
    Execution --> HTTPPool
    HTTPPool --> ConnStats
    
    MemGuard -.->|"Adjusts"| ConcControl
```

**Sources**: [pkg/protocols/http/request.go:74-89](), [pkg/protocols/http/httpclientpool/clientpool.go:42-59](), [pkg/core/executors.go:150-169](), [pkg/protocols/common/protocolstate/state.go:212-221]()

---

## Rate Limiting and Concurrency Control

### Global and Per-Host Rate Limiting

Nuclei implements a sophisticated rate limiting system that can operate globally or on a per-host basis. The `rateLimitTake` function determines which limiter to use based on the `PerHostRateLimit` option [pkg/protocols/http/request.go:75-88]().

- **Per-Host Rate Limiter**: If enabled, Nuclei retrieves or creates a limiter specific to the target hostname via `httpclientpool.GetPerHostRateLimiter` [pkg/protocols/http/request.go:78-83]().
- **Global Rate Limiter**: Fallback used for general throttling across the entire scan process [pkg/protocols/http/request.go:87]().

For details, see [Rate Limiting and Concurrency Control](#9.1).

**Sources**: [pkg/protocols/http/request.go:74-89](), [pkg/protocols/http/httpclientpool/clientpool.go:1-31]()

---

### SPM Handler (Stop-at-First-Match)

The `NonBlockingSPMHandler` (used within `executeRaceRequest`) implements efficient "stop at first match" logic, which is critical for performance in race condition testing and parallel HTTP execution. It uses an `atomic.Bool` to track matches across goroutines and triggers a context cancellation to stop pending requests [pkg/protocols/http/request.go:145-166]().

**Key Functions**:
- `FoundFirstMatch()`: Checks if the threshold has been reached [pkg/protocols/http/request.go:170]().
- `MatchCallback()`: Executes logic when a match is found and triggers the shutdown if `StopAtFirstMatch` is true [pkg/protocols/http/request.go:158-165]().

**Sources**: [pkg/protocols/http/request.go:140-181]()

---

## Client Pools and Connection Reuse

### Connection Tracking and Pooling

Nuclei maximizes performance by reusing underlying TCP connections. The `connTrackingTransport` wraps the standard `http.RoundTripper` to monitor connection lifecycle events via `httptrace.GotConn` [pkg/protocols/http/httpclientpool/clientpool.go:119-140]().

- **Connection Statistics**: The system tracks `New` vs `Reused` connections globally and per-host using `atomic.Int64` counters [pkg/protocols/http/httpclientpool/clientpool.go:43-52]().
- **Client Hashing**: HTTP clients are pooled based on their configuration hash (e.g., `Threads`, `MaxRedirects`, `RedirectFlow`) to ensure that templates with identical requirements share the same client instance [pkg/protocols/http/httpclientpool/clientpool.go:216-230]().

For details, see [Client Pools and Connection Reuse](#9.2).

**Sources**: [pkg/protocols/http/httpclientpool/clientpool.go:33-146](), [pkg/protocols/common/protocolstate/state.go:212-221]()

---

## Template and Response Caching

Nuclei caches various components to reduce I/O and CPU overhead:
- **Request Generation**: The `requestGenerator` manages the iteration of paths and payloads, ensuring efficient memory usage during large-scale execution [pkg/protocols/http/request.go:97-104]().
- **Resume Mechanism**: The `ResumeCfg` and `ResumeInfo` structs track scan progression per template and target index, allowing scans to pick up where they left off without redundant work [pkg/types/resume.go:23-36]().

For details, see [Template and Response Caching](#9.3).

**Sources**: [pkg/protocols/http/request.go:90-138](), [pkg/types/resume.go:1-149]()

---

## Host Error Caching and Resilience

The `HostErrorsCache` (part of `ExecutorOptions`) identifies and skips unresponsive targets to prevent the scanner from hanging on dead hosts [pkg/core/executors.go:150-169]().

**Resilience Features**:
- **Proactive Skipping**: Before executing a template on a target, the engine checks `HostErrorsCache.Check`. If a host is unresponsive, it generates a skip event rather than attempting a connection [pkg/core/executors.go:151-169]().
- **Execution-Wide State**: The `Dialers` instance maintained in `protocolstate` holds the `NetworkPolicy` and `Fastdialer`, ensuring that host exclusions and dialer-level optimizations are consistent across the scan [pkg/protocols/common/protocolstate/state.go:214-221]().

For details, see [Host Error Caching and Resilience](#9.4).

**Sources**: [pkg/core/executors.go:150-169](), [pkg/protocols/common/protocolstate/state.go:214-221]()

---

## Memory Management

### Memory Usage and Limits

Nuclei provides several levers to control memory consumption, particularly during high-concurrency scans.

**Optimization Strategies**:
- **Dynamic Worker Pools**: The `Engine` uses a `WorkPool` to manage concurrency across different protocol types (e.g., `Headless`, `Default`). It supports refreshing configuration at runtime to adjust worker counts [pkg/core/executors.go:51-60]().
- **Response Body Limits**: The `MaxBodyRead` constant limits the amount of data read from HTTP responses into memory (defaulting to 10MB) [pkg/protocols/http/request.go:62-63]().
- **Adaptive Concurrency**: Programmatic engine users can dynamically update `TemplateThreads` and `BulkSize` to react to system load, which is reflected in the engine's workpool via `wp.RefreshWithConfig` [examples/with_speed_control/main.go:82-93](), [pkg/core/execute_options.go:125]().

For details, see [Memory Management](#9.5).

**Sources**: [pkg/core/executors.go:51-60](), [pkg/protocols/http/request.go:61-67](), [examples/with_speed_control/main.go:82-93](), [pkg/core/execute_options.go:125]()

---

# Page: Rate Limiting and Concurrency Control

# Rate Limiting and Concurrency Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/types/resume.go](pkg/types/resume.go)

</details>



Nuclei implements a sophisticated performance management system that balances high-speed vulnerability scanning with target infrastructure stability. This system coordinates request frequency (rate limiting), execution parallelism (concurrency), and resource lifecycle management.

## Core Rate Limiting

Nuclei uses a global rate limiter to control the velocity of outgoing requests across all protocols and templates.

### Global Rate Limiter Implementation
The rate limiter is initialized during setup and shared via `ExecutorOptions` to all protocol executors. It supports both per-second and per-minute constraints. The underlying implementation is provided by `github.com/projectdiscovery/ratelimit` [go.mod:108]().

| Configuration Field | CLI Flag | Default | Description |
|---------------------|----------|---------|-------------|
| `RateLimit` | `-rl`, `-rate-limit` | 150 | Max requests to send per duration unit. |
| `RateLimitDuration` | `-rld`, `-rate-limit-duration` | 1s | The time window for the rate limit. |
| `RateLimitMinute` | `-rlm` | - | Requests per minute; auto-converts to `RateLimit` with 60s duration. |

### Per-Host Rate Limiting
In addition to the global limit, Nuclei supports per-host rate limiting. When enabled via the `PerHostRateLimit` option, the engine tracks and limits requests to individual hostnames independently.

- **Logic**: The `rateLimitTake` function in the HTTP protocol checks if `PerHostRateLimit` is enabled. If so, it attempts to retrieve a host-specific limiter via `httpclientpool.GetPerHostRateLimiter` [pkg/protocols/http/request.go:77-80]().
- **Stats Recording**: When per-host limiting is used, requests are recorded for PPS (packets per second) statistics via `httpclientpool.RecordPerHostRateLimitRequest` [pkg/protocols/http/request.go:82]().
- **Fallback**: If per-host limiting fails or the hostname is empty, it falls back to the global `request.options.RateLimitTake()` [pkg/protocols/http/request.go:85-88]().

Sources: [pkg/protocols/http/request.go:75-89](), [pkg/protocols/http/httpclientpool/clientpool.go:27]()

## Concurrency Control Architecture

Nuclei manages concurrency at multiple levels to optimize for different scan strategies.

### Concurrency Levels

| Level | Option | Default | Role |
|-------|--------|---------|------|
| **Template** | `TemplateThreads` | 25 | Number of templates to execute in parallel. |
| **Target (Bulk)**| `BulkSize` | 25 | Number of targets to analyze in parallel per template. |
| **Payload** | `PayloadConcurrency`| 25 | Parallelism for intruder-style payloads within one request. |
| **HTTP Threads** | `Threads` | 150 (max) | Number of concurrent threads for a single HTTP request block [pkg/protocols/http/http.go:118-124](). |

### WorkPool and Scan Strategies
The `Engine` manages execution via a `WorkPool` [pkg/core/executors.go:51-55](). Concurrency behavior changes based on the `ScanStrategy` [pkg/core/execute_options.go:94-99]():

1.  **Template Spray**: Iterates over templates, and for each template, executes against targets using a pool bounded by `BulkSize` [pkg/core/execute_options.go:108-145]().
2.  **Host Spray**: Iterates over targets first, executing all templates against a target in a pool bounded by `BulkSize` + `HeadlessBulkSize` [pkg/core/execute_options.go:148-168]().

### HTTP-Specific Concurrency
Within an HTTP request definition, the `threads` field enables connection pooling and parallel execution of requests generated from that specific template block [pkg/protocols/http/http.go:118-124]().

**Code Entity Space: HTTP Request Concurrency**
The following diagram shows how an `http.Request` manages its internal concurrency for generated requests.

```mermaid
graph TD
    subgraph "pkg/protocols/http"
        Request["Request Struct"]
        Generator["requestGenerator"]
        ExecRace["executeRaceRequest"]
    end

    subgraph "Concurrency Entities"
        Threads["Request.Threads (YAML field)"]
        MaxWorkers["defaultMaxWorkers (150)"]
        SPM["NonBlockingSPMHandler"]
    end

    Request -->|Initializes| Generator
    Request -->|Uses| Threads
    Request -->|Calls| ExecRace
    ExecRace -->|Initializes| SPM
    ExecRace -->|Bounded by| MaxWorkers
```
Sources: [pkg/protocols/http/http.go:118-124](), [pkg/protocols/http/request.go:56-60](), [pkg/protocols/http/request.go:140-150](), [pkg/core/executors.go:50-60]()

## Stop-At-First-Match (SPM) Handler

For high-concurrency requests (like Race Conditions or Parallel Fuzzing), Nuclei uses a specialized SPM handler to halt execution as soon as a vulnerability is confirmed or a stop condition is met.

### Implementation Logic
The `NonBlockingSPMHandler` is used in race condition execution to manage parallel attempts [pkg/protocols/http/request.go:146]().

- **Condition Check**: The handler checks `FoundFirstMatch()` or if the address is unresponsive before sending more requests [pkg/protocols/http/request.go:171-174]().
- **Match Callback**: The `MatchCallback` function ensures that the successful match logic is only executed once if `stop-at-first-match` is enabled [pkg/protocols/http/request.go:159-162]().
- **Triggering Stop**: If a match is found and `shouldStop` is true, `spmHandler.Trigger()` is called to stop all other running requests in the pool [pkg/protocols/http/request.go:163-166]().

Sources: [pkg/protocols/http/request.go:140-182](), [pkg/protocols/http/httputils/spm.go:14-20]()

## Connection Reuse and Statistics

Concurrency control is supplemented by tracking connection efficiency. Nuclei monitors how often TCP connections are reused versus created fresh.

- **Global Tracking**: `ConnectionStats` uses `atomic.Int64` to track `New` and `Reused` connections across the entire scan [pkg/protocols/http/httpclientpool/clientpool.go:43-46]().
- **Per-Host Tracking**: The `perHostConnStats` map provides a breakdown of connection reuse for specific targets [pkg/protocols/http/httpclientpool/clientpool.go:40-41]().
- **Instrumentation**: Tracking is implemented via `httptrace.ClientTrace` inside `connTrackingTransport` [pkg/protocols/http/httpclientpool/clientpool.go:119-139]().

**Code Entity Space: Connection Monitoring**

```mermaid
sequenceDiagram
    participant Proto as http.Request
    participant Pool as httpclientpool
    participant Trans as connTrackingTransport
    participant Stats as ConnectionStats

    Proto->>Pool: Request Execution
    Pool->>Trans: RoundTrip()
    Trans->>Trans: GotConn(info)
    alt info.Reused == true
        Trans->>Stats: Reused.Add(1)
    else
        Trans->>Stats: New.Add(1)
    end
    Trans->>Stats: recordHostConn(host, reused)
```
Sources: [pkg/protocols/http/httpclientpool/clientpool.go:63-77](), [pkg/protocols/http/httpclientpool/clientpool.go:119-139](), [pkg/protocols/http/request.go:76-89]()

## Dynamic Concurrency Adjustment

Nuclei supports dynamic adjustment of rate limits and concurrency parameters during runtime, which is particularly useful when integrated as a library or via the HTTP API.

- **Dynamic Rate Limit**: The `RateLimiter.SetLimit()` method allows changing the global rate at runtime [examples/with_speed_control/main.go:75-78]().
- **WorkPool Refresh**: The `WorkPool.RefreshWithConfig()` method is called during execution to apply updated concurrency settings (like `BulkSize` or `TemplateThreads`) without restarting the engine [pkg/core/execute_options.go:125](), [examples/with_speed_control/main.go:87-92]().
- **Payload Concurrency**: The number of threads for payload requests is dynamically calculated based on the updated `PayloadConcurrency` option [examples/with_speed_control/main.go:100-104]().

Sources: [pkg/core/execute_options.go:124-125](), [examples/with_speed_control/main.go:37-51](), [examples/with_speed_control/main.go:70-105]()

---

# Page: Client Pools and Connection Reuse

# Client Pools and Connection Reuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/external/customtemplates/github.go](pkg/external/customtemplates/github.go)
- [pkg/external/customtemplates/github_test.go](pkg/external/customtemplates/github_test.go)
- [pkg/js/libs/fs/fs.go](pkg/js/libs/fs/fs.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/dns/dnsclientpool/clientpool.go](pkg/protocols/dns/dnsclientpool/clientpool.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)

</details>



This document describes Nuclei's client pooling and connection reuse mechanisms for HTTP, DNS, and network protocols. These systems optimize network performance by reusing connections and sharing client instances across concurrent requests based on their configuration profiles.

For information about rate limiting and concurrency control, see [9.1 Rate Limiting and Concurrency Control](). For details about network configuration and dialer initialization, see [2.3 Protocol State and Shared Resources]().

## Architecture Overview

Nuclei implements protocol-specific client pools that share a common dialer infrastructure. The pooling strategy balances connection reuse with configuration flexibility, allowing different protocol requests to share clients when they use identical configurations (e.g., same timeout, redirect policy, or cookie settings).

Title: Client Pooling Architecture
```mermaid
graph TB
    subgraph "Execution Context"
        ExecutionID["Execution ID<br/>(options.ExecutionId)"]
    end
    
    subgraph "Shared Infrastructure (protocolstate)"
        Dialers["protocolstate.Dialers"]
        Fastdialer["Fastdialer<br/>(TCP/UDP/TLS)"]
        HTTPClientPool["HTTPClientPool<br/>(NewHTTPPool)"]
        NetworkPolicy["NetworkPolicy"]
    end
    
    subgraph "HTTP Protocol"
        HTTPRequest["http.Request"]
        HTTPConfig["httpclientpool.Configuration"]
        HTTPConnConfig["httpclientpool.ConnectionConfiguration"]
        RetryableClient["retryablehttp.Client"]
    end
    
    ExecutionID --> Dialers
    Dialers --> Fastdialer
    Dialers --> HTTPClientPool
    Dialers --> NetworkPolicy
    
    HTTPRequest --> HTTPConfig
    HTTPConfig --> HTTPConnConfig
    HTTPConfig --> |"Get(options, config)"| HTTPClientPool
    HTTPClientPool --> |"reuse or create"| RetryableClient
    RetryableClient --> Fastdialer
```
**Sources:** [pkg/protocols/common/protocolstate/state.go:23-45](), [pkg/protocols/http/httpclientpool/clientpool.go:181-213](), [pkg/protocols/http/httpclientpool/clientpool.go:33-40](), [pkg/protocols/common/protocolstate/state.go:212-212]()

## Protocol State and Dialers

The `protocolstate` package manages a global registry of `Dialers` instances, indexed by an `ExecutionId`. This ensures that multiple concurrent scans (e.g., in SDK mode) maintain isolated network resources while sharing them within a single scan context.

### Dialers Structure

Title: Dialers Entity Relationship
```mermaid
classDiagram
    class Dialers {
        +Fastdialer *fastdialer.Dialer
        +NetworkPolicy *networkpolicy.NetworkPolicy
        +HTTPClientPool *HTTPPool
        +LocalFileAccessAllowed bool
        +RestrictLocalNetworkAccess bool
        +ExcludeTargets []string
    }
    
    class HTTPPool {
        +GetClient(key string) (*retryablehttp.Client, bool)
        +GetOrCreateClient(clientKey, transportKey, createTransport, createClient)
    }
    
    Dialers --> HTTPPool : HTTPClientPool
    Dialers --> "fastdialer.Dialer" : Fastdialer
```

The `Dialers` instance is initialized via `protocolstate.Init` [pkg/protocols/common/protocolstate/state.go:57-87](). It configures the underlying `fastdialer` with timeouts, keep-alive settings, and network policies (deny lists for local network access) [pkg/protocols/common/protocolstate/state.go:90-114]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:214-221](), [pkg/protocols/common/protocolstate/dialers.go:12-24]()

## HTTP Client Pool

The HTTP client pool manages `retryablehttp.Client` instances. It uses a hashing mechanism to ensure that requests with different requirements (like custom redirects or timeouts) get appropriate clients without creating redundant ones.

### Configuration-Based Pooling

The `httpclientpool.Configuration` struct defines the parameters that trigger a unique client in the pool. A hash is generated from the following fields to identify unique client profiles [pkg/protocols/http/httpclientpool/clientpool.go:216-240]():

| Configuration Parameter | Type | Description |
|------------------------|------|-------------|
| `Threads` | int | Concurrency for the client |
| `MaxRedirects` | int | Max hops to follow |
| `NoTimeout` | bool | Disables default timeouts |
| `DisableCookie` | bool | Disables cookiejar persistence |
| `RedirectFlow` | RedirectFlow | Defines redirect logic (e.g., `FollowAll`) |
| `CustomMaxTimeout` | Duration | Overrides global timeout for fuzzing |

### Connection Reuse and Tracking

Nuclei enables connection reuse by default to minimize handshake overhead. It tracks connection reuse statistics globally and per-host using `httptrace` via the `connTrackingTransport` wrapper [pkg/protocols/http/httpclientpool/clientpool.go:119-139]().

* **ConnectionStats**: Tracks `New` and `Reused` connection counts via `atomic.Int64` counters [pkg/protocols/http/httpclientpool/clientpool.go:43-52]().
* **Automatic Eviction**: Per-host HTTP clients and transports are evicted after 90 seconds of inactivity (checked lazily every 30 seconds) to clean up resources promptly [pkg/protocols/common/protocolstate/state.go:208-212]().
* **Transport Sharing**: The pool distinguishes between the `retryablehttp.Client` (client-level config) and the `http.RoundTripper` (connection-level config). This allows multiple clients to share a single connection-reusing transport [pkg/protocols/http/httpclientpool/clientpool.go:141-146]().

### Cookie Jar Management

The pool supports thread-safe cookie management via `ConnectionConfiguration`.
* `SetCookieJar` and `GetCookieJar` use a `sync.RWMutex` to prevent races during concurrent request execution [pkg/protocols/http/httpclientpool/clientpool.go:159-178]().

**Sources:** [pkg/protocols/http/httpclientpool/clientpool.go:33-77](), [pkg/protocols/common/protocolstate/state.go:208-212]()

## DNS Client Pool

DNS clients are pooled in `pkg/protocols/dns/dnsclientpool` to manage resolvers and retries efficiently.

* **Default Resolvers**: Uses a hardcoded list of trusted resolvers (Cloudflare, Google) unless `InternalResolversList` is provided in options [pkg/protocols/dns/dnsclientpool/clientpool.go:22-27]().
* **Client Caching**: DNS clients are cached in a `SyncLockMap` using a hash of the `Configuration` (retries, per-request resolvers, and proxy) [pkg/protocols/dns/dnsclientpool/clientpool.go:69-79]().
* **Initialization**: The `Init` function creates a `normalClient` with default settings that is shared when no custom DNS configuration is required [pkg/protocols/dns/dnsclientpool/clientpool.go:30-50]().

**Sources:** [pkg/protocols/dns/dnsclientpool/clientpool.go:14-19](), [pkg/protocols/dns/dnsclientpool/clientpool.go:82-108]()

## Connection Reuse Metrics

Nuclei provides visibility into how effectively connections are being reused through the `ConnectionStats` system.

| Function | Description |
|----------|-------------|
| `GetConnectionStats()` | Returns global counts of new and reused connections [pkg/protocols/http/httpclientpool/clientpool.go:100-102](). |
| `GetPerHostConnectionStats()` | Returns a snapshot of reuse metrics broken down by normalized host [pkg/protocols/http/httpclientpool/clientpool.go:80-91](). |
| `ResetConnectionStats()` | Clears all counters, typically used between SDK-based scan runs [pkg/protocols/http/httpclientpool/clientpool.go:107-114](). |

**Sources:** [pkg/protocols/http/httpclientpool/clientpool.go:33-59]()

## Initialization and Cleanup

The `protocolinit` package orchestrates the setup of all protocol-specific pools.

Title: Protocol Initialization Flow
```mermaid
graph LR
    Main["Main/Runner"] --> Init["protocolinit.Init(options)"]
    Init --> State["protocolstate.Init"]
    Init --> DNS["dnsclientpool.Init"]
    Init --> Signer["signerpool.Init"]
    Init --> Network["networkclientpool.Init"]
    
    State --> HTTPPool["NewHTTPPool(90s, 30s)"]
    State --> Fastdialer["fastdialer.NewDialer"]
```

* **Global Initialization**: `protocolinit.Init` ensures that `protocolstate`, `dnsclientpool`, `signerpool`, and `networkclientpool` are ready before template execution starts [pkg/protocols/common/protocolinit/init.go:15-35]().
* **Resource Cleanup**: `protocolstate.Close(executionId)` is used to shut down the `Fastdialer` and clean up associated resources for a specific execution [pkg/protocols/common/protocolinit/init.go:37-39]().

**Sources:** [pkg/protocols/common/protocolinit/init.go:1-39](), [pkg/protocols/common/protocolstate/state.go:57-87]()

---

# Page: Template and Response Caching

# Template and Response Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tests/functional/testdata/testcases.txt](internal/tests/functional/testdata/testcases.txt)
- [pkg/catalog/index/filter.go](pkg/catalog/index/filter.go)
- [pkg/catalog/index/filter_bench_test.go](pkg/catalog/index/filter_bench_test.go)
- [pkg/catalog/index/filter_test.go](pkg/catalog/index/filter_test.go)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/templates/clone.go](pkg/templates/clone.go)
- [pkg/templates/clone_test.go](pkg/templates/clone_test.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_bench_test.go](pkg/templates/compile_bench_test.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)

</details>



Template and response caching is a critical performance optimization in Nuclei that avoids redundant file I/O, unmarshalling, and compilation operations. The system uses a two-level cache architecture to store both lightweight parsed template structures and fully compiled executors ready for scanning.

## Overview

Nuclei implements two distinct caches within the `Parser` struct to manage the template lifecycle:

1.  **Parsed Templates Cache** (`parsedTemplatesCache`): Stores clean `Template` structures immediately after YAML/JSON unmarshalling but before protocol-specific compilation. [pkg/templates/parser.go:24-27]()
2.  **Compiled Templates Cache** (`compiledTemplatesCache`): Stores fully compiled templates, including their protocol executors and pre-processed requests, ready for immediate execution. [pkg/templates/parser.go:29-33]()

This two-level approach balances memory usage with performance. The parsed cache is lightweight and used for validation and filtering, while the compiled cache eliminates expensive compilation logic at the cost of higher memory consumption.

**Cache Architecture and Data Flow**

```mermaid
flowchart TD
    Request["Template Load Request<br/>(templatePath)"] --> CheckCompiled{"Check<br/>compiledTemplatesCache"}
    
    CheckCompiled -->|"Hit"| CopyTemplate["Shallow Copy Template Struct<br/>UpdateOptions() per Request"]
    CopyTemplate --> ReturnCached["Return Cached Template"]
    
    CheckCompiled -->|"Miss"| CheckParsed{"Check<br/>parsedTemplatesCache"}
    
    CheckParsed -->|"Hit"| UseCachedParsed["Return Cached Struct"]
    CheckParsed -->|"Miss"| ReadFile["utils.ReaderFromPathOrURL()<br/>Read from Disk/URL"]
    
    ReadFile --> PreProcess["yamlutil.PreProcess()<br/>Handle !include etc."]
    PreProcess --> Unmarshal["Unmarshal (Strict by Default)"]
    Unmarshal --> StoreParsed["Store in parsedTemplatesCache"]
    
    UseCachedParsed --> Compile["Compile Protocol Requests<br/>Create Executer"]
    StoreParsed --> Compile
    
    Compile --> StoreCompiled["Store in compiledTemplatesCache"]
    StoreCompiled --> ReturnNew["Return New Template"]
```

Sources:
- [pkg/templates/parser.go:20-36]()
- [pkg/templates/compile.go:107-173]()
- [pkg/templates/compile.go:205-230]()

## Parser Structure and Cache Initialization

The `Parser` struct manages the cache state and provides thread-safe access. It is defined in `pkg/templates/parser.go`.

### Code Entity Space: Parser

```mermaid
classDiagram
    class Parser {
        +bool ShouldValidate
        +bool NoStrictSyntax
        -Cache parsedTemplatesCache
        -Cache compiledTemplatesCache
        -sync.Mutex
        +NewParser() Parser
        +ParseTemplate(string, Catalog) any
        +LoadTemplate(string, any, []string, Catalog) bool
        +Purge()
    }
    
    class Cache {
        +items sync.Map
        +Has(string) (any, []byte, error)
        +Store(string, any, []byte, error)
        +StoreWithoutRaw(string, any, error)
        +Purge()
    }
    
    Parser *-- Cache : parsedTemplatesCache
    Parser *-- Cache : compiledTemplatesCache
```

The `Parser` can be initialized to share caches between instances, which is useful for concurrent engines:

| Function | Purpose |
| :--- | :--- |
| `NewParser()` | Initializes a fresh instance with empty parsed and compiled caches. [pkg/templates/parser.go:38-45]() |
| `NewParserWithParsedCache(cache)` | Allows sharing an existing `parsedTemplatesCache` while maintaining a local `compiledTemplatesCache`. [pkg/templates/parser.go:47-52]() |
| `Purge()` | Clears both caches to free memory when the parser is no longer needed. [pkg/templates/parser.go:58-63]() |

Sources:
- [pkg/templates/parser.go:20-52]()
- [pkg/templates/parser.go:58-63]()

## Parsed Templates Cache

The `parsedTemplatesCache` stores the result of the initial unmarshalling. This stage is format-aware, supporting both YAML and JSON.

### Loading and Preprocessing
When `ParseTemplate` is called, it first checks the cache. [pkg/templates/parser.go:139-142](). If a miss occurs, it retrieves the template via `utils.ReaderFromPathOrURL`. [pkg/templates/parser.go:144-147](). For YAML files, it applies `yamlutil.PreProcess` to handle template-level logic like dynamic includes before unmarshalling into the `Template` struct. [pkg/templates/parser.go:161-168]()

### Strict Syntax Validation
By default, the parser uses strict unmarshalling to catch unknown fields or typos. This behavior can be disabled via the `NoStrictSyntax` flag (mapped to the `-no-strict-syntax` CLI flag). [pkg/templates/parser.go:172-187]()

Sources:
- [pkg/templates/parser.go:138-199]()
- [pkg/templates/parser_test.go:126-163]()

## Compiled Templates Cache

The `compiledTemplatesCache` stores templates that have already passed through the compilation phase (`verifyAndCompileTemplate`). A compiled template includes initialized protocol executors (e.g., `http.Request`, `dns.Request`). [pkg/templates/parser.go:29-33]()

### Retrieval and Option Updating
When a template is retrieved from the compiled cache in `Parse`, a shallow copy is created. The system then applies new engine options and calls `updateRequestOptions` to refresh the options for all protocol requests (DNS, HTTP, Network, etc.) without full recompilation. [pkg/templates/compile.go:209-230]()

```mermaid
sequenceDiagram
    participant C as Caller
    participant P as Parser
    participant CC as compiledTemplatesCache
    
    C->>P: Parse(filePath, preprocessor, options)
    P->>CC: Has(filePath)
    CC-->>P: *Template (Cached)
    
    Note over P: Shallow Copy Template Struct
    P->>P: Update Template.Options
    P->>P: updateRequestOptions(tplCopy)
    
    loop For each Request Type
        P->>P: Request.UpdateOptions(template.Options)
    end
    
    P-->>C: Return Updated Template
```

Sources:
- [pkg/templates/compile.go:52-104]()
- [pkg/templates/compile.go:205-230]()

## Metadata Index Caching

Nuclei uses a metadata-based filtering system to decide which templates to load without parsing every file. The `Store` struct in `pkg/catalog/loader/loader.go` manages a `metadataIndex`. [pkg/catalog/loader/loader.go:99-100]()

### Index Loading and Filtering
The loader attempts to load a pre-computed index from disk (`loadTemplatesIndex`). [pkg/catalog/loader/loader.go:181](). The `Filter` struct in `pkg/catalog/index/filter.go` optimizes matching by compiling inclusion and exclusion patterns into fast lookup maps and glob patterns. [pkg/catalog/index/filter.go:188-210]()

### Template Verification Callback
The `metadataIndex` is also used to provide a `TemplateVerificationCallback` to executors, allowing them to verify template integrity (signatures) during the loading process. [pkg/catalog/loader/loader.go:185-189]()

Sources:
- [pkg/catalog/loader/loader.go:178-200]()
- [pkg/catalog/index/filter.go:188-210]()

## Project File Caching

The `ExecutorOptions` struct contains a `ProjectFile` field, which acts as a persistent request/response cache for the scanning session. [pkg/templates/compile_test.go:55]()

- **Purpose**: It allows Nuclei to skip duplicate requests across different templates targeting the same endpoint.
- **Implementation**: When configured, the engine checks the project file for previous results before initiating network I/O, significantly reducing traffic for large-scale scans.

Sources:
- [pkg/templates/compile_test.go:51-61]()

## Performance Summary

| Feature | Level | Benefit |
| :--- | :--- | :--- |
| `parsedTemplatesCache` | Memory/CPU | Avoids redundant Disk I/O and unmarshalling. |
| `compiledTemplatesCache` | CPU | Avoids expensive protocol compilation and regex/DSL pre-computation. |
| `updateRequestOptions` | CPU | Reuses compiled logic while allowing per-scan option updates. |
| `metadataIndex` | Disk/CPU | Fast template discovery and filtering without full parsing. |
| `ProjectFile` | Network | Prevents redundant network requests for identical targets. |

Sources:
- [pkg/templates/parser.go:24-33]()
- [pkg/templates/compile.go:52-104]()
- [pkg/catalog/loader/loader.go:178-200]()

---

# Page: Host Error Caching and Resilience

# Host Error Caching and Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/core/workflow_execute.go](pkg/core/workflow_execute.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache.go](pkg/protocols/common/hosterrorscache/hosterrorscache.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go](pkg/protocols/common/hosterrorscache/hosterrorscache_test.go)
- [pkg/protocols/file/request.go](pkg/protocols/file/request.go)
- [pkg/protocols/http/request_test.go](pkg/protocols/http/request_test.go)
- [pkg/templates/cluster.go](pkg/templates/cluster.go)
- [pkg/templates/cluster_test.go](pkg/templates/cluster_test.go)
- [pkg/utils/monitor/monitor.go](pkg/utils/monitor/monitor.go)
- [pkg/utils/monitor/monitor_test.go](pkg/utils/monitor/monitor_test.go)
- [pkg/workflows/workflows.go](pkg/workflows/workflows.go)

</details>



## Purpose and Scope

The Host Error Caching and Resilience system in Nuclei provides automatic detection and handling of unresponsive or problematic target hosts. This system tracks errors on a per-host basis using the `HostErrorsCache` and automatically skips hosts that exceed error thresholds. This improves scan efficiency by preventing the engine from wasting resources on targets that are consistently failing or timing out. Additionally, Nuclei incorporates stack monitoring to detect and handle stuck scanner processes.

---

## Architecture and Core Entities

The host error caching system is implemented in the `hosterrorscache` package and integrated into the core execution engine. It acts as a gatekeeper during target iteration and a feedback collector during request execution.

### Key Components

| Component | Role | Location |
|-----------|------|----------|
| `CacheInterface` | Defines the API for host error tracking and checking. | [pkg/protocols/common/hosterrorscache/hosterrorscache.go:21-31]() |
| `Cache` | The primary implementation using an LRU-based `gcache` (ARC policy). | [pkg/protocols/common/hosterrorscache/hosterrorscache.go:42-47]() |
| `cacheItem` | Stores error counts and permanent failure status for a specific host using atomic counters. | [pkg/protocols/common/hosterrorscache/hosterrorscache.go:49-55]() |
| `Agent` | A stack monitor that detects hanging goroutines and dumps stack traces. | [pkg/utils/monitor/monitor.go:24-32]() |

### Code Entity Relationship Diagram

This diagram bridges the functional logic to specific code entities and methods used for host resilience.

```mermaid
flowchart TD
    subgraph "Execution Engine"
        Engine["Engine (pkg/core)"]
        Workflow["executeWorkflow"]
        Executor["Protocol Executor (HTTP/DNS/etc)"]
    end

    subgraph "Host Error Cache (pkg/protocols/common/hosterrorscache)"
        HEC["Cache Struct"]
        CheckMethod["Check(proto, ctx)"]
        MarkMethod["MarkFailedOrRemove(proto, ctx, err)"]
        Normalize["NormalizeCacheValue(value)"]
        GCache["gcache.Cache[string, *cacheItem]"]
    end

    subgraph "Data Entities"
        CI["cacheItem"]
        ErrCounter["atomic.Int32 (errors)"]
        PermFlag["isPermanentErr (bool)"]
    end

    Workflow -- "Reports Results" --> MarkMethod
    Executor -- "Pre-check Host" --> CheckMethod
    Executor -- "Report Failure" --> MarkMethod
    CheckMethod -- "Lookup" --> GCache
    MarkMethod -- "Update" --> GCache
    GCache -- "Contains" --> CI
    CI -- "Tracks" --> ErrCounter
    CI -- "Tracks" --> PermFlag
    
    HEC -- "Key Generation" --> Normalize
```

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:42-68](), [pkg/core/workflow_execute.go:97-99]()

---

## Host Error Tracking Logic

Nuclei tracks host health by normalizing target identifiers and maintaining an error counter. If a host reaches the `MaxHostError` threshold, it is flagged as unresponsive.

### Normalization and Key Generation
To ensure consistency across different protocols (e.g., HTTP vs. TCP), the cache normalizes host strings. For example, `http://example.com` and `example.com:80` are mapped to the same cache key. If a port is missing, it defaults to `443` for HTTPS and `80` for HTTP.

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:88-117]()

### The Error Lifecycle

The following diagram illustrates how a host moves from "Healthy" to "Unresponsive" based on execution results.

```mermaid
sequenceDiagram
    participant E as Protocol Executor
    participant C as HostErrorsCache
    participant I as cacheItem (Per Host)

    E->>C: Check(proto, target)
    C-->>E: false (Host OK)
    
    E->>E: Execute Template Request
    Note right of E: Request Fails (e.g. i/o timeout)
    
    E->>C: MarkFailedOrRemove(proto, target, err)
    C->>C: Get/Create cacheItem
    C->>I: errors.Add(1)
    
    alt errors >= MaxHostError
        I->>I: sync.Once (Log "Skipped Host")
    end

    Note over E, C: Subsequent Request for same Host
    E->>C: Check(proto, target)
    C->>I: errors.Load()
    C-->>E: true (Host Unresponsive)
    E->>E: Skip Template Execution
```

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:129-155](), [pkg/protocols/common/hosterrorscache/hosterrorscache.go:175-213]()

---

## Resilience Mechanisms

### Permanent Error Detection
Certain errors are considered "permanent" (e.g., DNS resolution failure for a non-existent domain). When `IsPermanentErr` returns true, the cache marks the host as permanently unresponsive immediately, bypassing the standard error threshold.

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:140-145](), [pkg/protocols/common/hosterrorscache/hosterrorscache.go:230-258]()

### Dynamic Recovery
Nuclei employs a "MarkFailedOrRemove" strategy. If a request succeeds (error is `nil`), the host is removed from the cache entirely. This resets the error count, allowing for recovery if a host was experiencing transient network issues. This approach prevents a host from being permanently banned due to non-consecutive intermittent failures.

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:188-213](), [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go:107-120]()

### Stack Monitor for Stuck Processes
Nuclei includes a `monitor` package to detect hanging scanner processes. The `Agent` tracks the number of running goroutines and their stack traces. If the goroutine count remains static and the stack traces are identical across several iterations (defaulting to 6), the monitor triggers a diagnostic dump.

*   **Iteration Check**: Compares current goroutine count against the last iteration [pkg/utils/monitor/monitor.go:74-81]().
*   **Stack Comparison**: If stuck, it generates a stack trace using `runtime.Stack` and compares it to the previous state [pkg/utils/monitor/monitor.go:90-98]().
*   **Bail Out**: If the process is confirmed stuck, it writes a `.dump` file and exits the process forcefully [pkg/utils/monitor/monitor.go:100-117]().

**Sources:** [pkg/utils/monitor/monitor.go:34-119]()

---

## Integration with Workflows and Clustering

### Workflow Error Propagation
During workflow execution, each step reports its result back to the `HostErrorsCache`. If a workflow template fails, `MarkFailedOrRemove` is called to update the host's status, potentially causing subsequent steps for that host to be skipped.

**Sources:** [pkg/core/workflow_execute.go:97-99]()

### Clustering and Error Handling
When templates are clustered to save network resources, the `ClusterExecuter` manages the combined execution. If the clustered request fails, the error state is reflected for the target, impacting the cache for all templates within that cluster.

**Sources:** [pkg/templates/cluster.go:178-183](), [pkg/templates/cluster.go:149-157]()

---

## Configuration and Statistics

### Threshold Configuration
The behavior of the cache is governed by the `MaxHostError` value and the `MaxHostsCount` (defaulting to 10,000). Users can also specify custom error strings to track via the `TrackError` slice, allowing the cache to trigger on specific error patterns found in logs or responses.

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:57-68]()

### Debugging Host Errors
If the `DebugArgHostErrorStats` argument is enabled, Nuclei will log a summary of all failed hosts and their total error counts upon closing the cache, providing visibility into which targets were the most problematic during a scan.

**Sources:** [pkg/protocols/common/hosterrorscache/hosterrorscache.go:76-84]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protocols/common/protocolstate/memguardian.go](pkg/protocols/common/protocolstate/memguardian.go)
- [pkg/protocols/common/protocolstate/memguardian_test.go](pkg/protocols/common/protocolstate/memguardian_test.go)
- [pkg/utils/monitor/monitor.go](pkg/utils/monitor/monitor.go)
- [pkg/utils/monitor/monitor_test.go](pkg/utils/monitor/monitor_test.go)

</details>



This document describes Nuclei's memory management system, which provides dynamic resource control during scan execution. The system monitors memory usage and automatically adjusts concurrency levels and buffer allocations to prevent out-of-memory (OOM) conditions during large-scale vulnerability scans.

For general performance optimization strategies, see **9. Performance and Optimization**. For rate limiting and concurrency control, see **9.1 Rate Limiting and Concurrency Control**.

---

## Overview

Nuclei implements an active memory management system called **Memory Guardian** (`ActiveMemGuardian`) that continuously monitors system memory and dynamically adjusts resource allocations. The system operates at two levels:

| Level | Adjustments | Scope |
|-------|-------------|-------|
| **Thread Control** | Reduces concurrent request threads | Per-protocol execution |
| **Buffer Management** | Shrinks byte buffer pool size | Global HTTP buffer allocation |

The memory guardian runs as a background goroutine that polls memory status at regular intervals and triggers resource adjustments when memory pressure is detected.

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:1-120]()

---

## Memory Guardian Architecture

The Memory Guardian is implemented as a singleton that integrates with the `protocolstate` package. It uses the `github.com/projectdiscovery/utils/memguardian` library for low-level memory monitoring.

### Memory Guardian Flow

```mermaid
graph TB
    subgraph "Initialization"
        StartGuardian["StartActiveMemGuardian(ctx)"]
    end
    
    subgraph "Memory Guardian Loop"
        Ticker["time.Ticker<br/>(memguardian.DefaultInterval)"]
        CheckMemory["IsLowOnMemory()<br/>checks memguardian.Warning"]
        GuardBuffers["GlobalGuardBytesBufferAlloc()"]
        RestoreBuffers["GlobalRestoreBytesBufferAlloc()"]
    end
    
    subgraph "Memory Status"
        MemGuardian["memguardian.DefaultMemGuardian"]
        WarningFlag["Warning.Load() bool"]
    end
    
    subgraph "Resource Adjustments"
        ThreadReduction["GuardThreadsOrDefault()<br/>Reduce to 1/5 of current"]
        BufferReduction["httputil.ChangePoolSize()<br/>Reduce to MaxBytesBufferAllocOnLowMemory"]
        BufferRestore["httputil.ChangePoolSize()<br/>Restore to DefaultBufferSize"]
    end
    
    StartGuardian --> Ticker
    
    Ticker -->|Every interval| CheckMemory
    CheckMemory --> MemGuardian
    MemGuardian --> WarningFlag
    
    WarningFlag -->|true| GuardBuffers
    WarningFlag -->|false| RestoreBuffers
    
    GuardBuffers --> BufferReduction
    RestoreBuffers --> BufferRestore
    
    CheckMemory -.->|Used by protocols| ThreadReduction
```

**Lifecycle Management:**

- **Started:** Via `StartActiveMemGuardian(ctx)` which initializes a ticker and a background goroutine [pkg/protocols/common/protocolstate/memguardian.go:22-50]().
- **Stopped:** Via `StopActiveMemGuardian()` which cancels the internal context and stops the ticker [pkg/protocols/common/protocolstate/memguardian.go:52-68]().
- **Ticker Interval:** Uses `memguardian.DefaultInterval` from the external utility library [pkg/protocols/common/protocolstate/memguardian.go:29]().

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:22-68]()

---

## Memory Detection and Thresholds

The memory detection mechanism relies on the external `memguardian.DefaultMemGuardian` singleton, which monitors system memory statistics.

### Low Memory Detection Logic

```mermaid
graph LR
    IsLowOnMemory["IsLowOnMemory()"]
    DefaultGuardian["memguardian.DefaultMemGuardian"]
    WarningLoad["Warning.Load()"]
    Result["return bool"]
    
    IsLowOnMemory --> DefaultGuardian
    DefaultGuardian -->|non-nil| WarningLoad
    DefaultGuardian -->|nil| ReturnFalse["return false"]
    WarningLoad -->|true| ReturnTrue["return true"]
    WarningLoad -->|false| ReturnFalse
```

**Implementation:** [pkg/protocols/common/protocolstate/memguardian.go:70-75]()

The `IsLowOnMemory()` function provides a simple boolean check used by executors to determine if they should scale back operations:

```go
func IsLowOnMemory() bool {
	if memguardian.DefaultMemGuardian != nil && memguardian.DefaultMemGuardian.Warning.Load() {
		return true
	}
	return false
}
```

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:70-75]()

---

## Dynamic Thread Reduction

When low memory is detected during execution, Nuclei reduces the number of concurrent threads to decrease memory pressure. 

### Thread Guard Function

The `GuardThreadsOrDefault()` function calculates the reduced thread count based on either an environment variable or a calculated fraction:

| Configuration | Reduced Threads |
|---------------|-----------------|
| `MEMGUARDIAN_THREADS` > 0 | Returns `MaxThreadsOnLowMemory` value |
| `MEMGUARDIAN_THREADS` == 0 | Returns `current / 5` (minimum 1) |

**Implementation:** [pkg/protocols/common/protocolstate/memguardian.go:78-89]()

```go
func GuardThreadsOrDefault(current int) int {
	if MaxThreadsOnLowMemory > 0 {
		return MaxThreadsOnLowMemory
	}

	fraction := int(current / 5)
	if fraction > 0 {
		return fraction
	}

	return 1
}
```

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:78-89]()

---

## Buffer Pool Management

Nuclei uses pooled byte buffers for network response processing to avoid repeated allocations. The Memory Guardian dynamically adjusts the buffer pool size (the maximum size of a buffer that can be returned to the pool) based on memory availability.

### Buffer Size Adjustment

**GlobalGuardBytesBufferAlloc:** [pkg/protocols/common/protocolstate/memguardian.go:92-106]()

This function reduces the buffer pool size to `MaxBytesBufferAllocOnLowMemory` if memory is low. It uses `muGlobalChange.TryLock()` to ensure thread safety without blocking the monitoring loop.

```go
func GlobalGuardBytesBufferAlloc() error {
	if !muGlobalChange.TryLock() {
		return nil
	}
	defer muGlobalChange.Unlock()

	// if current capacity was not reduced decrease it
	if MaxBytesBufferAllocOnLowMemory > 0 && httputil.DefaultBufferSize == httputil.GetPoolSize() {
		gologger.Debug().Msgf("reducing bytes.buffer pool size to: %d", MaxBytesBufferAllocOnLowMemory)
		delta := httputil.GetPoolSize() - int64(MaxBytesBufferAllocOnLowMemory)
		return httputil.ChangePoolSize(-delta)
	}

	return nil
}
```

**GlobalRestoreBytesBufferAlloc:** [pkg/protocols/common/protocolstate/memguardian.go:109-120]()

This function restores the buffer pool to its `DefaultBufferSize` once memory pressure is relieved.

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:92-120]()

---

## Stuck Process Monitoring

Nuclei includes a `monitor` package designed to detect hanging scanner processes by tracking goroutine activity and stack traces.

### Stack Monitor Architecture

```mermaid
graph TD
    subgraph "monitor.Agent"
        Start["Start(interval)"]
        Run["run() Loop"]
        Worker["monitorWorker()"]
    end

    subgraph "Detection Logic"
        CheckCount["runtime.NumGoroutine()"]
        IterationCount["currentIteration++"]
        CompareStack["compareStringSliceEqual()"]
    end

    subgraph "Action"
        DumpStack["os.WriteFile(.dump)"]
        Callbacks["Execute Callbacks"]
        Exit["os.Exit(1)"]
    end

    Start --> Run
    Run -->|Ticker| Worker
    Worker --> CheckCount
    CheckCount -->|Same Count| IterationCount
    IterationCount -->|defaultMonitorIteration| CompareStack
    CompareStack -->|Equal| DumpStack
    DumpStack --> Callbacks
    Callbacks --> Exit
```

**Key Components:**
- **Agent:** The monitoring agent that tracks `goroutineCount` and `currentIteration` [pkg/utils/monitor/monitor.go:24-32]().
- **monitorWorker:** Compares current goroutine count against the previous check. If the count remains identical for `defaultMonitorIteration` (6) intervals, it performs a deep stack trace comparison [pkg/utils/monitor/monitor.go:73-119]().
- **Stack Comparison:** Uses `gostackparse` to extract function names and states from the stack trace to determine if the program is truly stuck [pkg/utils/monitor/monitor.go:132-149]().
- **Automatic Exit:** If a hang is confirmed, the agent writes a `.dump` file containing the stack trace and calls `os.Exit(1)` [pkg/utils/monitor/monitor.go:101-117]().

**Sources:** [pkg/utils/monitor/monitor.go:1-170]()

---

## Configuration and Environment Variables

The Memory Guardian is configured via environment variables that allow fine-tuning of its aggressive reduction strategies.

| Variable | Code Symbol | Purpose |
|----------|-------------|---------|
| `MEMGUARDIAN_THREADS` | `MaxThreadsOnLowMemory` | Fixed thread count to use when memory is low [pkg/protocols/common/protocolstate/memguardian.go:15]() |
| `MEMGUARDIAN_ALLOC` | `MaxBytesBufferAllocOnLowMemory` | Maximum buffer size allowed in pool during low memory [pkg/protocols/common/protocolstate/memguardian.go:16]() |

**Sources:** [pkg/protocols/common/protocolstate/memguardian.go:14-20]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/fuzz/execute.go](pkg/fuzz/execute.go)
- [pkg/fuzz/fuzz.go](pkg/fuzz/fuzz.go)
- [pkg/fuzz/fuzz_test.go](pkg/fuzz/fuzz_test.go)
- [pkg/fuzz/parts.go](pkg/fuzz/parts.go)
- [pkg/fuzz/parts_frequency_test.go](pkg/fuzz/parts_frequency_test.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector.go](pkg/protocols/common/honeypotdetector/honeypotdetector.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector_test.go](pkg/protocols/common/honeypotdetector/honeypotdetector_test.go)
- [pkg/protocols/common/interactsh/const.go](pkg/protocols/common/interactsh/const.go)
- [pkg/protocols/common/interactsh/interactsh.go](pkg/protocols/common/interactsh/interactsh.go)
- [pkg/protocols/common/interactsh/interactsh_test.go](pkg/protocols/common/interactsh/interactsh_test.go)
- [pkg/protocols/http/request_fuzz.go](pkg/protocols/http/request_fuzz.go)

</details>



Nuclei includes advanced capabilities that extend beyond basic template execution to enable complex vulnerability detection scenarios. These features provide out-of-band testing, intelligent fuzzing, sophisticated payload strategies, and security boundary enforcement.

## Overview

Advanced features integrate with Nuclei's core architecture through the `protocols.ExecutorOptions` dependency injection pattern. The Runner initializes shared resources during startup, which are then made available to all protocol executors.

### Feature Categories

| Feature | Component | Documentation |
|---------|-----------|---------------|
| **OAST Testing** | `interactsh.Client` | See [Interactsh Integration (OAST)](#10.1) |
| **Fuzzing** | `fuzz.Rule`, `fuzz.GeneratedRequest` | See [Fuzzing and DAST Mode](#10.2) |
| **Network Security** | `protocolstate`, `honeypotdetector.Detector` | See [Network Policies and Security](#10.4) |
| **Input Management** | `InputProvider` interface | See [Input Formats and Target Providers](#10.5) |

**Sources:** [pkg/protocols/protocols.go:67-152](), [pkg/fuzz/execute.go:44-62](), [pkg/protocols/common/honeypotdetector/honeypotdetector.go:13-16]()

---

## System Architecture

The following diagram shows how advanced features integrate with Nuclei's execution pipeline, bridging CLI options to internal code entities:

### Advanced Feature Integration Map

```mermaid
graph TB
    subgraph "Initialization [internal/runner]"
        Options["types.Options<br/>(CLI/Config)"]
        RunnerNew["runner.New()"]
    end
    
    subgraph "Shared Resources [pkg/protocols]"
        Interactsh["interactsh.Client<br/>(OAST detection)"]
        RateLimiter["ratelimit.Limiter<br/>(Request throttling)"]
        Honeypot["honeypotdetector.Detector<br/>(Honeypot detection)"]
        FuzzStats["fuzz.stats.DB<br/>(Fuzzing metrics)"]
        HostErrors["hosterrorscache.CacheInterface<br/>(Error tracking)"]
    end
    
    subgraph "Dependency Injection"
        ExecutorOptions["protocols.ExecutorOptions"]
    end
    
    subgraph "Protocol Execution [pkg/protocols/*]"
        HTTPProtocol["HTTP Protocol<br/>(executeFuzzingRule)"]
        DNSProtocol["DNS Protocol"]
        NetworkProtocol["Network Protocol"]
        JSProtocol["JavaScript Protocol"]
    end
    
    Options --> RunnerNew
    RunnerNew --> Interactsh
    RunnerNew --> RateLimiter
    RunnerNew --> Honeypot
    RunnerNew --> FuzzStats
    RunnerNew --> HostErrors
    
    Interactsh --> ExecutorOptions
    RateLimiter --> ExecutorOptions
    Honeypot --> ExecutorOptions
    FuzzStats --> ExecutorOptions
    HostErrors --> ExecutorOptions
    
    ExecutorOptions --> HTTPProtocol
    ExecutorOptions --> DNSProtocol
    ExecutorOptions --> NetworkProtocol
    ExecutorOptions --> JSProtocol
```

**Sources:** [pkg/protocols/protocols.go:67-152](), [pkg/protocols/http/request_fuzz.go:37-52](), [pkg/fuzz/execute.go:130-139]()

---

## Component Initialization

Advanced features are initialized in the runner with configuration from `types.Options`. The initialization sequence provides dependencies to the `ExecutorOptions` struct [pkg/protocols/protocols.go:67-152]().

### Interactsh Client
The OAST client manages unique URL generation, background polling, and LRU caching of interactions [pkg/protocols/common/interactsh/interactsh.go:30-56](). It uses `gcache` for `requests` (interactsh-url to event) and `interactions` (unique-id to server interactions) [pkg/protocols/common/interactsh/interactsh.go:39-41]().

### Fuzzing Components
Fuzzing utilizes `fuzz.Rule` for defining mutations [pkg/fuzz/fuzz.go:12-103](). It integrates with `fuzz.stats.DB` to record component events like URL, component type, and name [pkg/fuzz/execute.go:130-139](). Parameter deduplication is handled via `FuzzParamsFrequency` (a `frequency.Tracker`) to skip redundant fuzzing of frequent parameters [pkg/fuzz/parts.go:182-190]().

### Honeypot Detection
The `honeypotdetector.Detector` tracks likelihood by counting distinct template matches per normalized host via `RecordMatch` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:45-77](). Once a threshold is crossed, the host is flagged via `hostState.flagged` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:21-22]().

**Sources:** [pkg/protocols/common/interactsh/interactsh.go:30-56](), [pkg/fuzz/fuzz.go:12-103](), [pkg/fuzz/execute.go:130-139](), [pkg/protocols/common/honeypotdetector/honeypotdetector.go:13-22]()

---

## Interactsh Integration (OAST)

Interactsh provides out-of-band application security testing (OAST) capabilities, enabling detection of vulnerabilities like blind SSRF or blind XXE.

### OAST Lifecycle

```mermaid
graph LR
    Template["Template Variable<br/>'{{interactsh-url}}'"] --> Register["interactsh.Client.poll()<br/>Background Polling"]
    Register --> Request["Protocol Executor<br/>executeFuzzingRule"]
    Request --> Interaction["Target Interaction<br/>(DNS/HTTP/SMTP)"]
    Interaction --> Process["processInteractionForRequest()<br/>Correlate Interaction"]
    Process --> Matcher["operators.Operators.Execute()<br/>Match OAST Data"]
```

The `interactsh.Client` polls the server [pkg/protocols/common/interactsh/interactsh.go:78-134]() and correlates incoming interactions with original requests using a `UniqueID` [pkg/protocols/common/interactsh/interactsh.go:103-128](). It also supports a `stop-at-first-match` attribute to optimize execution [pkg/protocols/common/interactsh/interactsh.go:121-126]().

For detailed information on OAST template patterns, see [Interactsh Integration (OAST)](#10.1).

**Sources:** [pkg/protocols/common/interactsh/interactsh.go:78-134](), [pkg/protocols/common/interactsh/interactsh.go:154-189]()

---

## Fuzzing and DAST Mode

Nuclei provides sophisticated fuzzing through rule-based parameter mutation and a DAST (Dynamic Application Security Testing) mode.

### Fuzzing Execution Logic
The HTTP protocol uses `executeFuzzingRule` to determine if a target should be fuzzed [pkg/protocols/http/request_fuzz.go:37-52](). It then calls `executeAllFuzzingRules`, which iterates through `Fuzzing` rules defined in the template [pkg/protocols/http/request_fuzz.go:124-175]().

### Fuzzing Rule Structure
A `fuzz.Rule` defines:
*   **Part**: Which section to fuzz (query, header, path, body, cookie, or full request) [pkg/fuzz/fuzz.go:34]().
*   **Type**: Mutation strategy (replace, prefix, postfix, infix, or replace-regex) [pkg/fuzz/fuzz.go:23]().
*   **Mode**: Execution strategy (single vs multiple values) [pkg/fuzz/fuzz.go:55]().

For comprehensive fuzzing rule syntax and DAST server configuration, see [Fuzzing and DAST Mode](#10.2).

**Sources:** [pkg/protocols/http/request_fuzz.go:37-175](), [pkg/fuzz/fuzz.go:12-103](), [pkg/fuzz/execute.go:92-150]()

---

## Network Policies and Security

Nuclei implements access controls to prevent unauthorized scanning and enforce security boundaries.

### Security Enforcement Layers

1.  **Honeypot Detection**: The `honeypotdetector.Detector` identifies security traps. It uses `normalizeHostKey` to ensure different input formats (e.g., scheme variations, trailing slashes) map to the same host identity [pkg/protocols/common/honeypotdetector/honeypotdetector.go:126-175]().
2.  **Host Errors Cache**: The `HostErrorsCache` tracks unresponsive hosts and automatically skips them during fuzzing if the host is marked as error-prone [pkg/protocols/http/request_fuzz.go:181-183]().
3.  **Frequency Tracking**: The `FuzzParamsFrequency` tracker prevents scanning of highly repetitive parameters to avoid WAF triggers or redundant processing [pkg/fuzz/parts.go:182-190]().

For detailed network policy configuration, see [Network Policies and Security](#10.4).

**Sources:** [pkg/protocols/common/honeypotdetector/honeypotdetector.go:126-175](), [pkg/protocols/http/request_fuzz.go:181-183](), [pkg/fuzz/parts.go:182-190]()

---

## Input Formats and Target Providers

Nuclei supports diverse input formats beyond simple URL lists, allowing integration with modern development and security workflows.

### Supported Providers

*   **Input Context**: Fuzzing rules operate on `contextargs.Context`, which wraps the target input and optional request/response pairs [pkg/fuzz/execute.go:44-46]().
*   **Dynamic Discovery**: Target components are parsed dynamically via `component.Parse(input.BaseRequest)` to identify fuzzable points in queries, headers, and bodies [pkg/fuzz/execute.go:107-112]().

For detailed target provider implementation, see [Input Formats and Target Providers](#10.5).

**Sources:** [pkg/fuzz/execute.go:44-46](), [pkg/fuzz/execute.go:107-112]()

---

# Page: Interactsh Integration (OAST)

# Interactsh Integration (OAST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/fuzz/execute.go](pkg/fuzz/execute.go)
- [pkg/fuzz/fuzz.go](pkg/fuzz/fuzz.go)
- [pkg/fuzz/fuzz_test.go](pkg/fuzz/fuzz_test.go)
- [pkg/fuzz/parts.go](pkg/fuzz/parts.go)
- [pkg/fuzz/parts_frequency_test.go](pkg/fuzz/parts_frequency_test.go)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/common/interactsh/const.go](pkg/protocols/common/interactsh/const.go)
- [pkg/protocols/common/interactsh/interactsh.go](pkg/protocols/common/interactsh/interactsh.go)
- [pkg/protocols/common/interactsh/interactsh_test.go](pkg/protocols/common/interactsh/interactsh_test.go)
- [pkg/protocols/http/request_fuzz.go](pkg/protocols/http/request_fuzz.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)

</details>



## Purpose
This document describes Nuclei's integration with Interactsh for Out-of-Band Application Security Testing (OAST). Interactsh is a service that enables detection of vulnerabilities that rely on out-of-band callbacks, such as blind XXE, SSRF, RCE, and other injection vulnerabilities where the application makes external network requests.

## Overview
Interactsh provides a unique callback URL for each scan, which templates can inject into payloads. When the target application processes a vulnerable payload and makes an external request to the Interactsh URL, the client detects this interaction as evidence of vulnerability.

The Interactsh client operates in parallel with template execution, using a background polling mechanism to retrieve interactions and matching them to the requests that generated them using an LRU caching system.

Sources: [pkg/protocols/common/interactsh/interactsh.go:29-56](), [pkg/protocols/common/interactsh/interactsh.go:78-134]()

## Architecture

### Component Structure
The following diagram bridges the high-level OAST concept to specific code entities within the `interactsh` package.

```mermaid
graph TB
    subgraph "Interactsh Client [pkg/protocols/common/interactsh]"
        Client["Client struct"]
        
        subgraph "Caches (LRU)"
            RequestsCache["requests: gcache.Cache[string, *RequestData]"]
            InteractionsCache["interactions: gcache.Cache[string, []*server.Interaction]"]
            MatchedCache["matchedTemplates: gcache.Cache[string, bool]"]
            URLCache["interactshURLs: gcache.Cache[string, string]"]
        end
        
        subgraph "Polling Mechanism"
            PollFunc["poll() function"]
            StartPolling["interactsh.StartPolling()"]
            ProcessInt["processInteractionForRequest()"]
        end
    end
    
    subgraph "Protocol Execution [pkg/protocols/http]"
        HTTPRequest["Request.executeFuzzingRule()"]
        FuzzExecute["fuzz.Rule.Execute()"]
        Replace["interactsh.Client.Replace()"]
    end

    Client --> RequestsCache
    Client --> InteractionsCache
    Client --> URLCache
    Client --> PollFunc
    PollFunc --> StartPolling
    StartPolling --> ProcessInt
    ProcessInt --> MatchedCache
    
    HTTPRequest --> FuzzExecute
    FuzzExecute --> Replace
    Replace -- "Registers UniqueID" --> RequestsCache
```
Sources: [pkg/protocols/common/interactsh/interactsh.go:30-56](), [pkg/protocols/common/interactsh/interactsh.go:78-102](), [pkg/fuzz/execute.go:161-172](), [pkg/protocols/http/request_fuzz.go:178-180]()

### Interaction Matching Logic
Nuclei uses a correlation ID (UniqueID) embedded in the Interactsh URL to map incoming interactions back to the specific template and request that triggered them.

```mermaid
sequenceDiagram
    participant Executor as Protocol Executor
    participant Client as interactsh.Client
    participant Server as Interactsh Server
    participant Poller as Polling Goroutine

    Executor->>Client: Replace(data, urls)
    Note over Client: Generate UniqueID via client.URL()
    Client->>Client: Store in requests cache [UniqueID -> RequestData]
    Client-->>Executor: Return URL (e.g. {ID}.oast.fun)
    
    Executor->>Server: (Via Target) OOB Interaction
    
    loop Background Polling
        Poller->>Server: poll() -> StartPolling()
        Server-->>Poller: []Interaction
        Poller->>Client: processInteractionForRequest(Interaction)
        Client->>Client: Lookup UniqueID in requests cache
        alt Match Found
            Client->>Client: data.Operators.Execute(InternalEvent)
            Client->>Client: Mark matchedTemplates cache
        end
    end
```
Sources: [pkg/protocols/common/interactsh/interactsh.go:102-128](), [pkg/protocols/common/interactsh/interactsh.go:154-192](), [pkg/fuzz/parts.go:63-74]()

## Implementation Details

### The Client Struct
The `Client` struct manages the state of OAST operations, including multiple LRU caches to handle high-concurrency scanning.

| Field | Type | Description |
|-------|------|-------------|
| `interactsh` | `*client.Client` | The underlying Interactsh protocol client from `projectdiscovery/interactsh`. |
| `requests` | `gcache.Cache` | Maps `UniqueID` to `RequestData` (the original nuclei event). |
| `interactions` | `gcache.Cache` | Temporary storage for interactions that arrive before the request is cached. |
| `matchedTemplates` | `gcache.Cache` | Tracks which templates have already matched to support `StopAtFirstMatch`. |
| `interactshURLs` | `gcache.Cache` | Tracks multiple interactsh markers to ensure consistency. |

Sources: [pkg/protocols/common/interactsh/interactsh.go:30-56](), [pkg/protocols/common/interactsh/interactsh.go:59-76]()

### Polling Mechanism
The `poll()` function initializes the background listener. It uses `interactsh.StartPolling` with a callback that processes every received `server.Interaction`.

1.  **Correlation**: It extracts the `UniqueID` from the interaction and retrieves the corresponding `RequestData` from the `requests` cache [pkg/protocols/common/interactsh/interactsh.go:102-103]().
2.  **Early Arrival**: If an interaction arrives before Nuclei has finished processing/caching the request, it is stored in the `interactions` cache for later correlation [pkg/protocols/common/interactsh/interactsh.go:111-118]().
3.  **Deduplication**: If `StopAtFirstMatch` is enabled (either globally or per-request), it checks the `matchedTemplates` cache to avoid redundant processing [pkg/protocols/common/interactsh/interactsh.go:121-125](), [pkg/protocols/common/interactsh/interactsh.go:141-151]().

Sources: [pkg/protocols/common/interactsh/interactsh.go:78-134]()

### Automatic URL Injection
Interactsh URLs are automatically injected into template variables, protocol requests, and fuzzing payloads.

*   **Variables**: Variables are evaluated with Interactsh scope using `EvaluateWithInteractshScope`, which replaces markers like `{{interactsh-url}}` with live URLs [pkg/fuzz/execute.go:162-163]().
*   **Fuzzing**: During fuzzing execution, the `Rule` evaluates variables and replaces markers before generating the final HTTP request [pkg/fuzz/execute.go:171-172]().
*   **JavaScript/Code Protocols**: These protocols check for `Verified` status before executing code that might utilize OAST markers [pkg/protocols/javascript/js.go:156-158](), [pkg/protocols/code/code.go:119-126]().

Sources: [pkg/fuzz/execute.go:154-173](), [pkg/protocols/http/request_fuzz.go:178-180]()

## Data Flow in Fuzzing Execution

When a fuzzing rule is executed, the engine coordinates with the Interactsh client to ensure OOB interactions can be tracked.

```mermaid
graph LR
    subgraph "Fuzzing Engine [pkg/fuzz]"
        Execute["Rule.Execute()"]
        Eval["evaluateVarsWithInteractsh()"]
        PartExec["executePartComponent()"]
    end

    subgraph "OAST Integration [pkg/protocols/common/interactsh]"
        InteractClient["interactsh.Client"]
        ReqCache["Requests Cache"]
    end

    Execute --> Eval
    Eval --> InteractClient
    PartExec -->|"Generate URL"| InteractClient
    InteractClient --> ReqCache
    ReqCache -.->|"Poll Match"| Result["Vulnerability Detected"]
```
Sources: [pkg/fuzz/execute.go:92-173](), [pkg/fuzz/parts.go:63-74](), [pkg/protocols/common/interactsh/interactsh.go:154-177]()

## Caching and LRU Policies

To maintain performance and prevent memory leaks, Nuclei uses `gcache` with LRU (Least Recently Used) eviction policies for all Interactsh data.

*   **Request Cache**: Size is configurable via `options.CacheSize`. It stores the context of the request sent to the target [pkg/protocols/common/interactsh/interactsh.go:59-60]().
*   **Interaction Cache**: Stores raw interactions from the server. Uses a default duration (`defaultInteractionDuration`) for eviction [pkg/protocols/common/interactsh/interactsh.go:61](), [pkg/protocols/common/interactsh/interactsh.go:113-116]().
*   **StopAtFirstMatch**: When a template is marked to stop at the first match, the `matchedTemplates` cache prevents further processing of interactions for that specific event hash [pkg/protocols/common/interactsh/interactsh.go:122-125]().

Sources: [pkg/protocols/common/interactsh/interactsh.go:59-76](), [pkg/protocols/common/interactsh/interactsh.go:141-151]()

## Interaction Processing

When an interaction is matched to a request:
1.  **Protocol Metadata**: The interaction protocol (DNS, HTTP, etc.) is added to the internal event [pkg/protocols/common/interactsh/interactsh.go:159]().
2.  **Payload Mapping**: The raw request and response from the interaction are mapped to `interactsh_request` and `interactsh_response` DSL variables [pkg/protocols/common/interactsh/interactsh.go:160-165]().
3.  **Network Data**: The source IP of the interaction is recorded in `interactsh_ip` [pkg/protocols/common/interactsh/interactsh.go:166]().
4.  **Operator Execution**: The template's `Operators` (matchers/extractors) are executed against these new OAST variables to confirm a vulnerability [pkg/protocols/common/interactsh/interactsh.go:167-175]().
5.  **Fuzzing Stats**: If the interaction resulted from a fuzzing request, the parameter is unmarked in the frequency tracker to avoid skipping future relevant tests [pkg/protocols/common/interactsh/interactsh.go:185-189]().

Sources: [pkg/protocols/common/interactsh/interactsh.go:154-192]()

---

# Page: Fuzzing and DAST Mode

# Fuzzing and DAST Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [pkg/authprovider/authx/file.go](pkg/authprovider/authx/file.go)
- [pkg/fuzz/analyzers/analyzers.go](pkg/fuzz/analyzers/analyzers.go)
- [pkg/fuzz/analyzers/time/analyzer.go](pkg/fuzz/analyzers/time/analyzer.go)
- [pkg/fuzz/analyzers/time/time_delay_test.go](pkg/fuzz/analyzers/time/time_delay_test.go)
- [pkg/fuzz/analyzers/xss/analyzer.go](pkg/fuzz/analyzers/xss/analyzer.go)
- [pkg/fuzz/analyzers/xss/analyzer_test.go](pkg/fuzz/analyzers/xss/analyzer_test.go)
- [pkg/fuzz/analyzers/xss/context.go](pkg/fuzz/analyzers/xss/context.go)
- [pkg/fuzz/component/body.go](pkg/fuzz/component/body.go)
- [pkg/fuzz/component/body_test.go](pkg/fuzz/component/body_test.go)
- [pkg/fuzz/component/cookie.go](pkg/fuzz/component/cookie.go)
- [pkg/fuzz/component/headers.go](pkg/fuzz/component/headers.go)
- [pkg/fuzz/component/path.go](pkg/fuzz/component/path.go)
- [pkg/fuzz/component/path_test.go](pkg/fuzz/component/path_test.go)
- [pkg/fuzz/component/query.go](pkg/fuzz/component/query.go)
- [pkg/fuzz/component/query_test.go](pkg/fuzz/component/query_test.go)
- [pkg/fuzz/component/value.go](pkg/fuzz/component/value.go)
- [pkg/fuzz/component/value_test.go](pkg/fuzz/component/value_test.go)
- [pkg/fuzz/dataformat/dataformat.go](pkg/fuzz/dataformat/dataformat.go)
- [pkg/fuzz/dataformat/dataformat_test.go](pkg/fuzz/dataformat/dataformat_test.go)
- [pkg/fuzz/dataformat/form.go](pkg/fuzz/dataformat/form.go)
- [pkg/fuzz/dataformat/form_test.go](pkg/fuzz/dataformat/form_test.go)
- [pkg/fuzz/dataformat/kv.go](pkg/fuzz/dataformat/kv.go)
- [pkg/fuzz/dataformat/multipart.go](pkg/fuzz/dataformat/multipart.go)
- [pkg/fuzz/dataformat/multipart_test.go](pkg/fuzz/dataformat/multipart_test.go)
- [pkg/fuzz/execute.go](pkg/fuzz/execute.go)
- [pkg/fuzz/frequency/tracker.go](pkg/fuzz/frequency/tracker.go)
- [pkg/fuzz/fuzz.go](pkg/fuzz/fuzz.go)
- [pkg/fuzz/fuzz_test.go](pkg/fuzz/fuzz_test.go)
- [pkg/fuzz/parts.go](pkg/fuzz/parts.go)
- [pkg/fuzz/parts_frequency_test.go](pkg/fuzz/parts_frequency_test.go)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/protocols/common/generators/generators.go](pkg/protocols/common/generators/generators.go)
- [pkg/protocols/common/generators/generators_test.go](pkg/protocols/common/generators/generators_test.go)
- [pkg/protocols/common/interactsh/const.go](pkg/protocols/common/interactsh/const.go)
- [pkg/protocols/common/interactsh/interactsh.go](pkg/protocols/common/interactsh/interactsh.go)
- [pkg/protocols/common/interactsh/interactsh_test.go](pkg/protocols/common/interactsh/interactsh_test.go)
- [pkg/protocols/http/request_fuzz.go](pkg/protocols/http/request_fuzz.go)
- [pkg/reporting/exporters/mongo/mongo.go](pkg/reporting/exporters/mongo/mongo.go)
- [pkg/reporting/trackers/linear/jsonutil/jsonutil.go](pkg/reporting/trackers/linear/jsonutil/jsonutil.go)

</details>



## Purpose and Scope

This document describes Nuclei's fuzzing capabilities and DAST (Dynamic Application Security Testing) mode. Fuzzing enables automated parameter manipulation and transformation for vulnerability discovery, while DAST mode provides a specialized execution environment for continuous security testing. This includes deep technical details on the `fuzz` package, component parsing (JSON, XML, Multi-part), reflection analyzers (XSS, Time-delay), and the DAST server API for external traffic ingestion.

---

## Fuzzing Architecture

Nuclei's fuzzing engine operates by decomposing an HTTP request into logical **Components** (Query, Header, Body, Cookie, Path). Each component is parsed into a key-value structure, manipulated by **Rules**, and then reconstructed into a valid HTTP request.

### Core Components and Data Flow

```mermaid
graph TD
    subgraph "Input Ingestion"
        Input["contextargs.Context"]
        BaseReq["retryablehttp.Request"]
    end

    subgraph "Component Layer (pkg/fuzz/component)"
        CFactory["component.New()"]
        C_Query["Query struct"]
        C_Header["Header struct"]
        C_Body["Body struct"]
        C_Path["Path struct"]
        C_Cookie["Cookie struct"]
    end

    subgraph "Transformation Engine (pkg/fuzz)"
        RuleExec["Rule.Execute()"]
        GenReq["GeneratedRequest"]
        Analyzer["analyzers.Analyzer"]
    end

    Input --> BaseReq
    BaseReq --> CFactory
    CFactory --> C_Query & C_Header & C_Body & C_Path & C_Cookie
    
    C_Query & C_Header & C_Body & C_Path & C_Cookie --> RuleExec
    RuleExec -->|Transform| GenReq
    GenReq -->|Analyze| Analyzer
    Analyzer -->|Refine| GenReq
    GenReq --> FinalReq["Final Fuzzed Request"]

    style RuleExec fill:#f9f9f9
    style Analyzer fill:#f9f9f9
```

**Sources:** [pkg/fuzz/execute.go:102-141](), [pkg/fuzz/component/body.go:17-21](), [pkg/protocols/http/request_fuzz.go:127-155]()

---

## Component Parsing and Rebuilding

The engine treats every part of an HTTP request as a fuzzeable object. Components implement the `Component` interface, which provides methods for parsing, iterating, and rebuilding requests.

### Path Fuzzing
The `Path` component splits the URL path into segments. It uses 1-based indexing for keys (e.g., `/api/v1/user` results in keys `1`, `2`, `3`).
- **Parsing**: Splits by `/` and stores segments [pkg/fuzz/component/path.go:37-52]().
- **Rebuilding**: Joins segments back, ensuring proper encoding to avoid double-encoding issues [pkg/fuzz/component/path.go:94-118]().

### Body Fuzzing
The `Body` component is content-type aware. It supports:
- **JSON**: Parsed using `dataformat.JSONDataFormat`.
- **XML**: Parsed using `dataformat.XMLDataFormat`.
- **Multipart**: Uses `dataformat.NewMultiPartForm` to handle boundaries and file metadata [pkg/fuzz/component/body.go:80-91](). It stores `FileMetadata` (ContentType, Filename) to maintain valid multipart structures during mutation [pkg/fuzz/dataformat/multipart.go:19-22]().
- **Form Data**: Standard URL-encoded key-value pairs [pkg/fuzz/dataformat/form.go:12-25]().

### Value Management
The `Value` struct [pkg/fuzz/component/value.go:18-23]() acts as a container for fuzzeable data. It handles type conversions (int, bool, float) when setting new values via `SetParsedValue` to maintain the integrity of the original data format (e.g., keeping a JSON number as a number) [pkg/fuzz/component/value.go:105-117]().

**Sources:** [pkg/fuzz/component/body.go:17-21](), [pkg/fuzz/component/value.go:78-131](), [pkg/fuzz/dataformat/multipart.go:14-53](), [pkg/fuzz/component/path.go:37-118]()

---

## Fuzzing Rule Execution

A `Rule` defines how a payload should be applied to a component.

| Mode | Functionality | Code Reference |
| :--- | :--- | :--- |
| **Single** | Fuzzes one parameter at a time, resetting others to original values. | [pkg/fuzz/parts.go:72-87]() |
| **Multiple** | Fuzzes all matching parameters simultaneously. | [pkg/fuzz/parts.go:95-104]() |

### The Execution Loop
1. **Applicability Check**: `checkRuleApplicableOnComponent` verifies if the rule's `Part` matches the component and if filters (keys/values) match [pkg/fuzz/parts.go:22-35]().
2. **Value Evaluation**: Payloads are evaluated, potentially resolving `interactsh` URLs or other dynamic variables [pkg/fuzz/execute.go:151-166]().
3. **Request Generation**: The component's `SetValue` and `Rebuild` methods are called to produce the mutated `retryablehttp.Request` [pkg/fuzz/parts.go:73-78]().
4. **Callback**: The generated request is passed back to the protocol executor (usually `pkg/protocols/http/request_fuzz.go`) [pkg/fuzz/execute.go:183-185]().

**Sources:** [pkg/fuzz/execute.go:91-192](), [pkg/fuzz/parts.go:17-106]()

---

## Fuzz Analyzers

Analyzers provide intelligent feedback loops during fuzzing. They can perform secondary requests or analyze responses to confirm a vulnerability context.

### XSS Context Analyzer
The `XSSAnalyzer` [pkg/fuzz/analyzers/xss/analyzer.go:17]() detects where a payload is reflected in the HTML.
- **Contexts**: It identifies if reflection occurs in `HTMLBody`, `HTMLAttribute`, `Script`, `Comment`, etc. [pkg/fuzz/analyzers/xss/context.go:10-20]().
- **Logic**: It uses `golang.org/x/net/html` to tokenize the response and find the marker [pkg/fuzz/analyzers/xss/analyzer.go:233-241]().
- **Dangerous Sinks**: It specifically flags `javascript:` URIs in `href` or `src` as `ContextScript` [pkg/fuzz/analyzers/xss/analyzer.go:222-228]().

### Time-Delay Analyzer
The `Analyzer` in `pkg/fuzz/analyzers/time` detects time-based injections (e.g., SQLi, Command Injection).
- **Algorithm**: It performs multiple requests with varying sleep durations and calculates the correlation and slope of the response times [pkg/fuzz/analyzers/time/analyzer.go:151-165]().
- **Baseline**: It establishes a baseline delay by sending multiple 0s delay requests to account for network jitter [pkg/fuzz/analyzers/time/analyzer.go:168-185]().
- **Precision**: Uses `httptrace` to measure `serverTime` (time from request sent to first byte received), excluding body download time [pkg/fuzz/analyzers/time/analyzer.go:192-200]().

**Sources:** [pkg/fuzz/analyzers/xss/analyzer.go:33-77](), [pkg/fuzz/analyzers/time/analyzer.go:101-166]()

---

## DAST Mode and External Traffic

DAST mode in Nuclei allows the engine to act as a receiver for external HTTP traffic, which is then fuzzed using loaded templates.

### DAST Server API
The `DASTServer` accepts external HTTP requests.
- **Ingestion**: External tools (proxies, crawlers) send raw HTTP traffic to the Nuclei DAST endpoint.
- **Processing**: The traffic is converted into `contextargs.Context` with the `ReqResp` field populated [pkg/protocols/http/request_fuzz.go:60-61]().
- **Execution**: `executeFuzzingRule` detects the presence of a full request/response pair and builds the base request for the fuzzing engine [pkg/protocols/http/request_fuzz.go:68-81]().

### Pre-condition Evaluation
Before heavy fuzzing, Nuclei evaluates `pre-condition` blocks. If the pre-condition fails, fuzzing for that specific target is skipped to save resources.

**Sources:** [pkg/protocols/http/request_fuzz.go:37-115](), [pkg/protocols/http/request_fuzz.go:124-175]()

---

## Fuzzing Statistics Tracking

Nuclei tracks fuzzing progress and component discovery via `fuzzStats.FuzzStatsDB`.

```mermaid
classDiagram
    class FuzzStatsDB {
        +RecordComponentEvent(ComponentEvent)
    }
    class ComponentEvent {
        +URL string
        +ComponentType string
        +ComponentName string
    }
    class Rule {
        -options fuzz.Options
        +Execute(ExecuteRuleInput)
    }
    Rule --> FuzzStatsDB : Records events
    FuzzStatsDB --> ComponentEvent : Stores
```

During `Rule.Execute`, every discovered component (e.g., a specific query parameter `id`) is recorded. This allows for deduplication and frequency tracking to avoid over-fuzzing common parameters [pkg/fuzz/execute.go:129-138]().

**Sources:** [pkg/fuzz/execute.go:129-138](), [pkg/fuzz/parts.go:165-173]()

---

## Technical Summary Table

| Feature | Implementation Detail |
| :--- | :--- |
| **Parameter Frequency** | `FuzzParamsFrequency` skips frequently occurring parameters to optimize scan speed. [pkg/fuzz/parts.go:182-190]() |
| **Payload Transformation** | `ApplyPayloadInitialTransformation` allows analyzers to modify payloads before injection (e.g., replacing `[SLEEPTIME]`). [pkg/fuzz/analyzers/time/analyzer.go:50-70]() |
| **HTML Reflection** | `AnalyzeReflectionContext` uses a state-machine approach to find XSS sinks. [pkg/fuzz/analyzers/xss/analyzer.go:233-241]() |
| **Multipart Handling** | `parseBody` creates a fresh `MultiPartForm` instance per request to handle unique boundaries. [pkg/fuzz/component/body.go:81-91]() |
| **Context Analysis** | `XSSAnalyzer` utilizes `io.LimitReader` (10 MiB) to safely process large response bodies. [pkg/fuzz/analyzers/xss/analyzer.go:64]() |
| **Interactsh Tracking** | `interactsh.Client` tracks interactions and can stop further fuzzing for a parameter if a match is found. [pkg/protocols/common/interactsh/interactsh.go:185-195]() |

**Sources:** [pkg/fuzz/parts.go:182-190](), [pkg/fuzz/analyzers/time/analyzer.go:50-70](), [pkg/fuzz/component/body.go:81-91](), [pkg/fuzz/analyzers/xss/analyzer.go:64](), [pkg/protocols/common/interactsh/interactsh.go:185-195]()

---

# Page: Network Policies and Security

# Network Policies and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector.go](pkg/protocols/common/honeypotdetector/honeypotdetector.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector_test.go](pkg/protocols/common/honeypotdetector/honeypotdetector_test.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/file.go](pkg/protocols/common/protocolstate/file.go)
- [pkg/protocols/common/protocolstate/headless.go](pkg/protocols/common/protocolstate/headless.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/utils/filepath/doc.go](pkg/utils/filepath/doc.go)
- [pkg/utils/filepath/filepath.go](pkg/utils/filepath/filepath.go)
- [pkg/utils/filepath/filepath_test.go](pkg/utils/filepath/filepath_test.go)

</details>



This document describes Nuclei's network security model and access control mechanisms. It covers how Nuclei restricts network access, manages local file access, validates URLs in headless mode, and enforces security boundaries during template execution, including specialized detection for honeypots.

For authentication and credential management, see [Authentication and Secrets](#5). For proxy configuration details, see [Rate Limiting and Concurrency Control](#9.1).

---

## Overview

Nuclei implements a multi-layered security model to prevent templates from accessing unauthorized resources. The security system operates at four primary levels:

| Security Layer | Purpose | Default Behavior |
|----------------|---------|------------------|
| **Network Policy** | Controls which IP ranges and hosts can be contacted | Public networks only |
| **Local File Access (LFA)** | Restricts file system access | Templates directory only |
| **Protocol Validation** | Blocks dangerous URL schemes and protocols | Strict validation enabled |
| **Honeypot Detection** | Identifies and flags deceptive targets | Active detection based on match counts |

The security model is designed to be safe by default while providing flexibility through configuration flags for legitimate use cases.

**Sources:** [pkg/protocols/common/protocolstate/state.go:57-221](), [pkg/protocols/common/protocolstate/file.go:1-82](), [pkg/protocols/common/honeypotdetector/honeypotdetector.go:1-32]()

---

## Security Architecture

Nuclei's security state is centralized in the `protocolstate` package, which manages `Dialers` instances keyed by a unique `ExecutionId`. This allows for isolated security policies when Nuclei is used as a library or in concurrent scan environments.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Options["types.Options"]
        AllowLFA["AllowLocalFileAccess"]
        RestrictLNA["RestrictLocalNetworkAccess"]
        ExcludeTargets["ExcludeTargets"]
    end
    
    subgraph "Initialization (protocolstate.Init)"
        InitDialers["initDialers()"]
        NPOptions["networkpolicy.Options"]
        ExpandDenyList["expandedDenyList"]
        FastDialerOpts["fastdialer.Options"]
    end
    
    subgraph "Runtime Components"
        Dialers["protocolstate.Dialers"]
        NetworkPolicy["NetworkPolicy"]
        Fastdialer["Fastdialer"]
        LfaAllowed["LfaAllowed Map"]
        HTTPPool["HTTPPool"]
    end
    
    subgraph "Protocol Enforcement"
        HTTPRequest["HTTP Protocol"]
        HeadlessValidate["ValidateNFailRequest()"]
        FileNormalize["NormalizePath()"]
        isValidHost["isValidHost()"]
        IsHostAllowed["IsHostAllowed()"]
    end
    
    subgraph "Network Policy Checks"
        ValidateIP["networkpolicy.Validate()"]
        DefaultDenyRanges["Default IPv4/IPv6 Deny Ranges"]
        ASNExpansion["ASN Expansion"]
    end
    
    Options --> InitDialers
    AllowLFA --> InitDialers
    RestrictLNA --> InitDialers
    ExcludeTargets --> ExpandDenyList
    
    InitDialers --> NPOptions
    InitDialers --> FastDialerOpts
    NPOptions --> ExpandDenyList
    
    RestrictLNA --> DefaultDenyRanges
    DefaultDenyRanges --> ExpandDenyList
    ExpandDenyList --> NPOptions
    
    NPOptions --> NetworkPolicy
    FastDialerOpts --> Fastdialer
    
    NetworkPolicy --> Dialers
    Fastdialer --> Dialers
    AllowLFA --> LfaAllowed
    
    HTTPRequest --> Fastdialer
    HeadlessValidate --> isValidHost
    isValidHost --> NetworkPolicy
    FileNormalize --> LfaAllowed
    IsHostAllowed --> NetworkPolicy
    
    Fastdialer --> ValidateIP
    NetworkPolicy --> ValidateIP
```

**Sources:** [pkg/protocols/common/protocolstate/state.go:90-223](), [pkg/protocols/common/protocolstate/headless.go:48-64](), [pkg/protocols/common/protocolstate/file.go:61-82]()

---

## Network Policy System

### Initialization and Configuration

Network policies are initialized during the `protocolstate.Init()` process. This function creates a `Dialers` instance containing the network policy and dialer configuration. If an execution ID already exists, it checks if policy inputs (like `RestrictLocalNetworkAccess`) have changed and rebuilds the dialers if necessary [pkg/protocols/common/protocolstate/state.go:57-87]().

The initialization process in `initDialers`:
1. **Deny List Expansion**: Parses `ExcludeTargets`. If a target is an ASN, it expands it to IP ranges using `expand.ASN()` [pkg/protocols/common/protocolstate/state.go:97-105]().
2. **Local Network Restriction**: If `RestrictLocalNetworkAccess` is true, it appends `networkpolicy.DefaultIPv4DenylistRanges` and `networkpolicy.DefaultIPv6DenylistRanges` [pkg/protocols/common/protocolstate/state.go:107-110]().
3. **Policy Creation**: Instantiates a `networkpolicy.NetworkPolicy` which is then injected into the `fastdialer` [pkg/protocols/common/protocolstate/state.go:111-206]().
4. **Connection Pooling**: Initializes an `HTTPPool` with a 90-second inactivity eviction policy [pkg/protocols/common/protocolstate/state.go:212-221]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:57-221]()

### Enforcement in Protocols

The `NetworkPolicy` is enforced at the dialer level for most protocols (HTTP, TCP, DNS). For specialized protocols like Headless, explicit validation is performed:

*   **Headless Protocol**: Uses `ValidateNFailRequest` to check the URL scheme and host. It blocks `file:` unless LFA is enabled and always blocks `ftp:`, `chrome:`, and `externalfile:` [pkg/protocols/common/protocolstate/headless.go:48-64]().
*   **Host Validation**: The `IsHostAllowed` function provides a global check for whether a hostname or IP is permitted by the current execution's policy [pkg/protocols/common/protocolstate/headless.go:125-152]().

**Sources:** [pkg/protocols/common/protocolstate/headless.go:48-152]()

---

## Local File Access Controls

Nuclei restricts file system access to prevent templates from reading sensitive system files. This is managed via the `LfaAllowed` sync map and the `NormalizePath` function.

### File Access Model

```mermaid
stateDiagram-v2
    [*] --> CheckLfaFlag
    
    CheckLfaFlag --> Unrestricted : AllowLocalFileAccess = true
    CheckLfaFlag --> Restricted : AllowLocalFileAccess = false (default)
    
    Unrestricted --> ReturnRawPath : Any file path allowed
    ReturnRawPath --> [*]
    
    Restricted --> NormalizePath : NormalizePath() called
    NormalizePath --> ResolveNClean : fileutil.ResolveNClean()
    ResolveNClean --> CheckWithinTemplatesDir : Path cleaned and resolved
    
    CheckWithinTemplatesDir --> Allowed : Path is within<br/>nuclei-templates directory
    CheckWithinTemplatesDir --> Denied : Path is outside<br/>nuclei-templates directory
    
    Allowed --> SecurityCheck : Check for Hard Links
    SecurityCheck --> Denied : IsHardLinkedRegularFile() = true
    SecurityCheck --> Success : IsHardLinkedRegularFile() = false
    
    Success --> [*]
    Denied --> Error : errkit.Newf()
    Error --> [*]
```

### Path Normalization and Sandboxing
The `NormalizePath` function enforces the following rules when `-lfa` is NOT enabled:
1. Resolves and cleans the path relative to the template directory [pkg/protocols/common/protocolstate/file.go:67]().
2. Verifies the path is within the `nuclei-templates` directory [pkg/protocols/common/protocolstate/file.go:73]().
3. Rejects **hard-linked regular files** to prevent aliasing content outside the allowed directory [pkg/protocols/common/protocolstate/file.go:76-79]().

**Sources:** [pkg/protocols/common/protocolstate/file.go:61-82]()

---

## Honeypot Detection

The `honeypotdetector.Detector` identifies deceptive targets by tracking the number of distinct templates that match a single host.

### Detection Mechanism
1. **Normalization**: Host keys are normalized (e.g., stripping paths, handling IPv6 brackets) using `normalizeHostKey` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:126-175]().
2. **State Tracking**: A `hostState` struct maintains a map of matched `templateIDs` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:18-22]().
3. **Threshold Enforcement**: When `len(state.templateIDs)` reaches the configured `threshold`, the host is flagged as a honeypot, and further matches for that host return `true` to signal detection [pkg/protocols/common/honeypotdetector/honeypotdetector.go:71-76]().

**Sources:** [pkg/protocols/common/honeypotdetector/honeypotdetector.go:11-77]()

---

## JavaScript Template Security

JavaScript templates executed via the `goja` runtime are subject to network policies through the protocol libraries (e.g., `libnet`, `libhttp`). These libraries utilize the `Dialers` instance retrieved via `protocolstate.GetDialers(ctx)` to ensure that all socket operations respect the defined `NetworkPolicy` [pkg/protocols/common/protocolstate/state.go:31-38]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:31-38](), [pkg/protocols/common/protocolstate/state.go:189-191]()

---

## Interface and Source IP Binding

Nuclei allows users to control the network stack's egress behavior through binding:

*   **Source IP**: Binds the dialer to a specific local IP address [pkg/protocols/common/protocolstate/state.go:131-144]().
*   **Interface**: Binds the dialer to a specific network interface [pkg/protocols/common/protocolstate/state.go:145-155]().
*   **Validation**: The system verifies that the provided Source IP is actually associated with the specified interface (or any interface if none specified) before initialization [pkg/protocols/common/protocolstate/state.go:117-144]().

**Sources:** [pkg/protocols/common/protocolstate/state.go:116-155]()

---

# Page: Input Formats and Target Providers

# Input Formats and Target Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/tmc/main.go](cmd/tmc/main.go)
- [internal/server/nuclei_sdk.go](internal/server/nuclei_sdk.go)
- [pkg/input/formats/README.md](pkg/input/formats/README.md)
- [pkg/input/formats/burp/burp.go](pkg/input/formats/burp/burp.go)
- [pkg/input/formats/burp/burp_test.go](pkg/input/formats/burp/burp_test.go)
- [pkg/input/formats/formats.go](pkg/input/formats/formats.go)
- [pkg/input/formats/json/json.go](pkg/input/formats/json/json.go)
- [pkg/input/formats/json/json_test.go](pkg/input/formats/json/json_test.go)
- [pkg/input/formats/openapi/downloader.go](pkg/input/formats/openapi/downloader.go)
- [pkg/input/formats/openapi/downloader_test.go](pkg/input/formats/openapi/downloader_test.go)
- [pkg/input/formats/openapi/examples.go](pkg/input/formats/openapi/examples.go)
- [pkg/input/formats/openapi/generator.go](pkg/input/formats/openapi/generator.go)
- [pkg/input/formats/swagger/downloader.go](pkg/input/formats/swagger/downloader.go)
- [pkg/input/formats/swagger/downloader_test.go](pkg/input/formats/swagger/downloader_test.go)
- [pkg/input/formats/swagger/swagger.go](pkg/input/formats/swagger/swagger.go)
- [pkg/input/formats/swagger/swagger_test.go](pkg/input/formats/swagger/swagger_test.go)
- [pkg/input/formats/testdata/ytt/ginandjuice.ytt.yaml](pkg/input/formats/testdata/ytt/ginandjuice.ytt.yaml)
- [pkg/input/formats/testdata/ytt/ytt-profile.yaml](pkg/input/formats/testdata/ytt/ytt-profile.yaml)
- [pkg/input/formats/testdata/ytt/ytt-vars.yaml](pkg/input/formats/testdata/ytt/ytt-vars.yaml)
- [pkg/input/formats/yaml/multidoc.go](pkg/input/formats/yaml/multidoc.go)
- [pkg/input/formats/yaml/multidoc_test.go](pkg/input/formats/yaml/multidoc_test.go)
- [pkg/input/formats/yaml/ytt.go](pkg/input/formats/yaml/ytt.go)
- [pkg/input/provider/interface.go](pkg/input/provider/interface.go)
- [pkg/input/provider/list/hmap.go](pkg/input/provider/list/hmap.go)
- [pkg/input/provider/simple.go](pkg/input/provider/simple.go)
- [pkg/input/types/http.go](pkg/input/types/http.go)
- [pkg/input/types/http_test.go](pkg/input/types/http_test.go)
- [pkg/js/gojs/gojs.go](pkg/js/gojs/gojs.go)
- [pkg/js/gojs/set.go](pkg/js/gojs/set.go)
- [pkg/operators/operators.go](pkg/operators/operators.go)
- [pkg/projectfile/httputil.go](pkg/projectfile/httputil.go)
- [pkg/protocols/offlinehttp/request.go](pkg/protocols/offlinehttp/request.go)
- [pkg/protocols/offlinehttp/request_export_test.go](pkg/protocols/offlinehttp/request_export_test.go)
- [pkg/tmplexec/flow/flow_internal.go](pkg/tmplexec/flow/flow_internal.go)

</details>



Nuclei provides a robust subsystem for discovering, parsing, and providing targets to the execution engine. This system abstracts the source of targets—whether they are simple lists of URLs, complex API specifications like OpenAPI/Swagger, or dynamic discoveries from search engines via Uncover.

## The InputProvider Interface

The `InputProvider` interface is the unified entry point for target management. It allows the Nuclei engine to iterate over targets without needing to know the underlying format or source.

### Input Provider Architecture

```mermaid
graph TD
    "InputProvider_Interface"["InputProvider Interface"] --> "ListInputProvider"["ListInputProvider (hmap/filekv)"]
    "InputProvider_Interface" --> "HttpInputProvider"["HttpInputProvider (Multi-format)"]
    "InputProvider_Interface" --> "SimpleInputProvider"["SimpleInputProvider (No-Op)"]

    subgraph "Implementation Details"
        "ListInputProvider" -- "Manages" --> "HybridMap"["hybrid.HybridMap (Disk/RAM)"]
        "HttpInputProvider" -- "Uses" --> "FormatParsers"["Format Parsers (OpenAPI, Burp, etc.)"]
    end

    "InputProvider_Interface" -- "Methods" --> "Count_Method"["Count() int64"]
    "InputProvider_Interface" -- "Methods" --> "Iterate_Method"["Iterate(callback)"]
    "InputProvider_Interface" -- "Methods" --> "Set_Method"["Set(id, value)"]
```

The interface defines several critical methods for target orchestration:
*   `Count()`: Returns the total number of targets identified [pkg/input/provider/interface.go:62]().
*   `Iterate()`: Executes a callback for every target in the provider [pkg/input/provider/interface.go:64]().
*   `Set()`: Adds a new target to the provider dynamically [pkg/input/provider/list/hmap.go:143-143]().

**Sources:** [pkg/input/provider/interface.go:47-75](), [pkg/input/provider/list/hmap.go:39-52]()

---

## Supported Input Formats

Nuclei supports a wide array of input formats, particularly for web-based testing where request structure (headers, body, methods) is vital. The `RequestResponse` struct acts as the standard internal representation for these inputs [pkg/input/types/http.go:29-44]().

### 1. API Specifications (OpenAPI & Swagger)
Nuclei can parse OpenAPI 3.0 and Swagger 2.0 specifications to automatically generate test cases for every defined endpoint.

*   **Downloader:** If a URL is provided as a target with `-if openapi` or `-if swagger`, Nuclei uses `SpecDownloader` to fetch the specification, validate it, and save it to a temporary file [pkg/input/formats/openapi/downloader.go:28-131](), [pkg/input/formats/swagger/downloader.go:29-160]().
*   **Request Generation:** The `GenerateRequestsFromSchema` function iterates through `Paths` and `Operations`, generating `http.Request` objects including global security parameters (Auth) [pkg/input/formats/openapi/generator.go:35-133]().
*   **Example Generation:** If examples are missing, Nuclei attempts to generate them based on the schema type (e.g., generating a date for a string with `format: date`) [pkg/input/formats/openapi/examples.go:31-72]().
*   **Validation:** Nuclei tracks missing required parameters and can generate a `vars.yaml` dump to help users provide necessary values for API fuzzing [pkg/input/formats/openapi/generator.go:114-130]().

### 2. Proxify and YAML Multi-doc
The `YamlMultiDocFormat` supports inputs generated by tools like [Proxify](https://github.com/projectdiscovery/proxify). It parses YAML files where multiple request/response pairs are separated by `---` [pkg/input/formats/yaml/multidoc.go:16-18](). It supports mapping headers and bodies into the `HttpRequest` and `HttpResponse` types [pkg/input/formats/yaml/multidoc.go:29-43]().

### 3. YTT (YAML Text Templating)
Nuclei supports `ytt` for advanced input preprocessing. This allows users to use overlays and data values to dynamically modify input files before they are parsed, which is particularly useful for injecting variables into multi-doc YAML inputs [pkg/input/formats/yaml/multidoc.go:59-72]().

| Format | Implementation Class | Mode Flag |
| :--- | :--- | :--- |
| OpenAPI 3.0 | `OpenAPIDownloader` / `openapi.T` | `openapi` |
| Swagger 2.0 | `SwaggerDownloader` | `swagger` |
| Burp Suite | `BurpXMLFormat` | `burp` |
| Postman | `PostmanFormat` | `postman` |
| Proxify YAML | `YamlMultiDocFormat` | `yaml` |

**Sources:** [pkg/input/formats/openapi/generator.go:35-75](), [pkg/input/formats/yaml/multidoc.go:16-40](), [pkg/input/types/http.go:29-44](), [pkg/input/formats/openapi/examples.go:31-72]()

---

## Target Providers

### List-Based Provider (`ListInputProvider`)
The `ListInputProvider` is the default provider for simple lists of URLs, IPs, or CIDRs. It uses a hybrid memory/disk storage mechanism (`hmap`) to handle millions of targets efficiently without exhausting RAM.

*   **Deduplication:** It automatically deduplicates input using `hybrid.HybridMap` [pkg/input/provider/list/hmap.go:68-74]().
*   **Multi-IP Scanning:** If `ScanAllIPs` is enabled, it resolves hostnames and adds every associated A and AAAA record as a separate target [pkg/input/provider/list/hmap.go:171-205]().
*   **IPv6 Preference:** If `IPV6` is enabled, it picks the first AAAA record from DNS data [pkg/input/provider/list/hmap.go:209-222]().

### HTTP-Based Provider (`HttpInputProvider`)
Used for complex formats that include full HTTP metadata. It wraps the `formats` package to parse files like Burp XML or JSONL exports and converts them into `contextargs.MetaInput` objects. This allows Nuclei to perform "Passive" scanning or replaying captured traffic [pkg/protocols/offlinehttp/request.go:41-48]().

**Sources:** [pkg/input/provider/list/hmap.go:39-52](), [pkg/protocols/offlinehttp/request.go:41-48]()

---

## Uncover Integration
Nuclei integrates with the `uncover` library to discover targets from search engines (Shodan, Censys, Fofa, etc.) at runtime [pkg/input/provider/list/hmap.go:26-29]().

### Discovery Sequence

```mermaid
sequenceDiagram
    participant CLI as "Nuclei CLI"
    participant UC as "uncover.Service"
    participant LP as "ListInputProvider"
    participant HE as "hybrid.HybridMap"

    CLI->>UC: "Execute Query (e.g., 'shodan: apache')"
    loop "For each result"
        UC->>LP: "Set(executionId, targetURL)"
        LP->>HE: "Put(targetURL, meta)"
        Note over HE: "Deduplication happens here"
    end
    LP-->>CLI: "Iterate() targets for Engine"
```

**Sources:** [pkg/input/provider/list/hmap.go:26-29](), [pkg/input/provider/list/hmap.go:117-140]()

---

## Technical Implementation Details

### Data Flow: From String to MetaInput
When a target is added via `Set(executionId, value)`, the following logic is applied in `ListInputProvider`:

1.  **Normalization:** Trims whitespace and parses the URL using `urlutil.Parse` [pkg/input/provider/list/hmap.go:144-149]().
2.  **IP Selection:**
    *   If it's a raw IP, it's stored immediately [pkg/input/provider/list/hmap.go:164-169]().
    *   If it's a hostname and `ScanAllIPs` is true, it queries the `Fastdialer` for all DNS records [pkg/input/provider/list/hmap.go:171-180]().
3.  **Storage:** The target is marshaled into a `contextargs.MetaInput` and stored in the `hostMap` [pkg/input/provider/list/hmap.go:157-160]().

### Stream Mode
For extremely large datasets, Nuclei supports a "Stream Mode" using `filekv.FileDB`. This minimizes the initial delay by processing and deduplicating targets in a streaming fashion [pkg/input/provider/list/hmap.go:82-95]().

### Offline HTTP Execution
The `offlinehttp` protocol uses input that includes pre-recorded responses. It attempts to read the response from the `MetaInput.ReqResp` field before falling back to reading from local files [pkg/protocols/offlinehttp/request.go:41-48]().

**Sources:** [pkg/input/provider/list/hmap.go:143-230](), [pkg/input/provider/list/hmap.go:118-124](), [pkg/protocols/offlinehttp/request.go:41-48]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.goreleaser](Dockerfile.goreleaser)

</details>



This page describes the build system, release process, and deployment options for the Nuclei vulnerability scanner. It covers building from source, Docker image construction, and the CI/CD pipelines that manage testing and automated releases.

## 1. Building from Source

Nuclei is written in Go and utilizes a standard Go build toolchain. The project includes a `Makefile` that orchestrates compilation, dependency verification, and testing.

### 1.1 Prerequisites
- **Go Version**: Go 1.27 or newer is required as specified in the builder stage of the `Dockerfile` [[Dockerfile:2-2]()] and used in the release workflows [[.github/workflows/release.yaml:26-28]()].
- **Build Tools**: `build-base` (on Alpine) or equivalent C-compiler tools for certain dependencies [[Dockerfile:4-4]()].

### 1.2 Makefile Targets
The `Makefile` defines several key targets for developers:
- `make verify`: Downloads and verifies Go module dependencies [[Dockerfile:7-7]()].
- `make build`: Compiles the Nuclei CLI binary into `./bin/nuclei` [[Dockerfile:8-8]()].
- `make test`: Runs unit tests with the race detector enabled [[.github/workflows/tests.yaml:60-62]()].
- `make template-validate`: Validates the syntax of existing templates [[.github/workflows/tests.yaml:158-158]()].
- `make integration`: Executes the integration test suite [[.github/workflows/tests.yaml:122-122]()].
- `make functional`: Executes functional tests [[.github/workflows/tests.yaml:146-146]()].

For detailed build instructions, requirements, and compilation flags, see **[Building from Source](#11.1)**.

Sources: [[Dockerfile:1-9]()] [[.github/workflows/tests.yaml:57-62]()] [[.github/workflows/tests.yaml:122-122]()] [[.github/workflows/tests.yaml:146-146]()]

---

## 2. Docker Deployment

Nuclei provides official Docker images based on Alpine Linux. These images are designed to be lightweight while including all necessary dependencies for full protocol support (including headless scanning).

### 2.1 Multi-Stage Build
The `Dockerfile` uses a multi-stage approach to ensure the final image contains only the necessary runtime artifacts:
1.  **Builder Stage**: Uses `golang:1.27-alpine` to compile the binary [[Dockerfile:2-9]()].
2.  **Release Stage**: Uses `alpine:latest` and installs runtime dependencies:
    - `chromium`: Required for the Headless browser protocol [[Dockerfile:13-13]()].
    - `bind-tools`: Provides DNS utilities [[Dockerfile:13-13]()].
    - `ca-certificates`: For secure HTTPS communication [[Dockerfile:13-13]()].
    - The compiled `nuclei` binary is copied to `/usr/local/bin/` [[Dockerfile:14-14]()].

### 2.2 Container Orchestration
A Helm chart is available for deploying Nuclei within Kubernetes environments. Official images are built for multiple architectures including `amd64` and `arm64` using Docker `buildx` [[.goreleaser.yml:57-80]()].

For Docker usage patterns and Helm details, see **[Docker and Kubernetes Deployment](#11.2)**.

Sources: [[Dockerfile:1-16]()] [[.goreleaser.yml:50-80]()]

---

## 3. CI/CD Integration

Nuclei utilizes GitHub Actions for a comprehensive automation pipeline that covers linting, testing, and multi-platform releases.

### 3.1 Pipeline Flow (tests.yaml)
The primary CI workflow executes the following stages:
- **Linting**: Uses `golangci-lint` and `make vet` to enforce code quality [[.github/workflows/tests.yaml:20-32]()].
- **Security**: Runs `CodeQL` analysis [[.github/workflows/tests.yaml:160-201]()] and `govulncheck` [[.github/workflows/govulncheck.yaml:9-30]()] to identify vulnerabilities.
- **Testing**: Executes unit, integration, and functional tests across Ubuntu, Windows, and macOS [[.github/workflows/tests.yaml:34-147]()].
- **Performance**: Tracks performance regressions [[.github/workflows/perf-regression.yaml:8-39]()] and generates flamegraphs [[.github/workflows/flamegraph.yaml:7-61]()].

### 3.2 Release Process
Automated releases are handled by `GoReleaser` [[.goreleaser.yml:1-125]()].
- **PGO (Profile-Guided Optimization)**: The release workflow triggers a PGO generation step [[.github/workflows/generate-pgo.yaml:8-50]()] to optimize the binary using `-pgo=auto` [[.goreleaser.yml:26-26]()]. Real-world CPU profiles are collected by running Nuclei against a target [[.github/workflows/generate-pgo.yaml:31-44]()].
- **Cross-Platform**: Binaries are built for Linux, Windows, and Darwin across multiple architectures (amd64, arm64, 386, arm) [[.goreleaser.yml:15-16]()].

### 3.3 System Mapping: CI to Code
The following diagram illustrates how GitHub Action workflows interact with specific code entities and build tools.

**CI/CD Entity Mapping**
```mermaid
graph TD
    subgraph "GitHub_Actions_Space"
        T_WF["tests.yaml"]
        R_WF["release.yaml"]
        P_WF["generate-pgo.yaml"]
        G_WF["govulncheck.yaml"]
    end

    subgraph "Code_&_Build_Space"
        MK["Makefile"]
        GR[".goreleaser.yml"]
        PGO["cmd/nuclei/default.pgo"]
        MAIN["cmd/nuclei/main.go"]
        TESTS["internal/tests/functional/"]
    end

    T_WF -- "calls" --> MK
    R_WF -- "triggers" --> P_WF
    R_WF -- "configures" --> GR
    P_WF -- "outputs" --> PGO
    G_WF -- "scans" --> MAIN
    GR -- "builds" --> MAIN
    MK -- "runs" --> TESTS
```

For details on the pipeline stages and PGO, see **[CI/CD Integration](#11.3)**.

Sources: [[.github/workflows/tests.yaml:1-201]()] [[.github/workflows/release.yaml:1-40]()] [[.goreleaser.yml:8-30]()] [[.github/workflows/generate-pgo.yaml:15-15]()] [[.github/workflows/govulncheck.yaml:1-30]()]

---

## 4. Build Architecture Overview

The following diagram bridges high-level build concepts to the specific files and configurations used in the Nuclei repository.

**Build System Component Map**
```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        B_SRC["Building from Source"]
        D_IMG["Docker Image"]
        REL["Automated Release"]
        OPT["Optimization (PGO)"]
    end

    subgraph "Code_Entity_(File/Path)"
        F_MK["/Makefile"]
        F_DF["/Dockerfile"]
        F_GR[".goreleaser.yml"]
        F_PGO["cmd/nuclei/default.pgo"]
        F_GH[".github/workflows/"]
    end

    B_SRC <--> F_MK
    D_IMG <--> F_DF
    REL <--> F_GR
    REL <--> F_GH
    OPT <--> F_PGO
    OPT <--> F_GH
```

Sources: [[Dockerfile:1-10]()] [[.goreleaser.yml:1-10]()] [[.github/workflows/release.yaml:1-10]()] [[.github/workflows/generate-pgo.yaml:15-15]()]

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This document provides detailed technical instructions for building Nuclei from source code. Building from source allows for the latest features, custom compilation flags, and development of the engine.

## Prerequisites

Before building Nuclei, ensure the environment meets the following requirements:

- **Go Version**: 1.27 or later is required as specified in the build pipeline [Dockerfile:2]().
- **Git**: For repository cloning and version tracking.
- **Make**: Recommended for executing predefined build targets [Makefile:16-22]().
- **Build Essentials**: Required for CGO-enabled builds and Alpine-based container builds [Dockerfile:4]().

Sources: [Dockerfile:2-4](), [Makefile:1-11]()

## Build Architecture and Data Flow

The build process transforms the Go source code into optimized binaries using specific compilation and linker flags.

### Build Process Flow

```mermaid
graph TD
    subgraph "Source_Space"
        Main["cmd/nuclei/main.go"]
        Pkg["pkg/ (Core Logic)"]
        Internal["internal/ (Runner)"]
    end

    subgraph "Build_Entity_Space_(Makefile)"
        Target_Build["make build"]
        Target_GoBuild["go-build"]
        Target_Verify["make verify"]
    end

    subgraph "Compiler_&_Linker_Space"
        GC["Go Compiler (GOCMD)"]
        LDFLAGS["LDFLAGS (-s -w)"]
        GOFLAGS["GOFLAGS (-v -pgo=auto)"]
        CGO["CGO_ENABLED=0"]
    end

    subgraph "Output_Space"
        Bin["./bin/nuclei"]
        StatsBin["./bin/nuclei-stats"]
    end

    Main --> Target_Build
    Pkg --> Target_Build
    Internal --> Target_Build

    Target_Build --> Target_GoBuild
    Target_GoBuild --> GC
    
    GC --> GOFLAGS
    GC --> LDFLAGS
    GC --> CGO
    
    GOFLAGS --> Bin
    LDFLAGS --> Bin
    CGO --> Bin
    
    Target_Build -- "-tags=stats" --> StatsBin
```

Sources: [Makefile:29-55](), [Dockerfile:1-9]()

## Compilation Flags and Optimization

Nuclei uses specific flags to optimize performance and reduce binary footprint.

### Profile-Guided Optimization (PGO)
The `build` target utilizes `-pgo=auto` [Makefile:39](). This allows the Go compiler to use runtime profiling data to optimize hot code paths, improving the scanning engine's efficiency.

### Linker Flags (LDFLAGS)
The default `LDFLAGS` are set to `-s -w` [Makefile:14]().
- `-s`: Omit the symbol table and debug information.
- `-w`: Omit the DWARF symbol table.
- **Static Linking**: On non-Darwin (macOS) systems, `-extldflags "-static"` is appended to ensure the binary is statically linked and portable across different Linux distributions [Makefile:16-18]().

### Build Environment
- **CGO_ENABLED=0**: Nuclei is built with CGO disabled by default in the `go-build` target to ensure maximum portability and ease of cross-compilation [Makefile:36]().
- **-trimpath**: Removes local file system paths from the resulting binary, enhancing privacy and reproducibility [Makefile:36]().

Sources: [Makefile:9-18](), [Makefile:36-39]()

## Makefile Targets

The Makefile provides a structured interface for building the core engine and auxiliary development tools.

### Core Build Targets

| Target | Output Path | Package Source | Description |
| :--- | :--- | :--- | :--- |
| `build` | `./bin/nuclei` | `cmd/nuclei/main.go` | Production build with PGO enabled [Makefile:39-42](). |
| `build-stats` | `./bin/nuclei-stats` | `cmd/nuclei/main.go` | Build with `-tags=stats` for internal metrics [Makefile:52-55](). |
| `build-test` | `./bin/nuclei.test` | `./cmd/nuclei/` | Compiled test binary for environment-specific testing [Makefile:44-50](). |
| `verify` | N/A | N/A | Runs `go mod verify` to validate dependencies [Makefile:120-121](). |

### Development and Tooling Targets

Nuclei includes several internal tools for template maintenance and JavaScript library generation.

| Target | Purpose | Source |
| :--- | :--- | :--- |
| `devtools-bindgen` | Generates Go-to-JS bindings | `pkg/js/devtools/bindgen/cmd/bindgen/main.go` [Makefile:126-128]() |
| `devtools-tsgen` | Generates TypeScript definitions | `pkg/js/devtools/tsgen/cmd/tsgen/main.go` [Makefile:130-132]() |
| `template-signer` | Tool for signing Nuclei templates | `cmd/tools/signer/main.go` [Makefile:61-63]() |
| `docgen` | Generates documentation and JSON schema | `cmd/docgen/docgen.go` [Makefile:65-75]() |
| `fuzzplayground` | Tool for fuzzing experimentation | `cmd/tools/fuzzplayground/main.go` [Makefile:156-159]() |

Sources: [Makefile:57-159]()

## Testing and Verification Pipeline

The build system includes targets for rigorous testing before deployment.

```mermaid
graph LR
    subgraph "Verification_Logic"
        V1["make verify"] --> V2["make vet"]
        V2 --> V3["make test"]
    end

    subgraph "Functional_Testing"
        F1["make functional"]
        F1_Path["internal/tests/functional"]
    end

    subgraph "Integration_Testing"
        I1["make integration"]
        I1_Path["internal/tests/integration"]
    end

    V3 --> F1
    V3 --> I1
    F1 --- F1_Path
    I1 --- I1_Path
```

- **`make test`**: Runs unit tests with the race detector enabled (by default) and a 1-hour timeout [Makefile:88-91]().
- **`make functional`**: Executes functional tests using the built binary [Makefile:105-112]().
- **`make integration`**: Executes the integration test suite located in `internal/tests/integration` [Makefile:93-94]().
- **`make regression`**: Opt-in HTTP engine scale regression harness for asserting finding parity [Makefile:103]().

Sources: [Makefile:88-112](), [Makefile:120-124]()

## Containerized Build (Dockerfile)

The `Dockerfile` implements a multi-stage build process to minimize the final image size while providing all necessary runtime dependencies.

1.  **Build Stage**: Uses `golang:1.27-alpine`. It installs `build-base`, copies the source, and runs `make verify` followed by `make build` [Dockerfile:1-8]().
2.  **Release Stage**: Uses `alpine:latest`. It installs `chromium` (for headless protocol), `bind-tools` (for DNS protocol), and `ca-certificates` [Dockerfile:11-13]().
3.  **Artifact Transfer**: The compiled `nuclei` binary is copied from the builder stage to `/usr/local/bin/` [Dockerfile:14]().

Sources: [Dockerfile:1-16]()

## Build Artifacts and Git Exclusion

The project is configured to ignore build artifacts to maintain a clean repository state. The following patterns are excluded via `.gitignore`:

- **Binaries**: `/bin/*`, `/nuclei`, `/nuclei-stats*`, and various tool-specific binaries like `/bindgen`, `/tsgen`, `/docgen`, and `/fuzzplayground` [.gitignore:13-32]().
- **Caches**: `**/*-cache`, `**/.cache`, and Go fuzz caches [.gitignore:1-5]().
- **Profiling Data**: `*.prof`, `*.pprof`, `*.mem`, `*.cpu`, and `*.trace` [.gitignore:51-55]().

Sources: [.gitignore:1-55]()

---

# Page: Docker and Kubernetes Deployment

# Docker and Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.goreleaser](Dockerfile.goreleaser)

</details>



This document describes how to deploy Nuclei using Docker and Kubernetes, providing technical details on the multi-stage build process, container image composition, and deployment patterns.

## Overview

Nuclei is designed to be container-native, offering official Docker images that provide a consistent environment for vulnerability scanning. These images bundle the Nuclei engine with essential runtime dependencies like a headless browser and DNS tools, ensuring that complex protocol handlers (e.g., Headless, DNS, SSL) function correctly across different infrastructure providers.

## Docker Image Architecture

The Nuclei Docker image utilizes a multi-stage build process to ensure the final artifact is minimal while containing all necessary runtime libraries.

### Build Process Implementation

```mermaid
graph TD
    subgraph "Build Stage (builder)"
        A["golang:1.27-alpine"] -- "WORKDIR /app" --> B["COPY . /app"]
        B -- "RUN apk add build-base" --> C["make verify"]
        C -- "RUN make build" --> D["/app/bin/nuclei"]
    end

    subgraph "Release Stage (Final Image)"
        E["alpine:latest"] -- "apk add --no-cache" --> F["bind-tools, chromium, ca-certificates"]
        D -- "COPY --from=builder" --> G["/usr/local/bin/nuclei"]
        F --> H["ENTRYPOINT ['nuclei']"]
        G --> H
    end

    style A stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```

The build process is defined in the project's `Dockerfile`:
1.  **Builder Stage**: Uses `golang:1.27-alpine` as the base [Dockerfile:2](). It installs `build-base` [Dockerfile:4](), copies the source [Dockerfile:6](), and executes `make verify` and `make build` [Dockerfile:7-8]() to produce the binary in `/app/bin/nuclei`.
2.  **Release Stage**: Uses `alpine:latest` [Dockerfile:11](). It installs specific runtime dependencies required for various protocol executors [Dockerfile:13]() and copies the binary from the builder [Dockerfile:14]().

Sources: [Dockerfile:1-16]()

### Container Image Contents

The image is curated to support the full breadth of Nuclei's protocol handlers:

| Component | Purpose | Code Reference |
| :--- | :--- | :--- |
| `nuclei` | The core engine and CLI binary. | [Dockerfile:14](), [Dockerfile.goreleaser:10]() |
| `chromium` | Required for the **Headless Browser Protocol** [4.7] to render JavaScript and interact with DOM. | [Dockerfile:13](), [Dockerfile.goreleaser:9]() |
| `bind-tools` | Provides DNS utilities (like `dig`) used by the **DNS Protocol** [4.2] handlers. | [Dockerfile:13](), [Dockerfile.goreleaser:9]() |
| `ca-certificates` | Essential for **HTTP Protocol** [4.1] and **SSL/TLS Protocol** [4.4] over encrypted connections. | [Dockerfile:13](), [Dockerfile.goreleaser:9]() |

The image defines `nuclei` as the `ENTRYPOINT` [Dockerfile:16](), allowing the container to accept all standard Nuclei CLI flags as arguments.

Sources: [Dockerfile:11-16](), [Dockerfile.goreleaser:1-12]()

## Distribution and Multi-Arch Support

Nuclei uses `GoReleaser` to automate the creation of multi-architecture Docker images, targeting `linux/amd64` and `linux/arm64`.

### GoReleaser Configuration

The `.goreleaser.yml` file defines how images are built and tagged:
*   **Build Environment**: Uses `CGO_ENABLED=0` and `GOEXPERIMENT=greenteagc` for the CLI build [.goreleaser.yml:13-14]().
*   **Architectures**: Supports `amd64` [.goreleaser.yml:65]() and `arm64` [.goreleaser.yml:80](). Note that 32-bit (`386`) is explicitly commented out/excluded because Chromium (required for headless) does not support it on Alpine [.goreleaser.yml:81-96]().
*   **Optimization**: Uses `-trimpath` and `-pgo=auto` (Profile-Guided Optimization) to maximize binary performance [.goreleaser.yml:25-26]().
*   **Metadata**: The `Dockerfile.goreleaser` adds OCI labels including authors, description, license, and project URL [Dockerfile.goreleaser:3-7]().

### Tagging Strategy

```mermaid
flowchart LR
    subgraph "Manifest: projectdiscovery/nuclei"
        V["{{ .Tag }}"]
        M["v{{ .Major }}.{{ .Minor }}"]
        MAJ["v{{ .Major }}"]
        L["latest"]
    end

    V --> AMD["linux/amd64"]
    V --> ARM["linux/arm64"]
    
    subgraph "Image Templates"
        AMD_T["{{ .Tag }}-amd64"]
        ARM_T["{{ .Tag }}-arm64"]
    end
    
    AMD_T -.-> AMD
    ARM_T -.-> ARM
```

Images are pushed to Docker Hub under the `projectdiscovery/nuclei` namespace. Manifests are created to link architecture-specific images (e.g., `-amd64` and `-arm64`) under a single multi-arch tag [.goreleaser.yml:98-114]().

Sources: [.goreleaser.yml:8-30](), [.goreleaser.yml:50-115](), [Dockerfile.goreleaser:1-12]()

## Kubernetes Deployment

While the repository provides the container primitives, deployment in Kubernetes typically involves the official Helm chart or Job-based execution for scanning workflows.

### Deployment Patterns

1.  **One-off Scans (K8s Jobs)**: Ideal for CI/CD or scheduled scans.
    ```yaml
    apiVersion: batch/v1
    kind: Job
    metadata:
      name: nuclei-scan
    spec:
      template:
        spec:
          containers:
          - name: nuclei
            image: projectdiscovery/nuclei:latest
            args: ["-u", "https://example.com", "-o", "/output/results.json"]
            volumeMounts:
            - name: output
              mountPath: /output
          restartPolicy: Never
          volumes:
          - name: output
            emptyDir: {}
    ```

2.  **Persistent Template Storage**: To avoid re-downloading templates on every pod start, it is recommended to use a `PersistentVolumeClaim` mounted to the default template directory (usually `/root/.config/nuclei/nuclei-templates`).

3.  **Resource Limits**: Because `chromium` is included for headless scanning [Dockerfile:13](), pods should be provisioned with sufficient memory. Headless operations often require a minimum of 2Gi RAM to remain stable under high concurrency.

### CI/CD Integration

The project automates the Docker release cycle via `GoReleaser` hooks [.goreleaser.yml:4-6](). When a new tag is pushed, the system automatically builds the binaries, creates the Docker images using `buildx` [.goreleaser.yml:57](), and announces the release to Slack and Discord [.goreleaser.yml:116-125]().

Sources: [.goreleaser.yml:4-6](), [.goreleaser.yml:50-60](), [.goreleaser.yml:116-125](), [Dockerfile:13-16]()

---

# Page: CI/CD Integration

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/memogen.yaml](.github/workflows/memogen.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [cmd/memogen/function.tpl](cmd/memogen/function.tpl)
- [cmd/nuclei/main_benchmark_test.go](cmd/nuclei/main_benchmark_test.go)
- [cmd/nuclei/main_leak_test.go](cmd/nuclei/main_leak_test.go)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-mixed.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-mixed.yaml)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-raw.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-raw.yaml)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto.yaml)
- [cmd/nuclei/testdata/leaktest/basic-http.yaml](cmd/nuclei/testdata/leaktest/basic-http.yaml)

</details>



## Purpose and Scope

This document details the automated workflows and integration patterns used within the Nuclei codebase to ensure software quality, performance stability, and streamlined release management. It covers the GitHub Actions infrastructure, including the primary testing pipelines, performance regression tracking, Profile-Guided Optimization (PGO), and automated release procedures.

For information about building Nuclei from source manually, see [Building from Source](11.1). For general Docker usage, see [Docker Deployment](11.2).

---

## GitHub Actions Pipelines

Nuclei utilizes a comprehensive suite of GitHub Actions to validate every change. The primary entry point for these checks is the `tests.yaml` workflow.

### The Testing Lifecycle (`tests.yaml`)

The `tests.yaml` workflow is triggered on every push to the `dev` branch and on all pull requests involving Go files or module changes [.github/workflows/tests.yaml:3-13](). It implements a multi-stage pipeline:

1.  **Linting**: Executes `golangci-lint` to enforce code style and catch common errors [.github/workflows/tests.yaml:20-28](). It also runs `make vet` as a platform-independent check [.github/workflows/tests.yaml:32]().
2.  **Core Tests**: Runs `make build` and `make test` across Linux, Windows, and macOS [.github/workflows/tests.yaml:34-57](). On Ubuntu, it specifically enables the data-race detector [.github/workflows/tests.yaml:60-64]().
3.  **Scale Regression**: Executes a hermetic HTTP-engine scale test that asserts finding parity across diverse template sets while standing up many loopback hosts [.github/workflows/tests.yaml:73-84](). This utilizes `go test -tags=regression` and targets `TestScaleRegression` in `lib/tests` [.github/workflows/tests.yaml:80]().
4.  **Downstream Validation**:
    *   **SDK**: Validates that Nuclei can be used as a library by running example code in `examples/simple/` [.github/workflows/tests.yaml:86-98]().
    *   **Integration Tests**: Executes `make integration` to verify protocol-level correctness [.github/workflows/tests.yaml:107-125]().
    *   **Functional Tests**: Runs `make functional` to ensure CLI features work as expected [.github/workflows/tests.yaml:127-146]().
    *   **Template Validation**: Runs `make template-validate` to ensure internal templates adhere to the schema [.github/workflows/tests.yaml:148-158]().
5.  **Security & Analysis**:
    *   **CodeQL**: Performs static analysis for security vulnerabilities [.github/workflows/tests.yaml:160-174](). It includes a specific `jq` filter to ignore expected false positives in `internal/fuzzplayground` [.github/workflows/tests.yaml:184-196]().

### Workflow Dependency Graph

```mermaid
graph TD
    Push["Push / PR Event"] --> Lint["Job: Lint<br/>golangci-lint & make vet"]
    Lint --> CoreTests["Job: Tests<br/>make build/test/regression"]
    
    subgraph "Parallel Validation"
        CoreTests --> SDK["Job: Run example SDK"]
        CoreTests --> Integration["Job: Integration tests<br/>make integration"]
        CoreTests --> Functional["Job: Functional tests<br/>make functional"]
        CoreTests --> Validate["Job: Template validate"]
        CoreTests --> CodeQL["Job: CodeQL analysis"]
    end
    
    subgraph "Maintenance"
        CoreTests --> ReleaseTest["Job: Release test"]
    end
```

Sources: [.github/workflows/tests.yaml:1-209]()

---

## Performance and Optimization Tracking

Nuclei maintains high performance through automated regression testing and compiler optimizations.

### Performance Regression Tracking

The `perf-regression.yaml` workflow monitors the execution speed and memory efficiency of the `RunEnumeration` process.

*   **Mechanism**: It builds a test binary using `make build-test` and executes Go benchmarks using `./bin/nuclei.test -test.run - -test.bench=. -test.benchmem ./cmd/nuclei/` [.github/workflows/perf-regression.yaml:17-18]().
*   **Data Flow**: Benchmark results are piped to a temporary file and processed by `benchmark-action/github-action-benchmark` [.github/workflows/perf-regression.yaml:18-30]().
*   **Baseline**: Results are compared against a stored `benchmark-data.json` in the GitHub Actions cache [.github/workflows/perf-regression.yaml:21-34]().
*   **Code Implementation**: Benchmarks are defined in `cmd/nuclei/main_benchmark_test.go`, which uses `runner.New(options)` and `nucleiRunner.RunEnumeration()` to measure performance [cmd/nuclei/main_benchmark_test.go:148-176]().

### Profile-Guided Optimization (PGO)

Nuclei uses Go's PGO to optimize the binary based on real-world usage patterns. The `generate-pgo.yaml` workflow automates this:

1.  **Profiling**: A specialized run of Nuclei is executed against a honey target (`https://honey.scanme.sh`) with high concurrency (`-concurrency=250`) and various protocols enabled (`-code -dast -file -headless`) [.github/workflows/generate-pgo.yaml:16-41]().
2.  **Collection**: The CPU profile is captured via the `-profile-mem` flag (which Nuclei uses to dump both CPU and memory profiles) [.github/workflows/generate-pgo.yaml:42]().
3.  **Artifact**: The resulting `.cpu` profile is moved to `cmd/nuclei/default.pgo` and uploaded as an artifact [.github/workflows/generate-pgo.yaml:45-50]().

### Performance Data Flow

```mermaid
graph LR
    subgraph "PGO_Generation"
        PGO_Workflow[".github/workflows/generate-pgo.yaml"] -- "Run nuclei -profile-mem" --> RawProfile["nuclei-profile.cpu"]
        RawProfile -- "mv" --> PGOFile["cmd/nuclei/default.pgo"]
    end

    subgraph "Compilation"
        PGOFile -- "Automatic PGO" --> GoCompiler["Go Compiler"]
        GoCompiler --> OptimizedBinary["nuclei (Optimized)"]
    end

    subgraph "Regression_Check"
        Perf_Workflow[".github/workflows/perf-regression.yaml"] -- "make build-test" --> TestBinary["nuclei.test"]
        TestBinary -- "Benchmark RunEnumeration" --> BenchOut["bench.out"]
        BenchOut -- "github-action-benchmark" --> Cache["benchmark-data.json"]
    end
```

Sources: [.github/workflows/generate-pgo.yaml:1-50](), [.github/workflows/perf-regression.yaml:1-39](), [cmd/nuclei/main_benchmark_test.go:145-212]()

---

## Automated Releases

The release process is fully automated and triggered by Git tags [.github/workflows/release.yaml:4-6]().

### Release Workflow (`release.yaml`)

1.  **PGO Requirement**: The release job depends on a fresh PGO profile generated by the `pgo` job [.github/workflows/release.yaml:10-16]().
2.  **Binary Compilation**: `goreleaser` is used to build binaries. The workflow downloads the `pgo` artifact and places it in `cmd/nuclei/` before building [.github/workflows/release.yaml:22-25]().
3.  **Optimization**: The build process utilizes the `default.pgo` file generated in the previous step to perform profile-guided optimization [.github/workflows/release.yaml:10-16]().
4.  **Docker Distribution**: The workflow logs into Docker Hub using secrets and triggers the release via `projectdiscovery/actions/goreleaser` [.github/workflows/release.yaml:29-40]().

Sources: [.github/workflows/release.yaml:1-40]()

---

## Maintenance and Security Checks

### Dependency Management
`dependabot.yml` is configured to perform weekly updates for:
*   **Go Modules**: Specifically grouped for `projectdiscovery/*` dependencies [.github/dependabot.yml:3-21]().
*   **GitHub Actions**: Updates for workflow actions [.github/dependabot.yml:23-36]().

### Vulnerability and Hygiene
*   **govulncheck**: Scans the codebase weekly for known vulnerabilities in dependencies using `go tool govulncheck` and uploads SARIF results to GitHub Security [.github/workflows/govulncheck.yaml:4-30]().
*   **Typos**: A dedicated workflow using `crate-ci/typos` checks for spelling errors in the repository [.github/workflows/typos.yaml:14-20]().
*   **Compatibility Checks**: Runs for Dependabot PRs to ensure no regressions in release testing [.github/workflows/compat-checks.yaml:10-20]().
*   **Stale Management**: Automatically marks and closes inactive issues and pull requests after 90 days of inactivity [.github/workflows/stale.yaml:1-40]().

### Code Generation Automation
*   **Memoization**: The `memogen.yaml` workflow automatically updates memoized functions for JavaScript libraries in `pkg/js/libs/` when library code or the `memogen` tool changes [.github/workflows/memogen.yaml:1-30]().
*   **Documentation**: The `generate-docs.yaml` workflow ensures `SYNTAX-REFERENCE.md` and `nuclei-jsonschema.json` are in sync with the code by running `make syntax-docs` and committing changes [.github/workflows/generate-docs.yaml:1-27]().

Sources: [.github/dependabot.yml:1-36](), [.github/workflows/govulncheck.yaml:1-30](), [.github/workflows/typos.yaml:1-20](), [.github/workflows/memogen.yaml:1-30](), [.github/workflows/generate-docs.yaml:1-27](), [.github/workflows/stale.yaml:1-40]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [pkg/core/workflow_execute.go](pkg/core/workflow_execute.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache.go](pkg/protocols/common/hosterrorscache/hosterrorscache.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go](pkg/protocols/common/hosterrorscache/hosterrorscache_test.go)
- [pkg/protocols/file/request.go](pkg/protocols/file/request.go)
- [pkg/protocols/http/request_test.go](pkg/protocols/http/request_test.go)
- [pkg/templates/cluster.go](pkg/templates/cluster.go)
- [pkg/templates/cluster_test.go](pkg/templates/cluster_test.go)
- [pkg/workflows/workflows.go](pkg/workflows/workflows.go)

</details>



This document describes Nuclei's testing infrastructure, quality assurance processes, and continuous integration pipeline. It provides an overview of the different test types, their purposes, and how they are orchestrated to ensure the reliability of the scanning engine.

For detailed guidance on writing integration tests, see [Integration Test Framework](#12.1). For instructions on running tests and writing test cases, see [Writing and Running Tests](#12.2).

---

## Testing Philosophy and Overview

Nuclei employs a multi-layered testing strategy to ensure reliability across different protocols (HTTP, DNS, TCP, etc.) and environments. The testing infrastructure is designed to:

- **Validate Protocol Handlers**: Ensure each protocol (HTTP, DNS, SSL, etc.) correctly executes requests and processes responses.
- **Detect Regressions**: Early detection through unit, integration, and functional tests.
- **Support Template Evolution**: Validate that engine changes do not break existing YAML templates via template validation.
- **Enforce Code Quality**: Use static analysis, race detection, and vulnerability scanning for dependencies.

The core testing logic is driven by the Go `testing` package and specialized shell scripts/tools orchestrated via GitHub Actions.

---

## CI/CD Pipeline Architecture

The testing pipeline is automated through GitHub Actions, primarily defined in `.github/workflows/tests.yaml` [.github/workflows/tests.yaml:1-205]().

### Primary Test Workflow

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(push, PR, dispatch)"]
    
    Lint["Lint Job<br/>golangci-lint & make vet"]
    
    Tests["Tests Job<br/>Matrix: OS (Ubuntu, Win, macOS)"]
    TestBuild["make build"]
    TestRun["Unit Tests (make test)"]
    ScaleReg["Scale Regression<br/>TestScaleRegression"]
    
    Integration["Integration Tests<br/>make integration"]
    Functional["Functional Tests<br/>make functional"]
    
    Validate["Template Validation<br/>make template-validate"]
    CodeQL["Security Analysis<br/>CodeQL & govulncheck"]
    
    Trigger --> Lint
    Lint --> Tests
    
    Tests --> TestBuild
    TestBuild --> TestRun
    TestRun --> ScaleReg
    
    Tests --> Integration
    Tests --> Functional
    Tests --> Validate
    Tests --> CodeQL
```

**Sources**: [.github/workflows/tests.yaml:20-160](), [.github/workflows/govulncheck.yaml:1-30]()

---

## Test Types and Coverage

### Unit and Race Tests
Unit tests cover individual components in isolation. Nuclei uses the Go race detector on Ubuntu runners to identify concurrency issues [.github/workflows/tests.yaml:60-64]().

### Integration and Functional Tests
Integration tests validate end-to-end functionality by running Nuclei against controlled targets. Functional tests specifically verify CLI behavior and flags. Both are run across a cross-platform matrix (Linux, Windows, macOS) [.github/workflows/tests.yaml:112-116, 132-136]().

### Scale Regression
A specialized "Scale Regression" suite stands up many loopback hosts to assert finding parity and connection-reuse efficiency under load [.github/workflows/tests.yaml:73-84](). This suite exercises diverse template sets including cookie-reuse and HTTP-to-HTTPS trackers [.github/workflows/tests.yaml:73-78]().

### Security and Compatibility
- **CodeQL**: Scans for code-level vulnerabilities, with custom filtering for the `fuzzplayground` mock server [.github/workflows/tests.yaml:160-201]().
- **govulncheck**: Weekly scans for known vulnerabilities in Go dependencies using `sarif` output for GitHub security alerts [.github/workflows/govulncheck.yaml:1-30]().
- **Spell Check**: Automated typo detection via `typos.yaml` [.github/workflows/typos.yaml:1-20]().

---

## Performance and Quality Infrastructure

### Profile-Guided Optimization (PGO)
Nuclei generates PGO profiles by running the scanner against a honey-target (`https://honey.scanme.sh`) with diverse protocols (code, dast, headless) enabled [.github/workflows/generate-pgo.yaml:15-45](). These profiles (`default.pgo`) are then used during the release build to optimize binary performance [.github/workflows/release.yaml:10-25]().

### Host Error Caching Quality
The `hosterrorscache` package includes extensive tests to ensure that the scanner correctly skips unresponsive hosts while avoiding false positives from transient network issues or parent context cancellations [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go:19-120](). It handles normalization of cache keys for different URL formats [pkg/protocols/common/hosterrorscache/hosterrorscache.go:88-117]().

### Performance Regression Tracking
A dedicated workflow runs benchmarks (e.g., `RunEnumeration`) and tracks results over time using `github-action-benchmark` to detect speed regressions [.github/workflows/perf-regression.yaml:1-39]().

---

## Mapping Quality Processes to Code

The following diagrams map high-level QA concepts to specific code entities and CI triggers.

### System Quality Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Vulnerability Scanning"]
        B["Concurrency Safety"]
        C["Host Resilience"]
        D["Release Quality"]
    end

    subgraph "Code Entity Space"
        A1["govulncheck"]
        B1["make test RACE=true"]
        C1["hosterrorscache.Cache"]
        D1["default.pgo"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -->|".github/workflows/govulncheck.yaml"| CI
    B1 -->|".github/workflows/tests.yaml"| CI
    C1 -->|"pkg/protocols/common/hosterrorscache/"| CI
    D1 -->|".github/workflows/generate-pgo.yaml"| CI
```

### Protocol Execution Testing
```mermaid
graph LR
    subgraph "Natural Language Space"
        E["End-to-End Logic"]
        F["Clustering Logic"]
        G["Workflow Recursion"]
    end

    subgraph "Code Entity Space"
        E1["testutils.NewMockExecuterOptions"]
        F1["templates.Cluster"]
        G1["Engine.runWorkflowStep"]
    end

    E --- E1
    F --- F1
    G --- G1

    E1 -->|"pkg/protocols/http/request_test.go"| QA
    F1 -->|"pkg/templates/cluster.go"| QA
    G1 -->|"pkg/core/workflow_execute.go"| QA
```

**Sources**: [.github/workflows/tests.yaml:60-64](), [pkg/protocols/common/hosterrorscache/hosterrorscache.go:42-47](), [.github/workflows/generate-pgo.yaml:15](), [.github/workflows/govulncheck.yaml:1-5](), [pkg/protocols/http/request_test.go:78-81](), [pkg/templates/cluster.go:46](), [pkg/core/workflow_execute.go:50]()

---

## Debugging and Troubleshooting

Nuclei provides internal testing utilities and flags to assist in troubleshooting:
- **Mock Executer Options**: Used in tests to simulate a full execution environment [pkg/protocols/http/request_test.go:78-81]().
- **Interactive Testing**: Integration tests often use `httptest.NewServer` to provide dynamic responses for matcher and extractor validation [pkg/protocols/http/request_test.go:65-76]().
- **SDK Examples**: The CI pipeline validates that SDK examples in `examples/simple/` remain functional [.github/workflows/tests.yaml:86-106]().

For details, see [Integration Test Framework](#12.1) and [Writing and Running Tests](#12.2).

---

# Page: Integration Test Framework

# Integration Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tests/integration/code_test.go](internal/tests/integration/code_test.go)
- [internal/tests/integration/http_test.go](internal/tests/integration/http_test.go)
- [internal/tests/integration/javascript_http_test.go](internal/tests/integration/javascript_http_test.go)
- [internal/tests/integration/javascript_krbroast_test.go](internal/tests/integration/javascript_krbroast_test.go)
- [internal/tests/integration/javascript_test.go](internal/tests/integration/javascript_test.go)
- [internal/tests/integration/matcher-status_test.go](internal/tests/integration/matcher-status_test.go)
- [internal/tests/integration/runner_test.go](internal/tests/integration/runner_test.go)
- [internal/tests/integration/testdata/protocols/code/dast-unsigned.yaml](internal/tests/integration/testdata/protocols/code/dast-unsigned.yaml)
- [internal/tests/integration/testdata/protocols/http/tls-metadata.yaml](internal/tests/integration/testdata/protocols/http/tls-metadata.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml](internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-denied.yaml](internal/tests/integration/testdata/protocols/javascript/http-denied.yaml)
- [internal/tests/integration/testdata/protocols/javascript/http-get.yaml](internal/tests/integration/testdata/protocols/javascript/http-get.yaml)
- [internal/tests/integration/testdata/workflow/race-context-share-template-1.yaml](internal/tests/integration/testdata/workflow/race-context-share-template-1.yaml)
- [internal/tests/integration/testdata/workflow/race-context-share-template-2.yaml](internal/tests/integration/testdata/workflow/race-context-share-template-2.yaml)
- [internal/tests/integration/testdata/workflow/race-context-share-workflow.yaml](internal/tests/integration/testdata/workflow/race-context-share-workflow.yaml)
- [internal/tests/integration/workflow_test.go](internal/tests/integration/workflow_test.go)
- [pkg/core/workflow_execute_test.go](pkg/core/workflow_execute_test.go)
- [pkg/js/generated/go/libhttp/http.go](pkg/js/generated/go/libhttp/http.go)
- [pkg/js/generated/ts/http.ts](pkg/js/generated/ts/http.ts)
- [pkg/js/generated/ts/index.ts](pkg/js/generated/ts/index.ts)
- [pkg/js/libs/http/http.go](pkg/js/libs/http/http.go)
- [pkg/js/libs/http/http_test.go](pkg/js/libs/http/http_test.go)
- [pkg/protocols/file/request_test.go](pkg/protocols/file/request_test.go)
- [pkg/protocols/http/operators.go](pkg/protocols/http/operators.go)
- [pkg/protocols/http/tls_metadata.go](pkg/protocols/http/tls_metadata.go)
- [pkg/protocols/http/tls_metadata_test.go](pkg/protocols/http/tls_metadata_test.go)

</details>



## Purpose and Scope

This document describes Nuclei's integration test framework, which validates the end-to-end functionality of protocol handlers, template processing, and output generation. The framework executes real Nuclei scans against test targets and mock servers to ensure that all protocols, matchers, extractors, and output mechanisms work correctly.

The system is designed to catch regressions in core logic and identify concurrency issues by running the scanner with Go's race detector enabled.

---

## Overview

The integration test framework consists of three primary layers:

1.  **Test Orchestrator Script** (`integration_tests/run.sh`): A shell script that manages the build process, environment preparation, and execution flow.
2.  **Go Integration Tests** (`internal/tests/integration`): A suite of Go-based tests that use `dockertest` or `httptest` to spin up live targets (Redis, MySQL, HTTP servers) and run templates against them [internal/tests/integration/javascript_test.go:14-17]().
3.  **Test Utility Package** (`internal/tests/testutils`): Provides helper functions like `RunNucleiTemplateAndGetResults` to execute Nuclei programmatically and parse results for validation [internal/tests/integration/http_test.go:102-108]().

The framework validates all major protocol handlers (HTTP, DNS, Network, SSL, WebSocket, Code, JavaScript, Headless) by executing templates against targets and verifying the `output.ResultEvent` objects [pkg/protocols/http/operators.go:184-210]().

**Sources:** [internal/tests/integration/javascript_test.go:32-57](), [internal/tests/integration/http_test.go:33-98](), [internal/tests/integration/code_test.go:32-45]()

---

## Test Execution Pipeline

The integration test pipeline follows a strict build-prepare-execute flow, typically triggered via `make integration`.

### Build and Preparation
The orchestrator compiles the `nuclei` binary with the `-race` flag. For protocols requiring signed templates (Code and JavaScript), the framework includes a `signer` initialization step to sign test fixtures before execution [internal/tests/integration/code_test.go:54-119]().

### Execution with Mock Servers
Nuclei utilizes `httptest.NewServer` extensively to simulate vulnerable endpoints [internal/tests/integration/javascript_http_test.go:15-47](). For more complex protocols like SSH, Redis, or Postgres, the framework uses Docker containers via `dockertest` [internal/tests/integration/javascript_test.go:72-78]().

```go
// Example of a Docker-based integration test for Postgres
func (j *javascriptPostgresPassBrute) Execute(filePath string) error {
	return runJavascriptDockerCase(filePath, newJavascriptDockerSpec("5432/tcp", &dockertest.RunOptions{
		Repository: "postgres",
		Tag:        "13",
		Env: []string{
			"POSTGRES_INITDB_ARGS=--auth-host=md5 --auth-local=trust",
			"POSTGRES_PASSWORD=postgres",
			"POSTGRES_USER=postgres",
		},
	}, javascriptDatabaseReadyTimeout, 0, postgresReadyCheck("postgres", "postgres")), 1, 2)
}
```
[internal/tests/integration/javascript_test.go:158-170]()

**Sources:** [internal/tests/integration/javascript_test.go:115-120](), [internal/tests/integration/javascript_http_test.go:49-62](), [internal/tests/integration/code_test.go:77-82]()

---

## Integration Test Architecture

The following diagram bridges the high-level test concepts to the specific code entities responsible for execution.

### Logic to Code Entity Mapping
Title: Integration Test Entity Map
```mermaid
graph TB
    subgraph "Orchestration (Natural Language Space)"
        "Run Script"["Run Script"]
        "Test Case Definition"["Test Case Definition"]
        "Docker Target"["Docker Target"]
    end

    subgraph "Code Entity Space (internal/tests/integration)"
        RunScript["run.sh"]
        JSTests["jsTestcases slice"]
        HTTPTests["httpTestcases slice"]
        DockerSpec["javascriptDockerSpec struct"]
        ReadyCheck["javascriptDockerReadyCheck func"]
    end

    subgraph "Nuclei Execution (internal/tests/testutils)"
        NucleiRun["RunNucleiTemplateAndGetResults"]
        NucleiEnvRun["RunNucleiArgsWithEnvAndGetResults"]
        DefaultOpts["DefaultOptions"]
    end

    "Run Script" --> RunScript
    "Test Case Definition" --> JSTests
    "Test Case Definition" --> HTTPTests
    "Docker Target" --> DockerSpec
    
    JSTests --> DockerSpec
    DockerSpec --> ReadyCheck
    JSTests --> NucleiRun
    HTTPTests --> NucleiRun
    JSTests --> NucleiEnvRun
    NucleiEnvRun --> DefaultOpts
```
**Sources:** [internal/tests/integration/javascript_test.go:32-70](), [internal/tests/integration/http_test.go:33-98](), [internal/tests/integration/code_test.go:140-145]()

---

## Test Case Structure

Tests are organized into protocol-specific files. Each test typically follows a pattern of setup, execution, and assertion.

### Protocol Execution (Flow and Multi-Protocol)
For complex logic like `workflow` or `javascript` orchestration, tests use a mock `Engine` and `ScanContext` directly to validate branching logic [pkg/core/workflow_execute_test.go:28-33]().

- **Workflow Execution**: Validates that subtemplates and matchers correctly chain execution [pkg/core/workflow_execute_test.go:62-88]().
- **JavaScript Flow**: Exercises the `nuclei/http` library within a JS runtime to verify cookie jar reuse and redirect following [internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml:12-19]().

### Example: JavaScript Protocol Integration
The `jsTestcases` slice defines a list of `integrationCase` objects, mapping a YAML template to a specific execution logic [internal/tests/integration/javascript_test.go:32-57]().

**Sources:** [pkg/core/workflow_execute_test.go:90-114](), [internal/tests/integration/javascript_test.go:32-57](), [internal/tests/integration/testdata/protocols/javascript/http-client-flow.yaml:1-30]()

---

## Data Flow: Test Execution
Title: Protocol Test Data Flow
```mermaid
sequenceDiagram
    participant IT as "integration_test.go"
    participant DK as "Docker / httptest"
    participant TU as "testutils / NucleiEngine"
    participant EX as "Protocol Request"

    IT->>DK: Start Container/Server
    IT->>TU: RunNucleiTemplateAndGetResults(template, target)
    TU->>TU: Load Template & Signers
    TU->>EX: Execute(context)
    EX->>DK: Send Request (HTTP/TCP/etc)
    DK-->>EX: Return Response
    EX->>EX: Match(data, matcher)
    EX-->>TU: Return InternalEvent
    TU-->>IT: Return []string (Results)
    IT->>IT: expectResultsCount(results, n)
```
**Sources:** [internal/tests/integration/http_test.go:127-132](), [internal/tests/integration/javascript_test.go:104-110](), [pkg/protocols/http/operators.go:22-49]()

---

## JavaScript Library Validation

A critical part of the integration framework is validating the JavaScript runtime libraries (`nuclei/http`, `nuclei/redis`, etc.).

- **Network Policy Enforcement**: Tests ensure that the `nuclei/http` library respects global network policies, such as blocking requests to internal IP ranges [internal/tests/integration/testdata/protocols/javascript/http-denied.yaml:12-20]().
- **Protocol State Reuse**: JavaScript clients reuse the scan's `fastdialer` via `protocolstate` to maintain host-policy consistency [pkg/js/libs/http/http.go:4-7]().
- **Library Mapping**: The `gojs.NewGojaModule` system maps Go functions (e.g., `lib_http.Get`) to JavaScript-accessible functions [pkg/js/generated/go/libhttp/http.go:15-35]().

**Sources:** [pkg/js/libs/http/http.go:159-161](), [pkg/js/generated/go/libhttp/http.go:10-35](), [internal/tests/integration/testdata/protocols/javascript/http-denied.yaml:1-33]()

---

## Key Functions and Types

### RunNucleiTemplateAndGetResults
The primary entry point for executing a scan against a target in a test environment. It wraps the CLI execution and returns the raw output strings [internal/tests/integration/http_test.go:103-107]().

### expectResultsCount
A helper used to assert that the number of findings matches the expected vulnerability count for a specific test case [internal/tests/integration/javascript_test.go:109-110]().

### File Protocol Testing
Tests for the `file` protocol simulate local file system scanning, including recursive directory traversal and archive (ZIP/GZIP) inspection [pkg/protocols/file/request_test.go:50-69]().

**Sources:** [pkg/protocols/file/request_test.go:81-102](), [internal/tests/integration/code_test.go:127-134](), [pkg/protocols/http/operators.go:154-156]()

---

# Page: Writing and Running Tests

# Writing and Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [cmd/nuclei/main_benchmark_test.go](cmd/nuclei/main_benchmark_test.go)
- [cmd/nuclei/main_leak_test.go](cmd/nuclei/main_leak_test.go)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-mixed.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-mixed.yaml)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-raw.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto-raw.yaml)
- [cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto.yaml](cmd/nuclei/testdata/benchmark/multiproto/basic-template-multiproto.yaml)
- [cmd/nuclei/testdata/leaktest/basic-http.yaml](cmd/nuclei/testdata/leaktest/basic-http.yaml)
- [internal/tests/functional/testdata/testcases.txt](internal/tests/functional/testdata/testcases.txt)
- [pkg/catalog/index/filter.go](pkg/catalog/index/filter.go)
- [pkg/catalog/index/filter_bench_test.go](pkg/catalog/index/filter_bench_test.go)
- [pkg/catalog/index/filter_test.go](pkg/catalog/index/filter_test.go)

</details>



## Purpose and Scope

This document provides a technical guide for writing and executing tests within the Nuclei codebase. It covers unit tests, integration tests, and functional tests, detailing the infrastructure used to ensure protocol reliability, template accuracy, and CLI stability.

Nuclei uses a multi-layered testing strategy to validate the engine's ability to handle diverse security scanning scenarios across various protocols (HTTP, DNS, Network, SSL, etc.).

## Test Types Overview

Nuclei employs four primary testing methodologies, coordinated through the root `Makefile` and automated via GitHub Actions.

| Test Type | Location | Execution Command | Purpose |
|-----------|----------|------------------|---------|
| **Unit Tests** | Distributed across packages | `make test` | Validates individual functions and logic with race detection. |
| **Integration Tests** | `cmd/integration-test/` | `make integration` | Validates end-to-end template execution against live/mock targets. |
| **Functional Tests** | `cmd/functional-test/` | `make functional` | Validates CLI behavior, flag parsing, and output formatting. |
| **Scale Regression** | `lib/tests/` | `make regression` | Asserts performance and parity across many loopback hosts. |

**Sources:** [.github/workflows/tests.yaml:34-147](), [.github/workflows/tests.yaml:79-84]()

## Unit Testing

Unit tests reside in `*_test.go` files within the same package as the code they validate. They are executed using the Go testing toolchain with the race detector enabled on Linux environments to identify concurrency issues in the engine's parallel execution model.

### Key Unit Test Locations
- **SDK Integration:** [lib/sdk_test.go:1-122]() validates programmatic usage via `NewNucleiEngineCtx` and `NewThreadSafeNucleiEngineCtx`.
- **Context Cancellation:** [lib/sdk_test.go:15-39]() ensures that canceling the `context.Context` correctly halts the engine and returns `context.Canceled`.
- **Option Initialization:** [lib/sdk_test.go:41-59]() verifies that complex options like Headless and Rate Limiting [lib/sdk_test.go:107-122]() are correctly propagated to the internal `ExecutorOptions`.
- **Filter Logic:** [pkg/catalog/index/filter_test.go]() (referenced via [pkg/catalog/index/filter.go:1-267]()) tests the `Filter` struct which handles template inclusion/exclusion based on authors, tags, and IDs.

### Benchmarking Unit Logic
The codebase includes benchmarks for performance-critical components, such as template filtering. `BenchmarkFilterMatches` in [pkg/catalog/index/filter_bench_test.go:36-61]() measures the efficiency of `matchesIncludeID` when processing large template corpuses (e.g., 10,000 templates) with varying counts of exact IDs and wildcard patterns [pkg/catalog/index/filter_bench_test.go:8-21]().

**Sources:** [lib/sdk_test.go:15-39](), [lib/sdk_test.go:107-122](), [.github/workflows/tests.yaml:58-69](), [pkg/catalog/index/filter_bench_test.go:36-61]()

## Integration and Functional Testing

The integration and functional test suites validate the entire lifecycle of a template and the CLI binary respectively.

### Test Orchestration
Integration tests are triggered via `make integration`, while functional tests use `make functional`. Functional tests specifically verify CLI flags by running the compiled `nuclei` binary against a set of test cases defined in [internal/tests/functional/testdata/testcases.txt]().

```mermaid
graph TD
    subgraph "Natural Language Space (Test Requirements)"
        ReqSDK["Verify SDK Thread Safety"]
        ReqRate["Verify Rate Limiter"]
        ReqFilter["Verify Template Filtering"]
    end

    subgraph "Code Entity Space"
        T_ThreadSafe["lib.TestThreadSafeNucleiEngineWithNoHostErrors"]
        T_RateLimit["lib.TestWithOptionsRateLimitSetsRuntimeLimiter"]
        T_Filter["pkg/catalog/index.Filter.Matches"]
        
        subgraph "Core Engine Components"
            NE["nuclei.NewNucleiEngineCtx"]
            TSNE["nuclei.NewThreadSafeNucleiEngineCtx"]
            ExecOpts["ne.GetExecuterOptions()"]
            FilterComp["Filter.Compile()"]
        end
    end

    ReqSDK --> T_ThreadSafe
    ReqRate --> T_RateLimit
    ReqFilter --> T_Filter
    
    T_ThreadSafe --> TSNE
    T_RateLimit --> ExecOpts
    T_Filter --> FilterComp
```
**Sources:** [lib/sdk_test.go:41-59](), [lib/sdk_test.go:61-105](), [lib/sdk_test.go:107-122](), [pkg/catalog/index/filter.go:76-92]()

## Performance and Regression Testing

Nuclei maintains high performance through automated Profile-Guided Optimization (PGO) and regression benchmarks.

### Profile-Guided Optimization (PGO)
The `generate-pgo.yaml` workflow automates the collection of CPU profiles to optimize the binary.
1. **Target Generation:** Creates a list of 100 targets against `honey.scanme.sh` [.github/workflows/generate-pgo.yaml:24-27]().
2. **Profile Collection:** Runs Nuclei with `-profile-mem` and high concurrency [.github/workflows/generate-pgo.yaml:31-42]().
3. **PGO Integration:** The resulting `.cpu` profile is moved to `cmd/nuclei/default.pgo` for use during the next release build [.github/workflows/generate-pgo.yaml:45](), [.github/workflows/release.yaml:22-25]().

### Performance Regression
Benchmarks are tracked using `github-action-benchmark` to detect speed regressions.
- **CLI Benchmarks:** `BenchmarkRunEnumeration` in [cmd/nuclei/main_benchmark_test.go:195-212]() tests the full execution flow against a mock `httptest.Server` [cmd/nuclei/main_benchmark_test.go:39-45]().
- **Automated Tracking:** The `perf-regression.yaml` workflow runs these benchmarks and compares results against a cached `benchmark-data.json` [.github/workflows/perf-regression.yaml:25-34]().

**Sources:** [.github/workflows/generate-pgo.yaml:15-45](), [.github/workflows/perf-regression.yaml:11-39](), [cmd/nuclei/main_benchmark_test.go:145-193]()

## Specialized Testing Workflows

### Leak Testing
Nuclei uses specialized tests to detect resource leaks (e.g., goroutines, file descriptors). `cmd/nuclei/main_leak_test.go` uses `uber-go/goleak` to ensure that scanning a target with templates like `basic-http.yaml` [cmd/nuclei/testdata/leaktest/basic-http.yaml]() does not leave dangling resources.

### Static Analysis and Quality Assurance
- **Linting:** Standard `golangci-lint` and `make vet` are run on every PR [.github/workflows/tests.yaml:20-33]().
- **Vulnerability Scanning:** `govulncheck` runs weekly to identify vulnerable dependencies [.github/workflows/govulncheck.yaml:1-30]().
- **CodeQL:** Analyzes the codebase for security vulnerabilities, with specific exclusions for the `internal/fuzzplayground` (which contains deliberately vulnerable code for testing) [.github/workflows/tests.yaml:160-201]().

```mermaid
sequenceDiagram
    participant Developer
    participant GHA as GitHub Actions
    participant CodeQL
    participant Filter as SARIF Filter

    Developer->>GHA: Push Code
    GHA->>CodeQL: Run Analysis
    CodeQL-->>GHA: Generate SARIF Results
    GHA->>Filter: Filter 'internal/fuzzplayground/'
    Note over Filter: Remove expected false positives via jq
    Filter-->>GHA: Filtered SARIF
    GHA->>CodeQL: Upload SARIF to GitHub Security
```
**Sources:** [.github/workflows/tests.yaml:184-196](), [.github/workflows/govulncheck.yaml:24-26]()

## Running the Test Suite

### Local Execution
Developers should run the following before submitting a Pull Request:
```bash
# Run all unit tests with race detector
make test

# Run integration tests
make integration

# Run functional tests
make functional

# Run template validation
make template-validate
```

### Running Specific Benchmarks
To run performance benchmarks locally and generate profiles:
```bash
go test -v -bench=BenchmarkRunEnumeration ./cmd/nuclei/ -test.benchmem
```
This uses `runEnumBenchmark` [cmd/nuclei/main_benchmark_test.go:145-193]() which automatically generates `.cpu.prof` and `.heap.prof` files for analysis [cmd/nuclei/main_benchmark_test.go:157-192]().

**Sources:** [.github/workflows/tests.yaml:122-126](), [.github/workflows/tests.yaml:146-158](), [cmd/nuclei/main_benchmark_test.go:145-193]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Nuclei project. It is intended to help onboarding engineers navigate the logic and data structures of the scanner.

## Core Concepts

### Runner
The central orchestrator of the Nuclei execution process. It handles the lifecycle of a scan, including option parsing, template loading, target provider initialization, and result reporting.
*   **Implementation**: `Runner` struct in [internal/runner/runner.go:83-111]().
*   **Key Functions**: `New` [internal/runner/runner.go:114-181]() initializes the environment; `Execute` starts the scanning process.
*   **CLI Entrypoint**: The `main` function in [cmd/nuclei/main.go:57-230]() configures global state and invokes the `Runner`.

### Template
A YAML file that defines the vulnerability detection logic. It contains metadata (`info`), the execution strategy (`flow` or `requests`), and detection criteria (`matchers`).
*   **Implementation**: `Template` struct in [pkg/templates/templates_doc.go:11-37]().
*   **Schema**: Defined in [nuclei-jsonschema.json:4-5]().
*   **Syntax**: Detailed in [SYNTAX-REFERENCE.md:5-43]().

### Protocol
The communication layer used to interact with targets. Nuclei supports multiple protocols including HTTP, DNS, TCP (Network), SSL, Javascript, and Code.
*   **Interface**: `Request` interface in [pkg/protocols/protocols.go:52-70]().
*   **Registry**: Protocols are identified by `ProtocolType` constants in [pkg/templates/types/types.go:21-46]().
*   **Protocol Definitions**: JSON schema definitions for various protocols like `code.Request` [nuclei-jsonschema.json:22-93]() and `dns.Request` [nuclei-jsonschema.json:135-225]().

### ExecutorOptions
A dependency injection container passed to every protocol executor. It provides access to shared resources like the template catalog, output writers, rate limiters, and the Interactsh client.
*   **Implementation**: `ExecutorOptions` struct in [pkg/protocols/protocols.go:146-215]().
*   **Sources**: [pkg/protocols/protocols.go:146-215](), [internal/runner/runner.go:83-111]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSL** | Domain Specific Language used for complex matching logic and variable evaluation. | [pkg/operators/common/dsl/dsl.go]() |
| **OAST** | Out-of-Band Application Security Testing. Handled via the Interactsh integration. | [pkg/protocols/common/interactsh/interactsh.go]() |
| **SPM** | Stop-at-First-Match. An optimization that halts a template's execution on a target once a finding is confirmed. | [pkg/templates/templates_doc.go:363-370]() |
| **PDCP** | ProjectDiscovery Cloud Platform. Integration for uploading results and managing templates. | [internal/pdcp/pdcp.go]() |
| **DAST** | Dynamic Application Security Testing. Refers to the server mode that receives external traffic for fuzzing. | [internal/runner/runner.go:110]() |
| **LFA** | Local File Access. A security setting governing whether templates can access the local filesystem. | [pkg/protocols/common/protocolstate/state.go:66-70]() |

**Sources**: [pkg/types/types.go:132-159](), [internal/runner/runner.go:108-111](), [pkg/protocols/common/protocolstate/state.go:56-71]().

---

## Data Flow Diagrams

### Natural Language to Code: Template Execution
This diagram bridges the conceptual "Scan Request" to the specific Go entities that process it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'nuclei -u target -t cve.yaml'"]
        Logic["Vulnerability Logic"]
    end

    subgraph "Code Entity Space"
        Runner["Runner (internal/runner/runner.go)"]
        Store["loader.Store (pkg/catalog/loader/loader.go)"]
        Exec["protocols.Executer (pkg/protocols/protocols.go)"]
        Template["templates.Template (pkg/templates/templates_doc.go)"]
        
        User -->|Initializes| Runner
        Runner -->|Loads via| Store
        Store -->|Parses into| Template
        Template -->|Compiled to| Exec
        Exec -->|Executes against| Target["contextargs.Context (pkg/protocols/common/contextargs/contextargs.go)"]
    end
```
**Sources**: [internal/runner/runner.go:114-181](), [pkg/catalog/loader/loader.go:82-112](), [pkg/templates/templates_doc.go:11-37]().

### Natural Language to Code: Protocol State & Dialing
This diagram maps the concept of "Making a Network Connection" to the underlying code structures that enforce security and reuse connections.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Conn["'Connect to Target'"]
        Policy["'Block Local IPs'"]
    end

    subgraph "Code Entity Space"
        Init["protocolstate.Init (pkg/protocols/common/protocolstate/state.go)"]
        Dialers["protocolstate.Dialers (pkg/protocols/common/protocolstate/state.go)"]
        FastDialer["fastdialer.Dialer (github.com/projectdiscovery/fastdialer)"]
        NetPolicy["networkpolicy.Options (pkg/protocols/common/protocolstate/state.go)"]

        Conn -->|Managed by| Dialers
        Dialers -->|Uses| FastDialer
        Policy -->|Configured in| NetPolicy
        NetPolicy -->|Applied to| FastDialer
        Init -->|Constructs| Dialers
    end
```
**Sources**: [pkg/protocols/common/protocolstate/state.go:56-101](), [pkg/protocols/common/protocolstate/state.go:195-200]().

---

## Domain Concepts

### Host Errors Cache
A mechanism to track failures per host. If a host exceeds the `MaxHostError` threshold, it is skipped to improve scan performance and avoid hitting dead targets.
*   **Implementation**: `CacheInterface` in [pkg/protocols/common/hosterrorscache/cache.go]().
*   **Configuration**: `MaxHostError` and `NoHostErrors` in [pkg/types/types.go:131-136]().

### Interactsh
The client for ProjectDiscovery's OAST (Out-of-Band) server. It generates unique URLs (e.g., `c2m...oast.me`) and polls the server to see if the target triggered a DNS/HTTP interaction.
*   **Implementation**: `Client` in [pkg/protocols/common/interactsh/interactsh.go]().
*   **Usage in Options**: [pkg/types/types.go:85-88]().

### Template Catalog
The abstraction layer for finding and reading template files from various sources (local disk, GitHub, S3, Azure, GitLab).
*   **Interface**: `Catalog` in [pkg/catalog/catalog.go]().
*   **Disk Implementation**: [pkg/catalog/disk/disk.go]().
*   **Custom Providers**: Defined in the template loading logic [pkg/catalog/loader/loader.go:115-142]().

### Protocol State
Global state shared across the application, primarily the `Dialer` and network policy configurations.
*   **Implementation**: `protocolstate` package in [pkg/protocols/common/protocolstate/state.go]().
*   **Network Policy**: Used to prevent SSRF by restricting access to local/private IP ranges [pkg/protocols/common/protocolstate/state.go:94-101]().
*   **HTTP Client Pool**: Transports are evicted after 90 seconds of inactivity to clean up connections [pkg/protocols/common/protocolstate/state.go:193-194]().

### Memory Guardian
A background process that monitors memory usage and dynamically adjusts the number of concurrent threads or pauses execution to prevent OOM (Out of Memory) crashes.
*   **Implementation**: `ActiveMemGuardian` in [pkg/protocols/common/protocolstate/state.go:225]().

---

## File System Constants
Nuclei uses several hidden files for configuration and template management, defined in [pkg/catalog/config/constants.go]().

| File/Directory | Purpose |
| :--- | :--- |
| `.templates-config.json` | Stores template version and path metadata. |
| `nuclei-templates` | Default directory name for official templates. |
| `.nuclei-ignore` | List of templates or tags to exclude globally. |
| `.checksum` | Verification hashes for official templates. |
| `.templates-index` | Contains index of official nuclei templates. |
| `config.yaml` | Main CLI configuration file. |

**Sources**: [pkg/catalog/config/constants.go:23-44]().