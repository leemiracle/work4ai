# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



The `mlintern-plugin` repository provides a Claude Code integration for Hugging Face's `ml-intern`, an open-source machine learning engineer agent [README.md:1-5](). This plugin allows users to initiate, monitor, and manage autonomous ML workflows—such as dataset loading, fine-tuning, evaluation, and model shipping—directly from a Claude Code session via custom slash commands [README.md:1-5]().

Sources: `README.md:1-5`

## Architecture & Integration

The plugin acts as a bridge between the conversational natural language interface of Claude Code and the local execution runtime of `ml-intern`. When a user invokes a slash command, the Claude Code host interprets the markdown frontmatter configuration and executes the underlying Node.js companion script (`plugins/mlintern/scripts/mlintern-companion.mjs`), which handles subcommand routing, background worker management, and state persistence.

```mermaid
graph TD
    Title[Natural Language Space to Code Entity Space Architecture]
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["/mlintern:run --background ..."]
        NL2["/mlintern:setup"]
    end

    subgraph CodeEntity["Code Entity Space"]
        Cmd1["plugins/mlintern/commands/run.md"]
        Cmd2["plugins/mlintern/commands/setup.md"]
        Comp["plugins/mlintern/scripts/mlintern-companion.mjs"]
        Pkg["package.json:check"]
    end

    NL1 --> Cmd1
    NL2 --> Cmd2
    Cmd1 --> Comp
    Cmd2 --> Comp
    Pkg --> Comp
```
Sources: `README.md:11-19`, `package.json:7-9`

## Repository Layout

The repository is structured to separate plugin manifests, Claude Code slash command definitions, and companion runtime scripts. 

| Path / Entity | Role / Description |
| --- | --- |
| `package.json` | Node package configuration defining metadata and the `check` script [package.json:1-10]() |
| `.gitignore` | Ignores local node modules, session logs, and scratch files [.gitignore:1-4]() |
| `README.md` | User documentation, installation steps, and usage examples [README.md:1-69]() |
| `plugins/mlintern/` | Plugin root containing command manifests and companion runtimes |

Sources: `package.json:1-10`, `.gitignore:1-5`, `README.md:1-70`

## Child Pages & Navigation

This parent page serves as a high-level entry point. For detailed implementation and operational guides, consult the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers installing the `ml-intern` binary via `uv`, adding the Hugging Face plugin marketplace, installing and reloading the plugin inside Claude Code, configuring authentication environment variables (`HF_TOKEN`, `ANTHROPIC_API_KEY`), and running the `npm check` diagnostic script [README.md:21-57](), [package.json:7-9]().
- **[Plugin Packaging & Manifests](#1.2)** — Covers `marketplace.json` and `plugin.json` schemas, version management, and how the Claude Code host discovers and loads the plugin.

Sources: `README.md:21-57`, `package.json:7-9`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope
This section details the prerequisites, binary installation procedures, plugin marketplace registration, plugin lifecycle commands, environment variable authentication (`ANTHROPIC_API_KEY`, `HF_TOKEN`), and automated verification via the npm `check` script for the `mlintern-plugin` repository.

Sources: `README.md:1-36`, `package.json:1-10`

---

## 1. Prerequisites and Binary Installation

Before registering the plugin inside Claude Code, the underlying `ml-intern` open-source ML engineer agent must be installed on your system and accessible via your shell `PATH`. 

### System Requirements
* **Node.js**: Version 18 or higher (typically bundled or managed alongside Claude Code) `[README.md:23-23]()`.
* **Python & uv**: The `ml-intern` package relies on Python tooling, specifically `uv` for environment management and binary tool installation `[README.md:43-48]()`.
* **Binary Path**: The `ml-intern` CLI executable must be present on the system `PATH` so that child processes and companion scripts can invoke it `[README.md:24-24]()`.

### Installing `ml-intern`
To install the core package locally from its repository, execute the following commands in your terminal:

```bash
git clone git@github.com:huggingface/ml-intern.git
cd ml-intern
uv sync
uv tool install -e .
```

Sources: `README.md:21-48`

---

## 2. Authentication and Environment Variables

The `ml-intern` agent interacts with model providers and the Hugging Face Hub. Proper environment variables must be exported in your shell session prior to launching Claude Code or running verification scripts.

| Environment Variable | Description | Required / Optional |
| :--- | :--- | :--- |
| `ANTHROPIC_API_KEY` | API key for Anthropic models (default model provider for many tasks) | Recommended / Required if using Anthropic models `[README.md:27-31]()` |
| `HF_TOKEN` | Hugging Face access token for downloading models/datasets and pushing weights | Required if using Hugging Face-hosted models or private hubs `[README.md:33-34`]() |

To configure Anthropic authentication:
```bash
export ANTHROPIC_API_KEY=sk-...
```
To configure Hugging Face authentication (alternative or supplementary):
```bash
export HF_TOKEN=hf_...
```

Sources: `README.md:21-36`

---

## 3. Claude Code Plugin Installation & Marketplace Registration

The plugin installation process registers the repository with Claude Code's marketplace, installs the plugin package, reloads the runtime context, and runs initial configuration checks. These commands are executed inside an active Claude Code session rather than a standard shell terminal `[README.md:50-57]()`.

### Installation Lifecycle Steps

```bash
/plugin marketplace add huggingface/mlintern-plugin
/plugin install mlintern@huggingface-mlintern
/reload-plugins
/mlintern:setup
```

* `/plugin marketplace add huggingface/mlintern-plugin`: Registers the Hugging Face marketplace source containing the plugin manifest `[README.md:53-53]()`.
* `/plugin install mlintern@huggingface-mlintern`: Pulls and installs the specific `mlintern` plugin identifier from the marketplace `[README.md:54-54]()`.
* `/reload-plugins`: Refreshes the Claude Code host process to load new slash commands and companion runtime files `[README.md:55-55]()`.
* `/mlintern:setup`: Executes the environment verification routine via the companion script `[README.md:56-56]`, `[package.json:8-8]()`.

Sources: `README.md:37-58`

---

## 4. Verification via the npm `check` Script

The repository provides an automated check script defined in `package.json` that invokes the underlying companion script with setup arguments and JSON output formatting `[package.json:7-9]()`.

### Script Definition
```json
{
  "scripts": {
    "check": "node plugins/mlintern/scripts/mlintern-companion.mjs setup --json"
  }
}
```
`[package.json:7-9]()`

Running `npm run check` directly from your shell invokes `plugins/mlintern/scripts/mlintern-companion.mjs` with the `setup` subcommand and `--json` flag, validating local dependencies, binary availability, and configuration status programmatically.

Sources: `package.json:1-10`

---

## 5. System Architecture & Installation Data Flow

The following diagrams bridge the natural language user actions inside Claude Code to the underlying code entities (`mlintern-companion.mjs`, `package.json`, and environment layers).

### Diagram: Installation and Registration Flow
```mermaid
graph TD
    User["User Natural Language Input"] -->|"/plugin marketplace add"| Marketplace["Claude Marketplace Registry"]
    Marketplace -->|"/plugin install"| PluginFiles["Plugin Manifest & Scripts"]
    PluginFiles -->|"/reload-plugins"| HostRuntime["Claude Code Host Runtime"]
    HostRuntime -->|"/mlintern:setup"| CompanionScript["mlintern-companion.mjs setup"]
    
    subgraph "Code Entity Space"
        CompanionScript -->|Invokes| SetupHandler["handleSetup()"]
        SetupHandler -->|Verifies| BinaryPath["ml-intern PATH"]
        SetupHandler -->|Inspects| EnvVars["ANTHROPIC_API_KEY & HF_TOKEN"]
    end

    style User fill:#f9f,stroke:#333,stroke-width:2px
    style CompanionScript fill:#bbf,stroke:#333,stroke-width:2px
    style SetupHandler fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `README.md:37-58`, `package.json:7-9`

### Diagram: npm `check` Execution Path
```mermaid
graph TD
    CLI["npm run check"] -->|Reads| PackageJson["package.json scripts.check"]
    PackageJson -->|Executes| Companion["plugins/mlintern/scripts/mlintern-companion.mjs"]
    Companion -->|Passes Arguments| SetupCmd["setup subcommand"]
    SetupCmd -->|Outputs| JsonStream["JSON Status Stream"]

    style CLI fill:#f9f,stroke:#333,stroke-width:2px
    style PackageJson fill:#bbf,stroke:#333,stroke-width:2px
    style Companion fill:#bbf,stroke:#333,stroke-width:2px
    style SetupCmd fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `package.json:7-9`

---

# Page: Plugin Packaging & Manifests

# Plugin Packaging & Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugins/mlintern/.claude-plugin/plugin.json](plugins/mlintern/.claude-plugin/plugin.json)

</details>



## Purpose and Scope
This page details the packaging structure and manifest schemas used by the `huggingface/mlintern-plugin` repository. It covers the root marketplace registry configuration (`.claude-plugin/marketplace.json`) and the individual plugin manifest (`plugins/mlintern/.claude-plugin/plugin.json`), versioning alignment, and how the Claude Code host discovers and loads local plugin sources.

Sources:
- [.claude-plugin/marketplace.json:1-21]()
- [plugins/mlintern/.claude-plugin/plugin.json:1-8]()

---

## Marketplace Manifest Schema (`marketplace.json`)

The marketplace manifest acts as the root registry index for the repository. Located at `.claude-plugin/marketplace.json`, it defines the marketplace identity, ownership, metadata, and an array of available plugins with their relative source paths [.claude-plugin/marketplace.json:1-21]().

