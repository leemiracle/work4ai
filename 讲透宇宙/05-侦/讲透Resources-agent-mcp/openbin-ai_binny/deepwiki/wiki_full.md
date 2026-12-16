# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/binny-on-dark.png](docs/binny-on-dark.png)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



BINNY is an open-source agent harness designed for automated reverse engineering [README.md:10](). It acts as an execution and orchestration layer that pairs arbitrary Large Language Models (Claude, GPT, DeepSeek, Qwen, Kimi, Gemini, Bedrock, or local models via Ollama/LM Studio) with deterministic reverse engineering tooling, playbooks, budget tracking, and checkpointing [README.md:12](). BINNY integrates with the OpenBin [README.md:12]() and OpenAPK platforms or processes binaries directly from local storage [README.md:12]().

The application initializes via the CLI entrypoint in `main.go`, where command-line flags are evaluated, endpoints and configurations are loaded, authentication token sources are established, and the Bubble Tea terminal user interface (TUI) is launched [main.go:30-78]().

Sources: [README.md:10-14](), [main.go:30-78]()

## High-Level Architecture & Code Mapping

The BINNY architecture separates the user interaction layer (Bubble Tea TUI), the agent execution engine, the deterministic tool surface, and the LLM provider abstraction. The mapping between natural language architectural concepts and underlying Go code structures is outlined below.

Title: Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        TUI["Terminal UI Layer"]
        Engine["Agent Analysis Engine"]
        Tools["Deterministic Tool Surface"]
        Providers["LLM Provider Abstraction"]
        Auth["Authentication & Credentials"]
    end

    subgraph "Code Entity Space"
        TUI_Code["internal/tui (*tui.Model) [internal/tui/]" ]
        Engine_Code["internal/app (app.Session) [internal/app/]" ]
        Tools_Code["internal/tools (Tool Registry) [internal/tools/]" ]
        Providers_Code["internal/config & internal/api [internal/config/]"]
        Auth_Code["internal/auth (auth.NewTokenSource) [internal/auth/]" ]
    end

    TUI --> TUI_Code
    Engine --> Engine_Code
    Tools --> Tools_Code
    Providers --> Providers_Code
    Auth --> Auth_Code
```

Sources: [main.go:18-25](), [main.go:56-62]()

## Execution Flow & Initialization

When invoked, `main.run()` parses flags such as `--sample` for raw binary active extraction and `--version`, loads configurations via `config.Load()`, establishes Keycloak-backed authentication token sources via `auth.NewTokenSource()`, instantiates the API client and session container, and starts the Bubble Tea program loop [main.go:37-78]().

Title: BINNY Startup Flow

```mermaid
graph TD
    Start["main.main()"] --> Run["main.run() [main.go:37-78]"]
    Run --> ParseFlags["flag.Parse() [main.go:43]"]
    ParseFlags --> LoadCfg["config.Load() [main.go:51]"]
    LoadCfg --> InitAuth["auth.NewTokenSource() [main.go:56]"]
    InitAuth --> InitAPI["api.New() [main.go:61]"]
    InitAPI --> InitSess["app.NewSession() [main.go:62]"]
    InitSess --> InitTUI["tui.New() [main.go:73]"]
    InitTUI --> TeaRun["p.Run() [main.go:76]"]
```

Sources: [main.go:37-78]()

## Repository Layout & Build Structure

The repository is organized into core runtime packages and release infrastructure scripts:
- `main.go`: Command-line parser, session initialization, and entrypoint bootstrap [main.go:1-78]().
- `internal/api/`: API client implementations interfacing with OpenBin and OpenAPK backends.
- `internal/app/`: Session state management, agent loop orchestration, and run configurations.
- `internal/auth/`: Keycloak authentication credential and token source management.
- `internal/config/`: Configuration file schema management and endpoint resolution (`~/.config/binny/config.json`) [README.md:58]().
- `internal/tui/`: Bubble Tea terminal user interface models, screens, and REPL views.
- `scripts/release-local.sh`: Local cross-compilation toolchain script targeting multiple operating systems and architectures [scripts/release-local.sh:1-30]().

Sources: [main.go:1-78](), [scripts/release-local.sh:1-30]()

## Child Pages

For detailed technical documentation on specific subsystems, refer to the following child pages:

- **Getting Started & CLI Usage**: Covers installation scripts, flag options (`--sample`, `--version`), first-run setup, slash command references, and autonomy mode selection [README.md:18-87]().
- **Configuration & Credentials**: Details `~/.config/binny/config.json` schema, BYOK provider keys, endpoint configurations, context tokens, and Keycloak authentication sources [README.md:57-58]().
- **Licensing & Contributing**: Explains the AGPL-3.0 licensing model, commercial dual-licensing, and the Contributor License Agreement (CLA) workflow [README.md:102-106]().

Sources: [README.md:18-106]()

---

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/tui/setup.go](internal/tui/setup.go)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



This page covers the technical implementation of BINNY's initialization lifecycle, CLI argument parsing, installation vectors, release bundling, the first-run key setup state machine, and the slash command / mode / autonomy selection architecture.

---

## 1. Installation & Distribution Vectors

BINNY supports automated installation via shell scripts on POSIX systems and PowerShell on Windows, alongside prebuilt cross-compiled binary packages published through automated release workflows [README.md:16-38]().

### Install Scripts and Execution
* **macOS and Linux**: Downloads and executes the installation shell script from `https://openbin.ai/install-binny.sh` [README.md:20-22]().
* **Windows (PowerShell)**: Fetches and executes the installer script via `irm https://openbin.ai/install-binny.ps1 | iex` [README.md:24-28]().
* **Credential Prerequisite**: BINNY integrates with the existing `openbin` CLI authentication session [README.md:33](). Users must run `openbin login` prior to launching BINNY to provision Keycloak-backed OAuth credentials [main.go:9]().

### Local Build and Release Script Pipeline
Developers can build from source using standard Go toolchains [README.md:90-95]() or cross-compile multi-platform release assets using the local release script `scripts/release-local.sh` [scripts/release-local.sh:1-30](). The script targets `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, and `windows/amd64`, compiling with stripped symbol tables and injected version strings [scripts/release-local.sh:16-20]().

```mermaid
graph TD
  A["ReleaseScript<br/>scripts/release-local.sh"] --> B["GoVetAndTest<br/>scripts/release-local.sh:15"]
  B --> C["CrossCompileTargets<br/>scripts/release-local.sh:16-24"]
  C --> D["LinuxBuild<br/>linux/amd64, linux/arm64"]
  C --> E["DarwinBuild<br/>darwin/amd64, darwin/arm64"]
  C --> F["WindowsBuild<br/>windows/amd64"]
  D --> G["PackageTarball<br/>scripts/release-local.sh:22"]
  E --> G
  F --> H["PackageZip<br/>scripts/release-local.sh:22"]
  G --> I["GitHubRelease<br/>openbin-ai/binny-releases"]
  H --> I
```
*Sources: [README.md:16-38](), [scripts/release-local.sh:1-30]()*

---

## 2. CLI Flags & Initialization Lifecycle

When the `binny` binary executes, control enters `main()` in `main.go`, which delegates immediately to `run()` [main.go:30-36](). The application parses command-line flags, initializes configuration endpoints, sets up authentication token sources, constructs the API client, binds session state, and boots the Bubble Tea Terminal UI (TUI) [main.go:37-78]().

### Flag Definitions
* `--sample <path>`: Points BINNY at a raw binary or APK sample on disk to enable active extraction [main.go:38-41](). The raw bytes never leave the local machine [main.go:38-39](). Without this flag, active extraction tools are disabled [README.md:47]().
* `--version`: Prints the version string stamped via `-ldflags` during compilation and exits immediately [main.go:27-28, 42-47]().

### Initialization Data Flow

```mermaid
graph TD
  A["CommandLine<br/>main.main"] --> B["ParseFlags<br/>main.run<br/>main.go:41-43"]
  B -->|"--version"| C["PrintVersionAndExit<br/>main.go:44-47"]
  B -->| "Normal Boot" | D["LoadEndpoints<br/>config.LoadEndpoints<br/>main.go:49"]
  D --> E["LoadConfig<br/>config.Load<br/>main.go:51-54"]
  E --> F["NewTokenSource<br/>auth.NewTokenSource<br/>main.go:56-59"]
  F --> G["NewAPIClient<br/>api.New<br/>main.go:61"]
  G --> H["NewSession<br/>app.NewSession<br/>main.go:62"]
  H --> I["EvaluateSetupCondition<br/>cfg.HasConfiguredKey()<br/>main.go:68-71"]
  I --> J["InitTUIModel<br/>tui.New<br/>main.go:73"]
  J --> K["StartBubbleTeaProgram<br/>tea.NewProgram<br/>main.go:74-77"]
```
*Sources: [main.go:1-78]()*

---

## 3. First-Run Setup & BYOK Key Provisioning

If no Bring-Your-Own-Key (BYOK) is configured and the selected provider is not AWS Bedrock (which relies on ambient AWS credentials), BINNY launches directly into the interactive setup screen (`screenSetup`) [main.go:68-71](), [internal/tui/setup.go:30-50]().

### Setup Screen Architecture
The setup state machine operates across three distinct stages defined in `internal/tui/setup.go`:
1. **Stage 0 (Provider Selection)**: The user navigates through configured providers using arrow keys (`up`/`down`) and selects a target with `enter` or `k` [internal/tui/setup.go:106, 126-163]().
2. **Stage 1 (Key Input)**: For providers requiring an API key, BINNY presents a masked text input (`textinput.Model`) [internal/tui/setup.go:108, 146-150](). Pasted keys are sanitized by extracting the first whitespace-delimited token to discard trailing newlines or clipboard artifacts [internal/tui/setup.go:176-182](). Keys are securely persisted to `~/.config/binny/config.json` with `0600` permissions [internal/tui/setup.go:15, 186-189]().
3. **Stage 2 (Model Discovery)**: Once a key is validated, BINNY seeds the model list from static configuration and dispatches an asynchronous background fetch (`fetchModelsCmd`) to query live models from the provider endpoint (`GET /models`) [internal/tui/setup.go:52-78]().

```mermaid
graph TD
  A["StartSetup<br/>tui.Model.openKeySetup<br/>internal/tui/setup.go:30-50"] --> B["Stage0_PickProvider<br/>updateSetupProvider<br/>internal/tui/setup.go:116-165"]
  B -->|ProviderNeedsKey| C["Stage1_EnterKey<br/>updateSetupKey<br/>internal/tui/setup.go:168-198"]
  B -->|ProviderReadyOrBedrock| D["Stage2_PickModel<br/>enterModelPick<br/>internal/tui/setup.go:55-70"]
  C -->|KeyEnteredAndSaved| D
  D --> E["AsyncModelDiscovery<br/>fetchModelsCmd<br/>internal/tui/setup.go:73-78"]
  E --> F["HandleModelsFetched<br/>handleModelsFetched<br/>internal/tui/setup.go:80-94"]
  F --> G["FinishSetup<br/>ReturnToREPL"]
```
*Sources: [internal/tui/setup.go:1-216]()*

---

## 4. Slash Command Reference & Execution Flow

BINNY uses slash commands within the terminal REPL to control agent execution loops, configure analysis lenses, inspect outputs, and manage providers [README.md:72-87](). Typing `/` opens the command palette autocomplete menu [README.md:70]().

### Command Reference Table

| Command | Description | Code / Session Action |
| :--- | :--- | :--- |
| `/investigate` | Start the full analysis loop (triage $\rightarrow$ investigate $\rightarrow$ draft) [README.md:41, 74]() | Triggers agent investigation state machine |
| `/ask` | Q&A mode on the current project / inspect claims [README.md:45, 75]() | Switches agent prompt focus to verification mode |
| `/autonomy <mode>` | Set autonomy level (`autonomous`, `supervised`, `collaborative`) [README.md:43, 76]() | Updates `sess.Autonomy` |
| `/mode malware\|vuln` | Switch analysis lens [README.md:41, 77]() | Updates classification playbooks and prompt structures |
| `/sample <path>` | Attach raw binary for active extraction [README.md:47, 78]() | Binds `sess.SamplePath` |
| `/decompile <path> [proc]` | Run local Ghidra/JADX decompiler worker [README.md:49, 79]() | Invokes local analysis container/worker |
| `/upload` | Create OpenAPK project from local APK [README.md:49, 80]() | Uploads decompiled project structure to OpenAPK API |
| `/samples`, `/switch` | Manage multi-sample projects (droppers/payloads) [README.md:49, 81]() | Switches active sample context in session |
| `/workspace [path]` | Configure persistent sandbox workspace [README.md:47, 82]() | Mounts workspace into sandbox container |
| `/draft`, `/findings`, `/save` | Render or push report artifacts [README.md:53, 83]() | Displays or pushes findings to backend API |
| `/model`, `/key`, `/endpoint`, `/models` | Configure LLM providers and endpoints [README.md:57, 84]() | Opens setup or updates config structures |
| `/budget [n]` | Set per-project token budget [README.md:85]() | Configures spend tracking limits |
| `/status`, `/settings`, `/project` | Inspect session metrics, budgets, and project metadata [README.md:86]() | Renders auxiliary status/settings screen |

*Sources: [README.md:41-87](), [main.go:37-78]()*

---

## 5. Autonomy & Mode Selection

BINNY supports operational branching based on execution autonomy levels and analytical lens modes [README.md:41-43]().

### Autonomy Modes
* **`autonomous`**: Runs straight through to a finished draft without interrupting the user [README.md:43]().
* **`supervised`**: Pauses at critical phase boundaries and whenever the agent encounters ambiguity, prompting the user for clarification [README.md:43]().
* **`collaborative`**: Conducts an interactive pre-write interview covering target audience, analysis depth, and specific technical framing before generating the report [README.md:43]().

### Analysis Lens Modes (`/mode`)
* **`malware`**: Classifies samples against the STIX 2.1 malware vocabulary, focusing on indicators of compromise (IOCs), persistence mechanisms, command-and-control (C2), and extraction [README.md:41]().
* **`vuln`**: Focuses on vulnerability research playbooks, code reachability, sink analysis, and proof-of-concept verification [README.md:41]().

```mermaid
graph TD
  A["UserCommand<br/>/autonomy or /mode"] --> B{"CommandType"}
  B -->|"/autonomy"| C["SetAutonomyLevel<br/>Autonomous / Supervised / Collaborative"]
  B -->|"/mode"| D["SetAnalysisLens<br/>Malware / Vuln"]
  C --> E["UpdateSessionState<br/>sess.Autonomy"]
  D --> F["BranchPlaybooksAndPrompts<br/>sess.Mode"]
```
*Sources: [README.md:41-43]()*

---

# Page: Configuration & Credentials

# Configuration & Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/auth/auth.go](internal/auth/auth.go)
- [internal/config/baseurl_test.go](internal/config/baseurl_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/local_test.go](internal/config/local_test.go)

</details>



## Purpose and Scope

BINNY manages its runtime environment, upstream LLM connections, and backend API credentials by partitioning configuration across two distinct on-disk surfaces under the user's home directory. This design separates BINNY's local-first Large Language Model (LLM) Bring-Your-Own-Key (BYOK) provider registry from the shared OpenBin backend credentials managed by the primary `openbin` CLI.

This document details the configuration file schemas, environment overrides, endpoint resolution rules, the local model context window handling, and the Keycloak token refresh lifecycle.

Sources: `[internal/config/config.go:1-10]()`, `[internal/auth/auth.go:1-6]()`

---

## 1. Endpoints & Directory Layout

BINNY resolves its network endpoints through `LoadEndpoints`, which prioritizes standard environment variables before falling back to production OpenAPK infrastructure endpoints (`[internal/config/config.go:44-51]()`). 

The configuration layout utilizes the XDG Base Directory specification, defaulting to `~/.config/` (`[internal/config/config.go:116-125]`). The system partitions paths into specific responsibilities:
- Backend authentication token storage: `~/.config/openbin/credentials.json` (`[internal/config/config.go:59-68]()`)
- LLM provider configurations: `~/.config/binny/config.json` (`[internal/config/config.go:70-77]()`)
- Project-specific session state: `~/.config/binny/sessions/<sanitized-id>.json` (`[internal/config/config.go:79-87]()`)
- REPL input history: `~/.config/binny/history` (`[internal/config/config.go:106-114]()`)

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    UserEnv["Environment Variables"] --> LoadFn["LoadEndpoints()"]
    ProdDefaults["Production Defaults"] --> LoadFn
    LoadFn --> EpStruct["Endpoints Struct"]
    
    XDG["XDG_CONFIG_HOME / Home Dir"] --> BinnyCfg["BinnyConfigPath() -> ~/.config/binny/config.json"]
    XDG --> Creds["CredentialsPath() -> ~/.config/openbin/credentials.json"]
    XDG --> Sess["SessionPath() -> ~/.config/binny/sessions/*.json"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Endpoint Resolution and Configuration Paths mapping to configuration functions.*

Sources: `[internal/config/config.go:21-87]`, `[internal/config/config.go:106-125]()`

---

## 2. LLM Provider Schema & BYOK Mechanics

The `~/.config/binny/config.json` file houses BINNY's BYOK provider registry. Each entry is modeled by the `Provider` struct, which defines wire adapters, base endpoints, model catalogs, and API key environment fallbacks (`[internal/config/config.go:145-163]()`).

### Provider Struct Definition

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Stable handle used in REPL commands like `/model <id>` (`[internal/config/config.go:147]()`) |
| `kind` | `ProviderKind` | Driver selector: `openai`, `anthropic`, or `bedrock` (`[internal/config/config.go:148]()`, `[internal/config/config.go:137-143]()`) |
| `baseURL` | `string` | Custom override endpoint for compatible APIs or local servers (`[internal/config/config.go:149]()`) |
| `apiKeyEnv` | `string` | Environment variable name to query if `apiKey` is unpopulated (`[internal/config/config.go:150]()`) |
| `apiKey` | `string` | Stored plaintext API key populated during first-run setup or via `/key` (`[internal/config/config.go:151]()`) |
| `region` | `string` | AWS region designation for `bedrock` provider (`[internal/config/config.go:152]()`) |
| `models` | `[]string` | Selectable model IDs supported by this provider (`[internal/config/config.go:153]()`) |
| `local` | `bool` | Flag identifying local servers (Ollama, LM Studio) requiring no auth (`[internal/config/config.go:158]()`) |
| `contextTokens` | `int` | Model context window limit for safe history compaction (`[internal/config/config.go:162]()`) |

### Key Resolution Rules

The method `Provider.Key()` resolves credentials with explicit priority:
1. If `APIKey` is explicitly populated in `config.json`, it is returned.
2. If `APIKey` is empty but `APIKeyEnv` is specified, `os.Getenv(APIKeyEnv)` is evaluated (`[internal/config/config.go:167-175]()`).
3. Otherwise, it returns an empty string.

Local servers and AWS Bedrock bypass explicit key requirements via `Provider.HasKey()`, where Bedrock relies on the ambient AWS credential chain and local servers require no authorization header (`[internal/config/config.go:177-185]()`).

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]

    ReqKey["Provider.Key() Evaluation"] --> CheckExplicit["Has explicit APIKey?"]
    CheckExplicit -- Yes --> ReturnExplicit["Return APIKey string"]
    CheckExplicit -- No --> CheckEnv["Has APIKeyEnv set?"]
    CheckEnv -- Yes --> ReadEnv["os.Getenv(APIKeyEnv)"]
    CheckEnv -- No --> ReturnEmpty["Return empty string"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: API Key resolution flow in `Provider.Key()`.*

Sources: `[internal/config/config.go:137-189]`, `[internal/config/local_test.go:1-74]`

---

## 3. Keycloak Auth Token Source & Session Integration

Backend operations such as project retrieval and report synchronization are authenticated via OAuth2 tokens managed by Keycloak. BINNY does not implement an interactive login loop; instead, it consumes the shared credentials file written by the `openbin login` command (`[internal/auth/auth.go:1-6]()`).

### Credential File Structure

The file `~/.config/openbin/credentials.json` is mapped to the internal `credentials` struct (`[internal/auth/auth.go:24-32]()`):
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "expires_at": "2026-01-01T00:00:00Z",
  "auth_base": "https://auth.openapk.ai",
  "realm": "openapk",
  "client_id": "openbin-cli"
}
```

### Token Lifecycle & Refresh Flow

The `TokenSource` struct wraps the credential state with concurrency safety (`[internal/auth/auth.go:37-41]()`). When agent tool calls request a bearer token via `TokenSource.Token()`, the system evaluates token expiration margins:
1. If the token expires in less than 30 seconds, `TokenSource.refresh()` is invoked proactively (`[internal/auth/auth.go:58-66]()`).
2. The refresh operation issues an HTTP `POST` form request to `Endpoints.TokenEndpoint()` using the `refresh_token` grant type and the first-party `cliClientID` (`[internal/auth/auth.go:69-78]()`).
3. If successful, the new `access_token` and optional rotated `refresh_token` are persisted back to `credentials.json` (`[internal/auth/auth.go:96-101]()`).

```mermaid
sequenceDiagram
    autonumber
    participant Agent as "Agent Tool Surface"
    participant TS as "TokenSource.Token()"
    participant Creds as "~/.config/openbin/credentials.json"
    participant KC as "Keycloak TokenEndpoint()"

    Agent->>TS: Request Bearer Token
    TS->>TS: Check ExpiresAt (< 30s remaining?)
    alt Token Valid
        TS-->>Agent: Return access_token
    else Token Expired / Near Expiry
        TS->>KC: POST refresh_token grant
        KC-->>TS: Return new access_token & refresh_token
        TS->>Creds: Save updated credentials atomically
        TS-->>Agent: Return fresh access_token
    end
```
*Figure 3: Token acquisition and automatic refresh sequence.*

Sources: `[internal/auth/auth.go:1-136]`, `[internal/config/config.go:34-57]()`

---

## 4. Local Models, Context Tokens & Presets

Local model backends (such as Ollama, LM Studio, or vLLM) are integrated as preset providers (`[internal/config/local_test.go:10-12]()`). Because local instances do not require API keys, they are instantiated with `Local: true` and are ready immediately without triggering first-run setup blockers (`[internal/config/config.go:154-158]`, `[internal/config/local_test.go:22-27]()`).

The `ContextTokens` configuration property specifies the maximum token ceiling of a local model's context window (`[internal/config/config.go:159-163]()`). When configured, the agent engine uses this limit to compact historical conversation turns proactively, guaranteeing that system prompts and tool schemas are never pushed out of constrained local context windows.

Sources: `[internal/config/config.go:154-163]`, `[internal/config/local_test.go:1-74]`

---

# Page: Licensing & Contributing

# Licensing & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [LICENSE](LICENSE)

</details>



## Purpose & Scope
This page details the licensing framework and contribution workflows governing the BINNY repository. BINNY is distributed under the GNU Affero General Public License version 3.0 (AGPL-3.0), ensuring strict open-source copyleft compliance for both standalone execution and network service deployments. Contributions to the codebase are managed via an Individual Contributor License Agreement (CLA), which grants copyright and patent licenses while preserving the Maintainer's ability to dual-license contributions for commercial integration.

Sources: `LICENSE:1-143`, `CLA.md:1-144`

---

## 1. AGPL-3.0 Licensing & Network Copyleft Model

BINNY is licensed under the terms of the GNU Affero General Public License version 3.0 (`[LICENSE:1-3]()`). The AGPL-3.0 is a copyleft license designed specifically for network server software and interactive agent harnesses (`[LICENSE:8-13]`). 

Key obligations under this license include:
* **Source Code Availability**: If the software is modified and run as a network service or interactive agent backend where users interact with it over a network, the complete corresponding source code of the modified version must be made available to those users (`[LICENSE:41-48]`).
* **Interactive User Notices**: Interactive user interfaces (such as BINNY's Terminal UI) must display appropriate legal notices, warranty disclaimers, and instructions on how to view a copy of the license (`[LICENSE:91-99]`).
* **Propagation and Conveying**: Modifying, copying, or distributing covered works is permitted under the exact terms specified in the license text (`[LICENSE:78-90]`).

```mermaid
graph TD
    User["UserInteraction"] -->|NetworkRequest| BinnyServer["BinnyAgentEngine"]
    BinnyServer -->|ModifiedSourceCodeRequired| PublicRepo["OpenSourceDistribution"]
    style User fill:none,stroke:#000,stroke-width:2px
    style BinnyServer fill:none,stroke:#000,stroke-width:2px
    style PublicRepo fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: AGPL-3.0 Network Propagation Data Flow.*

Sources: `[LICENSE:1-143]()`

---

## 2. Dual-Licensing & Relicensing Workflow

To accommodate enterprise partners and organizations whose internal compliance policies prohibit the use of strong copyleft software (such as AGPL-3.0), BINNY employs a dual-licensing model administered via the Contributor License Agreement (`[CLA.md:72-90]`).

* **Maintainer Relicensing Rights**: Under Section 4 of the CLA, every contributor grants the Maintainer (Husam Abdalla and project contributors) the non-exclusive right to relicense their individual contributions under alternative terms, including proprietary commercial licenses (`[CLA.md:72-84]`).
* **Contributor Retention**: Contributors retain all independent rights to use, license, and distribute their own contributions under any other open-source or proprietary licenses of their choosing (`[CLA.md:85-89]`).

```mermaid
graph TD
    ContributorPR["GitHubPullRequest"] -->|SignCLA| CLAValidation["CLAValidator"]
    CLAValidation -->|ApproveContribution| MainBranch["BinnyMainRepository"]
    MainBranch -->|AGPLDistribution| OpenSourceCommunity["CommunityUsers"]
    MainBranch -->|CommercialRelicensing| EnterpriseClients["EnterpriseCustomers"]
    style ContributorPR fill:none,stroke:#000,stroke-width:2px
    style CLAValidation fill:none,stroke:#000,stroke-width:2px
    style MainBranch fill:none,stroke:#000,stroke-width:2px
    style OpenSourceCommunity fill:none,stroke:#000,stroke-width:2px
    style EnterpriseClients fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Dual-Licensing Pipeline and Contribution Distribution.*

Sources: `[CLA.md:72-90]()`

---

## 3. Contributor License Agreement (CLA) Workflow

All code contributions, documentation updates, and issue submissions submitted to the BINNY project are governed by the Individual Contributor License Agreement (Version 1.0) (`[CLA.md:1-144]`).

### Key Legal Grants
1. **Copyright License**: Contributors grant a perpetual, worldwide, non-exclusive, royalty-free, irrevocable copyright license to reproduce, prepare derivative works of, publicly display, sublicense, and distribute contributions (`[CLA.md:44-52]`).
2. **Patent License**: Contributors grant a perpetual, worldwide, non-exclusive, royalty-free patent license covering patent claims necessarily infringed by the submitted contribution alone or combined with the BINNY project (`[CLA.md:53-70]`).
3. **Representations**: Contributors warrant that they are legally authorized to grant these rights, that contributions are original creations, and that any third-party restrictions are explicitly disclosed (`[CLA.md:91-110]`).

### Acceptance Workflow
Acceptance of the CLA is enforced via automated GitHub integration or manual verification:
* **Automated Bot Verification**: Contributors interact with the CLA Assistant bot upon opening a pull request (`[CLA.md:140-142]`).
* **Manual Confirmation**: Alternatively, contributors can confirm agreement by explicitly replying with the required verification text in the pull request comments (`[CLA.md:141-143]`).

Sources: `[CLA.md:1-143]()`

---

# Page: Agent Engine

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/build.go](internal/agent/build.go)
- [internal/agent/engine.go](internal/agent/engine.go)
- [internal/agent/engine_test.go](internal/agent/engine_test.go)