### Root Properties
- `name`: String identifier for the marketplace (`huggingface-mlintern`) [.claude-plugin/marketplace.json:2-2]().
- `owner`: Object describing the entity maintaining the marketplace (`name`: "Hugging Face") [.claude-plugin/marketplace.json:3-5]().
- `metadata`: Contains high-level marketplace attributes including description and current version (`0.1.4`) [.claude-plugin/marketplace.json:6-9]().
- `plugins`: An array of plugin descriptors offered by this marketplace [.claude-plugin/marketplace.json:10-20]().

### Plugin Entry Schema
Each element in the `plugins` array contains:
- `name`: The local plugin name (`mlintern`) [.claude-plugin/marketplace.json:12-12]().
- `description`: Summary of the plugin's capabilities [.claude-plugin/marketplace.json:13-13]().
- `version`: Semantic version string matching the release version (`0.1.4`) [.claude-plugin/marketplace.json:14-14]().
- `author`: Author object [.claude-plugin/marketplace.json:15-17]().
- `source`: Relative file system path pointing to the plugin root directory (`./plugins/mlintern`) [.claude-plugin/marketplace.json:18-18]().

```mermaid
graph TD
    Root["marketplace.json"] --> Name["name: huggingface-mlintern"]
    Root --> Owner["owner: Hugging Face"]
    Root --> Metadata["metadata: version 0.1.4"]
    Root --> Plugins["plugins[]"]
    Plugins --> PluginItem["Plugin: mlintern"]
    PluginItem --> Source["source: ./plugins/mlintern"]
    PluginItem --> Version["version: 0.1.4"]

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style Plugins fill:#fff,stroke:#333,stroke-width:2px
    style PluginItem fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `.claude-plugin/marketplace.json` schema fields.*

Sources:
- [.claude-plugin/marketplace.json:1-21]()

---

## Plugin Manifest Schema (`plugin.json`)

The individual plugin manifest is located at `plugins/mlintern/.claude-plugin/plugin.json` [plugins/mlintern/.claude-plugin/plugin.json:1-8](). It establishes the runtime metadata for the `mlintern` plugin when loaded independently or verified by the host environment.

### Fields
- `name`: Must match the plugin identifier (`mlintern`) [plugins/mlintern/.claude-plugin/plugin.json:2-2]().
- `version`: Version string aligned with the marketplace entry (`0.1.4`) [plugins/mlintern/.claude-plugin/plugin.json:3-3]().
- `description`: Operational summary of the plugin [plugins/mlintern/.claude-plugin/plugin.json:4-4]().
- `author`: Entity definition [plugins/mlintern/.claude-plugin/plugin.json:5-7]().

Sources:
- [plugins/mlintern/.claude-plugin/plugin.json:1-8]()

---

## Plugin Discovery & Host Loading Flow

When the Claude Code host interacts with the repository, it follows a deterministic discovery sequence to resolve manifests, validate versions, and bind slash commands and companion runtimes.

```mermaid
sequenceDiagram
    participant Host as "ClaudeCodeHost"
    participant Market as ".claude-plugin/marketplace.json"
    participant PluginJson as "plugins/mlintern/.claude-plugin/plugin.json"
    participant SourceDir as "plugins/mlintern"

    Host->>Market: "Read marketplace.json"
    Market-->>Host: "Return plugins array & source paths"
    Host->>SourceDir: "Traverse source: ./plugins/mlintern"
    SourceDir->>PluginJson: "Read plugin.json"
    PluginJson-->>Host: "Verify name & version compatibility"
    Host->>Host: "Register commands & companion scripts"
```
*Figure 2: Discovery and loading dataflow from `.claude-plugin/marketplace.json` to the Claude Code host runtime.*

Sources:
- [.claude-plugin/marketplace.json:1-21]()
- [plugins/mlintern/.claude-plugin/plugin.json:1-8]()

---

# Page: Slash Commands

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/commands/run.md](plugins/mlintern/commands/run.md)
- [plugins/mlintern/commands/setup.md](plugins/mlintern/commands/setup.md)
- [plugins/mlintern/scripts/lib/process.mjs](plugins/mlintern/scripts/lib/process.mjs)

</details>



The command definition layer of the `mlintern-plugin` resides within the `plugins/mlintern/commands/` directory. Claude Code discovers these commands via Markdown files containing YAML frontmatter. This frontmatter declares execution options, restricts tool usage via `allowed-tools`, disables direct model invocation, and delegates the execution payload to the underlying Node.js companion script using the `${CLAUDE_PLUGIN_ROOT}` environment variable.

```mermaid
graph TD
    Title["Command Delegation Architecture"]
    NaturalLanguage[""Claude Code User Command""] --> Frontmatter[""YAML Frontmatter plugins/mlintern/commands/*.md""]
    Frontmatter -->|"${CLAUDE_PLUGIN_ROOT}"| Companion[""Companion Script plugins/mlintern/scripts/mlintern-companion.mjs""]
    Companion --> ProcessLib[""Process Utilities plugins/mlintern/scripts/lib/process.mjs""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[plugins/mlintern/commands/run.md:1-15]`, `[plugins/mlintern/commands/setup.md:1-15]`, `[plugins/mlintern/scripts/lib/process.mjs:1-35]`

---

## 2.1. /mlintern:run

The `/mlintern:run` slash command provides an entrypoint for executing `ml-intern` tasks and coordinating background jobs. Its frontmatter defines an argument hint for options like `--model`, `--background`, `--wait`, `--status`, `--result`, and `--cancel`, while restricting tool access to `Bash(node:*)` and setting `disable-model-invocation: true`. 

When invoked, the command interpolates `$ARGUMENTS` and passes them directly to the Node.js companion script, returning stdout verbatim. For details on argument parsing, background worker lifecycles, and status flags, see [/mlintern:run](#2.1).

Sources: `[plugins/mlintern/commands/run.md:1-15]`

---

## 2.2. /mlintern:setup

The `/mlintern:setup` slash command verifies whether the `ml-intern` binary and its required runtime environment are correctly configured. It exposes an optional `--json` flag to structure its output for automated tooling. 

The command frontmatter restricts execution safety by allowing only node-based bash execution (`allowed-tools: Bash(node:*)`). For details on environment validation routines and structured JSON error reporting, see [/mlintern:setup](#2.2).

```mermaid
graph TD
    Title["Command Execution Routing"]
    RunMd[""run.md plugins/mlintern/commands/run.md""] -->|"$ARGUMENTS"| RunScript[""mlintern-companion.mjs run""]
    SetupMd[""setup.md plugins/mlintern/commands/setup.md""] -->|"$ARGUMENTS"| SetupScript[""mlintern-companion.mjs setup""]
    SetupScript --> BinaryCheck[""binaryAvailable plugins/mlintern/scripts/lib/process.mjs""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[plugins/mlintern/commands/run.md:1-15]`, `[plugins/mlintern/commands/setup.md:1-15]`, `[plugins/mlintern/scripts/lib/process.mjs:3-10]`

---

# Page: /mlintern:run

# /mlintern:run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/commands/run.md](plugins/mlintern/commands/run.md)

</details>



## Purpose and Scope

The `/mlintern:run` page documents the technical specification, argument schema, and execution routing for the `/mlintern:run` slash command. This command serves as the primary user-facing interface within Claude Code for executing `ml-intern` tasks, controlling background jobs, and inspecting execution states. It relies on a Markdown frontmatter configuration to delegate execution directly to the companion script runtime via environment-provided paths (`${CLAUDE_PLUGIN_ROOT}`) [plugins/mlintern/commands/run.md:1-14]().

Sources: [plugins/mlintern/commands/run.md:1-14]()

---

## Command Frontmatter Configuration

The command is defined entirely through Markdown frontmatter within the plugin command directory [plugins/mlintern/commands/run.md:1-6](). Claude Code parses these metadata blocks to configure execution permissions, argument hints, and runtime behavior before dispatching the payload.

```yaml
---
description: Run an ml-intern task and manage background jobs
argument-hint: '[--model id] [--background|--wait|--status [job-id]|--result [job-id]|--cancel [job-id]] [prompt]'
disable-model-invocation: true
allowed-tools: Bash(node:*)
---
```

- `description`: Provides a summary of the command's capability for Claude Code's help system [plugins/mlintern/commands/run.md:2]().
- `argument-hint`: Specifies the expected syntax and mutually exclusive flags for interacting with the companion script [plugins/mlintern/commands/run.md:3]().
- `disable-model-invocation: true`: Prevents Claude's LLM from attempting to interpret or rewrite the user prompt before execution, ensuring raw argument forwarding [plugins/mlintern/commands/run.md:4]().
- `allowed-tools: Bash(node:*)`: Restricts the command execution environment to Node.js shell invocations [plugins/mlintern/commands/run.md:5]().

Sources: [plugins/mlintern/commands/run.md:1-6]()

---

## Execution Routing and Argument Forwarding

When a user executes `/mlintern:run`, Claude Code evaluates the command template and executes the underlying Node.js runner process [plugins/mlintern/commands/run.md:8-12](). 

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/mlintern-companion.mjs" run $ARGUMENTS
```

The execution flow maps the user's natural language input and command flags directly into the companion script's `run` subcommand via the `$ARGUMENTS` expansion variable [plugins/mlintern/commands/run.md:11](). The command enforces strict stdout passthrough, returning the exact output produced by the companion script without modification [plugins/mlintern/commands/run.md:14]().

### Execution Data Flow Diagram

```mermaid
graph TD
    UserInput["User Natural Language Input"] --> ClaudeHost["Claude Code Host Environment"]
    ClaudeHost --> Frontmatter["plugins/mlintern/commands/run.md Frontmatter"]
    Frontmatter -->|"$ARGUMENTS"| ShellExec["Bash(node:*) Execution Context"]
    ShellExec --> CompanionScript["mlintern-companion.mjs (run subcommand)"]
    CompanionScript --> StdoutPassthrough["Exact Stdout Return"]

    style UserInput fill:#fff,stroke:#333,stroke-width:2px
    style ClaudeHost fill:#fff,stroke:#333,stroke-width:2px
    style Frontmatter fill:#fff,stroke:#333,stroke-width:2px
    style ShellExec fill:#fff,stroke:#333,stroke-width:2px
    style CompanionScript fill:#fff,stroke:#333,stroke-width:2px
    style StdoutPassthrough fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [plugins/mlintern/commands/run.md:8-14]()

---

## Argument and Flag Specifications

The `/mlintern:run` command accepts a flexible array of flags and positional arguments defined in the argument hint [plugins/mlintern/commands/run.md:3](). These are forwarded unmodified to `mlintern-companion.mjs` [plugins/mlintern/commands/run.md:11]():

| Flag / Argument | Type | Description |
| :--- | :--- | :--- |
| `--model id` | Optional Flag & Value | Specifies the identifier of the underlying model to be utilized by `ml-intern` [plugins/mlintern/commands/run.md:3](). |
| `--background` | Optional Flag | Dispatches the task as a detached background worker process [plugins/mlintern/commands/run.md:3](). |
| `--wait` | Optional Flag | Blocks execution until an active background job finishes [plugins/mlintern/commands/run.md:3](). |
| `--status [job-id]` | Optional Flag & Value | Queries and returns the current operational status of a specified job identifier (or lists all jobs if omitted) [plugins/mlintern/commands/run.md:3](). |
| `--result [job-id]` | Optional Flag & Value | Retrieves the execution logs or output payload associated with a specific job ID [plugins/mlintern/commands/run.md:3](). |
| `--cancel [job-id]` | Optional Flag & Value | Terminates an active background job associated with the provided job ID [plugins/mlintern/commands/run.md:3](). |
| `[prompt]` | Positional Argument | The natural language instruction or prompt processed by the model [plugins/mlintern/commands/run.md:3](). |

Sources: [plugins/mlintern/commands/run.md:1-14]()

---

# Page: /mlintern:setup

# /mlintern:setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/mlintern/commands/setup.md](plugins/mlintern/commands/setup.md)
- [plugins/mlintern/scripts/lib/process.mjs](plugins/mlintern/scripts/lib/process.mjs)

</details>



The `/mlintern:setup` command is an environment verification utility designed to validate that the host environment is correctly configured to run the `ml-intern` agent [README.md:13](), [plugins/mlintern/commands/setup.md:2](). It inspects system binaries, checks runtime availability, and supports structured JSON outputs for programmatic consumption.

Sources: `[README.md:13](), [plugins/mlintern/commands/setup.md:2]()`

---

## Command Definition & Frontmatter

The command is defined in `plugins/mlintern/commands/setup.md` using Claude Code markdown frontmatter [plugins/mlintern/commands/setup.md:1-6](). 

```yaml
---
description: Check whether ml-intern is installed and usable
argument-hint: '[--json]'
disable-model-invocation: true
allowed-tools: Bash(node:*)
---
```

Key characteristics of this frontmatter configuration:
- `disable-model-invocation: true`: Prevents the Claude model from attempting to interpret or reason about the command text via language generation, forcing direct execution of the specified script [plugins/mlintern/commands/setup.md:4]().
- `allowed-tools: Bash(node:*)`: Restricts the execution sandbox to only allow running Node.js processes, mitigating arbitrary shell execution risks [plugins/mlintern/commands/setup.md:5]().
- Argument Forwarding: Passes `$ARGUMENTS` (such as `--json`) directly into the companion script [plugins/mlintern/commands/setup.md:3](), [plugins/mlintern/commands/setup.md:11]().

Sources: `[plugins/mlintern/commands/setup.md:1-14]()`

---

## Execution Flow & Dataflow

When a user triggers `/mlintern:setup` inside an active Claude Code session, the command runner evaluates the template block in `plugins/mlintern/commands/setup.md` and invokes the Node.js companion script [plugins/mlintern/commands/setup.md:8-12]().

```mermaid
graph TD
    User["/mlintern:setup"] -->|Evaluates Frontmatter| SetupMd["plugins/mlintern/commands/setup.md"]
    SetupMd -->|Spawns Bash Tool| NodeExec["Bash(node:*)"]
    NodeExec -->|Executes Script| Companion["plugins/mlintern/scripts/mlintern-companion.mjs"]
    Companion -->|Invokes| BinaryCheck["binaryAvailable()"]
    BinaryCheck -->|Inspects PATH| ProcessUtils["plugins/mlintern/scripts/lib/process.mjs"]
    ProcessUtils -->|Returns Result| Companion
    Companion -->|Stdout Output| UserOutput[Stdout Verbatim Return]

    subclassDef default stroke:#000,fill:#fff;
```
*Figure 1: Execution flow mapping natural language slash command to underlying code entities.*

Sources: `[plugins/mlintern/commands/setup.md:8-14](), [plugins/mlintern/scripts/lib/process.mjs:1-10]()`

---

## Binary Verification Implementation

The underlying environment verification relies on process utility functions defined in `plugins/mlintern/scripts/lib/process.mjs` [plugins/mlintern/scripts/lib/process.mjs:1-10](). 

The `binaryAvailable` function executes a synchronous probe against target commands:

```javascript
export function binaryAvailable(command, args = ["--version"], cwd = process.cwd()) {
  const result = spawnSync(command, args, { cwd, encoding: "utf8" });
  if (result.status === 0) {
    const version = (result.stdout || result.stderr || "").trim();
    return { available: true, detail: version || `${command} available` };
  }
  return { available: false, detail: `${command} not available` };
}
```

### Verification Steps

```mermaid
graph TD
    Start([Start setup check]) --> CheckNode["Check Node.js Version 18+"]
    CheckNode --> CheckBinary["binaryAvailable('ml-intern', ['--version'])"]
    CheckBinary --> StatusCheck{"result.status === 0?"}
    StatusCheck -->|Yes| SetSuccess["Mark available: true & capture stdout/version"]
    StatusCheck -->|No| SetFail["Mark available: false & detail: ml-intern not available"]
    SetSuccess --> FormatOutput["Format Output (Plaintext or --json)"]
    SetFail --> FormatOutput
    FormatOutput --> End([Return to stdout])

    subclassDef default stroke:#000,fill:#fff;
```
*Figure 2: Step-by-step verification logic inside the process and setup runtime.*

Sources: `[plugins/mlintern/scripts/lib/process.mjs:1-10]()`

---

## Output Modes & `--json` Support

The command accepts an optional `--json` flag via `argument-hint: '[--json]'` [plugins/mlintern/commands/setup.md:3](). 

- **Plaintext Mode**: Renders human-readable status reports indicating whether Node.js, `ml-intern`, and auth environment variables (`HF_TOKEN`, `ANTHROPIC_API_KEY`) are correctly populated.
- **JSON Mode (`--json`)**: Serializes the diagnostic checks into a machine-readable JSON object, allowing downstream automation or wrapper tools to programmatically inspect tool availability and exit statuses.

Sources: `[plugins/mlintern/commands/setup.md:3](), [README.md:21-34]()`

---

# Page: Companion Script Runtime

# Companion Script Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)

</details>



The companion script runtime provides the execution backbone for the `mlintern` Claude Code plugin. Centered around `plugins/mlintern/scripts/mlintern-companion.mjs`, this Node.js CLI parses user inputs from slash commands, routes subcommands, manages background processes, persists job state, and interfaces with the underlying `ml-intern` binary.

This is a parent page providing a high-level architectural overview. For deep technical details, refer to the child pages:
- CLI Parsing & Subcommand Handlers: See [CLI Parsing & Subcommand Handlers](#3.1)
- Background Jobs & Worker Processes: See [Background Jobs & Worker Processes](#3.2)
- State Persistence Library: See [State Persistence Library](#3.3)
- Process Utilities: See [Process Utilities](#3.4)

---

## Architectural Overview

The runtime connects high-level plugin commands to the system environment. It splits responsibilities into discrete library modules (`lib/state.mjs`, `lib/process.mjs`) and command handlers inside the main CLI entrypoint.

```mermaid
graph TD
  Title["Figure 1: Companion Runtime Architecture Bridge"]
  UserCommand["User Slash Command (/mlintern:run, setup)"] --> CLI["plugins/mlintern/scripts/mlintern-companion.mjs"]
  CLI -->|parseArgs| Parse["parseArgs() & Routing"]
  Parse --> Setup["handleSetup()"]
  Parse --> Run["handleRun() / spawnWorker()"]
  Parse --> Status["handleStatus()"]
  
  Setup --> ProcLib["lib/process.mjs (binaryAvailable)"]
  Run --> StateLib["lib/state.mjs (upsertJob, appendLog)"]
  Run --> MlIntern["ml-intern Binary Process"]
  Status --> StateLib
```
Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:1-235]()

---

## Subcommand Routing & CLI Architecture

The companion script acts as a multi-mode CLI utility. When executed via Node.js, `printUsage` defines the entry points [plugins/mlintern/scripts/mlintern-companion.mjs:20-32] while `parseArgs` tokenizes command-line flags and positional arguments [plugins/mlintern/scripts/mlintern-companion.mjs:34-57].

Subcommands supported by the runtime include:
- `setup`: Verifies environment binaries (`node`, `ml-intern`) and workspace roots [plugins/mlintern/scripts/mlintern-companion.mjs:172-186].
- `run`: Executes prompts either synchronously or dispatches a background worker.
- `worker`: Executes long-running tasks detached from the primary invocation shell [plugins/mlintern/scripts/mlintern-companion.mjs:202-213].
- `status`, `result`, `cancel`: Inspects, retrieves, or terminates active operations.

```mermaid
graph TD
  Title["Figure 2: Subcommand Execution Flow"]
  Argv["Node.js argv"] --> Parse["parseArgs()"]
  Parse --> Route{"Subcommand"}
  Route -->|setup| HSetup["handleSetup()"]
  Route -->|run| HRun["handleRun()"]
  Route -->|worker| HWorker["handleWorker()"]
  Route -->|status| HStatus["handleStatus()"]
  Route -->|cancel| HCancel["handleCancel()"]
```
Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:20-57]()

For detailed documentation on argument parsing logic, error outputs, and `--json` formatting modes, see [CLI Parsing & Subcommand Handlers](#3.1).

---

## Background Jobs & Worker Processes

To prevent blocking the Claude Code host interface during lengthy machine learning operations (such as fine-tuning or evaluation pipelines), the runtime supports asynchronous background job execution. 

The companion script spawns detached child processes running the `worker` subcommand [plugins/mlintern/scripts/mlintern-companion.mjs:202-213]. These worker processes execute `ml-intern` streaming output directly to persistent job log files. The parent process or status checks inspect process liveness using PID tracking via `refreshActiveJob` [plugins/mlintern/scripts/mlintern-companion.mjs:215-235].

For information regarding job lifecycle transitions (`queued`, `running`, `completed`, `failed`), detached process spawning, and log streaming, see [Background Jobs & Worker Processes](#3.2).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:202-235]()

---

## State Persistence Library

The runtime maintains workspace-scoped operational history using `lib/state.mjs`. It resolves the workspace root directory, computes hashes for isolation, and maintains `state.json` alongside individual job metadata files and execution logs.

Key state operations exposed to the companion script include:
- Workspace root discovery and state directory setup.
- Generating unique job identifiers (prefixed with `mli-`).
- Upserting and reading job status records.
- Appending streaming log data.

For details on file-system structures, state serialization, and lookup functions, see [State Persistence Library](#3.3).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:9-18]()

---

## Process Utilities & Verification

System dependencies and worker process lifecycles are governed by `lib/process.mjs`. The runtime relies on these helpers to confirm that necessary system binaries are present before executing workloads and to safely monitor or terminate background processes.

Core utilities include:
- `binaryAvailable`: Checks command availability and retrieves version metadata.
- `processAlive`: Verifies whether a given process ID is active.
- `terminateProcess`: Sends signals to halt runaway workers safely.

For implementation details on process verification and signal handling, see [Process Utilities](#3.4).

Sources: [plugins/mlintern/scripts/mlintern-companion.mjs:8]()

---

# Page: CLI Parsing & Subcommand Handlers

# CLI Parsing & Subcommand Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)

</details>



### Purpose and Scope
This page covers the technical implementation of the companion script CLI entry point (`plugins/mlintern/scripts/mlintern-companion.mjs`), focusing on argument parsing, subcommand routing, handler logic (`setup`, `run`, `status`, `result`, `cancel`), output rendering, and `--json` mode formatting.

---

### 1. CLI Argument Parsing & Usage
The companion script parses raw command-line arguments using a custom parser rather than an external dependency. The `parseArgs(argv)` function iterates over argument tokens, separating boolean and valued flags from positional arguments (`plugins/mlintern/scripts/mlintern-companion.mjs:34-57`).

```mermaid
graph TD
    A["ProcessArgv"] --> B["parseArgs"]
    B --> C["options object"]
    B --> D["positionals array"]
    C --> E["Flags (--json, --background, --wait, --model)"]
    D --> F["Command and Prompt/Job ID"]

    subgraph "NaturalLanguageSpace"
        NL1["Run setup subcommand with json output"]
        NL2["Run fine-tuning prompt in background"]
    end

    subgraph "CodeEntitySpace"
        CE1["parseArgs(argv)"]
        CE2["buildMlInternArgs(prompt, modelName)"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE1
```
*Figure 1: Argument Parsing Data Flow and Code Entity Mapping.*

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:20-57`

---

### 2. Subcommand Routing & Handlers
The CLI dispatches commands based on the primary positional argument. Supported subcommands include `setup`, `run`, `worker`, `status`, `result`, and `cancel`.

#### Usage & Entry Points
If arguments are missing or invalid, `printUsage()` writes the valid command signatures to `stdout` (`plugins/mlintern/scripts/mlintern-companion.mjs:20-32`).

```mermaid
graph TD
    A["CLI Entry Point (main)"] --> B{"Subcommand"}
    B -- "setup" --> C["handleSetup() / buildSetupPayload()"]
    B -- "run" --> D["handleRun() / spawnWorker() or runMlInternStreaming()"]
    B -- "worker" --> E["handleWorker()"]
    B -- "status" --> F["handleStatus() / chooseJob()"]
    B -- "result" --> G["handleResult() / chooseJob()"]
    B -- "cancel" --> H["handleCancel() / terminateProcess()"]

    subgraph "NaturalLanguageSpace"
        NLSetup["Verify Environment"]
        NLRun["Execute ML Job"]
    end

    subgraph "CodeEntitySpace"
        CESetup["buildSetupPayload(cwd)"]
        CERun["runMlInternStreaming(...)"]
    end

    NLSetup -.-> CESetup
    NLRun -.-> CERun
```
*Figure 2: Subcommand Routing and Handler Dispatch Architecture.*

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:20-32`, `plugins/mlintern/scripts/mlintern-companion.mjs:172-235`

---

### 3. Setup Handler & Workspace Resolution
The `setup` subcommand checks system readiness by verifying the presence of `node` and the `ml-intern` binary.

- **`buildSetupPayload(cwd)`**: Resolves the workspace root and runs binary availability checks (`plugins/mlintern/scripts/mlintern-companion.mjs:172-186`).
- **`renderSetup(payload)`**: Formats a human-readable Markdown summary of the environment status and recommended next steps (`plugins/mlintern/scripts/mlintern-companion.mjs:188-200`).

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:172-200`

---

### 4. Job Resolution & Selection
Commands that operate on jobs (`status`, `result`, `cancel`) accept an optional job ID or prefix reference. The `chooseJob(cwd, reference)` helper function queries active and stored jobs from state storage, handling exact matches, unique prefix matches, and ambiguous references (`plugins/mlintern/scripts/mlintern-companion.mjs:75-95`).

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:75-95`

---

### 5. Output Rendering and `--json` Mode
To support both interactive terminal usage and programmatic invocation by Claude Code slash commands, the companion script standardizes output formatting via the `output(payload, rendered, asJson)` utility (`plugins/mlintern/scripts/mlintern-companion.mjs:59-65`).

- **JSON Mode (`--json`)**: When the `--json` flag is present in options, `payload` is serialized to formatted JSON (`JSON.stringify(payload, null, 2)`) and written to `stdout`.
- **Rendered Mode**: When `--json` is absent, the human-readable string (`rendered`) is written directly to `stdout`.

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:59-65`

---

# Page: Background Jobs & Worker Processes

# Background Jobs & Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/commands/setup.md](plugins/mlintern/commands/setup.md)
- [plugins/mlintern/scripts/lib/process.mjs](plugins/mlintern/scripts/lib/process.mjs)
- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)

</details>



## Purpose and Scope
This page details the background job architecture and worker process lifecycle managed by the `mlintern` Claude Code plugin companion script (`plugins/mlintern/scripts/mlintern-companion.mjs`). It covers how long-running machine learning operations (such as training or evaluation scripts driven by `ml-intern`) are spawned as detached background processes, how their output logs are streamed and persisted, how status and liveness are monitored using process identifiers (`pid`), and how cancellation requests are handled.

---

## 1. Job Lifecycle & Architecture

Background jobs transition through several states (`queued`, `running`, `completed`, `failed`, `cancelled`). When a user executes a run command with background flags, the main companion process initializes a job record, spawns a detached worker process, and immediately returns control to the user.

```
+-----------------------------------------------------------------+
| Natural Language Space: User invokes /mlintern:run --background |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Code Space: plugins/mlintern/scripts/mlintern-companion.mjs     |
| - parseArgs()                                                   |
| - handleRun() / spawnWorker()                                   |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Process Space: Detached Node.js Worker Process                  |
| - plugins/mlintern/scripts/mlintern-companion.mjs worker        |
| - handleWorker()                                                |
| - runMlInternStreaming() -> spawns "ml-intern" binary           |
+-----------------------------------------------------------------+
```

### Diagram Title: Job Spawning and Execution Architecture
```mermaid
graph TD
    A["User Command (/mlintern:run)"] -->|Calls| B["plugins/mlintern/scripts/mlintern-companion.mjs"]
    B -->|Spawns Detached| C["spawnWorker() (Node.js Process)"]
    C -->|Executes Subcommand| D["worker (plugins/mlintern/scripts/mlintern-companion.mjs)"]
    D -->|Invokes| E["handleWorker()"]
    E -->|Streams Output| F["runMlInternStreaming()"]
    F -->|Executes Binary| G["ml-intern CLI"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:202-213`

---

## 2. Spawning Detached Processes (`spawnWorker`)

Background execution is initiated via `spawnWorker`, which spawns a detached Node.js process running the companion script with the `worker` subcommand.

```javascript
function spawnWorker(cwd, jobId) {
  const scriptPath = path.resolve(path.dirname(new URL(import.meta.url).pathname), "mlintern-companion.mjs");
  const child = spawn(process.execPath, [scriptPath, "worker", "--cwd", cwd, "--job-id", jobId], {
    cwd,
    env: process.env,
    detached: true,
    stdio: "ignore",
    windowsHide: true
  });
  child.unref();
  return child.pid ?? null;
}
```

Key characteristics of `spawnWorker`:
- **Detached Execution**: `detached: true` allows the worker to run independently of the parent Claude Code session [plugins/mlintern/scripts/mlintern-companion.mjs:207]().
- **Unreferenced**: `child.unref()` permits the parent process to exit without waiting for the worker to complete [plugins/mlintern/scripts/mlintern-companion.mjs:211]().
- **Standard I/O Isolation**: `stdio: 'ignore'` detaches standard streams so output is routed entirely to persistent log files rather than parent TTY buffers [plugins/mlintern/scripts/mlintern-companion.mjs:208]().

### Diagram Title: Worker Process Spawning Flow
```mermaid
sequenceDiagram
    participant Companion as mlintern-companion.mjs (Parent)
    participant OS as Operating System / Node Runtime
    participant Worker as mlintern-companion.mjs (Worker)

    Companion->>OS: spawn(process.execPath, [scriptPath, "worker", ...], { detached: true })
    OS-->>Companion: Child Process Object (PID)
    Companion->>OS: child.unref()
    Note over Companion,OS: Parent process can now exit safely
    OS->>Worker: Executes worker subcommand
```
Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:202-213`

---

## 3. Worker Execution & Log Streaming (`handleWorker`)

When the worker subcommand runs, it invokes `handleWorker` (or equivalent execution blocks), setting up streaming execution of the underlying `ml-intern` binary. Output chunks are written simultaneously to the console/log files using `runMlInternStreaming`.

```javascript
async function runMlInternStreaming(cwd, prompt, modelName = null) {
  return await new Promise((resolve) => {
    const child = spawn("ml-intern", buildMlInternArgs(prompt, modelName), {
      cwd
    });
    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (chunk) => {
      const text = chunk.toString();
      stdout += text;
      process.stdout.write(text);
    });
    child.stderr.on("data", (chunk) => {
      const text = chunk.toString();
      stderr += text;
      process.stderr.write(text);
    });
    ...
  });
}
```

- **Output Capture**: Both `stdout` and `stderr` streams are captured and appended to job-specific log files via state utilities [plugins/mlintern/scripts/mlintern-companion.mjs:144-153]().
- **Exit Code Propagation**: The exit code from the underlying `ml-intern` invocation determines whether the job status resolves to `completed` (code `0`) or `failed` (non-zero code) [plugins/mlintern/scripts/mlintern-companion.mjs:162-168]().

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:136-170`

---

## 4. Job Liveness & Status Refreshing (`refreshActiveJob`)

To prevent stale job states (e.g., if a worker process crashes or is forcefully terminated), `refreshActiveJob` checks whether the recorded process ID (`pid`) is still active.

```javascript
function refreshActiveJob(cwd, job) {
  if (!["queued", "running"].includes(job.status)) {
    return job;
  }
  if (processAlive(job.pid)) {
    return job;
  }
  const stored = readJobFile(cwd, job.id);
  if (stored) {
    return stored;
  }
  const patched = {
    ...job,
    status: "failed",
    completedAt: new Date().toISOString(),
    pid: null,
    errorMessage: "Worker process exited unexpectedly."
  };
  upsertJob(cwd, patched);
  writeJobFile(cwd, job.id, patched);
  return patched;
}
```

`refreshActiveJob` relies on `processAlive` from process utilities:
```javascript
export function processAlive(pid) {
  if (!Number.isFinite(pid)) {
    return false;
  }
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}
```
If `process.kill(pid, 0)` throws an error, the process is dead, and the job state is updated to `failed` with an unexpected exit message [plugins/mlintern/scripts/lib/process.mjs:12-22](), [plugins/mlintern/scripts/mlintern-companion.mjs:215-235]().

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:215-235`, `plugins/mlintern/scripts/lib/process.mjs:12-22`

---

## 5. Cancellation

Jobs can be cancelled via the `--cancel` option or the `cancel` subcommand. Cancellation relies on `terminateProcess` to send a `SIGTERM` signal to the active worker PID.

```javascript
export function terminateProcess(pid) {
  if (!Number.isFinite(pid)) {
    return false;
  }
  try {
    process.kill(pid, "SIGTERM");
    return true;
  } catch {
    return false;
  }
}
```

When a cancellation request is processed:
1. The companion script locates the target job using `chooseJob` [plugins/mlintern/scripts/mlintern-companion.mjs:75-95]().
2. It invokes `terminateProcess(job.pid)` [plugins/mlintern/scripts/lib/process.mjs:24-34]().
3. The job status is updated to `cancelled`, and state files are synchronized.

Sources: `plugins/mlintern/scripts/mlintern-companion.mjs:75-95`, `plugins/mlintern/scripts/lib/process.mjs:24-34`

---

# Page: State Persistence Library

# State Persistence Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/scripts/lib/state.mjs](plugins/mlintern/scripts/lib/state.mjs)

</details>



## Purpose and Scope

The State Persistence Library (`plugins/mlintern/scripts/lib/state.mjs`) is responsible for managing local state, workspace root discovery, state directory hashing, central state aggregation (`state.json`), individual job metadata files, and streaming log files for background processes spawned by the mlintern plugin. It provides a robust file-based persistence layer designed to survive command invocations and track asynchronous background jobs.

Sources: [plugins/mlintern/scripts/lib/state.mjs:1-132]()

---

## Workspace Resolution and State Directory Hashing

To ensure that different projects and working directories maintain isolated tracking data, the library implements robust path resolution strategies based on git repositories and hashed workspace identifiers.

### Workspace Root Resolution
The function `resolveWorkspaceRoot(cwd)` attempts to find the top-level git directory for the given working directory (`cwd`) [plugins/mlintern/scripts/lib/state.mjs:23-32](). If git is available and successfully returns a root, that path is used; otherwise, it falls back to the provided `cwd` [plugins/mlintern/scripts/lib/state.mjs:28-31]().

### State Directory Hashing
`resolveStateDir(cwd)` builds a unique storage path for each workspace [plugins/mlintern/scripts/lib/state.mjs:34-42](). It computes a sanitized slug from the workspace base directory name and hashes the full workspace path using SHA-256 (truncated to 12 hex characters) to avoid collisions between identically-named directories in different absolute paths [plugins/mlintern/scripts/lib/state.mjs:36-37](). The root directory is determined by checking the environment variable `CLAUDE_PLUGIN_DATA`, defaulting to an OS temporary directory path (`mlintern-plugin`) if unset [plugins/mlintern/scripts/lib/state.mjs:7-8], [plugins/mlintern/scripts/lib/state.mjs:38-40]().

```mermaid
graph TD
    A["UserWorkingDir (cwd)"] --> B["resolveWorkspaceRoot(cwd)"]
    B -->|Git Top-Level Found| C["Workspace Root Path"]
    B -->|Fallback| D["cwd"]
    C --> E["resolveStateDir(cwd)"]
    D --> E
    E -->|Slug & SHA-256 Hash| F["Hashed State Directory"]
    G["CLAUDE_PLUGIN_DATA env"] -->|Override Root| F
    G -->|Unset| H["FALLBACK_ROOT (/tmp/mlintern-plugin)"]
    H --> F
```
Sources: [plugins/mlintern/scripts/lib/state.mjs:7-11](), [plugins/mlintern/scripts/lib/state.mjs:23-42]()

---

## State Schema and Central Index (`state.json`)

The central state file tracks an array of all known jobs across the workspace. 

### Default State Structure
When no state file exists, `defaultState()` initializes a versioned container [plugins/mlintern/scripts/lib/state.mjs:16-21]():
* `version`: Integer set to `1` [plugins/mlintern/scripts/lib/state.mjs:18]()
* `jobs`: Array of job summary objects [plugins/mlintern/scripts/lib/state.mjs:19]()

### State File Operations
* `loadState(cwd)`: Reads and parses `state.json` from the resolved state directory, handling missing files and malformed JSON gracefully by returning the default state [plugins/mlintern/scripts/lib/state.mjs:64-79]().
* `saveState(cwd, state)`: Ensures the jobs directory exists and writes the state object formatted with 2-space indentation to `state.json` [plugins/mlintern/scripts/lib/state.mjs:81-85]().
* `updateState(cwd, mutate)`: Loads the current state, applies a mutation function, and saves it back atomically [plugins/mlintern/scripts/lib/state.mjs:87-91]().

Sources: [plugins/mlintern/scripts/lib/state.mjs:16-21](), [plugins/mlintern/scripts/lib/state.mjs:64-91]()

---

## Job Management and Individual Job Files

Background jobs and worker runs are identified by unique string identifiers and stored as individual JSON files alongside streaming execution logs.

### Job ID Generation
`generateJobId()` creates unique job handles using the prefix `mli-`, a base-36 timestamp, and a random base-36 string component [plugins/mlintern/scripts/lib/state.mjs:93-95]().

### Upserting and Listing Jobs
* `upsertJob(cwd, patch)`: Updates an existing job or creates a new one in the central `state.json` registry [plugins/mlintern/scripts/lib/state.mjs:97-107](). It automatically manages `createdAt` and `updatedAt` ISO timestamps [plugins/mlintern/scripts/lib/state.mjs:98](), [plugins/mlintern/scripts/lib/state.mjs:102](), [plugins/mlintern/scripts/lib/state.mjs:105](). New jobs are unshifted to the front of the jobs array [plugins/mlintern/scripts/lib/state.mjs:102]().
* `listJobs(cwd)`: Returns the array of job objects from `loadState(cwd)` [plugins/mlintern/scripts/lib/state.mjs:109-111]().
* `readJobFile(cwd, jobId)`: Reads and parses a specific job's detailed JSON payload from `jobs/{jobId}.json` [plugins/mlintern/scripts/lib/state.mjs:113-119]().
* `writeJobFile(cwd, jobId, payload)`: Writes detailed job state payloads to `jobs/{jobId}.json` [plugins/mlintern/scripts/lib/state.mjs:121-124]().

```mermaid
graph TD
    A["upsertJob(cwd, patch)"] --> B["loadState(cwd)"]
    B --> C{"Job ID exists in state.jobs?"}
    C -->|No| D["Prepend new job object with createdAt/updatedAt"]
    C -->|Yes| E["Merge patch and update updatedAt timestamp"]
    D --> F["saveState(cwd, state)"]
    E --> F
    F --> G["Write state.json"]
    
    H["writeJobFile(cwd, jobId, payload)"] --> I["ensureStateDir(cwd)"]
    I --> J["Write jobs/{jobId}.json"]
```
Sources: [plugins/mlintern/scripts/lib/state.mjs:93-124]()

---

## Log Management

Worker processes stream output data that must be captured for diagnostic analysis and status reporting.

### Append Log Implementation
`appendLog(cwd, jobId, message)` appends a formatted log line to the file located at `jobs/{jobId}.log` [plugins/mlintern/scripts/lib/state.mjs:126-132](). If the message is empty or falsy, the call is ignored [plugins/mlintern/scripts/lib/state.mjs:127-129](). Each log entry is prefixed with an ISO timestamp [plugins/mlintern/scripts/lib/state.mjs:131]().

| Function Name | Target File | Operation | Description |
| :--- | :--- | :--- | :--- |
| `ensureStateDir(cwd)` | `jobs/` | `fs.mkdirSync` | Recursively creates the state and jobs directory tree [plugins/mlintern/scripts/lib/state.mjs:60-62](). |
| `saveState(cwd, state)` | `state.json` | `fs.writeFileSync` | Serializes global job metadata list [plugins/mlintern/scripts/lib/state.mjs:81-85](). |
| `writeJobFile(cwd, jobId, payload)` | `{jobId}.json` | `fs.writeFileSync` | Stores isolated job run metadata [plugins/mlintern/scripts/lib/state.mjs:121-124](). |
| `appendLog(cwd, jobId, message)` | `{jobId}.log` | `fs.appendFileSync` | Appends timestamped stdout/stderr log entries [plugins/mlintern/scripts/lib/state.mjs:126-132](). |

Sources: [plugins/mlintern/scripts/lib/state.mjs:60-62](), [plugins/mlintern/scripts/lib/state.mjs:81-85](), [plugins/mlintern/scripts/lib/state.mjs:121-124](), [plugins/mlintern/scripts/lib/state.mjs:126-132]()

---

# Page: Process Utilities

# Process Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/commands/setup.md](plugins/mlintern/commands/setup.md)
- [plugins/mlintern/scripts/lib/process.mjs](plugins/mlintern/scripts/lib/process.mjs)

</details>



This page details the process utilities module located at `plugins/mlintern/scripts/lib/process.mjs`. This module provides lightweight, robust wrapper functions around Node.js built-in child process and process control APIs (`node:child_process` and `process.kill`). These utilities are critical for environment verification (such as the `/mlintern:setup` command) and background worker monitoring or lifecycle management.

---

## 1. Core Functions & Implementation

The process utility library exposes three primary functions designed to handle binary probing, process liveness checks, and process termination safely without throwing unhandled exceptions.

### `binaryAvailable`
The `binaryAvailable` function tests whether a given executable binary is installed and reachable within the current working directory or system path [plugins/mlintern/scripts/lib/process.mjs:3-10](). It executes the command synchronously using `spawnSync` [plugins/mlintern/scripts/lib/process.mjs:4]() and inspects the exit status.

```javascript
export function binaryAvailable(command, args = ["--version"], cwd = process.cwd()) {
  const result = spawnSync(command, args, { cwd, encoding: "utf8" });
  if (result.status === 0) {
    const version = (result.stdout || result.stderr || "").trim();
    return { available: true, detail: version || `${command} available` };
  }
  return { available: false, detail: `${command} not available` };
}
```
*Source: [plugins/mlintern/scripts/lib/process.mjs:3-10]()*

### `processAlive`
The `processAlive` function checks if a background job or worker process is currently running [plugins/mlintern/scripts/lib/process.mjs:12-22](). It verifies that the passed parameter is a finite number [plugins/mlintern/scripts/lib/process.mjs:13-15]() and issues a zero-signal test via `process.kill(pid, 0)` [plugins/mlintern/scripts/lib/process.mjs:17](). If the process does not exist or lacks permissions, an error is thrown and caught, returning `false` [plugins/mlintern/scripts/lib/process.mjs:19-21]().

```javascript
export function processAlive(pid) {
  if (!Number.isFinite(pid)) {
    return false;
  }
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}
```
*Source: [plugins/mlintern/scripts/lib/process.mjs:12-22]()*

### `terminateProcess`
The `terminateProcess` function safely sends a `SIGTERM` signal to a target process identifier [plugins/mlintern/scripts/lib/process.mjs:24-34](). Like `processAlive`, it validates that the input is a finite number [plugins/mlintern/scripts/lib/process.mjs:25-27]() and wraps `process.kill` in a `try...catch` block to handle invalid PIDs or already-terminated processes gracefully [plugins/mlintern/scripts/lib/process.mjs:28-33]().

```javascript
export function terminateProcess(pid) {
  if (!Number.isFinite(pid)) {
    return false;
  }
  try {
    process.kill(pid, "SIGTERM");
    return true;
  } catch {
    return false;
  }
}
```
*Source: [plugins/mlintern/scripts/lib/process.mjs:24-34]()*

Sources: [plugins/mlintern/scripts/lib/process.mjs:1-34]()

---

## 2. Integration with Setup and Monitoring

Process utilities bridge system-level availability checks with high-level agent commands. 

### Environment Verification (`setup`)
The `/mlintern:setup` command uses Node.js to execute the companion script, which relies on `binaryAvailable` to verify that required packages and binaries (such as `ml-intern`) are installed and functional [plugins/mlintern/commands/setup.md:1-14]().

```mermaid
graph TD
  A["/mlintern:setup command"] --> B["setup.md frontend"]
  B --> C["mlintern-companion.mjs setup"]
  C --> D["binaryAvailable command"]
  D --> E["spawnSync process check"]
  E --> F["Return availability and version"]
```
*Sources: [plugins/mlintern/commands/setup.md:1-14](), [plugins/mlintern/scripts/lib/process.mjs:1-10]()*

Sources: [plugins/mlintern/scripts/lib/process.mjs:1-34](), [plugins/mlintern/commands/setup.md:1-14]()

---

## 3. Natural Language to Code Entity Mapping

The following diagram bridges conceptual tasks (natural language space) to the underlying code functions and files (code entity space) within the process utility layer.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Check["Check Binary Version"]
    NL_CheckLive["Check if Worker is Running"]
    NL_Kill["Terminate Background Job"]
  end

  subgraph "Code Entity Space"
    CE_ProcessMJS["plugins/mlintern/scripts/lib/process.mjs"]
    CE_BinAvail["binaryAvailable(command, args, cwd)"]
    CE_ProcAlive["processAlive(pid)"]
    CE_TermProc["terminateProcess(pid)"]
  end

  NL_Check --> CE_ProcessMJS
  NL_CheckLive --> CE_ProcessMJS
  NL_Kill --> CE_ProcessMJS

  CE_ProcessMJS --> CE_BinAvail
  CE_ProcessMJS --> CE_ProcAlive
  CE_ProcessMJS --> CE_TermProc
```
*Sources: [plugins/mlintern/scripts/lib/process.mjs:1-34]()*

Sources: [plugins/mlintern/scripts/lib/process.mjs:1-34]()

---

## 4. Process Lifecycle Data Flow

When monitoring or terminating background tasks, the state management and companion runtime rely on `processAlive` and `terminateProcess` to inspect and modify process states.

```mermaid
graph TD
  subgraph "Companion Runtime"
    CR_Main["mlintern-companion.mjs"]
  end

  subgraph "Process Utility Layer"
    PU_Alive["processAlive(pid)"]
    PU_Term["terminateProcess(pid)"]
  end

  subgraph "Operating System"
    OS_Signal["Signal 0 Test / SIGTERM"]
  end

  CR_Main -->|Query status| PU_Alive
  CR_Main -->|Cancel / Stop| PU_Term
  
  PU_Alive --> OS_Signal
  PU_Term --> OS_Signal
```
*Sources: [plugins/mlintern/scripts/lib/process.mjs:12-34]()*

Sources: [plugins/mlintern/scripts/lib/process.mjs:1-34]()

---

# Page: Example ML Workloads

# Example ML Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



The purpose of this page is to provide a high-level overview of the example machine learning workloads included and executed within the `ml-intern` ecosystem. Specifically, the repository features reference implementations such as `whisper_urdu_finetune.py`, which demonstrates end-to-end automatic speech recognition (ASR) fine-tuning, metric evaluation, and experiment tracking.

As a parent page, this section outlines the overarching architecture of the ML workflows and artifact management. For deep technical details, implementations, and granular configuration steps, please refer to the child pages:
- For pipeline internals, dataset ingestion, and training loops, see [Whisper Urdu Fine-Tuning Pipeline](#4.1).
- For experiment tracking, metric logging, and ignored output directories, see [Experiment Tracking & Artifacts](#4.2).

---

## Whisper Urdu Fine-Tuning Pipeline Overview

The reference workload implements fine-tuning for `openai/whisper-small` on the Urdu split of the Google FLEURS dataset (`google/fleurs`, config `ur_pk`) [whisper_urdu_finetune.py:1-40](). The script configures budget-conscious hyperparameters optimized for single-GPU environments [whisper_urdu_finetune.py:44-57](), initializes tracking via `trackio` [whisper_urdu_finetune.py:59-64](), and loads the processor and model with explicit language and task configurations [whisper_urdu_finetune.py:67-90]().

To bridge natural language workload concepts to the actual codebase implementation, the following diagram maps functional pipeline stages to their respective python entities:

```mermaid
graph TD
    A["Dataset Loading (FLEURS ur_pk)"] -->|"load_dataset()"| B["Dataset Preprocessing & Resampling"]
    B -->|"prepare_dataset()"| C["Sequence-to-Sequence Training"]
    C -->|"Seq2SeqTrainer"| D["Evaluation & Metrics (WER/CER)"]
    
    sub: "Code Entity Space"
    A_Code["DatasetDict load_dataset() [whisper_urdu_finetune.py:99-102]"]
    B_Code["prepare_dataset() & Audio [whisper_urdu_finetune.py:113-146]"]
    C_Code["Seq2SeqTrainer & DataCollatorSpeechSeq2SeqWithPadding [whisper_urdu_finetune.py:23-24,167-195]"]
    D_Code["evaluate.load('wer') [whisper_urdu_finetune.py:200-201]"]
    
    A --- A_Code
    B --- B_Code
    C --- C_Code
    D --- D_Code
```
*Figure 1: Mapping natural language ASR fine-tuning concepts to `whisper_urdu_finetune.py` code entities.*

Sources: `whisper_urdu_finetune.py:1-203`

For detailed information regarding data loaders, audio resampling, tokenization, custom data collators, and metrics computation, see [Whisper Urdu Fine-Tuning Pipeline](#4.1).

---

## Experiment Tracking & Artifact Management

Experiment runs utilizing `ml-intern` scripts integrate with `trackio` for telemetry and log persistence. The fine-tuning script initializes tracking immediately upon startup [whisper_urdu_finetune.py:59-64](), directing checkpoints and output files to designated local directories such as `./whisper-small-ur` [whisper_urdu_finetune.py:38](). 

The relationship between experiment state telemetry, runtime artifacts, and local filesystem targets is illustrated below:

```mermaid
graph LR
    A["Runtime Execution"] -->|"trackio.init()"| B["Trackio Logger"]
    A -->|"Seq2SeqTrainer"| C["Output Checkpoints Directory"]
    
    sub: "Code Entity Space"
    B_Code["trackio.init() [whisper_urdu_finetune.py:61-64]"]
    C_Code["OUTPUT_DIR = ./whisper-small-ur [whisper_urdu_finetune.py:38]"]
    
    B --- B_Code
    C --- C_Code
```
*Figure 2: Association between logging components and filesystem output directories.*

Sources: `whisper_urdu_finetune.py:38, 59-64`

For full details on experiment logging configuration, output directory structures, and gitignore patterns for session artifacts, see [Experiment Tracking & Artifacts](#4.2).

---

# Page: Whisper Urdu Fine-Tuning Pipeline

# Whisper Urdu Fine-Tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



## Purpose and Scope

This page documents the Whisper Urdu fine-tuning pipeline implemented in `whisper_urdu_finetune.py`. The script provides an end-to-end Automated Speech Recognition (ASR) workflow targeting the Urdu language (`ur_pk`) using the `google/fleurs` dataset and `openai/whisper-small`. It covers configuration parameters, experiment tracking via `trackio`, dataset loading and 16kHz audio resampling, preprocessing with feature extraction and tokenization, custom data collating, evaluation metrics (Word Error Rate and Character Error Rate), training using `Seq2SeqTrainer`, and final Hugging Face Hub uploads.

---

## Configuration & Hyperparameters

The pipeline is configured for cost-efficient fine-tuning on a single T4 GPU, utilizing budget-conscious hyperparameters to restrict training time and cost [whisper_urdu_finetune.py:44-57](). 

Key configuration constants defined in the script include:
- `MODEL_NAME`: `"openai/whisper-small"` (244M parameter ASR model) [whisper_urdu_finetune.py:32]().
- `DATASET_NAME` / `DATASET_CONFIG`: `"google/fleurs"` with config `"ur_pk"` [whisper_urdu_finetune.py:33-34]().
- `LANGUAGE` / `TASK`: `"urdu"` and `"transcribe"` [whisper_urdu_finetune.py:35-36]().
- `TRAIN_BATCH_SIZE` / `EVAL_BATCH_SIZE`: `8` with `GRADIENT_ACCUMULATION_STEPS = 2` (effective batch size of 16) [whisper_urdu_finetune.py:46-48]().
- `LEARNING_RATE`: `1e-5` with `WARMUP_STEPS = 200` and `MAX_STEPS = 2000` [whisper_urdu_finetune.py:49-51]().
- `MAX_DURATION_SEC`: `30.0` seconds for audio length filtering [whisper_urdu_finetune.py:55]().

Experiment tracking is initialized at startup via `trackio.init()` to log metrics and session artifacts [whisper_urdu_finetune.py:59-65]().

Sources: [whisper_urdu_finetune.py:30-65]()

---

## Model & Processor Initialization

The pipeline loads `WhisperProcessor` and configures it specifically for Urdu transcription by assigning language and task tokens [whisper_urdu_finetune.py:73-79](). Similarly, `WhisperForConditionalGeneration` is loaded from pretrained weights, and its generation config is updated to force Urdu decoding parameters, removing suppress tokens that could restrict target character sets [whisper_urdu_finetune.py:81-89]().

```mermaid
graph TD
    A["MODEL_NAME='openai/whisper-small'"] --> B["WhisperProcessor.from_pretrained()"]
    A --> C["WhisperForConditionalGeneration.from_pretrained()"]
    B --> D["processor.tokenizer.set_prefix_tokens()"]
    C --> E["model.generation_config configuration"]
    D --> F["Ready Pipeline Components"]
    E --> F

    sub5["Sources: whisper_urdu_finetune.py:67-91"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Processor and Model Initialization Flow*

Sources: [whisper_urdu_finetune.py:67-91]()

---

## Dataset Loading & Preprocessing

The script retrieves the train, validation, and test splits of the `google/fleurs` (`ur_pk`) dataset using the `datasets` library [whisper_urdu_finetune.py:99-102](). Audio columns are cast to a 16kHz sampling rate to match Whisper's input expectations [whisper_urdu_finetune.py:114]().

Preprocessing is handled by the `prepare_dataset()` function, which performs the following operations:
1. Enforces a maximum duration filter (`MAX_DURATION_SEC`), discarding samples exceeding 30 seconds [whisper_urdu_finetune.py:127-133]().
2. Extracts log-mel filterbank features using `processor.feature_extractor` [whisper_urdu_finetune.py:135-141]().
3. Tokenizes text transcriptions using `processor.tokenizer` [whisper_urdu_finetune.py:145]().
4. Filters out invalid or filtered-out `None` entries from the mapped dataset [whisper_urdu_finetune.py:155-160]().

Sources: [whisper_urdu_finetune.py:93-162]()

---

## Data Collator & Metric Evaluation

To handle variable-length audio features and label sequences during batch creation, the pipeline defines a custom data collator class `DataCollatorSpeechSeq2SeqWithPadding` [whisper_urdu_finetune.py:166-196](). 

Key behaviors of `DataCollatorSpeechSeq2SeqWithPadding`:
- Pads input features to the maximum length in the batch using `processor.feature_extractor.pad()` [whisper_urdu_finetune.py:173-174]().
- Pads target label sequences using `processor.tokenizer.pad()` [whisper_urdu_finetune.py:177-178]().
- Masks padding tokens with `-100` so they are ignored during loss computation [whisper_urdu_finetune.py:180-183]().
- Strips the beginning-of-sequence (BOS) token if it is prepended to the label sequence [whisper_urdu_finetune.py:185-187]().

Evaluation metrics are loaded using the `evaluate` library for Word Error Rate (`wer`) and Character Error Rate (`cer`) [whisper_urdu_finetune.py:200-201]().

```mermaid
graph TD
    NL_Dataset["FLEURS Urdu Audio & Transcriptions"] --> Code_Load["load_dataset() whisper_urdu_finetune.py:99-102"]
    Code_Load --> Code_Audio["Audio(sampling_rate=16_000) whisper_urdu_finetune.py:114"]
    Code_Audio --> Code_Prep["prepare_dataset() whisper_urdu_finetune.py:123-146"]
    Code_Prep --> Code_Filter["vectorized_datasets.filter() whisper_urdu_finetune.py:159"]
    Code_Filter --> Code_Collator["DataCollatorSpeechSeq2SeqWithPadding whisper_urdu_finetune.py:166-196"]
    Code_Collator --> Code_Trainer["Seq2SeqTrainer Training & WER/CER Evaluation"]

    sub5["Sources: whisper_urdu_finetune.py:93-203"]
    style sub5 fill:none,stroke:none
```
*Figure 2: Natural Language to Code Entity Pipeline Flow*

Sources: [whisper_urdu_finetune.py:166-203]()

---

# Page: Experiment Tracking & Artifacts

# Experiment Tracking & Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



## Purpose & Scope
This page details the experiment tracking, output directory structures, and version control hygiene implemented in the mlintern plugin ecosystem. Specifically, it examines how training runs utilize `trackio` for metrics logging, where checkpoints and evaluation results are persisted, and how transient logs and session artifacts are managed via `.gitignore`.

Sources: [whisper_urdu_finetune.py:1-450](), [.gitignore:1-4]()

---

## Trackio Logging Architecture
Experiment tracking in training scripts (such as the Whisper fine-tuning pipeline) is driven by the `trackio` library [whisper_urdu_finetune.py:27-27](). 

Before model loading or dataset preparation occurs, the experiment session is initialized using `trackio.init` [whisper_urdu_finetune.py:61-64]():

```python
trackio.init(
    name="whisper-small-urdu-finetune",
    log_freq=5,
)
```

This call configures the tracking context, setting the experiment name and logging frequency (`log_freq=5`) to capture intermediate training metrics, loss values, and validation scores (such as Word Error Rate and Character Error Rate) without overwhelming the I/O subsystem.

```mermaid
graph TD
    A["UserScriptExecution"] --> B["trackioInit"]
    B --> C["trackio.init"]
    C --> D["WhisperSmallUrduFinetuneSession"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language to Code Entity Space mapping for tracking initialization.*

Sources: [whisper_urdu_finetune.py:27-27](), [whisper_urdu_finetune.py:61-64]()

---

## Output Directories & Checkpoint Management
Trained models, processor states, and intermediate checkpoints are written to dedicated local directories configured in the pipeline parameters. For example, the Whisper pipeline targets a specific output directory [whisper_urdu_finetune.py:38-38]():

| Parameter / Variable | Value | Role in Pipeline |
| :--- | :--- | :--- |
| `OUTPUT_DIR` | `./whisper-small-ur` | Destination for model weights, optimizer states, and tokenizer configs [whisper_urdu_finetune.py:38-38]() |
| `HUB_MODEL_ID` | `gradio-ci/whisper-small-urdu-fleurs` | Hugging Face Hub target repository for final model publishing [whisper_urdu_finetune.py:39-39]() |
| `SAVE_STEPS` | `500` | Frequency (in steps) at which checkpoint directories are written to disk [whisper_urdu_finetune.py:54-54]() |

```mermaid
graph TD
    A["TrainingPipeline"] --> B["Seq2SeqTrainer"]
    B --> C["OUTPUT_DIR"]
    C --> D["WhisperSmallUrduModelWeights"]
    C --> E["TokenizerConfigs"]
    C --> F["OptimizerStates"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Data flow from trainer execution to local output directories.*

Sources: [whisper_urdu_finetune.py:38-39](), [whisper_urdu_finetune.py:54-54]()

---

## Artifact Hygiene & `.gitignore` Configuration
To prevent local workspace pollution and accidental commits of large binary weights, log files, or ephemeral session data, the repository maintains strict exclusion rules via `.gitignore` [.gitignore:1-4]().

The exclusion patterns cover:
- Node module dependencies (`node_modules/`) [.gitignore:1-1]()
- Operating system metadata files (`.DS_Store`) [.gitignore:2-2]()
- Generic log files (`*.log`) [.gitignore:3-3]()
- Session-specific logging directories (`session_logs/`) [.gitignore:4-4]()

```mermaid
graph TD
    A["WorkspaceDirectory"] --> B["GitIgnoreFilter"]
    B --> C["NodeModulesIgnored"]
    B --> D["DotDSStoreIgnored"]
    B --> E["WildcardLogIgnored"]
    B --> F["SessionLogsIgnored"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Mapping of repository artifact exclusion rules.*

Sources: [.gitignore:1-4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/mlintern/scripts/lib/state.mjs](plugins/mlintern/scripts/lib/state.mjs)
- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)
- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



This page provides technical definitions and system terminology for core concepts, environment variables, internal identifiers, workflow primitives, and machine learning datasets/metrics referenced throughout the `mlintern-plugin` codebase and its associated `ml-intern` ecosystem.

---

## 1. Core Ecosystem Definitions

### ml-intern
An open-source machine learning engineer agent developed by Hugging Face (`https://github.com/huggingface/ml-intern`) capable of researching, writing, and executing end-to-end ML workflows including fine-tuning, evaluation, and model shipping [README.md:5](). The plugin wraps this agent by invoking the `ml-intern` command-line binary via child process execution [plugins/mlintern/scripts/mlintern-companion.mjs:117]().

### mlintern plugin (`mlintern-plugin`)
The Claude Code plugin package hosted in this repository (`https://github.com/huggingface/mlintern-plugin`) that bridges Claude Code slash commands (`/mlintern:run`, `/mlintern:setup`) with the local `ml-intern` agent runtime [README.md:11-19](). It consists of markdown command declarations, companion Node.js scripts, and state management utilities [plugins/mlintern/scripts/mlintern-companion.mjs:1]().

### marketplace
The Claude Code plugin registry and distribution mechanism used to add external plugin channels and install packages (e.g., `/plugin marketplace add huggingface/mlintern-plugin`) [README.md:53]().

Sources:
- README.md:5-19
- plugins/mlintern/scripts/mlintern-companion.mjs:117-121

---

## 2. Environment Variables & Storage

### CLAUDE_PLUGIN_ROOT
The root directory allocated by the Claude Code host environment where the plugin files are unpacked and executed.

### CLAUDE_PLUGIN_DATA
An optional environment variable pointing to the designated data directory for Claude plugins [plugins/mlintern/scripts/lib/state.mjs:7](). When defined, the state persistence library uses `${CLAUDE_PLUGIN_DATA}/state` as the base directory for repository workspaces [plugins/mlintern/scripts/lib/state.mjs:38-40](); otherwise, it falls back to the OS temporary directory (`os.tmpdir()`) [plugins/mlintern/scripts/lib/state.mjs:8]().

### Job ID (`mli-`)
A unique string identifier prefixed with `mli-` assigned to every asynchronous task execution [plugins/mlintern/scripts/lib/state.mjs:93-95](). Generated using a base-36 timestamp combined with random alphanumeric characters (e.g., `mli-k8xyz12-ab34cd`), it serves as the primary key for job records stored in `state.json` and individual `<job-id>.json` files [plugins/mlintern/scripts/lib/state.mjs:52-54]().

### Worker
A detached background Node.js process spawned by the companion script to execute ML tasks asynchronously without blocking the primary Claude Code interface [plugins/mlintern/scripts/mlintern-companion.mjs:202-213](). Spawned by invoking `spawnWorker` with the `worker` subcommand [plugins/mlintern/scripts/mlintern-companion.mjs:204](), it monitors process execution and logs output streams to disk [plugins/mlintern/scripts/lib/state.mjs:126-132]().

Sources:
- plugins/mlintern/scripts/lib/state.mjs:7-42
- plugins/mlintern/scripts/lib/state.mjs:52-54
- plugins/mlintern/scripts/lib/state.mjs:93-95
- plugins/mlintern/scripts/mlintern-companion.mjs:202-213

---

## 3. Machine Learning & Workload Definitions

### WER / CER (Word Error Rate / Character Error Rate)
Standard evaluation metrics for automatic speech recognition (ASR) systems loaded via the Hugging Face `evaluate` library (`evaluate.load("wer")`, `evaluate.load("cer")`) [whisper_urdu_finetune.py:200-201](). They measure transcription accuracy by computing insertion, deletion, and substitution errors at the word and character levels respectively.

### FLEURS
The Google FLEURS dataset (`google/fleurs`) (`whisper_urdu_finetune.py:33`), specifically the Urdu subset (`ur_pk`) containing roughly 10 hours of public speech audio data [whisper_urdu_finetune.py:7](). Used as the primary benchmark and training corpus in the Whisper Urdu fine-tuning pipeline example [whisper_urdu_finetune.py:100-102]().

### trackio
A lightweight experiment tracking library initialized via `trackio.init()` [whisper_urdu_finetune.py:59-64]() used in example ML scripts (`whisper_urdu_finetune.py`) to record training metrics, hyperparameters, and artifacts.

Sources:
- whisper_urdu_finetune.py:7-27
- whisper_urdu_finetune.py:59-64
- whisper_urdu_finetune.py:100-102
- whisper_urdu_finetune.py:200-201

---

## 4. Natural Language to Code Entity Space Mappings

The following diagrams bridge natural language concepts to their precise implementations in the codebase.

### Diagram 1: Conceptual Concepts to Companion Script Functions

```mermaid
graph TD
    A["NaturalLanguageTask"] -->|"/mlintern:run"| B["handleRun()"]
    C["VerificationRequest"] -->|"/mlintern:setup"| D["buildSetupPayload()"]
    E["BackgroundExecution"] -->|"spawnWorker"| F["spawnWorker()"]
    G["StatePersistence"] -->|"state.mjs"| H["upsertJob()"]
    
    sub5["CodeEntitySpace"]
    style sub5 fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
Sources:
- plugins/mlintern/scripts/mlintern-companion.mjs:172-186
- plugins/mlintern/scripts/mlintern-companion.mjs:202-213
- plugins/mlintern/scripts/lib/state.mjs:97-107

### Diagram 2: Job Lifecycle and Storage Architecture

```mermaid
graph TD
    A["JobIdentifier"] -->|format| B["generateJobId()"]
    C["JobRecordStorage"] -->|path| D["resolveJobFile()"]
    E["LogStreaming"] -->|path| F["resolveJobLogFile()"]
    G["WorkspaceDetection"] -->|command| H["resolveWorkspaceRoot()"]
    
    sub6["CodeEntitySpace"]
    style sub6 fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
Sources:
- plugins/mlintern/scripts/lib/state.mjs:23-32
- plugins/mlintern/scripts/lib/state.mjs:52-58
- plugins/mlintern/scripts/lib/state.mjs:93-95