</details>



## Purpose and Scope

The Agent Engine drives BINNY's core automated reverse engineering loop over a single conversation session [internal/agent/engine.go:15-18](). It coordinates phase state transitions, tool dispatches, LLM completions, token and round budgets, and context compaction. The engine is stepped one provider round-trip at a time via `Step()`, allowing terminal user interfaces (TUIs) to run the loop asynchronously, surface incremental progress, and pause cleanly on user queries or spend caps [internal/agent/engine.go:15-18](). 

This page provides a high-level overview of the analysis loop, engine lifecycle, and resource governance. For specific implementation details, refer to the child pages:
- Prompt Construction: [Prompt Construction](#2.1)
- Investigation State, Persistence & Context Compaction: [Investigation State, Persistence & Context Compaction](#2.2)
- Agent Tool Surface: [Agent Tool Surface](#2.3)
- Reporting: [Reporting: Malware (MAR) and Vulnerability (VRR) Outputs](#2.4)
- Playbooks & Vulnerability Classes: [Playbooks & Vulnerability Classes](#2.5)

Sources: [internal/agent/engine.go:15-18](), [internal/agent/build.go:12-16]()

---

## State Machine & Analysis Loop

The engine manages an internal phase machine divided into distinct analytical stages: triage, investigation, synthesis, review, and completion [internal/agent/engine.go:88-94](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Triage["TriageSample"] --> Investigate["InvestigateFindings"]
        Investigate --> Synthesize["SynthesizeReport"]
        Synthesize --> Review["InteractiveReview"]
        Review --> Done["EngineComplete"]
    end
    subgraph "CodeEntitySpace"
        ST["agent.stageTriage"] --> SI["agent.stageInvestigate"]
        SI --> SS["agent.stageSynthesize"]
        SS --> SR["agent.stageReview"]
        SR --> SD["agent.stageDone"]
    end
```

1. **`stageTriage`**: Initial classification and intent detection, setting the sample's high-level taxonomy [internal/agent/engine_test.go:41-44]().
2. **`stageInvestigate`**: Deep exploration using read, search, and sandbox tools to uncover findings and satisfy analysis objectives [internal/agent/engine_test.go:45-50]().
3. **`stageSynthesize`**: Assembly and writing of structured report sections [internal/agent/engine_test.go:52-56]().
4. **`stageReview`**: Post-draft conversational Q&A retaining full conversation memory without advancing phases [internal/agent/engine.go:92-92]().
5. **`stageDone`**: Termination of the execution loop.

Sources: [internal/agent/engine.go:88-94](), [internal/agent/engine_test.go:41-58]()

---

## Engine Structure & Step Execution

The `Engine` struct encapsulates session state, investigations, tool registries, LLM providers, and execution budgets [internal/agent/engine.go:19-56](). The `Build` function instantiates the engine by wiring together the API client, project metadata, toolboxes, and output handlers [internal/agent/build.go:16-57]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SessionInit["InitializeSession"] --> ToolConfig["ConfigureToolbox"]
        ToolConfig --> ExecutionLoop["ExecuteProviderStep"]
    end
    subgraph "CodeEntitySpace"
        BS["agent.Build"] --> RG["tools.NewRegistry"]
        BS --> TB["tools.NewToolbox"]
        RG --> NE["agent.NewEngine"]
        NE --> ST["agent.Engine.Step"]
        ST --> PR["llm.Provider"]
    end
```

The execution state is returned via `StepResult`, which indicates whether the engine is awaiting user input, completed a turn, hit a checkpoint, reached a spend cap, or encountered an error [internal/agent/engine.go:124-133]().

| Field / Method | Code Symbol | Description |
| :--- | :--- | :--- |
| Engine Struct | `agent.Engine` | Main driver for the conversation and phase machine [internal/agent/engine.go:19-56]() |
| Initialization | `agent.Build` | Constructs provider, tool registry, and investigation context [internal/agent/build.go:16-57]() |
| Step Execution | `agent.Engine.Step` | Executes a single provider round-trip and processes tool calls [internal/agent/engine.go:16-18]() |
| Step Outcome | `agent.StepResult` | Captures transcript lines, pending questions, and pause states [internal/agent/engine.go:124-133]() |

Sources: [internal/agent/engine.go:19-56](), [internal/agent/build.go:16-57](), [internal/agent/engine.go:124-133]()

---

## Budgets, Limits & Context Compaction

To prevent runaway costs and context window exhaustion, `Engine` enforces strict constraints on round counts, token usage, and history size [internal/agent/engine.go:37-67]().

- **Token & Round Limits**: `maxTokens` tracks cumulative token usage against project settings (defaulting to ~120k tokens), while `maxRounds` bounds investigation turns [internal/agent/engine.go:38-43]().
- **Spend Caps**: When thresholds are breached, `capReason` flags the limit (`"rounds"`, `"tokens"`, or `"synth"`), pausing execution until an analyst grants an explicit extension via `ContinuePastCap` [internal/agent/engine.go:50-52]().
- **Context Compaction**: When conversation byte length exceeds `compactThreshold` (defaulting to 200,000 bytes or scaled down for smaller context window local models), older tool results are elided while retaining the `compactKeepRecent` trailing messages verbatim [internal/agent/engine.go:53-67]().

Sources: [internal/agent/engine.go:37-67]()

---

## Child Pages

For comprehensive details on specific subsystems, consult the following child pages:
- [Prompt Construction](#2.1)
- [Investigation State, Persistence & Context Compaction](#2.2)
- [Agent Tool Surface](#2.3)
- [Reporting: Malware (MAR) and Vulnerability (VRR) Outputs](#2.4)
- [Playbooks & Vulnerability Classes](#2.5)

---

# Page: Prompt Construction

# Prompt Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/continue_test.go](internal/agent/continue_test.go)
- [internal/agent/prompt.go](internal/agent/prompt.go)
- [internal/agent/qa_test.go](internal/agent/qa_test.go)

</details>



## Purpose and Scope

This page details the implementation of prompt construction within BINNY's agent engine (`internal/agent/prompt.go`). The prompt construction subsystem is responsible for assembling the stable system prompt, injecting mode-specific lenses (Malware Analysis vs. Vulnerability Research), handling project-kind branching (Binary files vs. Android APKs/scripts), applying autonomy guidance, and formatting kickoff messages for session resumption (`StartFromReport`) and interactive Q&A (`StartQA`).

---

## System Prompt Architecture & Branching

The system prompt is designed to remain stable across the entire session to maximize prompt caching efficiency. Mode-specific nuances and dynamic parameters are injected via discrete message turns or specialized prompt blocks rather than mutating the core system prompt text.

The primary entry point is `systemPrompt()` defined in `[internal/agent/prompt.go:15-15]()`, which accepts `app.Mode`, `app.Autonomy`, a boolean `extraction` flag, and `api.ProjectKind`.

```mermaid
graph TD
    A["systemPrompt(mode, autonomy, extraction, kind)"] --> B{"mode == ModeVuln?"}
    B -->|Yes| C["Load Vuln Role & vulnContext"]
    B -->|No| D["Load Malware Role & malwareContext"]
    C --> E{"kind == KindAPK?"}
    D --> E
    E -->|Yes| F["Append androidGuidance & androidExtraction"]
    E -->|No| G{"kind == KindBIN?"}
    G -->|Yes| H["Append multi-sample project rules"]
    G -->|No| I["Append static tier extraction rules"]
    F --> J["Return complete systemPrompt string"]
    H --> J
    I --> J

    subC["Code Entities"]
    subC --> Z1["internal/agent/prompt.go:15"]
    subC --> Z2["internal/app.Mode"]
    subC --> Z3["internal/api.ProjectKind"]
```

### Mode and Project Kind Branching

1. **Malware Mode (`app.ModeMalware`)**: Focuses on producing a Malware Analysis Report (MAR), identifying Indicators of Compromise (IOCs), C2 infrastructure, and active configuration extraction.
2. **Vulnerability Research Mode (`app.ModeVuln`)**: Focuses on a Vulnerability Research Report (VRR), tracing Source-to-Sink paths for reachable bugs, mitigating risks, and excluding malware classification.
3. **Android APKs (`api.KindKindAPK`)**: Injects specialized Android guidance (`androidGuidance`) and extraction parameters for manifest parsing, exported components, and source search.
4. **Multi-Sample Binaries (`api.KindBIN`)**: Injects instructions for multi-sample projects (droppers, payloads, loaders, DLLs) via `list_samples` and `switch_sample`.

Sources: `[internal/agent/prompt.go:15-81]()`

---

## Autonomy Guidance & Governance

The agent engine injects autonomy constraints into the prompt via `autonomyGuidance()` (`[internal/agent/prompt.go:28]()`). Depending on whether BINNY is running in fully autonomous or supervised mode, these instructions dictate how the agent must handle risky operations, tool loops, and human-in-the-loop requests (`ask_user`).

- **Evidence-Grounding**: Every recorded finding (`record_finding`) and IOC (`add_ioc`) must cite an observed evidence reference (function name, string, address, or file:line). Uncited claims are rejected.
- **Economic tool usage**: Minimizes redundant tool calls and relies on analysis cache before hitting sandbox environments.

Sources: `[internal/agent/prompt.go:28-40](), [internal/agent/prompt.go:67-75]()`

---

## Kickoffs, Session Continuations & Q&A Flows

When a session is initialized from an existing report or loaded into a Q&A review cycle, the engine seeds the conversation history without invoking the LLM provider immediately, conserving token budgets.

```mermaid
graph TD
    A["Engine Initialization"] --> B{"Initialization Type"}
    B -->|StartFromReport| C["internal/agent/continue_test.go:TestStartFromReport"]
    B -->|StartQA| D["internal/agent/qa_test.go:TestStartQAWithReport"]
    
    C --> E["Load report sections into inv.Sections"]
    C --> F["Set eng.stage = stageReview"]
    C --> G["Seed llm.RoleUser message with EXISTING REPORT body"]
    
    D --> H["Load claims into investigation"]
    D --> I["Set eng.stage = stageReview"]
    D --> J["Seed llm.RoleUser message with skeptical Q&A kickoff"]
    
    E --> K["Ready for analyst input / Ask() merge"]
    G --> K
    H --> K
    J --> K

    subC["Code Entities"]
    subC --> S1["internal/agent/continue_test.go:18"]
    subC --> S2["internal/agent/qa_test.go:31"]
    subC --> S3["internal/agent/continue_test.go:73"]
```

### Message Merging Rules

To comply with LLM provider API constraints against consecutive user messages, the agent engine merges the analyst's first question directly into the seeded kickoff user turn when `Ask()` is invoked on a newly seeded session (`[internal/agent/continue_test.go:71-77]()`, `[internal/agent/qa_test.go:101-107]()`).

Sources: `[internal/agent/continue_test.go:18-86](), [internal/agent/qa_test.go:31-107]()`

---

## Active Extraction and Firmware Guidance

For binary samples containing packed blobs, custom encryption, or firmware images, the system prompt instructs the agent on concrete static-tier recovery workflows:

- **Active Extraction**: When custom crypto, XOR loops, or RC4 routines are identified, the agent must use `write_file` to construct an extraction script, execute it via `run` against `/sample`, validate output entropy, and use `read_artifact`.
- **Firmware Analysis**: For raw or headerless images where Ghidra auto-detection fails, the agent uses `run binwalk /sample`, identifies architectures via byte-level heuristics, and invokes `decompile_sample` with explicit processor IDs (`ARM:LE:32:v7`, `MIPS:BE:32:default`, `AARCH64:LE:64:v8A`).

Sources: `[internal/agent/prompt.go:58-65]()`

---

# Page: Investigation State, Persistence & Context Compaction

# Investigation State, Persistence & Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/cap_test.go](internal/agent/cap_test.go)
- [internal/agent/compact_test.go](internal/agent/compact_test.go)
- [internal/agent/investigation.go](internal/agent/investigation.go)
- [internal/agent/persist.go](internal/agent/persist.go)
- [internal/agent/persist_test.go](internal/agent/persist_test.go)
- [internal/resume/resume.go](internal/resume/resume.go)
- [internal/resume/resume_test.go](internal/resume/resume_test.go)

</details>



## Purpose and Scope
This page details the implementation of session state management, evidence-grounded investigation stores, crash recovery serialization, conversation history compaction, and budget spend-cap enforcement within BINNY. It outlines how the agent tracks findings, persists runtime states across application restarts, trims verbose tool outputs to manage LLM context windows, and handles round/token limits.

Sources: `[internal/agent/investigation.go:1-341]()`, `[internal/agent/persist.go:1-149]()`, `[internal/resume/resume.go:1-115]`, `[internal/agent/cap_test.go:1-96]()`

---

## 1. Investigation State & Evidence Grounding (`agent.Investigation`)

The core investigative work performed by BINNY is accumulated within the `agent.Investigation` struct [internal/agent/investigation.go:20-31]. This structure acts as the single source of truth for findings, indicators of compromise (IOCs), malware classifications, report sections, objective tracking, extraction artifacts, and symbol rename proposals. 

To prevent model hallucination regarding command-and-control (C2) servers or software vulnerabilities, **evidence grounding** is strictly enforced at write time. Methods such as `AddFinding` [internal/agent/investigation.go:99-107] and `AddIOC` [internal/agent/investigation.go:110-118] require at least one reference (`EvidenceRefs`) linking the observation to a specific function name, string constant, memory address, or file path. Uncited entries are rejected with an explicit error returned to the model.

```mermaid
graph TD
    sub5["NaturalLanguageSpace:ModelToolOutput"] -->|Calls| f1["agent.Investigation.AddFinding"]
    sub5 -->|Calls| f2["agent.Investigation.AddIOC"]
    f1 -->|Validates EvidenceRefs| val1{"Has EvidenceRef?"}
    val1 -->|No| err1["Return Error to LLM"]
    val1 -->|Yes| store1["Append to agent.Investigation.Findings"]
    f2 -->|Validates EvidenceRef| val2{"Has EvidenceRef?"}
    val2 -->|No| err2["Return Error to LLM"]
    val2 -->|Yes| store2["Append to agent.Investigation.IOCs"]
    store1 --> snap["agent.Investigation.Snapshot"]
    store2 --> snap
```
*Figure 1: Evidence-grounding flow mapping model outputs to `agent.Investigation` storage operations.*

Sources: `[internal/agent/investigation.go:20-118]()`, `[internal/agent/investigation.go:188-201]()`

---

## 2. Persistence & Session Resumption (`agent.EngineState`, `resume.State`)

To support crash recovery, interrupted investigations, and manual session suspension, BINNY serializes the agent engine and investigation structures to local storage via the `resume` package [internal/resume/resume.go:1-115] and `agent.EngineState` [internal/agent/persist.go:17-33].

### Serialization Architecture
* `agent.EngineState`: Captures conversation messages (`[]llm.Message`), execution stage (`Stage`), step counters (`Rounds`, `SpentTokens`), completed briefing flags (`Briefed`), pending user prompts (`Pending`), and the `Investigation` pointer [internal/agent/persist.go:17-33]. Playbooks are excluded from serialization because they are re-derived from project mode and malware classifications upon restoration [internal/agent/persist.go:133-139].
* `resume.State`: Wraps `agent.EngineState` along with session metadata such as project ID, mode, autonomy setting, active provider, model, intel string, and a capped visual transcript (`maxTranscript = 400`) [internal/resume/resume.go:29-47].

### Atomic Writes & Resumption Flow
Saves are performed atomically by writing payload JSON to a temporary file (`.tmp`) within the configuration directory (`~/.config/binny/`) and executing an atomic `os.Rename` [internal/resume/resume.go:50-72]. When resuming, `agent.RestoreEngine` reinitializes the tool registry, re-binds read and output tools, rebuilds the active toolbox, and rehydrates execution fields [internal/agent/persist.go:84-149].

```mermaid
graph TD
    sub6["CodeEntitySpace:PersistenceWorkflow"] --> save["resume.Save"]
    save --> marshal["json.Marshal(resume.State)"]
    marshal --> write["os.WriteFile(path + .tmp)"]
    write --> rename["os.Rename(path + .tmp, path)"]
    load["resume.Load"] --> unmarshal["json.Unmarshal(data)"]
    unmarshal --> restore["agent.RestoreEngine"]
    restore --> regTools["tools.NewRegistry & Toolbox"]
    restore --> newEng["agent.NewEngine(sess, inv, reg, provider)"]
    newEng --> derPlay["Playbook Re-derivation"]
```
*Figure 2: Data flow for atomic session persistence (`resume.Save`) and rehydration (`agent.RestoreEngine`).*

Sources: `[internal/agent/persist.go:17-149]()`, `[internal/resume/resume.go:29-72]()`

---

## 3. Context History Compaction (`agent.Engine.compact`)

As investigation steps accumulate, the conversation history sent to the LLM grows large, consuming token budgets and degrading model reasoning performance. BINNY implements automatic context history compaction (`agent.Engine.compact()`, tested in `[internal/agent/compact_test.go:10-47]()`).

### Compaction Mechanics
* **Preservation of Kickoffs**: The initial user message/kickoff (index 0) is always preserved.
* **Eliding Old Tool Results**: Tool result message blocks older than the compaction threshold are stripped of their heavy output strings and replaced with an elided notice (e.g., `[tool output elided]`), while preserving the JSON structural pairing of `tool_use` and `tool_result` IDs.
* **Recent Results Intact**: Recent tool results at the tail of the message array are left completely untouched.
* **Idempotence**: Compaction emits a one-time stream notice upon the first elision and acts as a safe no-op on subsequent passes.

Sources: `[internal/agent/compact_test.go:10-54]()`

---

## 4. Spend Caps, Token Limits & Run Control

BINNY enforces strict operational guardrails via round caps (`maxRounds`) and token spend caps (`maxTokens`) managed inside `agent.Engine` [internal/agent/cap_test.go:1-97].

### Cap Behavior & Pausing
Unlike traditional agents that immediately transition to synthesis upon hitting limits, BINNY treats spend caps as financial and operational safety gates:
1. **Pause in Place**: When `Rounds >= maxRounds` or `SpentTokens >= maxTokens`, stepping pauses within the current stage (`stageInvestigate`) rather than jumping forward to `stageSynthesize` [internal/agent/cap_test.go:28-43, 55-67].
2. **CapReason Flag**: The engine sets `CapReason` to `"rounds"` or `"tokens"` and returns a result indicating cap attainment [internal/agent/cap_test.go:35-43, 62-64].
3. **Continuation & Extension**: Calling `ContinuePastCap()` clears the `CapReason` and extends the budget allowance (e.g., `maxRounds += capRoundExtension` or `maxTokens += capTokenExtension`), allowing investigation to resume seamlessly [internal/agent/cap_test.go:46-52, 68-74].
4. **Graceful Finalization**: Invoking `Stop()` from the investigation stage transitions the engine through synthesis into review (`stageReview`) with the current draft report intact [internal/agent/cap_test.go:79-96].

Sources: `[internal/agent/cap_test.go:1-96]()`

---

# Page: Agent Tool Surface

# Agent Tool Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/decompile_tool.go](internal/agent/decompile_tool.go)
- [internal/agent/extraction.go](internal/agent/extraction.go)
- [internal/agent/sample_tools.go](internal/agent/sample_tools.go)
- [internal/agent/sample_tools_test.go](internal/agent/sample_tools_test.go)
- [internal/agent/sandbox_tools.go](internal/agent/sandbox_tools.go)
- [internal/agent/tools_output.go](internal/agent/tools_output.go)

</details>



## Purpose and Scope

The Agent Tool Surface defines the runtime deterministic capabilities exposed to the Large Language Model during an investigation loop. BINNY structures tool registration dynamically based on analysis mode (malware vs. vulnerability hunt) and project attributes (local files, remote backend projects, multi-sample binaries, or raw firmware). This page details how tools are registered via `tools.Registry`, how binary decompilation and sample switching are executed locally, how extraction sandboxes enforce secure execution, and how structured findings and reports are committed back to the `Investigation` state.

Sources: `[internal/agent/tools_output.go:1-38]`, `[internal/agent/extraction.go:1-20]`, `[internal/agent/decompile_tool.go:1-30]`, `[internal/agent/sample_tools.go:1-20]`, `[internal/agent/sandbox_tools.go:1-24]()`

---

## Tool Registration Architecture

When an agent session initializes its execution loop, output tools and specialized capabilities are bound to the tool registry based on the active mode (`app.ModeVuln` or malware mode). The output tool surface enforces evidence-grounding: claims, indicators of compromise (IOCs), and classification updates are rejected if they lack explicit evidence references pointing to functions, strings, addresses, or file-line pairs.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5_node1["ModelTurn"] --> sub5_node2["ToolInvocation"]

    sub6["CodeEntitySpace"]
    sub6_node1["internal/agent/tools_output.go:registerOutputTools"] --> sub6_node2["internal/tools/Registry.Add"]
    sub6_node2 --> sub6_node3["record_finding"]
    sub6_node2 --> sub6_node4["add_ioc"]
    sub6_node2 --> sub6_node5["set_classification"]
    sub6_node2 --> sub6_node6["write_report_section"]
    sub6_node2 --> sub6_node7["mark_objective"]
    sub6_node2 --> sub6_node8["highlight_function"]
    sub6_node2 --> sub6_node9["suggest_renames"]
    sub6_node2 --> sub6_node10["ask_user"]

    sub5_node2 -.-> sub6_node3
    sub5_node2 -.-> sub6_node4
    sub5_node2 -.-> sub6_node5
```
*Diagram: Bridging Natural Language tool intents to `internal/agent/tools_output.go` handlers.*

Sources: `[internal/agent/tools_output.go:18-38]()`

---

## Sample and Decompilation Tools

BINNY supports multi-sample projects (such as a dropper paired with staged payloads or multiple firmware revisions) as well as raw, headerless images that require manual architecture selection.

### Sample Switching (`sample_tools.go`)
For remote backend projects containing multiple binaries, `registerSampleTools` injects `list_samples` and `switch_sample` [internal/agent/sample_tools.go:20-63](). Invoking `switch_sample` hot-swaps the active analysis blob within the `tools.Toolbox`, allowing all subsequent read tools (`get_metadata`, `list_functions`, `get_function`, etc.) to operate against the newly selected sample without restarting the agent session [internal/agent/sample_tools.go:36-62]().

### Local Ghidra Headless Decompilation (`decompile_tool.go`)
When a project lacks analysis or contains raw firmware, the model invokes `decompile_sample` [internal/agent/decompile_tool.go:31-129](). 
1. The tool validates the SHA-256 hash of the local sample path [internal/agent/decompile_tool.go:76-79]().
2. It checks the local analysis store (`store.Load`) for cached analysis blobs matching the requested processor ID [internal/agent/decompile_tool.go:82-88]().
3. If absent, it invokes `ghidra.Analyze` inside a Docker worker container using the specified processor (e.g., `ARM:LE:32:v7`) and loader [internal/agent/decompile_tool.go:90-99]().
4. The resulting analysis blob is loaded into the toolbox (`tb.SetAnalysisRaw`) and persisted to disk [internal/agent/decompile_tool.go:101-115]().

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub1_node1["ModelRequestsDecompilation"] --> sub1_node2["decompile_sample"]

    sub2["CodeEntitySpace"]
    sub2_node1["internal/agent/decompile_tool.go"] --> sub2_node2["ghidra.Analyze"]
    sub2_node2 --> sub2_node3["internal/store"]
    sub2_node3 --> sub2_node4["tools.Toolbox.SetAnalysisRaw"]

    sub1_node2 --> sub2_node1
```
*Diagram: Decompilation workflow bridging natural language requests to `internal/agent/decompile_tool.go`.*

Sources: `[internal/agent/sample_tools.go:20-63]`, `[internal/agent/decompile_tool.go:31-129]()`

---

## Sandbox and Extraction Tools

Active configuration extraction and decryption scripts execute inside a hardened disposable container environment managed by `sandboxHolder` [internal/agent/sandbox_tools.go:18-109]().

### Sandbox Security and Execution Tier
The sandbox operates under the `STATIC` execution tier:
- The sample is mounted read-only at `/sample`.
- Network access is disabled.
- Non-root execution with dropped capabilities.
- A persistent workspace directory is mounted at `/work` to ensure scripts and artifacts survive across sessions [internal/agent/sandbox_tools.go:19-33, 52-58]().

### Sandbox Tools API
- `write_file`: Writes extraction scripts or helpers relative to `/work` and records an `Artifact` in the investigation state [internal/agent/sandbox_tools.go:27-49]().
- `run`: Executes shell commands inside the sandbox (e.g., `python3 extract.py`, `binwalk /sample`) with configurable timeouts up to 900 seconds [internal/agent/sandbox_tools.go:51-77]().
- `read_artifact`: Reads produced output files from `/work`, generates previews, and attaches them to the report draft [internal/agent/sandbox_tools.go:79-106]().

```mermaid
graph TD
    A["sandboxHolder.get"] --> B["sandbox.EnsureImage"]
    B --> C["sandbox.New"]
    C --> D["sandbox.Sandbox.Run"]
    D --> E["sandbox.RunResult"]
```
*Diagram: Sandbox instantiation and command execution flow.*

Sources: `[internal/agent/extraction.go:1-20]`, `[internal/agent/sandbox_tools.go:18-169]()`

---

## Output and Finding Registration Tools

The final component of the agent tool surface handles recording findings, indicators of compromise, malware classifications, and report sections. Defined in `internal/agent/tools_output.go`, these tools write directly to the shared `Investigation` struct [internal/agent/tools_output.go:18-38]().

| Tool Name | Handler Function | Purpose |
| :--- | `recordFindingTool` | Records evidence-grounded findings requiring at least one `evidence_ref` [internal/agent/tools_output.go:40-77]() |
| `add_ioc` | `addIOCTool` | Records indicators of compromise (IP, domain, hash, etc.) with mandatory evidence grounding [internal/agent/tools_output.go:79-103]() |
| `set_classification` | `setClassificationTool` | Applies STIX 2.1 malware-type vocabularies with confidence levels [internal/agent/tools_output.go:105-135]() |
| `write_report_section` | `writeReportSectionTool` | Writes or updates Markdown report sections grounded in verified findings [internal/agent/tools_output.go:137-158]() |
| `ask_user` | `askUserTool` | Intercepted by the control loop to suspend execution and query the analyst [internal/agent/tools_output.go:14-16, 37]() |

Sources: `[internal/agent/tools_output.go:14-162]()`

---

# Page: Reporting: Malware (MAR) and Vulnerability (VRR) Outputs

# Reporting: Malware (MAR) and Vulnerability (VRR) Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/stix.go](internal/agent/stix.go)
- [internal/agent/vuln_finding.go](internal/agent/vuln_finding.go)
- [internal/agent/vuln_finding_test.go](internal/agent/vuln_finding_test.go)
- [internal/agent/vuln_report.go](internal/agent/vuln_report.go)
- [internal/agent/vuln_report_test.go](internal/agent/vuln_report_test.go)
- [internal/agent/vuln_test.go](internal/agent/vuln_test.go)

</details>



## Purpose and Scope

This page covers the reporting infrastructure within the BINNY agent engine, focusing on Malware Analysis Reports (MAR) using STIX 2.1 taxonomies and Vulnerability Research Reports (VRR) utilizing rigorous reachability analysis. It details how findings are recorded, validated, ranked, and assembled into deterministic report scaffolds to feed the synthesis phase.

Sources: [internal/agent/stix.go:1-27](), [internal/agent/vuln_finding.go:1-123](), [internal/agent/vuln_report.go:1-90]()

---

## STIX 2.1 Malware Classification (MAR)

For malware analysis workflows, BINNY relies on the STIX 2.1 `malware-type-ov` open vocabulary (OASIS §10.15) for classification [internal/agent/stix.go:3-5](). Classification is multi-label, acknowledging that a sample may exhibit multiple behaviors (e.g., both `spyware` and `screen-capture`) [internal/agent/stix.go:3-6](). 

The preferred vocabulary is defined in `STIXMalwareTypes` and verified via `IsSTIXType`:

```go
var STIXMalwareTypes = []string{
	"adware", "backdoor", "bot", "bootkit", "ddos", "downloader", "dropper",
	"exploit-kit", "keylogger", "ransomware", "remote-access-trojan",
	"resource-exploitation", "rogue-security-software", "rootkit",
	"screen-capture", "spyware", "trojan", "unknown", "virus", "webshell",
	"wiper", "worm",
}
```[internal/agent/stix.go:11-17]()

During triage, the agent proposes one or more of these types, which subsequently drive playbook selection and investigation scope.

Sources: [internal/agent/stix.go:1-27]()

---

## Vulnerability Findings & Reachability (VRR)

In vulnerability research mode (`app.ModeVuln`), findings must adhere to strict schemas enforced by the `record_finding` tool handler and `validateVulnFinding` [internal/agent/vuln_finding.go:28-123](). 

### Reachability Taxonomy
Binny requires an honest assessment of how attacker-controlled data reaches a dangerous sink:
* `proven`: Attacker input is traced hop-by-hop from source to sink [internal/agent/vuln_finding.go:33]()
* `likely`: Most of the path is established, but a hop is inferred (e.g., via reflection or indirect calls) [internal/agent/vuln_finding.go:33]()
* `unproven`: A dangerous sink is identified, but no complete source-to-sink path is found yet [internal/agent/vuln_finding.go:34]()
* `ruled_out`: The component was inspected and determined *not* to be exploitable (recorded with explanation) [internal/agent/vuln_finding.go:34]()

### Severity Enforcement Rules
Severities (`info`, `low`, `medium`, `high`, `critical`) are tightly bound to evidence [internal/agent/vuln_finding.go:21-25]():
1. `high` or `critical` severity findings **require** `reachability=proven` and a non-empty `path` [internal/agent/vuln_finding.go:35]()
2. `ruled_out` findings are automatically forced to `info` severity [internal/agent/vuln_finding.go:121-123]()
3. CWE identifiers are normalized to standard formats (e.g., `CWE-787`) [internal/agent/vuln_finding.go:92-97]()

```mermaid
graph TD
    A["json.RawMessage"] --> B["recordVulnFindingTool"]
    B --> C["validateVulnFinding"]
    C --> D{"Check Rules"}
    D -->|"Bad CWE/Missing Fields"| E["Return Validation Error"]
    D -->|"Critical/High w/o Proven"| F["Refuse Finding"]
    D -->|"Ruled Out"| G["Force Severity to Info"]
    D -->|"Valid Evidence"| H["Investigation.AddFinding"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Validation and recording flow for vulnerability findings.*

Sources: [internal/agent/vuln_finding.go:1-123](), [internal/agent/vuln_finding_test.go:1-63]()

---

## Report Section Assembly & Validation

To prevent LLMs from hallucinating arbitrary report layouts or unstable identifiers, BINNY pre-renders deterministic report scaffolds via `vulnReportScaffold` [internal/agent/vuln_report.go:9-45]().

### Ranking and Advisory Assignment
Findings are ranked by `rankedVulnFindings` using the following criteria:
1. Excludes non-vulnerability schema items and `ruled_out` items (which are grouped separately as negative results) [internal/agent/vuln_report.go:21-26]()
2. Sorted primarily by severity rank (`critical` down to `info`) [internal/agent/vuln_report.go:31-33]()
3. Sorted secondarily by reachability rank (`proven` > `likely` > `unproven`) [internal/agent/vuln_report.go:35]()
4. Assigned stable, incremental advisory IDs such as `BINNY-VR-001` [internal/agent/vuln_report.go:40-41]()

```mermaid
graph TD
    A["InvestigationSnapshot.Findings"] --> B["rankedVulnFindings"]
    B --> C["Advisories List & Ruled-Out List"]
    C --> D["vulnReportScaffold"]
    D --> E["Markdown Findings Table"]
    D --> F["Per-Finding CVE-Style Blocks"]
    D --> G["Investigated and Ruled Out Section"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Pipeline from raw investigation snapshot findings to structured report scaffolds.*

### Output Structure
The generated scaffold instructs the synthesis LLM to fill out:
* A markdown table containing columns: `| ID | Title | CWE | Severity | CVSS | Component | Reachability |` [internal/agent/vuln_report.go:53]()
* CVE-style blocks per finding (`### BINNY-VR-001`) with mandatory fields including description, impact, trigger conditions, and remediation [internal/agent/vuln_report.go:62-81]()
* A dedicated negative-results section for ruled-out items to demonstrate coverage [internal/agent/vuln_report.go:83-88]()

Sources: [internal/agent/vuln_report.go:1-90](), [internal/agent/vuln_report_test.go:1-59]()

---

# Page: Playbooks & Vulnerability Classes

# Playbooks & Vulnerability Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/playbook/playbook.go](internal/playbook/playbook.go)
- [internal/playbook/playbook_test.go](internal/playbook/playbook_test.go)
- [internal/playbook/vulnclass.go](internal/playbook/vulnclass.go)
- [internal/playbook/vulnclass_test.go](internal/playbook/vulnclass_test.go)

</details>



This page details the implementation of BINNY's playbook subsystem and vulnerability class taxonomy (`internal/playbook/`). Playbooks are treated as first-class declarative data structures rather than procedural code, combining objectives, toolset biases, and report section templates. This subsystem governs how agent investigations are scoped—whether conducting a broad malware analysis driven by STIX indicators or a targeted vulnerability hunt guided by natural language intent.

Sources: [internal/playbook/playbook.go:1-5](), [internal/playbook/vulnclass.go:1-17]()

---

## Playbook Architecture & Registry

The playbook engine revolves around the `Playbook` and `Objective` structures defined in [internal/playbook/playbook.go:9-27](). A playbook bundles objectives, prose hints for tool biases, target-specific adjustments (`AndroidBias`), and report section schemas (`Section`).

```mermaid
graph TD
    subgraph "Data Structures"
        A["Playbook"] --> B["Objective[]"]
        A --> C["Section[]"]
        A --> D["STIXTypes[]"]
        A --> E["ToolBias"]
        A --> F["AndroidBias"]
    end
    subgraph "Registry Control"
        G["SelectByTypes(types []string)"] -->|Matches STIX| H["registry[]"]
        I["VulnPlaybookFor(kind string)"] -->|Matches Kind| J["vulnPlaybooks[]"]
    end
    
    Sources: [internal/playbook/playbook.go:9-46]()
```

The registry distinguishes between **Malware Playbooks** (selected by STIX 2.1 malware types via `SelectByTypes`) and **Vulnerability Playbooks** (selected by target project kind via `VulnPlaybookFor`). Vulnerability playbooks are explicitly flagged with the internal `vuln` boolean field to prevent accidental mixing during malware classification workflows.

Sources: [internal/playbook/playbook.go:36-87]()

---

## Malware vs. Vulnerability Playbook Selection

When a target is processed, the engine selects a playbook based on analysis goals. Malware workflows use `SelectByTypes` to match STIX labels (e.g., `ransomware`, `spyware`, `remote-access-trojan`), returning an ordered slice of relevant playbooks or falling back to a `generic` playbook [internal/playbook/playbook.go:52-76]().

Conversely, vulnerability research mode ignores STIX classifications and routes execution through `VulnPlaybookFor(kind)` using the project kind identifier (`BIN`, `SCRIPT`, or `APK`) [internal/playbook/playbook.go:78-86]() and [internal/playbook/playbook_test.go:5-18]().

```mermaid
graph TD
    subgraph "Invocation Space"
        NL["Natural Language / Triage"] -->|Malware Types| SBT["SelectByTypes"]
        NL -->|Project Kind| VPF["VulnPlaybookFor"]
    end
    subgraph "Code Entity Space"
        SBT -->|Lookup| RE[registry]
        VPF -->|Lookup| VP[vulnPlaybooks]
        RE -->|Filter| PB["Playbook struct"]
        VP -->|Return| VPB["Vulnerability Playbook"]
    end
    
    Sources: [internal/playbook/playbook.go:52-87]()
```

Sources: [internal/playbook/playbook.go:52-87](), [internal/playbook/playbook_test.go:5-32]()

---

## Vulnerability Class Taxonomy (`VulnClass`)

When vulnerability mode runs scoped to specific bug classes (e.g., memory safety or command injection), the system utilizes the `VulnClass` taxonomy defined in [internal/playbook/vulnclass.go:18-31](). Each `VulnClass` encapsulates metadata, CWE mappings, replacement objectives, and behavioral recipes tailored for native binaries (`Hunt`), Android APKs (`HuntAPK`), or scripts (`HuntScript`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        VC["VulnClass struct"] --> K["Key string"]
        VC --> A["Aliases[]"]
        VC --> C["CWEs[]"]
        VC --> O["Objectives[]"]
        VC --> H["Hunt / HuntAPK / HuntScript"]
    end
    subgraph "Resolution Functions"
        L["LookupVulnClass(token)"] -->|Resolves| VC
        HFP["HuntFor(kind)"] -->|Branches on Kind| H
    end
    
    Sources: [internal/playbook/vulnclass.go:18-46]()
```

The method `HuntFor(kind string)` inspects the target kind (e.g., `APK` or `SCRIPT`) and returns the specialized recipe if available, falling back to the native `Hunt` recipe [internal/playbook/vulnclass.go:34-46]().

Sources: [internal/playbook/vulnclass.go:18-63]()

---

## Natural Language Intent Detection & Scoping

BINNY parses researcher input to detect whether an investigation intends to hunt for specific vulnerabilities or perform broad malware triage. Functions such as `DetectVulnIntent` and `DetectVulnClasses` analyze user prompts to dynamically scope the agent's investigation loop [internal/playbook/vulnclass_test.go:46-84]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt / Intent String"] -->|Passes to| DVI["DetectVulnIntent"]
        PROMPT -->|Passes to| DVC["DetectVulnClasses"]
    end
    subgraph "Code Entity Space"
        DVI -->|Evaluates| K1["Boolean Intent Match"]
        DVC -->|Tokenizes & Maps| LVC["LookupVulnClass"]
        LVC -->|Returns| SLICE["[]VulnClass Scoping"]
    end
    
    Sources: [internal/playbook/vulnclass_test.go:46-84]()
```

If vulnerability classes are explicitly named in the prompt (e.g., "look for buffer overflows and weak crypto"), `DetectVulnClasses` resolves the aliases via `LookupVulnClass`, restricting the investigation objectives to only those specific bug families.

Sources: [internal/playbook/vulnclass_test.go:5-84]()

---

# Page: Terminal UI

# Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/binnyart.go](internal/tui/binnyart.go)
- [internal/tui/lines.go](internal/tui/lines.go)
- [internal/tui/model.go](internal/tui/model.go)
- [internal/tui/styles.go](internal/tui/styles.go)

</details>



## Purpose and Scope

This page provides a high-level overview of BINNY's Terminal User Interface (TUI), built on top of the Charmbracelet Bubble Tea framework (`github.com/charmbracelet/bubbletea`) [internal/tui/model.go:15](). The TUI serves as the primary interactive shell for project selection, agent execution control, configuration, and the slash-command REPL transcript. 

As a PARENT page, this document outlines the overarching state machine, screen routing, rendering engine, and message flow. Detailed technical mechanics are delegated to the child pages:
- [Slash Commands & Command Palette](#3.1)
- [Agent Run Control in the TUI](#3.2)
- [Auxiliary Screens: Setup, Settings, Resume, Continue](#3.3)

Sources: [internal/tui/model.go:1-23]()

---

## TUI Architecture & Screen State Machine

The core of the TUI is structured around a central `Model` struct defined in `internal/tui/model.go:56` which implements the `tea.Model` interface. The UI transitions between various distinct views tracked by the `screen` enum type [internal/tui/model.go:25-39]. These screens handle everything from initial project loading and first-run API key setup to the interactive agent REPL and auxiliary management views.

```mermaid
graph TD
    sub-title["Screen State Machine in Code Entity Space"]
    ScreenLoading["screenLoading\ninternal/tui/model.go:29"] --> ScreenPicker["screenPicker\ninternal/tui/model.go:30"]
    ScreenPicker --> ScreenAutonomy["screenAutonomy\ninternal/tui/model.go:35"]
    ScreenAutonomy --> ScreenREPL["screenREPL\ninternal/tui/model.go:31"]
    ScreenStart["screenStart\ninternal/tui/model.go:33"] --> ScreenSettings["screenSettings\ninternal/tui/model.go:34"]
    ScreenStart --> ScreenSetup["screenSetup\ninternal/tui/model.go:32"]
    ScreenREPL --> ScreenResume["screenResume\ninternal/tui/model.go:36"]
    ScreenREPL --> ScreenContinue["screenContinue\ninternal/tui/model.go:37"]
```

Sources: [internal/tui/model.go:25-39], [internal/tui/model.go:56-142]

---

## Rendering, Transcript Lines, and Styling

The REPL interface relies on a scrolling transcript buffer managed via a Bubble Tea `viewport.Model` and `textinput.Model` [internal/tui/model.go:88-89]. Transcript elements are represented as structured `line` entities tagged with specific roles (`roleSys`, `roleUser`, `roleBinny`, `roleTool`, `roleErr`, `roleOK`, `roleWarn`) [internal/tui/lines.go:10-20]. 

Styling is centralized using the `lipgloss` library (`github.com/charmbracelet/lipgloss`) [internal/tui/styles.go:3], ensuring a terminal-safe color palette centered around BINNY's brand yellow (`colAccent`) and designated role colors [internal/tui/styles.go:7-28].

```mermaid
graph LR
    sub-title["Message Flow & Rendering Pipeline"]
    UserInput["User Input\ntextinput.Model"] --> UpdateFunc["Model.Update()\ninternal/tui/model.go"]
    UpdateFunc --> EngineLoop["agent.Engine\ninternal/agent"]
    EngineLoop --> TeaProgram["tea.Program\nstreaming deltas"]
    TeaProgram --> Transcript["Transcript Buffer\nviewport.Model"]
    Transcript --> Lipgloss["Lipgloss Styling\ninternal/tui/styles.go"]
```

Sources: [internal/tui/model.go:88-115], [internal/tui/lines.go:10-75], [internal/tui/styles.go:1-28]

---

## Child Page Links & Overview

### 3.1. Slash Commands & Command Palette
Covers the `handleSlash` command dispatcher, slash menu autocomplete functionality, outputs for help, status, and models, as well as configuration commands for execution mode and focus. 
- For details, see [Slash Commands & Command Palette](#3.1).

### 3.2. Agent Run Control in the TUI
Details the execution lifecycle involving `requestStart`, `beginRun`, and `stepCmd`, handling streaming text deltas, execution checkpoints, spend-cap pauses, and sample auto-attachment.
- For details, see [Agent Run Control in the TUI](#3.2).

### 3.3. Auxiliary Screens: Setup, Settings, Resume, Continue
Examines the screens responsible for first-run API key setup, settings and budget configurations, session resume prompts, and backend report continuations.
- For details, see [Auxiliary Screens: Setup, Settings, Resume, Continue](#3.3).

Sources: [internal/tui/model.go:25-142]()

---

# Page: Slash Commands & Command Palette

# Slash Commands & Command Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/commands.go](internal/tui/commands.go)
- [internal/tui/slashmenu.go](internal/tui/slashmenu.go)
- [internal/tui/slashmenu_test.go](internal/tui/slashmenu_test.go)

</details>



This page documents the Terminal UI (TUI) slash command subsystem, the interactive command palette autocomplete, command dispatching via `handleSlash`, and specific configuration/session commands (`/help`, `/status`, `/models`, `/mode`, `/focus`, `/endpoint`).

---

## 1. The Slash Dispatcher & Execution Model

User input prefixed with a forward slash (`/`) is intercepted by the TUI model and routed to `handleSlash`. Commands never execute blocking I/O directly; instead, they mutate the active `app.Session` state and return a `slashResult` struct containing transcript output lines, quit flags, or picker trigger states.

The `slashResult` structure defines the outcome of command execution:
```go
type slashResult struct {
	lines []line
	quit  bool
	openPicker bool
}
```
[internal/tui/commands.go:16-21]()

The `handleSlash` function parses input fields, extracts the command verb, and dispatches it against session state (`*app.Session`):
```go
func (m *Model) handleSlash(input string) slashResult {
	fields := strings.Fields(input)
	cmd := strings.ToLower(fields[0])
	args := fields[1:]
	s := m.sess
    // ... switch statement dispatch ...
}
```
[internal/tui/commands.go:26-31]()

### Natural Language Space to Code Entity Space: Slash Dispatcher

```mermaid
graph TD
    NLS[""UserTypesSlashCommand"" -->|"/mode vuln"| CEE[""Model.handleSlash""]
    CEE -->|"parse fields"| SW[""switch cmd""]
    SW -->|"case /mode"| CMD[""Model.cmdMode""]
    SW -->|"case /focus"| FOC[""Model.cmdFocus""]
    SW -->|"case /endpoint"| END[""Model.cmdEndpoint""]
    SW -->|"case /model"| MOD[""Model.switchModel""]
    CMD -->|"mutates"| SES[""app.Session""]
    CEE -->|"returns"| RES[""slashResult""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [internal/tui/commands.go:16-195]()

---

## 2. Command Palette Autocomplete & Interactive Menu

When an analyst types `/` without an intervening space, the TUI pops up a filtered list of available slash commands above the prompt input. 

Each palette entry is defined by the `slashCmd` structure and registered in the global `slashCommands` slice:
```go
type slashCmd struct {
	name     string // "/model"
	desc     string
	takesArg bool // Tab-completing appends a trailing space so args can follow
}
```
[internal/tui/slashmenu.go:19-24]()

The command registry contains options such as `/start`, `/investigate`, `/focus`, `/continue`, `/stop`, `/autonomy`, `/model`, `/models`, `/mode`, and `/help`:
```go
var slashCommands = []slashCmd{
	{"/start", "direct mode — just talk to BINNY; it uses its tools as you direct", false},
	{"/investigate", "autopilot — triage → playbook → investigate → draft report", false},
	{"/focus", "vuln only: scope the hunt to classes (memory, auth, crypto, …)", false},
    // ...
}
```
[internal/tui/slashmenu.go:28-56]()

### Autocomplete & Rendering Flow

1. **Filtering**: `slashMatches()` verifies that input begins with `/` and contains no whitespace (meaning the command word is still being typed):
   ```go
   func (m *Model) slashMatches() []slashCmd {
       if m.menuDismissed {
           return nil
       }
       val := m.input.Value()
       if !strings.HasPrefix(val, "/") || strings.ContainsAny(val, " \t") {
           return nil
       }
       // ...
   }
   ```
   [internal/tui/slashmenu.go:58-68]()

2. **Tab Completion**: `acceptMenuTab()` appends a trailing space if the command accepts arguments, leaving the menu open for parameter entry:
   ```go
   func (m *Model) acceptMenuTab(c slashCmd) {
       v := c.name
       if c.takesArg {
           v += " "
       }
       m.input.SetValue(v)
       m.input.CursorEnd()
       m.menuDismissed = true
       m.menuIdx = 0
   }
   ```
   [internal/tui/slashmenu.go:81-90]()

3. **Enter Submission**: `acceptMenuEnter()` executes the command immediately with zero arguments:
   ```go
   func (m *Model) acceptMenuEnter(c slashCmd) (tea.Model, tea.Cmd) {
       m.input.Reset()
       m.menuDismissed = false
       m.menuIdx = 0
       m.pushHistory(c.name)
       return m.submit(c.name)
   }
   ```
   [internal/tui/slashmenu.go:94-100]()

4. **Scrolling Rendering**: `viewSlashMenu()` manages a windowed display (maximum 8 items) with overflow indicators (`↑ N more`, `↓ N more`) to guarantee that the currently selected index (`m.menuIdx`) remains visible:
   ```go
   func (m *Model) viewSlashMenu() string {
       matches := m.slashMatches()
       if len(matches) == 0 {
           return ""
       }
       const maxShow = 8
       idx := clamp(m.menuIdx, 0, len(matches)-1)
       // ...
   }
   ```
   [internal/tui/slashmenu.go:102-119]()

### Natural Language Space to Code Entity Space: Palette & Menu State Flow

```mermaid
graph TD
    NLS[""UserTypesForwardSlash"" -->|"/mo"| CEE[""Model.slashMatches""]
    CEE -->|"filters"| REG[""slashCommands""]
    REG -->|"matches"| VIS[""Model.viewSlashMenu""]
    VIS -->|"scroll window"| RND[""Terminal Output""]
    
    ACTION[""UserPressesTabOrEnter""] -->|Tab| ACT_TAB[""Model.acceptMenuTab""]
    ACTION -->|Enter| ACT_ENT[""Model.acceptMenuEnter""]
    ACT_ENT -->|executes| SUB[""Model.submit""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [internal/tui/slashmenu.go:19-136]()

---

## 3. Core Commands & Handlers

### Mode and Focus Commands (`/mode`, `/focus`)
* **`/mode`**: Switches the analysis lens between malware (`app.ModeMalware`) and vulnerability hunting (`app.ModeVuln`). Mode changes are blocked once the analysis engine has started because the toolset and report schemas are fixed at initialization:
  ```go
  if m.engineStarted && want != s.Mode {
      return []line{errLine("Can't switch mode mid-session — the toolset and report type are fixed when BINNY starts.")}
  }
  ```
  [internal/tui/commands.go:171-173]()
* **`/focus`**: Scopes vulnerability-mode sessions to specific vulnerability classes (e.g., memory corruption, authentication bypass, cryptography issues).

### Model Selection and Endpoints (`/model`, `/models`, `/endpoint`)
* **`/model`**: Switches the active model or provider via `switchModel(arg)` [internal/tui/commands.go:81-93]().
* **`/models`**: Lists all configured providers and models available in the provider catalog.
* **`/endpoint`**: Inspects or overrides the base URL for API providers, supporting local proxies, self-hosted Ollama/vLLM endpoints, or custom gateways [internal/tui/commands.go:107-148]().

---

## 4. Input History & Navigation

Input history allows analysts to press `↑` and `↓` when the command palette is closed to recall previously submitted lines.

* **Persistence**: Submitted lines are appended to an on-disk history file (`config.HistoryPath()`) up to a maximum limit (`historyKeep = 200`) [internal/tui/slashmenu.go:142-207]().
* **Stashing**: Pressing `↑` when typing a partial line stashes the in-progress input so that navigating past the newest history entry restores the unsubmitted text [internal/tui/slashmenu.go:160-191]().
* **Deduplication**: Consecutive duplicate submissions are ignored by `pushHistory()` [internal/tui/slashmenu.go:142-153]().

Sources: [internal/tui/slashmenu.go:138-236]()

---

# Page: Agent Run Control in the TUI

# Agent Run Control in the TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/agent.go](internal/tui/agent.go)
- [internal/tui/attach_test.go](internal/tui/attach_test.go)
- [internal/tui/samples.go](internal/tui/samples.go)

</details>



This page details the implementation of agent execution, run control loops, streaming updates, checkpoints, budget enforcement, and sample context management inside the BINNY Terminal User Interface (TUI). It covers the transition from natural language analyst inputs to concrete asynchronous tasks managed by the Bubble Tea event loop and the underlying agent engine.

---

## 1. Preflight Validation and Engine Initialization

Before any agent run begins, the TUI must validate environmental preconditions such as project status, provider readiness, and token budgets. The lifecycle starts when an analyst inputs a prompt or intent note, triggering `Model.requestStart`.

```mermaid
graph TD
    A["AnalystInput"] -->|"/requestStart"| B["Model.requestStart"]
    B --> C{{"Project Loaded?"}}
    C -->|No| D["DisplayErrNoProject"]
    C -->|Yes| E{{"Project Status READY?"}}
    E -->|No| F["DisplayErrNeedsDecompile"]
    E -->|Yes| G{{"Provider API Key Ready?"}}
    G -->|No| H["DisplayErrBYOKRequired"]
    G -->|Yes| I["PromptTokenSpendConfirmation"]
    I -->|User Confirms 'y'| J["Model.startAgentNow"]

    sub:CodeSpace["Code Entity Space"]
    B --> K["internal/tui/agent.go:requestStart"]
    J --> L["internal/agent/engine.go:Build"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
```
*Diagram 1: Natural Language to Code Mapping for Run Initialization.*

`Model.requestStart` checks if `m.sess.Project` is attached, verifies that the project status is `READY`, and ensures that `m.sess.ProviderReady()` is true [internal/tui/agent.go:30-43](). Once verified, it flags a pending start and displays a cost/token warning disclaimer [internal/tui/agent.go:44-53]().

When confirmed, `Model.startAgentNow` instantiates the analysis engine via `agent.Build(m.sess, m.sess.API)` and hooks up the real-time stream sink for assistant text deltas [internal/tui/agent.go:56-71]().

Sources: `internal/tui/agent.go:30-78`

---

## 2. Asynchronous Execution Loop and Stepping

Once the engine is initialized, execution proceeds asynchronously relative to the Bubble Tea rendering loop. The TUI manages execution cycles using cancellable contexts and Bubble Tea commands (`tea.Cmd`).

```mermaid
graph TD
    A["Model.beginRun"] -->|CreatesCtx| B["context.WithCancel"]
    B --> C["Model.stepCmd"]
    C -->|ReturnsCmd| D["tea.Batch"]
    D --> E["SpinnerTick"]
    D --> F["EngineStepAsync"]
    F -->|Executes Off UI Thread| G["agent.Engine.Step"]
    G -->|Returns StepResult| H["agentStepMsg"]
    H -->|Dispatched to| I["Model.handleAgentStep"]

    sub:CodeSpace["Code Entity Space"]
    A --> J["internal/tui/agent.go:beginRun"]
    C --> K["internal/tui/agent.go:stepCmd"]
    H --> L["internal/tui/agent.go:agentStepMsg"]
    I --> M["internal/tui/agent.go:handleAgentStep"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
    style M fill:none
```
*Diagram 2: Asynchronous Stepping Architecture.*

`Model.beginRun` initializes a new cancellable context (`context.WithCancel`), flags `m.agentRunning = true`, and returns a `tea.Batch` combining the spinner animation tick and `m.stepCmd(ctx)` [internal/tui/agent.go:95-112](). `stepCmd` wraps `eng.Step(ctx)` in an asynchronous closure returning `agentStepMsg` [internal/tui/agent.go:115-120]().

Sources: `internal/tui/agent.go:95-120`

---

## 3. Streaming Deltas and Real-Time Output

During model execution, assistant text is streamed token-by-token rather than buffered until the end of the round. 

```
[LLM Provider SSE] ---> (Engine Stream Sink) ---> [agentDeltaMsg] ---> [Bubble Tea Program] ---> [TUI Append Buffer]
```

The streaming sink is registered during engine creation inside `startAgentNow`:
```go
prog := m.program
m.engine.SetStreamSink(func(s string) {
    if prog != nil {
        prog.Send(agentDeltaMsg{text: s})
    }
})
```
[internal/tui/agent.go:65-70]()

When `agentDeltaMsg` is handled by the TUI update loop, the incoming text delta accumulates in `m.streaming`. When a step finally completes (`agentStepMsg`), the accumulated streaming buffer is committed to the transcript via `m.append(binnyLine(m.streaming))` before rendering tool outputs and phase transitions [internal/tui/agent.go:130-136]().

Sources: `internal/tui/agent.go:24-26`, `internal/tui/agent.go:65-70`, `internal/tui/agent.go:130-136`

---

## 4. Interruption Points, Checkpoints, and Spend Caps

The stepping loop evaluates `agent.StepResult` structures inside `Model.handleAgentStep` to determine whether to continue execution, pause for human review, handle spend caps, or terminate [internal/tui/agent.go:130-196]().

| Step Result Field | TUI Behavior & State Transition | Code Reference |
| :--- | :--- | :--- |
| `res.Err` | Cancels run, displays error hint if available, sets `reviewIdle = true`. | [internal/tui/agent.go:143-157]() |
| `res.Refused` | Pauses execution in place without changing phase; awaits analyst intervention (`/model`, typing). | [internal/tui/agent.go:158-164]() |
| `res.AwaitQuestion` | Sets `m.awaiting = true`; pauses agent execution while waiting for analyst reply. | [internal/tui/agent.go:164-167]() |
| `res.Checkpoint` | Pauses execution at phase boundary (`m.checkpoint = true`). Enter or `/continue` proceeds. | [internal/tui/agent.go:168-175]() |
| `res.CapReached` | Halts execution due to token or round spend caps (`m.capPaused = true`). Requires analyst sign-off to extend. | [internal/tui/agent.go:176-184]() |
| `res.TurnComplete` | Pauses for conversational follow-up (`m.reviewIdle = true`). | [internal/tui/agent.go:185-188]() |
| Default / None | Automatically invokes `m.continueCmd()` to proceed to the next analysis round. | [internal/tui/agent.go:193-195]() |

When a spend cap is reached, `Model.resumePastCap` extends the budget constraints and resumes the loop via `engine.ContinuePastCap()` and `beginRun()` [internal/tui/agent.go:83-93]().

Sources: `internal/tui/agent.go:83-196`

---

## 5. Sample Management and Auto-Attach

Multi-sample projects allow analysts to switch the active binary being analyzed by read tools without restarting the entire TUI session.

```mermaid
graph TD
    A["AnalystSlashCommand"] -->|"/samples or /switch"| B["Model.cmdSwitch"]
    B --> C{{"Engine Running?"}}
    C -->|No Session Engine| D["RecordSampleOnSession"]
    C -->|Active Engine| E["Toolbox.SwitchSample"]
    E -->|Returns AnalysisBlob| F["samplesMsg"]
    F --> G["Model.handleSamplesMsg"]
    G --> H["UpdateSessionSample"]

    sub:CodeSpace["Code Entity Space"]
    B --> I["internal/tui/samples.go:cmdSwitch"]
    E --> J["internal/tools/toolbox.go:SwitchSample"]
    G --> K["internal/tui/samples.go:handleSamplesMsg"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
```
*Diagram 3: Sample Hot-Swapping Flow.*

### Slash Commands for Samples
- `/samples`: Lists all available binaries attached to the current backend project [internal/tui/samples.go:30-56]().
- `/switch <#|label|primary>`: Re-points analysis tools at a specific sample. If an active `tools.Toolbox` exists, it hot-swaps the active sample context dynamically via `tb.SwitchSample(target)` [internal/tui/samples.go:58-102]().

Sources: `internal/tui/samples.go:1-114`, `internal/tui/attach_test.go:1-65`

---

# Page: Auxiliary Screens: Setup, Settings, Resume, Continue

# Auxiliary Screens: Setup, Settings, Resume, Continue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/continue_ui.go](internal/tui/continue_ui.go)
- [internal/tui/resume_ui.go](internal/tui/resume_ui.go)
- [internal/tui/settings.go](internal/tui/settings.go)
- [internal/tui/settings_test.go](internal/tui/settings_test.go)
- [internal/tui/setup.go](internal/tui/setup.go)

</details>



## Purpose and Scope

This technical document covers the auxiliary Bubble Tea TUI screens in BINNY (`internal/tui/`), which manage user onboarding, API key management, runtime configuration, token budget definitions, persistent session rehydration, and backend report continuation. These screens handle the control flow branching before or outside the core REPL agent loop.

---

## 1. First-Run Setup & BYOK Configuration

The setup screen manages Bring-Your-Own-Key (BYOK) credential input and live model discovery [internal/tui/setup.go:15-18]`. It operates across three distinct interaction stages:
- **Stage 0**: Provider selection (`updateSetupProvider`) [internal/tui/setup.go:116-165].
- **Stage 1**: Masked API key input and persistence to `~/.config/binny/config.json` with `0600` permissions (`updateSetupKey`) [internal/tui/setup.go:168-198].
- **Stage 2**: Live model discovery and selection from the provider's API (`updateSetupModel`) [internal/tui/setup.go:201-216].

### Key Functions and Control Flow

- `openKeySetup(ret screen, preselect string)`: Initializes the setup screen state, jumping directly to key entry if a non-Bedrock provider is preselected [internal/tui/setup.go:30-50].
- `enterModelPick(providerID string) tea.Cmd`: Sets the active provider, seeds the model list from configuration, and dispatches an asynchronous fetch [internal/tui/setup.go:55-70].
- `fetchModelsCmd(p config.Provider) tea.Cmd`: Executes `llm.ListModels` off the UI thread to query available models [internal/tui/setup.go:73-78].
- `handleModelsFetched(msg modelsFetchedMsg)`: Folds the discovered live models into the active stage-2 picker model list [internal/tui/setup.go:81-94].

```mermaid
graph TD
    A["UserActionOrFirstRun"] --> B["openKeySetup"]
    B --> C{StageCheck}
    C -->|Stage0| D["updateSetupProvider"]
    C -->|Stage1| E["updateSetupKey"]
    E -->|ValidKey| F["config.SetKey"]
    F --> G["enterModelPick"]
    G --> H["fetchModelsCmd"]
    H -->|AsyncMsg| I["handleModelsFetched"]
    I -->|Stage2| J["updateSetupModel"]

    style A fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```

*Sources: [internal/tui/setup.go:15-216]*

---

## 2. Settings, Start Menu & Token Budgets

The start menu (`viewStart`, `updateStart`) serves as the application's landing interface [internal/tui/settings.go:15-58]. It provides access to project selection, local binary decompilation, settings, and termination.

### Settings Menu & Autonomy Selection

- `openSettings(ret screen)`: Enters the settings menu while retaining the return target (`screenStart` or `screenREPL`) [internal/tui/settings.go:151-157].
- `updateSettings`: Manages navigation across LLM provider/key rotation options and per-project token budget editing [internal/tui/settings.go:159-203].
- `updateBudgetEdit`: Handles token budget text input, validated via `parseBudget` which accepts raw integers or shorthand multipliers (`k`, `m`, `K`, `M`) [internal/tui/settings.go:214-229, internal/tui/settings_test.go:5-25].
- `openAutonomy`: Configures agent execution guardrails using `app.Autonomous`, `app.Supervised`, or `app.Collaborative` modes [internal/tui/settings.go:77-96].

```mermaid
graph TD
    Start["updateStart"] -->|Index2| Settings["openSettings"]
    Settings -->|Item0| KeySetup["openKeySetup"]
    Settings -->|Item1| RotateKey["openKeySetup(preselect)"]
    Settings -->|Item2| BudgetEdit["updateBudgetEdit"]
    BudgetEdit -->|ParseInput| ParseBudget["parseBudget"]
    ParseBudget -->|ValidNumber| ApplyBudget["m.applyBudget"]

    style Start fill:none,stroke:#000,stroke-width:1px
    style ApplyBudget fill:none,stroke:#000,stroke-width:1px
```

*Sources: [internal/tui/settings.go:15-229], [internal/tui/settings_test.go:5-25]*

---

## 3. Session Resume Prompt

When a selected project contains a serialized run state, the resume screen (`viewResume`, `updateResume`) offers options to resume the session, start fresh, or return to the picker [internal/tui/resume_ui.go:16-54].

### Rehydration Logic

- `doResume() tea.Cmd`: Rehydrates the active session model (`m.sess`), restores the agent engine via `agent.RestoreEngine`, rebuilds the visible transcript, and restores execution flags (`m.awaiting`, `m.reviewIdle`, `m.checkpoint`, `m.capPaused`) [internal/tui/resume_ui.go:90-150].
- `persist()`: Performs best-effort background snapshotting of the active transcript, engine state, and execution metadata to disk [internal/tui/resume_ui.go:154-183].

```mermaid
graph TD
    UserSelect["UserSelectResume"] --> DoResume["doResume"]
    DoResume --> RestoreSess["RestoresSessionContext"]
    RestoreSess --> RestoreEngine["agent.RestoreEngine"]
    RestoreEngine --> RestoreTranscript["RebuildsTranscriptLines"]
    RestoreTranscript --> RestoreFlags["RestoresAwaitingAndCheckpoints"]
    RestoreFlags --> EnterREPL["screenREPL"]

    style UserSelect fill:none,stroke:#000,stroke-width:1px
    style EnterREPL fill:none,stroke:#000,stroke-width:1px
```

*Sources: [internal/tui/resume_ui.go:16-183]*

---

## 4. Backend Report Continuation & Q&A

When a project has an existing backend report but no in-progress local session to resume, the continuation screen (`viewContinue`, `updateContinue`) prompts the analyst to decide how to proceed [internal/tui/continue_ui.go:14-19].

### Continuation Actions

- `continueOptions()`: Dynamically builds the menu options based on whether `m.pendingReport` contains structured content [internal/tui/continue_ui.go:39-56].
- `kindContinueReport`: Trusts the established report and extends its sections [internal/tui/continue_ui.go:27].
- `kindQA`: Seeds an on-demand Q&A session against the sample and report state without running the full phase machine [internal/tui/continue_ui.go:28, 177-198].
- `kindNewAnalysis`: Initiates a fresh phase-machine run via the autonomy selector [internal/tui/continue_ui.go:29, 128-130].
- `fetchReportCmd(projectID string)`: Asynchronously calls `client.GetReport` off the UI thread [internal/tui/continue_ui.go:61-67].

```mermaid
graph TD
    ProjectSelected["ProjectSelected"] --> FetchReport["fetchReportCmd"]
    FetchReport --> HandleReport["handleReportLoaded"]
    HandleReport --> HasContent{hasContent?}
    HasContent -->|Yes| OptionsWithReport["continueOptions: ContinueReport + Q&A + New"]
    HasContent -->|No| OptionsNoReport["continueOptions: Q&A + New"]
    OptionsWithReport --> UserAction["updateContinue"]
    OptionsNoReport --> UserAction
    UserAction -->|kindContinueReport| DoContinue["doContinueReport"]
    UserAction -->|kindQA| DoQA["doQA"]
    UserAction -->|kindNewAnalysis| OpenAuto["openAutonomy"]

    style ProjectSelected fill:none,stroke:#000,stroke-width:1px
    style OpenAuto fill:none,stroke:#000,stroke-width:1px
```

*Sources: [internal/tui/continue_ui.go:14-198]*

---

# Page: Local Analysis Pipeline

# Local Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/store/store.go](internal/store/store.go)
- [internal/tui/decompile.go](internal/tui/decompile.go)

</details>



## Purpose and Scope

The local analysis pipeline enables BINNY to execute complete binary and APK decompilation workflows entirely on the local machine using containerized workers. This mirrors the backend's cloud decompilation infrastructure without requiring active cloud project creation or incurring API costs [internal/tui/decompile.go:24-28]. The pipeline handles binary hashing, content caching, heuristic architecture detection, Docker-based sandboxed execution, and local file storage. 

For a high-level view of how analysis workflows interact with the broader system, refer to the [Agent Engine](../2/) and [Terminal UI](../3/) sections. Detailed technical implementations are broken down across the child pages linked below.

Sources: [internal/tui/decompile.go:24-28]()

---

## 4.1 Ghidra & Architecture Detection

When a binary is processed, `decompileLocally` inspects file properties and routes non-archive binaries through architecture detection [internal/tui/decompile.go:59-100]. If the format is recognized as a raw image (`guess.Format == "raw"`), the pipeline uses `archdetect.DetectFirmware` to scan for headers, embedded ELF structures, and opcode distributions before invoking the Ghidra worker [internal/tui/decompile.go:100-132].

For full technical specifications on processor IDs, archdetect heuristics, raw image identification, and `ghidra.Analyze` worker invocation, see [Ghidra & Architecture Detection](#4.1).

```mermaid
graph TD
    Start["Binary Input"] --> CheckFormat["archdetect.Detect"]
    CheckFormat --> IsRaw{"Format == raw?"}
    IsRaw -- Yes --> DetectFirmware["archdetect.DetectFirmware"]
    DetectFirmware --> Found{"Processor Found?"}
    Found -- No --> RawID["rawIdentify via binwalk/file"]
    Found -- Yes --> RunGhidra["ghidra.Analyze"]
    IsRaw -- No --> RunGhidra
    RawID --> Fail["Firmware Failure Guidance"]
    RunGhidra --> Parse["api.ParseAnalysis"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Architecture detection and Ghidra worker routing flow [internal/tui/decompile.go:97-135].*

Sources: [internal/tui/decompile.go:59-135]()

---

## 4.2 APK/JADX Pipeline & Upload

Android package files (`.apk`) are identified early in the pipeline via `isAndroidPackage` [internal/tui/decompile.go:75-80]. Instead of routing through the native Ghidra analysis path, APKs branch to a specialized JADX decompilation workflow [internal/tui/decompile.go:78]. This extracts sources and resources into a local tree structure and packages them into a tarball [internal/store/store.go:8-9], which can subsequently be uploaded to OpenAPK.

For details on Android package detection, JADX execution flows, the APK Terminal UI interaction, and remote uploads, see [APK/JADX Pipeline & Upload](#4.2).

Sources: [internal/tui/decompile.go:75-80](), [internal/store/store.go:8-9]()

---

## 4.3 Docker Workers & Sandbox

Decompilation tasks execute inside isolated Docker containers using worker images [internal/tui/decompile.go:24]. The sandbox implementation provisions ephemeral containers with strict isolation boundaries, including disabled network access, read-only root filesystems, dropped capabilities, resource limits, and a designated `/work` workspace [internal/sandbox/sandbox.go].

For information regarding worker image retrieval, container hardening policies, and workspace management, see [Docker Workers & Sandbox](#4.3).

Sources: [internal/tui/decompile.go:24](), [internal/sandbox/sandbox.go]()

---

## 4.4 Local Analysis Store

The local analysis store acts as the persistence layer for decompilation outputs, caching results keyed by the SHA-256 hash of the target sample [internal/store/store.go:1-15]. Stored under the XDG data directory (`~/.local/share/binny/analyses/`), the store preserves gzipped worker JSON payloads (`analysis.json.gz`), metadata (`meta.json`), and extracted APK trees, avoiding redundant analysis runs for previously processed binaries [internal/store/store.go:5-10, 81-100].

```mermaid
graph TD
    Sub["Sample Path"] --> Hash["sha256FileTUI"]
    Hash --> HasStore{"store.Has(sha)"}
    HasStore -- Yes --> LoadStore["store.Load(sha)"]
    HasStore -- No --> RunDecompile["decompileLocally"]
    LoadStore --> Attach["Attach Existing Analysis"]
    RunDecompile --> SaveStore["store.Save(meta, blob)"]
    SaveStore --> Attach

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: Local store lookup and cache hit resolution flow [internal/tui/decompile.go:82-95, internal/store/store.go:81-158].*

For details on metadata serialization schemas, cache hit handling, and local project synthesis (`localProject`), see [Local Analysis Store](#4.4).

Sources: [internal/tui/decompile.go:82-95](), [internal/store/store.go:1-158]()

---

# Page: Ghidra & Architecture Detection

# Ghidra & Architecture Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/archdetect/archdetect.go](internal/archdetect/archdetect.go)
- [internal/archdetect/archdetect_test.go](internal/archdetect/archdetect_test.go)
- [internal/archdetect/firmware.go](internal/archdetect/firmware.go)
- [internal/ghidra/ghidra.go](internal/ghidra/ghidra.go)

</details>



## Purpose and Scope
This section details how BINNY performs local decompilation and architecture identification without relying on external cloud backends [internal/ghidra/ghidra.go:1-4](). It covers the orchestration of the local Ghidra worker Docker container [internal/ghidra/ghidra.go:65-102](), standard executable header parsing for ELF, PE, and Mach-O files [internal/archdetect/archdetect.go:40-52](), and heuristic detection for raw, headerless firmware images using uImage headers, embedded ELF blocks, and opcode censuses [internal/archdetect/firmware.go:1-71]().

Sources: `internal/ghidra/ghidra.go:1-4`, `internal/ghidra/ghidra.go:65-102`, `internal/archdetect/archdetect.go:40-52`, `internal/archdetect/firmware.go:1-71`

---

## Ghidra Worker Invocation & Container Orchestration

BINNY runs the open-source `openbin/ghidra-worker` container locally to process binaries [internal/ghidra/ghidra.go:1-13](). The worker tag is version-locked via `DefaultImage` and shared with the CLI configuration [internal/ghidra/ghidra.go:30-34]().

The primary entry point for a local analysis job is `ghidra.Analyze`, which orchestrates the full pipeline:
1. Validates request parameters (such as ensuring raw binary loaders (`loader=binary`) are paired with an explicit Ghidra processor ID) [internal/ghidra/ghidra.go:77-79]().
2. Ensures the worker image is present locally by interacting with the `worker` package and release tarballs [internal/ghidra/ghidra.go:81-83]().
3. Starts a container instance on a loopback port via `worker.Start` [internal/ghidra/ghidra.go:84-88]().
4. Waits for the container to become healthy [internal/ghidra/ghidra.go:90-93]().
5. Posts the binary file along with metadata fields (`arch`, `processor`, `loader`) via a multipart HTTP request to the container's `/analyze` endpoint [internal/ghidra/ghidra.go:122-156]().

```mermaid
graph TD
    A["UserAction"] --> B["ghidra.Analyze"]
    B --> C["ghidra.EnsureImage"]
    C --> D["worker.Start"]
    D --> E["Container.WaitHealthy"]
    E --> F["ghidra.postBinary"]
    F --> G["Container /analyze Endpoint"]
    G --> H["Raw JSON Analysis Blob"]

    sub-graph "Code Entities"
        B
        C
        D
        E
        F
    end
```
*Figure 1: Control flow for local Ghidra worker invocation.*

Sources: `internal/ghidra/ghidra.go:1-179`

---

## Standard Executable Architecture Detection

For standard compiled binaries (ELF, PE, Mach-O), BINNY parses file headers using Go's standard library packages (`debug/elf`, `debug/pe`, `debug/macho`) to determine the correct Ghidra language ID without invoking Ghidra prematurely [internal/archdetect/archdetect.go:8-13]().

The `archdetect.Detect` function checks formats in sequence:
- **ELF**: Parsed via `debug/elf`. Extracts the class (32/64-bit), data encoding (endianness), and machine architecture (`EM_X86_64`, `EM_ARM`, `EM_AARCH64`, `EM_RISCV`, etc.) to build a processor string like `x86:LE:64:default` or `ARM:LE:32:v7` [internal/archdetect/archdetect.go:54-100]().
- **PE**: Parsed via `debug/pe`. Maps machine constants like `IMAGE_FILE_MACHINE_AMD64` to Ghidra processor specifications [internal/archdetect/archdetect.go:102-120]().
- **Mach-O**: Parsed via `debug/macho` (including fat binaries, taking the first architecture slice) [internal/archdetect/archdetect.go:122-137]().
- **Raw**: If no executable header matches, it returns a format of `"raw"` with an empty processor string, signaling that heuristic or manual intervention is required [internal/archdetect/archdetect.go:51]().

```mermaid
graph TD
    Start["archdetect.Detect(path)"] --> CheckELF["archdetect.detectELF"]
    CheckELF -->|Success| ReturnELF["Guess{Format: elf, Processor: ID}"]
    CheckELF -->|Fail| CheckPE["archdetect.detectPE"]
    CheckPE -->|Success| ReturnPE["Guess{Format: pe, Processor: ID}"]
    CheckPE -->|Fail| CheckMachO["archdetect.detectMachO"]
    CheckMachO -->|Success| ReturnMachO["Guess{Format: macho, Processor: ID}"]
    CheckMachO -->|Fail| ReturnRaw["Guess{Format: raw, Processor: }"]

    sub-graph "Detection Pipeline"
        Start
        CheckELF
        CheckPE
        CheckMachO
    end
```
*Figure 2: Architecture detection decision tree for structured binaries.*

Sources: `internal/archdetect/archdetect.go:1-152`, `internal/archdetect/archdetect_test.go:1-47`

---

## Firmware & Raw Image Heuristics

When analyzing headerless firmware images where standard header parsers fail, BINNY executes a multi-tiered heuristic scan via `archdetect.DetectFirmware` [internal/archdetect/firmware.go:1-71](). 

The scanning pipeline relies on three main detectors ordered by confidence:
1. **uImage (U-Boot) Header Detection**: Searches for the `0x27051956` magic bytes and reads the `ih_arch` byte from the legacy U-Boot header structure to identify processors such as ARM, MIPS, PowerPC, or x86 [internal/archdetect/firmware.go:92-136]().
2. **Embedded ELF Object Scan**: Scans the binary payload for embedded ELF magic bytes (`\x7fELF`), validating class, endianness, and machine fields to tally votes for specific processor architectures across embedded kernels or binaries [internal/archdetect/firmware.go:140-211]().
3. **Opcode Census**: Analyzes the distribution of instruction prologue/return sequences (such as `ret`, `jr ra`, `blr`, `bx lr`) to calculate likelihoods for architectures with near-zero false-positive rates [internal/archdetect/firmware.go:3-12]().

Sources: `internal/archdetect/firmware.go:1-212`

---

# Page: APK/JADX Pipeline & Upload

# APK/JADX Pipeline & Upload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/upload_test.go](internal/api/upload_test.go)
- [internal/jadx/jadx.go](internal/jadx/jadx.go)
- [internal/jadx/jadx_test.go](internal/jadx/jadx_test.go)
- [internal/tui/apk.go](internal/tui/apk.go)
- [internal/tui/decompile_apk_test.go](internal/tui/decompile_apk_test.go)
- [internal/tui/upload_test.go](internal/tui/upload_test.go)

</details>



## Purpose and Scope

This page details BINNY’s local Android package analysis pipeline, covering Android package identification, containerized JADX decompilation via the `jadx-worker` image, local store caching, and cloud upload integration with OpenAPK. BINNY allows operators to analyze `.apk`, `.xapk`, and `.apks` files locally using the same container infrastructure and tree layout as the OpenAPK CLI, minimizing backend dependency during the investigation phase [internal/jadx/jadx.go:1-11](), [internal/tui/apk.go:20-25]().

Sources: `internal/jadx/jadx.go:1-11()`, `internal/tui/apk.go:20-25()`

---

## Android Package Detection

Before initiating decompilation or routing to analysis engines, BINNY verifies whether a target file represents an Android application package (`.apk`, `.xapk`, `.apks`, or a binary container containing an Android manifest and DEX bytecode). This is handled via extension checking and ZIP/archive inspection (`isAndroidPackage`) [internal/tui/decompile_apk_test.go:32-53]() to look for internal markers such as `AndroidManifest.xml` or `classes.dex` [internal/tui/decompile_apk_test.go:35-35]().

Sources: `internal/tui/decompile_apk_test.go:32-53()`

---

## JADX Decompilation Pipeline

Once an Android package is identified, BINNY runs decompilation locally using a containerized worker instance [internal/jadx/jadx.go:1-11]().

### Worker Image and Execution

The worker relies on the Docker tag specified by `DefaultImage` (`openapk/jadx-worker:bundled-2`) [internal/jadx/jadx.go:31-31]() or overridden via the `OPENAPK_JADX_IMAGE` environment variable [internal/jadx/jadx.go:36-43](). 

The `jadx.Decompile` function coordinates the lifecycle:
1. Ensures the worker image is present locally via `worker.EnsureImage` [internal/jadx/jadx.go:52-52]().
2. Starts the container using `worker.Start` [internal/jadx/jadx.go:55-55]().
3. Waits for container health status using `c.WaitHealthy` [internal/jadx/jadx.go:60-60]().
4. Streams the APK via a multipart HTTP `POST` request to `/decompile` (`jadx.postAPK`) [internal/jadx/jadx.go:65-65](), [internal/jadx/jadx.go:74-97]().
5. Receives a gzipped tarball (`.tar.gz`) containing the decompiled Java source tree (`sources/`) and decoded resources (`resources/`) [internal/jadx/jadx.go:6-10](), [internal/jadx/jadx.go:112-126]().

```mermaid
graph TD
    A["DecompileInvocation"] --> B["jadx.Decompile"]
    B --> C["worker.EnsureImage"]
    B --> D["worker.Start"]
    D --> E["Container.WaitHealthy"]
    E --> F["jadx.postAPK"]
    F --> G["MultipartPOST/decompile"]
    G --> H["TarGzStreamResponse"]

    Sources: internal/jadx/jadx.go:45-70(), internal/jadx/jadx.go:74-127()
```

### Security Hardening & Safe Extraction

Because the tarball returned by the worker contains files processed from untrusted APKs, `jadx.Extract` performs strict path sanitization to prevent path traversal vulnerabilities (such as ZIP slips or relative `../` escapes) and rejects symbolic links [internal/jadx/jadx.go:129-133]() [internal/jadx/jadx_test.go:66-82](). Every member entry name is cleaned, checked against absolute root directories, and limited strictly to regular files and directories [internal/jadx/jadx.go:154-195]().

Sources: `internal/jadx/jadx.go:129-196()`, `internal/jadx/jadx_test.go:66-82()`

---

## TUI APK Flow & Store Integration

Within the Terminal UI (TUI), the local APK workflow is managed through `decompileAPKLocally` [internal/tui/apk.go:32-82]() and tested via `TestDecompileLocallyRoutesAPKToJADX` [internal/tui/decompile_apk_test.go:79-108]().

### Caching and Store Lookups

1. **Hashing**: The target file is hashed using SHA-256 (`sha256FileTUI`) [internal/tui/apk.go:34-35]().
2. **Store Hit Check**: If `store.HasTree(sha)` evaluates to true and local metadata exists (`store.Load`), BINNY re-attaches the project instantly without re-running JADX [internal/tui/apk.go:39-45](), [internal/tui/decompile_apk_test.go:104-107]().
3. **Decompilation and Extraction**: If no cache hit occurs, `runJADX` executes, and the resulting tarball is extracted into the local project source directory (`store.SrcDir`) [internal/tui/apk.go:47-67]().
4. **Metadata Persistence**: Package metadata—including package names extracted from `AndroidManifest.xml` via `apkPackageName`—is saved through `store.SaveMeta` [internal/tui/apk.go:69-81]().

```mermaid
graph TD
    A["decompileAPKLocally"] --> B["sha256FileTUI"]
    B --> C{store.HasTree}
    C -- "Yes" --> D["store.Load (Store Hit)"]
    C -- "No" --> E["store.TreeTarball"]
    E --> F["jadx.Decompile"]
    F --> G["jadx.Extract"]
    G --> H["apkPackageName"]
    H --> I["store.SaveMeta"]

    Sources: internal/tui/apk.go:32-82()
```

---

## OpenAPK Upload Workflow

Once an APK is analyzed locally, operators can upload the project to OpenAPK via the `/upload` command (`Model.cmdUpload`) [internal/tui/apk.go:115-168](). This converts the local analysis into a backend OpenAPK project using the previously generated JADX tarball, avoiding a redundant server-side decompile pass [internal/jadx/jadx.go:6-10](), [internal/tui/apk.go:20-25]().

### API Payload Layout

The upload client (`api.Client.UploadAPKProject`) sends a multipart request to `/api/projects` matching the exact schema required by the backend's cloud-decompile bypass gate [internal/api/upload_test.go:19-21](), [internal/api/upload_test.go:30-47]() with the following form fields:
* `kind`: Set to `APK` [internal/api/upload_test.go:57-57]()
* `file`: The original APK file bytes [internal/api/upload_test.go:57-57]()
* `decompiledTree`: The local JADX tarball (`decompiled-tree.tar.gz`) [internal/api/upload_test.go:57-57]()

### Ingestion Polling (`waitReady`)

After uploading, BINNY polls the project status via `waitReady` until ingestion completes (`READY`) or fails (`FAILED`) within the `uploadReadyTimeout` window (15 minutes) [internal/tui/apk.go:165-192](), [internal/tui/upload_test.go:34-45]().

Sources: `internal/api/upload_test.go:22-63()`, `internal/tui/apk.go:115-192()`, `internal/tui/upload_test.go:34-45()`

---

# Page: Docker Workers & Sandbox

# Docker Workers & Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/sandbox/sandbox.go](internal/sandbox/sandbox.go)
- [internal/worker/imagefetch.go](internal/worker/imagefetch.go)
- [internal/worker/worker.go](internal/worker/worker.go)

</details>



This page details BINNY's local container orchestration subsystem. It covers worker image resolution, caching mechanisms, container health polling, and the hardened execution sandbox utilized by active-extraction tools to safely interact with untrusted samples.

---

## 1. Worker Image Resolution & Caching (`internal/worker`)

BINNY relies on isolated Docker containers for heavy processing tasks such as decompilation (e.g., Ghidra and JADX workers). Before starting a worker, BINNY ensures the required Docker image is available locally. 

The image resolution pipeline (`EnsureImage`) mirrors the OpenBin CLI specification:
1. Verifies that the Docker daemon is active and responsive (`dockerPreflight`).
2. Checks if the image is already present in the local Docker daemon (`dockerImageExists`).
3. Searches for a bundled or cached tarball in shared locations, notably `$XDG_DATA_HOME/openbin/`.
4. Falls back to downloading the release asset from GitHub (`downloadWorkerImage`) using a temporary `.part` file suffix to prevent partial write corruption.

```mermaid
graph TD
    A["Start EnsureImage"] --> B{"dockerPreflight() ok?"}
    B -- No --> C["Return Daemon Error"]
    B -- Yes --> D{"dockerImageExists()?"}
    D -- Yes --> E["Image Ready"]
    D -- No --> F{"findBundledImageTarball()?"}
    F -- Yes --> G["loadImageTarball()"]
    F -- No --> H["downloadWorkerImage()"]
    H --> G
    G --> E

    classDef default stroke:#000,fill:none;
```
*Figure 1: Worker image acquisition and loading flow within `internal/worker/worker.go` and `internal/worker/imagefetch.go`.*

Sources: `internal/worker/worker.go:32-56` [internal/worker/worker.go:32-56](), `internal/worker/imagefetch.go:27-64` [internal/worker/imagefetch.go:27-64]()

---

## 2. Worker Container Orchestration

Once the worker image is verified, BINNY orchestrates container execution via `Start` and manages its lifecycle through HTTP health checking and log capturing.

* **Port Binding:** `Start` allocates a free loopback port (`findFreePort`) and maps it to container port `8000` on `127.0.0.1`.
* **Health Polling:** `WaitHealthy` periodically queries the `/health` endpoint up to a given timeout, ensuring the worker application is fully booted.
* **Post-Mortem Logging:** If a worker fails or crashes, `LogTail` fetches the last 25 lines of container logs via `docker logs` to surface diagnostics inside BINNY's fullscreen TUI without corrupting the display buffer.

```mermaid
sequenceDiagram
    participant BINNY as "BINNY TUI Engine"
    participant W as "internal/worker/Container"
    participant Docker as "Docker Daemon"

    BINNY->>W: Start(image, name)
    W->>Docker: docker run -d -p 127.0.0.1:port:8000 image
    Docker-->>W: Container ID
    W->>BINNY: *Container instance
    
    loop Health Check Loop
        BINNY->>W: WaitHealthy(ctx, timeout)
        W->>Docker: HTTP GET http://127.0.0.1:port/health
        Docker-->>W: 200 OK
    end
    
    Note over BINNY,W: Worker operational on loopback
    
    BINNY->>W: Stop()
    W->>Docker: docker stop & docker rm
```
*Figure 2: Container lifecycle management connecting `internal/worker` logic to Docker commands.*

Sources: `internal/worker/worker.go:59-131` [internal/worker/worker.go:59-131]()

---

## 3. Sandbox Hardening & Security Architecture (`internal/sandbox`)

When executing active-extraction tools (such as binwalk, radare2 scripts, or python utility scripts on untrusted binaries), BINNY isolates execution using the hardened container image `openbin/binny-extract:3`. 

BINNY enforces a **STATIC** tier execution model by default: the sample is treated strictly as read-only data and is never executed directly by the host or container runtime.

To mitigate container escape risks and handle potentially malformed or malicious inputs, `Run` applies strict security flags:
* `--network none`: Disables all network interfaces inside the sandbox.
* `--read-only`: Mounts the container's root filesystem as read-only.
* `--user 65534:65534`: Drops root privileges, executing commands as the unprivileged `nobody` user.
* `--security-opt no-new-privileges`: Prevents processes from gaining additional privileges via `setuid` or `setgid` binaries.
* `--cap-drop ALL`: Strips all Linux kernel capabilities.
* Resource Constraints: Hard limits are imposed on PIDs (`--pids-limit 512`), memory (`--memory 2g`), and CPU cores (`--cpus 2`).

Sources: `internal/sandbox/sandbox.go:36-48` [internal/sandbox/sandbox.go:36-48](), `internal/sandbox/sandbox.go:145-191` [internal/sandbox/sandbox.go:145-191]()

---

## 4. Workspace Management & Data Flow (`/work` & `/sample`)

Data exchange between the host environment and the hardened sandbox is strictly mediated through two mount points:

1. **`/sample` (Read-Only):** The target binary or firmware image is bind-mounted read-only at `/sample`.
2. **`/work` (Read-Write Workspace):** A persistent host directory (or ephemeral temporary directory if `workDir` is empty) is bind-mounted read-write at `/work`. Extracted configurations and carved filesystems written to `/work` survive across analysis sessions.

Path traversal protections are implemented via `resolve`, ensuring that workspace-relative paths cannot escape the designated host workspace directory.

```mermaid
graph LR
    HostWork["Host Workdir (~/.local/share/binny/workspaces/...)"] -->|"-v hostWork:/work:rw"| SandboxWork["/work (Read-Write)"]
    HostSample["Host Sample Path"] -->|"-v samplePath:/sample:ro"| SandboxSample["/sample (Read-Only)"]
    
    SandboxWork --> ContainerExec["/bin/sh -c cmd"]
    SandboxSample --> ContainerExec

    classDef default stroke:#000,fill:none;
```
*Figure 3: Sandbox bind-mount architecture configured by `internal/sandbox/Sandbox.Run`.*

Sources: `internal/sandbox/sandbox.go:49-131` [internal/sandbox/sandbox.go:49-131](), `internal/sandbox/sandbox.go:145-191` [internal/sandbox/sandbox.go:145-191]()

---

# Page: Local Analysis Store

# Local Analysis Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



The local analysis store (`internal/store/store.go`) is BINNY's persistence layer for decompiled binary analyses and Android APK JADX source trees. By caching analysis payloads locally under the user's data directory, repeat sessions avoid redundant decompilation runs and eliminate backend CloudFront or AWS API costs after the initial parse. It manages local sample metadata, gzipped worker payloads, extracted source trees, and a read-through remote cache for backend projects.

---

## Directory Layout

The store resides under `$XDG_DATA_HOME/binny/` (defaulting to `~/.local/share/binny/`). The structural layout separates local binary analyses, APK decompilation trees, remote backend project caches, and persistent workspaces:

```
~/.local/share/binny/
├── analyses/
│   ├── <sha256>/
│   │   ├── analysis.json.gz   # Raw worker JSON, gzipped (Binary / Ghidra)
│   │   ├── tree.tar.gz        # JADX output tarball as returned by worker (APK)
│   │   ├── src/               # Extracted JADX source tree (APK)
│   │   ├── meta.json          # Sample metadata (Meta struct)
│   │   └── report.md          # Local project save target (/save command)
│   ├── remote/
│   │   └── <projectID>.json.gz # Read-through cache of backend analysis blobs
│   └── remote-trees/
│       └── <projectID>/       # Cached source tree of a backend APK project
└── workspaces/
    └── <name>/                # Persistent extraction workspaces
```

Sources: `[internal/store/store.go:1-15]()`

---

## Metadata and Data Structures

Locally processed samples are tracked using the `Meta` structure, which captures identification hashes, processor architectures, format indicators, and APK-specific fields like package names and project IDs `[internal/store/store.go:30-44]()`.

```go
type Meta struct {
	Sha256     string `json:"sha256"`
	Kind       string `json:"kind,omitempty"` // "APK" for a JADX tree; "" = BIN (Ghidra analysis)
	Name       string `json:"name"`
	SamplePath string `json:"samplePath"`
	SizeBytes  int64  `json:"sizeBytes"`
	Language   string `json:"language,omitempty"`  // Ghidra language ID the worker reported
	Format     string `json:"format,omitempty"`    // executable format the worker reported
	Processor  string `json:"processor,omitempty"` // forced processor, if any
	CreatedAt  string `json:"createdAt"`

	PackageName string `json:"packageName,omitempty"` // APK: manifest package
	ProjectID   string `json:"projectId,omitempty"`   // APK: OpenAPK project after /upload
}
```

Constants defined in the package include `KindAPK` (`"APK"`) and `LocalIDPrefix` (`"local:"`) `[internal/store/store.go:46-50]()`.

Sources: `[internal/store/store.go:30-50]()`

---

## Local Project Synthesis & Identifiers

When working with local binaries, BINNY synthesizes project identifiers using the first 12 characters of the sample's SHA-256 hash prefixed by `local:` `[internal/store/store.go:49-58]`:

```go
// LocalID renders the synthetic project id for a sample hash.
func LocalID(sha string) string {
	if len(sha) > 12 {
		sha = sha[:12]
	}
	return LocalIDPrefix + sha
}
```

The store provides functions to verify existence (`Has`, `HasTree`), load metadata (`Load`), retrieve gzipped blobs (`Blob`), list all local analyses (`List`), and locate the Markdown report save target (`ReportPath`) `[internal/store/store.go:124-220]()`.

Sources: `[internal/store/store.go:49-58]`, `[internal/store/store.go:124-220]()`

---

## Architecture to Code Mapping: Local Store Workflow

The following diagram illustrates how the store handles persistence operations, bridging user commands (like session startup or file ingestion) to the underlying store functions in `internal/store/store.go`.

```mermaid
graph TD
    sub5["UserCommand"] -->|"/load sample"| sub6["store.Load"]
    sub1["WorkerOutput"] -->|SaveBinary| sub2["store.Save"]
    sub1 -->|SaveAPK| sub3["store.SaveMeta"]
    sub2 -->|CompressJSON| sub4["analysis.json.gz"]
    sub3 -->|WriteMeta| sub7["meta.json"]
    sub6 -->|ReadMetadata| sub7
    sub2 -->|WriteMeta| sub7
    
    sub8["LocalExecution"] -->|ComputeHash| sub9["Sha256String"]
    sub9 -->|GenerateSyntheticID| sub10["store.LocalID"]
```
Sources: `[internal/store/store.go:80-120]`, `[internal/store/store.go:170-185]()`

---

## Data Flow: Read-Through Cache and Remote Integration

In addition to local binary analysis stores, the package handles remote read-through caching under `analyses/remote/` and `analyses/remote-trees/` for backend-fetched projects and APK source trees `[internal/store/store.go:11-13]()`.

```mermaid
graph TD
    sub1["BackendAPI"] -->|"FetchProjectBlob"| sub2["store.RemoteBlob"]
    sub2 -->|"CacheMiss"| sub3["HTTPGET"]
    sub3 -->|"StoreBytes"| sub4["store.SaveRemote"]
    sub4 -->|"PersistGz"| sub5["analyses/remote/projectID.json.gz"]
    sub2 -->|"CacheHit"| sub6["ReturnCachedBlob"]
```
Sources: `[internal/store/store.go:11-13]`, `[internal/store/store_test.go:48-66]()`

---

# Page: Analysis Tools Layer

# Analysis Tools Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/read.go](internal/tools/read.go)
- [internal/tools/tools.go](internal/tools/tools.go)

</details>



The Analysis Tools Layer bridges the agent loop and the binary or source analysis assets (either local stores or OpenBIN backend endpoints) [internal/tools/tools.go:1-10](). It exposes deterministic read and search functions that the LLM model can invoke via tool calls [internal/tools/tools.go:21-29](). The layer handles input parsing, sample switching, caching, and output restriction to prevent context window saturation [internal/tools/read.go:16-24]().

---

## Toolbox and State Management

The central orchestrator for read operations is the `Toolbox` struct, defined in `internal/tools/read.go` [internal/tools/read.go:34-56](). The `Toolbox` maintains references to the active backend client (`api.Client`) and project (`api.Project`), alongside lazily loaded binary analysis blobs and file trees [internal/tools/read.go:34-56](). 

Output size is strictly controlled via package-level constants to ensure tool outputs remain concise summaries rather than massive data dumps [internal/tools/read.go:16-24]():
- `maxListItems = 200` [internal/tools/read.go:20]()
- `maxSearchHits = 60` [internal/tools/read.go:21]()
- `maxDecompChars = 12000` [internal/tools/read.go:22]()
- `maxFileChars = 20000` [internal/tools/read.go:23]()

`Toolbox` manages sample selection via `SwitchSample` and `ResolveSample`, allowing the agent to analyze extra samples attached to a project [internal/tools/read.go:72-190]().

```mermaid
graph TD
    A["LLM Tool Request"] --> B["Registry.Run internal/tools/tools.go:75-85"]
    B --> C["Tool.Handler internal/tools/read.go"]
    C --> D["Toolbox.analysisBlob internal/tools/read.go:113-158"]
    D --> E{"Project Kind"}
    E -->|KindBIN| F["store.Blob / store.RemoteBlob"]
    E -->|Other| G["File / Source Tree Access"]

    classDef default font-family:monospace;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping tool requests to `Toolbox` and `Registry` execution paths.*

Sources: `internal/tools/read.go:16-158`, `internal/tools/tools.go:75-85`

---

## Tool Registry and Execution Flow

Tools are registered in an ordered, name-addressed `Registry` structure implemented in `internal/tools/tools.go` [internal/tools/tools.go:31-35](). Each `Tool` pairs an LLM-facing definition (`llm.Tool`) containing its JSON schema with a Go execution `Handler` [internal/tools/tools.go:25-29](). 

The `Registry.Run` method executes tool handlers safely, catching execution errors and formatting them as tool result strings rather than crashing the session [internal/tools/tools.go:75-85](). Helper functions such as `Obj`, `StrProp`, and `ArrProp` simplify schema construction for agent-facing parameters [internal/tools/tools.go:90-114]().

```mermaid
graph TD
    A["json.RawMessage input"] --> B["Registry.Run internal/tools/tools.go:75-85"]
    B --> C["Lookup in byName map"]
    C --> D["Handler execution"]
    D --> E{"Error Occurred?"}
    E -->|Yes| F["Return formatted error string isError=true"]
    E -->|No| G["Return output string isError=false"]

    classDef default font-family:monospace;
```
*Diagram 2: Tool execution flow and error recovery within `Registry`.*

Sources: `internal/tools/tools.go:31-85`, `internal/tools/tools.go:90-114`

---

## Child Pages & Detailed Topics

For deeper technical details on specific tool subsets and performance mechanisms, refer to the following child pages:

- [Binary Read & Reachability Tools](#5.1) — Explores functions, decompiled code fetching, string searches, imports/exports, symbol tables, sample switching, and reachability validation.
- [Android & Source Tools](#5.2) — Covers manifest parsing, exported component enumeration, code searching, source tree fetching, and local source access.
- [Tool Result Caching](#5.3) — Details cache key structures, read-through caching layers, and the reuse of expensive analysis outputs across agent steps.

Sources: `internal/tools/read.go:34-110`, `internal/tools/tools.go:25-85`

---

# Page: Binary Read & Reachability Tools

# Binary Read & Reachability Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/reachability_test.go](internal/tools/reachability_test.go)
- [internal/tools/read.go](internal/tools/read.go)
- [internal/tools/read_test.go](internal/tools/read_test.go)
- [internal/tools/samples_test.go](internal/tools/samples_test.go)

</details>



### Purpose and Scope
This section details the implementation of deterministic read and search tooling provided to the LLM agent via the `Toolbox` abstraction (`internal/tools/read.go`). These utilities govern binary analysis blob retrieval, local-first project caching, sample switching, output size capping, address normalization, and call-graph reachability tracing.

---

### Toolbox Architecture & Data Flow

The `Toolbox` struct coordinates state across binary analysis sessions, holding references to the active API client, target project, binary analysis results, file trees, and progress callbacks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLMQuery["LLMToolCall"]
        SwitchReq["SwitchSampleRequest"]
    end

    subgraph "Code Entity Space"
        TB["Toolbox struct\ninternal/tools/read.go:34"]
        AB["analysisBlob()\ninternal/tools/read.go:113"]
        SS["SwitchSample()\ninternal/tools/read.go:82"]
        CK["cacheKey()\ninternal/tools/read.go:101"]
        Store["store.Blob()\ninternal/store"]
        API["api.Client\ninternal/api"]
    end

    LLMQuery --> TB
    SwitchReq --> SS
    TB --> AB
    AB --> CK
    CK -->|Local Project| Store
    CK -->|Remote Project| API
    SS --> AB

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `internal/tools/read.go:34-158`*

When an analysis tool executes, it retrieves the underlying binary structure through `analysisBlob()`. For local projects (`local:<sha12>`), data is loaded directly from the on-disk store via `store.Blob()`. For remote projects, a read-through disk cache is consulted, keyed by project ID and sample ID to prevent cross-sample contamination.

Sources: `internal/tools/read.go:34-56`, `internal/tools/read.go:113-158`

---

### Output Caps & Context Management

To prevent tool outputs from exhausting the model's context window, hard constraints limit list sizes, search hits, and character counts across returned data blobs.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `maxListItems` | `200` | Maximum items returned in symbol/function listings [internal/tools/read.go:20](). |
| `maxSearchHits` | `60` | Maximum search matches returned per query [internal/tools/read.go:21](). |
| `maxDecompChars` | `12000` | Maximum character length for a decompiled function body [internal/tools/read.go:22](). |
| `maxFileChars` | `20000` | Maximum character length for read source files [internal/tools/read.go:23](). |

Sources: `internal/tools/read.go:19-24`

---

### Sample Switching & Resolution

Projects can contain multiple auxiliary binary samples (such as unpacked payloads or DLLs). The toolbox facilitates swapping active analysis targets dynamically while ensuring safety checks are met.

* **Sample Validation**: `SwitchSample` verifies that target samples are in a `READY` state before loading their analysis blobs [internal/tools/read.go:82-85](). If loading fails, the toolbox rolls back to the previous active sample [internal/tools/read.go:91-96].
* **Resolution Logic**: `ResolveSample` maps queries (1-based index numbers, IDs, labels, or filename substrings) to specific `api.Sample` structs [internal/tools/read.go:164-200](). Queries resolving to `"primary"`, `"main"`, or `"0"` correctly map to `nil` (the primary binary) [internal/tools/read.go:166-169].
* **Cache Segregation**: `cacheKey()` constructs distinct cache identifiers (`<project>` for primary, `<project>:<sample>` for extra samples), ensuring isolated caching per sample [internal/tools/read.go:101-110].

Sources: `internal/tools/read.go:72-110`, `internal/tools/read.go:164-200`, `internal/samples_test.go:18-92`

---

### Reachability Tracing & Call Graphs

Reachability tools evaluate whether vulnerability sinks or specific functions can be reached from known entry points (such as exports or custom source lists) via the static call graph.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SinkQuery["VulnerabilitySinkQuery"]
        SourceList["CustomSourcesList"]
    end

    subgraph "Code Entity Space"
        TR["traceReachability()\ninternal/tools/reachability_test.go:28"]
        Ana["api.Analysis\ninternal/api"]
        Xrefs["api.Xrefs\ninternal/api"]
        Same["sameAddr()\ninternal/tools/read_test.go:21"]
        Hex["decodeHexPreview()\ninternal/tools/read_test.go:8"]
    end

    SinkQuery --> TR
    SourceList --> TR
    TR --> Ana
    Ana --> Xrefs
    TR --> Same
    TR --> Hex

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `internal/tools/reachability_test.go:10-78`, `internal/tools/read_test.go:1-43`*

* **Traversal & Depth Limits**: Reachability analysis performs graph traversal over callers and callees up to configured depth bounds, returning paths like `handle_request → parse → copy_field` [internal/tools/reachability_test.go:27-35].
* **Under-Approximation Caveat**: Because static analysis cannot completely resolve indirect function pointers or dynamic dispatch, negative results include explicit under-approximation warnings rather than serving as absolute proofs of safety [internal/tools/reachability_test.go:43-47].

Sources: `internal/tools/reachability_test.go:10-78`

---

### Address Matching & Hex Previews

Binary tools must reconcile formatting discrepancies between model queries and stored metadata, and render raw byte representations.

* **Address Normalization**: `sameAddr` handles formatting drifts such as bare hex strings (`00400a86`), prefixed forms (`0x00400a86`), case differences, and leading-zero discrepancies [internal/tools/read_test.go:21-43].
* **Hex Decoding**: `decodeHexPreview` parses space-separated hex byte streams emitted by analysis workers (including trailing truncation markers like `...`) into clean byte slices [internal/tools/read_test.go:8-19].

Sources: `internal/tools/read_test.go:1-43`

---

# Page: Android & Source Tools

# Android & Source Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/android.go](internal/tools/android.go)
- [internal/tools/android_test.go](internal/tools/android_test.go)
- [internal/tools/localsrc.go](internal/tools/localsrc.go)
- [internal/tools/localsrc_test.go](internal/tools/localsrc_test.go)
- [internal/tools/source.go](internal/tools/source.go)

</details>



## Purpose and Scope
This page details the implementation of Android-specific analysis tools and source tree management within BINNY (`internal/tools/android.go`, `internal/tools/localsrc.go`, and `internal/tools/source.go`). These tools provide models with high-level summaries and precise read/search capabilities over decompiled Android application packages (APKs) and source trees, whether hosted remotely via the OpenBin/OpenAPK backend or locally extracted on disk.

---

## 1. The `sourceTree` Abstraction & Source Resolution

BINNY decouples file and code inspection from the underlying storage medium through the `sourceTree` interface [internal/tools/source.go:15-22](). Depending on whether a project is a remote backend project or a locally decompiled APK, the toolbox resolves its source provider dynamically [internal/tools/source.go:46-78]().

```mermaid
graph TD
    A["Toolbox.source()"] --> B{"Project Type / IsLocal()"}
    B -->|Remote APK| C["remoteSource / cachedRemoteSource"]
    B -->|Remote Non-APK| D["remoteSource"]
    B -->|Local APK| E["localSource (disk via store.SrcDir)"]
    B -->|Local Binary| F["Error: No source tree"]
    
    C --> G["sourceTree Interface"]
    D --> G
    E --> G
```
*Sources: [internal/tools/source.go:15-78]*

The `sourceTree` interface standardizes operations across both backend APIs and local disk caches:
* `Tree()`: Returns the hierarchical file tree (`*api.FileNode`) [internal/tools/source.go:16]()
* `File(path string)`: Fetches file content with size capping and binary detection [internal/tools/source.go:17]()
* `Search(regex string, includeSdks bool, limit int)`: Performs regex search across code files [internal/tools/source.go:18]()
* `Manifest()`: Parses and returns `*api.Manifest` [internal/tools/source.go:19]()
* `Definitions(name string, includeSdks bool)`: Looks up class/method/field definitions [internal/tools/source.go:20]()
* `Usages(name, className string, includeSdks bool)`: Finds symbol usage references [internal/tools/source.go:21]()

---

## 2. Manifest Parsing, Triage, and Exported Components

For APK projects, `get_metadata` and `get_manifest` supply the agent with structural insights into the application's attack surface [internal/tools/android.go:109-176](). 

### Manifest Caching
The toolbox lazily loads and caches `AndroidManifest.xml` via `Toolbox.manifest()`, ensuring the file is parsed only once per session [internal/tools/android.go:73-90]().

```mermaid
graph TD
    A["Toolbox.manifest()"] --> B{"tb.manifestLoaded?"}
    B -->|Yes| C["Return cached tb.manifestData"]
    B -->|No| D["Call src.Manifest()"]
    D --> E["Store in tb.manifestData & set tb.manifestLoaded=true"]
    E --> F["Return Manifest"]
```
*Sources: [internal/tools/android.go:73-90]*

### Dangerous Permissions & Component Analysis
BINNY tracks high-signal permissions (`dangerousPermissions`) that map to spyware, RAT, stealer, or banker capabilities (e.g., `READ_SMS`, `RECORD_AUDIO`, `BIND_ACCESSIBILITY_SERVICE`) [internal/tools/android.go:45-71](). 

The `apkMetadata()` function aggregates package attributes, minimum/target SDK versions, application class definitions, launcher activities, requested permissions, and component counts (activities, services, receivers, providers) along with their exported status [internal/tools/android.go:111-155]().

---

## 3. SDK Filtering & Code Search

To prevent library code (such as AndroidX, Kotlin standard libraries, or Google Play Services) from overwhelming search results and context windows, BINNY maintains a list of library prefixes (`sdkPrefixes`) [internal/tools/android.go:19-31]().

```mermaid
graph LR
    A["File Path / Symbol Path"] --> B["isSdkPath()"]
    B --> C{"Matches sdkPrefixes?"}
    C -->|Yes| D["Skipped in Search / Symbols (unless include_sdks=true)"]
    C -->|No| E["Included in Analysis"]
```
*Sources: [internal/tools/android.go:19-41]*

Functions like `isSdkPath()` normalize paths by stripping slashes and `sources/` prefixes to verify if a file belongs to framework or third-party libraries [internal/tools/android.go:33-41]().

---

## 4. Local Source Access (`localSource`)

When running offline or analyzing a locally JADX-decompiled APK, `localSource` implements the `sourceTree` interface directly on disk (`internal/tools/localsrc.go`) [internal/tools/localsrc.go:24-42](). It replicates backend services to ensure identical tool behavior in offline modes.

### Key Local Source Mechanisms
* **Safe Path Resolution (`localSource.resolve`)**: Strips leading slashes, cleans paths using `filepath.Clean`, and verifies that the target remains strictly within the project root to prevent path traversal attacks [internal/tools/localsrc.go:102-110]().
* **Binary Detection (`looksBinary`)**: Inspects the first 8,000 bytes for null bytes (`\x00`) to categorize files as `binary` or `utf-8` [internal/tools/localsrc.go:146-151]().
* **Local Regex Search (`localSource.Search`)**: Walks regular files (skipping SDK paths unless explicitly requested), compiles RE2 case-insensitive regular expressions (`(?i)`), and returns structured `api.SearchHit` matches with truncated snippets [internal/tools/localsrc.go:156-221]().

```mermaid
graph TD
    A["localSource.Search()"] --> B["Compile RE2 Regex (?i) + pattern"]
    B --> C["eachFile() WalkDir"]
    C --> D{"Is SDK path & !includeSdks?"}
    D -->|Yes| C
    D -->|No| E["Read File Content"]
    E --> F{"looksBinary()?"}
    F -->|Yes| C
    F -->|No| G["Iterate lines & match regex"]
    G -->|Match found| H["Append api.SearchHit"]
    H --> I{"Hit limit reached?"}
    I -->|Yes| J["Return hits"]
    I -->|No| C
```
*Sources: [internal/tools/localsrc.go:156-213]*

---

## Summary of Source Tools

| Tool Name | Target Project Kind | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `get_metadata` | `KindAPK` | Summarizes package name, SDK versions, app class, launcher, dangerous permissions, and exported components. | [internal/tools/android.go:111-155]() |
| `get_manifest` | `KindAPK` | Retrieves full parsed `AndroidManifest.xml` with intent filters, permissions, and exported flags. | [internal/tools/android.go:157-176]() |
| `search` | `KindAPK` | Performs regex code search across decompiled source trees, honoring SDK inclusion flags. | [internal/tools/localsrc.go:191-213]() [internal/tools/source.go:34-36]() |
| `find_definition` | `KindAPK` | Locates class, method, or field declarations in the source tree. | [internal/tools/localsrc.go:223-228]() [internal/tools/source.go:38-40]() |
| `find_usages` | `KindAPK` | Finds symbol usage references across the codebase. | [internal/tools/source.go:41-43]() |

*Sources: [internal/tools/android.go:109-176], [internal/tools/localsrc.go:191-228], [internal/tools/source.go:30-43]*

---

# Page: Tool Result Caching

# Tool Result Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/cache.go](internal/tools/cache.go)
- [internal/tools/cache_test.go](internal/tools/cache_test.go)

</details>



## Purpose and Scope

The tool result caching subsystem in BINNY is designed to eliminate redundant network round-trips and expensive server-side operations during remote project investigations. Specifically, for backend Android application (`APK`) projects, the entire decompiled source tree is downloaded once from an S3 bucket via a presigned URL, cached locally on disk, and keyed using its bundle ETag or size. Once cached, all subsequent read, search, list, manifest, definition, and usage tool calls are served entirely from local disk storage at zero backend cost. 

This page details the implementation of local source caching, thread-safe prefetching, freshness validation, offline resilience, and dynamic rename substitution across analysis steps.

Sources: `internal/tools/cache.go:15-20`

---

## Architecture and Data Flow

When an agent initializes or switches to a remote APK project, the Terminal User Interface (TUI) or the first agent tool invocation triggers a source check. The subsystem interacts with the backend API client (`api.Client`) to retrieve bundle metadata, compares it against the local cache store, and either serves directly from disk or downloads and unpacks a fresh bundle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentFirstToolCall["Agent First Tool Call"]
        TUIBackgroundPrefetch["TUI Background Prefetch"]
    end

    subgraph "Code Entity Space"
        AgentFirstToolCall --> cachedRemoteSource["tools.cachedRemoteSource"]
        TUIBackgroundPrefetch --> PrefetchSourceTree["tools.PrefetchSourceTree"]
        
        PrefischSourceTree --> cachedRemoteSource
        cachedRemoteSource --> cacheMu["tools.cacheMu (sync.Mutex)"]
        
        cacheMu --> storeDir["store.RemoteTreeDir"]
        storeDir --> clientBundle["api.Client.SourceBundle"]
        
        clientBundle -->|ETag Match| ServeLocal["Serve from Local Disk"]
        clientBundle -->|ETag Mismatch or Missing| Download["tools.downloadBundle"]
        clientBundle -->|Backend Unreachable| OfflineCheck{"Cached Copy Exists?"}
        
        OfflineCheck -->|Yes| ServeLocal
        OfflineCheck -->|No| Error["Return Error"]
        
        Download --> dropTree["store.DropRemoteTree"]
        dropTree --> clientDownload["api.Client.Download"]
        clientDownload --> jadxExtract["jadx.Extract"]
        jadxExtract --> setETag["store.SetRemoteTreeETag"]
        setETag --> ServeLocal
        
        ServeLocal --> renamedSource["tools.renamedSource.File"]
        renamedSource --> AgentResponse["Return Result to Agent"]
    end
```

Sources: `internal/tools/cache.go:26-74, 85-107, 112-140`

---

## Core Caching Functions and Data Structures

### `cachedRemoteSource` and Freshness Verification
The core entry point for serving cached project files is `cachedRemoteSource`. It uses a package-level mutex (`cacheMu`) to prevent race conditions between the TUI background prefetch and the agent's initial tool execution [internal/tools/cache.go:26-30].

* **`cachedRemoteSource(client *api.Client, projectID string, logf func(string, ...any)) (sourceTree, error)`**: Defined in [internal/tools/cache.go:26-64](), this function retrieves the local target directory from `store.RemoteTreeDir` [internal/tools/cache.go:31], checks the stored ETag via `store.RemoteTreeETag` [internal/tools/cache.go:36], and queries the backend via `client.SourceBundle` [internal/tools/cache.go:38].
* **`PrefetchSourceTree(client *api.Client, projectID string, logf func(string, ...any)) error`**: Defined in [internal/tools/cache.go:71-74](), this wrapper invokes `cachedRemoteSource` immediately after project selection so the agent's first file read incurs zero blocking latency.
* **`bundleKey(b *api.SourceBundle) string`**: Defined in [internal/tools/cache.go:78-83](), this function computes a cache validation key, prioritizing `b.ETag` [internal/tools/cache.go:79] or falling back to a size descriptor (`size:N`) if the backend omits the ETag [internal/tools/cache.go:82].

```mermaid
graph TD
    subgraph "Code Entity Space"
        Entry["cachedRemoteSource"] --> Lock["cacheMu.Lock"]
        Lock --> GetDir["store.RemoteTreeDir"]
        GetDir --> GetETag["store.RemoteTreeETag"]
        GetETag --> FetchBundle["client.SourceBundle"]
        
        FetchBundle -->|Err != nil| CheckCacheExists{"Cached ETag != ''?"}
        CheckCacheExists -->|Yes| LogOffline["Log Backend Unreachable / Use Cache"]
        CheckCacheExists -->|No| ReturnErr["Return fmt.Errorf"]
        
        FetchBundle -->|Err == nil| MatchKey{"bundleKey == cached?"}
        MatchKey -->|Yes| LogCached["Log Source Tree Cached Locally"]
        MatchKey -->|No| DoDownload["downloadBundle"]
        
        LogOffline --> FetchRenames["client.Renames"]
        LogCached --> FetchRenames
        DoDownload --> FetchRenames
        FetchRenames --> NewRenamedSource["newRenamedSource"]
    end
```

Sources: `internal/tools/cache.go:26-83`

---

## Download, Extraction, and Fallback Handling

When a source bundle cache miss occurs or the project is re-ingested on the server (indicated by a modified ETag), `downloadBundle` executes the retrieval sequence [internal/tools/cache.go:85-107].

### Bundle Download and Unpacking Pipeline
1. **Purge Stale Tree**: Calls `store.DropRemoteTree(projectID)` to clear any partial or obsolete files [internal/tools/cache.go:86].
2. **Download Archive**: Streams the tarball via `client.Download(b.URL, tmp)` into a temporary file [internal/tools/cache.go:92].
3. **Extraction**: Unpacks the archive using `jadx.Extract(tmp, src)` into the local workspace [internal/tools/cache.go:97].
4. **ETag Persistence**: Records the new bundle key via `store.SetRemoteTreeETag(projectID, bundleKey(b))` [internal/tools/cache.go:102].

### Offline Resilience
If the backend becomes unreachable during the session freshness check (`err != nil`), `cachedRemoteSource` inspects whether a local ETag is already present (`cached != ""`) [internal/tools/cache.go:40]. If a local cache exists, the system bypasses the network failure, logs a warning, and continues serving reads from disk [internal/tools/cache.go:41].

Sources: `internal/tools/cache.go:85-107, internal/tools/cache_test.go:128-135`

---

## Rename Substitution Layer

To ensure that symbol renaming performed by analysts in the web platform or suggested by previous analysis steps are correctly reflected in cached file reads without querying the backend API on every read, `renamedSource` wraps the local source tree [internal/tools/cache.go:112-115].

* **`renamedSource`**: Struct containing a pointer to `localSource` and a slice of `renameRule` definitions [internal/tools/cache.go:112-115].
* **`renameRule`**: Encapsulates a precompiled regular expression (`re`) and a replacement string (`new`) [internal/tools/cache.go:117-120].
* **`newRenamedSource(l *localSource, renames map[string]string) *renamedSource`**: Compiles whole-word regex patterns (`\b` + `QuoteMeta` + `\b`) for all `APPLIED` renames [internal/tools/cache.go:122-128].
* **`File(path string) (*api.FileContent, error)`**: Overrides the base file read method to substitute applied renames into text contents dynamically [internal/tools/cache.go:130-139].

```mermaid
graph TD
    subgraph "Code Entity Space"
        ReadFileCall["renamedSource.File"] --> BaseRead["localSource.File"]
        BaseRead --> CheckStatus{"Error != nil || Binary || No Renames?"}
        CheckStatus -->|Yes| ReturnRaw["Return Raw FileContent"]
        CheckStatus -->|No| IterateRules["Iterate renames slice"]
        IterateRules --> RegexpReplace["rule.re.ReplaceAllLiteralString"]
        RegexpReplace --> ReturnModified["Return Modified FileContent"]
    end
```

Sources: `internal/tools/cache.go:112-140`

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/catalog.go](internal/llm/catalog.go)
- [internal/llm/provider.go](internal/llm/provider.go)
- [internal/llm/types.go](internal/llm/types.go)

</details>



This page provides a high-level overview of BINNY's provider-agnostic LLM layer. BINNY abstracts away individual vendor wire formats so that core analysis and agent loops interact with a single internal message representation, regardless of whether the underlying model is hosted on OpenAI, Anthropic, AWS Bedrock, or a local inference server (e.g., Ollama, LM Studio, vLLM). 

For detailed technical breakdowns, see the following child pages:
- [OpenAI-Compatible Providers](#6.1) — Chat Completions wire format, SSE streaming, tool-call accumulation, stop reason mapping, and local servers.
- [Anthropic & Bedrock Providers](#6.2) — Anthropic messages API, prompt caching, and AWS Bedrock ambient credentials.
- [Model Catalog, Endpoints & Retry](#6.3) — Model listing, default base URLs, and retry/backoff policies.

---

## 1. Provider Abstraction & Message Translation

The core design principle of BINNY's LLM layer is strict decoupling between the agent loop and provider wire protocols. Defined in `internal/llm/types.go`, the system communicates via normalized `Message`, `Block`, and `Tool` structures [internal/llm/types.go:56-72](). 

The `Provider` interface exposes a single `Stream` method [internal/llm/types.go:155-160]():

```go
type Provider interface {
	Name() string
	Stream(ctx context.Context, req Request, onText func(string)) (*Response, error)
}
```

The factory function `New()` in `internal/llm/provider.go` inspects the configuration kind and instantiates the appropriate adapter (`openAIProvider`, `anthropicProvider`, or `bedrockProvider`) [internal/llm/provider.go:14-33](). BYOK (Bring Your Own Key) credentials are dynamically resolved at runtime.

Title: Provider Abstraction and Request Flow
```mermaid
graph TD
    A["AgentEngineLoop"] -->|Calls Stream| B["ProviderInterface internal/llm/types.go:155"]
    B --> C["openAIProvider internal/llm/provider.go:21"]
    B --> D["anthropicProvider internal/llm/provider.go:27"]
    B --> E["bedrockProvider internal/llm/provider.go:29"]
    C -->|Translate| F["OpenAIWireFormat"]
    D -->|Translate| G["AnthropicWireFormat"]
    E -->|Translate| H["BedrockRuntimeAPI"]
```
Sources: [internal/llm/types.go:56-160](), [internal/llm/provider.go:14-33]()

---

## 2. Model Catalog & Live Discovery

To prevent hardcoded model allowlists from going stale, BINNY implements live model discovery mirroring backend catalogs [internal/llm/catalog.go:15-26](). 

The `ListModels` function queries the provider's standard `/models` endpoint using the user's BYOK key and caches responses for 30 minutes (`modelCacheTTL`) [internal/llm/catalog.go:27-68](). If a live discovery request fails or returns an empty list, the system gracefully falls back to the static configuration models without blocking initialization.

Title: Model Catalog Discovery and Cache Flow
```mermaid
graph TD
    A["UIModelPicker"] -->|Calls ListModels internal/llm/catalog.go:44| B{"IsBedrock?"}
    B -->|Yes| C["ReturnCuratedModels internal/llm/catalog.go:45"]
    B -->|No| D{"CheckCache internal/llm/catalog.go:54"}
    D -->|Hit| E["ReturnCachedModels internal/llm/catalog.go:56"]
    D -->|Miss| F["fetchModels internal/llm/catalog.go:72"]
    F -->|GET /models| G["ProviderAPI internal/llm/catalog.go:83"]
    G -->|Parse JSON| H["parseModelList internal/llm/catalog.go:117"]
```
Sources: [internal/llm/catalog.go:15-136]()

For details on model listing endpoints, default base URLs, and retry/backoff behavior, see [Model Catalog, Endpoints & Retry](#6.3).

---

## 3. Token Accounting & Usage

Budget enforcement and spend tracking rely on the normalized `Usage` structure returned with every completion response [internal/llm/types.go:86-91](). 

The `Usage` struct distinguishes between standard input tokens, output tokens, and prompt caching metrics (`CacheReadTokens` and `CacheCreationTokens`), allowing precise cost calculation for providers that support cached system prompts and prefixes [internal/llm/types.go:86-91]().

Sources: [internal/llm/types.go:86-91]()

For details on how token accounting integrates with agent spend caps and budget pauses, see [Agent Run Control in the TUI](#3.2) and [Model Catalog, Endpoints & Retry](#6.3).

---

# Page: OpenAI-Compatible Providers

# OpenAI-Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/endpoint_test.go](internal/llm/endpoint_test.go)
- [internal/llm/openai.go](internal/llm/openai.go)
- [internal/llm/openai_test.go](internal/llm/openai_test.go)
- [internal/llm/translate_test.go](internal/llm/translate_test.go)

</details>



This document details the technical implementation of the OpenAI-compatible provider adapter (`openAIProvider`) within the `binny` codebase. This adapter handles chat completions, Server-Sent Events (SSE) streaming, incremental tool-call accumulation, token usage tracking (including cache hits), stop reasons, and keyless local deployments (Ollama, LM Studio, vLLM).

---

## 1. Provider Architecture & Wire Format

The `openAIProvider` struct implements the provider abstraction layer and targets the OpenAI Chat Completions wire protocol [internal/llm/openai.go:17-22](). Because services like DeepSeek, Qwen (DashScope compatibility layer), Kimi (Moonshot), and Gemini's OpenAI-compatible endpoint share this wire format, they are supported entirely through configuration (base URL and API key) with zero adapter branching code [internal/llm/openai.go:13-16]().

Requests are structured via the `oaiReq` type, which maps conversation history, system instructions, tools, and stream options into JSON payloads [internal/llm/openai.go:28-35]().

```mermaid
graph TD
    A["AgentRequest"] -->|invokes| B["openAIProvider.Stream"]
    B -->|builds payload| C["oaiReq"]
    C -->|translates messages| D["toOAIMessages"]
    C -->|translates tools| E["toOAITools"]
    B -->|transmits via| F["postSSE"]
    F -->|requests endpoint| G["/chat/completions"]
```
*Diagram 1: Natural Language to Code Entity Space mapping for outgoing OpenAI-compatible requests.*

Sources: `[internal/llm/openai.go:13-35]`, `[internal/llm/openai.go:115-145]()`

---

## 2. SSE Streaming & Chunk Parsing

The `Stream` method establishes an HTTP POST connection requesting `Accept: text/event-stream` [internal/llm/openai.go:115-145](). It reads responses line-by-line using a buffered scanner (`bufio.Scanner`) configured with an extended buffer size to accommodate large model outputs [internal/llm/openai.go:162-163]().

Each SSE frame prefixed with `data:` is unmarshaled into an `oaiStreamChunk` [internal/llm/openai.go:165-177](). When the chunk contains usage metadata (`ch.Usage`), the adapter computes token consumption, explicitly subtracting cached tokens from prompt tokens to align billing and context metrics with other model backends [internal/llm/openai.go:183-193]().

```mermaid
graph TD
    A["HTTPResponseBody"] -->|scanned by| B["bufio.Scanner"]
    B -->|parses line data| C["oaiStreamChunk"]
    C -->|extracts metrics| D["oaiUsage.cached"]
    C -->|streams content| E["onText_callback"]
    C -->|accumulates tool calls| F["oaiToolAcc"]
```
*Diagram 2: Data flow for SSE response processing and token tracking.*

Sources: `[internal/llm/openai.go:68-113]`, `[internal/llm/openai.go:154-216]()`

---

## 3. Tool-Call Accumulation

Because language models stream tool calls across multiple fragmented chunks, `parseOpenAISSE` maintains an index-keyed map (`byIndex`) of `oaiToolAcc` structures [internal/llm/openai.go:148-160](). 

As chunks arrive:
1. Tool identifiers (`tc.ID`) and function names (`tc.Function.Name`) are captured on first appearance [internal/llm/openai.go:204-216]().
2. Argument string fragments (`tc.Function.Arguments`) are appended to a `strings.Builder` inside the corresponding `oaiToolAcc` [internal/llm/openai.go:148-152]().
3. Upon stream completion, accumulated arguments and tool metadata are finalized into structured tool execution blocks.

Sources: `[internal/llm/openai.go:147-216]`, `[internal/llm/translate_test.go:10-21]()`

---

## 4. Token Accounting & Cache Hit Extraction

Compatible providers report cache statistics differently across their APIs. The `oaiUsage` struct unifies these variations by inspecting multiple fields [internal/llm/openai.go:94-102]():
- `PromptTokensDetails.CachedTokens` (OpenAI, Kimi, Qwen, Gemini)
- `PromptCacheHitTokens` (DeepSeek)
- Top-level `CachedTokens` (Fallback)

The helper method `cached()` normalizes these sources into a single integer, allowing binny to track cache read efficiency across disparate inference gateways [internal/llm/openai.go:104-113]().

Sources: `[internal/llm/openai.go:94-113]()`

---

## 5. Local Servers & Keyless Authentication

Local inference runtimes like Ollama, LM Studio, and vLLM do not require API keys. When a provider configuration specifies `Local: true` or omits an API key, `openAIProvider` bypasses setting the `Authorization` header during chat completion requests and `/models` discovery calls [internal/llm/endpoint_test.go:84-131]().

```go
if p.apiKey != "" { // a local server (Ollama, LM Studio) has no key to send
    headers["Authorization"] = "Bearer " + p.apiKey
}
```

If the `Local` flag is absent and no key is provided, provider initialization fails to prevent unauthorized remote requests [internal/llm/endpoint_test.go:127-130]().

Sources: `[internal/llm/openai.go:132-134]`, `[internal/llm/endpoint_test.go:84-131]()`

---

# Page: Anthropic & Bedrock Providers

# Anthropic & Bedrock Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/anthropic.go](internal/llm/anthropic.go)
- [internal/llm/bedrock.go](internal/llm/bedrock.go)
- [internal/llm/cache_test.go](internal/llm/cache_test.go)

</details>



This page details the implementation of the Anthropic Messages API adapter (`anthropicProvider`) and the AWS Bedrock provider stub (`bedrockProvider`) within BINNY's LLM provider layer [internal/llm/anthropic.go:13-24](), [internal/llm/bedrock.go:8-25](). It covers direct wire schema normalization, the mechanics of Anthropic prompt caching for long-running agent loops, and the current build status of AWS Bedrock ambient credential integration.

---

## 1. Anthropic Messages API Provider (`anthropicProvider`)

BINNY implements a direct raw HTTP adapter for the Anthropic Messages API rather than utilizing the `anthropic-sdk-go` package [internal/llm/anthropic.go:13-16](). This avoids typed unions that conflict with BINNY's multi-provider normalization layer and eliminates Go version dependencies [internal/llm/anthropic.go:14-16]().

The core adapter is defined by the `anthropicProvider` struct, which holds the client configuration and underlying HTTP client [internal/llm/anthropic.go:19-24]().

```go
type anthropicProvider struct {
	id      string
	baseURL string
	apiKey  string
	http    *http.Client
}
```

Wire types mirror the Anthropic Messages API specification, supporting text blocks, tool use, and tool results [internal/llm/anthropic.go:30-77](). The `Stream` function dispatches HTTP POST requests with Server-Sent Events (SSE) accepted [internal/llm/anthropic.go:116-139](). Incoming SSE frames are processed by `parseAnthropicSSE`, accumulating content blocks, token usage, and stop reasons [internal/llm/anthropic.go:180-206]().

### Diagram: Anthropic Request-Response Flow
This diagram maps conceptual conversation operations in natural language space to their respective code entities in `internal/llm/anthropic.go`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["AgentConversationTurn"] --> B["SystemPromptAndTools"]
        B --> C["StreamingResponseChunks"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["Request struct"] --> E["buildAntReq"]
        E --> F["anthropicProvider.Stream"]
        F --> G["parseAnthropicSSE"]
        G --> H["Response struct"]
    end

    A --> D
    B --> E
    C --> F
    F --> G
    G --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [internal/llm/anthropic.go:13-24](), [internal/llm/anthropic.go:79-114](), [internal/llm/anthropic.go:116-139](), [internal/llm/anthropic.go:180-206]()

Sources: [internal/llm/anthropic.go:1-206]()

---

## 2. Prompt Caching Architecture

To prevent long agent execution loops from re-billing growing conversation histories at full price, `buildAntReq` strategically places ephemeral prompt-cache breakpoints (`antCacheControl`) [internal/llm/anthropic.go:79-114](). Anthropic permits up to four ephemeral breakpoints per request; BINNY utilizes three stable prefix breakpoints [internal/llm/anthropic.go:79-87](), [internal/llm/cache_test.go:62-97]:

1. **System Prompt**: Placed on the system instruction block (`internal/llm/anthropic.go:99-104`).
2. **Tool List**: Placed on the final tool definition in the list (`internal/llm/anthropic.go:105-107`).
3. **Conversation History**: Placed on the final content block of the last message (`internal/llm/anthropic.go:108-112`).

By structuring the prefix this way, each turn's unchanged history serves as a cache read (~0.1x cost), drastically reducing token expenditure across multi-step reverse engineering sessions [internal/llm/anthropic.go:85-90]().

### Diagram: Prompt Caching Breakpoint Placement
This diagram links the prompt caching architecture to the corresponding data structures in `internal/llm/anthropic.go` and validation tests in `internal/llm/cache_test.go`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        I["SystemPrompt"] --> J["ToolDefinitions"]
        J --> K["ConversationHistoryMessages"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        I --> L["antSysBlock with CacheControl"]
        J --> M["antTool with CacheControl"]
        K --> N["antBlock with CacheControl"]
        L --> O["buildAntReq"]
        M --> O
        N --> O
        O --> P["TestBuildAntReqCacheBreakpoints"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [internal/llm/anthropic.go:79-114](), [internal/llm/cache_test.go:62-98]()

Sources: [internal/llm/anthropic.go:79-114](), [internal/llm/cache_test.go:62-128]()

---

## 3. AWS Bedrock Provider (`bedrockProvider`)

The AWS Bedrock adapter (`bedrockProvider`) is registered in the model catalog so that runtime model switching commands (e.g., `/model`) recognize Bedrock identifiers [internal/llm/bedrock.go:8-10](). However, it is currently implemented as a placeholder [internal/llm/bedrock.go:8-33]():

```go
type bedrockProvider struct {
	id     string
	region string
}
```

### Design Constraints and Rationale
* **SigV4 and SDK Dependencies**: The AWS Bedrock Converse API requires SigV4 request signing via `aws-sdk-go-v2`. The required `bedrockruntime` module mandates a newer Go runtime version than BINNY currently targets [internal/llm/bedrock.go:11-14]().
* **Ambient Credentials (BYOK)**: Bedrock relies on the end user's ambient AWS credentials or profile configuration. Executing and testing this integration requires a live AWS account, so it is intentionally deferred behind a explicit error rather than shipping untested code [internal/llm/bedrock.go:15-18]().

When invoked, `bedrockProvider.Stream` returns a descriptive error guiding users to select an alternative provider [internal/llm/bedrock.go:29-33]().

Sources: [internal/llm/bedrock.go:1-33]()

---

# Page: Model Catalog, Endpoints & Retry

# Model Catalog, Endpoints & Retry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/catalog.go](internal/llm/catalog.go)
- [internal/llm/catalog_test.go](internal/llm/catalog_test.go)
- [internal/llm/retry.go](internal/llm/retry.go)
- [internal/llm/retry_test.go](internal/llm/retry_test.go)

</details>



## Purpose and Scope
This page details the model catalog discovery mechanisms, live provider endpoint querying, and robust transient error retry/backoff logic within the `binny` LLM provider layer (`internal/llm`). By moving away from hardcoded model lists, `binny` dynamically queries provider endpoints while retaining fallback options and graceful error mitigation for rate limits and server overload.

Sources: [internal/llm/catalog.go:15-26](), [internal/llm/retry.go:13-20]()

---

## Live Model Catalog & Discovery

To prevent shipping a static model allowlist that quickly becomes outdated, `binny` implements live model discovery mirroring backend catalogs [internal/llm/catalog.go:15-19]. 

### Caching and Lookup Flow
The function `ListModels` manages model retrieval for a given provider configuration [internal/llm/catalog.go:44-68]. It checks an in-memory thread-safe cache (`modelCache`) keyed by provider kind, base URL, and API key (`cacheKey`) [internal/llm/catalog.go:34-37, 52-58, 70]. 

If the cached entry is fresh (within `modelCacheTTL` of 30 minutes), it returns the cached list [internal/llm/catalog.go:27, 54-57]. Otherwise, it attempts a live fetch [internal/llm/catalog.go:60]. If the live fetch fails or returns an empty list, it gracefully falls back to the static models defined in the provider configuration and avoids caching empty results [internal/llm/catalog.go:61-63].

```mermaid
graph TD
    Start["ListModels(ctx, p)"] --> CheckBedrock{"p.Kind == KindBedrock?"}
    CheckBedrock -- "Yes" --> ReturnStatic["Return p.Models, false"]
    CheckBedrock -- "No" --> CheckKey{"p.Key() == '' && !p.Keyless()?"}
    CheckKey -- "Yes" --> ReturnStatic
    CheckKey -- "No" --> CheckCache["Check modelCache for cacheKey(p)"]
    
    CheckCache --> CacheHit{"Cache valid & < 30m?"}
    CacheHit -- "Yes" --> ReturnCached["Return c.models, true"]
    CacheHit -- "No" --> FetchLive["fetchModels(ctx, p)"]
    
    FetchLive --> FetchSuccess{"len(models) > 0?"}
    FetchSuccess -- "Yes" --> UpdateCache["Store in modelCache"]
    UpdateCache --> ReturnLive["Return models, true"]
    FetchSuccess -- "No" --> ReturnFallback["Fall back to p.Models, false"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: `ListModels` execution flow demonstrating fallback and caching behavior.*

Sources: [internal/llm/catalog.go:27-70]()

### Endpoint Querying & Response Parsing
The `fetchModels` function executes an HTTP `GET` request with a strict 15-second context timeout [internal/llm/catalog.go:72-74]. Endpoint routing varies by provider type [internal/llm/catalog.go:78-86]:
- **Anthropic**: Queries `[BaseURL]/v1/models` with headers `x-api-key` and `anthropic-version: 2023-06-01` [internal/llm/catalog.go:80-81, 91-93].
- **OpenAI-Compatible**: Queries `[BaseURL]/models` with an `Authorization: Bearer <key>` header [internal/llm/catalog.go:82-83, 95-97].

Response bodies are limited to 1 MB via `io.LimitReader` and passed to `parseModelList` [internal/llm/catalog.go:108-112]. The parser decodes the shared `{"data":[{"id":...}]}` structure, deduplicates model IDs, filters out empty strings, and returns a clean slice of model identifiers [internal/llm/catalog.go:115-136].

Sources: [internal/llm/catalog.go:72-136]()

---

## Transient Error Handling & Exponential Backoff

LLM provider outages, rate limits (`429`), and server overload conditions (`500`, `502`, `503`, `529`) frequently disrupt analysis runs [internal/llm/retry.go:13-14]. `binny` addresses this by wrapping streaming HTTP requests in a bounded retry and backoff mechanism [internal/llm/retry.go:40-73].

### The `postSSE` Execution Loop
`postSSE` issues a streaming `POST` request and inspects the initial HTTP status code before any Server-Sent Events (SSE) stream bytes [internal/llm/retry.go:15-16, 46-55]. 

- If the status is `200 OK` or a non-retryable error (e.g., `400 Bad Request`, `401 Unauthorized`), the response is returned immediately [internal/llm/retry.go:59-61].
- If the status is retryable, the response body is partially read to extract retry hints, the body is closed, the thread sleeps for the calculated backoff duration, and the request is re-attempted up to `maxAttempts` (6) [internal/llm/retry.go:63-72].

```mermaid
graph TD
    Start["postSSE(...)"] --> AttemptLoop["For attempt = 1 to maxAttempts"]
    AttemptLoop --> NewReq["Create HTTP POST Request with Body"]
    NewReq --> ClientDo["client.Do(req)"]
    ClientDo --> CheckStatus{"resp.StatusCode == 200 \n OR !retryableStatus \n OR attempt >= maxAttempts?"}
    
    CheckStatus -- "Yes" --> ReturnResp["Return resp, nil"]
    CheckStatus -- "No" --> ReadBody["Read error body (LimitReader 64KB)"]
    
    ReadBody --> CloseBody["resp.Body.Close()"]
    CloseBody --> CalcDelay["retryDelay(Header, Body, attempt)"]
    CalcDelay --> WaitCtx{"Select: \n ctx.Done() OR time.After(wait)"}
    
    WaitCtx -- "Context Cancelled" --> ReturnErr["Return nil, ctx.Err()"]
    WaitCtx -- "Timeout Elapsed" --> AttemptLoop

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: `postSSE` retry and backoff state machine.*

Sources: [internal/llm/retry.go:23-73]()

### Retryability and Delay Calculation
A status code is deemed retryable via `retryableStatus` if it matches `429`, `500`, `502`, `503`, or Anthropic's overloaded status `529` [internal/llm/retry.go:28-38].

When calculating the backoff duration via `retryDelay`, `binny` inspects hints in a specific precedence order [internal/llm/retry.go:79-91]:
1. **`Retry-After` Header**: Parsed as either integer seconds or an HTTP-date [internal/llm/retry.go:80, 93-106].
2. **Error Body Regex (`tryAgainRe`)**: Scans for patterns like `"try again in 8.762s"` commonly returned by OpenAI token-rate-limit messages, adding a `0.5s` safety buffer [internal/llm/retry.go:75, 83-88].
3. **Exponential Fallback**: If no hints are present, it falls back to `2^attempt` seconds (e.g., 2s, 4s, 8s) [internal/llm/retry.go:89-90].

All calculated wait times are clamped between 1 second (`time.Second`) and `maxBackoff` (60 seconds) using `clampWait` [internal/llm/retry.go:24, 108-116].

Sources: [internal/llm/retry.go:28-116]()

---

# Page: Backend Integration & Session State

# Backend Integration & Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/client.go](internal/api/client.go)
- [internal/app/session.go](internal/app/session.go)

</details>



## Purpose & Scope

This section outlines how BINNY communicates with external infrastructure and maintains live execution state. The backend integration layer provides an authenticated HTTP client (`api.Client`) that interfaces directly with existing OpenBIN and OpenAPK backend controllers without requiring custom server endpoints [internal/api/client.go:1-5]. Concurrently, the session management layer (`app.Session`) serves as the single source of truth for the Terminal UI (TUI) and agent engine, tracking analysis lenses (`Mode`), analyst intervention levels (`Autonomy`), state machine progression (`Phase`), and resource budgets [internal/app/session.go:1-90].

For exhaustive technical specifications, refer to the child pages:
- [OpenBin API Client & Types](#7.1)
- [Session Model](#7.2)

---

## Backend & Session Architecture

BINNY decouples network operations from interactive state management. The `api.Client` uses an injected `TokenSource` to authenticate REST requests, automatically retrying transient errors while propagating caller errors [internal/api/client.go:23-106]. The `app.Session` container aggregates this client alongside active configurations, sample metadata, and phase tracking fields [internal/app/session.go:64-90].

```mermaid
graph TD
    sub5[""Code Entity Space""]
    sub5_session[""app.Session (internal/app/session.go:65)""]
    sub5_client[""api.Client (internal/api/client.go:29)""]
    sub5_tokens[""TokenSource (internal/api/client.go:23)""]
    sub5_do[""do() (internal/api/client.go:56)""]

    sub5_session --> sub5_client
    sub5_client --> sub5_tokens
    sub5_client --> sub5_do
```
*Figure 1: Backend and Session Component Interactions.*

Sources: `[internal/api/client.go:23-106]`, `[internal/app/session.go:64-90]`

---

## OpenBin API Client & Types

The API integration layer communicates with the OpenBIN/OpenAPK platform to fetch projects, traverse file trees, query decompiled code, execute symbol lookups, and retrieve binary analysis blobs [internal/api/client.go:108-205]. It manages connection timeouts and JSON serialization transparently.

For details, see [OpenBin API Client & Types](#7.1).

Sources: `[internal/api/client.go:108-205]`

---

## Session Model

The session model (`app.Session`) encapsulates the live execution state of BINNY [internal/app/session.go:64-90]. It tracks the active analysis lens (`ModeMalware` vs `ModeVuln`) [internal/app/session.go:13-20], automation depth (`Autonomous`, `Supervised`, `Collaborative`) [internal/app/session.go:24-35], state machine progression (`PhaseSelect` through `PhaseReview`) [internal/app/session.go:49-62], and per-project token spending limits [internal/app/session.go:179-192].

For details, see [Session Model](#7.2).

Sources: `[internal/app/session.go:13-90]`, `[internal/app/session.go:179-192]`

---

# Page: OpenBin API Client & Types

# OpenBin API Client & Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/client.go](internal/api/client.go)
- [internal/api/types.go](internal/api/types.go)
- [internal/api/upload_test.go](internal/api/upload_test.go)

</details>



## Purpose and Scope
The `api` package (`internal/api/client.go`) serves as BINNY's integration layer with the OpenBIN and OpenAPK backend platforms [internal/api/client.go:1-4](). It abstracts project retrieval, binary analysis blob downloads, symbol queries, code searches, and project uploads behind a structured, authenticated Go client [internal/api/client.go:28-33](). All data transfer structures mirror backend Spring boot DTO records using explicit JSON tags [internal/api/types.go:5-7]().

Sources: `internal/api/client.go:1-4`, `internal/api/client.go:28-33`, `internal/api/types.go:5-7`

---

## 1. Client Initialization & Authentication Loop
The `Client` struct manages HTTP requests to the backend using a configurable `config.Endpoints` base URL and a `TokenSource` interface that yields valid bearer tokens [internal/api/client.go:23-33](). 

### Client Architecture
- **`TokenSource`**: An interface implemented by `auth.TokenSource` to supply dynamic OAuth/Keycloak bearer tokens [internal/api/client.go:23-26]().
- **`Client`**: Wraps an underlying `http.Client` with a 30-minute timeout to accommodate large analysis-blob payloads over slow connections [internal/api/client.go:28-39]().
- **`APIError`**: Captures HTTP status codes, response bodies, methods, and paths when backend requests fail [internal/api/client.go:41-51]().

The core transmission method `do()` executes requests with automatic token injection, `Content-Type` / `Accept` header configuration, and an exponential backoff retry loop for network errors and `5xx` server codes [internal/api/client.go:56-106](). Client errors (`4xx`) are returned immediately without retries [internal/api/client.go:99-101]().

```mermaid
graph TD
    A["Client.do"] -->|Calls| B["TokenSource.Token"]
    B -->|Returns Bearer Token| A
    A -->|Sends http.Request| C["http.Client"]
    C -->|HTTP Response| D{"Status Code Check"}
    D -->|2xx Success| E["JSON Decode into `out`"]
    D -->|4xx Client Error| F["Return APIError immediately"]
    D -->|5xx / Network Error| G{"Attempt <= 3?"}
    G -->|Yes| H["Sleep & Retry"]
    H -->|Loop| A
    G -->|No| I["Return lastErr"]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G,H,I code-node;
```
*Figure 1: Request execution and retry flow within `Client.do`.*

Sources: `internal/api/client.go:23-106`

---

## 2. Project & Analysis Data Transfer Objects (DTOs)
DTOs in `internal/api/types.go` mirror backend Spring records using Jackson camelCase conventions, while Ghidra worker analysis blobs use snake_case [internal/api/types.go:5-7]().

### Core Types
- **`ProjectKind`**: Enum representing sample types (`KindAPK`, `KindBIN`, `KindScript`) that determine playbook selection and toolset behavior [internal/api/types.go:10-16]().
- **`Project`**: Represents project metadata, including `ID`, `Kind`, `Status`, `WorkflowStatus`, `AnalysisMode`, and the binary or package descriptors [internal/api/types.go:19-42](). Helper methods include `Ready()` and `IsLocal()` [internal/api/types.go:44-49]().
- **`Sample`**: Represents secondary binaries attached to a multi-sample `BIN` project [internal/api/types.go:51-70]().
- **`FileNode` & `FileContent`**: Structures for navigating decompiled project trees and file contents [internal/api/types.go:83-100]().
- **`Manifest` & `ManifestComponent`**: Android manifest representations capturing activities, services, receivers, and permissions [internal/api/types.go:115-142]().
- **`JavaSymbol` & `SymbolUsage`**: Source-level symbol definitions and code reference lookups [internal/api/types.go:152-170]().

Sources: `internal/api/types.go:5-170`

---

## 3. Upload Endpoints & Multipart Serialization
BINNY supports uploading APK projects directly to the backend through multipart form requests that bypass cloud-decompile sunset gates [internal/api/upload_test.go:19-21](). 

The upload operation packages the raw APK file under the form name `file`, the JADX decompiled tree tarball under `decompiledTree`, and the project kind as `kind=APK` [internal/api/upload_test.go:30-62]().

```mermaid
graph TD
    A["UploadAPKProject"] -->|Builds Multipart Request| B["POST /api/projects"]
    B -->|Form Part: kind| C["APK"]
    B -->|Form Part: file| D["evil.apk bytes"]
    B -->|Form Part: decompiledTree| E["tree.tar.gz bytes"]
    B -->|Sends with Bearer Auth| F["Backend API Endpoint"]
    F -->|Returns JSON| G["ProjectResponse DTO"]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G code-node;
```
*Figure 2: Multipart project upload structure and data flow.*

Sources: `internal/api/upload_test.go:19-62`, `internal/api/client.go:76-82`

---

# Page: Session Model

# Session Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/session.go](internal/app/session.go)
- [internal/config/config.go](internal/config/config.go)

</details>



## Purpose and Scope
This page details the implementation of `app.Session`, BINNY's central runtime state container. The session model acts as the single source of truth shared between the Bubble Tea Terminal UI (TUI), the agent execution loop, and slash command handlers. It encapsulates runtime configuration, active LLM provider selection, analysis lens (`Mode`), interaction strictness (`Autonomy`), phase machine progression (`Phase`), target samples, and budget constraints.

Sources: `internal/app/session.go:1-4`, `internal/config/config.go:1-10`

---

## Session Architecture & Core Container

The core data structure is defined as `app.Session` in `internal/app/session.go`. It aggregates low-level API clients, endpoint resolutions, global configurations, and mutable project states into a single reference passed across components.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concepts"]
        ActiveAnalysisSession["Active Analysis Session"]
        LLMProviderBinding["LLM Provider & Model Binding"]
        TargetProjectSample["Target Project & Sample File"]
        AnalysisLifecyclePhase["Analysis Lifecycle Phase"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AppSession["app.Session"]
        ConfigProvider["config.Provider"]
        ApiProject["api.Project"]
        AppPhase["app.Phase"]
        Endpoints["config.Endpoints"]
        ApiClient["api.Client"]

        AppSession --> ConfigProvider
        AppSession --> ApiProject
        AppSession --> AppPhase
        AppSession --> Endpoints
        AppSession --> ApiClient
    end

    ActiveAnalysisSession -.-> AppSession
    LLMProviderBinding -.-> ConfigProvider
    TargetProjectSample -.-> ApiProject
    AnalysisLifecyclePhase -.-> AppPhase
```
*Diagram 1: Bridging Natural Language Concepts to `app.Session` Code Entities.*

The fields within `app.Session` track every aspect of the active execution context:

* `Endpoints`: Resolved base URLs for API and authentication [internal/config/config.go:35-40]
* `Config`: Global configuration loaded from disk [internal/config/config.go:146-163]
* `API`: Initialized HTTP client for backend communication [internal/api/client.go]
* `Provider`: The active LLM provider configuration (`*config.Provider`) [internal/app/session.go:70]
* `Model`: Active model identifier string [internal/app/session.go:71]
* `Mode`: Analysis lens (`ModeMalware` or `ModeVuln`) [internal/app/session.go:72]
* `Autonomy`: Interaction level (`Autonomous`, `Supervised`, `Collaborative`) [internal/app/session.go:73]
* `Phase`: Current position in the phase machine [internal/app/session.go:74]
* `Project`: Remote or local project metadata (`*api.Project`) [internal/app/session.go:76]
* `Sample`: Active target file within a multi-sample project (`*api.Sample`) [internal/app/session.go:77]
* `Intel`: Analyst-supplied background intelligence string [internal/app/session.go:78]
* `SamplePath`: Local filesystem path to the target sample [internal/app/session.go:79]
* `VulnFocus`: Scoped vulnerability classes for research mode [internal/app/session.go:84]
* `WorkspacePath`: Persistent host directory mounted inside sandboxes [internal/app/session.go:89]

Sources: `internal/app/session.go:65-90`, `internal/config/config.go:35-40`

---

## Analysis Modes and Autonomy Levels

BINNY decouples the analysis lens (`Mode`) from the operational style (`Autonomy`). 

### Analysis Modes (`Mode`)
* `ModeMalware` (`MALWARE`): Drives generation of Malware Analysis Reports (MAR) focusing on indicators, capabilities, and persistence. [internal/app/session.go:17]
* `ModeVuln` (`VULN_RESEARCH`): Drives Vulnerability Research Reports (VRR) focusing on source flaws, reachability, and exploit primitives. [internal/app/session.go:18]

### Autonomy Levels (`Autonomy`)
* `Autonomous`: Runs rounds to completion without scheduled interruptions. [internal/app/session.go:28]
* `Supervised`: Pauses at major phase boundaries and requests guidance upon encountering unhandled ambiguities. [internal/app/session.go:29-31]
* `Collaborative`: Extends `Supervised` by initiating an interactive analyst interview covering audience, depth, and tone prior to report synthesis. [internal/app/session.go:33-34]

Human-readable labels are resolved via `AutonomyLabel(a Autonomy)` [internal/app/session.go:38-47].

Sources: `internal/app/session.go:13-47`

---

## State Machine Phases

The session tracks lifecycle progression using the `Phase` type. The state transitions sequentially through initialization, analysis, and review steps:

| Phase Constant | String Value | Description |
| :--- | :--- | :--- |
| `PhaseSelect` | `"SELECT"` | Selecting or loading a target binary/project |
| `PhaseMode` | `"MODE"` | Choosing analysis lens (`MALWARE` vs `VULN_RESEARCH`) |
| `PhaseDecomp` | `"DECOMP"` | Decompilation and architecture identification |
| `PhaseIntel` | `"INTEL"` | Gathering or prompting analyst intelligence |
| `PhaseTriage` | `"TRIAGE"` | Initial binary triage and capability scanning |
| `PhasePlaybook` | `"PLAYBOOK"` | Selecting vulnerability classes and playbooks |
| `PhaseInvestigate` | `"INVESTIGATE"` | Active loop (tools execution, graph traversal) |
| `PhaseSynthesize` | `"SYNTHESIZE"` | Assembling final findings into report structure |
| `PhaseReview` | `"REVIEW"` | Final review and export phase |

Sources: `internal/app/session.go:49-62`

---

## Provider Selection and Model Resolution

Sessions initialize through `NewSession()`, which attempts to bind the default provider and model from user configuration, falling back to the first available provider [internal/app/session.go:92-113].

```mermaid
sequenceDiagram
    participant TUI as "CommandInterpreter"
    participant Session as "app.Session"
    participant Config as "config.Config"

    TUI->>Session: "SetProvider(id)"
    Session->>Config: "Config.Find(id)"
    Config-->>Session: "*config.Provider"
    Session->>Session: "s.Provider = p; s.Model = p.Models[0]"
    Session->>Session: "persistDefaults()"
    TUI->>Session: "SetModel(model)"
    Session->>Config: "Search Providers for model"
    Session-->>Session: "s.Model = model"
```
*Diagram 2: Provider and Model Resolution Flow.*

Key provider helper methods on `Session`:
* `SetProvider(id string) error`: Switches the active provider and resets the selected model to its first entry [internal/app/session.go:129-140].
* `SetModel(model string) error`: Updates the target model, automatically migrating the active provider if the model belongs to another configured backend [internal/app/session.go:145-162].
* `ProviderReady() bool`: Validates if the active provider contains a usable API key or ambient credentials [internal/app/session.go:173-175].

Sources: `internal/app/session.go:92-175`, `internal/config/config.go:145-163`

---

## Budgets, Workspace, and Persistence

Resource constraints and workspace paths are managed directly through methods on `Session`:

* `TokenBudget() int`: Returns the active project-specific token cap, or falls back to `config.DefaultTokenBudget` [internal/app/session.go:177-184].
* `SetTokenBudget(budget int) error`: Persists a custom project token limit to configuration storage [internal/app/session.go:186-192].
* `WorkspacePath`: Defines the host filesystem directory mounted at `/work` inside sandbox extraction containers [internal/app/session.go:86-89].
* Session persistence paths are generated via `config.SessionPath(projectID)` which targets `~/.config/binny/sessions/<sanitized-id>.json` [internal/config/config.go:79-87].

Sources: `internal/app/session.go:177-192`, `internal/config/config.go:79-89`, `internal/config/config.go:190-191`

---

# Page: Build, Release & Project Assets

# Build, Release & Project Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [go.mod](go.mod)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



This page provides a high-level overview of the build tooling, packaging scripts, release pipelines, and project dependencies that power BINNY. BINNY is written in Go and structured around a rich terminal user interface (TUI) backed by the Bubble Tea framework [go.mod:6-8](). 

As a PARENT page, this section introduces the core components of build and asset management. For deeper technical specifics, refer to the child pages:
- For release automation and cross-compilation details, see [Release Pipeline](#8.1).
- For module requirements, external SDKs, and static assets, see [Dependencies & Assets](#8.2).

---

## Build & Release Architecture

The build process for BINNY transforms source code into statically linked binaries across multiple operating systems and architectures. Version information is injected at compile time via Go linker flags (`-ldflags`), updating the `version` variable defined in `main.go` [main.go:27-28](). Local releases and continuous integration workflows automate this cross-compilation, testing, and packaging process.

```mermaid
graph TD
    sub5["User Input / CI Trigger"] -->|Executes| sub6["scripts/release-local.sh"]
    sub6 -->|Runs| sub7["go test ./..."]
    sub6 -->|Builds binary| sub8["main.go"]
    sub8 -->|Injects version via ldflags| sub9["version variable"]
    sub6 -->|Packages tar.gz / zip| sub10["dist / Releases"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
    style sub9 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Build execution path mapping release scripts and linker flags to the binary output.*

Sources: `main.go:27-28`, `scripts/release-local.sh:1-30`

---

## Dependency Management & External Libraries

BINNY relies on modern Go modules (`go.mod`) for dependency management [go.mod:1-3](). The application architecture is heavily centered around the Charmbracelet ecosystem for its terminal user interface, utilizing `bubbletea` for the event loop model, `bubbles` for interactive components, and `lipgloss` for styling [go.mod:6-8]().

```mermaid
graph TD
    sub1["go.mod"] -->|Requires| sub2["github.com/charmbracelet/bubbletea"]
    sub1 -->|Requires| sub3["github.com/charmbracelet/bubbles"]
    sub1 -->|Requires| sub4["github.com/charmbracelet/lipgloss"]
    sub2 -->|Powers| sub5["main.go"]
    sub3 -->|Powers| sub5
    sub4 -->|Powers| sub5

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
    style sub5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Core dependency mapping from module configuration to the main entry point.*

Sources: `go.mod:1-28`, `main.go:18-25`

---

## Child Pages

- **[Release Pipeline](#8.1)**: Covers GitHub Actions release automation, local release scripting via `scripts/release-local.sh`, and GitHub release creation [scripts/release-local.sh:1-30]().
- **[Dependencies & Assets](#8.2)**: Covers `go.mod` and `go.sum` third-party packages, sandbox image definitions, and supplementary visual project assets.

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



## Purpose and Scope

The release pipeline for BINNY automates the process of cross-compiling, packaging, publishing, and mirroring binary distributions across multiple operating systems and architectures. It encompasses the GitHub Actions workflow defined in `.github/workflows/release.yml`, the local release automation script `scripts/release-local.sh`, and the version-stamping mechanism integrated into `main.go`. 

The pipeline ensures that version numbers are securely injected at compile-time via Go linker flags (`-X main.version=...`), artifacts are packaged consistently into `.tar.gz` or `.zip` archives alongside documentation assets, and releases are mirrored to the public `openbin-ai/binny-releases` repository to support automated installer scripts.

Sources: [.github/workflows/release.yml:1-121](), [main.go:1-78](), [scripts/release-local.sh:1-30]()

---

## GitHub Actions Release Workflow

The GitHub Actions workflow [.github/workflows/release.yml:1]() triggers automatically upon pushing a Git tag matching the `v*` pattern (e.g., `v0.1.0-beta.2`), or manually via `workflow_dispatch` with a specified tag input [.github/workflows/release.yml:18-27]. 

The workflow is structured into two primary jobs: `build` and `publish` [.github/workflows/release.yml:32-121].

```mermaid
graph TD
    sub5["GitHub Workflow Trigger"]
    sub5 -->|push tag v* or workflow_dispatch| sub6["build job"]
    sub6 -->|ubuntu-latest runner| sub7["actions/checkout@v4 & actions/setup-go@v5"]
    sub7 -->|Test stage| sub8["go vet ./... & go test ./..."]
    sub8 -->|Cross-compile matrix| sub9["go build -trimpath -ldflags"]
    sub9 -->|Package stage| sub10["Tar/Zip archives & README.md"]
    sub10 -->|Upload artifact| sub11["actions/upload-artifact@v4"]
    sub11 -->|Success condition| sub12["publish job"]
    sub12 -->|Download artifacts| sub13["Write VERSION file"]
    sub13 -->|Create release| sub14["softprops/action-gh-release@v2 (binny)"]
    sub14 -->|Check secret token| sub15["Mirror to openbin-ai/binny-releases"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Figure 1: GitHub Actions Release Pipeline Execution Flow bridging workflow definitions to build and publish steps.*

Sources: [.github/workflows/release.yml:18-121]()

### Matrix Build Configuration

The `build` job runs on `ubuntu-latest` [.github/workflows/release.yml:35] and utilizes a build matrix targeting five distinct operating system and architecture combinations [.github/workflows/release.yml:38-44]:

| Target OS | Target Architecture | Binary Extension | Archive Format |
| :--- | :--- | :--- | :--- |
| `linux` | `amd64` | `''` | `tar` |
| `linux` | `arm64` | `''` | `tar` |
| `darwin` | `amd64` | `''` | `tar` |
| `darwin` | `arm64` | `''` | `tar` |
| `windows` | `amd64` | `'.exe'` | `zip` |

For the `linux`/`amd64` target, a validation test stage runs `go vet ./...` and `go test ./...` prior to cross-compilation [.github/workflows/release.yml:50-52]. 

Cross-compilation disables CGO (`CGO_ENABLED=0`) to produce fully statically linked binaries, strips debugging symbols (`-s -w`), enables path trimming (`-trimpath`), and injects the release version string into the `main.version` variable [.github/workflows/release.yml:53-60]:

```bash
GOOS="${matrix.os}" GOARCH="${matrix.arch}" CGO_ENABLED=0 \
  go build -trimpath -ldflags="-s -w -X main.version=${ver}" -o "binny${matrix.ext}" .
```

Sources: [.github/workflows/release.yml:33-75]()

### Artifact Packaging and Publishing

Following compilation, binaries are moved into dedicated architecture-specific directory structures along with `README.md`, and compressed into either `.tar.gz` or `.zip` archives [.github/workflows/release.yml:61-67]. These artifacts are uploaded via `actions/upload-artifact@v4` with a 3-day retention period [.github/workflows/release.yml:68-74].

The `publish` job downloads all build artifacts, creates a `VERSION` text file containing the tag name, and executes `softprops/action-gh-release@v2` to publish the official GitHub Release [.github/workflows/release.yml:76-101]. 

Additionally, if the `BINNY_RELEASES_TOKEN` secret is configured (`HAS_RELEASES_TOKEN`), the workflow mirrors the release assets and `VERSION` file to the public `openbin-ai/binny-releases` repository [.github/workflows/release.yml:102-121]. This public repository is consumed directly by one-liner installation scripts (`openbin.ai/install-binny.sh` and `install-binny.ps1`) via stable `releases/latest/download/<asset>` URLs [.github/workflows/release.yml:5-7, 89-90]. Releases are intentionally not marked as pre-releases so that `releases/latest/download/` resolves correctly [.github/workflows/release.yml:89-90].

Sources: [.github/workflows/release.yml:61-121]()

---

## Local Release Script (`scripts/release-local.sh`)

For local execution or manual overrides when CI secret tokens are unavailable, developers can invoke `scripts/release-local.sh` directly from the repository root [.github/workflows/release.yml:13-16, scripts/release-local.sh:1-11].

```mermaid
graph TD
    sub16["scripts/release-local.sh <tag>"]
    sub16 -->|Validate arguments & environment| sub17["mktemp -d (Create output staging dir)"]
    sub17 -->|Run tests| sub18["go vet ./... & go test ./..."]
    sub18 -->|Loop over targets| sub19["GOOS/GOARCH Cross-Compilation"]
    sub19 -->|Build binary| sub20["go build -trimpath -ldflags -X main.version"]
    sub20 -->|Package files| sub21["Copy README.md & Compress tar.gz/zip"]
    sub21 -->|Write metadata| sub22["Write VERSION file"]
    sub22 -->|Publish via GitHub CLI| sub23["gh release create --repo openbin-ai/binny-releases"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Figure 2: Local Release Script Execution Pipeline bridging release automation commands to the `gh` CLI and GitHub API.*

Sources: [scripts/release-local.sh:1-30]()

### Execution Flow and Commands

The script requires `go`, `zip`, and the GitHub CLI (`gh`) authenticated with push access to `openbin-ai/binny-releases` [scripts/release-local.sh:8-10]:

1. **Validation & Setup**: Verifies the presence of the tag argument (e.g., `v0.1.0-beta.1`) and initializes a temporary staging directory via `mktemp -d` [scripts/release-local.sh:9-12].
2. **Testing**: Executes `go vet ./...` and `go test ./...` against the repository root [scripts/release-local.sh:15].
3. **Cross-Compilation Loop**: Iterates through `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, and `windows/amd64` [scripts/release-local.sh:16]:
   - Sets `GOOS`, `GOARCH`, and `CGO_ENABLED=0`.
   - Compiles using `go build -trimpath -ldflags="-s -w -X main.version=$ver"` [scripts/release-local.sh:20].
   - Bundles the binary and `README.md` into staging subfolders and compresses them into `.tar.gz` or `.zip` archives [scripts/release-local.sh:18-22].
4. **Publishing**: Writes the version string to `VERSION` and invokes `gh release create` to publish the release bundle directly to `openbin-ai/binny-releases` [scripts/release-local.sh:25-29].

Sources: [scripts/release-local.sh:1-30]()

---

## Version Injection and Binary Metadata

The binary version string is bound at compile time through the package-level variable `version` defined in `main.go` [main.go:27-28]:

```go
// version is stamped by the release workflow via -ldflags "-X main.version=...".
var version = "dev"
```

When invoked with the `--version` flag from the command line, BINNY reads this injected value and outputs it to standard output [main.go:41-47]:

```go
	showVersion := flag.Bool("version", false, "print the binny version and exit")
	flag.Parse()
	if *showVersion {
		fmt.Println("binny " + version)
		return nil
	}
```

If compiled locally without linker flags (such as during standard development builds), `version` defaults to `"dev"`, whereas CI workflows and release scripts override it with the exact Git tag (e.g., `v0.1.0-beta.1`) [main.go:27-28, .github/workflows/release.yml:60, scripts/release-local.sh:20].

Sources: [main.go:27-47](), [.github/workflows/release.yml:60](), [scripts/release-local.sh:20]()

---

# Page: Dependencies & Assets

# Dependencies & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/binny-on-light.png](docs/binny-on-light.png)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/tui/binnyart.go](internal/tui/binnyart.go)
- [mascot.txt](mascot.txt)

</details>



## Purpose and Scope

This page documents the external dependencies, project assets, and static files required by the `binny` engine. It details the Go module specifications (`go.mod` and `go.sum`), the Charmbracelet TUI framework dependencies, embedded mascot ASCII art assets, documentation graphics, and build environment configuration.

Sources: `go.mod`, `go.sum`, `internal/tui/binnyart.go`, `docs/binny-on-light.png`, `mascot.txt`, `.gitignore`

---

## 1. Go Module & Dependency Architecture

The project is managed via Go modules (`openbin.ai/binny` targeting Go 1.18). The dependency graph relies heavily on modern terminal user interface (TUI) components provided by the Charmbracelet ecosystem, alongside standard multi-platform utilities for terminal sizing, color styling, and ANSI handling.

```mermaid
graph TD
    sub5["go.mod"] --> node1["github.com/charmbracelet/bubbletea"]
    sub5 --> node2["github.com/charmbracelet/bubbles"]
    sub5 --> node3["github.com/charmbracelet/lipgloss"]
    node1 --> node4["github.com/containerd/console"]
    node3 --> node5["github.com/muesli/termenv"]
    node3 --> node6["github.com/lucasb-eyer/go-colorful"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Go dependency tree illustrating primary TUI libraries and low-level terminal integration.*

Sources: `go.mod:1-29`, `go.sum:1-44`

### Key Go Dependencies

*   **`github.com/charmbracelet/bubbletea` (`v0.25.0`)**: Implements the Elm architectural pattern for the terminal user interface, managing state updates, command dispatching, and event loops [go.mod:7](), [go.sum:7-8]().
*   **`github.com/charmbracelet/bubbles` (`v0.18.0`)**: Supplies pre-built TUI components (inputs, viewports, spinners, list models) used across setup, settings, and REPL screens [go.mod:6](), [go.sum:5-6]().
*   **`github.com/charmbracelet/lipgloss` (`v0.9.1`)**: Handles layout composition, margin/padding geometry, color profiles, and style definitions for terminal rendering [go.mod:8](), [go.sum:9-10]().
*   **Terminal Environment & System Utilities**: Includes `github.com/muesli/termenv` [go.mod:22]() for ANSI capability detection, `github.com/lucasb-eyer/go-colorful` [go.mod:15]() for color manipulation, and `golang.org/x/sys` [go.mod:25]() for platform-specific system calls.

Sources: `go.mod:5-28`, `go.sum:1-43`

---

## 2. Mascot Art & Typography Assets

Binny utilizes embedded ASCII raster art to display the robot mascot within the TUI landing screen, modal menus, and auxiliary views. The raw visual representation is maintained in source text files and compiled into Go string constants.

```mermaid
graph TD
    sub1["mascot.txt"] -->| "raster source" | sub2["internal/tui/binnyart.go"]
    sub2 -->| "bannyArtFull" | sub3["LandingScreenView"]
    sub2 -->| "bannyArtMini" | sub4["REPLMenuScreen"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Mascot asset transformation pipeline from raw text source to TUI rendering views.*

Sources: `internal/tui/binnyart.go:1-68`, `mascot.txt:1-48`

### Embedded Art Constants

*   **`bannyArtFull`**: A high-resolution 45-row ASCII banner defined in `internal/tui/binnyart.go` [internal/tui/binnyart.go:9-55](). It acts as the hero graphic on the startup and landing views.
*   **`bannyArtMini`**: A compact 10-row version designed for constrained spaces, such as narrow REPL menus and sidebar status views [internal/tui/binnyart.go:57-68]().
*   **`mascot.txt`**: The raw text source template used to regenerate or adjust the mascot proportions prior to embedding [mascot.txt:1-47]().

Sources: `internal/tui/binnyart.go:1-68`, `mascot.txt:1-48`

---

## 3. Documentation & Graphical Assets

Binny maintains visual branding assets for external documentation and user-facing guides.

*   **`docs/binny-on-light.png`**: A high-resolution portable network graphics asset containing the rendered logo and visual branding, optimized for light-background documentation pages [docs/binny-on-light.png:1-9]().

Sources: `docs/binny-on-light.png:1-9`

---

## 4. Build Artifacts & Environment Exclusion

Local build targets, temporary test files, and distribution packages are excluded from version control via `.gitignore`.

*   **Binary Exclusions**: Prevents local compilations (`binny`, `binny.exe`) from being committed [`.gitignore`:2-3]().
*   **Distribution Directory**: Ignores the `/dist/` folder utilized by release automation scripts [`.gitignore`:4]().
*   **Test Artifacts**: Filters out `*.test` output files [`.gitignore`:5]().

Sources: `.gitignore:1-6`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/agent/prompt.go](internal/agent/prompt.go)
- [internal/tui/commands.go](internal/tui/commands.go)
- [internal/tui/decompile.go](internal/tui/decompile.go)

</details>



## Overview and Scope

This wiki page defines BINNY-specific architectural, operational, and domain terms used across the codebase. Each term includes its technical definition, runtime behavior, and precise code entity citations to bridge natural language concepts with implementation details.

Sources: [README.md:1-106]()

---

## 1. BYOK (Bring Your Own Key)

### Definition
Bring Your Own Key refers to BINNY's architecture where users supply their own provider API keys (Anthropic, OpenAI, DeepSeek, Qwen, Kimi, Gemini, or Bedrock) rather than routing traffic through a centralized proxy or paid SaaS infrastructure. 

### Implementation & Code Pointers
Keys are stored locally in configuration files (`~/.config/binny/config.json`) and injected into HTTP transport headers (`x-api-key` for Anthropic, Bearer tokens for OpenAI-compatible providers). 

Sources: [README.md:55-58](), [internal/tui/commands.go:107-148]()

---

## 2. MAR (Malware Analysis Report)

### Definition
Malware Analysis Report (MAR) is BINNY's primary analysis mode for reverse engineering executable binaries, packers, and droppers. It configures the agent to identify malicious intent, capture Indicators of Compromise (IOCs), map behaviors to the STIX 2.1 vocabulary, and perform active extraction of encrypted configurations.

### Implementation & Code Pointers
When `app.ModeMalware` is selected, the system prompt loads malware context, configures static sandbox extraction rules, and outputs structured indicators.

```mermaid
graph TD
    A["User Command: /mode malware"] --> B["Set Session Mode: app.ModeMalware"]
    B --> C["Inject malwareContext in internal/agent/prompt.go"]
    C --> D["Enable IOC Extraction & STIX 2.1 Mapping"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for MAR mode initialization.*

Sources: [README.md:41-43](), [internal/tui/commands.go:150-188](), [internal/agent/prompt.go:15-20]()

---

## 3. VRR (Vulnerability Research Report)

### Definition
Vulnerability Research Report (VRR) is the analysis mode focused on auditing target binaries or source trees (such as Android APKs) for exploitable security flaws, memory corruption bugs, or logic errors. It disables malware classification routines and focuses entirely on source-to-sink reachability.

### Implementation & Code Pointers
Activated via `/mode vuln`, setting `app.ModeVuln`. The prompt switches from malware attribution to vulnerability analysis, targeting execution paths from entry points to dangerous sinks.

Sources: [README.md:41](), [internal/tui/commands.go:150-188](), [internal/agent/prompt.go:20-24]()

---

## 4. STIX 2.1

### Definition
Structured Threat Information Expression (STIX) 2.1 is the standard taxonomy used by BINNY for classifying malware, indicators, and threat behaviors in malware analysis reports.

### Implementation & Code Pointers
The triage and synthesis loops enforce STIX 2.1 compliant vocabularies when generating findings and IOC summaries.

Sources: [README.md:41]()

---

## 5. Autonomy Modes

### Definition
Autonomy modes dictate how much human intervention is required during an agent run. BINNY supports three modes: `autonomous` (runs to completion without stopping), `supervised` (pauses at phase boundaries and uncertain steps), and `collaborative` (adds an interactive interview before drafting).

### Implementation & Code Pointers
Managed through the `app.Autonomy` type and controlled via `/autonomy <mode>`.

Sources: [README.md:43](), [internal/tui/commands.go:1-79](), [internal/agent/prompt.go:28]()

---

## 6. Spend Cap

### Definition
Spend cap (or token budget) is a configurable per-project limit on LLM token consumption to prevent runaway costs during deep investigation loops.

### Implementation & Code Pointers
Managed via the `/budget [n]` command and enforced by the agent evaluation engine to pause execution when token limits approach their threshold.

Sources: [README.md:85]()

---

## 7. Checkpoint

### Definition
Checkpoints represent automatic session state serializations saved after every step of the agent execution loop, enabling seamless recovery and resumption of interrupted analysis tasks.

### Implementation & Code Pointers
Sessions are serialized locally, permitting users to reopen resumable projects and continue where execution stopped.

Sources: [README.md:51]()

---

## 8. Intel

### Definition
Intel refers to human-provided context, notes, or analytical guidance injected into the active session to direct the agent's investigation path.

### Implementation & Code Pointers
Managed via the `/intel <free text>` TUI command, which stores the string directly in the session structure (`s.Intel`).

```mermaid
graph TD
    A["User Input: /intel <text>"] --> B["internal/tui/commands.go: handleSlash"]
    B --> C["Assign s.Intel = string"]
    C --> D["Inject into Agent Context Window"]
```
*Figure 2: Data flow for human intel integration into the agent session.*

Sources: [internal/tui/commands.go:62-71]()

---

## 9. Store Hit

### Definition
A store hit occurs when a binary being prepared for local decompilation already exists in the local analysis store, identified by its SHA-256 hash. This bypasses redundant containerized Ghidra executions.

### Implementation & Code Pointers
Checked via `store.Has(sha)` and loaded instantly via `store.Load(sha)` inside the local decompile pipeline.

```mermaid
graph TD
    A["File Path / Binary Input"] --> B["internal/tui/decompile.go: sha256FileTUI"]
    B --> C["store.Has(sha) check"]
    C -->|Hit| D["store.Load(sha): Return Cached Meta"]
    C -->|Miss| E["ghidra.Analyze execution container"]
```
*Figure 3: Store hit cache-lookup workflow in local analysis.*

Sources: [internal/tui/decompile.go:59-96]()

---

## 10. Processor ID

### Definition
Processor ID is a Ghidra architecture and language identifier string (e.g., `ARM:LE:32:v7`, `MIPS:BE:32:default`) passed to headless analysis workers to correctly disassemble raw, headerless, or embedded firmware images.

### Implementation & Code Pointers
Passed into `ghidra.Request` structures and handled during manual or automatic architecture detection routines.

Sources: [README.md:49](), [internal/tui/decompile.go:123-132]()

---

## 11. Reachability

### Definition
Reachability is the analysis property determining whether untrusted input from an external source can traverse internal control flows to reach a dangerous execution sink without adequate sanitization.

### Implementation & Code Pointers
Enforced in vulnerability research mode prompt instructions (`reachabilityLine`), requiring models to trace paths from sources to sinks.

Sources: [internal/agent/prompt.go:76-81]()

---

## 12. Active Extraction

### Definition
Active extraction is the capability where the agent writes, compiles, and executes custom extraction scripts inside a sealed sandbox against an attached sample to recover encrypted configurations, packed payloads, or embedded keys.

### Implementation & Code Pointers
Defined in system prompt guidelines, instructing the model to generate extraction scripts when encountering custom crypto or packing.

Sources: [README.md:47](), [internal/agent/prompt.go:58-66]()

---

## 13. Sandbox Run Tool

### Definition
The sandbox run tool (`run`) is a deterministic tool execution environment that runs scripts inside a hardened Docker container with no network access, a read-only root filesystem, dropped capabilities, and strict resource caps.

### Implementation & Code Pointers
Initialized via `sandbox.New()` and invoked to safely execute static analysis helper scripts or extraction binaries.

Sources: [README.md:47](), [internal/tui/decompile.go:161-180]()

---

## 14. Playbook

### Definition
Playbooks are predefined analysis scripts, checklists, and strategic guidance routines matched against sample classifications during the triage phase to direct investigation steps.

### Implementation & Code Pointers
Loaded dynamically based on sample triage and mode selection to guide agent tool orchestration.

Sources: [README.md:41](), [internal/tui/commands.go:10]()

---

## 15. Vuln Focus

### Definition
Vuln focus is a filtering mechanism that restricts vulnerability investigation tasks to specific vulnerability classes (e.g., buffer overflows, command injections, deserialization flaws).

### Implementation & Code Pointers
Managed through `s.VulnFocus` and modified using the `/focus <class...>` command or trailing arguments in `/mode vuln`.

Sources: [internal/tui/commands.go:150-195]()

---

## 16. Stream Sink

### Definition
Stream sink refers to the mechanism handling Server-Sent Events (SSE) streaming responses from LLM providers, accumulating token deltas, handling tool calls, and updating the terminal interface in real time.

### Implementation & Code Pointers
Implemented across OpenAI-compatible, Anthropic, and Bedrock client integrations to process incremental model outputs.

Sources: [README.md:57]()

---

## 17. OpenBin / OpenAPK

### Definition
OpenBin and OpenAPK are the cloud backend platforms providing remote project repositories, project metadata hosting, report storage, and APK analysis APIs integrated with BINNY.

### Implementation & Code Pointers
Accessed via authenticated API clients using session configuration credentials and CLI sign-in tokens.

Sources: [README.md:12](), [README.md:33]()