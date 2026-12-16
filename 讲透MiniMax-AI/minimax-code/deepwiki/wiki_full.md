# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [LICENSE-STATUS.md](LICENSE-STATUS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report.pdf](docs/MiniMax_Code_Technical_Report.pdf)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/README.md](docs/README.md)
- [docs/assets/download.svg](docs/assets/download.svg)
- [docs/assets/node.svg](docs/assets/node.svg)
- [docs/assets/technical-report-overview.png](docs/assets/technical-report-overview.png)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)

</details>



MiniMax Code (`mcode`) is a terminal-based coding agent and AI assistant shipped as an interactive Command Line Interface (CLI), Terminal User Interface (TUI), programmatic SDKs, and a plugin ecosystem [README.md:1-10](), [package.json:2-6](). It allows developers to understand codebases, write and edit files, execute tests, and manage workflows directly from their terminals using MiniMax models or custom API providers [README.md:9-10]().

The codebase is organized as a monorepo containing application packages, vendor forks, scripts, documentation, examples, and validation schemas [package.json:1-36](), [release/public-source.json:1-99](). It establishes strict source boundaries to isolate core agent logic, runtime hosts, user interfaces, and third-party integrations [docs/open-source-status.md:18-25]().

### Diagram: Natural Language Space to Code Entity Space (Entry & Control Flow)

```mermaid
graph TD
subgraph "Natural Language Space"
    A["User Prompt / CLI Invocation: mcode login or mcode fix bug"]
end
subgraph "Code Entity Space"
    B["CLI Entrypoint: packages/tui/src/index.ts"] --> C["TUI Controller: packages/tui/src/chat/tui-chat-controller.ts"]
    B --> D["Headless Runner: packages/tui/src/headless/runner.ts"]
    C --> E["Local Runtime V2: packages/local-runtime-v2/src/local/index.ts"]
    D --> E
    E --> F["Agent Core Engine: packages/agent-core/src/pi-turn-runner/agent.ts"]
end
A --> B
```
Sources: [README.md:34-139](), [packages/tui/package.json:14-20](), [docs/open-source-status.md:18-25]()

For detailed information on getting started, repository structure, and feature surfaces, refer to the following child pages:
- For installation guides, building from source, and quick starts, see [Getting Started and Installation](#1.1).
- For monorepo layout, `@mavis/*` workspace conventions, and source boundaries, see [Repository Layout and Source Boundaries](#1.2).
- For user-facing feature specs, CLI flags, configuration blocks, and status protocols, see [TUI Capabilities Reference](#1.3).

Sources: [README.md:1-10](), [package.json:1-36](), [release/public-source.json:1-99](), [docs/open-source-status.md:18-25]()

## 1.1. Getting Started and Installation

MiniMax Code provides flexible installation paths including official platform-specific installation scripts, global installation via `npm`, and building directly from source using `pnpm` [README.md:34-60](), [docs/installation.md:3-58](). Supported runtime environments require Node.js (`>=22.19 <23 || >=24.2 <27`) and `pnpm` [package.json:7-10](). 

Users can authenticate via MiniMax OAuth (`mcode login`) or configure custom model providers via Bring-Your-Own-Key (`BYOK`) mechanisms [README.md:69-105](). Execution modes range from interactive TUI sessions to headless execution (`mcode exec`) and Agent Client Protocol (ACP) integrations [README.md:143-149](). For complete walkthroughs, environment checks, and quick start samples, see [Getting Started and Installation](#1.1).

Sources: [README.md:34-149](), [package.json:7-10](), [docs/installation.md:3-58]()

## 1.2. Repository Layout and Source Boundaries

The repository is structured as a monorepo managed via `pnpm` workspaces [package.json:7](), [pnpm-lock.yaml:1-21](). It partitions source code across `packages/`, `third_party/`, `scripts/`, `docs/`, `examples/`, and `schemas/` [release/public-source.json:1-99](). Internal workspace packages adhere to the `@mavis/*` naming convention, enforcing unidirectional dependency rules where user interfaces and runtimes consume core agent modules [packages/tui/package.json:22-45](), [scripts/source-inventory.mjs:70-90]().

Public distribution boundaries are strictly governed by `release/public-source.json` and verification scripts (`scripts/source-inventory.mjs`) which validate licenses, workspace exports, and vendored components such as `third_party/pi-mono` and `third_party/sandbox-runtime` [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25](). For detailed directory inventories and architectural boundaries, see [Repository Layout and Source Boundaries](#1.2).

### Diagram: Natural Language Space to Code Entity Space (Monorepo Layout)

```mermaid
graph TD
subgraph "Natural Language Space"
    A["Monorepo Source Layout and Workspace Boundaries"]
end
subgraph "Code Entity Space"
    B["Workspace Packages: packages/"] --> B1["TUI Application: packages/tui"]
    B --> B2["Runtime Services: packages/local-runtime-v2"]
    B --> B3["Agent Core: packages/agent-core"]
    C["Vendor and Third Party: third_party/"] --> C1["Agent Infrastructure: third_party/pi-mono"]
    C --> C2["Sandbox Environment: third_party/sandbox-runtime"]
    D["Automation and Schemas: schemas/ and scripts/"] --> D1["Plugin Contracts: schemas/plugins/"]
    D --> D2["Source Verification: scripts/source-inventory.mjs"]
end
A --> B
A --> C
A --> D
```
Sources: [release/public-source.json:1-99](), [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25]()

Sources: [package.json:7-10](), [release/public-source.json:1-99](), [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25]()

## 1.3. TUI Capabilities Reference

The TUI feature surface encompasses interactive session controls, real-time output speed calculations, terminal title templating, and `OSC 7501` program status reporting (`idle`, `working`, `done`, `error`, or blocked states) [docs/tui-capabilities.md:5-34](). Presentation layers and notifications are configurable via YAML blocks (`config.yaml`) under the `tui:` namespace [docs/tui-capabilities.md:40-57]().

Advanced capabilities include Programmatic Tool Calling (PTC), side conversations, request media budgets, and secure diagnostic upload integrations [docs/tui-capabilities.md:5-92](). For complete specifications on terminal integration flags, notification routing, and evidence baselines, see [TUI Capabilities Reference](#1.3).

Sources: [docs/tui-capabilities.md:5-92]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/examples.md](docs/examples.md)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts)
- [packages/local-runtime-v2/src/service/model-system/identity.ts](packages/local-runtime-v2/src/service/model-system/identity.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts](packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts)
- [packages/shared/src/opencode-go-headers.ts](packages/shared/src/opencode-go-headers.ts)
- [packages/tui/src/provider/contract.ts](packages/tui/src/provider/contract.ts)
- [packages/tui/src/tui/features/provider/onboarding.ts](packages/tui/src/tui/features/provider/onboarding.ts)

</details>



This page covers the technical requirements, installation methods, source build processes, configuration procedures, and walkthroughs for the MiniMax coding agent (`mcode`) and its associated CLI/TUI surfaces. It details environment prerequisites, package verification, data directory structures, and programmatic entry points.

---

## 1. Environment Requirements and Prerequisites

Building or running MiniMax Code from source requires specific runtime versions, package managers, and platform configurations to ensure native binary and workspace compatibility.

- **Node.js:** Supported versions are `22.19+` (`22.x`), `24.2+` (`24.x`), `25`, or `26` [README.md:25-25] [docs/installation.md:8-8]. Node `24.0` and `24.1` are explicitly unsupported because their bundled libuv versions can return inconsistent file identity metadata on Windows, breaking safe configuration reads [docs/installation.md:46-46].
- **pnpm:** Version `9.12.0` is required for workspace package management and build orchestration [docs/installation.md:42-42]. Corepack is used to enforce this version [docs/installation.md:51-52].
- **Git:** Required for repository checkouts [docs/installation.md:42-42].
- **Native Build Tools:** Native dependencies (such as `better-sqlite3`) require a C/C++ compiler toolchain and Python [docs/installation.md:10-10, 60-61]: Visual Studio Build Tools (C++ workload) on Windows, Command Line Tools on macOS, or standard build essentials on Linux.
- **Windows Volume Constraints:** On Windows, the repository must be checked out on a local NTFS volume before running `pnpm install` [docs/installation.md:44-44]. FAT32/exFAT volumes and network shares do not support the NTFS junctions required by pnpm workspace links [docs/installation.md:44-44]. A preflight check script verifies volume properties [docs/installation.md:44-44].

Sources: `README.md:25-25`, `docs/installation.md:8-46`

---

## 2. Installation Vectors

MiniMax Code is distributed through three primary channels: official npm packages, prebuilt GitHub release archives, and direct source builds.

### Global npm Installation
For users with a supported Node.js environment, the CLI can be installed globally from the public registry [docs/installation.md:17-19]:

```bash
npm install --global @minimax-ai/code@latest --registry=https://registry.npmjs.org/ --include=optional --ignore-scripts=false --allow-scripts=better-sqlite3
```
*Optional dependencies must remain enabled, and lifecycle scripts must be permitted so that the native `better-sqlite3` binding compiles correctly [docs/installation.md:36-37].*

### GitHub Release Archives
Release tarballs (`minimax-code-X.Y.Z.tar.gz`) containing prebuilt CLI distributions are published on GitHub Releases [docs/installation.md:5-7]. These require Node.js and network access to public npm for runtime dependency resolution [docs/installation.md:8-9].

### Building from Source
To build the CLI and workspace locally for development or auditing [docs/installation.md:49-58]:

```bash
git clone https://github.com/MiniMax-AI/minimax-code.git
cd minimax-code
corepack enable
corepack prepare pnpm@9.12.0 --activate
node scripts/check-windows-source-location.mjs
pnpm install --frozen-lockfile
pnpm build
```

The build script invokes workspace compilation and extracts tools into `.cache/artifacts` with hash verification [docs/installation.md:62-63].

Sources: `docs/installation.md:5-63`

---

## 3. Quick Start, Authentication, and Custom Providers

Once installed, verify the CLI binary or invoke it directly [docs/installation.md:56-58]:

```bash
pnpm mcode --version
pnpm mcode --help
```

### Authentication
- **Mainland China Account:** Run `mcode login` to open browser-based authentication [docs/installation.md:74-74].
- **Global Account:** Run `mcode login --region global` [docs/installation.md:74-74].
- **BYOK (Bring Your Own Key):** Bypasses MiniMax login by referencing environment variables (`MCODE_PROVIDER_API_KEY`) and registering third-party endpoints [docs/examples.md:36-56]:

```bash
mcode provider add --name my-provider --base-url https://example.com/v1 \
  --api-format openai-completions --model my-model \
  --api-key-env MCODE_PROVIDER_API_KEY --use
```

Supported API formats include `openai-completions`, `openai-responses`, `anthropic-messages`, and `google-generative-ai` [packages/tui/src/provider/contract.ts:3-8]. Custom models can also specify explicit token limits using `--context-limit` and `--output-limit` [docs/examples.md:67-70].

Sources: `docs/installation.md:74-74`, `docs/examples.md:36-70`, `packages/tui/src/provider/contract.ts:3-8`

---

## 4. Example Projects and Walkthroughs

The repository includes curated examples under `examples/` to test code editing and agent behaviors [docs/examples.md:1-10]:

- **`examples/clamp`:** An intentionally broken exercise containing a single function (`clamp.mjs`) and three test cases (`clamp.test.mjs`) [docs/examples.md:10-10]. It requires no external dependencies and can be run via the CLI [docs/examples.md:12-14]:
  ```bash
  node /absolute/path/to/minimax-code/dist/cli.js
  ```
- **`examples/pocket-pet`:** A complete visual desktop pet walkthrough demonstrating multi-turn prompt iterations (adding focus timers and long-press interactions) [docs/examples.md:3-3].

Sources: `docs/examples.md:1-14`

---

## 5. Accounts, Data Storage, and Configuration

MiniMax Code stores session histories, provider profiles (`config.yaml`), logs, and OAuth tokens in a designated user data directory [docs/installation.md:76-84].

- **Default Data Directory:** Both published npm packages and source builds default to `~/.minimax` (or `~/.minimax-<profile>` when a profile is selected) [docs/installation.md:76-81].
- **Environment Overrides:** Set appropriate directory variables to redirect state storage for isolated test environments [docs/installation.md:76-76].
- **File Permissions:** POSIX systems enforce `0600` access modes on configuration files containing sensitive API keys [docs/examples.md:76-76].

Sources: `docs/installation.md:76-84`, `docs/examples.md:76-76`

---

## 6. Mapping Natural Language to Code Entity Space

The following diagrams bridge natural language concepts to their concrete code implementations across installation, provider onboarding, and model resolution.

### Diagram 1: Installation, Environment Validation, and Build Pipeline
```mermaid
flowchart TB
  User["UserWorkspace"] -->|ClonesRepo| GitClone["git clone minimax-code [docs/installation.md:49-50]"]
  GitClone --> Corepack["corepack prepare pnpm@9.12.0 [docs/installation.md:51-52]"]
  Corepack --> Preflight["node scripts/check-windows-source-location.mjs [docs/installation.md:53-53]"]
  Preflight -->|ValidatesNTFS| Install["pnpm install --frozen-lockfile [docs/installation.md:54-54]"]
  Install --> Build["pnpm build [docs/installation.md:55-55]"]
  Build --> DistArtifact["dist/cli.js Output"]
  DistArtifact --> RunCLI["node dist/cli.js [docs/installation.md:67-68]"]
```
Sources: `docs/installation.md:49-68`

### Diagram 2: Provider Onboarding, Connection Testing, and Model Resolution
```mermaid
flowchart TB
  TUI["TuiProviderOnboarding [packages/tui/src/tui/features/provider/onboarding.ts:78-78]"] -->|SubmitsCandidate| SaveInput["McodeSaveProviderCandidateInput [packages/tui/src/provider/contract.ts:150-161]"]
  SaveInput --> Tester["ModelConnectionTester [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts]"]
  Tester -->|SendsPing| UpstreamLLM["Upstream Model Provider API"]
  UpstreamLLM -->|ReturnsResponse| Resolver["LocalModelResolver [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts]"]
  Resolver -->|ResolvesLimits| ModelRef["modelRefForModel() [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts]"]
```
Sources: `packages/tui/src/tui/features/provider/onboarding.ts:78-78`, `packages/tui/src/provider/contract.ts:150-161`, `packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts`, `packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts`

---

# Page: Repository Layout and Source Boundaries

# Repository Layout and Source Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.test.ts](packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.test.ts)
- [packages/local-runtime-v2/test/integration/compaction-openai-transport.integration.test.ts](packages/local-runtime-v2/test/integration/compaction-openai-transport.integration.test.ts)
- [packages/tui/package.json](packages/tui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)
- [third_party/pi-mono/MINIMAX_CHANGES.md](third_party/pi-mono/MINIMAX_CHANGES.md)
- [third_party/pi-mono/packages/ai/src/providers/openai-completions.ts](third_party/pi-mono/packages/ai/src/providers/openai-completions.ts)
- [third_party/pi-mono/packages/ai/test/openai-completions-empty-tools.test.ts](third_party/pi-mono/packages/ai/test/openai-completions-empty-tools.test.ts)

</details>



This page details the structural layout of the `minimax-code` monorepository, focusing on workspace packages, `@mavis/*` naming conventions, dependency direction rules, the public-source inventory mechanism, and third-party forks such as `third_party/pi-mono` and sandbox runtimes.

---

## Workspace Packages and Naming Conventions

The `minimax-code` monorepository is managed via `pnpm` workspaces [package.json:7-7](). Private workspace packages inside the repository follow the `@mavis/*` naming convention [packages/tui/package.json:25-29]() (or `@minimax/code` [packages/tui/package.json:2-2]() for the primary TUI product entry point). These packages are resolved directly from source during local development and builds rather than being published as independent artifacts to public npm registries.

The monorepo root configures workspace settings and scripts [package.json:1-77](), while individual package manifests under `packages/` declare their interdependencies using workspace specifiers (e.g., `"workspace:*"` or `"workspace:^"`) [pnpm-lock.yaml:78-105]().

```mermaid
graph TD
    Root["minimax-code (package.json)"] --> TUI["@minimax/code (packages/tui/src/index.ts)"]
    Root --> LR2["@mavis/local-runtime-v2 (packages/local-runtime-v2/src/index.ts)"]
    Root --> AC["@mavis/agent-core (packages/agent-core/src/index.ts)"]
    Root --> Proto["@mavis/protocol (packages/protocol/src/index.ts)"]
    Root --> Shared["@mavis/shared (packages/shared/src/index.ts)"]
    
    TUI -. "Workspace Dependency" .-> LR2
    LR2 -. "Workspace Dependency" .-> AC
    AC -. "Workspace Dependency" .-> Proto
    AC -. "Workspace Dependency" .-> Shared

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style TUI fill:#fff,stroke:#333,stroke-width:2px
    style LR2 fill:#fff,stroke:#333,stroke-width:2px
    style AC fill:#fff,stroke:#333,stroke-width:2px
    style Proto fill:#fff,stroke:#333,stroke-width:2px
    style Shared fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Workspace Dependency Graph and Package Relationships**

Sources:
- [package.json:1-77]()
- [packages/tui/package.json:22-45]()
- [pnpm-lock.yaml:78-105]()

---

## Layered Architecture and Dependency Direction Rules

The codebase enforces strict dependency direction rules to maintain clean boundaries between product entry points, runtime services, core execution engines, and third-party vendor layers.

| Layer | Path / Module | Role & Responsibilities | Dependency Rules |
| :--- | :--- | :--- | :--- |
| **Product Entry / UI** | `packages/tui` [packages/tui/package.json:1-61]() | Interactive TUI, command line interface, headless runner, and ACP adapters. | Depends on runtime services and shared libraries. Cannot be depended on by core modules. |
| **Runtime Layer** | `packages/local-runtime-v2` [packages/local-runtime-v2/package.json:1-129]() | In-process product entry point, session/turn orchestration, compaction, and application services. | Depends on agent cores, plugins, and protocol definitions. |
| **Agent Core & Protocol** | `packages/agent-core`, `packages/protocol` [packages/agent-core/src/index.ts:34]() | Turn runner, tool bindings, event bridging, and message type definitions. | Pure execution logic; depends only on third-party primitives and shared utilities. |
| **Vendor Layer** | `third_party/pi-mono`, `third_party/sandbox-runtime` [third_party/pi-mono/MINIMAX_CHANGES.md:1-10]() | Vendored upstream agent loops, AI transport layers, and OS sandbox backends. | Isolated vendor sources; patched locally via documented change ledgers. |

```mermaid
graph TD
    UI["@minimax/code (packages/tui/src/index.ts)"] --> Runtime["@mavis/local-runtime-v2 (packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.ts)"]
    Runtime --> AgentCore["@mavis/agent-core (packages/agent-core/src/index.ts)"]
    AgentCore --> Protocol["@mavis/protocol (packages/protocol/src/index.ts)"]
    AgentCore --> PiMono["@earendil-works/pi-ai (third_party/pi-mono/packages/ai)"]
    Runtime --> Sandbox["@minimax/mcode-sandbox-runtime (third_party/sandbox-runtime)"]

    style UI fill:#fff,stroke:#333,stroke-width:2px
    style Runtime fill:#fff,stroke:#333,stroke-width:2px
    style AgentCore fill:#fff,stroke:#333,stroke-width:2px
    style Protocol fill:#fff,stroke:#333,stroke-width:2px
    style PiMono fill:#fff,stroke:#333,stroke-width:2px
    style Sandbox fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Strict Dependency Flow across Layers**

Sources:
- [packages/tui/package.json:22-45]()
- [packages/local-runtime-v2/package.json:84-117]()
- [packages/agent-core/src/index.ts:34]()
- [third_party/pi-mono/MINIMAX_CHANGES.md:1-10]()

---

## Public-Source Inventory and Verification

To control the public surface area and ensure compliance during releases, the repository maintains an explicit public-source inventory defined in `release/public-source.json` [release/public-source.json:1-40](). 

The verification script `scripts/source-inventory.mjs` runs during the build and verification pipeline (`pnpm verify`) to check:
1. Every file in the repository against the manifest using `filesIn()` [scripts/source-inventory.mjs:30-42]().
2. Root license compliance against the canonical MIT text with reviewed MiniMax attribution [scripts/source-inventory.mjs:46-55]().
3. Absence of internal source text markers or embedded credentials via `internalSourceReference` and `embeddedCredential` [scripts/source-inventory.mjs:9-12]() and [scripts/source-inventory.mjs:64-67]().
4. Validity of workspace package manifests and exports [scripts/source-inventory.mjs:70-103]().
5. Native helper integrity against `third_party/sandbox-runtime/native-integrity.json` hashes [scripts/source-inventory.mjs:104-116]().
6. Plugin contract adherence through `validatePluginContract()` [scripts/source-inventory.mjs:121-125]().

```mermaid
graph TD
    Verify["scripts/source-inventory.mjs"] --> CheckFiles["filesIn directory traversal"]
    Verify --> CheckLicense["Root LICENSE SHA-256 validation"]
    Verify --> CheckSecrets["internalSourceReference and embeddedCredential scan"]
    Verify --> CheckExports["Manifest export resolution checks"]
    Verify --> CheckNative["native-integrity.json SHA-256 verification"]
    Verify --> CheckPlugin["validatePluginContract execution"]

    style Verify fill:#fff,stroke:#333,stroke-width:2px
    style CheckFiles fill:#fff,stroke:#333,stroke-width:2px
    style CheckLicense fill:#fff,stroke:#333,stroke-width:2px
    style CheckSecrets fill:#fff,stroke:#333,stroke-width:2px
    style CheckExports fill:#fff,stroke:#333,stroke-width:2px
    style CheckNative fill:#fff,stroke:#333,stroke-width:2px
    style CheckPlugin fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Source Inventory Validation Pipeline**

Sources:
- [release/public-source.json:1-40]()
- [scripts/source-inventory.mjs:1-150]()
- [scripts/verify.mjs:40-42]()

---

## Third-Party Forks: pi-mono and sandbox-runtime

The repository vendors two core upstream modules under `third_party/`:
- **`third_party/pi-mono`**: Vendored upstream agent and model protocol packages (`@earendil-works/pi-agent-core`, `@earendil-works/pi-ai`, `@earendil-works/pi-coding-agent`) [pnpm-lock.yaml:78-88](). Local modifications and patches are tracked in `third_party/pi-mono/MINIMAX_CHANGES.md` [third_party/pi-mono/MINIMAX_CHANGES.md:1-15](), addressing items such as configurable text truncation for read tools in `src/core/tools/read.ts` [third_party/pi-mono/MINIMAX_CHANGES.md:16-24](), Anthropic stream completion guards in `iterateAnthropicEvents` [third_party/pi-mono/MINIMAX_CHANGES.md:25-33](), and safe integer preservation in tool argument parsing via `parseStreamingJson` [third_party/pi-mono/MINIMAX_CHANGES.md:34-41]() and [third_party/pi-mono/packages/ai/src/providers/openai-completions.ts:34]().
- **`third_party/sandbox-runtime`**: Vendored native execution sandbox framework supporting macOS seatbelt backends and integrity verification checks [scripts/source-inventory.mjs:104-116]().

Sources:
- [third_party/pi-mono/MINIMAX_CHANGES.md:1-45]()
- [pnpm-lock.yaml:78-88]()
- [scripts/source-inventory.mjs:104-116]()
- [third_party/pi-mono/packages/ai/src/providers/openai-completions.ts:34]()

---

# Page: TUI Capabilities Reference

# TUI Capabilities Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [release/public-source.json](release/public-source.json)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



## Purpose and Scope

This page documents the user-facing feature surface, configuration schemas, terminal protocols, output metrics, and execution behaviors of the MiniMax coding agent Terminal User Interface (TUI). It covers configuration blocks in `config.yaml`, command-line flags, OSC 7501 program status reporting, output speed calculations, Programmatic Tool Calling (PTC), and request media budgets as specified in the capability baseline.

Sources: `docs/tui-capabilities.md:1-4`, `docs/tui-capabilities.md:41-57` []()

---

## 1. Configuration Blocks and `config.yaml`

The TUI and agent host behaviors are configured via a hierarchical `config.yaml` located within the MiniMax application data directory. The `tui` block governs presentation rules, title decoration, notification triggers, and program status signaling.

```yaml
tui:
  terminalTitle: [status, session-name, app-name]
  programStatus: true
  notifications:
    when: unfocused
    method: auto
    events: [turn-complete, turn-failed, permission-required, question-required]
```

### Configuration Parameters
* **`terminalTitle`**: An array controlling terminal window title components. Supported items include `status`, `session-name`, `project-name`, and `app-name`. Setting this to `null` or `[]` disables title updates (`docs/tui-capabilities.md:43-54` []()).
* **`programStatus`**: A boolean flag enabling or disabling terminal program status updates via OSC 7501 (`docs/tui-capabilities.md:32-34` []()).
* **`notifications.when`**: Acceptance criteria for desktop notifications (`unfocused`, `always`, `never`) (`docs/tui-capabilities.md:55` []()).
* **`notifications.method`**: Transport method for notifications (`auto`, `osc9`, `osc777`, `bel`) (`docs/tui-capabilities.md:55-56` []()).
* **`notifications.events`**: Filter array for event triggers (`turn-complete`, `turn-failed`, `permission-required`, `question-required`). Omitting the array defaults to enabling all four events (`docs/tui-capabilities.md:56-57` []()).

Sources: `docs/tui-capabilities.md:41-57` []()

---

## 2. Terminal Status and OSC 7501 Integration

The interactive TUI emits [OSC 7501 program status](https://www.superlogical.com/rex/docs/build/program-status) sequences using the application identifier `app=mcode`. This permits terminal multiplexers and host window managers to reflect real-time session health without parsing raw output text.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NC["User Session Status Change"] --> TCC["TuiChatController"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    TCC -->|"emits state"| O75["Osc7501Emitter"]
    O75 -->|"writes sequence"| ST["Stdout / Terminal"]
    ST -->|"OSC 7501"| TM["Terminal Multiplexer"]
    end
```
*Diagram Title: OSC 7501 Status Flow Bridging Natural Language and Code Entities*

### Status States
* **`idle`**: Ready for input, or after cancellation/suspension (`docs/tui-capabilities.md:21-25` []()).
* **`working`**: Actively processing turns or running tool streams (`docs/tui-capabilities.md:21-25` []()).
* **`done`**: Turn successfully finished (`docs/tui-capabilities.md:21-25` []()).
* **`error`**: Fatal or non-fatal unhandled turn error (`docs/tui-capabilities.md:21-25` []()).
* **`blocked`**: Awaiting user permission, a clarifying question, or sign-in login (`docs/tui-capabilities.md:21-25` []()).

Sources: `docs/tui-capabilities.md:19-35` [](), `packages/tui/src/tui/app.ts:72-133` []()

---

## 3. Output Speed and Performance Metrics

The activity line and completed-turn summary calculate tokens per second to provide performance feedback during generation (`docs/tui-capabilities.md:5-17` []()).

### Calculation Rules
* **Timing Window**: Begins at the first nonempty text, reasoning, or tool token and concludes when the model finishes. First-token wait times and external tool execution durations are excluded (`docs/tui-capabilities.md:7-10` []()).
* **Rounding**: Values below `10 tok/s` are formatted with one decimal place; higher values are rounded to nearest integers (`docs/tui-capabilities.md:15-16` []()).
* **Resetting**: Multi-response turns accumulate total tokens divided by total generation time. New user inputs reset the sample collection (`docs/tui-capabilities.md:10-14` []()).

Sources: `docs/tui-capabilities.md:5-18` []()

---

## 4. Advanced Execution Support: PTC and Media Budgets

Programmatic Tool Calling (PTC) and media budget handling allow the agent runtime to safely execute sub-routines and manage payload limits inside restricted environments.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    RQ["User Turn Request with Images/Files"] --> TR["PiTurnRunner"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    TR -->|"invokes"| PTC["PtcToolExecutor"]
    PTC -->|"checks constraints"| IL["RequestImageLimit"]
    PTC -->|"allocates context"| TCS["ToolContextSize"]
    TCS -->|"executes"| BS["BashSubprocessEnv"]
    end
```
*Diagram Title: PTC and Media Budget Execution Pipeline*

### Key Execution Components
* **`packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts`**: Coordinates Programmatic Tool Calling child execution loops and output aggregation (`packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-50` []()).
* **`packages/agent-core/src/pi-turn-runner/request-image-limit.ts`**: Validates image payloads and dimensions against configured request media budgets (`packages/agent-core/src/pi-turn-runner/request-image-limit.ts:1-40` []()).
* **`packages/agent-core/src/pi-turn-runner/tool-context-size.ts`**: Computes token overhead allocations for tool definitions loaded into session state (`packages/agent-core/src/pi-turn-runner/tool-context-size.ts:1-30` []()).

Sources: `packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-50` [], `packages/agent-core/src/pi-turn-runner/request-image-limit.ts:1-40` [], `packages/agent-core/src/pi-turn-runner/tool-context-size.ts:1-30` []()

---

# Page: Agent Core Architecture

# Agent Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/pi-turn-runner/hooks.ts](packages/agent-core/src/pi-turn-runner/hooks.ts)
- [packages/agent-core/src/pi-turn-runner/llm.ts](packages/agent-core/src/pi-turn-runner/llm.ts)
- [packages/agent-core/src/pi-turn-runner/turn.ts](packages/agent-core/src/pi-turn-runner/turn.ts)
- [packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts](packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts)
- [packages/shared/src/llm-error-classifier.ts](packages/shared/src/llm-error-classifier.ts)

</details>



This page provides a high-level overview of the core components within the `packages/agent-core` package, which forms the heart of the MiniMax coding agent's execution engine. It covers the agent's turn runner, protocol types, tool management, and the event bridging mechanism. Each section briefly introduces the concept and links to a dedicated child page for in-depth technical details.

The `packages/agent-core` package is designed as a pure TypeScript core, intentionally avoiding side effects like direct filesystem access, process spawning, or HTTP serving. These host-dependent I/O capabilities are delegated to runtime packages such as `local-runtime` or `cloud-runtime` `[packages/agent-core/src/index.ts:1-15]()`. This clear separation ensures that agent logic remains portable and highly testable.

Sources:
- `[packages/agent-core/src/index.ts:1-15]()`

## Pi Turn Runner

The Pi Turn Runner orchestrates the execution loop for a single agent "turn." It manages state initialization via `turnState` `[packages/agent-core/src/pi-turn-runner/turn.ts:122-168]`, coordinates hooks (`PiBeforeLlmCallHook`, etc.) `[packages/agent-core/src/pi-turn-runner/hooks.ts:155-157]`, handles model request configuration through `composeStreamFn` `[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]`, and oversees recovery and retry behavior. 

For details, see [Pi Turn Runner](#2.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        AT["Agent Turn Execution"] --> TH["Turn State & Hooks"]
        AT --> LC["LLM Streaming & Retry"]
    end
    subgraph "Code Entity Space"
        TH --> T["turnState (packages/agent-core/src/pi-turn-runner/turn.ts)"]
        TH --> H["PiBeforeLlmCallHook (packages/agent-core/src/pi-turn-runner/hooks.ts)"]
        LC --> L["composeStreamFn (packages/agent-core/src/pi-turn-runner/llm.ts)"]
        LC --> R["withLLMRetry (packages/agent-core/src/pi-turn-runner/llm-retry.ts)"]
    end
```
Sources:
- `[packages/agent-core/src/pi-turn-runner/agent.ts:1-117]()`
- `[packages/agent-core/src/pi-turn-runner/turn.ts:122-168]()`
- `[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]()`
- `[packages/agent-core/src/pi-turn-runner/hooks.ts:155-157]()`

## Protocol and Event Model

The protocol and event model defines shared contracts for agent communication, runtime messages, error reasons (`LLM_ERROR_REASONS`) `[packages/shared/src/llm-error-classifier.ts:32-51]`, and context usage accounting. These types ensure consistent telemetry and state exchange across the core and upper runtime layers.

For details, see [Protocol and Event Model](#2.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        PEM["Protocol and Event Model"] --> AMS["Agent Message Schemas"]
        PEM --> RES["Runtime Event Schemas"]
        PEM --> CUA["Context Usage Accounting"]
    end
    subgraph "Code Entity Space"
        PEM --> PL["packages/protocol/src/local.ts"]
        PEM --> EC["LLM_ERROR_REASONS (packages/shared/src/llm-error-classifier.ts)"]
    end
```
Sources:
- `[packages/agent-core/package.json:13-22]()`
- `[packages/protocol/src/local.ts:1-100]()`
- `[packages/shared/src/llm-error-classifier.ts:32-51]()`

## Event Bridge

The Event Bridge translates low-level internal runtime events into structured UI-facing events. It handles runtime warnings, display sanitization, and maps hook actions to readable transcript updates, bridging the gap between agent core operations and user interfaces.

For details, see [Event Bridge](#2.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        IRE["Internal Runtime Events"] --> EB["Event Bridge Transformation"]
        EB --> CON["Converters"]
        EB --> SAN["Display Sanitization"]
        EB --> UIE["UI-Facing Events"]
    end
    subgraph "Code Entity Space"
        EB --> EBI["packages/agent-core/src/event-bridge/index.ts"]
    end
```
Sources:
- `[packages/agent-core/package.json:24-27]()`
- `[packages/agent-core/src/event-bridge/index.ts:1-50]()`

## Tool Definition and Binding

Tools are declared, validated, and bound for agent usage within `packages/agent-core/src/tools`. This layer manages tool schemas, execution environments (such as bash subprocess bindings), and input parameters.

For details, see [Tool Definition and Binding](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TD["Tool Definition & Binding"] --> DEF["Schema Definition"]
        TD --> BIN["Runtime Binding"]
        TD --> BASH["Subprocess Environment"]
    end
    subgraph "Code Entity Space"
        TD --> TIDX["packages/agent-core/src/tools/index.ts"]
        TD --> BSE["packages/agent-core/src/bash-subprocess-env.ts"]
        TD --> PR["packages/agent-core/src/prompt-read.ts"]
    end
```
Sources:
- `[packages/agent-core/package.json:32-43]()`
- `[packages/agent-core/src/tools/index.ts:1-40]()`

---

# Page: Pi Turn Runner

# Pi Turn Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/pi-turn-runner/hooks.ts](packages/agent-core/src/pi-turn-runner/hooks.ts)
- [packages/agent-core/src/pi-turn-runner/llm-retry.ts](packages/agent-core/src/pi-turn-runner/llm-retry.ts)
- [packages/agent-core/src/pi-turn-runner/llm.ts](packages/agent-core/src/pi-turn-runner/llm.ts)
- [packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts](packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts)
- [packages/agent-core/src/pi-turn-runner/request-image-limit.ts](packages/agent-core/src/pi-turn-runner/request-image-limit.ts)
- [packages/agent-core/src/pi-turn-runner/turn.ts](packages/agent-core/src/pi-turn-runner/turn.ts)
- [packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts](packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts)
- [packages/agent-core/test/unit/pi-turn-runner/request-image-limit.test.ts](packages/agent-core/test/unit/pi-turn-runner/request-image-limit.test.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.ts](packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.ts)
- [packages/shared/src/llm-error-classifier.ts](packages/shared/src/llm-error-classifier.ts)

</details>



The **Pi Turn Runner** is the core execution loop module of the MiniMax coding agent (`mcode`) located in `packages/agent-core/src/pi-turn-runner`. It orchestrates the processing of a single "turn" of interaction with the AI model, including user input management, message history handling, LLM calls and retries, invoking tools, applying transformations/hooks, handling metrics and event bridging, and applying runtime defaults. This leaf-level module integrates key components: `agent.ts`, `turn.ts`, `pi-turn-runner.ts`, `history.ts`, `hooks.ts`, `metrics.ts`, LLM call handling and retrying (`llm.ts`, `llm-retry.ts`), defaults, assembly fingerprinting for cache keys, and tool context sizing.

Sources: `[packages/agent-core/src/pi-turn-runner/turn.ts:1-168](), [packages/agent-core/src/pi-turn-runner/llm.ts:1-53]()`

---

## Overview and Purpose

The Pi Turn Runner's responsibility is to run the AI agent for one logical "turn" — from receiving user input, reconstructing/canonicalizing the session history, applying any pre-LLM call hooks, issuing provider-bound LLM calls wrapped with retries and metrics, handling the assistant response including tool calls, executing tool runs, and finally emitting terminal state events.

It abstracts complexities such as:
- User message transformation (`[packages/agent-core/src/pi-turn-runner/agent.ts:14-33]()`)
- Agent initialization with configuration (tools, system prompt, model, stream function)
- Event subscription and turn lifecycle event emission
- History persistence and canonicalization
- Hook system for customizable alterations to LLM inputs and outputs (`[packages/agent-core/src/pi-turn-runner/hooks.ts:1-158]()`)
- LLM call composition, stream wrapping, retries, and detailed error handling (`[packages/agent-core/src/pi-turn-runner/llm.ts:22-53](), [packages/agent-core/src/pi-turn-runner/llm-retry.ts:108-152]()`)
- Stream watchdog timeouts (`[packages/agent-core/src/pi-turn-runner/llm.ts:45-52]()`)
- Metrics collection for each sub-operation (`[packages/agent-core/src/pi-turn-runner/turn.ts:128]()`)
- Image dimension analysis and filtering to maintain request compatibility (`[packages/agent-core/src/pi-turn-runner/request-image-limit.ts:90-104]()`)

Sources: `[packages/agent-core/src/pi-turn-runner/turn.ts:1-168](), [packages/agent-core/src/pi-turn-runner/hooks.ts:1-158]()`

---

## Data Flow and Core Loop

1. **Input and Initialization**  
   A turn is initiated with inputs encapsulated as a `turnState` (`[packages/agent-core/src/pi-turn-runner/turn.ts:122-168]()`). This includes user messages, system prompts, tools available, the LLM model and API key configuration, and logger/metrics instances.  
   The `newAgent` function converts the ready turn state into a new `Agent` instance from `pi-agent-core`, configuring its system prompt, instruments, and message history `[packages/agent-core/src/pi-turn-runner/agent.ts:35-117]()`.  

2. **Message Canonicalization and History Management**  
   The turn maintains a history instance that manages message replacement and delivery to persistent history observers via hooks. Initial messages are skipped and later history changes invoke callbacks for durability and client synchronization.

3. **Event Subscription and Turn Event Emission**  
   During the turn, event subscriptions listen to internal agent events and transform or filter them before forwarding. Special attention is given to events where after-LLM hooks can decide to continue, replace, retry, or fail the response.

4. **Applying Hooks**  
   Hooks customize or extend the runner behavior:  
   - **Before LLM call hooks** modify, replace, prune, or abort requests just before sending to the LLM via `setLLMHook` (`[packages/agent-core/src/pi-turn-runner/llm.ts:55-154]()`).  
   - **After LLM call hooks** receive the assistant response and can mutate the response, block tool calls, or trigger retries.

5. **LLM Calls, Retry Logic, and Stream Timeouts**  
   LLM calls use the `StreamFn` streaming interface from `pi-agent-core` wrapped via `composeStreamFn` (`[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]()`). The retry logic layer (`[packages/agent-core/src/pi-turn-runner/llm-retry.ts]()`) wraps the provider stream for transient network or model errors according to `DEFAULT_LLM_RETRY_POLICY` (`[packages/agent-core/src/pi-turn-runner/llm-retry.ts:147-152]()`).

6. **Outbound Normalization and Image Limits**  
   Outbound messages are projected via `projectAgentMessagesForModel` (`[packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts:55-105]()`). Requests are checked against per-model image count limits via `limitRequestImages` (`[packages/agent-core/src/pi-turn-runner/request-image-limit.ts:90-104]()`) to guarantee compliance with provider constraints.

Sources: `[packages/agent-core/src/pi-turn-runner/turn.ts:122-168](), [packages/agent-core/src/pi-turn-runner/llm.ts:22-53](), [packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts:55-105]()`

---

## Key Functions and Classes

### `toPiUserMessage` (`[packages/agent-core/src/pi-turn-runner/agent.ts:14-33]()`)
Converts an internal user message format into a `PiUserMessage` suitable for the core `Agent`.

### `newAgent` (`[packages/agent-core/src/pi-turn-runner/agent.ts:35-117]()`)
Constructs and configures the `Agent` instance with system prompts, tools, and stream wrappers.

### `composeStreamFn` (`[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]()`)
Assembles a layered `StreamFn` pipeline applying error shields, output token limits, cache retention, headers, fetch customizers, request boundaries, and stream timeouts.

### Outbound Normalization & Image Limits (`[packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts:55-105](), [packages/agent-core/src/pi-turn-runner/request-image-limit.ts:90-104]()`)
Projects outbound message arrays to prune orphan tool outputs and caps the maximum number of images included per request.

Sources: `[packages/agent-core/src/pi-turn-runner/agent.ts:14-117](), [packages/agent-core/src/pi-turn-runner/llm.ts:22-53](), [packages/agent-core/src/pi-turn-runner/request-image-limit.ts:90-104]()`

---

## Mermaid Diagrams

### Diagram 1: Pi Turn Runner Execution Architecture

```mermaid
flowchart TD
  UserMessageInput[""UserMessageInput""] --> ToPiUserMessage[""toPiUserMessage()""]
  ToPiUserMessage --> NewAgent[""Agent (newAgent)""]
  NewAgent --> PrepareRequest[""prepareRequest / transformContext()""]
  PrepareRequest --> ComposeStream[""composeStreamFn()""]
  ComposeStream --> StreamTimeouts[""withLLMStreamTimeouts()""]
  StreamTimeouts --> RetryWrapper[""withLLMRetry()""]
  RetryWrapper --> StreamFn[""StreamFn (pi-ai)""]
  StreamFn --> ToolExec[""Tool Execution & Event Bridge""]
```

Sources: `[packages/agent-core/src/pi-turn-runner/agent.ts:14-117](), [packages/agent-core/src/pi-turn-runner/llm.ts:22-53]()`

### Diagram 2: Natural Language Space to Code Entity Space — LLM and Retry Handling

```mermaid
graph TD
  NL_LLMCall[""Natural Language: AI Model Execution & Resilience""] --> CE_ComposeStream[""llm.ts: composeStreamFn()""]
  NL_LLMCall --> CE_Timeout[""llm-stream-timeout.ts: withLLMStreamTimeouts()""]
  NL_LLMCall --> CE_Retry[""llm-retry.ts: withLLMRetry()""]
  NL_LLMCall --> CE_Hooks[""llm.ts: setLLMHook()""]
  
  CE_ComposeStream --> CodeEntityCore[""StreamFn Pipeline""]
  CE_Timeout --> CodeEntityCore
  CE_Retry --> CodeEntityCore
  CE_Hooks --> CodeEntityCore
```

Sources: `[packages/agent-core/src/pi-turn-runner/llm.ts:22-154](), [packages/agent-core/src/pi-turn-runner/llm-retry.ts:108-152]()`

### Diagram 3: Natural Language Space to Code Entity Space — Outbound Normalization and Constraints

```mermaid
graph TD
  NL_Normalization[""Natural Language: Message Sanitization and Constraints""] --> CE_ProjectMessages[""outbound-message-normalizer.ts: projectAgentMessagesForModel()""]
  NL_Normalization --> CE_LimitImages[""request-image-limit.ts: limitRequestImages()""]
  NL_Normalization --> CE_ResolveImages[""request-image-limit.ts: resolveMaxImagesPerRequest()""]
  
  CE_ProjectMessages --> CodeEntityNorm[""Provider-Bound Payload""]
  CE_LimitImages --> CodeEntityNorm
  CE_ResolveImages --> CodeEntityNorm
```

Sources: `[packages/agent-core/src/pi-turn-runner/outbound-message-normalizer.ts:55-105](), [packages/agent-core/src/pi-turn-runner/request-image-limit.ts:68-104]()`

---

## Detailed Topic Summaries

### Stream Timeouts and Watchdogs
The runner implements dual watchdog timers via `withLLMStreamTimeouts` (`[packages/agent-core/src/pi-turn-runner/llm-stream-timeout.ts:76-185]()`):
- **First Event Timeout (`firstEventTimeoutMs`)**: Bounds the time elapsed waiting for the initial response chunk (default 300 seconds).
- **Stream Idle Timeout (`idleTimeoutMs`)**: Bounds the maximum silence gap between consecutive incremental stream events (default 60 minutes).

Sources: `[packages/agent-core/src/pi-turn-runner/llm.ts:45-52]()`

### Error Classification and Retries
LLM failures are processed through shared classifiers (`[packages/shared/src/llm-error-classifier.ts:32-52]()`) which categorize rejections (rate limits, context overflows, or image limits) to determine retry eligibility or trigger fail-closed behavior.

Sources: `[packages/shared/src/llm-error-classifier.ts:32-52]()`

---

# Page: Protocol and Event Model

# Protocol and Event Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/hook-system-message-tui.png](docs/assets/hook-system-message-tui.png)
- [docs/hooks.md](docs/hooks.md)
- [packages/agent-core/src/event-bridge/bridge.ts](packages/agent-core/src/event-bridge/bridge.ts)
- [packages/agent-core/src/event-bridge/runtime-warning.ts](packages/agent-core/src/event-bridge/runtime-warning.ts)
- [packages/agent-core/src/protocol/agent-message.ts](packages/agent-core/src/protocol/agent-message.ts)
- [packages/agent-core/test/unit/event-bridge/converters.test.ts](packages/agent-core/test/unit/event-bridge/converters.test.ts)
- [packages/agent-core/test/unit/event-bridge/decode-timing.test.ts](packages/agent-core/test/unit/event-bridge/decode-timing.test.ts)
- [packages/local-runtime-v2/src/application/session/content-application.ts](packages/local-runtime-v2/src/application/session/content-application.ts)
- [packages/local-runtime-v2/src/application/session/content-timing.test.ts](packages/local-runtime-v2/src/application/session/content-timing.test.ts)
- [packages/tui/src/runtime/stream-events.ts](packages/tui/src/runtime/stream-events.ts)
- [packages/tui/src/tui/controller/projection/turn-history-projection.ts](packages/tui/src/tui/controller/projection/turn-history-projection.ts)
- [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts](packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts)
- [packages/tui/src/tui/controller/projection/turn-output-rate.ts](packages/tui/src/tui/controller/projection/turn-output-rate.ts)
- [packages/tui/src/tui/rendering/output-rate.ts](packages/tui/src/tui/rendering/output-rate.ts)
- [packages/tui/src/tui/shell/activity-line.ts](packages/tui/src/tui/shell/activity-line.ts)
- [packages/tui/test/unit/tui/controller/projection/turn-output-rate.test.ts](packages/tui/test/unit/tui/controller/projection/turn-output-rate.test.ts)

</details>



This page details the event and message schemas used within the MiniMax agent runtime, how context usage and token output rates are accounted for, and the structure of the core protocol packages (`packages/agent-core/src/protocol` and `packages/protocol`). It covers the types that define communication between agent turns, event streams, and host runtimes.

## Agent Event Model

The `AgentEvent` schema represents the in-process event stream emitted by an agent runtime (such as `pi-agent-core`'s `Agent`) as it progresses through an LLM turn. These are pure types sharing a common vocabulary between the daemon and cloud-runtime without direct dependencies on external runtime binaries.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentRun"] --> B["TurnExecution"]
        B --> C["AssistantResponse"]
        C --> D["ToolExecution"]
    end

    subgraph "CodeEntitySpace"
        E["AgentStartEvent"] --> F["TurnStartEvent"]
        F --> G["MessageStartEvent"]
        G --> H["MessageUpdateEvent"]
        H --> I["MessageEndEvent"]
        I --> J["ToolExecutionStartEvent"]
        J --> K["ToolExecutionEndEvent"]
        K --> L["TurnEndEvent"]
        L --> M["AgentEndEvent"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    C -.-> H
    C -.-> I
    D -.-> J
    D -.-> K
```
**Diagram: Agent Event Lifecycle Mapping**
Sources: [packages/agent-core/src/protocol/agent-event.ts:2-161]()

Key `AgentEvent` types include:
*   `AgentStartEvent`: Fired once per `agent.run()` [packages/agent-core/src/protocol/agent-event.ts:70-72]().
*   `AgentEndEvent`: Fired once per `agent.run()` after settlement, containing message logs [packages/agent-core/src/protocol/agent-event.ts:75-79]().
*   `TurnStartEvent`: Signals the opening of a single LLM turn [packages/agent-core/src/protocol/agent-event.ts:82-84]().
*   `TurnEndEvent`: Signals the closing of an LLM turn, carrying the final assistant message and tool results [packages/agent-core/src/protocol/agent-event.ts:87-94]().
*   `MessageStartEvent`: Indicates an assistant message handle has been opened [packages/agent-core/src/protocol/agent-event.ts:97-100]().
*   `MessageUpdateEvent`: Carries streaming deltas for the in-flight assistant message [packages/agent-core/src/protocol/agent-event.ts:103-107]().
*   `MessageEndEvent`: Indicates the assistant message body is finalized [packages/agent-core/src/protocol/agent-event.ts:110-113]().
*   `ToolExecutionStartEvent`: Fired when a tool dispatch begins [packages/agent-core/src/protocol/agent-event.ts:116-121]().
*   `ToolExecutionUpdateEvent`: Reports partial progress or streaming updates from a tool [packages/agent-core/src/protocol/agent-event.ts:124-133]().
*   `ToolExecutionEndEvent`: Signals a tool dispatch has resolved, carrying the final result [packages/agent-core/src/protocol/agent-event.ts:136-142]().

Sources:
*   [packages/agent-core/src/protocol/agent-event.ts:2-161]()

---

## Agent Message Protocol

The `agent-message.ts` module defines agent message protocol types including `AgentMessage` for complete assistant turns and `AgentMessageChunk` for streaming deltas [packages/agent-core/src/protocol/agent-message.ts:1-20]().

### `RespDataType`

The `RespDataType` enum defines logical type tags for `RespData` envelope frames, distinguishing complete messages from streaming chunks and heartbeats [packages/agent-core/src/protocol/agent-message.ts:27-35]().

| Value | Description |
| :---- | :---------- |
| `AgentMessage` | Complete `AgentMessage` (closed turn) |
| `AgentMessageChunk` | Streaming `AgentMessageChunk` (delta) |
| `Heartbeat` | Liveness ping — no payload |

### `ToolCallStatus`

The `ToolCallStatus` enum tracks the execution lifecycle stage of tool calls [packages/agent-core/src/protocol/agent-message.ts:43-50]().

| Value | Description |
| :---- | :---------- |
| `Start` | Host dispatching the tool for execution |
| `Finished` | Tool execution completed successfully |
| `Failed` | Tool execution failed |
| `Preparing` | Model-side argument streaming phase |
| `Prepared` | Arguments fully generated, awaiting dispatch |

### `TokenUsage` and `MessageKind`

`TokenUsage` captures metrics rolled into a turn-level message, including total tokens, input/output tokens, request duration, and cache statistics [packages/agent-core/src/protocol/agent-message.ts:123-148](). `MessageKind` defines background lifecycle flags such as `compaction_start`, `compaction`, `compaction_failed`, and review activities [packages/agent-core/src/protocol/agent-message.ts:97-108]().

Sources:
*   [packages/agent-core/src/protocol/agent-message.ts:1-176]()

---

## Context Usage Accounting

The `context-usage.ts` file structures context usage accounting across different prompt components [packages/agent-core/src/protocol/context-usage.ts:1-28]().

### `CONTEXT_USAGE_COMPONENT_KINDS`

Identifies the categories of prompt consumption:
*   `SYSTEM_PROMPT`: Base instructions and prompt prefixes
*   `MEMORY`: Injected agent memory blocks
*   `TOOLS`: Declarations for tool execution catalogs
*   `SKILLS`: Loaded skill packages
*   `MESSAGES`: Conversation transcript tokens
*   `OTHER`: Miscellaneous overhead

Sources:
*   [packages/agent-core/src/protocol/context-usage.ts:1-28]()

---

## Protocol Package and Runtime Events

The `packages/agent-core/src/protocol` directory organizes core protocol components into discrete modules [packages/agent-core/src/protocol/index.ts:1-11]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["index.ts"] --> B["agent-message.ts"]
        A --> C["agent-event.ts"]
        A --> D["context-usage.ts"]
        A --> E["runtime-event.ts"]
    end

    subgraph "NaturalLanguageSpace"
        F["WireSerialization"]
        G["InProcessAgentLoop"]
        H["ContextAccounting"]
        I["CanonicalRuntimeEvents"]
    end

    B -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
```
**Diagram: Protocol Module Architecture**
Sources:
*   [packages/agent-core/src/protocol/index.ts:1-11]()
*   [packages/agent-core/src/protocol/runtime-event.ts:1-186]()

### `runtime-event.ts`

Bridges `@mavis/protocol` Thrift-generated structures into internal `agent-core` representations [packages/agent-core/src/protocol/runtime-event.ts:1-35](). It defines a unified `IRuntimeEvent` with a numeric `RuntimeEventType` enum rather than a discriminated union, alongside helper types like `RuntimeToolCall` and `RuntimeMessage` [packages/agent-core/src/protocol/runtime-event.ts:9-161]().

Sources:
*   [packages/agent-core/src/protocol/runtime-event.ts:1-186]()

---

## Event Bridge Architecture

The `EventBridge` class (`packages/agent-core/src/event-bridge/bridge.ts`) transforms raw `AgentEvent` streams into canonical `RuntimeEvent[]` payloads [packages/agent-core/src/event-bridge/bridge.ts:1-160](). It handles per-turn state management, including active assistant `message_id` allocation, chunk indexing, thinking duration measurement, and tool timing captures.

The bridge operates as a stateless transformer per turn, tracking chunk counters and timing intervals [packages/agent-core/src/event-bridge/bridge.ts:1-53](). It ensures that decode duration statistics omit tool execution wall-clock time by deferring the completion message until all `tool_execution_end` events for that message have arrived [packages/agent-core/src/event-bridge/bridge.ts:145-161]().

Sources:
*   [packages/agent-core/src/event-bridge/bridge.ts:1-160]()
*   [packages/agent-core/test/unit/event-bridge/decode-timing.test.ts:1-136]()

---

## Runtime Warnings and Hook System Messages

Runtime components emit durable, user-visible warnings and notices that bypass model context ingestion via `buildRuntimeWarningEvent` (`packages/agent-core/src/event-bridge/runtime-warning.ts`). These events carry `MsgType.SystemEvent` with structured JSON payloads containing categories such as `runtime.warning` and source `plugin-hook` [packages/agent-core/src/event-bridge/runtime-warning.ts:34-62]().

In the TUI layer, `projectHookSystemMessage` (`packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts`) transforms these warnings into presentation-only transcript cells, ensuring notices like `Hook · Stop` appear after assistant responses without polluting downstream prompt history or exports [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:5-37](), [docs/hooks.md:35-54]().

Sources:
*   [packages/agent-core/src/event-bridge/runtime-warning.ts:1-62]()
*   [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37]()
*   [docs/hooks.md:1-70]()

---

## Turn Output Rate and Decode Accounting

The TUI computes provider throughput via `TuiTurnOutputRate` (`packages/tui/src/tui/controller/projection/turn-output-rate.ts`). It divides accumulated output tokens by verified model decode duration milliseconds while filtering out tool execution wall-clock intervals and handling upstream buffered bursts (`bufferedBurst`) [packages/tui/src/tui/controller/projection/turn-output-rate.ts:8-87]().

Sources:
*   [packages/tui/src/tui/controller/projection/turn-output-rate.ts:1-87]()
*   [packages/tui/test/unit/tui/controller/projection/turn-output-rate.test.ts:1-234]()

---

# Page: Event Bridge

# Event Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/hook-system-message-tui.png](docs/assets/hook-system-message-tui.png)
- [docs/hooks.md](docs/hooks.md)
- [packages/agent-core/src/event-bridge/bridge.ts](packages/agent-core/src/event-bridge/bridge.ts)
- [packages/agent-core/src/event-bridge/runtime-warning.ts](packages/agent-core/src/event-bridge/runtime-warning.ts)
- [packages/agent-core/src/protocol/agent-message.ts](packages/agent-core/src/protocol/agent-message.ts)
- [packages/agent-core/test/unit/event-bridge/converters.test.ts](packages/agent-core/test/unit/event-bridge/converters.test.ts)
- [packages/agent-core/test/unit/event-bridge/decode-timing.test.ts](packages/agent-core/test/unit/event-bridge/decode-timing.test.ts)
- [packages/local-runtime-v2/src/application/session/content-application.ts](packages/local-runtime-v2/src/application/session/content-application.ts)
- [packages/local-runtime-v2/src/application/session/content-timing.test.ts](packages/local-runtime-v2/src/application/session/content-timing.test.ts)
- [packages/tui/src/runtime/stream-events.ts](packages/tui/src/runtime/stream-events.ts)
- [packages/tui/src/tui/controller/projection/turn-history-projection.ts](packages/tui/src/tui/controller/projection/turn-history-projection.ts)
- [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts](packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts)
- [packages/tui/src/tui/controller/projection/turn-output-rate.ts](packages/tui/src/tui/controller/projection/turn-output-rate.ts)
- [packages/tui/src/tui/rendering/output-rate.ts](packages/tui/src/tui/rendering/output-rate.ts)
- [packages/tui/src/tui/shell/activity-line.ts](packages/tui/src/tui/shell/activity-line.ts)
- [packages/tui/test/unit/tui/controller/projection/turn-output-rate.test.ts](packages/tui/test/unit/tui/controller/projection/turn-output-rate.test.ts)

</details>



This page documents the **Event Bridge** subsystem within the `@mavis/agent-core` package. The Event Bridge is responsible for converting internal runtime events from the Pi agent execution engine into canonical UI-facing events consumed by Minimax frontends and other host layers. It manages event transformation, message tracking, display sanitization, tool-call attribution, runtime warning emission, and hook message projection.

The Event Bridge is a **leaf page** (no children) focused on the technical implementation and workflow of this transformation layer inside the agent core.

---

## 2.3.1 Purpose and Scope

The purpose of the Event Bridge is to:

- Convert the stream of Pi `AgentEvent`s generated by the MiniMax Pi turn runner into a canonical set of `RuntimeEvent` frames (`packages/agent-core/src/event-bridge/bridge.ts:1-53`()).
- Provide a **per-turn** transformation instance that tracks message chunking, assistant message ID allocation, chunk sequencing, thinking deltas, and timing (`packages/agent-core/src/event-bridge/bridge.ts:1-161`()).
- Emit events suitable for UI consumption, shaping them into a standardized wire protocol.
- Support response data transformation via host hooks for custom serialization or filtering (`packages/agent-core/src/event-bridge/bridge.ts:46-48`()).
- Provide display-layer sanitization to strip inline multimedia payloads that would bloat UI channels (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`()).
- Emit durable runtime warning events outside main assistant messages (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`()).
- Project hook system messages and runtime warnings into UI transcript cells (`packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()).
- Handle terminal turn statuses with proper error classification and codes (`packages/agent-core/src/event-bridge/bridge.ts:111-143`()).

The Event Bridge itself is **stateless across turns** — a new instance is created per Pi turn run. It is **not thread-safe** but is designed for single-turn serial feeding of events (`packages/agent-core/src/event-bridge/bridge.ts:38-51`()).

The Event Bridge only handles the **canonical streaming surface** of events (`stream.resp` chunks, assistant message completions, terminal status frames, and debug traces). Side-channels like `message.persisted` events are intentionally outside this layer (`packages/agent-core/src/event-bridge/bridge.ts:15-25`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-143`(), `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

## 2.3.2 Core Class: `EventBridge`

The `EventBridge` class manages the per-turn conversion from Pi `AgentEvent` streams into canonical `RuntimeEvent[]` (`packages/agent-core/src/event-bridge/bridge.ts:1-161`()). 

### Lifecycle

1. Instantiate once per turn: `new EventBridge(context)` (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`()).
2. Feed Pi events one-by-one via `processEvent(event)` (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`()).
3. When a `message_start` event for an assistant message arrives, the bridge returns `requestAssistantMessageId=true` to ask the host to allocate a fresh assistant message ID (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()).
4. The host must call `setActiveAssistantMessageId(id)` before processing further events (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()).
5. Continue feeding events, buffering assistant message deltas if needed (`packages/agent-core/src/event-bridge/bridge.ts:35-37`()).
6. After completion, call one of the terminal methods:
   - `emitCompleted()` — successful completion (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`())
   - `emitAborted()` — user or host aborted (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`())
   - `emitFailed()` — failure with error information (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`())
   
The bridge then emits terminal status frames, final assistant message completions, and any remaining debug traces.

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-161`()

---

### Implementation Details

- Maintains **per-turn state**:
  - `activeAssistantMessageId`: the message ID assigned by the host for the current assistant message (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`()).
  - `chunkIndex`: zero-based incremental counter for message chunks (`packages/agent-core/src/event-bridge/bridge.ts:1-1572`()).
  - Accumulates text and thinking deltas buffering them conservatively while awaiting `message_id` (`packages/agent-core/src/event-bridge/bridge.ts:35-37`()).
  - Timing information: measures thinking duration and decode duration for assistant messages (`packages/agent-core/src/event-bridge/bridge.ts:1-161`(), `packages/agent-core/test/unit/event-bridge/decode-timing.test.ts:1-136`()).
- Produces only canonical events; emits no side-channel events like `message.persisted` (`packages/agent-core/src/event-bridge/bridge.ts:15-25`()).
- Converts multi-part Pi assistant messages containing text, thinking updates, tool calls into distinct runtime protocol chunks (`packages/agent-core/src/event-bridge/converters.ts:1-184`()):
  - `text_delta`
  - `thinking_delta`
  - `tool_call` chunks
  - Completion chunk (`finish` with reason)
- Handles error assistant messages specially, mapping them to runtime error codes with typed session errors (`packages/agent-core/src/event-bridge/bridge.ts:111-143`()).
- Emits runtime warning events as distinct system messages (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`()).
- Projects hook system messages and runtime warnings into UI transcript cells (`packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:15-143`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`(), `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

## 2.3.3 Data Flow and Key Functions

### Overview Diagram of Data Flow from Pi Agent to UI Runtime Events

Title: "Event Bridge Data Flow Architecture"
```mermaid
flowchart TD
  PI["AgentEventStream"] -->|"processEvent"| BRIDGE["EventBridge"]
  BRIDGE -->|"RuntimeEvent[]"| HOST["HostEventSink"]
  HOST --> UI["TuiChatController"]

  subgraph PerTurn["Per Turn Processing"]
    BRIDGE -.-> BUFFER["InternalBuffering"]
    BUFFER -->|"chunks"| CHUNK_BUILDERS["converters.ts"]
    CHUNK_BUILDERS --> EVENTS["RuntimeEventArray"]
  end
```

This diagram illustrates how the `EventBridge` instance converts the raw Pi `AgentEvent` stream into an array of canonical `RuntimeEvent`s for host consumption on a per-turn basis (`packages/agent-core/src/event-bridge/bridge.ts:1-53`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-53`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`()

---

### Key Methods and Modules

- `processEvent(event: AgentEvent): Promise<BridgedEvents>`  
  Processes a Pi `AgentEvent`. Returns an object `{ events: RuntimeEvent[], requestAssistantMessageId?: boolean }`. If an assistant message start lacks a message ID, signals `requestAssistantMessageId` to the host to allocate one (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()).

- `setActiveAssistantMessageId(id: string): void`  
  Called by the host to assign the active assistant message ID before further streaming events can be emitted (`packages/agent-core/src/event-bridge/bridge.ts:28-37`()).

- `emitCompleted(): Promise<RuntimeEvent[]>`  
  Called after all events are fed to emit the completed assistant message frame and terminal `session.status` event indicating success (`packages/agent-core/src/event-bridge/bridge.ts:1-161`()).

- `emitAborted(): RuntimeEvent[]`  
  Called to emit an aborted turn terminal event (`packages/agent-core/src/event-bridge/bridge.ts:1-161`()).

- `emitFailed(message: string, error?: RuntimeProtocolError): RuntimeEvent[]`  
  Called to emit a failed terminal event with error info (`packages/agent-core/src/event-bridge/bridge.ts:1-161`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:26-50`()

---

### Event Conversion Modules (`converters.ts`)

The `converters.ts` module hosts pure functions that convert Pi `AgentEvent` payload fragments into wire-level `RuntimeEvent` frames and build complex messages (`packages/agent-core/src/event-bridge/converters.ts:1-184`()).

- `buildStreamRespEvent()` — Wraps a `RespData` envelope inside a `stream.resp` event (`packages/agent-core/src/event-bridge/converters.ts:1-50`()).
- Chunk builders like `buildTextDeltaChunk()`, `buildThinkingDeltaChunk()`, `buildToolCallChunk()` (`packages/agent-core/src/event-bridge/converters.ts:50-120`()).
- `buildCompletedAssistantMessage()` — Builds the final completed assistant message frame (`packages/agent-core/src/event-bridge/converters.ts:120-184`()).
- Content extraction functions: `extractAssistantText()`, `extractAssistantThinking()`, `extractAssistantToolCalls()`, `extractAssistantUsage()`, `extractAssistantErrorMessage()` (`packages/agent-core/src/event-bridge/converters.ts:1-184`()).

Sources: `packages/agent-core/src/event-bridge/converters.ts:1-184`()

---

### Runtime Warnings and Hook Message Projections

Hosts can emit durable runtime warnings represented as special system events (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`()):
- Via `buildRuntimeWarningEvent()` constructing a system message with `eventType = runtime.warning`, message text, source, optional code, plugin name, and hook event metadata (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`()).
- The UI layer projects these system messages using `projectHookSystemMessage()` in `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts`, sanitizing terminal text and displaying hook notifications (e.g. `Hook · Stop`) without adding them to model context (`packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()).

Sources: `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

## 2.3.4 Natural Language and Code Entity Mapping

### Diagram 1: From Pi Agent Events to Canonical Runtime Events

Title: "Pi Agent Event to Runtime Event Pipeline"
```mermaid
graph LR
  NL_AgentLoop["NaturalLanguage:PiAgentLoop"]
  CE_AgentEventStream["Class:AgentEventStream"]
  CE_EventBridgeInstance["Class:EventBridge"]
  CE_ProcessEvent["Method:processEvent"]
  CE_RequestMsgId["Field:requestAssistantMessageId"]
  CE_SetMsgId["Method:setActiveAssistantMessageId"]
  CE_EventConversion["Module:converters.ts"]
  CE_RuntimeEvents["Type:RuntimeEventArray"]
  NL_UIRuntime["NaturalLanguage:UIRuntimeConsumer"]

  NL_AgentLoop --> CE_AgentEventStream
  CE_AgentEventStream --> CE_EventBridgeInstance
  CE_EventBridgeInstance --> CE_ProcessEvent
  CE_ProcessEvent --> CE_RequestMsgId
  CE_SetMsgId -.-> CE_RequestMsgId
  CE_EventBridgeInstance --> CE_EventConversion
  CE_EventConversion --> CE_RuntimeEvents
  CE_RuntimeEvents --> NL_UIRuntime
```

This diagram shows the core flow from Pi agent event stream through the `EventBridge` instance transformation involving conversion helpers, ending in producing `RuntimeEvent` arrays consumed by the UI runtime layers (`packages/agent-core/src/event-bridge/bridge.ts:1-53`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-53`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`()

---

### Diagram 2: Runtime Warning and Hook Message Projection Pipeline

Title: "Runtime Warning Projection Flow"
```mermaid
graph TB
  NL_PluginHook["NaturalLanguage:PluginHookNotice"]
  CE_BuildWarning["Function:buildRuntimeWarningEvent"]
  CE_SystemMessage["Object:AgentMessage(SystemEvent)"]
  CE_ProjectHook["Function:projectHookSystemMessage"]
  CE_TranscriptCell["Object:TranscriptCell(Warning)"]

  NL_PluginHook --> CE_BuildWarning
  CE_BuildWarning --> CE_SystemMessage
  CE_SystemMessage --> CE_ProjectHook
  CE_ProjectHook --> CE_TranscriptCell
```

This diagram illustrates how plugin hook system messages are constructed via `buildRuntimeWarningEvent` in `packages/agent-core/src/event-bridge/runtime-warning.ts` and projected into UI transcript cells via `projectHookSystemMessage` in `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts` (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()).

Sources: `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

## 2.3.5 Additional Details

### Typed Terminal Error Codes

The Event Bridge maintains a set of typed LLM error codes recognized across UI components to ensure consistent error semantics and localization (`packages/agent-core/src/event-bridge/bridge.ts:136-143`()):
- Usage limit exceeded (`42212`)
- LLM credits exhausted (`50110`)
- Rate limited (`50111`)
- TPM rate limited (`50150`)
- Cluster overloaded (`50151`)

Sources: `packages/agent-core/src/event-bridge/bridge.ts:136-143`()

---

### Message-Id Allocation Contract

As Pi assigns no message IDs for assistant messages, the Event Bridge relies on the host to allocate the message ID (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()). When a `message_start` event for an assistant role is processed, the bridge signals the host to `requestAssistantMessageId` (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()). The host must provide the ID via `setActiveAssistantMessageId` before streaming assistant deltas (`packages/agent-core/src/event-bridge/bridge.ts:26-37`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:26-37`()

---

### Thread Safety and Side-Effects

- The Event Bridge is **not thread-safe** and expects single-threaded/serialized event feeding per turn (`packages/agent-core/src/event-bridge/bridge.ts:38-51`()).
- It only mutates its internal per-turn state (`packages/agent-core/src/event-bridge/bridge.ts:38-51`()).

Sources: `packages/agent-core/src/event-bridge/bridge.ts:38-51`()

---

## 2.3.6 Summary Table of Event Bridge Artifacts

| Concept / Feature               | Code Entity / Export                                   | Description                                                         |
|--------------------------------|-------------------------------------------------------|---------------------------------------------------------------------|
| EventBridge class              | `EventBridge` (`bridge.ts`)                            | Converts Pi `AgentEvent` stream to canonical `RuntimeEvent[]`      |
| Event processing method        | `processEvent(event: AgentEvent): Promise<BridgedEvents>` | Processes single Pi event and returns runtime events               |
| Assistant message ID handling | `requestAssistantMessageId`, `setActiveAssistantMessageId` | Host allocates assistant message ID for streaming                   |
| Conversion pure functions      | `buildTextDeltaChunk()`, `buildCompletedAssistantMessage()` (`converters.ts`) | Build wire-level assistant message chunks                           |
| Runtime warning event builder  | `buildRuntimeWarningEvent()` (`runtime-warning.ts`)   | Build durable system warning messages                                |
| Hook message projection        | `projectHookSystemMessage()` (`turn-hook-message-projection.ts`) | Projects runtime warnings/hook notices into UI transcript cells     |

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-161`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`(), `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

## 2.3.7 References and Further Reading

- EventBridge source code: `packages/agent-core/src/event-bridge/bridge.ts` (`packages/agent-core/src/event-bridge/bridge.ts:1-161`())
- Conversion helpers and frame builders: `packages/agent-core/src/event-bridge/converters.ts` (`packages/agent-core/src/event-bridge/converters.ts:1-184`())
- Runtime warning construction: `packages/agent-core/src/event-bridge/runtime-warning.ts` (`packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`())
- Hook message projection: `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts` (`packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`())

Sources: `packages/agent-core/src/event-bridge/bridge.ts:1-161`(), `packages/agent-core/src/event-bridge/converters.ts:1-184`(), `packages/agent-core/src/event-bridge/runtime-warning.ts:34-62`(), `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37`()

---

# Page: Tool Definition and Binding

# Tool Definition and Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-sync-0.5.5.md](docs/source-sync-0.5.5.md)
- [docs/source-sync.md](docs/source-sync.md)
- [packages/agent-tools/src/desktop/builtin-defs.ts](packages/agent-tools/src/desktop/builtin-defs.ts)
- [packages/agent-tools/src/desktop/canonical-tool-policy.ts](packages/agent-tools/src/desktop/canonical-tool-policy.ts)
- [packages/agent-tools/src/desktop/edit-diff-bounds.test.ts](packages/agent-tools/src/desktop/edit-diff-bounds.test.ts)
- [packages/agent-tools/src/desktop/local-bash-contract.ts](packages/agent-tools/src/desktop/local-bash-contract.ts)
- [packages/agent-tools/src/desktop/local-bash-timing.ts](packages/agent-tools/src/desktop/local-bash-timing.ts)
- [packages/agent-tools/src/desktop/local-memory.ts](packages/agent-tools/src/desktop/local-memory.ts)
- [packages/agent-tools/src/desktop/local-pi-tools.ts](packages/agent-tools/src/desktop/local-pi-tools.ts)
- [packages/agent-tools/src/plugin-hooks/vendor-tool-response.ts](packages/agent-tools/src/plugin-hooks/vendor-tool-response.ts)
- [packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts](packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts)
- [packages/tui/src/runtime/tool-preview.ts](packages/tui/src/runtime/tool-preview.ts)
- [packages/tui/test/unit/tui-tool-preview-diff-omitted.test.ts](packages/tui/test/unit/tui-tool-preview-diff-omitted.test.ts)
- [third_party/pi-mono/packages/coding-agent/src/core/tools/edit-diff.ts](third_party/pi-mono/packages/coding-agent/src/core/tools/edit-diff.ts)
- [third_party/pi-mono/packages/coding-agent/src/core/tools/edit.ts](third_party/pi-mono/packages/coding-agent/src/core/tools/edit.ts)

</details>



This page documents the technical details of how tools are declared, validated, bound, and prepared across the agent core (`packages/agent-core`) and desktop/local agent extensions (`packages/agent-tools`). It covers tool definitions, builtin tool schemas, tool binding decorators, bash contract and timing policies, canonical tool subagent roles, Programmatic Tool Call (PTC) child execution policies, and edit diff bounds.

---

## 1. Tool Definition

Tools in MiniMax are formalized as **ToolDefinitions** to establish a standardized interface for tools executed by the Pi turn runner. This includes name, description, execution schema, and runtime behaviors. The type system and runtime strongly link tool inputs with types derived from JSON schema for validation and type safety.

### Core Concepts

- `ToolDefinition<S>` — A public tool contract consisting of:
  - `name`: Unique tool name string.
  - `description`: Human-readable description.
  - `schema`: A `@sinclair/typebox` schema (`TSchema`) defining input shape.
  - Optional fields:
    - `promptGuidelines`: Guidance strings for prompt usage.
    - `prepareArguments`: Transform function pre-validating raw input.
    - `executionMode`: Controls run mode (`parallel` or `sequential`).
    - `operationClassifier`: Allows custom categorization of tool operations.

- `ToolImpl<S, TCtx>` — Tool implementation interface supporting an async `execute` method receiving:
  - `ctx`: Execution context containing relevant runtime identifiers.
  - `input`: Arguments strongly typed by `Static<S>` (typebox static inference).
  - `signal`: Optional abort signal.
  - `onUpdate`: Optional progress callback.

- `RuntimeTool<S, TCtx>` — A tuple linking a ToolDefinition with its ToolImpl instance, fully ready for runtime invocation.

### Defining a Runtime Tool

The function `defineRuntimeTool()` consolidates a tool's definition and implementation together in one object, simplifying declaration and runtime usage.

```ts
export function defineRuntimeTool<S extends TSchema, TCtx extends ToolExecutionContext = ToolExecutionContext>(
  tool: RuntimeToolDeclaration<S, TCtx>,
): RuntimeTool<S, TCtx> {...}
```

- Input: A `RuntimeToolDeclaration` that has explicit `def` fields describing the tool, plus the `execute` implementation function.
- Output: Bundled object `{def, impl}`.

Sources: `packages/agent-core/src/tools/define.ts:1-60`  
Sources: `packages/agent-core/src/tools/types.ts:1-154`

---

## 2. Tool Binding via Decorators

MiniMax supports decorating tool implementation classes with tool definitions using a class decorator `@bindTool(def)`. This decorator attaches the `ToolDefinition` to the implementation class's constructor function in a weakmap, enabling lookup of the tool definition from the class instance at runtime.

### Key Exports

- `bindTool(def: ToolDefinition)` — Decorator function linking an implementation class to a `ToolDefinition`.
- `toRuntimeTool(instance)` — Converts a decorated class instance to a full `RuntimeTool` which the Pi turn runner can accept.

### Usage Pattern

```ts
@bindTool(LocalReadToolDef)
export class LocalReadTool implements ToolImpl<
  typeof LocalReadToolDef.schema,
  LocalRuntimeToolContext
> {
  async execute(ctx, input, signal) { ... }
}
```

- The `bindTool` decorator runs during class evaluation (module import time).
- `toRuntimeTool` fetches the binding for the class instance, throwing an error if the decorator is missing.

Sources: `packages/agent-core/src/tools/bind.ts:1-58`, `packages/agent-tools/src/desktop/local-pi-tools.ts:128-132`

---

## 3. Builtin Tool Definitions and Catalog Assembly

The `builtin-defs.ts` file enumerates core tools exposed to the LLM and host runtime (`read`, `write`, `edit`, `bash`, `memory`), specifying names, descriptions, execution semantics, and input schemas [packages/agent-tools/src/desktop/builtin-defs.ts:1-130]().

### Core Builtin Tools Summary

| Tool Name | Description Summary | Execution Mode | Schema Highlights |
|-----------|-------------------|----------------|-------------------|
| `read`    | Read file contents with optional offset & limit, PDF, video, notebooks | parallel | `{ path: string, offset?: number, limit?: number, pages?: string }` |
| `write`   | Write file content fully, create parent directories as needed | sequential | `{ path: string, content: string }` |
| `edit`    | Performs exact string replacement in a local file | sequential | `{ file_path: string, old_string: string, new_string: string, replace_all?: boolean }` |
| `bash`    | Executes a shell command and returns its output with timing/background options | sequential | `{ command: string, description?: string, timeout?: number, run_in_background?: boolean }` |
| `memory`    | Manages agent memory operations | sequential | memory operations schema |

### Turn Tool Catalog Assembly

During turn assembly, `prepareBashTurnTools()` and `buildLocalTurnToolCatalog` adjust tool definitions based on active runtime capabilities (e.g., whether background bash or native delete is permitted) [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-tool-catalog.ts:46-68]().

Sources: `packages/agent-tools/src/desktop/builtin-defs.ts:1-130`, `packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-tool-catalog.ts:1-75`

---

## 4. Bash Contract and Timing

The local bash implementation (`LocalBashTool`) coordinates command execution, timeouts, background execution, and output limits [packages/agent-tools/src/desktop/local-pi-tools.ts:1-130]().

### Timing and Timeout Policies

- `resolveLocalBashTiming()` normalizes command timeouts across direct foreground, managed foreground, and explicit background modes [packages/agent-tools/src/desktop/local-bash-timing.ts:16-55]().
- Default foreground timeout is `120s` (`DEFAULT_FOREGROUND_BASH_TIMEOUT_SECONDS`), capped at `300s` (`MAX_FOREGROUND_BASH_TIMEOUT_SECONDS`) [packages/agent-tools/src/desktop/local-bash-timing.ts:3-4]().
- Managed background tasks allow up to `3,600s` (`MAX_MANAGED_BASH_TIMEOUT_SECONDS`) [packages/agent-tools/src/desktop/local-bash-timing.ts:5]().

### Bash Tool Definition Adaptation

`createLocalBashToolDefinition()` adapts the bash tool schema depending on whether background execution is enabled for the turn, and injects shell-specific rules (Bash, POSIX sh, PowerShell 7, or Windows PowerShell 5.1) [packages/agent-tools/src/desktop/local-bash-contract.ts:23-46]().

Sources: `packages/agent-tools/src/desktop/local-bash-contract.ts:1-47`, `packages/agent-tools/src/desktop/local-bash-timing.ts:1-64`, `packages/agent-tools/src/desktop/local-pi-tools.ts:1-110`

---

## 5. Canonical Tool Policy

Subagent roles (e.g., `explore`, `worker`, `verifier`) enforce restriction ceilings on admitted tools through `filterCanonicalNativeToolCeiling()` [packages/agent-tools/src/desktop/canonical-tool-policy.ts:37-55]().

- **Worker role**: Excludes delegation tools (`task`, `task_append`) [packages/agent-tools/src/desktop/canonical-tool-policy.ts:45-47]().
- **Explore / Verifier roles**: Blocks modification tools (`write`, `edit`, `website_deploy`, `todowrite`, `task`, `memory`, `ask_user`, `request_feature_enable`), computer-use tools (`computer_*`), and task query/stop handles [packages/agent-tools/src/desktop/canonical-tool-policy.ts:11-54]().

Sources: `packages/agent-tools/src/desktop/canonical-tool-policy.ts:1-62`

---

## 6. PTC Child Execution and Output Limits

Programmatic Tool Calls (`run_code`) execute child tool calls within a guest program. Child calls originating from `run_code` (`isPtcChildCall(ctx)`) bypass model-visible output truncation caps, receiving complete texts and data structures [packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts:1-55]().

- Direct tool calls enforce output length limits (e.g., `DESKTOP_BASH_MAX_BYTES`, `DESKTOP_READ_TEXT_MAX_BYTES`, `MEMORY_TOOL_OUTPUT_MAX_BYTES`) with head/tail truncation and continuation hints.
- PTC child calls set `uncappedOutput: true` and report `truncated: false` [packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts:72-91]().

Sources: `packages/agent-tools/src/desktop/output-limit.ts:1-26`, `packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts:1-111`, `packages/agent-tools/src/desktop/local-memory.ts:1-55`

---

## 7. Edit Diff Bounds and Preview Projection

Whole-file or large rewrites executed via `LocalEditTool` enforce strict diff bounds to prevent quadratic time complexity (Myers diff on massive payloads).

- **Diff Omission**: If added or removed lines exceed configured thresholds, the edit tool populates `diffOmitted: 'too_many_changes'` or `timeout` [packages/agent-tools/src/desktop/edit-diff-bounds.test.ts:112-132]().
- **TUI Preview Mapping**: `buildTuiToolPreview()` in `packages/tui` maps omitted diff details into structured summary blocks (`reason: 'too-large'` or `'unavailable'`) rather than rendering inaccurate `+0 -0` diff metrics [packages/tui/src/runtime/tool-preview.ts:120-131]().

Sources: `packages/agent-tools/src/desktop/edit-diff-bounds.test.ts:1-156`, `packages/tui/src/runtime/tool-preview.ts:1-131`, `third_party/pi-mono/packages/coding-agent/src/core/tools/edit-diff.ts:1-60`

---

## System Diagram: Tool Names to Core Code Artifacts

```mermaid
graph TD
  subgraph "Natural Language Space"
    A1["'read' Tool"]
    A2["'write' Tool"]
    A3["'edit' Tool"]
    A4["'bash' Tool"]
    A5["'memory' Tool"]
  end

  subgraph "Code Entity Space"
    B1["LocalReadToolDef\n(builtin-defs.ts)"]
    B2["LocalWriteToolDef\n(builtin-defs.ts)"]
    B3["LocalEditToolDef\n(builtin-defs.ts)"]
    B4["LocalBashToolDef\n(builtin-defs.ts)"]
    B5["LocalMemoryToolDef\n(builtin-defs.ts)"]

    C1["defineRuntimeTool()\n(define.ts)"]
    C2["ToolDefinition<TSchema>\n(types.ts)"]
    C3["ToolImpl<>\n(types.ts)"]
    C4["RuntimeTool\n(types.ts)"]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  A4 --> B4
  A5 --> B5

  B1 --> C2
  B2 --> C2
  B3 --> C2
  B4 --> C2
  B5 --> C2

  C1 --> C4
  C2 --> C4
  C3 --> C4
```

Sources: `packages/agent-tools/src/desktop/builtin-defs.ts:1-130`, `packages/agent-core/src/tools/define.ts:1-60`, `packages/agent-core/src/tools/types.ts:1-154`

---

## Data Flow Diagram: From Declaration to Runtime Tool Binding and Validation

```mermaid
flowchart TD
  subgraph "Source Code Level"
    D1["Define Tool: defineRuntimeTool()"]
    D2["Bind Tool: @bindTool decorator"]
    D3["Implement Tool: ToolImpl.execute()"]
  end

  subgraph "Runtime & Assembly"
    E1["RuntimeTool = { def, impl }"]
    E2["Catalog Assembly: createLocalBashToolDefinition() / filterCanonicalNativeToolCeiling()"]
    E3["Input Validation: isRuntimeToolInputValid()"]
    E4["Execution: PiTurnRunner & PTC Child Call"]
  end

  D1 --> E1
  D2 --> E1
  D3 --> E1
  E1 --> E2
  E2 --> E3
  E3 --> E4
```

Sources: `packages/agent-core/src/tools/define.ts:1-60`, `packages/agent-core/src/tools/bind.ts:1-58`, `packages/agent-core/src/tools/input-validation.ts:1-14`, `packages/agent-tools/src/desktop/canonical-tool-policy.ts:37-55`, `packages/agent-tools/src/desktop/local-bash-contract.ts:23-46`

---

# References

- `packages/agent-core/src/tools/define.ts:1-60`
- `packages/agent-core/src/tools/bind.ts:1-58`
- `packages/agent-core/src/tools/types.ts:1-154`
- `packages/agent-core/src/tools/input-validation.ts:1-14`
- `packages/agent-tools/src/desktop/builtin-defs.ts:1-130`
- `packages/agent-tools/src/desktop/local-pi-tools.ts:1-130`
- `packages/agent-tools/src/desktop/local-bash-contract.ts:1-47`
- `packages/agent-tools/src/desktop/local-bash-timing.ts:1-64`
- `packages/agent-tools/src/desktop/canonical-tool-policy.ts:1-62`
- `packages/agent-tools/test/desktop/ptc-child-uncapped.test.ts:1-111`
- `packages/agent-tools/src/desktop/edit-diff-bounds.test.ts:1-156`
- `packages/tui/src/runtime/tool-preview.ts:1-131`
- `packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-tool-catalog.ts:1-75`

---

# Page: Runtime and Agent Modules

# Runtime and Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/local-runtime-v2/src/application/session/process-local-application.ts](packages/local-runtime-v2/src/application/session/process-local-application.ts)
- [packages/local-runtime-v2/src/application/session/runtime-session-composition.ts](packages/local-runtime-v2/src/application/session/runtime-session-composition.ts)
- [packages/local-runtime-v2/src/application/session/session-title-policy.test.ts](packages/local-runtime-v2/src/application/session/session-title-policy.test.ts)
- [packages/local-runtime-v2/src/application/session/session-title-policy.ts](packages/local-runtime-v2/src/application/session/session-title-policy.ts)
- [packages/local-runtime-v2/src/local/cli-service.ts](packages/local-runtime-v2/src/local/cli-service.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.ts)
- [packages/local-runtime-v2/src/service/model-system/index.ts](packages/local-runtime-v2/src/service/model-system/index.ts)
- [packages/local-runtime-v2/src/service/session-system/sessions/lifecycle/record-service.ts](packages/local-runtime-v2/src/service/session-system/sessions/lifecycle/record-service.ts)
- [packages/local-runtime-v2/src/services.test.ts](packages/local-runtime-v2/src/services.test.ts)
- [packages/local-runtime-v2/src/services.ts](packages/local-runtime-v2/src/services.ts)
- [packages/tui/src/runtime/adapter.ts](packages/tui/src/runtime/adapter.ts)
- [packages/tui/src/runtime/adapters/product-access.ts](packages/tui/src/runtime/adapters/product-access.ts)
- [packages/tui/src/runtime/port.ts](packages/tui/src/runtime/port.ts)

</details>



This page provides a high-level overview of the host runtime layers within the MiniMax codebase, covering `local-runtime`, `local-runtime-v2`, `agent-runtime`, `agent-modules`, and `agent-tools`. It describes how a session flows through these runtime abstractions and links to detailed child pages for each subsystem.

The core agent logic remains decoupled from direct I/O, relying on host runtime layers to manage persistence, process spawning, SQLite databases, and communication channels.

## Runtime Layer Overview

The execution environment separates user interface adapters from product logic and core execution engines. Requests initiated by user interfaces or headless runners flow through `CliService` into local application services [packages/local-runtime-v2/src/local/cli-service.ts:154-177](), which coordinate turn execution, state persistence, and model resolution.

Title: "Runtime Request Flow to Local Services"
```mermaid
graph TD
    UI["TUI or ACP Adapters"] --> CliSvc["CliService\npackages/local-runtime-v2/src/local/cli-service.ts"]
    CliSvc --> AppLayer["createProcessLocalApplication\npackages/local-runtime-v2/src/application/session/process-local-application.ts"]
    AppLayer --> ServiceLayer["Runtime Services"]
    ServiceLayer --> HostFac["Host Facilities (local-runtime)"]
    ServiceLayer --> AgentMods["Agent Modules & Tools"]
    AgentMods --> TurnRunner["Pi Turn Runner"]
```
Sources: [packages/local-runtime-v2/src/local/cli-service.ts:154-177](), [packages/local-runtime-v2/src/application/session/process-local-application.ts:63-67]()

---

## 3.1 Local Runtime V2 (Product Entry Point)

`packages/local-runtime-v2` serves as the modern product entry point, housing the application, service, local, and infrastructure layers. It manages sessions, conversation queues, model selection catalogs, and automatic context compaction.

For details, see [Local Runtime V2 (Product Entry Point)](#3.1).

### Session Routing and Service Initialization (Code Entity Space)
Title: "Session Routing and Composition"
```mermaid
graph TD
    Host["createLocalRuntimeHostV2"] --> App["createProcessLocalApplication\npackages/local-runtime-v2/src/application/session/process-local-application.ts"]
    App --> Cli["CliService\npackages/local-runtime-v2/src/local/cli-service.ts"]
    Cli --> Q["Query & Lifecycle Handlers"]
```
Sources: [packages/local-runtime-v2/src/application/session/process-local-application.ts:63-67](), [packages/local-runtime-v2/src/local/cli-service.ts:154-177]()

---

## 3.2 Legacy Local Runtime and Host Facilities

`packages/local-runtime` provides reusable host facilities including database initialization, file system helpers, skill seeding, memory stores, and task binding utilities. Modern workflows rely on compatibility shims to bridge older host calls into the V2 architecture.

For details, see [Legacy Local Runtime and Host Facilities](#3.2).

Sources: [packages/local-runtime-v2/src/services.ts:1-12]()

---

## 3.3 Agent Modules

`packages/agent-modules` contains discrete feature modules that enhance agent capabilities, including permission enforcement, context managers, background task execution, cron schedulers, goal evaluation, MCP integrations, plugin hooks, runaway guards, and conversation contracts.

For details, see [Agent Modules](#3.3).

Sources: [packages/local-runtime-v2/src/services.ts:20-47]()

---

## 3.4 Agent Tools and Extensions

`packages/agent-tools` delivers cloud utilities, desktop control bindings, MCP discovery tools, and plugin extensions. The component brokering short-lived tokens secures subprocess communication across tool boundaries.

For details, see [Agent Tools and Extensions](#3.4).

Sources: [packages/local-runtime-v2/src/services.ts:1-11]()

---

## 3.5 Sandbox and Browser Execution

Execution isolation is handled by a fork of `third_party/sandbox-runtime` combined with native integrity verification and platform-specific seatbelt backends. Browser automation capabilities are driven via `packages/browser-core`.

For details, see [Sandbox and Browser Execution](#3.5).

### Turn Assembly and Agent Configuration (Code Entity Space)
Title: "Turn Assembly and Composition Flow"
```mermaid
graph TD
    Comp["createProductionSessionComposition\npackages/local-runtime-v2/src/application/session/runtime-session-composition.ts"] --> Prod["createRuntimeAgentProduct"]
    Prod --> Sandbox["Browser & Sandbox Capabilities"]
    Sandbox --> Runner["Pi Turn Runner"]
```
Sources: [packages/local-runtime-v2/src/application/session/runtime-session-composition.ts:123-125](), [packages/local-runtime-v2/src/services.ts:44-177]()

---

# Page: Local Runtime V2 (Product Entry Point)

# Local Runtime V2 (Product Entry Point)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/context-manager/src/token-estimator.ts](packages/agent-modules/context-manager/src/token-estimator.ts)
- [packages/local-runtime-v2/src/application/session/conversation-fork-contracts.ts](packages/local-runtime-v2/src/application/session/conversation-fork-contracts.ts)
- [packages/local-runtime-v2/src/application/session/conversation-fork-service.ts](packages/local-runtime-v2/src/application/session/conversation-fork-service.ts)
- [packages/local-runtime-v2/src/application/session/process-local-application-contract.ts](packages/local-runtime-v2/src/application/session/process-local-application-contract.ts)
- [packages/local-runtime-v2/src/infra/db/write-transaction.ts](packages/local-runtime-v2/src/infra/db/write-transaction.ts)
- [packages/local-runtime-v2/src/infra/file/canonical-history-jsonl.ts](packages/local-runtime-v2/src/infra/file/canonical-history-jsonl.ts)
- [packages/local-runtime-v2/src/infra/file/jsonl.ts](packages/local-runtime-v2/src/infra/file/jsonl.ts)
- [packages/local-runtime-v2/src/service/session-system/agent-projection.ts](packages/local-runtime-v2/src/service/session-system/agent-projection.ts)
- [packages/local-runtime-v2/src/service/session-system/fork/display-data-capability.ts](packages/local-runtime-v2/src/service/session-system/fork/display-data-capability.ts)
- [packages/local-runtime-v2/src/service/session-system/fork/side-history-boundary.test.ts](packages/local-runtime-v2/src/service/session-system/fork/side-history-boundary.test.ts)
- [packages/local-runtime-v2/src/service/session-system/fork/side-history-boundary.ts](packages/local-runtime-v2/src/service/session-system/fork/side-history-boundary.ts)
- [packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-materializer.ts](packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-materializer.ts)
- [packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts](packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts)
- [packages/local-runtime-v2/src/service/session-system/messages/history/mutation/canonical-history-scanner.ts](packages/local-runtime-v2/src/service/session-system/messages/history/mutation/canonical-history-scanner.ts)
- [packages/local-runtime-v2/src/service/session-system/messages/repo/contract.ts](packages/local-runtime-v2/src/service/session-system/messages/repo/contract.ts)
- [packages/local-runtime-v2/src/service/session-system/messages/repo/drizzle.ts](packages/local-runtime-v2/src/service/session-system/messages/repo/drizzle.ts)
- [packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history-contract.ts](packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history-contract.ts)
- [packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history.ts](packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history.ts)
- [packages/local-runtime-v2/src/service/turn-system/contracts.ts](packages/local-runtime-v2/src/service/turn-system/contracts.ts)
- [packages/local-runtime-v2/src/service/turn-system/lifecycle/history-mutation-capability.ts](packages/local-runtime-v2/src/service/turn-system/lifecycle/history-mutation-capability.ts)
- [packages/local-runtime-v2/test/integration/btw-settled-history.integration.test.ts](packages/local-runtime-v2/test/integration/btw-settled-history.integration.test.ts)
- [packages/tui/src/provider/application.ts](packages/tui/src/provider/application.ts)
- [packages/tui/src/tui/controller/product/feature-flow.ts](packages/tui/src/tui/controller/product/feature-flow.ts)
- [packages/tui/src/tui/transcript/tool-evidence.ts](packages/tui/src/tui/transcript/tool-evidence.ts)
- [packages/tui/test/unit/provider-application.test.ts](packages/tui/test/unit/provider-application.test.ts)
- [packages/tui/test/unit/runtime-product-access.test.ts](packages/tui/test/unit/runtime-product-access.test.ts)
- [test/history-processing.test.ts](test/history-processing.test.ts)
- [test/sqlite-message-contention.test.ts](test/sqlite-message-contention.test.ts)

</details>



This page details `packages/local-runtime-v2`, which serves as the primary entry point for the MiniMax Code (mcode) product [packages/local-runtime-v2/src/services.ts:1-184](). It encompasses the application, service, local, and infrastructure layers, managing session and queue operations, and providing compatibility shims with the legacy runtime [packages/local-runtime-v2/src/services.ts:180-184]().

## Purpose and Scope

`packages/local-runtime-v2` is the in-process product entry point for mcode [docs/architecture.md:6-6](). It is responsible for orchestrating sessions, managing queues, and handling interactions within the application [docs/architecture.md:7-7](). This package specifically focuses on the core runtime logic and does not instantiate components like `DesktopService`, an HTTP front door, or cloud handoff services [docs/architecture.md:7-7](). It also provides compatibility with the legacy runtime by retaining types consumed by shared adapters for legacy queue, lock-owner, and run-location files, while owning their execution and persistence [docs/architecture.md:14-15]().

Sources:
* `docs/architecture.md:6-15`
* `packages/local-runtime-v2/src/services.ts:1-184`

## Architecture and Layers

The `local-runtime-v2` package is structured into several layers:

* **`local` layer**: Exposes the primary interfaces and entry points [`CliService`](packages/local-runtime-v2/src/local/cli-service.ts)() for interacting with the mcode runtime.
* **`application` layer**: Handles higher-level concerns such as session management, queue processing, conversation mutation workflows, and user interactions [packages/local-runtime-v2/src/application/session/process-local-application-contract.ts:1-66]().
* **`service` layer**: Contains core business logic, including agent execution, turn systems, model systems, and tool registries [packages/local-runtime-v2/src/service/model-system/index.ts:1-1]().
* **`infra` layer**: Provides foundational infrastructure components such as database clients, schedulers, event busses, and file system utilities [packages/local-runtime-v2/src/infra/file/jsonl.ts:1-15]().

### Local Runtime V2 Code Entity Mapping

```mermaid
graph TD
    A["CliService ___ packages/local-runtime-v2/src/local/cli-service.ts"] --> B["LocalRuntimeApplication ___ packages/local-runtime-v2/src/application/session/process-local-application-contract.ts"]
    B --> C["SessionSystemCanonicalHistoryProvider ___ packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts"]
    C --> D["CanonicalHistoryFileAdapter ___ packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history-contract.ts"]
    D --> E["appendJsonl ___ packages/local-runtime-v2/src/infra/file/jsonl.ts"]
```

Sources:
* `packages/local-runtime-v2/src/local/cli-service.ts:1-1`
* `packages/local-runtime-v2/src/application/session/process-local-application-contract.ts:1-66`
* `packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts:125-187`
* `packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history-contract.ts:15-48`
* `packages/local-runtime-v2/src/infra/file/jsonl.ts:1-10`

## Session, Queue, and Canonical History Persistence

`local-runtime-v2` manages sessions, execution queues, and conversation flow using strict JSONL persistence for canonical history [packages/local-runtime-v2/src/infra/file/canonical-history-jsonl.ts:1-20](). The canonical history subsystem uses file adapters like `JsonlCanonicalHistoryFileAdapter` and scanning utilities to verify session integrity, manage generations, and handle persistence invariants [packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history.ts:32-80]().

### Event Delivery and Replay Architecture

```mermaid
graph TD
    A["RequiredAgentEventDelivery ___ packages/local-runtime-v2/src/service/turn-system/agent-host/events/required-agent-event-delivery.ts"] --> B["SemanticReplayRegistry ___ packages/local-runtime-v2/src/service/turn-system/agent-host/events/semantic-replay-registry.ts"]
    A --> C["LocalTurnEventWriter ___ packages/local-runtime-v2/src/service/turn-system/agent-host/events/runtime-event-writer.ts"]
    C --> D["RuntimeEvent ___ @mavis/agent-core/protocol"]
```

Sources:
* `packages/local-runtime-v2/src/infra/file/canonical-history-jsonl.ts:1-20`
* `packages/local-runtime-v2/src/service/session-system/sessions/representation/canonical-history.ts:32-80`
* `packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts:1-55`

## Turn Execution and Agent Host

Turn execution coordinates model interaction, tool execution, and prompt preparation through `LocalRuntimeTurnExecutor`. It manages turn assembly, step preparation, execution outcomes, system reminders, and budget constraints [packages/local-runtime-v2/src/service/turn-system/contracts.ts:1-40]().

For details, see [Turn Execution and Agent Host](#3.1.1).

Sources:
* `packages/local-runtime-v2/src/service/turn-system/contracts.ts:1-40`

## Context Compaction

Context compaction manages token usage limits across long conversations using `AutomaticContextCompactor`. It evaluates triggers and applies strategies such as `tool_archive`, `tool_trim`, and `llm_checkpoint` via registered checkpoint providers while preserving session identity [packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts:113-149]().

For details, see [Context Compaction](#3.1.2).

Sources:
* `packages/local-runtime-v2/src/service/session-system/messages/history/canonical-history-provider.ts:113-149`

## Model System and Providers

The model system handles model discovery, catalog resolution, user favorites, connectivity diagnostics, and authentication token leasing. It supports Bring Your Own Key (BYOK) configurations alongside Codex OAuth discovery and provider-specific execution budgets [packages/local-runtime-v2/src/service/model-system/index.ts:1-1]().

For details, see [Model System and Providers](#3.1.3).

Sources:
* `packages/local-runtime-v2/src/service/model-system/index.ts:1-1`

## Compatibility Shims with Legacy Runtime

While `packages/local-runtime-v2` is the primary entry point, it maintains compatibility with legacy subsystems by implementing shims that map older request formats and shared state files [docs/architecture.md:14-15](). `packages/local-runtime` provides foundational host facilities such as shared database access and file utilities [docs/architecture.md:9-9]().

### Legacy Compatibility Flow

```mermaid
graph TD
    A["LegacyQueueLockRunFiles ___ legacy files"] --> B["SharedAdapters ___ shared adapters"]
    B --> C["LegacyRuntimeTypes ___ legacy types"]
    C -- "Types consumed by" --> D["LocalRuntimeV2 ___ packages/local-runtime-v2"]
    D -- "Owns execution & persistence" --> A
    E["packages/local-runtime"] -- "Provides" --> F["ReusedHostFacilities ___ DB, Files, Permissions"]
    G["HistoricalReaders ___ old session files"] -- "Reads old session files" --> F
    G -- "No proxy/fallback" --> H["LegacyExecutorOrDaemon ___ legacy daemon"]
```

Sources:
* `docs/architecture.md:9-15`
* `packages/local-runtime-v2/src/services.ts:180-184`

---

# Page: Turn Execution and Agent Host

# Turn Execution and Agent Host

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/context-manager/src/index.ts](packages/agent-modules/context-manager/src/index.ts)
- [packages/agent-modules/context-manager/src/provider-budget.ts](packages/agent-modules/context-manager/src/provider-budget.ts)
- [packages/agent-modules/context-manager/test/provider-budget.test.ts](packages/agent-modules/context-manager/test/provider-budget.test.ts)
- [packages/config/test/context-management-config.test.ts](packages/config/test/context-management-config.test.ts)
- [packages/local-runtime-v2/src/service/model-system/contracts.ts](packages/local-runtime-v2/src/service/model-system/contracts.ts)
- [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts](packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts)
- [packages/local-runtime-v2/src/service/turn-system/production-composition.ts](packages/local-runtime-v2/src/service/turn-system/production-composition.ts)
- [packages/local-runtime/test/unit/turn-reminder-context.test.ts](packages/local-runtime/test/unit/turn-reminder-context.test.ts)

</details>



This page covers the architecture, implementation, and data flow of turn execution and the agent host within `packages/local-runtime-v2/src/service/turn-system/agent-host/` [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](). It details how incoming user requests are assembled, prepared, executed via the runner, and monitored using runtime reminders and execution budgets.

---

## 1. Turn Execution Architecture and `LocalRuntimeTurnExecutor`

The agent host coordinates turn execution through `LocalRuntimeTurnExecutor`, which orchestrates lease verification, input preparation, permission gates, tool resolution, and turn outcome tracking [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]().

When a turn is invoked, the executor relies on a preparation source—specifically `NativeLocalTurnExecutionPreparationSource`—to translate raw session snapshots, user inputs, and attached assets into runner-ready representations [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]().

```mermaid
graph TD
    sub5["Natural Language: Turn Request"]
    sub6["Code Entity: LocalRuntimeTurnExecutor"]
    sub7["Natural Language: Preparation & Tool Binding"]
    sub8["Code Entity: NativeLocalTurnExecutionPreparationSource"]

    CLI["ClientRequest"] -->|"Execute Turn"| Executor["LocalRuntimeTurnExecutor"]
    Executor --> Preparation["NativeLocalTurnExecutionPreparationSource"]
    Preparation --> Preparer["LocalTurnInputPreparer"]
    Preparer --> Runner["PiTurnRunner"]
    
    sub5 --> CLI
    sub6 --> Executor
    sub7 --> Preparation
    sub8 --> Preparer
```
*Diagram 1: Turn execution lifecycle bridging request handling to `LocalRuntimeTurnExecutor`.*

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](), [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]()

---

## 2. Turn Assembly and Preparation

Turn input preparation is handled by `LocalTurnInputPreparer` defined in `local-turn-input-preparation.ts` [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts](). This class owns:
- **FIFO attachment mapping**: Materializing file uploads and inline media assets (`LocalTurnPreparedAttachment`) [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().
- **Capability selection**: Resolving desktop features and browser assets (`AgentHostBrowserAsset`) [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().
- **Reminder ordering**: Assembling background tasks and system prompt injections via `LocalTurnReminderFacts` [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().

```mermaid
graph TD
    sub9["Natural Language: Prompt & Assets"]
    sub10["Code Entity: LocalTurnInputPreparer"]
    sub11["Natural Language: System & Background Reminders"]
    sub12["Code Entity: NativeLocalTurnExecutionPreparationSource"]

    RawInput["RawUserInputAndAttachments"] -->|Materialize| Preparer["LocalTurnInputPreparer"]
    Preparer --> Reminders["LocalTurnReminderFacts"]
    Reminders --> SystemBlock["SystemReminderInjection"]
    Preparer --> Output["PreparedLocalTurnInput"]

    sub9 --> RawInput
    sub10 --> Preparer
    sub11 --> Reminders
    sub12 --> Output
```
*Diagram 2: Input assembly pipeline connecting raw request inputs to `LocalTurnInputPreparer`.*

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts](), [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]()

---

## 3. Runner and Turn Outcome

The runner stage delegates execution to the underlying Pi agent infrastructure. It handles streaming LLM responses, tool executions, and intercepting runtime events.

Key outcome contracts are managed by `turn-outcome.ts` and committed via history writers [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](). The execution pipeline validates state transitions using turn commit pipelines (`TurnCommitPipeline`), throwing terminal errors (`LocalRuntimeTerminalError`, `AgentTerminalConfirmationError`) if policy or execution validation fails [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]().

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]()

---

## 4. Reminders and Execution Budget

The agent host enforces execution time limits and session continuity using specialized runtime hooks.

### Execution Budget Reminders
`createExecutionBudgetReminder` tracks remaining execution time against deadlines and injects temporal warnings into model requests [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts](). It uses fractional thresholds (`BUDGET_FRACTION_THRESHOLDS = [0.5, 0.25, 0.1]`) and a final window (`FINAL_WINDOW_MS = 120_000`) to emit warnings without spamming request tokens [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts]().

```typescript
// Example hook creation signature from execution-budget-reminder.ts
export function createExecutionBudgetReminder(
  executionDeadlineAtMs: number | undefined,
  nowMs: () => number = Date.now,
  canAppend?: ExecutionBudgetReminderAdmission,
  logger?: Pick<PiTurnRunnerLogger, 'info'>,
): PiBeforeLlmCallHook | undefined
```
*Reference: [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts]()*

### Session Identity Reminders
`createSessionIdentityReminderHook` ensures that session IDs remain present in the model-visible context, appending a marker when prior history has been compacted away [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts](). It validates against `SESSION_IDENTITY_REMINDER_CUSTOM_TYPE` and checks message inclusion via `messagesCarrySessionId` and `fitsReminderInFinalRequest` [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts:14-36]().

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts](), [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts]()

---

# Page: Context Compaction

# Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/context-manager/src/manager.ts](packages/agent-modules/context-manager/src/manager.ts)
- [packages/agent-modules/context-manager/src/types.ts](packages/agent-modules/context-manager/src/types.ts)
- [packages/agent-modules/context-manager/test/compaction-usage.test.ts](packages/agent-modules/context-manager/test/compaction-usage.test.ts)
- [packages/local-runtime/src/context/token-counter-adapters/openai-chat-tokenizers.ts](packages/local-runtime/src/context/token-counter-adapters/openai-chat-tokenizers.ts)
- [packages/local-runtime/src/context/token-counter-adapters/responses.ts](packages/local-runtime/src/context/token-counter-adapters/responses.ts)
- [packages/local-runtime/test/unit/token-counter-adapter-routing.test.ts](packages/local-runtime/test/unit/token-counter-adapter-routing.test.ts)

</details>



This page details the context compaction subsystem in `packages/local-runtime-v2`, managed primarily by `AutomaticContextCompactor` and its associated strategies (`tool_archive`, `tool_trim`, and `llm_checkpoint`). Context compaction automatically detects when conversational history and tool results approach model input limits, reducing token footprints while preserving semantic continuity through LLM checkpoints or structural archiving.

Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:53-125]()

---

## 1. Automatic Context Compactor and Trigger Mechanics

The `AutomaticContextCompactor` class implements the `AutomaticContextCompactorPort` interface [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:53](). It intercepts turn execution before LLM requests are dispatched, evaluating whether the current context footprint exceeds configured triggers.

### Key Components & Data Flow
- **`probeBeforeLlm`**: Evaluates whether compaction should start without side effects by calling `prepareAutomaticCompaction()` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:73-84]().
- **`compactBeforeLlm`**: Executes the compaction lifecycle:
  1. Inspects the request message footprint against provider limits using `resolveCompactionTokenBudget` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:161-165]().
  2. Materializes tool result compaction candidates via `ToolResultArchiver` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:103-107]().
  3. Dispatches policy execution through `runAutomaticPolicy` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:112-122]().
  4. Invalidates the process-local usage anchor for the session [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:123]().

```mermaid
graph TD
    A["AutomaticContextCompactor.compactBeforeLlm"] --> B["prepareAutomaticCompaction"]
    B --> C{"shouldStart?"}
    C -- "No" --> D["Return unchanged"]
    C -- "Yes" --> E["ToolResultArchiver.plan"]
    E --> F["runAutomaticPolicy"]
    F --> G["ContextUsageAnchorState.invalidate"]
    G --> H["Return ContextCompactionResult"]
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:73-125]()

---

## 2. Compaction Strategies (`tool_archive`, `tool_trim`, `llm_checkpoint`)

When compaction triggers, the subsystem [packages/local-runtime-v2/src/service/turn-system/compaction/algorithm/compact-context.ts]() follows a strict priority chain across three strategies:

1. **`tool_archive`**: Non-destructive or recoverable archiving of historical tool outputs. Replaces bulky tool outputs with lightweight receipts (e.g., `[Tool result removed by context compaction.]`) while keeping structural message envelopes intact [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.test.ts:31]().
2. **`tool_trim`**: Legacy fallback method retained for recovery compatibility that drops older tool payloads [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:152-157]().
3. **`llm_checkpoint`**: Invokes the checkpoint provider to synthesize the entire conversation history into a structured semantic handoff markdown summary (`## Goal`, `## Constraints & Preferences`, `## Completed Work`, `## Current State`, etc.) [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.test.ts:54-76]().

### Strategy Selection Flow
```mermaid
graph TD
    A["compactContext"] --> B{"Direct Trim Admitted?"}
    B -- "Yes" --> C["Apply tool_archive / tool_trim"]
    B -- "No" --> D["Open CheckpointSession"]
    D --> E["Generate llm_checkpoint Summary"]
    E --> F["Commit ReplacementMessages"]
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/algorithm/compact-context.test.ts:44-112](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:141-163]()

---

## 3. Checkpoint Provider and Request Shapes

The checkpoint provider [`createCheckpointSession`]() handles LLM interactions during `llm_checkpoint` compaction. It supports two request shapes defined in compaction contracts:

- **`shared_prefix`**: Repeats the main request's system prompt, tools, and history prefix to maximize provider prompt cache hits. If an input overflow or tool call error occurs under `shared_prefix`, it transparently falls back to an isolated request [packages/local-runtime-v2/src/service/turn-system/compaction/execution/checkpoint-provider.ts:138-158]().
- **`isolated`**: Sends the checkpoint prompt (`CHECKPOINT_SYSTEM_PROMPT`) as its own system prompt without bound tools, ensuring maximum reliability under tight context constraints [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:17-21]().

```mermaid
graph TD
    A["createCheckpointSession"] --> B["generateCheckpoint"]
    B --> C{"sharedPrefix configured?"}
    C -- "Yes" --> D["trySharedPrefixCheckpoint"]
    D --> E{"Fits & Succeeds?"}
    E -- "Yes" --> F["Return CheckpointGeneration"]
    E -- "No" --> G["Record SharedPrefixFallback"]
    C -- "No" --> H["requestCheckpoint isolated"]
    G --> H
    H --> F
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/execution/checkpoint-provider.ts:89-158](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:17-21]()

---

## 4. Hook Integration and Session Identity

Compaction integrates with turn execution via `createAutomaticContextCompactionHook`, which wraps `AutomaticContextCompactor` as a `PiBeforeLlmCallHook` [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/context-compaction.ts:81-96]().

### Session Identity Preservation
Because compaction strips away old message history, models can lose track of their active session scope. The runtime uses `messagesCarrySessionId` to verify whether recent user messages or session identity reminders carry the correct `sessionId` after the latest compaction summary [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/session-identity.ts:7-23](). If absent, a reminder hook injects the session identity into the prompt stream.

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/context-compaction.ts:81-175](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/session-identity.ts:1-37]()

---

# Page: Model System and Providers

# Model System and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [docs/examples.md](docs/examples.md)
- [packages/agent-core/src/pi-turn-runner/tools.ts](packages/agent-core/src/pi-turn-runner/tools.ts)
- [packages/agent-modules/context-manager/src/count-tokens-body.ts](packages/agent-modules/context-manager/src/count-tokens-body.ts)
- [packages/agent-tools/src/shared/read-guards.ts](packages/agent-tools/src/shared/read-guards.ts)
- [packages/config/src/config.ts](packages/config/src/config.ts)
- [packages/config/src/index.ts](packages/config/src/index.ts)
- [packages/config/src/local-model-provider-write.ts](packages/config/src/local-model-provider-write.ts)
- [packages/config/src/minimax-model-catalog.ts](packages/config/src/minimax-model-catalog.ts)
- [packages/config/src/skills-config.ts](packages/config/src/skills-config.ts)
- [packages/config/src/telemetry-policy.ts](packages/config/src/telemetry-policy.ts)
- [packages/config/test/builtin-model-fallback.test.ts](packages/config/test/builtin-model-fallback.test.ts)
- [packages/config/test/managed-preset-sync.test.ts](packages/config/test/managed-preset-sync.test.ts)
- [packages/local-runtime-v2/src/application/session/model-provider-application.ts](packages/local-runtime-v2/src/application/session/model-provider-application.ts)
- [packages/local-runtime-v2/src/application/session/process-local-application.test.ts](packages/local-runtime-v2/src/application/session/process-local-application.test.ts)
- [packages/local-runtime-v2/src/application/session/runtime-prompt-support.ts](packages/local-runtime-v2/src/application/session/runtime-prompt-support.ts)
- [packages/local-runtime-v2/src/service/agent/prompt-snapshot-source.ts](packages/local-runtime-v2/src/service/agent/prompt-snapshot-source.ts)
- [packages/local-runtime-v2/src/service/model-system/README.md](packages/local-runtime-v2/src/service/model-system/README.md)
- [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts](packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-selection.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-selection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-selection.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-selection.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.ts](packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.ts)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts](packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts)
- [packages/local-runtime-v2/src/service/model-system/identity.ts](packages/local-runtime-v2/src/service/model-system/identity.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service.test.ts](packages/local-runtime-v2/src/service/model-system/management/service.test.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts](packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts)
- [packages/local-runtime-v2/src/service/prompt-config/contracts.ts](packages/local-runtime-v2/src/service/prompt-config/contracts.ts)
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts](packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts)
- [packages/local-runtime-v2/src/service/turn-system/agent-host/preparation/session-model-selection.ts](packages/local-runtime-v2/src/service/turn-system/agent-host/preparation/session-model-selection.ts)
- [packages/shared/src/opencode-go-headers.ts](packages/shared/src/opencode-go-headers.ts)
- [packages/tui/src/provider/contract.ts](packages/tui/src/provider/contract.ts)
- [packages/tui/src/tui/features/provider/onboarding.ts](packages/tui/src/tui/features/provider/onboarding.ts)
- [packages/tui/test/unit/tui-provider-onboarding.test.ts](packages/tui/test/unit/tui-provider-onboarding.test.ts)
- [test/byok.test.mjs](test/byok.test.mjs)

</details>



The Model System serves as the centralized model catalog, ownership, and resolution engine for Local Runtime v2 (`packages/local-runtime-v2/src/service/model-system/README.md`) [packages/local-runtime-v2/src/service/model-system/README.md:1-12](). It manages model definitions, credential resolution, Bring-Your-Own-Key (BYOK) configurations, third-party provider integrations, Codex OAuth discovery, and request-level provider budgets.

---

## 1. Model Catalog and Resolution Architecture

The Model System manages two core capabilities: **Resolution** (transforming process configuration, authentication context, and agent model references into valid `LLMModelConfig` structures) and **Provider Management** (cataloging, connection testing, caching, and OAuth state tracking) [packages/local-runtime-v2/src/service/model-system/README.md:3-9]().

```mermaid
graph TD
  sub5["NaturalLanguageSpace"]
  sub6["CodeEntitySpace"]

  NL1["UserSelectsModelOrCliFlag"] --> CE1["resolveEffectiveAgentModelSelection()"]
  NL2["AgentTurnExecutionRequest"] --> CE2["resolveAgentModelSelection()"]

  sub5 --- sub6

  CE1 --> CE3["MINIMAX_MODELS Catalog Lookup"]
  CE2 --> CE4["modelConfigForRef()"]
  CE3 --> CE5["ResolvedAgentModelSelection"]
  CE4 --> CE5
  CE5 --> CE6["resolveModelAvailability()"]
```
*Sources: `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts`, `packages/config/src/minimax-model-catalog.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:106-141](), [packages/config/src/config.ts:21-21]()*

### Key Classes and Functions
- `resolveAgentModelSelection`: Defined in `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:10-11](). Validates user or agent model selections against available catalog options, clamping unsupported context windows or emitting diagnostics (`context_window_clamped`) [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:76-95]().
- `resolveEffectiveAgentModelSelection`: Defined in `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:106-114](). Handles runtime default inheritance and retires legacy official models safely during execution reads [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:115-141]().
- `MINIMAX_MODELS`: Defined in `packages/config/src/minimax-model-catalog.ts` and loaded via `packages/config/src/config.ts` [packages/config/src/config.ts:21-21](). Provides bundled model configurations including context limits, modality constraints, and thinking effort options (`default`, `low`, `medium`, `high`, `xhigh`, `max`) [packages/config/test/builtin-model-fallback.test.ts:33-60]().

*Sources: `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts`, `packages/config/src/config.ts`, `packages/config/test/builtin-model-fallback.test.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:1-177](), [packages/config/src/config.ts:21-21](), [packages/config/test/builtin-model-fallback.test.ts:33-60]()*

---

## 2. BYOK and Third-Party Provider Integration

Bring-Your-Own-Key (BYOK) and custom endpoints are configured under the `custom_provider` or `minimax_api` roots within profile `config.yaml` files [packages/config/src/local-model-provider-write.ts:23-31]().

```mermaid
graph TD
  sub1["NaturalLanguageSpace"]
  sub2["CodeEntitySpace"]

  NL3["UserAddsCustomProviderCLI"] --> CE7["updateLocalByokConfig()"]
  NL4["TUIOnboardingSaveCandidate"] --> CE8["LocalModelProviderService.saveCandidate()"]

  sub1 --- sub2

  CE7 --> CE9["Proper-Lockfile File Write"]
  CE8 --> CE9
  CE9 --> CE10["config.yaml Persistence (0600)"]
  CE10 --> CE11["replaceRetiredDefaultModels()"]
```
*Sources: `packages/config/src/local-model-provider-write.ts`, `packages/local-runtime-v2/src/service/model-system/management/service.test.ts` [packages/config/src/local-model-provider-write.ts:50-90](), [packages/config/src/local-model-provider-write.ts:172-185]()*

### Supported API Formats and Authentication
The TUI onboarding and provider services support four primary API formats (`packages/tui/src/provider/contract.ts`) [packages/tui/src/provider/contract.ts:3-9]():
- `openai-completions` (maps to `/chat/completions`, sends `Authorization: Bearer <key>`) [docs/examples.md:93-94]()
- `openai-responses` (maps to `/responses`) [packages/tui/src/provider/contract.ts:6-6]()
- `anthropic-messages` (maps to `/v1/messages`, sends key via `x-api-key`) [docs/examples.md:93-94]()
- `google-generative-ai` (uses Pi's native Google adapter, sending `x-goog-api-key`) [docs/examples.md:82-91]()

### Safe Configuration Persistence
Secret-bearing updates to BYOK trees are guarded by `updateLocalByokConfig` in `packages/config/src/local-model-provider-write.ts` [packages/config/src/local-model-provider-write.ts:172-185](). File operations use proper file locking (`proper-lockfile`) and ensure strict file permission modes (`0o600`) on POSIX filesystems to safeguard plaintext credentials [docs/examples.md:76-76](), [packages/config/src/local-model-provider-write.ts:6-6]().

*Sources: `docs/examples.md`, `packages/config/src/local-model-provider-write.ts`, `packages/tui/src/provider/contract.ts` [docs/examples.md:78-94](), [packages/config/src/local-model-provider-write.ts:1-185](), [packages/tui/src/provider/contract.ts:3-9]()*

---

## 3. Codex OAuth Discovery and Management

OpenAI Codex integration is managed via `CodexOAuthManager` and related discovery modules (`packages/local-runtime-v2/src/service/model-system/codex-oauth.ts` and connectivity clients) [packages/local-runtime-v2/src/service/model-system/README.md:43-55]().

- **Status Tracking**: Tracks login lifecycles through states (`hidden`, `disconnected`, `pending`, `connected`, `failed`) (`packages/tui/src/provider/contract.ts`) [packages/tui/src/provider/contract.ts:106-106]().
- **Catalog Filtering**: Discovered models filter visibility against expected criteria and merge dynamically with profile configurations [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().

*Sources: `packages/local-runtime-v2/src/service/model-system/README.md`, `packages/tui/src/provider/contract.ts` [packages/local-runtime-v2/src/service/model-system/README.md:43-86](), [packages/tui/src/provider/contract.ts:106-124]()*

---

## 4. Connectivity Tests and Onboarding

Interactive validation and provider creation flows are driven by `TuiProviderOnboarding` (`packages/tui/src/tui/features/provider/onboarding.ts`) [packages/tui/src/tui/features/provider/onboarding.ts:78-111]() and `LocalModelProviderService` (`packages/local-runtime-v2/src/service/model-system/management/service.test.ts`) [packages/local-runtime-v2/src/service/model-system/management/service.test.ts:18-19]().

1. **Candidate Validation**: Before saving any custom provider configuration, connectivity tests check authentication against the configured base URL. If a connection test fails, changes are rejected, and the draft remains available for editing in the TUI without altering active configurations [docs/examples.md:30-34]().
2. **Model Import**: Users can trigger model discovery (`/models` endpoints) to automatically populate valid model selections [docs/examples.md:34-35]().

*Sources: `docs/examples.md`, `packages/tui/src/tui/features/provider/onboarding.ts`, `packages/local-runtime-v2/src/service/model-system/management/service.test.ts` [docs/examples.md:30-35](), [packages/tui/src/tui/features/provider/onboarding.ts:78-111](), [packages/local-runtime-v2/src/service/model-system/management/service.test.ts:18-19]()*

---

## 5. Provider Budgets and Turn Payload Management

Request payloads are transformed and validated against provider token constraints and thinking effort capabilities.

- **Thinking Effort Mapping**: Normalizes user-selected thinking levels (`low`, `medium`, `high`, `xhigh`, `max`) into model-specific configuration structures (`output_config.effort` or adaptive model variants) [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts:63-68]().
- **Context Limits & Budgets**: Enforces context limits and maximum output token restrictions derived from either official metadata catalogs or explicit user overrides (`--context-limit`, `--output-limit`) [docs/examples.md:70-74]().

*Sources: `docs/examples.md`, `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts` [docs/examples.md:70-74](), [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts:63-68]()

---

# Page: Legacy Local Runtime and Host Facilities

# Legacy Local Runtime and Host Facilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/cron/src/registry.ts](packages/agent-modules/cron/src/registry.ts)
- [packages/agent-modules/system-reminder/src/blocks.ts](packages/agent-modules/system-reminder/src/blocks.ts)
- [packages/agent-modules/system-reminder/src/types.ts](packages/agent-modules/system-reminder/src/types.ts)
- [packages/agent-tools/src/shared/cron-schedule-input.test.ts](packages/agent-tools/src/shared/cron-schedule-input.test.ts)
- [packages/agent-tools/src/shared/cron-schedule-input.ts](packages/agent-tools/src/shared/cron-schedule-input.ts)
- [packages/local-runtime-v2/src/compat/v1/agent-host.test.ts](packages/local-runtime-v2/src/compat/v1/agent-host.test.ts)
- [packages/local-runtime-v2/src/compat/v1/agent-host.ts](packages/local-runtime-v2/src/compat/v1/agent-host.ts)
- [packages/local-runtime/src/api/host-feishu-card-action.ts](packages/local-runtime/src/api/host-feishu-card-action.ts)
- [packages/local-runtime/src/api/host-helpers.ts](packages/local-runtime/src/api/host-helpers.ts)
- [packages/local-runtime/src/api/host-memory.ts](packages/local-runtime/src/api/host-memory.ts)
- [packages/local-runtime/src/api/hosted-agent-capabilities.ts](packages/local-runtime/src/api/hosted-agent-capabilities.ts)
- [packages/local-runtime/src/api/routes/agents.ts](packages/local-runtime/src/api/routes/agents.ts)
- [packages/local-runtime/src/background-task/domain.ts](packages/local-runtime/src/background-task/domain.ts)
- [packages/local-runtime/src/content-safety/api-v2.ts](packages/local-runtime/src/content-safety/api-v2.ts)
- [packages/local-runtime/src/content-safety/api.ts](packages/local-runtime/src/content-safety/api.ts)
- [packages/local-runtime/src/content-safety/diagnostics.ts](packages/local-runtime/src/content-safety/diagnostics.ts)
- [packages/local-runtime/src/cron/api.ts](packages/local-runtime/src/cron/api.ts)
- [packages/local-runtime/src/cron/once-time.ts](packages/local-runtime/src/cron/once-time.ts)
- [packages/local-runtime/src/memory/local-data-collector.ts](packages/local-runtime/src/memory/local-data-collector.ts)
- [packages/local-runtime/src/memory/local-memory-store-utils.ts](packages/local-runtime/src/memory/local-memory-store-utils.ts)
- [packages/local-runtime/src/runtime/host.ts](packages/local-runtime/src/runtime/host.ts)
- [packages/local-runtime/test/unit/content-safety-api-fail-policy.test.ts](packages/local-runtime/test/unit/content-safety-api-fail-policy.test.ts)
- [packages/local-runtime/test/unit/content-safety-api-v2.test.ts](packages/local-runtime/test/unit/content-safety-api-v2.test.ts)
- [packages/local-runtime/test/unit/cron/once-time.test.ts](packages/local-runtime/test/unit/cron/once-time.test.ts)
- [packages/local-runtime/test/unit/local-memory-edit-literal.test.ts](packages/local-runtime/test/unit/local-memory-edit-literal.test.ts)
- [packages/local-runtime/test/unit/local-runtime-host-output-safety-concurrency.test.ts](packages/local-runtime/test/unit/local-runtime-host-output-safety-concurrency.test.ts)
- [packages/shared/src/safety-check-v2.ts](packages/shared/src/safety-check-v2.ts)

</details>



## Purpose and Scope

This section details the legacy local runtime infrastructure found in the `packages/local-runtime` package `[packages/local-runtime/src/api/host-helpers.ts:1-134]()`. It provides foundational host facilities including persistence, API route handling (`LocalApiAgentRoutes`) `[packages/local-runtime/src/api/routes/agents.ts:122-125]()`, background task management `[packages/local-runtime/src/background-task/domain.ts:69-92]`, cron scheduling (`LocalCronRuntime`) `[packages/local-runtime/src/cron/api.ts:47-61]`, skill seeding and roots, memory, thread goals integration, and platform integrations like Feishu card actions `[packages/local-runtime/src/api/host-feishu-card-action.ts:28-56]()`.

---

## 1. Persistence, Sessions, and API Routes

The API host layer exposes endpoints for agent management, session coordination, and runtime configuration through routing classes such as `LocalApiAgentRoutes` `[packages/local-runtime/src/api/routes/agents.ts:122-125]()`. Host helpers encapsulate common operations, HTTP responses, error mapping, and authentication contexts `[packages/local-runtime/src/api/host-helpers.ts:91-134]()`.

- **`LocalApiAgentRoutes`**: Manages agent records, primary agent configurations, session listings, legacy opencode migration stubs, and root session swaps `[packages/local-runtime/src/api/routes/agents.ts:63-120]()`.
- **Persistence Ports**: Decouples storage operations via storage abstractions (`LocalRuntimeMessageStore`, `LocalTokenUsageStore`, `LocalSessionLedgerStore`, etc.) `[packages/local-runtime/src/api/host-helpers.ts:47-53]()`.

```mermaid
flowchart TB
    subgraph "API Routes Space"
        AR["LocalApiAgentRoutes"]
        HH["host-helpers.ts"]
    end
    subgraph "Session & Persistence Space"
        SC["LocalSessionController"]
        RC["RuntimeConversation"]
        RP["LocalAgentRuntimePort"]
    end
    AR --> SC
    AR --> RC
    AR --> RP
    AR --> HH
```
*Diagram 1: API Routing and Session Layer Integration*

Sources:  
- `packages/local-runtime/src/api/routes/agents.ts:63-1391`()  
- `packages/local-runtime/src/api/host-helpers.ts:1-134`()

---

## 2. Background Tasks and Cron Scheduling

Background operations are modeled via robust task domain structures and cron engines. 

- **Background Tasks (`BackgroundTask`)**: Represents asynchronous tasks (such as `bash`, `subagent`, `workflow`, or `custom`) with explicit status transitions (`queued`, `running`, `stopping`, `succeeded`, `failed`, `canceled`, `lost`) and output stores (`TaskOutputStore`) `[packages/local-runtime/src/background-task/domain.ts:3-92]()`.
- **Cron Runtime (`LocalCronRuntime`)**: Bridges cron scheduling (`CronRegistry`, `CronExecutor`) with local session execution, queue management, and message dispatching `[packages/local-runtime/src/cron/api.ts:47-61]()`, `[packages/agent-modules/cron/src/registry.ts:64-100]()`.

```mermaid
flowchart TB
    subgraph "Background Task Domain"
        BT["BackgroundTask"]
        TS["TaskStore"]
        TOS["TaskOutputStore"]
    end
    subgraph "Cron Engine"
        CR["CronRegistry"]
        CE["CronExecutor"]
    end
    BT --> TS
    BT --> TOS
    CR --> CE
```
*Diagram 2: Background Task and Cron Engine Architecture*

Sources:  
- `packages/local-runtime/src/background-task/domain.ts:1-229`()  
- `packages/local-runtime/src/cron/api.ts:1-171`()  
- `packages/agent-modules/cron/src/registry.ts:1-197`()

---

## 3. Skills Seeding, Workspaces, and Bundled Assets

The runtime configures skill search roots and registry watchers to discover and load local skills (e.g., from `.agents/skills`, `.claude/skills`, or `.minimax/skills`).

- **Skill Root Resolution**: Resolves workspace skill directories, handling symlinks, junctions across platforms (including Windows), and external source priority.
- **Skill Watchers**: Dynamically detects new `SKILL.md` files or directory retargeting, updating registries without retaining stale cached content.

Sources:  
- `packages/local-runtime/src/api/hosted-agent-capabilities.ts:72-119`()

---

## 4. Thread Goals and Tool Implementations

Thread goals provide stateful, session-scoped objectives that persist across multiple turns.

- **Goal Tools**: Implementations backing goal creation, updates, and retrieval. They validate object constraints, enforce uniqueness guards against unfinished goals, and interact with goal stores.
- **Turn Settlement Integration**: Manages turn outcomes, accounts bound usage, manages no-progress breakers, and queues continuations.

Sources:  
- `packages/local-runtime/src/api/hosted-agent-capabilities.ts:72-119`()

---

## 5. Channel and Platform Handlers

Platform-specific integrations handle inbound events, card actions, and permission replies from messaging platforms like Feishu.

- **`createFeishuCardActionHandler`**: Processes Feishu interactive card clicks, dispatching permission actions and form submissions through questionnaire bridges `[packages/local-runtime/src/api/host-feishu-card-action.ts:28-114]()`.
- **Permission & Questionnaire Bridges**: Decodes card payloads (`decodeCardAction`, `extractPermissionActionValue`) and settles pending authorization requests `[packages/local-runtime/src/api/host-feishu-card-action.ts:130-164]()`.

Sources:  
- `packages/local-runtime/src/api/host-feishu-card-action.ts:1-164`()

---

## Natural Language to Code Entity Mapping

### Legacy Runtime Components to Implementation Entities

```mermaid
graph TD
    "Agent API Routes" --> LocalApiAgentRoutes["packages/local-runtime/src/api/routes/agents.ts:LocalApiAgentRoutes"]
    "Background Tasks" --> BackgroundTaskDomain["packages/local-runtime/src/background-task/domain.ts:BackgroundTask"]
    "Cron Scheduler" --> LocalCronRuntime["packages/local-runtime/src/cron/api.ts:createLocalCronRuntime"]
    "Feishu Card Actions" --> FeishuHandler["packages/local-runtime/src/api/host-feishu-card-action.ts:createFeishuCardActionHandler"]
```
*Diagram 3: Natural Language Space to Code Entity Space (Runtime Facilities)*

Sources:  
- `packages/local-runtime/src/api/routes/agents.ts:122-125`()  
- `packages/local-runtime/src/background-task/domain.ts:69-92`()  
- `packages/local-runtime/src/cron/api.ts:101-111`()  
- `packages/local-runtime/src/api/host-feishu-card-action.ts:28-56`()

---

# Page: Agent Modules

# Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/bash-subprocess-env.ts](packages/agent-core/src/bash-subprocess-env.ts)
- [packages/agent-core/test/unit/bash-subprocess-env.test.ts](packages/agent-core/test/unit/bash-subprocess-env.test.ts)
- [packages/agent-modules/goal/src/tool-impls.ts](packages/agent-modules/goal/src/tool-impls.ts)
- [packages/agent-modules/goal/src/types.ts](packages/agent-modules/goal/src/types.ts)
- [packages/agent-modules/goal/test/unit/thread-goal/tool-impls.test.ts](packages/agent-modules/goal/test/unit/thread-goal/tool-impls.test.ts)
- [packages/agent-modules/permission/src/context.ts](packages/agent-modules/permission/src/context.ts)
- [packages/agent-modules/permission/src/tools/bash-permission.ts](packages/agent-modules/permission/src/tools/bash-permission.ts)
- [packages/agent-modules/permission/src/tools/fs-checker.ts](packages/agent-modules/permission/src/tools/fs-checker.ts)
- [packages/agent-modules/permission/src/tools/fs-permission.ts](packages/agent-modules/permission/src/tools/fs-permission.ts)
- [packages/agent-modules/permission/src/tools/path-capability.ts](packages/agent-modules/permission/src/tools/path-capability.ts)
- [packages/agent-modules/permission/test/unit/permission/bash-policy-regressions.test.ts](packages/agent-modules/permission/test/unit/permission/bash-policy-regressions.test.ts)
- [packages/agent-modules/skills/src/registry.ts](packages/agent-modules/skills/src/registry.ts)
- [packages/agent-modules/skills/src/types.ts](packages/agent-modules/skills/src/types.ts)
- [packages/local-runtime/src/permissions/facade.ts](packages/local-runtime/src/permissions/facade.ts)
- [packages/local-runtime/src/skills/roots.ts](packages/local-runtime/src/skills/roots.ts)
- [packages/local-runtime/src/thread-goal/turn-context.ts](packages/local-runtime/src/thread-goal/turn-context.ts)
- [packages/local-runtime/test/unit/local-permission-facade.test.ts](packages/local-runtime/test/unit/local-permission-facade.test.ts)
- [packages/local-runtime/test/unit/skill-directory-symlinks.test.ts](packages/local-runtime/test/unit/skill-directory-symlinks.test.ts)
- [packages/local-runtime/test/unit/thread-goal/host-integration-settlement.test.ts](packages/local-runtime/test/unit/thread-goal/host-integration-settlement.test.ts)
- [packages/tui/src/tui/rendering/terminal-text.ts](packages/tui/src/tui/rendering/terminal-text.ts)
- [packages/tui/test/unit/tui-thinking-preview.test.ts](packages/tui/test/unit/tui-thinking-preview.test.ts)

</details>



This page details the feature modules that extend the core agent's capabilities within the MiniMax codebase (`minimax-code`). These modules provide specialized subsystems such as permission enforcement, context compaction and budgeting, background tasks, cron scheduling, goal tracking, MCP integration, plugin hooks, runaway guards, session reporting, skills, system reminders, and conversation contracts.

## Permission Module

The permission module is responsible for managing and enforcing access control policies for agent operations, tool executions, and resource access across runtimes [packages/local-runtime-v2/src/service/model-system/contracts.ts:120]().

### Implementation Details

Permissions are governed by configuration modes like `default`, `acceptEdits`, `bypassPermissions`, `auto`, or `off`, as specified in `LocalRuntimeConfig` [packages/local-runtime-v2/src/service/model-system/contracts.ts:120](). Orchestration is handled by `LocalPermissionFacade`, which delegates deterministic checks to `PermissionEngine` and cloud verifications to `HttpCloudGatewayClient` [packages/local-runtime/src/permissions/facade.ts:2-25](). Path safety validations, such as `validatePath`, prevent UNC path injection and enforce working directory boundaries [packages/agent-modules/permission/src/tools/fs-permission.ts:134-194]().

### Data Flow

Diagram: Permission Enforcement Pipeline
```mermaid
graph TD
    "ToolRequest" --> LocalPermissionFacade["LocalPermissionFacade.checkPermission"];
    LocalPermissionFacade --> PermissionEngine["PermissionEngine.checkPermission"];
    PermissionEngine -- "Deterministic Match" --> EvaluateRule["LocalPermissionRuleStore"];
    PermissionEngine -- "Cloud Mode / auto" --> CloudClient["HttpCloudGatewayClient"];
    LocalPermissionFacade -- "Ask Policy" --> AskGate["applyAskGate"];
    AskGate -- "Allowed / Rewritten" --> ExecuteTool["Execute Tool Subprocess"];
    AskGate -- "Denied / Ask" --> PromptUser["Prompt User / Return Error"];
```
Sources:
* [packages/local-runtime/src/permissions/facade.ts:2-25]()
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:120]()
* [packages/agent-modules/permission/src/tools/fs-permission.ts:134-194]()

## Context Manager Module

The context manager module (`packages/agent-modules/context-manager`) maintains and optimizes conversational state, estimating token counts, managing dynamic max tokens, and triggering automatic context compaction.

### Implementation Details

Token budgeting and compaction thresholds are implemented in `resolveCompactionTokenBudget` and `resolveDynamicMaxTokens` [packages/agent-modules/context-manager/src/provider-budget.ts:7-64](). The function `resolveCompactionTokenBudget` computes the conservative `providerInputLimit` and `automaticTriggerAt` based on the model's context window and configured output limits [packages/agent-modules/context-manager/src/provider-budget.ts:19-64]().

### Data Flow

```mermaid
graph TD
    "IncomingPrompt" --> BpeTokenEstimator["BpeTokenEstimator"];
    BpeTokenEstimator --> TokenCountEstimate["TokenCountEstimate"];
    TokenCountEstimate --> EvaluateCompactionTrigger["EvaluateCompactionTrigger"];
    EvaluateCompactionTrigger -- "Exceeds Trigger" --> AutomaticContextCompactor["AutomaticContextCompactor"];
    EvaluateCompactionTrigger -- "Within Budget" --> ResolveDynamicMaxTokens["ResolveDynamicMaxTokens"];
    AutomaticContextCompactor --> ToolArchiveOrLLMCheckpoint["ToolArchiveOrLLMCheckpoint"];
```
Sources:
* [packages/agent-modules/context-manager/src/provider-budget.ts:7-64]()
* [packages/agent-modules/context-manager/src/index.ts:1-71]()

## Background Task Module

The background task module enables asynchronous operations within agent sessions, preventing long-running procedures (such as file indexing or remote polling) from blocking the main conversation loop.

### Implementation Details

Background tasks interface with session queues managed by `local-runtime-v2` application layers. Tasks write events via event streams to keep the transcript and UI updated asynchronously.

### Data Flow

```mermaid
graph TD
    "AgentToolOrCron" --> EnqueueAsyncTask["EnqueueAsyncTask"];
    EnqueueAsyncTask --> SessionQueueWorker["SessionQueueWorker"];
    SessionQueueWorker --> ExecuteAsyncOperation["ExecuteAsyncOperation"];
    ExecuteAsyncOperation --> PiEventWriter["PiEventWriter"];
    PiEventWriter --> UIEventBridge["UIEventBridge"];
```
Sources:
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:1-189]()

## Cron Module

The cron module (`packages/agent-tools/src/shared/cron-schedule-input.ts` and `packages/local-runtime/src/cron/once-time.ts`) provides scheduling capabilities for recurring or delayed agent tasks.

### Implementation Details

Cron schedules and relative durations (e.g., `1w`, `2d`, `30s`) are parsed and validated using `parseOnceRunAtMs` and `everyToCronExpression` [packages/agent-tools/src/shared/cron-schedule-input.ts:28-207](). Invalid inputs throw a `LocalMavisCronValidationError` with status code `400` [packages/agent-tools/src/shared/cron-schedule-input.ts:2-11]().

### Data Flow

```mermaid
graph TD
    "CronInput" --> parseOnceRunAtMs["parseOnceRunAtMs"];
    parseOnceRunAtMs --> ValidateFutureTimestamp["ValidateFutureTimestamp"];
    ValidateFutureTimestamp -- "Valid" --> ScheduleTimerJob["ScheduleTimerJob"];
    ValidateFutureTimestamp -- "Invalid" --> LocalMavisCronValidationError["LocalMavisCronValidationError"];
```
Sources:
* [packages/agent-tools/src/shared/cron-schedule-input.ts:2-207]()
* [packages/local-runtime/src/cron/once-time.ts:1-192]()

## Goal Module

The goal module (`packages/agent-modules/goal`) handles thread-level objectives, tracking progress, constraints, token budgets, and verification states across turns [packages/agent-modules/goal/src/types.ts:1-38]().

### Implementation Details

Tool implementations such as `CreateGoalTool` and `UpdateGoalTool` are bound using `@bindTool` and operate against the `ThreadGoalStore` port [packages/agent-modules/goal/src/tool-impls.ts:1-20](). Per-turn state and signals are coordinated via `GoalTurnContextRegistry` [packages/local-runtime/src/thread-goal/turn-context.ts:39-118](). Goals support states like `active`, `paused`, `blocked`, `complete`, `budget_limited`, and `usage_limited` [packages/agent-modules/goal/src/types.ts:40-47]().

### Data Flow

Diagram: Goal Tool Execution & Registry Architecture
```mermaid
graph TD
    "ModelToolCall" --> CreateGoalTool["CreateGoalTool.execute"];
    CreateGoalTool --> ValidateThreadGoalObjective["ValidateThreadGoalObjective"];
    ValidateThreadGoalObjective -- "Valid" --> ThreadGoalStore["ThreadGoalStore.create"];
    ThreadGoalStore --> GoalTurnContextRegistry["GoalTurnContextRegistry.collectSignal"];
    GoalTurnContextRegistry --> SSEBannerUpdate["ThreadGoalToolMutationListener"];
```
Sources:
* [packages/agent-modules/goal/src/tool-impls.ts:1-20]()
* [packages/agent-modules/goal/src/types.ts:40-47]()
* [packages/local-runtime/src/thread-goal/turn-context.ts:39-118]()

## MCP Module

The MCP (MiniMax Client Protocol) module facilitates structured client-server interactions, tool discovery, and schema disclosure between agents and external plugin hosts.

### Implementation Details

MCP tools and disclosure registries operate inside `packages/agent-tools`, serializing protocol messages and validating tool schemas against runtime capabilities.

### Data Flow

```mermaid
graph TD
    "MCPClientRequest" --> MCPServerHandler["MCPServerHandler"];
    MCPServerHandler --> ToolDiscoveryRegistry["ToolDiscoveryRegistry"];
    ToolDiscoveryRegistry --> ExecuteMCPTool["ExecuteMCPTool"];
    ExecuteMCPTool --> SerializeProtocolResponse["SerializeProtocolResponse"];
```
Sources:
* [packages/agent-tools/src/shared/cron-schedule-input.ts:1-207]()

## Plugin Hooks Module

The plugin hooks module provides extension points allowing external plugins to intercept turn execution, modify prompts, and inspect LLM calls.

### Implementation Details

Hooks hook into the turn runner pipeline before and after LLM calls, receiving structured inputs (`PiBeforeLlmCallHookInput`, `PiAfterLlmCallHookInput`) and returning decisions (`PiBeforeLlmCallHookDecision`).

### Data Flow

```mermaid
graph TD
    "TurnRunner" --> PiBeforeLlmCallHook["PiBeforeLlmCallHook"];
    PiBeforeLlmCallHook --> PluginHookRegistry["PluginHookRegistry"];
    PluginHookRegistry -- "Modify Context / Append" --> LLMCall["LLMCall"];
    LLMCall --> PiAfterLlmCallHook["PiAfterLlmCallHook"];
```
Sources:
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:1-189]()

## Runaway Guard Module

The runaway guard module prevents infinite loops and excessive tool invocation streaks during agent turns.

### Implementation Details

Resolved via `runawayGuard` configuration in `LocalConversationRuntimeConfig` [packages/local-runtime-v2/src/service/model-system/contracts.ts:136](), the guard tracks consecutive zero-progress turns or rapid tool recursion and aborts execution when thresholds are crossed.

### Data Flow

```mermaid
graph TD
    "AgentTurnExecution" --> RunawayGuardEvaluator["RunawayGuardEvaluator"];
    RunawayGuardEvaluator --> CheckNoProgressStreak["CheckNoProgressStreak"];
    CheckNoProgressStreak -- "Exceeds Threshold" --> AbortTurnExecution["AbortTurnExecution"];
    CheckNoProgressStreak -- "Normal" --> ContinueTurn["ContinueTurn"];
```
Sources:
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:136]()

## Session Report Module

The session report module compiles comprehensive logs, token usage statistics, and event histories for completed or active sessions.

### Implementation Details

Using event writers and turn identifiers, session reports aggregate structured records to facilitate debugging and telemetry.

### Data Flow

```mermaid
graph TD
    "SessionEvents" --> PiEventWriter["PiEventWriter"];
    PiEventWriter --> TranscriptStore["TranscriptStore"];
    TranscriptStore --> SessionReportAggregator["SessionReportAggregator"];
    SessionReportAggregator --> FinalReportOutput["FinalReportOutput"];
```
Sources:
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:1-189]()

## Skills Module

The skills module encapsulates specialized capabilities, predefined prompts, and bundled tool definitions provided by the host runtime.

### Implementation Details

Managed via `SkillRegistry`, skills are discovered across configured `SkillSourceRoot` directories, validated, and ranked by precedence [packages/agent-modules/skills/src/registry.ts:97-174](). Content variables such as `{{DATA_DIR}}` are resolved dynamically [packages/agent-modules/skills/src/registry.ts:64-70](), and directory watchers keep the snapshot up-to-date.

### Data Flow

```mermaid
graph TD
    "SkillSourceRoot" --> SkillRegistry["SkillRegistry.refresh"];
    SkillRegistry --> ParseSkillFile["parseSkillFile"];
    ParseSkillFile --> ResolvePrecedence["resolvePrecedence"];
    ResolvePrecedence --> SkillSnapshot["SkillSnapshot"];
```
Sources:
* [packages/agent-modules/skills/src/registry.ts:64-174]()
* [packages/agent-modules/skills/src/types.ts:1-12]()

## System Reminder Module

The system reminder module injects contextual metadata, session identifiers, and time reminders into the agent's prompt stream.

### Implementation Details

Functions like `agentContextProvider`, `buildAgentContextBlock`, and `buildSlimAgentContextBlock` format environment payloads (such as `sessionId` and current timestamps) to minute precision [packages/local-runtime/test/unit/turn-reminder-context.test.ts:1-59]().

### Data Flow

```mermaid
graph TD
    "AgentEnv" --> agentContextProvider["agentContextProvider"];
    agentContextProvider --> buildSlimAgentContextBlock["buildSlimAgentContextBlock"];
    buildSlimAgentContextBlock --> SystemPromptBuffer["SystemPromptBuffer"];
```
Sources:
* [packages/local-runtime/test/unit/turn-reminder-context.test.ts:1-59]()

## Conversation Contract Module

The conversation contract module enforces structural rules, message ordering, and schema compliance across agent-user dialogue.

### Implementation Details

Contracts validate assistant messages, role alternation, and required sign-offs to ensure adherence to protocol specifications.

### Data Flow

```mermaid
graph TD
    "IncomingMessage" --> ConversationContractValidator["ConversationContractValidator"];
    ConversationContractValidator -- "Valid" --> AppendToTranscript["AppendToTranscript"];
    ConversationContractValidator -- "Violation" --> RejectOrCorrectMessage["RejectOrCorrectMessage"];
```
Sources:
* [packages/local-runtime-v2/src/service/model-system/contracts.ts:1-189]()

---

# Page: Agent Tools and Extensions

# Agent Tools and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-sync-0.5.5.md](docs/source-sync-0.5.5.md)
- [docs/source-sync.md](docs/source-sync.md)
- [packages/agent-tools/src/desktop/builtin-defs.ts](packages/agent-tools/src/desktop/builtin-defs.ts)
- [packages/agent-tools/src/desktop/local-bash-contract.ts](packages/agent-tools/src/desktop/local-bash-contract.ts)
- [packages/agent-tools/src/desktop/local-bash-timing.ts](packages/agent-tools/src/desktop/local-bash-timing.ts)
- [packages/agent-tools/src/desktop/local-memory.ts](packages/agent-tools/src/desktop/local-memory.ts)
- [packages/agent-tools/src/desktop/local-pi-tools.ts](packages/agent-tools/src/desktop/local-pi-tools.ts)
- [packages/agent-tools/src/shared/replace-all-edit.test.ts](packages/agent-tools/src/shared/replace-all-edit.test.ts)
- [packages/agent-tools/src/shared/replace-all-edit.ts](packages/agent-tools/src/shared/replace-all-edit.ts)
- [packages/agent-tools/test/desktop/local-bash-output.test.ts](packages/agent-tools/test/desktop/local-bash-output.test.ts)
- [packages/agent-tools/test/desktop/local-bash-timeout.test.ts](packages/agent-tools/test/desktop/local-bash-timeout.test.ts)
- [packages/local-runtime-v2/test/unit/agent/storage/agent.repository.test.ts](packages/local-runtime-v2/test/unit/agent/storage/agent.repository.test.ts)
- [packages/local-runtime/src/turns/diff-api.ts](packages/local-runtime/src/turns/diff-api.ts)
- [packages/local-runtime/test/unit/child-bash-lifecycle.test.ts](packages/local-runtime/test/unit/child-bash-lifecycle.test.ts)
- [packages/local-runtime/test/unit/session-diff-fallback.test.ts](packages/local-runtime/test/unit/session-diff-fallback.test.ts)
- [third_party/pi-mono/packages/coding-agent/src/core/tools/bash.ts](third_party/pi-mono/packages/coding-agent/src/core/tools/bash.ts)

</details>



## Overview and Scope

The `packages/agent-tools` package provides the implementation layer for agent interactions across multiple environments, including desktop host runtimes, cloud execution environments, Model Context Protocol (MCP) disclosure, plugin hooks, and shared utilities. It works alongside `agent-extension` and `agent-runtime` glue layers to bind capabilities into the turn runner and UI surfaces [packages/agent-tools/src/desktop/builtin-defs.ts:1-129]().

The package is organized into several key submodules:
- **`desktop`**: Local filesystem, shell, and host-integrated tool definitions (`builtin-defs.ts`) and implementations (`local-pi-tools.ts`) powered by the Pi coding agent ecosystem [packages/agent-tools/src/desktop/builtin-defs.ts:1-129](), [packages/agent-tools/src/desktop/local-pi-tools.ts:1-150]().
- **`plugin-hooks`**: Lifecycle hook execution, runners, and coordinators for plugins [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-39]().
- **`shared`**: Cross-cutting utilities like read/write guards, video/PDF readers, edit-capture mechanisms, replace-all edit builders, and operation classifiers [packages/agent-tools/src/shared/replace-all-edit.ts:1-55]().
- **`cloud`**: Cloud-specific tool bindings and execution wrappers.
- **`mcp-disclosure`**: Protocols and safety gates for Model Context Protocol tool exposure.

Sources:
- [packages/agent-tools/src/desktop/builtin-defs.ts:1-129]()
- [packages/agent-tools/src/desktop/local-pi-tools.ts:1-150]()
- [packages/agent-tools/src/shared/replace-all-edit.ts:1-55]()

---

## Desktop Tool Definitions and Local Pi Integration

The desktop module declares built-in tool definitions (`LocalReadToolDef`, `LocalWriteToolDef`, `LocalEditToolDef`, `LocalBashToolDef`, `LocalTodoWriteToolDef`, `LocalSkillToolDef`) using TypeBox schemas [packages/agent-tools/src/desktop/builtin-defs.ts:18-135](). These definitions establish execution modes (`parallel` vs `sequential`) and detailed prompt guidance for the model.

### Tool Implementations and `@bindTool` Decorators

Tool classes use decorators and binder functions from `@mavis/agent-core/tools` to bind schema definitions to runtime execution classes [packages/agent-tools/src/desktop/local-pi-tools.ts:8-14]() . For instance, `LocalReadTool` wraps the Pi coding agent read tool and applies device guards, irregular file checks, and specialized media readers [packages/agent-tools/src/desktop/local-pi-tools.ts:25-35]().

Title: "Desktop Tool Binding Architecture"
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["LocalReadToolDef"] -->|Schema & Metadata| B["@bindTool(LocalReadToolDef)"]
        B --> C["LocalReadTool"]
        C -->|Calls| D["createReadTool()"]
        C -->|Guards| E["checkBlockedDeviceRead()"]
        C -->|Guards| F["checkNonRegularFileRead()"]
        G["LocalBashToolDef"] --> H["createLocalBashToolDefinition()"]
        H -->|Renders Rules| I["LocalBashTurnCapabilities"]
    end

    subgraph "Natural Language Space"
        NL1["Agent File Reading"] --> NL2["Filesystem Scope Check"]
        NL2 --> NL3["Device & FIFO Prevention"]
        NL4["Shell Execution"] --> NL5["Environment & Platform Constraints"]
    end

    C -.-> NL2
    I -.-> NL5
```
Sources:
- [packages/agent-tools/src/desktop/builtin-defs.ts:18-135]()
- [packages/agent-tools/src/desktop/local-pi-tools.ts:8-35]()
- [packages/agent-tools/src/desktop/local-bash-contract.ts:13-42]()

---

## Bash Contracts, Shell Capabilities, and Timeout Management

The `local-bash-contract.ts` file manages tool generation for shell interactions based on active host capabilities, including background execution support, native file deletion routing, and resolved shell type (`bash`, `sh`, `pwsh`, or `powershell`) [packages/agent-tools/src/desktop/local-bash-contract.ts:7-21]().

### Shell Rules and Execution Safeguards

The `createLocalBashToolDefinition` function clones the base bash schema and injects platform-specific usage rules—such as encoding rules for PowerShell 5.1 (`-Encoding UTF8` with BOM) versus PowerShell 7—directly into the tool description [packages/agent-tools/src/desktop/local-bash-contract.ts:23-47]().

Timeout handling and foreground output constraints are enforced via `resolveLocalBashTiming`, capping foreground commands and managing background task promotion [packages/agent-tools/test/desktop/local-bash-timeout.test.ts:6-26](). Foreground output truncation preserves head/tail lines when byte size exceeds `DESKTOP_BASH_MAX_BYTES` [packages/agent-tools/test/desktop/local-bash-output.test.ts:11-96]().

Sources:
- [packages/agent-tools/src/desktop/local-bash-contract.ts:7-47]()
- [packages/agent-tools/test/desktop/local-bash-timeout.test.ts:6-26]()
- [packages/agent-tools/test/desktop/local-bash-output.test.ts:11-96]()

---

## Replace-All Edit Handling and Shared Utilities

The `packages/agent-tools/src/shared` directory contains core processing logic shared across tool implementations, including `buildReplaceAllEdit` in `replace-all-edit.ts` [packages/agent-tools/src/shared/replace-all-edit.ts:49-55]().

### Replace-All Semantics and Pi Edit Space

Because the underlying Pi edit tool models single unique-match edits, `buildReplaceAllEdit` collapses all occurrences of `old_string` into a single full-file replacement [packages/agent-tools/src/shared/replace-all-edit.ts:1-12]() . The utility strips BOM markers and normalizes line endings to LF before matching, enabling robust multi-line and literal replacements without breaking Pi's verification pipeline [packages/agent-tools/src/shared/replace-all-edit.ts:43-77]().

Sources:
- [packages/agent-tools/src/shared/replace-all-edit.ts:1-77]()
- [packages/agent-tools/src/shared/replace-all-edit.test.ts:1-72]()

---

## Plugin Hooks and System Message Projection

The plugin hooks subsystem integrates external scripts and plugins into the core turn lifecycle, managing event distribution, warning aggregation, and presentation formatting [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-39]().

### Plugin Hook Coordinator and Execution

The `PluginHookCoordinator` and `PluginHookRunner` coordinate hook execution across session lifecycles and tool invocations [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-39](). When hook results or decisions contain system messages or diagnostics, `emitLocalPluginHookWarnings` creates durable runtime warnings via `buildRuntimeWarningEvent` [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:76-156]().

Title: "Plugin Hook Warning & Projection Architecture"
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["PluginHookRunner"] -->|Returns Decision| B["emitLocalPluginHookWarnings()"]
        B -->|Checks Deduplication| C["WarningEmissionState"]
        B -->|Builds Event| D["buildRuntimeWarningEvent()"]
        D -->|Wraps MsgType.SystemEvent| E["StreamRespEvent"]
        E -->|Appends via Writer| F["PiEventWriter.appendEvents()"]
        G["projectHookSystemMessage()"] -->|Projects Cell| H["TranscriptCell"]
    end

    subgraph "Natural Language Space"
        NL1["Plugin Execution"] --> NL2["Hook Decision & System Message"]
        NL2 --> NL3["Deduplicated Warning Stream"]
        NL3 --> NL4["TUI Warning Surface Display"]
    end

    E -.-> G
    H -.-> NL4
```
Sources:
- [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-164]()
- [packages/agent-core/src/event-bridge/runtime-warning.ts:34-62]()
- [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:5-37]()

---

# Page: Sandbox and Browser Execution

# Sandbox and Browser Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/config/src/config.ts](packages/config/src/config.ts)
- [packages/config/src/minimax-model-catalog.ts](packages/config/src/minimax-model-catalog.ts)
- [packages/config/test/builtin-model-fallback.test.ts](packages/config/test/builtin-model-fallback.test.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service.test.ts](packages/local-runtime-v2/src/service/model-system/management/service.test.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.test.ts](packages/local-runtime-v2/src/service/model-system/resolution/local-model-resolver.test.ts)
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts](packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts)
- [packages/local-runtime-v2/test/integration/compaction-openai-transport.integration.test.ts](packages/local-runtime-v2/test/integration/compaction-openai-transport.integration.test.ts)
- [packages/tui/test/unit/tui-provider-onboarding.test.ts](packages/tui/test/unit/tui-provider-onboarding.test.ts)
- [test/byok.test.mjs](test/byok.test.mjs)
- [third_party/pi-mono/MINIMAX_CHANGES.md](third_party/pi-mono/MINIMAX_CHANGES.md)
- [third_party/pi-mono/packages/ai/src/providers/openai-completions.ts](third_party/pi-mono/packages/ai/src/providers/openai-completions.ts)
- [third_party/pi-mono/packages/ai/test/openai-completions-empty-tools.test.ts](third_party/pi-mono/packages/ai/test/openai-completions-empty-tools.test.ts)

</details>



This page details the implementation and architecture of secure code execution and browser automation in `minimax-code`, specifically covering the `third_party/sandbox-runtime` fork, native integrity validation, the macOS seatbelt backend (`srt-macos`), and `packages/browser-core` automation.

---

## 1. Sandbox Runtime and Integrity Architecture

The `third_party/sandbox-runtime` directory maintains a specialized fork of a sandbox runtime environment. It provides process isolation for executing untrusted agent code and shell commands securely on the host system.

### Configuration and Native Integrity

Sandbox options are managed via configuration parsers that define constraints and backend profiles [packages/config/src/config.ts:134-137](). To ensure that underlying binaries or native helper scripts inside the sandbox runtime have not been tampered with, the monorepo incorporates strict validation and version locking as tested in `srt-macos.test.ts` [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts:42-64]().

```mermaid
graph TD
    subgraph "Configuration and Verification"
        A["parseSandboxConfig() \n packages/config/src/config.ts:134-137"] --> B["Effective Policy Compilation \n packages/local-runtime-v2/src/service/sandbox/effective-policy.js"]
        B --> C["Invocation Context & Security Profile \n packages/local-runtime-v2/src/service/sandbox/invocation-context.js"]
    end
    subgraph "Backend Execution"
        C --> D["srt-macos.test.ts \n packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts"]
        D --> E["createSrtMacosBackend() \n packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.js"]
    end
```
Title: "Sandbox Runtime Verification and Seatbelt Execution Flow"
Sources:
- [packages/config/src/config.ts:134-137]()
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts:42-64]()

### macOS Seatbelt Backend

For macOS hosts, the runtime integrates a Seatbelt-based sandboxing mechanism (`srt-macos`). The test suite for this backend validates policy enforcement, file system boundaries, and process capability restrictions [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts:66-107](). The backend ensures that operations such as unlinking or file writing are restricted to designated workspaces while safeguarding sensitive host configurations and credential stores.

Sources:
- [packages/config/src/config.ts:134-137]()
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts:42-107]()

---

## 2. Browser Automation Core (`packages/browser-core`)

The `packages/browser-core` package provides programmatic browser automation capabilities, enabling coding agents to execute web scraping, UI interaction, and end-to-end testing tasks.

### Configuration and Data Flow

Browser automation settings are configured via central config parsers [packages/config/src/config.ts:129-132]() and consumed by the TUI and headless runners for headless operations.

```mermaid
graph TD
    subgraph "Product Entry Layer"
        A["TUI & CLI \n packages/config/src/config.ts:129-132"] --> B["parseBrowserConfig() \n packages/config/src/config.ts:129-132"]
    end
    subgraph "Automation Core"
        B --> C["BrowserCoreAutomation \n packages/browser-core"]
        C --> D["Playwright/Puppeteer Protocol Layer"]
    end
    subgraph "Target Environment"
        D --> E["Headless Browser Instance"]
    end
```
Title: "Browser Automation Architecture and Control Flow"
Sources:
- [packages/config/src/config.ts:129-132]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [packages/tui/src/cli/main.ts](packages/tui/src/cli/main.ts)
- [packages/tui/src/cli/network-proxy.ts](packages/tui/src/cli/network-proxy.ts)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/network-proxy-socks5.test.ts](packages/tui/test/unit/network-proxy-socks5.test.ts)
- [packages/tui/test/unit/network-proxy.test.ts](packages/tui/test/unit/network-proxy.test.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [release/public-source.json](release/public-source.json)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



This page provides a high-level overview of the user interface components within the `minimax-code` project, primarily focusing on the `packages/tui` directory [packages/tui/src/tui/app.ts:63-141](). It covers the interactive Terminal User Interface (TUI), headless execution modes, the Agent Client Protocol (ACP) adapter, and shared command-line interface (CLI) plumbing [packages/tui/src/cli/main.ts:86-173](). Deeper technical details for each of these areas are covered in their respective child pages.

Sources:
- [packages/tui/src/tui/app.ts:63-141]()
- [packages/tui/src/cli/main.ts:86-173]()

## Interactive TUI

The interactive TUI, assembled via `createTuiApp` in `packages/tui/src/tui/app.ts`, serves as the primary user-facing component for direct interaction with the MiniMax coding agent [packages/tui/src/tui/app.ts:63-141](). It provides a rich terminal experience for users to initiate sessions, observe agent progress via `TuiChatController`, and interact with the agent's responses [packages/tui/src/tui/app.ts:132-141](). This includes rendering components, managing product context, and handling update and check-in flows [packages/tui/src/tui/app.ts:48-50]().

For details, see [Interactive TUI](#4.1).

Sources:
- [packages/tui/src/tui/app.ts:48-141]()

## Headless and ACP Modes

Beyond the interactive TUI, `minimax-code` supports non-interactive execution through headless mode (`runExec` in `packages/tui/src/cli/main.ts`) and integration via the Agent Client Protocol (`runAcp`) [packages/tui/src/cli/main.ts:141-156](). Headless mode allows the agent to run without a direct user interface for automated tasks or scripting [packages/tui/src/cli/main.ts:141-149](). The ACP adapter provides a programmatic interface for external systems to communicate with and control the agent [packages/tui/src/cli/main.ts:150-156]().

For details, see [Headless and ACP Modes](#4.2).

Sources:
- [packages/tui/src/cli/main.ts:141-156]()

## Observability, Analytics and Telemetry

The observability subsystem handles monitoring and data collection within the application, implemented via modules like `TuiObservability` [packages/tui/test/unit/tui-app.test.ts:133-160](). This includes session analytics, error reporting, and telemetry. The system features privacy redaction safeguards to exclude sensitive information before diagnostic uploads or event streams are processed.

For details, see [Observability, Analytics and Telemetry](#4.3).

Sources:
- [packages/tui/test/unit/tui-app.test.ts:133-160]()

## User Interface Architecture Overview

The user interface layer acts as the entry point for user interaction, translating CLI flags and terminal inputs into actions processed by application services and runtimes.

### Diagram: User Interface Component Flow

```mermaid
graph TD
    User["UserInteraction"] --> TUI["createTuiApp(packages/tui/src/tui/app.ts)"]
    User --> CLI["runTuiCli(packages/tui/src/cli/main.ts)"]
    ExternalSystem["ExternalSystem"] --> ACP["runAcpAdapter(packages/code-acp)"]

    TUI --> CliService["CliService"]
    CLI --> CliService
    ACP --> CliService

    CliService --> LocalApplications["LocalRuntimeV2(packages/local-runtime-v2)"]
    LocalApplications --> SessionTurnAgentServices["SessionTurnAgentServices"]
    SessionTurnAgentServices --> PiModelProvidersLocalTools["PiModelProvidersLocalTools"]

    subgraph UserInterfaceLayer
        TUI
        CLI
        ACP
    end

    subgraph CoreRuntime
        CliService
        LocalApplications
        SessionTurnAgentServices
        PiModelProvidersLocalTools
    end
```
Sources:
- [packages/tui/src/tui/app.ts:63-141]()
- [packages/tui/src/cli/main.ts:86-173]()

### Diagram: CLI and Runtime Plumbing

This diagram illustrates how proxy configuration and CLI entry points route requests into the core chat controller and runtime layers.

```mermaid
graph TD
    Process["ProcessEnv"] --> ConfigureProxy["configureTuiNetworkProxy(packages/tui/src/cli/network-proxy.ts)"]
    ConfigureProxy --> ResolveConfig["resolveTuiProxyConfiguration"]
    ResolveConfig --> RunCli["runTuiCli(packages/tui/src/cli/main.ts)"]
    RunCli --> LaunchTui["launchTui(packages/tui/src/tui/launcher.ts)"]
    LaunchTui --> CreateApp["createTuiApp(packages/tui/src/tui/app.ts)"]
    CreateApp --> Controller["TuiChatController(packages/tui/src/tui/controller/chat-controller.ts)"]

    subgraph CLIPlumbing
        Process
        ConfigureProxy
        ResolveConfig
        RunCli
    end

    subgraph TUIExecution
        LaunchTui
        CreateApp
        Controller
    end
```
Sources:
- [packages/tui/src/cli/main.ts:86-173]()
- [packages/tui/src/cli/network-proxy.ts:69-120]()
- [packages/tui/src/tui/app.ts:63-141]()

---

# Page: Interactive TUI

# Interactive TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [packages/config/src/tui-config.ts](packages/config/src/tui-config.ts)
- [packages/tui/src/tui/app-composition.ts](packages/tui/src/tui/app-composition.ts)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/src/tui/launcher.ts](packages/tui/src/tui/launcher.ts)
- [packages/tui/src/tui/platform/terminal-title.ts](packages/tui/src/tui/platform/terminal-title.ts)
- [packages/tui/src/tui/shell/status-line-config.ts](packages/tui/src/tui/shell/status-line-config.ts)
- [packages/tui/src/types/tui-app.ts](packages/tui/src/types/tui-app.ts)
- [packages/tui/src/update/application.ts](packages/tui/src/update/application.ts)
- [packages/tui/src/update/install-source.ts](packages/tui/src/update/install-source.ts)
- [packages/tui/src/update/prefix-update.ts](packages/tui/src/update/prefix-update.ts)
- [packages/tui/src/update/versioned-prefix.ts](packages/tui/src/update/versioned-prefix.ts)
- [packages/tui/test/unit/host-tui-settings.test.ts](packages/tui/test/unit/host-tui-settings.test.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [packages/tui/test/unit/update-application.test.ts](packages/tui/test/unit/update-application.test.ts)
- [packages/tui/test/unit/update-runtime.test.ts](packages/tui/test/unit/update-runtime.test.ts)
- [packages/tui/test/unit/wsl-attachment-paths.test.ts](packages/tui/test/unit/wsl-attachment-paths.test.ts)
- [release/public-source.json](release/public-source.json)
- [scripts/check-windows-source-location.mjs](scripts/check-windows-source-location.mjs)
- [test/vitest-suites.json](test/vitest-suites.json)
- [test/windows-contract.test.mjs](test/windows-contract.test.mjs)

</details>



The **Interactive TUI** (Terminal User Interface) located in `packages/tui` provides the terminal-based MCode client experience. It manages application initialization, terminal lifecycle setup, process options, configuration persistence, update management, and native OS/terminal helpers while coordinating agent turns and rendering.

For details on differential rendering, transcript views, and widget layouts, see [TUI Engine and Rendering](#4.1.1). For chat state machines and turn projection, see [Chat Controller and Transcript Projection](#4.1.2). For slash commands, navigation flows, and UI pickers, see [Commands, Flows and Feature Screens](#4.1.3).

---

## 1. Application Composition and Launcher

The entry point for the interactive session is governed by `launchTui()` in `packages/tui/src/tui/launcher.ts` [packages/tui/src/tui/launcher.ts:106-133](), which configures the runtime environment, observability telemetry, authentication state, and session settings before instantiating the main application via `createTuiApp()` in `packages/tui/src/tui/app.ts` [packages/tui/src/tui/app.ts:72-133]().

`CreateTuiAppOptions` (`packages/tui/src/types/tui-app.ts`) defines the contract for runtime bindings, terminal capabilities, theme selections, data directories, and customized status line items [packages/tui/src/types/tui-app.ts:31-103](). The composition root (`packages/tui/src/tui/app-composition.ts`) consolidates widget layout factories, renderers, theme managers, and clipboard utilities [packages/tui/src/tui/app-composition.ts:124-140]().

```mermaid
title "TUI Application Launch Flow"
graph TD
  CLI["CLIEntrypoint (cli/main.ts)"] -->|Calls| LAUNCH["launchTui (launcher.ts)"]
  LAUNCH -->|ResolvesConfig&Auth| APP["createTuiApp (app.ts)"]
  APP -->|Initializes| RENDERER["McodeInteractiveRenderer (renderer/index.js)"]
  APP -->|Initializes| CTRL["TuiChatController (chat-controller.js)"]
  RENDERER -->|Renders| TERM["ProcessTerminal (engine/public.js)"]
```
Sources: `packages/tui/src/tui/launcher.ts:106-133]`, `packages/tui/src/tui/app.ts:72-133]`, `packages/tui/src/types/tui-app.ts:31-103]`, `packages/tui/src/tui/app-composition.ts:124-140]()`

---

## 2. Core Sub-Topics and Child Navigation

The TUI architecture is split into three primary child domains:

- **[TUI Engine and Rendering](#4.1.1)**: Covers `TuiBase`, `TuiMainScreen`, differential rendering buffers, transcript layout, surface hosting, scroll views, editor widgets, and terminal abstraction layers.
- **[Chat Controller and Transcript Projection](#4.1.2)**: Covers `TuiChatController`, turn projection state machines, transcript stores, draft recovery, visible presentation rules, and output rate pacing.
- **[Commands, Flows and Feature Screens](#4.1.3)**: Covers the slash command catalog, command/chrome/feature/goal/session mutation flows, plugin mentions, model pickers, theme selectors, and status line items.

Sources: `packages/tui/src/tui/app.ts:18-50]()`

---

## 3. Settings, Updates, and Check-In Flows

The TUI maintains local settings (such as TUI mode and theme choices) in the workspace/data directory using host utility functions (`readTuiModeSetting`, `writeTuiModeSetting`, `readTuiThemeSetting`, `writeTuiThemeSetting`) [packages/tui/src/launcher.ts:84-89]() and parses presentation blocks from `config.yaml` via presentation config readers [docs/tui-capabilities.md:41-57](). 

Application updates and release manifest validation are handled by `McodeUpdateApplication` (`packages/tui/src/update/application.ts`) [packages/tui/src/update/application.ts:121-177]() alongside prefix staging and process-guard management.

```mermaid
title "Natural Language Space to Code Entity Space: Update and Configuration Flow"
graph TD
  subgraph "NaturalLanguageSpace"
    NL["User config.yaml and CLI update flags"]
  end

  subgraph "CodeEntitySpace"
    CFG["readTuiPresentationConfig (status-line-config.ts)"]
    SET["tui-settings.ts Persistence"]
    UPD["McodeUpdateApplication (application.ts)"]
    PRF["detectMcodeInstallSource (install-source.ts)"]
  end

  NL --> CFG
  NL --> SET
  NL --> UPD
  UPD --> PRF
```
Sources: `docs/tui-capabilities.md:41-57]`, `packages/tui/src/tui/launcher.ts:84-89]`, `packages/tui/src/update/application.ts:121-177]()`

---

## 4. Native Helpers and Terminal Integration

Native platform helpers manage window dimensions, clipboard access (`readTuiClipboardText`, `writeTuiClipboardText`) [packages/tui/src/tui/app-composition.ts:129-136](), external targets, and dynamic terminal titles (`TuiTerminalTitle` in `packages/tui/src/tui/platform/terminal-title.ts`) [packages/tui/src/tui/platform/terminal-title.ts](). Terminal capabilities are detected via capability inspection routines to select appropriate rendering profiles, fallback sequences, and OSC 7501 program status reporting [docs/tui-capabilities.md:19-35]().

```mermaid
title "Natural Language Space to Code Entity Space: Terminal Title and Native Helper Integration"
graph LR
  subgraph "NaturalLanguageSpace"
    STATE["Active agent state or session mutation"]
  end

  subgraph "CodeEntitySpace"
    CTRL["TuiChatController (chat-controller.js)"]
    TITLE["TuiTerminalTitle (terminal-title.ts)"]
    TERM["ProcessTerminal (engine/public.js)"]
  end

  STATE --> CTRL
  CTRL -->|Status & Session Events| TITLE
  TITLE -->|ANSI Sequences| TERM
```
Sources: `packages/tui/src/tui/app-composition.ts:129-136]`, `docs/tui-capabilities.md:19-35]`, `packages/tui/src/tui/platform/terminal-title.ts()`

---

# Page: TUI Engine and Rendering

# TUI Engine and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tui/src/observability/local-observability.ts](packages/tui/src/observability/local-observability.ts)
- [packages/tui/src/tui/controller/interaction/external-editor-flow.ts](packages/tui/src/tui/controller/interaction/external-editor-flow.ts)
- [packages/tui/src/tui/controller/projection/turn-live-projection.ts](packages/tui/src/tui/controller/projection/turn-live-projection.ts)
- [packages/tui/src/tui/engine/LOCAL_CHANGES.json](packages/tui/src/tui/engine/LOCAL_CHANGES.json)
- [packages/tui/src/tui/engine/LOCAL_CHANGES.md](packages/tui/src/tui/engine/LOCAL_CHANGES.md)
- [packages/tui/src/tui/engine/components/markdown.ts](packages/tui/src/tui/engine/components/markdown.ts)
- [packages/tui/src/tui/engine/components/scroll-view.ts](packages/tui/src/tui/engine/components/scroll-view.ts)
- [packages/tui/src/tui/engine/terminal.ts](packages/tui/src/tui/engine/terminal.ts)
- [packages/tui/src/tui/engine/tui-alt-screen.ts](packages/tui/src/tui/engine/tui-alt-screen.ts)
- [packages/tui/src/tui/engine/tui-main-screen.ts](packages/tui/src/tui/engine/tui-main-screen.ts)
- [packages/tui/src/tui/engine/tui.ts](packages/tui/src/tui/engine/tui.ts)
- [packages/tui/src/tui/features/transcript/panel.ts](packages/tui/src/tui/features/transcript/panel.ts)
- [packages/tui/src/tui/platform/observed-terminal.ts](packages/tui/src/tui/platform/observed-terminal.ts)
- [packages/tui/src/tui/renderer/interactive-renderer.ts](packages/tui/src/tui/renderer/interactive-renderer.ts)
- [packages/tui/src/tui/shell/chat-layout.ts](packages/tui/src/tui/shell/chat-layout.ts)
- [packages/tui/src/tui/shell/frame.ts](packages/tui/src/tui/shell/frame.ts)
- [packages/tui/src/tui/shell/interaction-surface.ts](packages/tui/src/tui/shell/interaction-surface.ts)
- [packages/tui/src/tui/shell/surface-host.ts](packages/tui/src/tui/shell/surface-host.ts)
- [packages/tui/src/tui/transcript/model.ts](packages/tui/src/tui/transcript/model.ts)
- [packages/tui/src/tui/transcript/presentation/literal-text.ts](packages/tui/src/tui/transcript/presentation/literal-text.ts)
- [packages/tui/src/tui/transcript/view.ts](packages/tui/src/tui/transcript/view.ts)
- [packages/tui/test/unit/tui-background-work-panel.test.ts](packages/tui/test/unit/tui-background-work-panel.test.ts)
- [packages/tui/test/unit/tui-engine-local-deltas.test.ts](packages/tui/test/unit/tui-engine-local-deltas.test.ts)
- [packages/tui/test/unit/tui-feature-viewport-contract.test.ts](packages/tui/test/unit/tui-feature-viewport-contract.test.ts)
- [packages/tui/test/unit/tui-scrollbar-interaction.test.ts](packages/tui/test/unit/tui-scrollbar-interaction.test.ts)
- [packages/tui/test/unit/tui-surface-host.test.ts](packages/tui/test/unit/tui-surface-host.test.ts)
- [packages/tui/test/unit/tui-terminal-output.test.ts](packages/tui/test/unit/tui-terminal-output.test.ts)
- [packages/tui/test/unit/tui-transcript-view.test.ts](packages/tui/test/unit/tui-transcript-view.test.ts)
- [packages/tui/test/unit/tui/transcript/panel-literal-user-text.test.ts](packages/tui/test/unit/tui/transcript/panel-literal-user-text.test.ts)
- [packages/tui/test/unit/tui/transcript/presentation/literal-text.test.ts](packages/tui/test/unit/tui/transcript/presentation/literal-text.test.ts)

</details>



This leaf page documents the architecture and implementation of the text-based user interface (TUI) engine and rendering pipeline in `packages/tui`, covering the terminal abstraction layer, differential rendering (`TuiBase` and `TuiMainScreen`), layout containers (`TuiChatLayout` and `TuiSurfaceHost`), scrolling mechanisms (`ScrollView`), transcript projections (`TranscriptView`), and editor widgets (`Editor`).

---

## 1. Terminal Abstraction and Engine Core

The TUI engine is built on top of a canonical Pi TUI framework fork (recorded in `packages/tui/src/tui/engine/LOCAL_CHANGES.json`) adapted for strict TypeScript (`ES2022`) and NodeNext module semantics. The core terminal abstraction resides in `packages/tui/src/tui/engine/terminal.ts` and `packages/tui/src/tui/engine/tui.ts` [packages/tui/src/tui/engine/tui.ts:1-65]().

The `Terminal` abstraction decouples rendering logic from raw process I/O, managing terminal resizing, alternate and main screen modes, mouse event dispatch (SGR protocol), and color capability detection. The base renderer `TuiBase` coordinates component trees, focus tracking, and input distribution [packages/tui/src/tui/engine/tui.ts:1-65]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    Terminal["Terminal (terminal.ts)"]
    TuiBase["TuiBase (tui.ts)"]
    TuiMainScreen["TuiMainScreen (tui-main-screen.ts)"]
    TuiAltScreen["TuiAltScreen (tui-alt-screen.ts)"]
    Component["Component (tui.ts)"]
  end

  Terminal -->|"drives I/O & resize"| TuiBase
  TuiBase -->|"extends"| TuiMainScreen
  TuiBase -->|"extends"| TuiAltScreen
  TuiBase -->|"manages tree"| Component
  TuiMainScreen -->|"renders to main scrollback"| Terminal
```
*Figure 1: Terminal Abstraction and Engine Core Architecture*

Sources: `packages/tui/src/tui/engine/tui.ts`, `packages/tui/src/tui/engine/terminal.ts`, `packages/tui/src/tui/engine/tui-main-screen.ts`

---

## 2. Differential Rendering Engine (`TuiBase` & `TuiMainScreen`)

`TuiMainScreen` (`packages/tui/src/tui/engine/tui-main-screen.ts`) renders directly into the terminal's main screen and scrollback buffer using differential updates. Unlike alternate-screen UIs that clear the screen on every frame, `TuiMainScreen` compares previous and current line arrays to output minimal ANSI cursor movements and line rewrites.

Key mechanisms in `TuiMainScreen`:
- **BoundedTerminalWriter**: Chunks large render writes up to 1MB (`MAX_RENDER_WRITE_CHARS`) to prevent exceeding V8 maximum string length during massive transcripts [packages/tui/src/tui/engine/tui-main-screen.ts:28-78]().
- **Frame Wrappers**: Emits `BEGIN_RENDER_FRAME` (`\x1b[?2026h\x1b[?7l`) to disable autowrap temporarily during frame painting and prevent soft-wrapping artifact bugs [packages/tui/src/tui/engine/tui-main-screen.ts:21-22]().
- **OSC 133 / Semantic Zone Filtering**: Strips internal navigation marks and zone prefixes to keep raw terminal emulators clean during cursor differential updates [packages/tui/src/tui/engine/tui-main-screen.ts:9-14]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    RenderTrigger["requestRender() / renderNow()"] --> BuildLines["Component.render(width)"]
    BuildLines --> MainScreen["TuiMainScreen.render()"]
    MainScreen --> DiffEngine["Line-by-line diff comparison"]
    DiffEngine --> BoundedWriter["BoundedTerminalWriter"]
    BoundedWriter --> TermWrite["terminal.write(ansiSequence)"]
  end
```
*Figure 2: Differential Rendering Data Flow*

Sources: `packages/tui/src/tui/engine/tui-main-screen.ts`, `packages/tui/src/tui/engine/LOCAL_CHANGES.json`

---

## 3. Scroll View and Viewport Management

`ScrollView` (`packages/tui/src/tui/engine/components/scroll-view.ts`) manages scroll offsets, wheel events, and scrollbar rendering. It supports widened mouse hit spans for scrollbar thumbs, overscroll containment, and following end state (`follow: 'end'`) during streaming agent responses.

```mermaid
graph TD
  subgraph "Code Entity Space"
    ScrollView["ScrollView (scroll-view.ts)"] --> Scrollbar["Scrollbar Rendering & Hit Detection"]
    ScrollView --> Viewport["Virtual Viewport Management"]
    ScrollView --> MouseEvents["handleMouse() SGR dispatch"]
  end
```
*Figure 3: ScrollView Architecture*

Sources: `packages/tui/src/tui/engine/components/scroll-view.ts`, `packages/tui/test/unit/tui-scrollbar-interaction.test.ts`

---

## 4. Chat Layout and Surface Host

Layout management is split between generic layout composition primitives (`ScrollView`, `VStack`) and application-specific chrome like `TuiChatLayout` and `TuiSurfaceHost`.

### Chat Layout
`TuiChatLayout` (`packages/tui/src/tui/shell/chat-layout.ts`) coordinates the main conversational surface. It arranges welcome banners, notice notifications, the scrolling transcript, interaction panels, activity indicators, goals, follow-ups, background tasks, the composer widget, and status bars into a unified flexible layout structure [packages/tui/src/tui/shell/chat-layout.ts:85-168]().

### Surface Host
`TuiSurfaceHost` (`packages/tui/src/tui/shell/surface-host.ts`) manages switching between the chat view and full-screen feature screens (such as settings, model pickers, theme selectors, or plan reviews). It maintains a feature stack (`pushFeature`, `popFeature`, `clearFeatures`) and layered chat overlays (`pushChatLayer`), managing focus restoration and mode transitions [packages/tui/src/tui/shell/surface-host.ts:57-136]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    SurfaceHost["TuiSurfaceHost (surface-host.ts)"]
    ChatLayout["TuiChatLayout (chat-layout.ts)"]
    ScrollView["ScrollView (scroll-view.ts)"]
    FeatureStack["featureStack / pushFeature()"]
  end

  SurfaceHost -->|"hosts chat root"| ChatLayout
  ChatLayout -->|"wraps body in"| ScrollView
  SurfaceHost -->|"manages overlays/screens"| FeatureStack
```
*Figure 4: Surface and Layout Hierarchy*

Sources: `packages/tui/src/tui/shell/chat-layout.ts`, `packages/tui/src/tui/shell/surface-host.ts`, `packages/tui/src/tui/engine/components/scroll-view.ts`

---

## 5. Transcript View and Rendering

`TranscriptView` (`packages/tui/src/tui/transcript/view.ts`) is responsible for rendering conversation turns, assistant messages, tool invocations, and execution blocks. 

### Projection and Caching
- **TranscriptProjectionWindow**: Limits the active rendering scope to prevent unbounded memory growth over long sessions (`maxInitialTurns`, `maxProjectedCells`) [packages/tui/src/tui/transcript/view.ts:134-142]().
- **Unit Cache**: Caches rendered lines per cell unit, indexed by content signatures and terminal widths to optimize frame generation times [packages/tui/src/tui/transcript/view.ts:68-75]().
- **Streaming Presentation Pacer**: Paces re-presentation of streaming assistant text to maintain smooth frame delivery rates [packages/tui/src/tui/transcript/view.ts:124-127]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    TranscriptStore["TranscriptStore"] --> TranscriptView["TranscriptView (view.ts)"]
    TranscriptView --> ProjectionWindow["TranscriptProjectionWindow"]
    ProjectionWindow --> UnitCache["unitCache (Map<string, lines>)"]
    UnitCache --> MarkdownComp["Markdown / Text Components"]
    MarkdownComp --> TerminalOutput["Terminal Frame Output"]
  end
```
*Figure 5: Transcript View Projection and Caching Pipeline*

Sources: `packages/tui/src/tui/transcript/view.ts`

---

## 6. Editor Widgets and Input Handling

The `Editor` class (`packages/tui/src/tui/widgets/editor/editor.ts`) wraps Pi's underlying editor engine (`packages/tui/src/tui/engine/components/editor.ts`) to provide feature-rich prompt composer capabilities.

### Key Enhancements over Base Pi Editor
- **Plugin Mentions**: Encodes and decodes `@plugin` mentions (`packages/tui/src/tui/widgets/editor/plugin-mentions.ts`), tracking inline mention ranges and autocomplete triggers.
- **Attachment Placeholders**: Manages serializable attachment elements and placeholder markup within draft snapshots.
- **Undo Extension State**: Captures and restores custom attachment and plugin collections across undo/redo history trees.
- **Paste Normalization**: Intercepts clipboard pastes through `normalizeComposerPasteText` to clean carriage returns and control characters.

```mermaid
graph TD
  subgraph "Code Entity Space"
    EditorWidget["Editor (editor.ts)"] --> PiEditor["PiEditor (components/editor.ts)"]
    EditorWidget --> PluginMentions["plugin-mentions.ts"]
    EditorWidget --> PasteNorm["normalizeComposerPasteText()"]
    EditorWidget --> UndoExt["captureUndoExtensionState()"]
  end
```
*Figure 6: Editor Widget Architecture*

Sources: `packages/tui/src/tui/widgets/editor/editor.ts`, `packages/tui/src/tui/engine/components/editor.ts`

---

# Page: Chat Controller and Transcript Projection

# Chat Controller and Transcript Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [packages/tui/src/application/assistant-content.ts](packages/tui/src/application/assistant-content.ts)
- [packages/tui/src/observability/incident-reporter.ts](packages/tui/src/observability/incident-reporter.ts)
- [packages/tui/src/tui/commands/plugin-autocomplete.ts](packages/tui/src/tui/commands/plugin-autocomplete.ts)
- [packages/tui/src/tui/controller/chat-controller-types.ts](packages/tui/src/tui/controller/chat-controller-types.ts)
- [packages/tui/src/tui/controller/chat-controller.ts](packages/tui/src/tui/controller/chat-controller.ts)
- [packages/tui/src/tui/controller/interaction/input-flow.ts](packages/tui/src/tui/controller/interaction/input-flow.ts)
- [packages/tui/src/tui/controller/projection/turn-projection.ts](packages/tui/src/tui/controller/projection/turn-projection.ts)
- [packages/tui/src/tui/controller/projection/visible-presentation.ts](packages/tui/src/tui/controller/projection/visible-presentation.ts)
- [packages/tui/src/tui/controller/run/abort-live-turn.ts](packages/tui/src/tui/controller/run/abort-live-turn.ts)
- [packages/tui/src/tui/controller/run/turn-start-ledger.ts](packages/tui/src/tui/controller/run/turn-start-ledger.ts)
- [packages/tui/src/tui/controller/run/turn-submission-retainer.ts](packages/tui/src/tui/controller/run/turn-submission-retainer.ts)
- [packages/tui/src/tui/controller/runtime/runtime-event-flow.ts](packages/tui/src/tui/controller/runtime/runtime-event-flow.ts)
- [packages/tui/src/tui/features/composer/draft-lifecycle.ts](packages/tui/src/tui/features/composer/draft-lifecycle.ts)
- [packages/tui/src/tui/transcript/store.ts](packages/tui/src/tui/transcript/store.ts)
- [packages/tui/test/unit/incident-reporter-privacy.test.ts](packages/tui/test/unit/incident-reporter-privacy.test.ts)
- [packages/tui/test/unit/tui-chat-controller.test.ts](packages/tui/test/unit/tui-chat-controller.test.ts)
- [packages/tui/test/unit/tui-image-preview.test.ts](packages/tui/test/unit/tui-image-preview.test.ts)
- [packages/tui/test/unit/tui-plugin-mentions.test.ts](packages/tui/test/unit/tui-plugin-mentions.test.ts)
- [packages/tui/test/unit/tui-shell-block.test.ts](packages/tui/test/unit/tui-shell-block.test.ts)
- [packages/tui/test/unit/tui/controller/interaction/input-flow.test.ts](packages/tui/test/unit/tui/controller/interaction/input-flow.test.ts)
- [packages/tui/test/unit/tui/controller/projection/visible-presentation.test.ts](packages/tui/test/unit/tui/controller/projection/visible-presentation.test.ts)
- [packages/tui/test/unit/tui/controller/runtime/runtime-event-flow-stale-run.test.ts](packages/tui/test/unit/tui/controller/runtime/runtime-event-flow-stale-run.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture of the TUI chat controller (`TuiChatController`), the transcript store (`TranscriptStore`), stream projection mechanics (`TuiTurnProjection`), draft recovery flows, and the visible presentation layer (`resolveTuiVisiblePresentation`) within the `@mavis/tui` package (`packages/tui`). These components coordinate user interactions, drive the application state machine, project raw LLM stream events into structured UI transcript cells, measure output token throughput, and maintain visual consistency across session switches and reconnections.

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-136`]()

---

## 1. TuiChatController State Machine and Lifecycle

The `TuiChatController` class acts as the central state machine and coordinator for the interactive TUI chat session. It maintains the authoritative chat snapshot (`TuiChatSnapshot`), tracking session catalog metadata, active turn states, error conditions, account statuses, and session token usage metrics.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub5 -->| "User Submits Prompt" | sub6
    sub6 -->|"TuiChatController.submit()"| A["TuiChatController"]
    A -->|"Coordinates Run"| B["TuiRunCoordinator"]
    B -->|"Executes Turn"| C["executeTuiInteractiveTurn"]
    C -->|"Streams Events"| D["TuiTurnProjection"]
    D -->|"Updates Cells"| E["TranscriptStore"]
```
*Figure 1: High-level mapping of chat submission to code execution entities.*

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-147`]()

The controller's lifecycle phases transition from initialization (`starting`), through active idle or running states, to error states or cancellation. Key operations include:
- **Initialization**: `initialize()` loads session catalogs from the runtime and sets up metrics collection [packages/tui/src/tui/controller/chat-controller.ts:148-158]().
- **Turn Submission**: `submit()` validates input, handles optimistic user message commits, and initiates streaming execution via `executeTuiInteractiveTurn` [packages/tui/src/tui/controller/chat-controller.ts:4-5]().
- **Turn Aborting**: `abortChatTurn` or `abortTuiChatTurn` handles cancellation requests and cleans up active execution context [packages/tui/src/tui/controller/chat-controller.ts:46-46]().

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-136`]()

---

## 2. Transcript Store and Turn Projection

Raw event streams from the runtime are ingested by `TuiTurnProjection` and rendered into individual cells stored within `TranscriptStore`.

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    sub1 -->| "Raw LLM Stream Event" | sub2
    sub2 -->|"Event Ingestion"| TP["TuiTurnProjection.applyStreamEvent()"]
    TP -->|"Upserts / Merges"| TS["TranscriptStore"]
    TP -->|"Extracts Output Speed"| OR["TuiTurnOutputRate"]
    TP -->|"Notifies UI Changes"| UI["onChange()"]
```
*Figure 2: Data flow from raw stream events to transcript storage and projection.*

Sources: [`packages/tui/src/tui/controller/projection/turn-projection.ts:150-186`]() [`packages/tui/src/tui/controller/chat-controller.ts:74-76`]()

### TranscriptStore Implementation

`TranscriptStore` manages an ordered collection of `TranscriptCell` objects (`orderedIds`, `cells`, `indexById`). It supports O(1) lookups by ID, efficient appending, cell reordering (`moveBefore`, `moveToEnd`), and text delta queueing/flushing (`queueTextDelta`, `flushTextDeltas`) to optimize high-frequency streaming updates without excessive re-renders [packages/tui/src/tui/transcript/store.ts:18-192]().

Sources: [`packages/tui/src/tui/transcript/store.ts:18-192`]()

### Turn Projection Mechanics

`TuiTurnProjection` handles the semantic mapping of runtime events into transcript updates:
- **History Hydration**: `hydrateHistory()` rebuilds the transcript state from persistent message logs [packages/tui/src/tui/controller/projection/turn-projection.ts:52-61]().
- **Optimistic User Commits**: `projectOptimisticUserMessage()` immediately displays user input before runtime confirmation [packages/tui/src/tui/controller/projection/turn-projection.ts:104-122]().
- **Stream Event Dispatch**: `applyStreamEvent()` routes incoming deltas, messages, tool executions, and system notices to specialized sub-projectors (`TuiToolProjection`, `TuiTodoProjection`, `TuiUserProjection`, `TuiLiveTurnProjection`) [packages/tui/src/tui/controller/projection/turn-projection.ts:150-186]().

Sources: [`packages/tui/src/tui/controller/projection/turn-projection.ts:28-61`]() [`packages/tui/src/tui/transcript/store.ts:18-192`]()

---

## 3. Draft Recovery and Lifecycle

Draft recovery ensures that user input entered into the composer is preserved across component unmounts, terminal resizes, or unexpected process interruptions. The draft lifecycle manager hooks into editor state changes, persisting intermediate content buffers and attachments to local storage or session state, allowing seamless restoration when the user returns to a conversation or restarts the CLI interface.

Sources: [`packages/tui/src/tui/features/composer/draft-lifecycle.ts`]()

---

## 4. Visible Presentation and UI Mapping

The visible presentation layer aggregates chat controller state, connection phases, transcript activity, and user configurations into a unified render model via `resolveTuiVisiblePresentation`.

```mermaid
graph TD
    A["TuiChatSnapshot"] --> B["resolveTuiVisiblePresentation"]
    C["TranscriptActivitySource"] --> B
    D["TuiKeybindingRegistry"] --> B
    B --> E["TuiVisiblePresentation"]
    E --> F["activity: TuiActivityLineState"]
    E --> G["composer: TuiComposerState"]
    E --> H["shell: TuiShellState"]
```
*Figure 3: Derivation of UI presentation state from controller snapshots and runtime environment.*

Sources: [`packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104`]()

### Key Presentation Rules
- **Activity Line Resolution**: Determines whether the UI is idle, running a turn, reconnecting, compacting, or displaying an error state [packages/tui/src/tui/controller/projection/visible-presentation.ts:116-149]().
- **Composer Mode Coordination**: Adjusts composer states based on active background tasks, permission prompts, questionnaires, or draft attachments [packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104]().
- **Shell Status**: Aggregates workspace paths, version strings, context window token limits, and session cache metrics into the bottom shell bar [packages/tui/src/tui/controller/projection/visible-presentation.ts:96-103]().

Sources: [`packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104`]()

---

## 5. Turn Output Rate Calculation

`TuiTurnOutputRate` measures generation throughput in tokens per second during assistant turns, adhering to DeepSeek/MiniMax runtime metrics conventions.

```mermaid
graph TD
    A["TuiStreamEvent"] --> B["TuiTurnOutputRate.apply()"]
    B -->| "Check Assistant Role & Usage" | C{"Valid Token & Decode Metrics?"}
    C -->| "Yes" | D{"Buffered Burst Detected?"}
    C -->| "No" | E["Retain Previous Rate"]
    D -->| "Yes" | E
    D -->| "No" | F["Aggregate Samples & Compute Tokens/Sec"]
    F --> G["Return Current Output Rate"]
```
*Figure 4: Algorithmic flow for token generation throughput calculation.*

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:76-76`]()

### Throughput Safeguards
- **Decode Duration Filtering**: Excludes wall-clock tool execution time by dividing authoritative output token counts strictly by model decode duration (`decodeDurationMs`).
- **Buffered Burst Rejection**: Detects and drops anomalous upstream batched chunks (`bufferedBurst`) where token arrival rates exceed realistic decoding thresholds within micro-windows, preventing inflated metric spikes.

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:76-76`]()

---

# Page: Commands, Flows and Feature Screens

# Commands, Flows and Feature Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/pi-turn-runner/defaults.ts](packages/agent-core/src/pi-turn-runner/defaults.ts)
- [packages/agent-core/src/pi-turn-runner/index.ts](packages/agent-core/src/pi-turn-runner/index.ts)
- [packages/agent-core/src/pi-turn-runner/llm-stream-timeout.ts](packages/agent-core/src/pi-turn-runner/llm-stream-timeout.ts)
- [packages/agent-core/src/pi-turn-runner/types.ts](packages/agent-core/src/pi-turn-runner/types.ts)
- [packages/agent-core/test/unit/pi-turn-runner/llm-stream-timeout.test.ts](packages/agent-core/test/unit/pi-turn-runner/llm-stream-timeout.test.ts)
- [packages/tui/docs/status-line-config.md](packages/tui/docs/status-line-config.md)
- [packages/tui/docs/theme-config.md](packages/tui/docs/theme-config.md)
- [packages/tui/src/application/run-coordinator.ts](packages/tui/src/application/run-coordinator.ts)
- [packages/tui/src/host/tui-settings.ts](packages/tui/src/host/tui-settings.ts)
- [packages/tui/src/tui/automation/status-store.ts](packages/tui/src/tui/automation/status-store.ts)
- [packages/tui/src/tui/commands/catalog.ts](packages/tui/src/tui/commands/catalog.ts)
- [packages/tui/src/tui/controller/interaction/interaction-flow.ts](packages/tui/src/tui/controller/interaction/interaction-flow.ts)
- [packages/tui/src/tui/controller/product/chrome-flow.ts](packages/tui/src/tui/controller/product/chrome-flow.ts)
- [packages/tui/src/tui/controller/product/command-flow.ts](packages/tui/src/tui/controller/product/command-flow.ts)
- [packages/tui/src/tui/controller/product/goal-flow.ts](packages/tui/src/tui/controller/product/goal-flow.ts)
- [packages/tui/src/tui/controller/product/session-mutation-flow.ts](packages/tui/src/tui/controller/product/session-mutation-flow.ts)
- [packages/tui/src/tui/controller/product/theme-setup.ts](packages/tui/src/tui/controller/product/theme-setup.ts)
- [packages/tui/src/tui/engine/components/editor.ts](packages/tui/src/tui/engine/components/editor.ts)
- [packages/tui/src/tui/features/composer/draft-recovery.ts](packages/tui/src/tui/features/composer/draft-recovery.ts)
- [packages/tui/src/tui/features/model/picker.ts](packages/tui/src/tui/features/model/picker.ts)
- [packages/tui/src/tui/features/session-mutation/copy.en.ts](packages/tui/src/tui/features/session-mutation/copy.en.ts)
- [packages/tui/src/tui/features/session-mutation/copy.zh-Hans.ts](packages/tui/src/tui/features/session-mutation/copy.zh-Hans.ts)
- [packages/tui/src/tui/features/settings/status-line-copy.ts](packages/tui/src/tui/features/settings/status-line-copy.ts)
- [packages/tui/src/tui/features/settings/theme-picker.ts](packages/tui/src/tui/features/settings/theme-picker.ts)
- [packages/tui/src/tui/goal-composition.ts](packages/tui/src/tui/goal-composition.ts)
- [packages/tui/src/tui/platform/terminal-program-status.ts](packages/tui/src/tui/platform/terminal-program-status.ts)
- [packages/tui/src/tui/shell/chrome.ts](packages/tui/src/tui/shell/chrome.ts)
- [packages/tui/src/tui/shell/contracts.ts](packages/tui/src/tui/shell/contracts.ts)
- [packages/tui/src/tui/shell/regular-feature-presenter.ts](packages/tui/src/tui/shell/regular-feature-presenter.ts)
- [packages/tui/src/tui/shell/status-line-items.ts](packages/tui/src/tui/shell/status-line-items.ts)
- [packages/tui/src/tui/theme/contracts.ts](packages/tui/src/tui/theme/contracts.ts)
- [packages/tui/src/tui/theme/controller.ts](packages/tui/src/tui/theme/controller.ts)
- [packages/tui/src/tui/transcript/presentation/visibility.ts](packages/tui/src/tui/transcript/presentation/visibility.ts)
- [packages/tui/src/tui/widgets/editor/editor.ts](packages/tui/src/tui/widgets/editor/editor.ts)
- [packages/tui/src/types/runtime-models.ts](packages/tui/src/types/runtime-models.ts)
- [packages/tui/test/unit/headless-invocation.test.ts](packages/tui/test/unit/headless-invocation.test.ts)
- [packages/tui/test/unit/run-coordinator.test.ts](packages/tui/test/unit/run-coordinator.test.ts)
- [packages/tui/test/unit/tui-model-picker.test.ts](packages/tui/test/unit/tui-model-picker.test.ts)
- [packages/tui/test/unit/tui-runtime-adapter.test.ts](packages/tui/test/unit/tui-runtime-adapter.test.ts)
- [packages/tui/test/unit/tui-status-line-items.test.ts](packages/tui/test/unit/tui-status-line-items.test.ts)
- [packages/tui/test/unit/tui-workspace-status-line.test.ts](packages/tui/test/unit/tui-workspace-status-line.test.ts)
- [packages/tui/test/unit/tui/controller/product/chrome-flow.test.ts](packages/tui/test/unit/tui/controller/product/chrome-flow.test.ts)
- [packages/tui/test/unit/tui/controller/product/command-flow.test.ts](packages/tui/test/unit/tui/controller/product/command-flow.test.ts)
- [packages/tui/test/unit/tui/features/settings/status-line-picker.test.ts](packages/tui/test/unit/tui/features/settings/status-line-picker.test.ts)
- [packages/tui/test/unit/tui/features/settings/theme-picker.test.ts](packages/tui/test/unit/tui/features/settings/theme-picker.test.ts)

</details>



This page documents the user-facing command infrastructure, UI chrome state management, feature screen coordinators, session mutation flows (fork, rewind, edit), interactive pickers (model and theme), plugin mentions, and status line projection systems found in `packages/tui`.

---

## 1. Slash Command Catalog and Input Routing

The interactive TUI command system centers on `TuiCommand` definitions declared in the command catalog (`[packages/tui/src/tui/commands/catalog.ts:65-100]()`). Commands are grouped by category (`Session`, `Runtime`, `Capability`, `Input`, `Transcript`, `Decision`, `Application`) and filtered by discovery levels (`primary`, `contextual`, `search-only`) (`[packages/tui/src/tui/commands/catalog.ts:7-17]`).

When a user interacts with side sessions or temporary "by-the-way" (BTW) projections, the command surface restricts mutations using `SIDE_MODE_COMMANDS`, permitting read-only diagnosis, help, export, and navigation commands while blocking structural mutations (`[packages/tui/src/tui/commands/catalog.ts:50-63]()`).

### Diagram: Natural Language Space to Code Entity Space (Command Execution Flow)

```mermaid
graph TD
  UserCommand["User Slash Token / Input"] --> TuiInputIntent["resolveTuiComposerInputIntent()\npackages/tui/src/tui/commands/input-intent.ts"]
  TuiInputIntent --> CatalogLookup["TuiCommandCatalog\npackages/tui/src/tui/commands/catalog.ts"]
  CatalogLookup --> CheckSideMode{"Side Mode Active?"}
  CheckSideMode -- Yes --> ValidateSide["SIDE_MODE_COMMANDS Check\npackages/tui/src/tui/commands/catalog.ts"]
  CheckSideMode -- No --> ExecuteHandler["TuiCommandHandler\npackages/tui/src/tui/commands/catalog.ts"]
  ValidateSide --> ExecuteHandler
  ExecuteHandler --> FeatureFlow["TuiFeatureFlow\npackages/tui/src/tui/controller/product/feature-flow.ts"]
  ExecuteHandler --> SessionMutation["TuiSessionMutationFlow\npackages/tui/src/tui/controller/product/session-mutation-flow.ts"]
```
Sources: `packages/tui/src/tui/commands/catalog.ts:1-63`, `packages/tui/src/tui/controller/product/feature-flow.ts:1-165`, `packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172`

---

## 2. Chrome, Feature, and Session Mutation Flows

The application shell coordinates user intent across several persistent controllers:
- **`TuiChromeFlow`**: Synchronizes transient hints, server startup states, connection phases, LLM retries, and active prompt/skill draft intents (`[packages/tui/src/tui/controller/product/chrome-flow.ts:38-96]()`).
- **`TuiFeatureFlow`**: Manages modal feature screens including the model picker, provider manager, changelogs, inspection panels for MCP tools and runtime diagnostics, and plugin configuration (`[packages/tui/src/tui/controller/product/feature-flow.ts:1-165]()`).
- **`TuiSessionMutationFlow`**: Orchestrates state-mutating actions on history such as `/fork`, `/rewind`, and `/edit` with confirmation panels and safety checks (`[packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172]()`).

### Diagram: Natural Language Space to Code Entity Space (Mutation & Feature Architecture)

```mermaid
graph TD
  FeatureInvocation["User Screen Request (/model, /fork, /changelog)"] --> FeatureFlow["TuiFeatureFlow Dispatch\npackages/tui/src/tui/controller/product/feature-flow.ts"]
  FeatureFlow --> ModelPickerComp["TuiModelPicker\npackages/tui/src/tui/features/model/picker.ts"]
  FeatureFlow --> PluginManagerComp["TuiPluginManager\npackages/tui/src/tui/features/plugin/manager.ts"]
  FeatureFlow --> ChangelogComp["TuiChangelogPanel\npackages/tui/src/tui/features/changelog/panel.ts"]
  
  MutationInvocation["User Mutation Request (/fork, /rewind)"] --> MutationFlow["TuiSessionMutationFlow\npackages/tui/src/tui/controller/product/session-mutation-flow.ts"]
  MutationFlow --> HistoryPicker["TuiSessionMutationHistoryPicker\npackages/tui/src/tui/features/session-mutation/history-picker.ts"]
  MutationFlow --> RewindPreview["TuiSessionMutationRewindPreviewPanel\npackages/tui/src/tui/features/session-mutation/rewind-preview-panel.ts"]
  MutationFlow --> ScopePicker["TuiSessionMutationScopePicker\npackages/tui/src/tui/features/session-mutation/scope-picker.ts"]
```
Sources: `packages/tui/src/tui/controller/product/feature-flow.ts:1-165`, `packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172`, `packages/tui/src/tui/features/model/picker.ts:48-116`, `packages/tui/src/tui/features/plugin/manager.ts:1-50`

---

## 3. Model Picker, Theme Picker, and Plugin Mentions

Interactive features provide UI pickers and autocomplete extensions:
- **Model Picker**: Implemented in `TuiModelPicker`, allowing users to select official models, configure thinking/reasoning parameters (`[packages/tui/src/tui/features/model/picker.ts:15-25]()`), context window limits (`[packages/tui/src/tui/features/model/picker.ts:26-27]()`), and handle BYOK credentials (`[packages/tui/src/tui/features/model/picker.ts:48-116]()`).
- **Theme Picker**: Managed via `theme-picker.ts`, supporting visual theme customization and rendering state adjustments (`[packages/tui/src/tui/features/settings/theme-picker.ts:1-50]()`).
- **Plugin Mentions**: Plugin autocomplete helpers (`[packages/tui/src/tui/commands/plugin-autocomplete.ts:1-30]()`) and editor bindings (`[packages/tui/src/tui/widgets/editor/editor.ts:1-120]()`) parse installed plugins and expose them as contextual tokens in the composer.

Sources: `packages/tui/src/tui/features/model/picker.ts:1-116`, `packages/tui/src/tui/features/settings/theme-picker.ts:1-50`, `packages/tui/src/tui/widgets/editor/editor.ts:1-120`

---

## 4. Status Line Configuration and Machine Program Status

The bottom status line supports customized item orders, conditional widget rendering, and a dedicated machine-readable automation protocol (`[packages/tui/docs/status-line-config.md:1-31]()`).

- **`TuiAutomationStatusStore`**: Projects canonical runtime/controller facts into stable status snapshots for the `[V]` machine-readable protocol (`[packages/tui/src/tui/automation/status-store.ts:1-60]()`).
- **`TuiTerminalProgramStatus`**: Transmits OSC 7501 control sequences to update terminal titles and application state flags (`[packages/tui/src/tui/platform/terminal-program-status.ts:1-40]()`).

Sources: `packages/tui/docs/status-line-config.md:1-50`, `packages/tui/src/tui/automation/status-store.ts:1-60`, `packages/tui/src/tui/platform/terminal-program-status.ts:1-40`

---

# Page: Headless and ACP Modes

# Headless and ACP Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/local-runtime-v2/src/service/model-system/catalog/list-models.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/list-models.test.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service-input.test.ts](packages/local-runtime-v2/src/service/model-system/management/service-input.test.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service-input.ts](packages/local-runtime-v2/src/service/model-system/management/service-input.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.test.ts](packages/local-runtime-v2/src/service/model-system/resolution/model-ref.test.ts)
- [packages/tui/src/acp/agent.ts](packages/tui/src/acp/agent.ts)
- [packages/tui/src/acp/commands.ts](packages/tui/src/acp/commands.ts)
- [packages/tui/src/cli/contract.ts](packages/tui/src/cli/contract.ts)
- [packages/tui/src/cli/environment.ts](packages/tui/src/cli/environment.ts)
- [packages/tui/src/cli/main.ts](packages/tui/src/cli/main.ts)
- [packages/tui/src/cli/network-proxy.ts](packages/tui/src/cli/network-proxy.ts)
- [packages/tui/src/cli/program.ts](packages/tui/src/cli/program.ts)
- [packages/tui/src/cli/provider-command.ts](packages/tui/src/cli/provider-command.ts)
- [packages/tui/src/cli/run-exec-command.ts](packages/tui/src/cli/run-exec-command.ts)
- [packages/tui/src/headless/error-presentation.ts](packages/tui/src/headless/error-presentation.ts)
- [packages/tui/src/headless/exit-policy.ts](packages/tui/src/headless/exit-policy.ts)
- [packages/tui/src/headless/invocation.ts](packages/tui/src/headless/invocation.ts)
- [packages/tui/src/headless/runner.ts](packages/tui/src/headless/runner.ts)
- [packages/tui/src/host/wsl-path.ts](packages/tui/src/host/wsl-path.ts)
- [packages/tui/src/tui/features/composer/attachments.ts](packages/tui/src/tui/features/composer/attachments.ts)
- [packages/tui/test/unit/acp-agent.test.ts](packages/tui/test/unit/acp-agent.test.ts)
- [packages/tui/test/unit/headless-model-selection.test.ts](packages/tui/test/unit/headless-model-selection.test.ts)
- [packages/tui/test/unit/headless-runner.test.ts](packages/tui/test/unit/headless-runner.test.ts)
- [packages/tui/test/unit/network-proxy-socks5.test.ts](packages/tui/test/unit/network-proxy-socks5.test.ts)
- [packages/tui/test/unit/network-proxy.test.ts](packages/tui/test/unit/network-proxy.test.ts)

</details>



This section details the non-interactive execution modes of the MiniMax coding agent (`mcode`) CLI, specifically **Headless Mode** (`runTuiExec`) [packages/tui/src/headless/runner.ts:118-121](), network proxy configuration [packages/tui/src/cli/network-proxy.ts:101-120](), the **Agent Client Protocol (ACP) adapter** (`packages/code-acp`) [packages/code-acp/acp.js:1-47](), runner architecture, exit policies, and error presentation.

---

## Purpose and Scope

While the primary user experience of `mcode` relies on the interactive Terminal UI (TUI), programmatic environments, network proxies, pipelines, IDE integrations, and automated workflows require reliable non-interactive interfaces. 

This page explains:
- The implementation of headless execution via `runTuiExec` [packages/tui/src/headless/runner.ts:118-190]() and CLI program command binding [packages/tui/src/cli/program.ts:80-152]().
- Network proxy setup, scheme validation (HTTP/HTTPS/SOCKS5), and Undici global dispatcher configuration [packages/tui/src/cli/network-proxy.ts:69-120]().
- Exit policies and standard exit code mappings [packages/tui/src/headless/exit-policy.ts:4-14]().
- Error presentation and diagnostic rendering [packages/tui/src/headless/error-presentation.ts:39-84]().
- Turn orchestration and queue recovery managed by `TuiRunCoordinator` [packages/tui/src/application/run-coordinator.ts:115-186]().
- The `@minimax-ai/code-acp` adapter package layout and child-process spawning contract [packages/code-acp/acp.js:1-47]().

Sources: `packages/tui/src/headless/runner.ts:118-190`, `packages/tui/src/cli/program.ts:80-152`, `packages/tui/src/cli/network-proxy.ts:69-120`, `packages/tui/src/headless/exit-policy.ts:4-14`, `packages/tui/src/headless/error-presentation.ts:39-84`, `packages/code-acp/acp.js:1-47`

---

## Headless Runner (`runTuiExec`) and Exec Command

Headless mode executes agent runs without UI widgets or interactive terminal rendering. The entry point for headless execution is `runTuiExec`, which coordinates session setup, supervisors, and differential output encoding [packages/tui/src/headless/runner.ts:118-152]().

### Core Implementation and Plubming
- The CLI command contract for `exec` is parsed via Commander in `createTuiProgram` [packages/tui/src/cli/program.ts:144-152]() and invoked through `runTuiCli` [packages/tui/src/cli/main.ts:159-167]().
- `runTuiExec` establishes signal handlers (`SIGINT`, `SIGTERM`, `SIGHUP`) to manage clean cancellation and output draining [packages/tui/src/headless/runner.ts:165-178]().
- It relies on `ExecRunSupervisor` to load turn history and manage the active session context [packages/tui/src/headless/runner.ts:151]().

```mermaid
title "Headless Runner Execution Flow"
flowchart TD
  A["runTuiCli\n(packages/tui/src/cli/main.ts)"] -->|exec command| B["createTuiProgram\n(packages/tui/src/cli/program.ts)"]
  B --> C["runTuiExec\n(packages/tui/src/headless/runner.ts)"]
  C --> D["ExecRunSupervisor"]
  D --> E["TuiRunCoordinator"]
  E --> F["Runtime sendMessage stream"]
  F --> G["ExecEventProjector"]
  G --> H["JSON or Stream-JSON stdout"]
```
Sources: `packages/tui/src/cli/main.ts:159-167`, `packages/tui/src/cli/program.ts:144-152`, `packages/tui/src/headless/runner.ts:118-190`

---

## Network Proxy Configuration

Before executing any network-bound runner or CLI command, `configureTuiNetworkProxy` inspects process environment variables to establish the global Undici dispatcher [packages/tui/src/cli/network-proxy.ts:101-120]().

### Key Mechanisms
- **Proxy Resolution**: `resolveTuiProxyConfiguration` parses `ALL_PROXY`, `HTTP_PROXY`, `HTTPS_PROXY`, and `NO_PROXY` (with case-insensitive fallbacks) [packages/tui/src/cli/network-proxy.ts:69-91]().
- **Scheme Support**: Validates and supports `http://`, `https://`, `socks5://`, `socks5h://`, and `socks://` protocols, providing structured warnings for unsupported schemes like `socks4://` [packages/tui/src/cli/network-proxy.ts:5-10]().
- **Dispatcher Assignment**: Constructs either a direct Undici `Agent` (with HTTP/2 disabled to prevent event loop stalls) or a `TuiProxyDispatcher`, assigning it globally via `undici.setGlobalDispatcher` [packages/tui/src/cli/network-proxy.ts:107-117]().

```mermaid
title "Network Proxy Configuration Flow"
flowchart TD
  A["configureTuiNetworkProxy\n(packages/tui/src/cli/network-proxy.ts)"] --> B["resolveTuiProxyConfiguration\n(packages/tui/src/cli/network-proxy.ts)"]
  B -->|Direct Mode| C["Agent allowH2: false\n(undici)"]
  B -->|Proxy Mode| D["TuiProxyDispatcher\n(packages/tui/src/cli/network-proxy.ts)"]
  C --> E["undici.setGlobalDispatcher()"]
  D --> E
```
Sources: `packages/tui/src/cli/network-proxy.ts:69-120`

---

## Exit Policy and Error Presentation

The headless CLI maps internal failures, timeouts, configuration problems, and interruptions to predictable numeric exit codes.

### Exit Codes
Defined in `MINIMAX_CODE_EXEC_EXIT_CODES` [packages/tui/src/headless/exit-policy.ts:4-14]():
- `success` (`0`): Successful execution.
- `invocation` (`2`): CLI usage or parameter errors.
- `config` (`3`): Configuration and doctor/account readiness errors.
- `runtime` (`4`): Runtime communication or model errors.
- `timeout` (`6`): Execution exceeded `--timeout`.
- `limit` (`7`): Step limit reached.
- `internal` (`70`): Uncaught internal errors.
- `cancelled` (`130`): Execution aborted by signal or user interrupt.
- `brokenPipe` (`141`): Standard output stream closure.

### Error Presentation
`formatTuiExecFailure` and `formatTuiExecResultFailure` map low-level exceptions and execution results into user-facing diagnostic text [packages/tui/src/headless/error-presentation.ts:39-84](). Output limit errors trigger specific token budget reduction guidance [packages/tui/src/headless/error-presentation.ts:12]().

Sources: `packages/tui/src/headless/exit-policy.ts:4-14`, `packages/tui/src/headless/error-presentation.ts:39-84`

---

## Run Coordinator (`TuiRunCoordinator`)

`TuiRunCoordinator` manages turn submission, output observation, cancellation lifecycles, and queue recovery.

### Key Mechanisms
- **Active and Retiring Runs**: Tracks the current `ActiveRun` and handles cleanup through `RetiringRun` states to prevent overlapping executions [packages/tui/src/application/run-coordinator.ts:85-98]().
- **Queue Recovery**: If a session queue is paused (`local_session_queue_paused`), `sendWithQueueRecovery` invokes `onQueuePaused` callbacks to determine whether to clear or keep the queued state before retrying or cancelling [packages/tui/src/application/run-coordinator.ts:151-186]().

```mermaid
title "Run Coordinator Queue Recovery Flow"
flowchart TD
  A["TuiRunCoordinator\n(packages/tui/src/application/run-coordinator.ts)"] --> B["sendWithQueueRecovery()"]
  B --> C["runtime.sendMessage()"]
  C -->|Throws local_session_queue_paused| D{onQueuePaused handler}
  D -->|cancel| E["Throw PAUSED_QUEUE_SEND_CANCELLED"]
  D -->|clear/keep| F["Resend with pausedQueueAction"]
  C -->|Accepted| G["Stream Events"]
```
Sources: `packages/tui/src/application/run-coordinator.ts:115-186`

---

## ACP Adapter (`packages/code-acp`)

The Agent Client Protocol (ACP) adapter (`@minimax-ai/code-acp`) acts as a single-binary standalone launcher [packages/code-acp/package.json:1-27](). Because `@minimax-ai/code` exposes multiple binaries, `npx @minimax-ai/code acp` cannot reliably pick the correct entry point. `@minimax-ai/code-acp` solves this by providing a dedicated `code-acp` bin that resolves `@minimax-ai/code` and spawns its `mcode` binary [packages/code-acp/acp.js:1-47]().

### Implementation Details
- Locates `@minimax-ai/code/package.json` using Node module resolution [packages/code-acp/acp.js:11-13]().
- Extracts the `mcode` binary path and spawns it using `child_process.spawn` with `stdio: 'inherit'` [packages/code-acp/acp.js:14-24]().
- Forwards signals (`SIGINT`, `SIGTERM`, `SIGHUP`) to the child process and handles exit status propagation [packages/code-acp/acp.js:26-47]().

Sources: `packages/code-acp/acp.js:1-47`, `packages/code-acp/package.json:1-30`

---

## Natural Language to Code Entity Mapping

```mermaid
title "Execution Path from CLI and ACP to Code Entities"
flowchart LR
  NL["User Command / ACP Request"] -->|cli invocation| CLI["runTuiCli\n(packages/tui/src/cli/main.ts)"]
  NL -->|acp invocation| ACP["code-acp bin\n(packages/code-acp/acp.js)"]

  CLI --> Proxy["configureTuiNetworkProxy\n(packages/tui/src/cli/network-proxy.ts)"]
  Proxy --> Exec["runTuiExec\n(packages/tui/src/headless/runner.ts)"]
  ACP --> Exec
  Exec --> Sup["ExecRunSupervisor\n(packages/tui/src/headless/supervisor.ts)"]
  Exec --> Coord["TuiRunCoordinator\n(packages/tui/src/application/run-coordinator.ts)"]
  
  Coord --> Trans["sendWithQueueRecovery\n(packages/tui/src/application/run-coordinator.ts)"]
  Trans --> Exit["exitCodeForExecResult\n(packages/tui/src/headless/exit-policy.ts)"]
```
Sources: `packages/tui/src/cli/main.ts:86-173`, `packages/tui/src/cli/network-proxy.ts:101-120`, `packages/code-acp/acp.js:1-47`, `packages/tui/src/headless/runner.ts:118-190`, `packages/tui/src/application/run-coordinator.ts:115-186`, `packages/tui/src/headless/exit-policy.ts:41-57`

---

# Page: Observability, Analytics and Telemetry

# Observability, Analytics and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [packages/local-runtime/src/error-reporting/reporter.ts](packages/local-runtime/src/error-reporting/reporter.ts)
- [packages/local-runtime/src/error-reporting/types.ts](packages/local-runtime/src/error-reporting/types.ts)
- [packages/local-runtime/src/runtime/host-metrics.ts](packages/local-runtime/src/runtime/host-metrics.ts)
- [packages/local-runtime/test/unit/error-reporting-privacy.test.ts](packages/local-runtime/test/unit/error-reporting-privacy.test.ts)
- [packages/local-runtime/test/unit/metrics-telemetry-privacy.test.ts](packages/local-runtime/test/unit/metrics-telemetry-privacy.test.ts)
- [packages/tui/src/application/assistant-content.ts](packages/tui/src/application/assistant-content.ts)
- [packages/tui/src/cli/telemetry-command.ts](packages/tui/src/cli/telemetry-command.ts)
- [packages/tui/src/observability/incident-reporter.ts](packages/tui/src/observability/incident-reporter.ts)
- [packages/tui/src/tui/commands/plugin-autocomplete.ts](packages/tui/src/tui/commands/plugin-autocomplete.ts)
- [packages/tui/test/unit/business-telemetry-privacy.test.ts](packages/tui/test/unit/business-telemetry-privacy.test.ts)
- [packages/tui/test/unit/headless-config.test.ts](packages/tui/test/unit/headless-config.test.ts)
- [packages/tui/test/unit/incident-reporter-privacy.test.ts](packages/tui/test/unit/incident-reporter-privacy.test.ts)
- [packages/tui/test/unit/tui-image-preview.test.ts](packages/tui/test/unit/tui-image-preview.test.ts)
- [packages/tui/test/unit/tui-plugin-mentions.test.ts](packages/tui/test/unit/tui-plugin-mentions.test.ts)

</details>



This page documents the observability, analytics, and telemetry infrastructure utilized by the MiniMax coding agent's Terminal User Interface (TUI) and core runtime. It covers local TUI observability sessions, incident reporting with AES-256-GCM privacy redaction, log upload IDs, host performance metrics, and the telemetry policy governing data collection.

---

## Purpose and Scope

Observability and telemetry are essential for monitoring health, performance, and operational safety across the MiniMax agent ecosystem. This page details:
- Local TUI observability tracking via `packages/tui/src/observability/local-observability.ts`.
- Incident reporting, run markers, and privacy redaction mechanisms implemented in `packages/tui/src/observability/incident-reporter.ts` [packages/tui/src/observability/incident-reporter.ts:1-203]().
- Desktop error log batch reporting and encryption specifications in `packages/local-runtime/src/error-reporting/types.ts` [packages/local-runtime/src/error-reporting/types.ts:1-106]().
- Host metrics client architecture, histogram buckets, and managed runtime checks in `packages/local-runtime/src/runtime/host-metrics.ts` [packages/local-runtime/src/runtime/host-metrics.ts:1-161]().
- Telemetry policy, opt-in mechanics, business telemetry previews, and environment overrides defined in `packages/tui/src/analytics/business-telemetry.ts` and `packages/tui/src/cli/telemetry-command.ts` [packages/tui/src/cli/telemetry-command.ts:1-79]().

Sources: `packages/tui/src/observability/local-observability.ts:1-198](), `packages/tui/src/observability/incident-reporter.ts:1-203](), `packages/local-runtime/src/error-reporting/types.ts:1-107](), `packages/local-runtime/src/runtime/host-metrics.ts:1-162](), `packages/tui/src/cli/telemetry-command.ts:1-80`()

---

## TUI Local Observability and Metrics

The TUI records runtime observations locally to diagnose rendering performance, terminal capabilities, startup phases, and run-lifecycle ownership transitions without leaking sensitive prompt text or message contents.

### Key Components and Interfaces

The `TuiObservability` interface defines structured recording hooks for local diagnostics:
- **Startup & Access:** `recordStartup` (`TuiStartupObservation`), `recordAccess` (`TuiRuntimeAccessObservation`) [packages/tui/src/observability/local-observability.ts:187-188]().
- **Terminal & Theme:** `recordTerminal` (`TuiTerminalObservation`), `recordTheme` (`TuiThemeObservation`) [packages/tui/src/observability/local-observability.ts:191-193]().
- **Lifecycle & Errors:** `recordRunLifecycle` (`TuiRunLifecycleObservation`), `recordProcessStop` (`TuiProcessStopObservation`) [packages/tui/src/observability/local-observability.ts:190-192]().
- **Rendering Performance:** `observeRender` (`TuiRenderObservation`) captures frame duration, width, height, and changed lines [packages/tui/src/observability/local-observability.ts:79-85]().

Session and turn IDs recorded in `TuiRunLifecycleObservation` are opaque identifiers; no message contents or user prompts are recorded in local observability logs [packages/tui/src/observability/local-observability.ts:40-42]().

Sources: `packages/tui/src/observability/local-observability.ts:1-198`()

---

## Incident Reporter, Encryption, and Privacy Redaction

When fatal errors or panic conditions occur, the incident reporter captures diagnostic states while strictly sanitizing sensitive data.

### Implementation and Encryption Architecture

Managed via `createTuiIncidentReporter` in `packages/tui/src/observability/incident-reporter.ts`, incidents go through structured capture flows:
- **Schema & Storage:** Incidents use versioned local persistence under `resolveTuiIncidentDirectory(dataDir)` with schema version 2 (`INCIDENT_SCHEMA_VERSION = 2`) [packages/tui/src/observability/incident-reporter.ts:157-160](). Version 1 records contain unencrypted text and are never replayed.
- **Wire Encryption:** Wire payloads are encrypted using **AES-256-GCM** where the key is derived via HKDF (`hkdfSync`) using the active user authentication token and `mcode-desktop-event-log-v1` salt [packages/tui/src/observability/incident-reporter.ts:161-162](). Additional Authenticated Data (AAD) binds the event type and occurrence timestamp to the ciphertext.
- **Batching and Transport:** Batches are posted to `/minimax-cloud/api/v1/observability/desktop-errors/batch` across region-specific host mirrors (e.g., `agent.minimaxi.com` for CN and `agent.minimax.io` for EN) [packages/tui/src/observability/incident-reporter.ts:173-188]().

### Privacy Redaction

Privacy redaction ensures that tokens, workspace paths, raw environment variables, and stack traces are removed or scrubbed before buffering. Unit tests in `packages/tui/test/unit/incident-reporter-privacy.test.ts` verify that sensitive values are intercepted and replaced prior to encryption and network dispatch [packages/tui/test/unit/incident-reporter-privacy.test.ts:1-191]().

Sources: `packages/tui/src/observability/incident-reporter.ts:1-203](), `packages/tui/test/unit/incident-reporter-privacy.test.ts:1-191`()

---

## Log Upload IDs and Desktop Error Diagnostics

To correlate failures with user support sessions without introducing persistent tracking cookies or retaining PII, MiniMax generates randomized **log upload IDs** and error logs conforming to the `DesktopErrorLog` contract [packages/local-runtime/src/error-reporting/types.ts:26-42]().

- **Memory-Only Buffering:** Desktop error logs are buffered strictly in memory (bounded by `MAX_BUFFER_EVENTS = 200` and individual log sizes capped at `MAX_EVENT_LOG_BYTES = 16 * 1024`) with no disk caching or SQLite persistence [packages/local-runtime/src/error-reporting/types.ts:88-106]().
- **Code Location Filtering:** Event locations record file paths and function names (e.g., `packages/agent-core/src/pi-turn-runner/metrics.ts#recordLLMSettled`), deliberately omitting line numbers to prevent churn from unrelated edits [packages/local-runtime/src/error-reporting/types.ts:36-41]().

Sources: `packages/local-runtime/src/error-reporting/types.ts:1-107]()`

---

## Telemetry Policy, Usage Analytics, and Performance Metrics

All automatic telemetry uploads are **disabled by default** and require explicit user opt-in [packages/tui/src/cli/telemetry-command.ts:1-79]().

### Host Metrics Client

Performance counters and long-tail latency series are recorded via `buildLocalRuntimeMetricsClient` in `packages/local-runtime/src/runtime/host-metrics.ts` [packages/local-runtime/src/runtime/host-metrics.ts:115-145](). It utilizes domain-specific histogram bucket arrays defined in `HISTOGRAM_BUCKETS_BY_NAME`, covering:
- Turn durations (`pi_turn_duration_ms`: up to 5-minute tails) [packages/local-runtime/src/runtime/host-metrics.ts:35-37]().
- Bash execution (`bash_duration_ms`: up to 1 hour) [packages/local-runtime/src/runtime/host-metrics.ts:39-42]().
- Review tokens and ledger operations [packages/local-runtime/src/runtime/host-metrics.ts:73-106]().

### Telemetry Policy Resolution and Opt-In

Channel policies are evaluated via `resolveMcodeBusinessTelemetryPolicy` [packages/tui/test/unit/business-telemetry-privacy.test.ts:1-41](). 

```yaml
telemetry:
  enabled: true      # TUI usage events
  metrics: false     # Runtime performance counters and gauges
  diagnostics: false # Account-linked TUI and LLM error diagnostics
```

Environment variables `MCODE_DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` take precedence and unconditionally block telemetry reporting [packages/tui/test/unit/business-telemetry-privacy.test.ts:14-41](). Users can query status or preview payloads via CLI commands implemented in `runMcodeTelemetryCommand` [packages/tui/src/cli/telemetry-command.ts:19-73]().

Sources: `packages/local-runtime/src/runtime/host-metrics.ts:1-162](), `packages/tui/src/cli/telemetry-command.ts:1-80](), `packages/tui/test/unit/business-telemetry-privacy.test.ts:1-41`()

---

## Bridging Natural Language Space to Code Entity Space

### Diagram 1: Local Observability and Incident Reporting Architecture
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
  NL_LocalObs[""Local TUI Observability & Metrics""]
  NL_IncidentReporter[""Incident Reporter & AES Encryption""]
  end

  subgraph CodeSpace["Code Entity Space"]
  LocalObs[""packages/tui/src/observability/local-observability.ts (TuiObservability)""]
  IncidentReporter[""packages/tui/src/observability/incident-reporter.ts (createTuiIncidentReporter)""]
  ErrorTypes[""packages/local-runtime/src/error-reporting/types.ts (DesktopErrorLog)""]
  TestPrivacy[""packages/tui/test/unit/incident-reporter-privacy.test.ts""]
  end

  NL_LocalObs --> LocalObs
  NL_IncidentReporter --> IncidentReporter
  IncidentReporter --> ErrorTypes
  IncidentReporter --> TestPrivacy
```
Sources: `packages/tui/src/observability/local-observability.ts:1-198](), `packages/tui/src/observability/incident-reporter.ts:1-203](), `packages/local-runtime/src/error-reporting/types.ts:1-107](), `packages/tui/test/unit/incident-reporter-privacy.test.ts:1-191`()

### Diagram 2: Host Metrics and Telemetry Policy Flow
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
  NL_Policy[""Telemetry Policy & Opt-In Resolution""]
  NL_Metrics[""Host Metrics & Long-Tail Latency Buckets""]
  end

  subgraph CodeSpace["Code Entity Space"]
  TelemetryCmd[""packages/tui/src/cli/telemetry-command.ts (runMcodeTelemetryCommand)""]
  BusinessTelemetry[""packages/tui/src/analytics/business-telemetry.ts (resolveMcodeBusinessTelemetryPolicy)""]
  HostMetrics[""packages/local-runtime/src/runtime/host-metrics.ts (buildLocalRuntimeMetricsClient)""]
  EnvGuard[""Environment Guards (MCODE_DISABLE_TELEMETRY / DO_NOT_TRACK)""]
  end

  NL_Policy --> BusinessTelemetry
  BusinessTelemetry --> TelemetryCmd
  BusinessTelemetry --> EnvGuard
  NL_Metrics --> HostMetrics
```
Sources: `packages/local-runtime/src/runtime/host-metrics.ts:1-162](), `packages/tui/src/cli/telemetry-command.ts:1-80](), `packages/tui/test/unit/business-telemetry-privacy.test.ts:1-41`()

---

# Page: SDKs and Programmatic Integration

# SDKs and Programmatic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [packages/code-sdk-python/CHANGELOG.md](packages/code-sdk-python/CHANGELOG.md)
- [packages/code-sdk-python/README.md](packages/code-sdk-python/README.md)
- [packages/code-sdk-python/RELEASING.md](packages/code-sdk-python/RELEASING.md)
- [packages/code-sdk-python/pyproject.toml](packages/code-sdk-python/pyproject.toml)
- [packages/code-sdk-python/scripts/release_check.py](packages/code-sdk-python/scripts/release_check.py)
- [packages/code-sdk-python/src/minimax_code/__init__.py](packages/code-sdk-python/src/minimax_code/__init__.py)
- [packages/code-sdk-python/tests/test_release_check.py](packages/code-sdk-python/tests/test_release_check.py)
- [packages/code-sdk-python/uv.lock](packages/code-sdk-python/uv.lock)

</details>



## Purpose and Scope

The SDKs and Programmatic Integration layer provides official programmatic interfaces for driving the MiniMax Code (`mcode`) agent from external applications, CI/CD pipelines, and custom agent architectures. Rather than coupling directly to internal database states or runtime modules, both official SDKs communicate with the CLI via a stable subprocess boundary using the `stream-json` protocol and a strict exit-code contract. 

This parent page summarizes the integration architecture, shared protocol patterns, and the two official client libraries: the TypeScript SDK (`@minimax-ai/code-sdk`) and the Python SDK (`minimax_code`).

Sources:
- `packages/code-sdk-python/README.md:5-8` [packages/code-sdk-python/README.md]()

---

## Programmatic Integration Architecture

Both SDKs operate on a unified design principle: **one Turn equals one CLI subprocess execution**. When a client invokes a run or stream operation, the SDK invokes `mcode exec --output-format=stream-json` [packages/code-sdk-python/README.md:6-8], passing prompts and configuration via stdin or arguments, and consuming incremental structured events from stdout. State persistence across multi-turn sessions is managed by passing the session identifier (`--session <id>`) to subsequent process invocations.

### Diagram: SDK-to-CLI Subprocess Bridge

```mermaid
graph TD
    ClientCode["ClientCode"] -->|Calls run / runStreamed| SDKDriver["MCode / Thread (client.py / mcode.ts)"]
    SDKDriver -->|Spawns Subprocess| CLIProcess["mcode exec --output-format=stream-json"]
    CLIProcess -->|Streams JSON Lines| EventParser["StreamedTurn / EventParser"]
    EventParser -->|Yields Typed Events| ClientCode
    
    subgraph "Natural Language Space"
        ClientCode
    end

    subgraph "Code Entity Space"
        SDKDriver
        CLIProcess
        EventParser
    end
```

Sources:
- `packages/code-sdk-python/README.md:6-12` [packages/code-sdk-python/README.md]()

---

## Stream-JSON Protocol and Exit-Code Contract

Communication relies on newline-delimited JSON (`stream-json`) events emitted by the CLI during execution. These events include item state changes (`item.started`, `item.updated`, `item.completed`), tool invocations, and final status events like `exec.completed` or `turn.failed`.

The CLI returns well-defined exit codes upon completion, which both SDKs map to structured, typed error classes (such as invocation errors, protocol mismatches, validation failures, and timeout aborts).

### Diagram: Turn Execution and Event Flow

```mermaid
graph TD
    UserPrompt["UserPromptRequest"] -->|ThreadRun| MCodeExec["mcode exec Subprocess"]
    MCodeExec -->|Stdout Stream| StreamJsonParser["StreamJson Event Stream"]
    StreamJsonParser -->|Parsed Event| EventFilter["Event Normalization Filter"]
    EventFilter -->|Final Turn Result| ThreadReturn["Turn Object / Usage Stats"]

    subgraph "Natural Language Space"
        UserPrompt
    end

    subgraph "Code Entity Space"
        MCodeExec
        StreamJsonParser
        EventFilter
        ThreadReturn
    end
```

Sources:
- `packages/code-sdk-python/README.md:76-82` [packages/code-sdk-python/README.md]()

---

## 5.1 Python SDK (`minimax_code`)

The Python SDK (`minimax_code`) mirrors the TypeScript SDK capabilities, providing both asynchronous (`MCode`, `Thread`, `StreamedTurn`) and synchronous (`SyncMCode`, `SyncThread`) APIs for Python 3.10+ environments [packages/code-sdk-python/README.md:11-20, 102-110]. It manages automatic process lifecycle handling, signal-based cancellation (`SIGTERM`), workspace directory pinning, and comprehensive exception taxonomies [packages/code-sdk-python/README.md:85-98].

For complete details on client initialization, session resumption, type definitions, error handling, testing suites, and release validation workflows, see [Python SDK (minimax_code)](#5.1).

Sources:
- `packages/code-sdk-python/README.md:1-154` [packages/code-sdk-python/README.md]()
- `packages/code-sdk-python/src/minimax_code/__init__.py:3-32` [packages/code-sdk-python/src/minimax_code/__init__.py]()

---

## 5.2 TypeScript Code SDK

The TypeScript SDK (`@minimax-ai/code-sdk`) provides native programmatic integration for Node.js environments (`packages/code-sdk`). It features zero runtime dependencies, ESM support with CommonJS backward compatibility via `require()`, robust CLI path resolution strategies, and strict TypeScript typing for all execution options and event payloads.

For complete details on driver mechanics in `mcode.ts`, argument building, thread/turn contracts, package publishing, and contribution guidance, see [TypeScript Code SDK](#5.2).

Sources:
- `packages/code-sdk-python/pyproject.toml:1-25` [packages/code-sdk-python/pyproject.toml]()

---

# Page: Python SDK (minimax_code)

# Python SDK (minimax_code)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [.github/workflows/python-sdk.yml](.github/workflows/python-sdk.yml)
- [packages/code-sdk-python/.gitignore](packages/code-sdk-python/.gitignore)
- [packages/code-sdk-python/CHANGELOG.md](packages/code-sdk-python/CHANGELOG.md)
- [packages/code-sdk-python/LICENSE](packages/code-sdk-python/LICENSE)
- [packages/code-sdk-python/README.md](packages/code-sdk-python/README.md)
- [packages/code-sdk-python/RELEASING.md](packages/code-sdk-python/RELEASING.md)
- [packages/code-sdk-python/examples/basic.py](packages/code-sdk-python/examples/basic.py)
- [packages/code-sdk-python/examples/streaming.py](packages/code-sdk-python/examples/streaming.py)
- [packages/code-sdk-python/pyproject.toml](packages/code-sdk-python/pyproject.toml)
- [packages/code-sdk-python/scripts/release_check.py](packages/code-sdk-python/scripts/release_check.py)
- [packages/code-sdk-python/src/minimax_code/__init__.py](packages/code-sdk-python/src/minimax_code/__init__.py)
- [packages/code-sdk-python/src/minimax_code/_args.py](packages/code-sdk-python/src/minimax_code/_args.py)
- [packages/code-sdk-python/src/minimax_code/_cli.py](packages/code-sdk-python/src/minimax_code/_cli.py)
- [packages/code-sdk-python/src/minimax_code/_items.py](packages/code-sdk-python/src/minimax_code/_items.py)
- [packages/code-sdk-python/src/minimax_code/client.py](packages/code-sdk-python/src/minimax_code/client.py)
- [packages/code-sdk-python/src/minimax_code/errors.py](packages/code-sdk-python/src/minimax_code/errors.py)
- [packages/code-sdk-python/src/minimax_code/sync.py](packages/code-sdk-python/src/minimax_code/sync.py)
- [packages/code-sdk-python/src/minimax_code/thread.py](packages/code-sdk-python/src/minimax_code/thread.py)
- [packages/code-sdk-python/src/minimax_code/types.py](packages/code-sdk-python/src/minimax_code/types.py)
- [packages/code-sdk-python/tests/conftest.py](packages/code-sdk-python/tests/conftest.py)
- [packages/code-sdk-python/tests/fake_mcode.py](packages/code-sdk-python/tests/fake_mcode.py)
- [packages/code-sdk-python/tests/test_cli.py](packages/code-sdk-python/tests/test_cli.py)
- [packages/code-sdk-python/tests/test_release_check.py](packages/code-sdk-python/tests/test_release_check.py)
- [packages/code-sdk-python/tests/test_sdk.py](packages/code-sdk-python/tests/test_sdk.py)
- [packages/code-sdk-python/uv.lock](packages/code-sdk-python/uv.lock)

</details>



## Purpose and Scope

The `minimax-code-sdk` Python package (`minimax_code`) provides programmatic access to the local MiniMax Code (`mcode`) agent engine. It mirrors the TypeScript SDK (`@minimax-ai/code-sdk`), where every execution turn spawns an `mcode exec --output-format=stream-json` process and threads sessions together using `--session` arguments [packages/code-sdk-python/README.md:1-8](). 

This page details the client composition, thread and turn process lifecycles, synchronous wrappers, error taxonomy, types, and release verification processes implemented in `packages/code-sdk-python`.

Sources: [packages/code-sdk-python/README.md:1-8]()

---

## 1. Client Composition and CLI Resolution

The primary entry point for asynchronous workflows is the `MCode` class [packages/code-sdk-python/src/minimax_code/client.py:16-28](). It resolves and version-checks the `mcode` command-line binary once during initialization and manages workspace-pinned thread creation [packages/code-sdk-python/src/minimax_code/client.py:16-52]().

```mermaid
graph TD
    ClientInstance["MCode\n(packages/code-sdk-python/src/minimax_code/client.py:16)"] --> ResolveCLI["resolve_cli() & check_cli_version()\n(packages/code-sdk-python/src/minimax_code/_cli.py)"]
    ResolveCLI --> StartThread["start_thread() / resume_thread()\n(packages/code-sdk-python/src/minimax_code/client.py:30-40)"]
    StartThread --> PinCwd["_with_absolute_cwd()\n(packages/code-sdk-python/src/minimax_code/client.py:74-76)"]
    PinCwd --> ThreadInstance["Thread\n(packages/code-sdk-python/src/minimax_code/thread.py)"]
```
*Figure 1: Client initialization and CLI resolution workflow associating natural language concepts with `MCode` and `Thread` entities.*

Sources: [packages/code-sdk-python/src/minimax_code/client.py:16-52](), [packages/code-sdk-python/src/minimax_code/_cli.py:1-50]()

---

## 2. Thread, Turn, and Process Lifecycle

Each turn in a `Thread` executes a separate CLI process via `StreamedTurn` or blocking `.run()` methods [packages/code-sdk-python/src/minimax_code/thread.py:104-180](). The SDK monitors process streams, manages stderr draining, handles timeout backstops, and enforces shutdown budgets before issuing `SIGKILL` [packages/code-sdk-python/src/minimax_code/thread.py:35-53]().

```mermaid
graph TD
    SpawnProcess["_Exec\n(packages/code-sdk-python/src/minimax_code/thread.py:181)"] --> StreamTurn["StreamedTurn\n(packages/code-sdk-python/src/minimax_code/thread.py:104)"]
    StreamTurn -->|"exec.completed"| Success["Parse Turn & Final Response"]
    StreamTurn -->|"cancel() / SIGINT"| SendSIG["Send SIGTERM\n(CLI_SHUTDOWN_BUDGET_S)"]
    SendSIG -->|"Exceeds Budget"| ForceKill["Send SIGKILL\n(packages/code-sdk-python/src/minimax_code/thread.py:42)"]
```
*Figure 2: Turn execution and process lifecycle state machine bridging execution control to `StreamedTurn` and `_Exec`.*

Sources: [packages/code-sdk-python/src/minimax_code/thread.py:35-180]()

---

## 3. Synchronous API Wrapper

For synchronous application code or environments lacking an active event loop, `minimax_code` provides blocking wrappers (`SyncMCode` and `SyncThread`) [packages/code-sdk-python/src/minimax_code/sync.py:1-101](). These classes maintain a private event loop while guarding against nested event loop invocation (such as within Jupyter notebook cells) [packages/code-sdk-python/src/minimax_code/sync.py:21-41]().

Sources: [packages/code-sdk-python/src/minimax_code/sync.py:1-101]()

---

## 4. Error Taxonomy and Protocol Mapping

All SDK exceptions inherit from `MCodeError` [packages/code-sdk-python/src/minimax_code/errors.py:26-46](). Subclasses categorize specific failure modes mapped from CLI exit codes and result payloads [packages/code-sdk-python/src/minimax_code/errors.py:58-93](). Furthermore, `MCodeError` implements custom pickling support via `__reduce__` to survive worker boundaries in process pools [packages/code-sdk-python/src/minimax_code/errors.py:47-55]().

| Exception Class | Corresponding Exit Code / Status | Description |
| --------------- | -------------------------------- | ----------- |
| `MCodeInvocationError` | Exit code 2 | Invalid options or CLI invocation rejection [packages/code-sdk-python/src/minimax_code/errors.py:13-59]() |
| `MCodeRunError` | Exit codes 3, 4, 6, 7, 70 | Turn ended with failure, timeout, or resource limit [packages/code-sdk-python/src/minimax_code/errors.py:11-65]() |
| `MCodeAbortError` | Exit code 130 (`cancelled`) | Turn execution was aborted/cancelled [packages/code-sdk-python/src/minimax_code/errors.py:19-71]() |
| `MCodeProtocolError` | N/A | Malformed output or protocol mismatch from CLI [packages/code-sdk-python/src/minimax_code/errors.py:75-77]() |
| `MCodeNotFoundError` | N/A | `mcode` binary missing from path or invalid path [packages/code-sdk-python/src/minimax_code/errors.py:79-81]() |
| `MCodeVersionError` | N/A | Installed CLI version is older than minimum requirement [packages/code-sdk-python/src/minimax_code/errors.py:83-85]() |
| `ThreadBusyError` | N/A | Concurrent Turn attempted on an active Thread [packages/code-sdk-python/src/minimax_code/errors.py:87-92]() |

Sources: [packages/code-sdk-python/src/minimax_code/errors.py:1-167]()

---

## 5. Types, Data Contracts, and Accumulation

Data schemas are defined using typed structures in `packages/code-sdk-python/src/minimax_code/types.py` and accumulated by `ItemAccumulator` (`packages/code-sdk-python/src/minimax_code/_items.py`), which folds incremental event streams into structured `Turn` instances containing text items, tool calls, and usage statistics [packages/code-sdk-python/src/minimax_code/__init__.py:17-32]().

Sources: [packages/code-sdk-python/src/minimax_code/__init__.py:17-32](), [packages/code-sdk-python/src/minimax_code/types.py:1-50]()

---

## 6. Testing, Verification, and Release Checks

Test suites in `packages/code-sdk-python/tests/test_sdk.py` validate execution arguments, mock CLI outputs, and cancellation behavior [packages/code-sdk-python/tests/test_sdk.py:39-183](). Release integrity is enforced via `scripts/release_check.py`, tested by `tests/test_release_check.py`, ensuring consistent package metadata, changelog entries, version tags, and distribution archives [packages/code-sdk-python/tests/test_release_check.py:1-136]().

Sources: [packages/code-sdk-python/tests/test_sdk.py:39-183](), [packages/code-sdk-python/tests/test_release_check.py:1-136]()

---

# Page: TypeScript Code SDK

# TypeScript Code SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)

</details>



## Purpose and Scope

The TypeScript Code SDK (`packages/code-sdk`) provides a programmatic TypeScript interface for driving the local MiniMax Code (`mcode`) agent from Node.js applications, CI/CD pipelines, and multi-turn workflows [packages/code-sdk/README.md:1-7](). It is modeled after standard programmatic agent harnesses [packages/code-sdk/README.md:3-4]() and operates by executing the MiniMax Code CLI in headless JSON streaming mode (`mcode exec --output-format stream-json`), treating each turn as a separate CLI process execution [packages/code-sdk/README.md:15-17]().

This page covers the core architecture of `@minimax-ai/code-sdk`, including the `mcode.ts` driver implementation, argument building, thread and turn contracts, CLI resolution strategies, and contribution/release guidance.

Sources: [packages/code-sdk/README.md:1-17](), [package.json:29-30]()

---

## SDK Driver Architecture and Process Execution

The core driver class `MCode` manages configuration, CLI version checks, and the creation of `Thread` instances [packages/code-sdk/README.md:105-112](). Each run initializes an `mcode exec` subprocess, feeding prompt data via `stdin` using JSON format and consuming stdout as JSON lines (`stream-json`) [packages/code-sdk/README.md:15-17]().

Title: Bridge Diagram: SDK Client to Process Execution Pipeline
```mermaid
graph TD
  UserApp["User Script (UserApp)"] -->|instantiates| MCodeClass["MCode Class (src/mcode.ts)"]
  MCodeClass -->|spawns process| CLIProc["CLI Subprocess (mcode exec)"]
  CLIProc -->|consumes stdin| JSONPayload["JSON Prompt Payload"]
  CLIProc -->|emits stdout| StreamJSON["Stream JSON Events (stream-json)"]
```
*Figure 1: SDK driver execution pipeline bridging programmatic calls to CLI subprocess interaction.*

Sources: [packages/code-sdk/README.md:15-17](), [packages/code-sdk/README.md:85-90]()

---

## CLI Resolution Strategy

Because the MiniMax Code CLI is large and contains native dependencies (such as `better-sqlite3`), `@minimax-ai/code-sdk` has no hard runtime dependencies and lists `@minimax-ai/code` as an optional peer dependency [packages/code-sdk/README.md:27-30](). 

The SDK resolves the CLI binary using a strict lookup order:
1. Explicit `bin` constructor option (an executable path, JS entry, or command name on `PATH`) [packages/code-sdk/README.md:53-55]().
2. An installed `@minimax-ai/code` resolved relative to the SDK's own installation location [packages/code-sdk/README.md:56-58]().
3. `mcode` located on system `PATH` [packages/code-sdk/README.md:59]().
4. Host working directory search (when `resolveFromCwd: true` is set), checking `process.cwd()/package.json` and walking up parent directories for `node_modules/.bin/mcode` [packages/code-sdk/README.md:60-67]().

Title: Bridge Diagram: CLI Resolution Strategy
```mermaid
graph TD
  ResolveStart["resolveBinary() Entry"] --> CheckBin["Check options.bin"]
  CheckBin -->|Specified| UseBin["Execute Custom Bin"]
  CheckBin -->|Undefined| CheckPeer["Check @minimax-ai/code peer"]
  CheckPeer -->|Found| UsePeer["Run JS entry via process.execPath"]
  CheckPeer -->|Not Found| CheckCwd["Check resolveFromCwd"]
  CheckCwd -->|True| UseCwd["Search node_modules/.bin/mcode"]
  CheckCwd -->|False| UsePath["Fall back to system PATH"]
```
*Figure 2: CLI resolution decision tree mapping conceptual lookup steps to binary discovery functions.*

Sources: [packages/code-sdk/README.md:53-73]()

---

## Thread and Turn Contracts

A `Thread` instance manages conversation continuity within the SDK by tracking a unique session identifier [packages/code-sdk/README.md:17-19](). 

- **Turns**: Calling `thread.run(prompt, options)` or `thread.runStreamed(prompt, options)` executes a single turn [packages/code-sdk/README.md:15-17](). Subsequent turns pass the stored session ID back to the CLI using `--session <id>`, allowing the embedded runtime to persist and resume conversation state from the data directory [packages/code-sdk/README.md:17-19]().
- **Streaming & Events**: `runStreamed()` returns an async iterable of runtime events (such as `item.completed` and `turn.failed`), passing unrecognized or newer event types through unchanged [packages/code-sdk/README.md:130-145]().
- **Cancellation & Timeouts**: Cancellation is managed via `AbortSignal`, issuing `SIGTERM` followed by `SIGKILL` after the CLI's 60-second shutdown budget, backed by a `timeoutMs + 90s` timeout guard [packages/code-sdk/CHANGELOG.md:23-24]().

Sources: [packages/code-sdk/README.md:15-19](), [packages/code-sdk/README.md:130-145](), [packages/code-sdk/CHANGELOG.md:20-24]()

---

## Releasing, Testing, and Contribution Guidance

`@minimax-ai/code-sdk` is maintained as a standalone package within the monorepo [packages/code-sdk/CONTRIBUTING.md:1-5]().

- **Test Doubles & Fixtures**: Unit tests use a mock CLI (`test/fixtures/cli-package/mcode.mjs`) that replays sanitized `stream-json` fixtures (`test/fixtures/*.jsonl`) covering successful runs, tool calls, upstream failures, session resumption, and cancellations [packages/code-sdk/CONTRIBUTING.md:26-29]().
- **Contract Verification**: `test/cli-contract.test.ts` imports the CLI's real JSONL projector (`packages/tui/src/headless/events.ts`) and exit-code policies (`packages/tui/src/headless/exit-policy.ts`) to ensure schema compatibility [packages/code-sdk/CONTRIBUTING.md:33-36]().
- **Release Verification**: Before publishing, maintainers run `pnpm --filter @minimax-ai/code-sdk run release:check`, which validates the registry configuration, cleans working trees, verifies semver/changelog alignment, builds packages, packs tarballs, scans for internal credentials/paths, and performs local smoke installations [packages/code-sdk/RELEASING.md:35-57]().

Sources: [packages/code-sdk/CONTRIBUTING.md:1-38](), [packages/code-sdk/RELEASING.md:20-57](), [package.json:29-30]()

---

# Page: Plugins and Extensibility

# Plugins and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/groups.md](docs/community/groups.md)
- [docs/community/oncall.md](docs/community/oncall.md)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/host-bindings.md](docs/plugins/host-bindings.md)
- [docs/plugins/package-format-v1.md](docs/plugins/package-format-v1.md)
- [docs/plugins/showcases.md](docs/plugins/showcases.md)
- [schemas/plugins/app-v1.schema.json](schemas/plugins/app-v1.schema.json)
- [schemas/plugins/host-binding-v1.schema.json](schemas/plugins/host-binding-v1.schema.json)
- [schemas/plugins/marketplace-v1.schema.json](schemas/plugins/marketplace-v1.schema.json)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the MiniMax Code (`mcode`) plugin ecosystem and extensibility model. The plugin architecture enables external authors and internal developers to package capabilities—including MCP servers, connector applications, skills, executable hooks, and host bindings—into standardized portable bundles. 

For detailed technical specifications, refer to the child pages:
- [Plugin Package Format and Schemas](#6.1)
- [Hooks and Host Bindings](#6.2)

Sources: [docs/plugins/README.md:1-16](), [docs/plugins/package-format-v1.md:1-22]()

---

## 6.1. Plugin Package Format and Schemas

The plugin ecosystem relies on strict manifests and JSON schemas defined in `schemas/plugins/` to enforce structure, portable path constraints, and security boundaries. A MiniMax Code plugin bundle is centered around `.minimax-plugin/plugin.json`, adhering to `plugin-v1.schema.json`, alongside auxiliary schemas for applications (`app-v1`), MCP configurations (`mcp-v1`), host bindings (`host-binding-v1`), and marketplace catalogs (`marketplace-v1`).

Local validation tooling—specifically `tools/plugins/validate-plugin.mjs`—allows authors to test packages against these schemas before submitting them to official registries [docs/plugins/README.md:53-74](). 

```mermaid
graph TD
    PluginDirectory["PluginDirectory"] --> PluginSchema["plugin-v1.schema.json"]
    PluginDirectory --> AppSchema["app-v1.schema.json"]
    PluginDirectory --> McpSchema["mcp-v1.schema.json"]
    PluginDirectory --> HostSchema["host-binding-v1.schema.json"]
    PluginSchema --> Validator["tools/plugins/validate-plugin.mjs"]
    AppSchema --> Validator
    McpSchema --> Validator
    HostSchema --> Validator
    Validator --> ValidationResult["ValidationResult"]
```
*Diagram 1: Plugin validation flow bridging directory layout to `tools/plugins/validate-plugin.mjs` and `schemas/plugins/`.*

For deep technical details on manifest structures, portable path restrictions, content digest test vectors, and validation scripts, see [Plugin Package Format and Schemas](#6.1).

Sources: [docs/plugins/README.md:53-74](), [schemas/plugins/app-v1.schema.json:1-25](), [schemas/plugins/marketplace-v1.schema.json:1-15](), [tools/plugins/validate-plugin.mjs:1-15]()

---

## 6.2. Hooks and Host Bindings

Plugins interact with agent execution and system capabilities through synchronous command hooks and optional host bindings. Hooks (`type=command`) execute during turn assembly and lifecycle events (such as `UserPromptSubmit` or `Stop`), operating within the turn workspace using environment variables like `PLUGIN_ROOT` [docs/plugins/package-format-v1.md:63-89]().

Host bindings allow official plugins (such as browser and computer control features) to securely reuse native host capabilities without deploying secondary daemons or custom runtimes. These capabilities map logical tool names (e.g., `browser.control` invoking `browser.use@1`) to host-managed execution contexts while enforcing strict provenance and permission checks [docs/plugins/host-bindings.md:1-59]().

```mermaid
graph TD
    TurnRunner["TurnRunner"] --> PluginHookLifecycle["PluginHookLifecycle"]
    PluginHookLifecycle --> CommandHandler["commandHandler"]
    TurnRunner --> HostBindingManager["HostBindingManager"]
    HostBindingManager --> HostCapability["hostCapability"]
    HostCapability --> McpBrowser["mcp_browser"]
```
*Diagram 2: Hook and host binding integration inside `TurnRunner` and `HostBindingManager`.*

For deep technical details on hook event dispatching, capability attribution, TUI hook message projections, and security policies, see [Hooks and Host Bindings](#6.2).

Sources: [docs/plugins/host-bindings.md:1-73](), [docs/plugins/package-format-v1.md:63-96]()

---

# Page: Plugin Package Format and Schemas

# Plugin Package Format and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/groups.md](docs/community/groups.md)
- [docs/community/oncall.md](docs/community/oncall.md)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/host-bindings.md](docs/plugins/host-bindings.md)
- [docs/plugins/package-format-v1.md](docs/plugins/package-format-v1.md)
- [docs/plugins/showcases.md](docs/plugins/showcases.md)
- [schemas/plugins/app-v1.schema.json](schemas/plugins/app-v1.schema.json)
- [schemas/plugins/host-binding-v1.schema.json](schemas/plugins/host-binding-v1.schema.json)
- [schemas/plugins/marketplace-v1.schema.json](schemas/plugins/marketplace-v1.schema.json)
- [schemas/plugins/mcp-v1.schema.json](schemas/plugins/mcp-v1.schema.json)
- [schemas/plugins/plugin-v1.schema.json](schemas/plugins/plugin-v1.schema.json)
- [test-vectors/plugins/content-digest-v1.expected.json](test-vectors/plugins/content-digest-v1.expected.json)
- [test-vectors/plugins/content-digest-v1.source.json](test-vectors/plugins/content-digest-v1.source.json)
- [tools/plugins/validate-plugin.mjs](tools/plugins/validate-plugin.mjs)

</details>



## Purpose and Scope
This page details the structural specification, JSON schemas, validation tooling, and content digest test vectors for the MiniMax Code extension ecosystem. It defines the layout and contract for version 1 of plugin packages (`plugin-v1`), Multi-Server Client Protocol configurations (`mcp-v1`), application descriptors (`app-v1`), host bindings (`host-binding-v1`), and marketplace catalogs (`marketplace-v1`) as governed by files under `schemas/plugins/` and `docs/plugins/`.

---

## 1. Plugin Schema Architecture and Definitions (`schemas/plugins/*.schema.json`)

MiniMax plugin manifests and capability extensions are governed by strict JSON Schema draft 2020-12 definitions located in `schemas/plugins/`. The root plugin manifest schema (`plugin-v1`) enforces rigorous regex validation for identifiers, semantic versioning, file paths, and category enumerations [schemas/plugins/plugin-v1.schema.json:1-172]().

The schemas comprise:
* **`plugin-v1.schema.json`**: Enforces required metadata (`schemaVersion`, `name`, `version`, `description`, `author`, `icon`, `category`, `exampleQueries`, `apps`, `mcpServers`, `skills`) and optional components (`hostBindings`, `hooks`) [schemas/plugins/plugin-v1.schema.json:1-172]().
* **`mcp-v1.schema.json`**: Governs Multi-Server Client Protocol configurations (`stdio`, `streamable-http`, `sse`) [schemas/plugins/mcp-v1.schema.json:1-148]().
* **`app-v1.schema.json`**: Defines application reference descriptors containing Connector providers [schemas/plugins/app-v1.schema.json:1-25]().
* **`host-binding-v1.schema.json`**: Specifies optional host capability bindings (such as `browser.use`) mapped to logical tool names and required skills [schemas/plugins/host-binding-v1.schema.json:1-74]().
* **`marketplace-v1.schema.json`**: Controls global marketplace catalog snapshots, recording delivery targets (`desktop`, `cloud`) and installation policies (`USER_MANAGED`, `DEFAULT_INSTALLED_UNREMOVABLE`) [schemas/plugins/marketplace-v1.schema.json:1-64]().

Title: "Plugin Schema Entity Relationship Map"
```mermaid
graph TD
    Marketplace["MarketplaceV1 marketplace-v1.schema.json"] --> Plugin["PluginManifestV1 plugin-v1.schema.json"]
    Plugin --> MCP["MCPServers mcp-v1.schema.json"]
    Plugin --> App["AppManifest app-v1.schema.json"]
    Plugin --> Binding["HostBindingV1 host-binding-v1.schema.json"]
    Plugin --> Skill["SkillFiles skills/*/SKILL.md"]
    
    sub:Validation["Validation Execution Space"]
    Validator["validate-plugin.mjs"] --> Plugin
    Validator --> MCP
    Validator --> App
    Validator --> Binding
```
*Figure 1: Relationship mapping between marketplace catalogs, plugin manifests, and capability schema files.*

Sources: `schemas/plugins/plugin-v1.schema.json:1-172`, `schemas/plugins/mcp-v1.schema.json:1-148`, `schemas/plugins/app-v1.schema.json:1-26`, `schemas/plugins/host-binding-v1.schema.json:1-74`, `schemas/plugins/marketplace-v1.schema.json:1-64`

---

## 2. Plugin Package Structure and Universal Path Contract

Every plugin package forms an independent package root containing a `.minimax-plugin/plugin.json` manifest [docs/plugins/package-format-v1.md:35-43](). To guarantee cross-platform portability across Windows, macOS, and Linux, version 1 enforces strict portable ASCII path rules:
* Archive entries and manifest references must use relative POSIX paths [docs/plugins/package-format-v1.md:152-156]().
* Path segments are restricted to `[A-Za-z0-9._-]+`, prohibiting `.` and `..` segments [docs/plugins/package-format-v1.md:156-158]().
* Absolute paths, drive letters, UNC paths, backslashes, empty segments, NUL bytes, and control characters are strictly forbidden [docs/plugins/package-format-v1.md:158-161]().
* Each segment can contain up to 128 bytes, with a total path length limit of 512 bytes across a maximum of 16 segments [docs/plugins/package-format-v1.md:161-163]().
* Windows reserved basenames (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`) are disallowed [docs/plugins/package-format-v1.md:163-165]().
* Symlinks, hardlinks, device nodes, FIFOs, and sockets are rejected [docs/plugins/package-format-v1.md:165-167]().

Sources: `docs/plugins/package-format-v1.md:1-170`, `docs/plugins/README.md:1-101`

---

## 3. Host Bindings and Capabilities

Host bindings are optional components introduced in manifest V1 that allow official plugins to declare dependency on native host capabilities without requiring a separate package format version [docs/plugins/host-bindings.md:1-6](). 

Key characteristics of Host Bindings:
* **`bindingId`**: A stable, unique identifier within the package used to derive runtime references (`plugin:<plugin-name>:<bindingId>`) [docs/plugins/host-bindings.md:38-50]().
* **`logicalToolName`**: The package-internal logical name for the capability [docs/plugins/host-bindings.md:40-52]().
* **`hostCapability`**: Declares target host capability identifier and integer version (e.g. `browser.use@1`) [docs/plugins/host-bindings.md:41-53]().
* **`requiredSkills`**: Exact names of declared skills required for the binding to resolve [docs/plugins/host-bindings.md:42-58]().
* **`allowedSurfaces`**: Restricted to `interactive` surfaces under V1; other surfaces fail closed [docs/plugins/host-bindings.md:43-59]().

Sources: `docs/plugins/host-bindings.md:1-148`, `schemas/plugins/host-binding-v1.schema.json:1-74`

---

## 4. Plugin Validation Tooling (`validate-plugin.mjs`)

External plugin authors and internal CI pipelines use `tools/plugins/validate-plugin.mjs` to verify manifest compliance and package integrity prior to publishing [docs/plugins/README.md:53-74](). The validator performs schema validation, capability closure checks, and portable path invariant enforcement [docs/plugins/README.md:65-72]().

Title: "Validation Execution Control Flow"
```mermaid
sequenceDiagram
    participant CLI as "validate-plugin.mjs"
    participant FS as "NodeFS readdirSync"
    participant Schema as "plugin-v1.schema.json"
    
    CLI->>FS: "Read package directory file tree"
    CLI->>Schema: "Evaluate manifest against JSON Schema"
    Schema-->>CLI: "Validation pass / failure array"
    CLI->>CLI: "Enforce MAX_PATH_BYTES & WINDOWS_RESERVED rules"
    CLI->>CLI: "Verify SKILL.md Frontmatter and MCP/App references"
    CLI-->>CLI: "Return exit code 0 (success), 1 (error), or 2 (usage)"
```
*Figure 2: Execution control flow in validate-plugin.mjs during local pre-publication checks.*

Sources: `docs/plugins/README.md:53-74`, `tools/plugins/validate-plugin.mjs:1-203`

---

## 5. Content Digest and Archive Test Vectors (`test-vectors/plugins/`)

Integrity and reproducibility of plugin packages are validated using tree-based content hashing (`sha256-tree-v1`). Test vectors defined in `test-vectors/plugins/content-digest-v1.expected.json` verify that source order, file metadata (e.g. `mtimeMs`), and empty directories are explicitly ignored when computing content digests [test-vectors/plugins/content-digest-v1.expected.json:1-165]().

### Package Limit Parameters
The test suite enforces structural resource thresholds to prevent decompression bombs and malicious path injections:

| Limit Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `maxArchiveBytes` | `67,108,864` (64 MB) | Maximum allowable size for a compressed plugin archive file [test-vectors/plugins/content-digest-v1.expected.json:6]() |
| `maxArchiveEntries` | `2,048` | Maximum number of entries within the archive container [test-vectors/plugins/content-digest-v1.expected.json:7]() |
| `maxFiles` | `1,024` | Maximum total regular file count [test-vectors/plugins/content-digest-v1.expected.json:8]() |
| `maxFileBytes` | `16,777,216` (16 MB) | Maximum size allowed for a single file entry [test-vectors/plugins/content-digest-v1.expected.json:9]() |
| `maxPathBytes` | `512` | Maximum byte length of an individual path string [test-vectors/plugins/content-digest-v1.expected.json:11]() |
| `maxPathSegments` | `16` | Maximum path depth hierarchy count [test-vectors/plugins/content-digest-v1.expected.json:13]() |

Sources: `test-vectors/plugins/content-digest-v1.expected.json:1-165`, `test-vectors/plugins/content-digest-v1.source.json:1-115`

---

# Page: Hooks and Host Bindings

# Hooks and Host Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [docs/assets/hook-system-message-tui.png](docs/assets/hook-system-message-tui.png)
- [docs/community/groups.md](docs/community/groups.md)
- [docs/community/oncall.md](docs/community/oncall.md)
- [docs/hooks.md](docs/hooks.md)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/host-bindings.md](docs/plugins/host-bindings.md)
- [docs/plugins/package-format-v1.md](docs/plugins/package-format-v1.md)
- [docs/plugins/showcases.md](docs/plugins/showcases.md)
- [packages/agent-core/src/event-bridge/runtime-warning.ts](packages/agent-core/src/event-bridge/runtime-warning.ts)
- [packages/agent-core/test/unit/event-bridge/converters.test.ts](packages/agent-core/test/unit/event-bridge/converters.test.ts)
- [packages/tui/src/application/assistant-content.ts](packages/tui/src/application/assistant-content.ts)
- [packages/tui/src/observability/incident-reporter.ts](packages/tui/src/observability/incident-reporter.ts)
- [packages/tui/src/runtime/stream-events.ts](packages/tui/src/runtime/stream-events.ts)
- [packages/tui/src/tui/commands/plugin-autocomplete.ts](packages/tui/src/tui/commands/plugin-autocomplete.ts)
- [packages/tui/src/tui/controller/projection/turn-history-projection.ts](packages/tui/src/tui/controller/projection/turn-history-projection.ts)
- [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts](packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts)
- [packages/tui/test/unit/incident-reporter-privacy.test.ts](packages/tui/test/unit/incident-reporter-privacy.test.ts)
- [packages/tui/test/unit/tui-image-preview.test.ts](packages/tui/test/unit/tui-image-preview.test.ts)
- [packages/tui/test/unit/tui-plugin-mentions.test.ts](packages/tui/test/unit/tui-plugin-mentions.test.ts)
- [schemas/plugins/app-v1.schema.json](schemas/plugins/app-v1.schema.json)
- [schemas/plugins/host-binding-v1.schema.json](schemas/plugins/host-binding-v1.schema.json)
- [schemas/plugins/marketplace-v1.schema.json](schemas/plugins/marketplace-v1.schema.json)

</details>



This page details the implementation of plugin hooks during turn assembly, the host bindings specification (`docs/plugins/host-bindings.md`), capability attribution, and hook system message projection in the TUI.

---

## 1. Plugin-Hook Lifecycle Inside Turn Assembly

Plugin hooks are executed synchronously during turn assembly in the Local Runtime V2 agent host [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-150](). When a turn is prepared, the host evaluates installed plugin manifests against active event triggers such as `UserPromptSubmit`, `Stop`, and tool execution boundaries [docs/plugins/package-format-v1.md:63-78]().

The third version of the hook specification exclusively processes sync command handlers (`type=command`) where `async=true` is not declared [docs/plugins/package-format-v1.md:65-70](). Each package is limited to a maximum of 64 executable handlers with a single handler timeout restricted between 1 and 10 seconds [docs/plugins/package-format-v1.md:67-69]().

### Turn Assembly Hook Execution Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserSubmitsPromptOrToolCall"] --> B["TriggerTurnAssemblyHookPipeline"]
    end
    subgraph "CodeEntitySpace"
      B --> C["local-turn-plugin-hooks.ts"]
      C --> D["LocalTurnPluginHooksRunner"]
      D --> E["EvaluatePluginManifestHooks"]
      E --> F["ResolvePluginRootContext"]
      F --> G["ExecuteSynchronousCommandHandler"]
    end
```

Sources: `docs/plugins/package-format-v1.md:63-97()`, `docs/hooks.md:1-100()`, `packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-plugin-hooks.ts:1-150()`

---

## 2. Host Bindings Specification and Capability Attribution

Host bindings allow official plugins to declare dependencies on native host capabilities without bundling separate implementations or daemon processes [docs/plugins/host-bindings.md:8-12](). 

### Binding V1 Structure

Binding configuration files conform to `schemas/plugins/host-binding-v1.schema.json` and must reside under `bindings/<binding-name>.binding.json` within the package root [docs/plugins/host-bindings.md:21-36]().

```json
{
  "schemaVersion": 1,
  "bindingId": "browser-control",
  "logicalToolName": "browser.control",
  "hostCapability": { "id": "browser.use", "version": 1 },
  "requiredSkills": ["control-in-app-browser"],
  "allowedSurfaces": ["interactive"]
}
```

* `bindingId`: Stable unique identifier within the package, mapping to an opaque runtime reference `plugin:<plugin-name>:<bindingId>` [docs/plugins/host-bindings.md:47-49]().
* `logicalToolName`: Logical capability name unique to the package [docs/plugins/host-bindings.md:50-51]().
* `hostCapability`: Identifies the host capability ID and integer version [docs/plugins/host-bindings.md:52-53]().
* `requiredSkills`: Exact array of declared Skill names that must be available to the current turn [docs/plugins/host-bindings.md:54-57]().
* `allowedSurfaces`: Restricted to `interactive` in V1; other surfaces fail closed [docs/plugins/host-bindings.md:58-59]().

### Browser Use and Capability Attribution

When the `browser.use` capability is granted, the host directly exposes the compact browser tools under the `mcp_browser` tool name in the model's top-level `tools[]` list [docs/plugins/host-bindings.md:64-68](). Unlike generic MCP servers, Browser Use bypasses the `mcp_invoke` gateway and leverages direct host RPC-to-Electron communication channels [docs/plugins/host-bindings.md:71-73]().

### Host Binding Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      AA["PluginRequestsNativeBrowserCapability"] --> BB["DesktopHostEvaluatesBindingAndSecurity"]
    end
    subgraph "CodeEntitySpace"
      BB --> CC["host-binding-v1.schema.json"]
      CC --> DD["BrowserCapabilityAdapter"]
      DD --> EE["ExposeMcpBrowserInModelToolsList"]
    end
```

Sources: `docs/plugins/host-bindings.md:1-148()`, `schemas/plugins/host-binding-v1.schema.json:1-74()`

---

## 3. Hook System Messages and TUI Event Projection

Runtime events generated by plugin execution and hook boundaries are captured as durable system events (`MsgType.SystemEvent`) and projected into the terminal user interface (TUI) [packages/agent-core/src/event-bridge/runtime-warning.ts:29-33]() via projections such as `turn-hook-message-projection.ts` [packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-37]().

### Runtime Warning Construction

The `buildRuntimeWarningEvent` function constructs structured warning payloads without injecting them into model history, ensuring users receive visual feedback while LLM context windows remain clean [packages/agent-core/src/event-bridge/runtime-warning.ts:34-62]().

```typescript
export function buildRuntimeWarningEvent(input: RuntimeWarningEventInput): StreamRespEvent {
  const message: AgentMessage = {
    msg_id: input.eventId,
    turn_id: input.turnId,
    timestamp: input.nowMs ?? Date.now(),
    msg_type: MsgType.SystemEvent,
    msg_content: JSON.stringify({
      eventType: RUNTIME_WARNING_EVENT_TYPE,
      message: input.message,
      source: input.source,
      ...(input.category ? { category: input.category } : {}),
      ...(input.code ? { code: input.code } : {}),
      ...(input.pluginName ? { pluginName: input.pluginName } : {}),
      ...(input.hookEvent ? { hookEvent: input.hookEvent } : {}),
    }),
  };
  // ...
}
```

Sources: `packages/agent-core/src/event-bridge/runtime-warning.ts:1-62()`, `packages/tui/src/runtime/stream-events.ts:150-195()`, `packages/tui/src/tui/controller/projection/turn-hook-message-projection.ts:1-50()`

---

# Page: Auth, Configuration and Shared Libraries

# Auth, Configuration and Shared Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/config/src/byok-config.ts](packages/config/src/byok-config.ts)
- [packages/config/src/cu-backend-io.ts](packages/config/src/cu-backend-io.ts)
- [packages/config/src/private-config-file.ts](packages/config/src/private-config-file.ts)
- [packages/config/src/tui-status-line-write.ts](packages/config/src/tui-status-line-write.ts)
- [packages/config/test/config-file-permissions.test.ts](packages/config/test/config-file-permissions.test.ts)
- [packages/config/test/config-update-preservation.test.ts](packages/config/test/config-update-preservation.test.ts)
- [packages/config/test/private-config-file.test.ts](packages/config/test/private-config-file.test.ts)
- [packages/local-runtime/src/config/update.ts](packages/local-runtime/src/config/update.ts)
- [packages/tui/src/runtime/lifecycle.ts](packages/tui/src/runtime/lifecycle.ts)

</details>



This section provides a high-level overview of key cross-cutting packages within the MiniMax monorepo essential for authentication management, configuration resolution, and utility sharing. These foundational packages serve to unify the codebase through common protocols, configuration models, credential handling, and reusable helper libraries. This page links to detailed child pages which thoroughly document each area.

---

## Cross-Cutting Packages Overview

The packages covered here collectively support MiniMax's OAuth-driven authentication and credential lifecycle, unified configuration management, shared utility functions, and protocol type definitions.

- **`oauth-core`** — Implements MiniMax OAuth Core for profile credentials management, including refresh and logout flows [packages/tui/src/runtime/lifecycle.ts:14-22]().
- **`oauth-lease-protocol`** — Defines the protocol for credential leasing, enabling short-lived OAuth token brokering.
- **`mcode-tools-host`** — Acts as a local token lease broker supplying short-term credentials to tool subprocesses, supporting secure delegation [packages/tui/src/runtime/lifecycle.ts:23]().
- **`config`** — Provides layered environment, BYOK, and feature flag configuration resolution, alongside secure file-system operations like `writePrivateConfigFileSync` to enforce private storage (`0o600`) for sensitive payloads [packages/config/src/private-config-file.ts:5-14]().
- **`shared`** — Contains common helpers and utilities utilized across multiple packages to avoid duplication and ensure consistency, such as runtime guards and error classifiers.
- **`protocol`** — Offers strongly typed protocol data structures for runtime events, CLI models, and regional service configuration.

The following diagram maps these packages to their core responsibilities:

```mermaid
graph TB
  OAUTH_CORE["oauth-core"]
  OAUTH_LEASE["oauth-lease-protocol"]
  TOOLS_HOST["mcode-tools-host"]
  CONFIG["config"]
  SHARED["shared"]
  PROTOCOL["protocol"]

  OAUTH_CORE --> OAUTH_LEASE
  OAUTH_LEASE --> TOOLS_HOST
  CONFIG --> PROTOCOL
  SHARED --> CONFIG
  SHARED --> PROTOCOL
```

Sources: `packages/config/src/private-config-file.ts:5-14`, `packages/tui/src/runtime/lifecycle.ts:14-23`

---

## Authentication and Credential Leasing

MiniMax relies on an OAuth Core system (`oauth-core`) managing user profile credentials including refreshing tokens and logout processes securely [packages/tui/src/runtime/lifecycle.ts:14-22](). This is extended by the `oauth-lease-protocol`, a specialized protocol that facilitates ephemeral credential leasing to tool subprocesses without exposing long-term secrets.

The `mcode-tools-host` package implements a local broker service that dispenses these short-lived tokens to lower-trust subprocesses, enabling safer delegation of authenticated tool actions [packages/tui/src/runtime/lifecycle.ts:23]().

This design limits permanent credential exposure and supports secure multi-process interactions within the MiniMax agent environment.

For a detailed technical description of the authentication system and credential leasing, see the child page: [OAuth and Credential Leasing](#7.1).

Sources: `packages/tui/src/runtime/lifecycle.ts:14-23`

---

## Configuration and Shared Utilities

MiniMax’s configuration system (`config`) provides a layered mechanism to resolve environment-specific settings, feature flags, and regional service endpoints. It includes robust file-locking and permission-restricting primitives (such as `PRIVATE_CONFIG_FILE_MODE` set to `0o600`) to guarantee that credential-bearing files remain secure against unauthorized read access [packages/config/src/private-config-file.ts:5-14](). Runtime updaters like `updateLocalConfigFile` govern safe modification of allowed mutable fields [packages/local-runtime/src/config/update.ts:15-30]().

The `shared` package contains cross-package helpers and utilities used throughout the codebase to enforce coding standards, common validations, and reusable logic patterns.

The `protocol` package defines consistent data and event structures for the agent runtime and CLI interfaces, promoting uniformity across multiple runtime layers and tooling components.

For in-depth explanations of configuration layers, shared helpers, and the protocol type system, see the child page: [Configuration and Shared Utilities](#7.2).

Sources: `packages/config/src/private-config-file.ts:5-14`, `packages/local-runtime/src/config/update.ts:15-30`

---

## How These Packages Relate

The authentication packages (`oauth-core`, `oauth-lease-protocol`, and `mcode-tools-host`) focus on securely managing user credentials and token lifecycles across process boundaries. Meanwhile, `config`, `shared`, and `protocol` provide foundational infrastructure and data models that all runtime and tool components consume.

The following diagrams bridge the *Natural Language* concepts users often use — such as "credential refresh" or "configuration flags" — to their concrete *Code Entity Space* representations:

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_CredentialRefresh["CredentialRefresh"]
    NL_TokenLease["TokenLeasing"]
    NL_ConfigFlags["ConfigurationFlags"]
  end

  subgraph "CodeEntitySpace"
    CE_OAuthCore["oauth-core"]
    CE_OAuthLease["oauth-lease-protocol"]
    CE_ToolsHost["mcode-tools-host"]
    CE_Config["config"]
  end

  NL_CredentialRefresh --> CE_OAuthCore
  NL_TokenLease --> CE_OAuthLease
  CE_OAuthLease --> CE_ToolsHost
  NL_ConfigFlags --> CE_Config
```

Sources: `packages/tui/src/runtime/lifecycle.ts:14-23`, `packages/config/src/private-config-file.ts:5-14`

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_RegionalConfig["RegionalServiceConfiguration"]
    NL_HelperFunctions["SharedHelperFunctions"]
  end

  subgraph "CodeEntitySpace"
    CE_Protocol["protocol"]
    CE_Shared["shared"]
  end

  NL_RegionalConfig --> CE_Protocol
  NL_HelperFunctions --> CE_Shared
```

Sources: `packages/config/src/private-config-file.ts:5-14`

---

## Summary

Section 7 serves as the parent layer to explain these six critical cross-package components enabling MiniMax's secure authentication, robust configuration, and shared helper library environments. Their cooperative interaction supports MiniMax’s operational reliability, security posture, and developer efficiency.

- Authentication packages manage OAuth credentials and ephemeral token leasing.
- Configuration packages and protocol types enforce environment correctness and standard data models.
- Shared utilities reduce duplication and standardize common operations.

For detailed architecture, interfaces, and workflows of each package, consult their dedicated child pages:

- [OAuth and Credential Leasing](#7.1)
- [Configuration and Shared Utilities](#7.2)

---

### Sources

- `packages/config/src/private-config-file.ts:5-14`
- `packages/local-runtime/src/config/update.ts:15-30`
- `packages/tui/src/runtime/lifecycle.ts:14-23`
- See individual package source files (`packages/oauth-core/`, `packages/oauth-lease-protocol/`, `packages/mcode-tools-host/`, `packages/config/`, `packages/shared/`, `packages/protocol/`) for full implementation details.

---

# Page: OAuth and Credential Leasing

# OAuth and Credential Leasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [packages/agent-core/src/pi-turn-runner/tools.ts](packages/agent-core/src/pi-turn-runner/tools.ts)
- [packages/agent-modules/context-manager/src/count-tokens-body.ts](packages/agent-modules/context-manager/src/count-tokens-body.ts)
- [packages/agent-tools/src/shared/read-guards.ts](packages/agent-tools/src/shared/read-guards.ts)
- [packages/local-runtime-v2/src/service/model-system/README.md](packages/local-runtime-v2/src/service/model-system/README.md)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts](packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts)
- [packages/tui/src/application/login-gate.ts](packages/tui/src/application/login-gate.ts)
- [packages/tui/test/unit/application-login-gate.test.ts](packages/tui/test/unit/application-login-gate.test.ts)
- [scripts/lib/mcode-tools-artifact.mjs](scripts/lib/mcode-tools-artifact.mjs)

</details>



This page documents the MiniMax OAuth and credential leasing subsystems within the minimax-code monorepo. It covers profile credential management, refresh, and logout mechanics within `oauth-core`, the token lease broker pattern in `mcode-tools-host`, the `oauth-lease-protocol` for IPC token leasing, and Codex OAuth integration and model discovery managed by `packages/local-runtime-v2/src/service/model-system/codex-oauth.ts` [packages/local-runtime-v2/src/service/model-system/README.md:1-86]().

---

## Purpose and Scope

The MiniMax agent requires fine-grained access control to various external services, enforcing security boundaries both in its main process and when spawning subprocess tools. The OAuth Core profile credentials system manages persistent user login data and token refresh logic. Additionally, Codex OAuth support allows users to authenticate via OpenAI Codex OAuth flows, managing session state and persisting credentials in `codex-auth.json`. To enable subprocess tools with access tokens without exposing sensitive long-lived secrets, the system implements a lease broker protocol for on-demand issuance of short-lived tokens.

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:43-55` [packages/local-runtime-v2/src/service/model-system/README.md:43-55]().

---

## 1. MiniMax OAuth Core: Profile Credentials, Refresh, and Logout

The OAuth Core module embodies MiniMax's credential management system. It handles the lifecycle of user profile credentials, supporting login, token refresh, and logout operations compliant with OAuth standards and configured provider profiles.

### Key Concepts and Classes

- **Profile Credentials:** Stored OAuth tokens bound to a user profile within MiniMax, persisted locally in user data directories (`~/.minimax-code`).
- **Refresh Tokens:** Used to acquire new access tokens when existing ones expire, following standard OAuth refresh semantics.
- **Logout:** Revokes stored tokens and clears profile authentication state.

### Implementation Highlights

- OAuth tokens and profile metadata are securely persisted locally with restricted file permissions to prevent leakage.
- The system orchestrates refreshing tokens automatically when needed before invoking external services.
- Logout operations wipe tokens to enforce re-authentication on the next session.

Sources: `packages/config/src/config.ts:1-207` [packages/config/src/config.ts:1-207]().

---

## 2. The `oauth-lease-protocol`: A Short-lived Token Leasing Protocol

Subprocess tools spawned by MiniMax must frequently make authenticated requests but should never receive permanent or refresh tokens. To enforce this:

- MiniMax delegates issuance of **short-lived access tokens** dynamically for tool subprocess use.
- The `oauth-lease-protocol` specifies the secure IPC protocol between the main process **lease broker** and the tool subprocess **lease consumers**.

### Protocol Design

- **Lease Broker:** Runs within `mcode-tools-host`, maintains token caches, and grants token leases on demand.
- **Lease Consumer:** In each subprocess tool, requests short-lived tokens for specific service scopes.
- Tokens are only valid for a limited duration and scope, minimizing risk if leaked.

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:1-42` [packages/local-runtime-v2/src/service/model-system/README.md:1-42]().

---

## 3. `mcode-tools-host`: The Lease Broker Implementation for Tool Subprocesses

The `mcode-tools-host` package implements the local lease broker acting as a trusted authority for token leasing to tool subprocesses.

### Responsibilities

- Maintain an up-to-date pool of refreshed tokens obtained from the OAuth Core credential store.
- Accept lease requests over IPC from subprocess tools.
- Enforce token expiration and scope restrictions per lease issued.
- Relay short-lived tokens securely without exposing refresh tokens or profile secrets.

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:1-42` [packages/local-runtime-v2/src/service/model-system/README.md:1-42]().

---

## 4. Codex OAuth Integration and Model Discovery

The local runtime v2 introduces **Codex OAuth** support, managed via `CodexOAuthManager` (`packages/local-runtime-v2/src/service/model-system/codex-oauth.ts`) and model discovery via `CodexModelDiscoveryClient` (`packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts`) [packages/local-runtime-v2/src/service/model-system/README.md:43-70]().

### Key Classes and Flows

- `CodexOAuthManager`: Manages login states (`hidden`, `disconnected`, `pending`, `connected`, `failed`), supporting `browser` and `device_code` methods [packages/local-runtime-v2/src/service/model-system/codex-oauth.ts:21-43](). Credentials are verified using `AuthStorage` and persisted in `codex-auth.json` [packages/local-runtime-v2/src/service/model-system/README.md:43-51]().
- `CodexModelDiscoveryClient`: Requests model catalogs from `https://chatgpt.com/backend-api/codex/models?client_version=0.200.0` using OAuth access tokens and account IDs [packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts:3-35]().

Diagrammatic mapping between Natural Language concepts and code entities:

```mermaid
sequenceDiagram
  participant UI as "TUI / Settings"
  participant Manager as "CodexOAuthManager"
  participant Storage as "AuthStorage"
  participant Discovery as "CodexModelDiscoveryClient"

  UI->>Manager: "startLogin({ method: 'browser' })"
  Manager->>Storage: "login('openai-codex', callbacks)"
  Storage-->>Manager: "Returns Auth Credentials"
  Manager->>Storage: "Persist to codex-auth.json"
  UI->>Manager: "refreshModels()"
  Manager->>Discovery: "discover(credentials)"
  Discovery-->>Manager: "Parsed LocalCustomProviderConfig"
  Manager-->>UI: "Updated Model Catalog & Status"
```

Sources: `packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts:51-207`, `packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts:1-74`, `packages/local-runtime-v2/src/service/model-system/README.md:43-89` [packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts:51-207]().

---

## 5. Overall Data Flow and Interaction Diagram

Below is a data flow diagram bridging natural language components with code entities to illustrate the interaction between MiniMax Agent processes, lease brokers, Codex OAuth managers, and subprocess tools.

```mermaid
sequenceDiagram
  participant User
  participant MiniMaxAgent as "MiniMaxAgent (OAuthCore / CodexOAuthManager)"
  participant MCodeToolsHost as "mcode-tools-host (Lease Broker)"
  participant ToolSubprocess as "Tool Subprocess (Lease Consumer)"

  User->>MiniMaxAgent: "Login (OAuth / Codex OAuth)"
  MiniMaxAgent->>OAuthCredStore: "Persist tokens (~/.minimax-code or codex-auth.json)"
  MiniMaxAgent->>MCodeToolsHost: "Provide refreshed tokens"

  ToolSubprocess->>MCodeToolsHost: "Request short-lived token (oauth-lease-protocol)"
  MCodeToolsHost-->>ToolSubprocess: "Issue short-lived token lease"
  ToolSubprocess->>ExternalService: "Use leased token for authenticated call"

  User->>MiniMaxAgent: "Logout"
  MiniMaxAgent->>OAuthCredStore: "Clear tokens"
  MiniMaxAgent->>MCodeToolsHost: "Invalidate leases"
```

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:43-89`, `packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts:51-207` [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().

---

## 6. Key Code Entities and Their Roles

```mermaid
graph LR
  OAuthCore["oauth-core\nProfile Credentials, Refresh, Logout"]
  CodexOAuth["CodexOAuthManager\npackages/local-runtime-v2/.../codex-oauth.ts"]
  MCodeLeaseProtocol["oauth-lease-protocol\nToken Lease Message Schemas & IPC"]
  MCodeToolsHost["mcode-tools-host\nLease Broker Implementation"]
  ToolSubprocess["ToolSubprocess\nLease Consumer Client"]

  OAuthCore --> MCodeToolsHost
  CodexOAuth --> MCodeToolsHost
  MCodeToolsHost --> ToolSubprocess
  ToolSubprocess -->|Uses| ExternalAPI["External OAuth Services"]

  subgraph MiniMaxAgentProcess
    OAuthCore
    CodexOAuth
    MCodeToolsHost
  end
```

- `oauth-core`: Manages profile-level persistent credentials.
- `CodexOAuthManager`: Controls Codex OAuth states and credential persistence (`packages/local-runtime-v2/src/service/model-system/codex-oauth.ts`) [packages/local-runtime-v2/src/service/model-system/README.md:43-55]().
- `oauth-lease-protocol`: Defines lease IPC message types and validation logic.
- `mcode-tools-host`: Runs the local token lease broker process, serving stores from `oauth-core`.
- Tool subprocesses import a lease consumer client library implementing `oauth-lease-protocol` to request and receive tokens.

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:43-89`, `packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts:51-207` [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().

---

## 7. Security and Best Practices

- Profile credentials and refresh tokens **must never be passed to tool subprocesses**, only short-lived access tokens via the lease broker.
- Credentials are stored securely in default directories with restricted access (`~/.minimax-code`, `codex-auth.json`).
- Token leases granted to subprocesses are short-lived and scoped to minimize potential impact from leaks.
- Logout operations ensure token revocation and clearance to terminate session access.

Sources: `packages/local-runtime-v2/src/service/model-system/README.md:43-89` [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().

---

## 8. Summary

This section details how MiniMax achieves secure and manageable OAuth authentication by:
- Persisting profile credentials securely in `oauth-core`.
- Managing Codex OAuth login flows and model discovery via `CodexOAuthManager` and `CodexModelDiscoveryClient` [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().
- Issuing ephemeral access tokens on demand to subprocess tools via `mcode-tools-host` and `oauth-lease-protocol`.
- Enforcing strict token scope and lifetime boundaries to minimize credential leakage.

---

# References and Sources

- `packages/local-runtime-v2/src/service/model-system/README.md:1-89`
- `packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts:51-207`
- `packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts:1-74`
- `packages/config/src/config.ts:1-207`
- `packages/local-runtime-v2/src/service/model-system/codex-oauth.ts:1-193`

---

# Page: Configuration and Shared Utilities

# Configuration and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/config/src/byok-config.ts](packages/config/src/byok-config.ts)
- [packages/config/src/config.ts](packages/config/src/config.ts)
- [packages/config/src/cu-backend-io.ts](packages/config/src/cu-backend-io.ts)
- [packages/config/src/minimax-model-catalog.ts](packages/config/src/minimax-model-catalog.ts)
- [packages/config/src/private-config-file.ts](packages/config/src/private-config-file.ts)
- [packages/config/src/tui-config.ts](packages/config/src/tui-config.ts)
- [packages/config/src/tui-status-line-write.ts](packages/config/src/tui-status-line-write.ts)
- [packages/config/test/builtin-model-fallback.test.ts](packages/config/test/builtin-model-fallback.test.ts)
- [packages/config/test/config-file-permissions.test.ts](packages/config/test/config-file-permissions.test.ts)
- [packages/config/test/config-update-preservation.test.ts](packages/config/test/config-update-preservation.test.ts)
- [packages/config/test/private-config-file.test.ts](packages/config/test/private-config-file.test.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service.test.ts](packages/local-runtime-v2/src/service/model-system/management/service.test.ts)
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts](packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts)
- [packages/local-runtime/src/config/update.ts](packages/local-runtime/src/config/update.ts)
- [packages/shared/src/asset-markup/deliver-assets.ts](packages/shared/src/asset-markup/deliver-assets.ts)
- [packages/tui/src/runtime/lifecycle.ts](packages/tui/src/runtime/lifecycle.ts)
- [packages/tui/src/tui/app-composition.ts](packages/tui/src/tui/app-composition.ts)
- [packages/tui/src/tui/launcher.ts](packages/tui/src/tui/launcher.ts)
- [packages/tui/src/tui/platform/terminal-title.ts](packages/tui/src/tui/platform/terminal-title.ts)
- [packages/tui/src/tui/shell/status-line-config.ts](packages/tui/src/tui/shell/status-line-config.ts)
- [packages/tui/src/types/tui-app.ts](packages/tui/src/types/tui-app.ts)
- [packages/tui/test/unit/host-tui-settings.test.ts](packages/tui/test/unit/host-tui-settings.test.ts)
- [packages/tui/test/unit/tui-assistant-content.test.ts](packages/tui/test/unit/tui-assistant-content.test.ts)
- [packages/tui/test/unit/tui-provider-onboarding.test.ts](packages/tui/test/unit/tui-provider-onboarding.test.ts)
- [test/byok.test.mjs](test/byok.test.mjs)

</details>



This page documents the implementation and detailed behaviors of core configuration resolution layers, TUI presentation settings, builtin model catalogs, shared helper utilities, and protocol data structures. It covers the primary packages under `packages/config`, `packages/shared`, and `packages/protocol`, which provide cross-cutting capabilities used throughout the MiniMax agent and runtime layers.

---

## 1. Configuration Resolution Layers (`packages/config`)

### Overview

The configuration subsystem manages multi-layer configuration resolution, merging settings from hardcoded defaults, user overrides, environment variables, and runtime parameters. This enables flexible configuration of agent behavior, tool access, and service endpoints via `packages/config/src/config.ts` [packages/config/src/config.ts:1-150]().

### Key Components and Data Flow

- **Configuration Sources**: Configuration derives from layered origins, including hardcoded defaults defined in `packages/config/src/config.ts` [packages/config/src/config.ts:1-150](), user or environment-specific overrides, and runtime context parameters.
- **Runtime Environment Helpers**: The module exports environment detection utilities such as `getRuntimeRegion()`, `getRuntimeBuildEnv()`, and managed state checkers to determine whether the agent operates under managed production/staging environments or local developer modes [packages/config/src/config.ts:151-190]().
- **Private Configuration Management**: Config files are secured and restricted via `restrictConfigFileSync` and `writePrivateConfigFileSync` to protect tokens and user settings [packages/config/src/config.ts:57-59]().

### Diagram: Natural Language Space to Code Entity Space for Configuration

```mermaid
graph TD
    NLC1["Natural Language: Region and Build Environment Resolution"] --> CE1["Code Entity: getRuntimeRegion() & getRuntimeBuildEnv() in packages/config/src/config.ts"]
    NLC2["Natural Language: Managed Runtime Mode Detection"] --> CE2["Code Entity: isLegacyRuntimeEnvAllowed() in packages/config/src/config.ts"]
    NLC3["Natural Language: Private File Permissions Enforcement"] --> CE3["Code Entity: restrictConfigFileSync() & writePrivateConfigFileSync() in packages/config/src/private-config-file.ts"]

    CE1 --> MERGE["Merged Runtime Config"]
    CE2 --> MERGE
    CE3 --> MERGE
```

Sources:  
- `packages/config/src/config.ts:1-190`  
- `packages/config/src/private-config-file.ts:1-50`  

---

## 2. TUI Configuration Subsystem (`tui-config.ts`)

### Overview

The `packages/config/src/tui-config.ts` module manages user interface preferences parsed from `config.yaml` under the `tui:` block [packages/config/src/tui-config.ts:32-60](). It defines the schema and parsing rules for terminal presentation elements.

### Key Types and Functions

- `TuiConfig`: Defines user preferences for `terminalTitle`, `notifications`, `showTips`, `programStatus`, `statusLine`, and `customStatusLine` [packages/config/src/tui-config.ts:32-60]().
- `TuiCustomStatusLineConfig`: Configures opt-in external custom command execution on the status line, specifying parameters like `command`, `display` (`inline` | `block`), `position`, `colorMode`, `maxLines`, `timeoutMs`, and `intervalSeconds` [packages/config/src/tui-config.ts:9-30]().
- `parseTuiConfig(raw)`: Validates and extracts `TuiConfig` from raw configuration objects, sanitizing item arrays and ensuring malformed blocks fall back safely to defaults [packages/config/src/tui-config.ts:71-120]().

Sources:  
- `packages/config/src/tui-config.ts:1-150`  

---

## 3. Builtin Model Catalog and Fallback (`minimax-model-catalog.ts`)

### Overview

When no remote model snapshot is cached or synced on disk, the configuration subsystem seeds a hardcoded set of default models and capabilities via `packages/config/src/minimax-model-catalog.ts` [packages/config/src/minimax-model-catalog.ts:1-84]().

### Key Entities

- `MINIMAX_FIRST_RUN_DEFAULT_MODEL_ID`: Configured as `'MiniMax-M3.1-Flash'` for first-run bootstrapping [packages/config/src/minimax-model-catalog.ts:5-10]().
- `MINIMAX_MODELS`: A dictionary of `ModelConfig` entries covering models such as `MiniMax-M4`, `MiniMax-M3`, and `MiniMax-M3.1-Flash`, detailing context limits, reasoning settings, modality support, and file API capabilities [packages/config/src/minimax-model-catalog.ts:21-84]().

### Diagram: Natural Language Space to Code Entity Space for Model Catalog

```mermaid
graph TD
    NLC1["Natural Language: First-Run Default Model ID"] --> CE1["Code Entity: MINIMAX_FIRST_RUN_DEFAULT_MODEL_ID in packages/config/src/minimax-model-catalog.ts"]
    NLC2["Natural Language: Default Model Definitions & Modalities"] --> CE2["Code Entity: MINIMAX_MODELS in packages/config/src/minimax-model-catalog.ts"]
    NLC3["Natural Language: Builtin Model Fallback Testing"] --> CE3["Code Entity: resolveModelAvailability() in packages/config/src/model-availability.ts"]

    CE1 --> REG["Resolved Model Catalog"]
    CE2 --> REG
    CE3 --> REG
```

Sources:  
- `packages/config/src/minimax-model-catalog.ts:1-84`  
- `packages/config/test/builtin-model-fallback.test.ts:33-100`  

---

## 4. Shared Helper Utilities (`packages/shared`)

### Overview

The shared package provides general utility functions and types consumed across the codebase, including error classification, normalization, and validation logic.

### LLM Error Classification (`llm-error-classifier.ts`)

`packages/shared/src/llm-error-classifier.ts` serves as the single source of truth for categorizing LLM request rejections, rate limits, timeouts, and network failures.

- **Error Reasons (`LLM_ERROR_REASONS`)**: Defines bounded metric error strings like `'abort'`, `'timeout'`, `'rate_limited'`, `'tpm_rate_limited'`, `'usage_limit'`, `'auth'`, `'server_error'`, and `'network'` [packages/shared/src/llm-error-classifier.ts:21-38]().
- **Signal Recognition**: Provides predicates like `isLLMProviderRefusalMessage()` and `isLLMIncompleteStreamMessage()` to distinguish safety refusals from transport dropouts [packages/shared/src/llm-error-classifier.ts:78-94]().

Sources:  
- `packages/shared/src/llm-error-classifier.ts:1-1249`  

---

## 5. Protocol Data Structures (`packages/protocol`)

### Overview

This package defines core protocol types and schemas shared between `agent-core`, local runtimes, and external consumers, ensuring consistent event streaming and inter-layer communication.

### Principal Protocol Families

1. **Agent Messages**: Wire format representing agent messages and message chunks streamed over Server-Sent Events (SSE).
2. **Agent Events**: In-process event model tracking stepwise progress during agent turns.
3. **Runtime Events**: Canonical wire format re-exported from `@mavis/protocol` for runtime event streaming and UI bridging.

Sources:  
- `packages/agent-core/src/protocol/index.ts:1-17`  

---

# References

- `packages/config/src/config.ts`  
- `packages/config/src/tui-config.ts`  
- `packages/config/src/minimax-model-catalog.ts`  
- `packages/config/test/builtin-model-fallback.test.ts`  
- `packages/shared/src/llm-error-classifier.ts`  
- `packages/agent-core/src/protocol/index.ts`

---

# Page: Build, Test and Release Engineering

# Build, Test and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/testing-workflow/SKILL.md](.agents/skills/testing-workflow/SKILL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/build.mjs](scripts/build.mjs)
- [scripts/lib/cli-release.mjs](scripts/lib/cli-release.mjs)
- [scripts/package-cli-release.mjs](scripts/package-cli-release.mjs)
- [scripts/publish-cli-release.mjs](scripts/publish-cli-release.mjs)
- [scripts/run-vitest-suite.mjs](scripts/run-vitest-suite.mjs)
- [scripts/verify.mjs](scripts/verify.mjs)
- [test/offline-environment.mjs](test/offline-environment.mjs)
- [test/smoke.test.mjs](test/smoke.test.mjs)
- [test/source-sync.test.mjs](test/source-sync.test.mjs)

</details>



## Purpose and Scope

This section provides a high-level overview of the engineering processes, tooling scripts, and pipelines involved in building, testing, verifying, and releasing the MiniMax AI codebase (`minimax-code`). It covers package-level build orchestration via `scripts/build.mjs` [scripts/build.mjs:1-178](), multi-platform verification profiles coordinated by `scripts/verify.mjs` [scripts/verify.mjs:21-82](), continuous integration workflows, and release publication protocols including CLI tarball packaging [scripts/package-cli-release.mjs:74-108]() and publication scripts [scripts/publish-cli-release.mjs:30-57]().

As a parent page, this overview outlines key sub-topics and links to dedicated child pages for deep technical details.

---

## 8.1 Build Scripts and Source Inventory

The build engineering workflow is driven by script entries defined in `package.json` [CONTRIBUTING.md:37-40]() and executed via Node.js runtime scripts. Core tasks include bundling workspace modules with `esbuild`, verifying license hashes, ensuring standalone package boundaries, and managing public source inventories.

- `scripts/build.mjs`: Main build script handling bundling of `packages/tui`, workers, and runtime assets into `dist/` [scripts/build.mjs:78-115]().
- `scripts/source-inventory.mjs`: Scans repository file trees, verifies workspace dependencies, and ensures integrity of native runtime helpers.
- `scripts/package-cli-release.mjs`: Assembles release archives and metadata manifests [scripts/package-cli-release.mjs:74-108]().

For detailed information on build scripts, path generation, and source inventory rules, see [Build Scripts and Source Inventory](#8.1).

Diagram: Build & Inventory Code Entities
```mermaid
flowchart TD
    subgraph BuildCode["Build & Inventory Code Entities"]
        A["scripts/build.mjs"] -->|bundles| B["dist/cli.js"]
        C["scripts/source-inventory.mjs"] -->|scans| D["release/public-source.json"]
        E["scripts/package-cli-release.mjs"] -->|packages| F["minimax-code-<version>.tar.gz"]
    end
```
Sources: [scripts/build.mjs:78-115](), [scripts/package-cli-release.mjs:74-108]()

---

## 8.2 Testing and Verification

Testing is structured around modular Vitest test suites configured in `test/vitest-suites.json` and cross-platform verification profiles managed by `scripts/verify.mjs` [scripts/verify.mjs:21-82](). The test runner `scripts/run-vitest-suite.mjs` handles deterministic environment configuration (such as pinning locales and adjusting temporary paths for Windows I/O safety) [scripts/run-vitest-suite.mjs:11-44]().

- `scripts/verify.mjs`: Coordinates verification profiles (`full`, `platform`, `windows`, `docs`, `archive`, `package`) [scripts/verify.mjs:21-28]() and saves structured JSON reports [scripts/verify.mjs:144-174]().
- Platform-specific test suites validate capabilities, headless contracts, BYOK behavior, and Windows volume preflights (`scripts/check-windows-source-location.mjs`) [test/source-sync.test.mjs:26-50]().

For a deep dive into test suites, verification profiles, and platform-specific runner behaviors, see [Testing and Verification](#8.2).

Diagram: Verification & Testing Code Entities
```mermaid
flowchart TD
    subgraph VerifyCode["Verification Code Entities"]
        G["scripts/verify.mjs"] -->|dispatches| H["scripts/run-vitest-suite.mjs"]
        H -->|executes| I["test/vitest-suites.json"]
        J["scripts/check-windows-source-location.mjs"] -->|validates| K["test/source-sync.test.mjs"]
    end
```
Sources: [scripts/verify.mjs:21-82](), [scripts/run-vitest-suite.mjs:11-44](), [test/source-sync.test.mjs:26-50]()

---

## 8.3 CI/CD Workflows

Continuous integration workflows are managed via GitHub Actions to automate build verification, linting, security scanning, and package publishing. 

- Workflows enforce pull request checks, dependency scanning via Dependabot, and secret detection using Gitleaks [CONTRIBUTING.md:41-50]().
- Specialized pipelines handle cross-platform testing, Node compatibility matrices across supported major versions, and release candidate packaging without requiring local repository state history.

For technical details on workflow configuration, triggers, and job matrices, see [CI/CD Workflows](#8.3).

Sources: [CONTRIBUTING.md:41-50]()

---

## 8.4 Release and Audit Process

Releasing software components—such as the CLI product and Python SDK packages—follows strict publication rules, version verification tags (`scripts/lib/cli-release.mjs`) [scripts/lib/cli-release.mjs:4-20](), and automated publishing scripts (`scripts/publish-cli-release.mjs`) [scripts/publish-cli-release.mjs:30-57]().

- CLI releases execute `packageCliRelease` to bundle artifacts and generate checksums [scripts/package-cli-release.mjs:74-108](), followed by `validateReleaseReports` and GitHub Release drafts via `scripts/publish-cli-release.mjs` [scripts/publish-cli-release.mjs:9-57]().
- Python SDK releases leverage trusted publishing workflows without storing API tokens in repository secrets.

For complete instructions on release lifecycles, maintainer duties, audit steps, and publishing flows, see [Release and Audit Process](#8.4).

Diagram: Release & Publishing Code Entities
```mermaid
flowchart TD
    subgraph ReleaseCode["Release Code Entities"]
        L["scripts/package-cli-release.mjs"] -->|invokes| M["packageCliRelease"]
        M -->|produces| N["minimax-code-<version>.tar.gz"]
        N -->|validated by| O["scripts/publish-cli-release.mjs"]
        O -->|calls| P["validateReleaseReports"]
    end
```
Sources: [scripts/lib/cli-release.mjs:4-20](), [scripts/package-cli-release.mjs:74-108](), [scripts/publish-cli-release.mjs:9-57]()

---

## Summary

The `minimax-code` engineering system integrates modular build scripts, deterministic test dispatchers, robust CI verification pipelines, and secure release workflows.

For detailed documentation, consult the child pages:
- [Build Scripts and Source Inventory](#8.1)
- [Testing and Verification](#8.2)
- [CI/CD Workflows](#8.3)
- [Release and Audit Process](#8.4)

Sources:
- [scripts/build.mjs:78-115]()
- [scripts/verify.mjs:21-82]()
- [scripts/run-vitest-suite.mjs:11-44]()
- [test/source-sync.test.mjs:26-50]()
- [CONTRIBUTING.md:41-50]()
- [scripts/lib/cli-release.mjs:4-20]()
- [scripts/package-cli-release.mjs:74-108]()
- [scripts/publish-cli-release.mjs:9-57]()

---

# Page: Build Scripts and Source Inventory

# Build Scripts and Source Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [release/public-source.json](release/public-source.json)
- [scripts/build.mjs](scripts/build.mjs)
- [scripts/lib/cli-release.mjs](scripts/lib/cli-release.mjs)
- [scripts/package-cli-release.mjs](scripts/package-cli-release.mjs)
- [scripts/publish-cli-release.mjs](scripts/publish-cli-release.mjs)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



## Purpose and Scope

This section documents the build-related scripts, path generation utilities, boundary validators, dependency license audits, and source inventory tooling that support the MiniMax AI `minimax-code` monorepo development, verification, and release pipelines. These tools orchestrate compilation via `scripts/build.mjs`, maintain strict source and standalone package boundaries, generate TypeScript path configurations, verify public source inventories against `release/public-source.json`, and process release artifacts.

Sources: `package.json:11-36`(), `scripts/build.mjs:1-179`(), `scripts/source-inventory.mjs:1-151`()

---

## Build Orchestration and Bundling (`scripts/build.mjs`)

The primary build entry point is defined as `node scripts/build.mjs` in root `package.json` [package.json:12](). It drives modular bundling via `esbuild` [scripts/build.mjs:1-76]().

The build engine uses a custom esbuild plugin named `standalone-workspace-sources` [scripts/build.mjs:40-76]() to resolve monorepo workspace imports directly to their TypeScript source files (`./src/index.ts`) based on each package's `package.json` `exports` and `types` fields [scripts/build.mjs:43-74]().

```mermaid
graph TD
  RootPkg["package.json"] -->|Invokes| BuildScript["scripts/build.mjs"]
  BuildScript -->|Configures| EsbuildCompiler["esbuild.build"]
  EsbuildCompiler -->|Resolves workspace packages via| SourcePlugin["standalone-workspace-sources plugin"]
  SourcePlugin -->|Maps imports to| WorkspaceSrc["packages/*/src/index.ts"]
  BuildScript -->|Copies assets via| CopyAssets["copyLocalRuntimeAssets()"]

  style RootPkg fill:none,stroke:#333,stroke-width:1px
  style BuildScript fill:none,stroke:#333,stroke-width:1px
  style EsbuildCompiler fill:none,stroke:#333,stroke-width:1px
  style SourcePlugin fill:none,stroke:#333,stroke-width:1px
  style WorkspaceSrc fill:none,stroke:#333,stroke-width:1px
  style CopyAssets fill:none,stroke:#333,stroke-width:1px
```

Sources: `scripts/build.mjs:1-179`(), `package.json:11-12`()

---

## Source Inventory and Validation (`scripts/source-inventory.mjs`)

The script `scripts/source-inventory.mjs` enforces the integrity of the public distribution by cross-checking all workspace files against `release/public-source.json` [scripts/source-inventory.mjs:1-150](). It executes several validation checks:
- Recursively gathers repository files via `filesIn(directory)` while ignoring build artifacts, caches, and hidden directories [scripts/source-inventory.mjs:30-41]().
- Validates the root `LICENSE` file against the SHA-256 hash of the reviewed MIT text with MiniMax Code attribution [scripts/source-inventory.mjs:46-55]().
- Scans file contents against internal text policies and credential regular expressions [scripts/source-inventory.mjs:63-68]().
- Inspects workspace package manifests to ensure open-source license compliance, valid workspace dependency links, and export target mapping [scripts/source-inventory.mjs:69-103]().
- Verifies native helper binary integrity under `third_party/sandbox-runtime/native-integrity.json` using SHA-256 hashing [scripts/source-inventory.mjs:104-116]().
- Invokes `validatePluginContract(root)` from `tools/plugins/validate-plugin.mjs` to validate the public plugin contract [scripts/source-inventory.mjs:118-125]().

```mermaid
flowchart TD
  CheckSource["scripts/source-inventory.mjs"] -->|Gathers files via| FilesIn["filesIn(directory)"]
  FilesIn -->|Compares against| PublicManifest["release/public-source.json"]
  CheckSource -->|Validates root license| LicenseCheck["LICENSE SHA-256 Hash Verification"]
  CheckSource -->|Scans text patterns| TextPolicy["internalSourceReference & embeddedCredential"]
  CheckSource -->|Validates manifests| PkgInspect["package.json exports & workspace links"]
  CheckSource -->|Verifies helpers| NativeCheck["native-integrity.json SHA-256"]
  CheckSource -->|Validates plugins| PluginVal["validatePluginContract()"]

  style CheckSource fill:none,stroke:#333,stroke-width:1px
  style FilesIn fill:none,stroke:#333,stroke-width:1px
  style PublicManifest fill:none,stroke:#333,stroke-width:1px
  style LicenseCheck fill:none,stroke:#333,stroke-width:1px
  style TextPolicy fill:none,stroke:#333,stroke-width:1px
  style PkgInspect fill:none,stroke:#333,stroke-width:1px
  style NativeCheck fill:none,stroke:#333,stroke-width:1px
  style PluginVal fill:none,stroke:#333,stroke-width:1px
```

Sources: `scripts/source-inventory.mjs:1-151`(), `release/public-source.json:1-158`()

---

## TypeScript Path Generation and Standalone Typechecking

Path mapping and typechecking across monorepo packages are managed by scripts defined in `package.json` [package.json:20-23](). 
- `scripts/gen-tsconfig-paths.mjs` is executed via `check:tsconfig` or `gen:tsconfig` to dynamically resolve and update TypeScript compiler paths.
- Standalone static analysis is driven by `tsc -p tsconfig.standalone.json` [package.json:23](), ensuring all internal package references resolve correctly without requiring manual path edits.

Sources: `package.json:20-23`(), `tsconfig.standalone.json:1-180`()

---

## Source Synchronization and Preparation

Scripts such as `prepare-source-sync` (and associated test suites in `test/source-sync.test.mjs`) handle the extraction, preparation, and synchronization of public source releases [package.json:33](). These utilities ensure that internal source code is correctly filtered and prepared before packaging or publishing distribution candidates.

Sources: `package.json:33`(), `test/vitest-suites.json:1-104`()

---

## Dependency Licensing

Third-party package licenses and version records are audited and inventoried to comply with distribution policies [release/dependency-licenses.json:1-220](). The resulting generated inventory lists all dependencies, resolved versions, and license types.

Sources: `release/dependency-licenses.json:1-220`()

---

## Bridging Natural Language Concepts to Code Entities

### Diagram 1: Conceptual Build Operations to Code Functions

```mermaid
graph TB
  "Build Orchestration" -->|"scripts/build.mjs"| BuildFn["build()"]
  "TypeScript Path Generation" -->|"scripts/gen-tsconfig-paths.mjs"| PathGen["gen-tsconfig-paths.mjs"]
  "Source Inventory Audit" -->|"scripts/source-inventory.mjs"| SourceInv["filesIn(root)"]
  "Standalone Typecheck" -->|"tsconfig.standalone.json"| TypeCheck["tsc -p tsconfig.standalone.json"]
  "Plugin Contract Validation" -->|"tools/plugins/validate-plugin.mjs"| PluginVal["validatePluginContract()"]

  style BuildFn fill:none,stroke:#333,stroke-width:1px
  style PathGen fill:none,stroke:#333,stroke-width:1px
  style SourceInv fill:none,stroke:#333,stroke-width:1px
  style TypeCheck fill:none,stroke:#333,stroke-width:1px
  style PluginVal fill:none,stroke:#333,stroke-width:1px
```

Sources: `package.json:11-36`(), `scripts/build.mjs:1-179`(), `scripts/source-inventory.mjs:1-151`()

---

### Diagram 2: Source Inventory Validation Flow

```mermaid
sequenceDiagram
  participant Runner as scripts/source-inventory.mjs
  participant FS as File System
  participant Json as release/public-source.json
  participant Validator as tools/plugins/validate-plugin.mjs

  Runner->>FS: filesIn(root)
  Runner->>Json: Read inventory manifest
  Runner->>Runner: Check license hash & internal text policies
  Runner->>Validator: validatePluginContract(root)
  Validator-->>Runner: Return validation issues
  Runner->>Runner: Verify native helper SHA-256 hashes
  Runner-->>FS: Pass validation or throw Error
```

Sources: `scripts/source-inventory.mjs:1-151`(), `release/public-source.json:1-158`()

---

# Page: Testing and Verification

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/testing-workflow/SKILL.md](.agents/skills/testing-workflow/SKILL.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/performance-ci.md](docs/performance-ci.md)
- [packages/tui/src/update/application.ts](packages/tui/src/update/application.ts)
- [packages/tui/src/update/install-source.ts](packages/tui/src/update/install-source.ts)
- [packages/tui/src/update/prefix-update.ts](packages/tui/src/update/prefix-update.ts)
- [packages/tui/src/update/versioned-prefix.ts](packages/tui/src/update/versioned-prefix.ts)
- [packages/tui/test/unit/update-application.test.ts](packages/tui/test/unit/update-application.test.ts)
- [packages/tui/test/unit/update-runtime.test.ts](packages/tui/test/unit/update-runtime.test.ts)
- [packages/tui/test/unit/wsl-attachment-paths.test.ts](packages/tui/test/unit/wsl-attachment-paths.test.ts)
- [scripts/check-windows-source-location.mjs](scripts/check-windows-source-location.mjs)
- [scripts/perf/config.json](scripts/perf/config.json)
- [scripts/perf/driver.ts](scripts/perf/driver.ts)
- [scripts/perf/report.mjs](scripts/perf/report.mjs)
- [scripts/perf/run.mjs](scripts/perf/run.mjs)
- [scripts/run-vitest-suite.mjs](scripts/run-vitest-suite.mjs)
- [scripts/verify.mjs](scripts/verify.mjs)
- [test/offline-environment.mjs](test/offline-environment.mjs)
- [test/smoke.test.mjs](test/smoke.test.mjs)
- [test/source-sync.test.mjs](test/source-sync.test.mjs)
- [test/windows-contract.test.mjs](test/windows-contract.test.mjs)

</details>



## Purpose and Scope

This page details the testing and verification infrastructure, test suite manifests, verification profiles, test runners, platform contracts, and release verification scripts within the MiniMax codebase (`minimax-code`). It covers how Vitest suites are organized (`test/vitest-suites.json`), how test execution is orchestrated (`scripts/run-vitest-suite.mjs`), the centralized verification pipeline (`scripts/verify.mjs`) with its operational profiles, platform-specific preflight checks like the Windows NTFS volume contract (`scripts/check-windows-source-location.mjs`), and smoke/performance testing workflows.

---

## Vitest Test Suites and Manifest (`test/vitest-suites.json`)

The repository organizes its extensive unit and integration tests into groups within a centralized manifest file, `test/vitest-suites.json`. Rather than defining test groups inside package configurations or Vitest settings, `vitest.oss.config.mjs` reads this manifest to include every group, while scripts execute specific subsets.

The manifest categorizes test files into distinct verification groups:
- **`windows`**: Platform-specific tests such as `test/windows-contract.test.mjs` [test/windows-contract.test.mjs:1-21]().
- **`capability`**: A comprehensive suite covering security, permission policies, runtime behaviors, MCP integration, model catalogs, and TUI features [.agents/skills/testing-workflow/SKILL.md:25-40]().

Sources: `test/vitest-suites.json:1-104`, `test/windows-contract.test.mjs:1-22`, `.agents/skills/testing-workflow/SKILL.md:25-40`

---

## Scripted Test Execution (`scripts/run-vitest-suite.mjs`)

The `scripts/run-vitest-suite.mjs` script provides a controlled entry point for running individual test suite groups defined in the manifest. 

Key responsibilities and behaviors of the runner include:
- Resolving suite files via `suiteFiles(repositoryRoot, name)` [scripts/run-vitest-suite.mjs:1-11]().
- Locating and executing the Vitest CLI programmatically against `vitest.oss.config.mjs` [scripts/run-vitest-suite.mjs:12-36]().
- **Environment Normalization**: Pinning locale environment variables (`LANG`, `LANGUAGE`, `LC_ALL`, `LC_MESSAGES`) to `C` to ensure deterministic formatting and localized rendering tests across developer workstations and CI runners [scripts/run-vitest-suite.mjs:18-26]().
- **Windows Temp & Worker Adjustments**: Normalizing `TEMP`/`TMP` paths on `win32` to bypass 8.3 alias issues and restricting concurrent workers (`--maxWorkers 1`) on Windows to prevent SQLite database and file system I/O contention [scripts/run-vitest-suite.mjs:27-40]().

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    A["TestExecutionOrchestration"]
    B["LocaleDeterminismPolicy"]
  end

  subgraph "CodeEntitySpace"
    C["test/vitest-suites.json"]
    D["scripts/run-vitest-suite.mjs"]
    E["vitest.oss.config.mjs"]
    F["suiteFiles"]
  end

  A --> D
  C --> F
  F --> D
  D --> E
  B --> D
```

Sources: `scripts/run-vitest-suite.mjs:1-47`, `test/vitest-suites.json:1-10`

---

## Verification Profiles and Pipeline (`scripts/verify.mjs`)

The repository single-defines its full verification pipeline in `scripts/verify.mjs`, ensuring that local runs (`pnpm verify`) execute the exact same gates in the same order as GitHub Actions CI [scripts/verify.mjs:1-20](). 

### Verification Profiles
The script accepts a `--profile` option supporting several targets [scripts/verify.mjs:21-33]():
- **`full`**: Runs the complete gate sequence including `check:source`, `check:tsconfig`, source export preview, `test:release-tools`, `lint:tui`, `typecheck`, `build`, `check:standalone`, `test:artifact`, `test:capabilities`, `typecheck:code-sdk`, `test:code-sdk`, `test:status-contract`, `test:smoke`, `test:byok`, `test:policy`, and `test:sandbox` [scripts/verify.mjs:40-82]().
- **`platform`**: Omits duplicate TypeScript compiler checks while executing cross-platform validation [CONTRIBUTING.md:41-42]().
- **`windows`**: Restricted to `win32` hosts; checks source inventory, release tooling, build boundaries, artifacts, and Windows-specific tests [CONTRIBUTING.md:41-42](), [scripts/verify.mjs:30-31]().
- **`docs`**: Used when only documentation or markdown paths change; verifies source inventory, exports committed source, and tests release tooling while skipping platform builds [CONTRIBUTING.md:48]().
- **`archive`**: Validates an already exported archive without requiring git workspace checks [scripts/verify.mjs:89-90]().
- **`package`**: Authenticates an npm release archive, installs it into a temporary npm prefix, and exercises its launcher, native dependencies, and offline smoke/BYOK suites [CONTRIBUTING.md:36](), [scripts/verify.mjs:32-33]().

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    A["VerificationPipelineExecution"]
    B["PlatformConditionalGating"]
  end

  subgraph "CodeEntitySpace"
    C["scripts/verify.mjs"]
    D["skipReason"]
    E["runScript"]
    F["verification.json"]
  end

  A --> C
  C --> D
  D --> E
  C --> F
  B --> D
```

Sources: `scripts/verify.mjs:1-174`, `CONTRIBUTING.md:36-48`

---

## Windows Contract and Source-Sync Verification (`scripts/check-windows-source-location.mjs`)

Because pnpm workspace links rely heavily on NTFS junctions, Windows source checkouts must reside on local NTFS fixed drives. Network shares, FAT32, exFAT, and ReFS volumes are unsupported [scripts/check-windows-source-location.mjs:5-7](). 

The preflight check is implemented in `checkWindowsSourceLocation` [scripts/check-windows-source-location.mjs:18-76]() and tested in `test/windows-contract.test.mjs` [test/windows-contract.test.mjs:8-21]() and `test/source-sync.test.mjs` [test/source-sync.test.mjs:26-50]().

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    A["WindowsSourcePreflightRequirements"]
  end

  subgraph "CodeEntitySpace"
    B["checkWindowsSourceLocation"]
    C["runWindowsSourceLocationCheck"]
    D["Win32_LogicalDiskCimQuery"]
    E["windowsContractTest"]
  end

  A --> B
  B --> C
  C --> D
  B --> E
```

### Preflight Implementation Details
- **Drive Letter Validation**: Ensures the checkout root path starts with a valid drive-letter path and is not a UNC path [scripts/check-windows-source-location.mjs:26-30]().
- **CIM Query**: Executes `powershell.exe` querying `Win32_LogicalDisk` for `DeviceID`, `DriveType`, and `FileSystem` using structured JSON output (`ConvertTo-Json -Compress`) to avoid localized string parsing bugs in `fsutil` [scripts/check-windows-source-location.mjs:33-51]().
- **Validation Rules**: Asserts that `DriveType === 3` (local fixed drive) and `FileSystem.toUpperCase() === 'NTFS'` [scripts/check-windows-source-location.mjs:67-73]().

Sources: `scripts/check-windows-source-location.mjs:1-95`, `test/windows-contract.test.mjs:8-21`, `test/source-sync.test.mjs:26-50`

---

## Smoke, BYOK, and Performance Scenarios

In addition to unit and capability suites, the verification framework incorporates rigorous smoke testing and performance scenario reporting:

- **CLI Smoke Tests (`test/smoke.test.mjs`)**: Exercises command help, version strings, isolated config loading, data directory independence, and offline proxy isolation [test/smoke.test.mjs:53-180](). It configures isolated temporary data directories and network audit logs to guarantee zero unexpected outbound requests during offline runs [test/smoke.test.mjs:24-52]().
- **Performance Evaluation (`scripts/perf/report.mjs`)**: Manages performance regression detection, scenario selection, run comparison, and median calculation [test/source-sync.test.mjs:22](). Changes affecting token processing, history management, storage, streaming, or tool execution require the `perf:full` label to trigger full performance validation workflows [.agents/skills/testing-workflow/SKILL.md:73-82]().

Sources: `test/smoke.test.mjs:1-180`, `test/source-sync.test.mjs:22`, `.agents/skills/testing-workflow/SKILL.md:73-82`

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/compatibility.yml](.github/workflows/compatibility.yml)
- [.github/workflows/source-candidate.yml](.github/workflows/source-candidate.yml)
- [.github/workflows/sync-issue-to-feishu.yml](.github/workflows/sync-issue-to-feishu.yml)
- [packages/code-acp/README.md](packages/code-acp/README.md)
- [packages/code-acp/acp.js](packages/code-acp/acp.js)
- [packages/code-acp/package.json](packages/code-acp/package.json)
- [packages/local-runtime/src/skills/seed-builtin.ts](packages/local-runtime/src/skills/seed-builtin.ts)
- [packages/local-runtime/test/unit/seed-builtin-shared-dir.test.ts](packages/local-runtime/test/unit/seed-builtin-shared-dir.test.ts)
- [scripts/source-candidate.mjs](scripts/source-candidate.mjs)

</details>



This section documents the continuous integration and continuous delivery (CI/CD) workflows configured for the MiniMax Code (`minimax-code`) repository using GitHub Actions. It covers implementation details for core source verification, CLI releases, Python SDK continuous integration and releases, cross-platform compatibility testing, security auditing with Gitleaks, source candidate validation, and supporting automation.

---

## 1. Purpose and Scope

The MiniMax Code repository employs a robust CI/CD pipeline across monorepo packages, CLI binaries, and SDKs. Its primary objectives include:

- Automated building, verification, and testing across multiple operating systems (Ubuntu, macOS, Windows) and Node.js versions [.github/workflows/cli-release.yml:88-90]().
- Programmatic SDK testing and secure publishing via Trusted Publishing on PyPI [.github/workflows/python-sdk-release.yml:1-120]().
- Security scanning of source history, working directories, and release artifacts for sensitive credentials using Gitleaks [.github/workflows/cli-release.yml:59-66]().
- Cross-platform release verification via `scripts/verify.mjs` and package integration tests [.github/workflows/cli-release.yml:62-105]().

Sources: [.github/workflows/cli-release.yml:1-169](), [.github/workflows/python-sdk.yml:1-47](), [.github/workflows/python-sdk-release.yml:1-139]()

---

## 2. GitHub Actions Workflows Overview

The CI/CD suite comprises several dedicated workflow definitions under `.github/workflows/`:

| Workflow | Trigger(s) | Purpose |
| --- | --- | --- |
| **ci.yml** | `push` to `main`, PRs, manual | Core source verification, linting, monorepo tests |
| **cli-release.yml** | `push` tags (`v*`), PRs, manual | CLI build, cross-platform verification, and npm/GitHub release packaging [.github/workflows/cli-release.yml:1-188]() |
| **python-sdk.yml** | `push` to `main`, PRs | Python SDK matrix testing across OS/Python versions [.github/workflows/python-sdk.yml:1-47]() |
| **python-sdk-release.yml** | `push` tags (`code-sdk-python-v*`), manual | Python SDK verification, PyPI distribution build, and Trusted Publishing [.github/workflows/python-sdk-release.yml:1-139]() |
| **compatibility.yml** | Weekly cron, manual | Extended Node.js and OS compatibility testing [.github/workflows/compatibility.yml:1-43]() |
| **security.yml** | `push` to `main`, PRs | Gitleaks secret scanning across full commit history |
| **source-candidate.yml** | Manual, workflow call | Release candidate snapshot validation [.github/workflows/source-candidate.yml:1-137]() |
| **sync-issue-to-feishu.yml** | Issue opened | Synchronize GitHub issues to Feishu webhook [.github/workflows/sync-issue-to-feishu.yml:1-212]() |

Sources: [.github/workflows/cli-release.yml:1-188](), [.github/workflows/python-sdk.yml:1-47](), [.github/workflows/python-sdk-release.yml:1-139](), [.github/workflows/compatibility.yml:1-43](), [.github/workflows/source-candidate.yml:1-137](), [.github/workflows/sync-issue-to-feishu.yml:1-212]()

---

## 3. Core Verification Workflow (`ci.yml`)

The `ci.yml` workflow acts as the primary pull request gate:

- **Trigger:** Pushes to `main`, pull requests, and workflow dispatch.
- **Jobs:** Determines change scope via `scripts/ci-changes.mjs`, executing either docs verification (`pnpm verify --profile docs`) or full platform/archive verification matrices across supported host environments.

```mermaid
flowchart TD
  Trigger["Push/PR to main"] --> Changes["changes (scripts/ci-changes.mjs)"]
  Changes -->|docs_only=true| Docs["docs (pnpm verify --profile docs)"]
  Changes -->|docs_only=false| Verify["verify (pnpm verify)"]
  Docs & Verify --> Result["verification (combined status)"]
```

Sources: `.github/workflows/ci.yml:1-118`, `scripts/ci-changes.mjs:27`

---

## 4. CLI Release and Packaging Workflow (`cli-release.yml`)

The `cli-release.yml` workflow manages building, verifying, packaging, and publishing the `minimax-code` CLI and associated ACP wrappers [.github/workflows/cli-release.yml:1-188]().

- **Triggers:** Tag pushes matching `v*`, pull requests modifying release scripts, or manual dispatch with an optional dry-run `tag` input [.github/workflows/cli-release.yml:3-23]().
- **Build Job:** Validates version strings via `scripts/lib/cli-release.mjs`, runs frozen package installation (`pnpm install --frozen-lockfile`), executes Gitleaks scan over git history, runs `pnpm verify`, packages the release archive via `scripts/package-cli-release.mjs`, and uploads build artifacts [.github/workflows/cli-release.yml:30-81]().
- **Install Job:** Matrix job running across operating systems and Node versions that downloads the package archive and runs `pnpm verify --profile package` [.github/workflows/cli-release.yml:82-114]().
- **Publish Jobs:** Publishes verified archives to GitHub Releases (`scripts/publish-cli-release.mjs`) and optionally publishes the single-bin ACP launcher (`@minimax-ai/code-acp`) to npm [.github/workflows/cli-release.yml:115-188]().

```mermaid
flowchart TD
  Tag["Push v* Tag"] --> Build["build (cli-release.mjs / pnpm verify)"]
  Build --> Package["Package CLI Archive"]
  Package --> Install["install (Matrix OS/Node verification)"]
  Install --> Publish["publish (GitHub Releases & npm)"]
```

Sources: [.github/workflows/cli-release.yml:1-188]()

---

## 5. Python SDK CI and Release Workflows (`python-sdk.yml` & `python-sdk-release.yml`)

The Python SDK (`minimax-code-sdk`) utilizes isolated workflows located in `.github/workflows/` [.github/workflows/python-sdk.yml:1-47](), [.github/workflows/python-sdk-release.yml:1-139]().

### Continuous Integration (`python-sdk.yml`)
- Runs on changes to `packages/code-sdk-python/**` [.github/workflows/python-sdk.yml:1-12]().
- Uses `astral-sh/setup-uv` to synchronize locked dependencies (`uv sync --locked`) [.github/workflows/python-sdk.yml:37-40]().
- Runs linting (`ruff check .`, `ruff format --check .`), type-checking (`mypy`), and the test suite (`pytest -W error`) across Ubuntu and macOS with Python 3.10, 3.13, and 3.14, alongside Windows with Python 3.13 [.github/workflows/python-sdk.yml:20-44]().

### Release and Publishing (`python-sdk-release.yml`)
- Triggered by tags matching `code-sdk-python-v*` [.github/workflows/python-sdk-release.yml:3-4]().
- **Build Job:** Verifies release metadata via `packages/code-sdk-python/scripts/release_check.py`, runs tests, builds wheel/sdist via `uv build`, runs `twine check --strict`, scans distribution contents using the repository's public text policy and Gitleaks, and verifies clean installation via an empty virtual environment smoke test [.github/workflows/python-sdk-release.yml:25-102]().
- **Publish Job:** Publishes via PyPI Trusted Publishing using `pypa/gh-action-pypi-publish` upon manual environment approval on `pypi` [.github/workflows/python-sdk-release.yml:103-120]().

```mermaid
sequenceDiagram
  participant Tag as "code-sdk-python-v* Tag"
  participant Build as "build job (ruff/mypy/pytest/uv build)"
  participant Check as "release_check.py & Gitleaks"
  participant Smoke as "Smoke Test (venv install)"
  participant PyPI as "publish-pypi (Trusted Publishing)"

  Tag->>Build: "Trigger workflow"
  Build->>Check: "Validate metadata & distribution contents"
  Check->>Smoke: "Install wheel in empty venv"
  Smoke->>PyPI: "Request approval and publish to PyPI"
```

Sources: [.github/workflows/python-sdk.yml:1-47](), [.github/workflows/python-sdk-release.yml:1-139]()

---

## 6. Node Compatibility Testing (`compatibility.yml`)

The `compatibility.yml` workflow ensures runtime longevity:
- **Schedule:** Runs weekly on Mondays at 03:23 UTC or manually [.github/workflows/compatibility.yml:3-5]().
- **Matrix:** Executes across Ubuntu, macOS, and Windows with Node.js versions 22, 24, 25, and 26 [.github/workflows/compatibility.yml:13-21]().
- **Execution:** Runs `pnpm verify --profile platform` to validate system compatibility [.github/workflows/compatibility.yml:34]().

Sources: [.github/workflows/compatibility.yml:1-43]()

---

## 7. Security and Release Audit (`security.yml`)

The `security.yml` workflow scans repository history and build artifacts for leaked credentials:
- **Trigger:** Pushes to `main` and pull requests.
- **Action Integration:** Uses the composite action `.github/actions/setup-gitleaks` to fetch a pinned Gitleaks binary.
- **Scan Phases:** Scans full git history (`gitleaks git --redact --config .gitleaks.toml --log-opts=--all`), directory snapshots, and built distribution files (`dist`).

Sources: `.github/workflows/security.yml:1-46`, `.github/actions/setup-gitleaks/action.yml:1-16`, `.gitleaks.toml:1-63`

---

## 8. Source Candidate Validation (`source-candidate.yml`)

Validates release candidates through export, isolated verification, and consensus checks [.github/workflows/source-candidate.yml:1-137]():
- **Export:** Packages source archives via `scripts/export-source-preview.mjs` and unpacks via `scripts/source-candidate.mjs` [.github/workflows/source-candidate.yml:31-38]().
- **Validate:** Runs `pnpm verify --profile archive` in clean environments across multiple operating systems [.github/workflows/source-candidate.yml:52-103]().
- **Publish:** Finalized via `scripts/source-candidate.mjs` requiring matching verification validation reports [.github/workflows/source-candidate.yml:104-137](), [scripts/source-candidate.mjs:1-95]().

Sources: [.github/workflows/source-candidate.yml:1-137](), [scripts/source-candidate.mjs:1-95]()

---

## 9. Issue Synchronization to Feishu (`sync-issue-to-feishu.yml`)

- **Trigger:** GitHub issue `opened` events on the public repository [.github/workflows/sync-issue-to-feishu.yml:1-17]().
- **Behavior:** Constructs interactive card messages from issue metadata and transmits HMAC-signed payloads to Feishu webhooks [.github/workflows/sync-issue-to-feishu.yml:28-212]().

Sources: [.github/workflows/sync-issue-to-feishu.yml:1-212]()

---

## 10. Branch Protection, Dependabot, and Gitleaks Action

- **Branch Protection (`.github/branch-protection.json`):** Enforces required status contexts (`verification`, `source-history-artifact`), conversation resolution, approving reviews, and blocks force pushes.
- **Dependabot (`.github/dependabot.yml`):** Monitors `github-actions` and `npm` ecosystems weekly with capped open PR limits.
- **Gitleaks Action (`.github/actions/setup-gitleaks`):** Composite action downloading pinned Gitleaks version `8.24.3`, verifying SHA-256 checksums, and exporting binaries to `$GITHUB_PATH`.

Sources: `.github/branch-protection.json:1-26`, `.github/dependabot.yml:1-20`, `.github/actions/setup-gitleaks/action.yml:1-16`

---

# Mermaid Diagrams Linking Natural Language to Code Entities

### Diagram 1: CI/CD Workflows to Key GitHub Actions Files and Scripts

```mermaid
graph TD
  Root["CI/CD Workflows Suite"] --> CIFile[".github/workflows/ci.yml"]
  Root --> CLIRelease[".github/workflows/cli-release.yml"]
  Root --> PySDK[".github/workflows/python-sdk.yml"]
  Root --> PyRel[".github/workflows/python-sdk-release.yml"]
  Root --> SecFile[".github/workflows/security.yml"]

  CIFile --> ChangesScript["scripts/ci-changes.mjs"]
  CLIRelease --> ReleaseScript["scripts/lib/cli-release.mjs"]
  CLIRelease --> PackageScript["scripts/package-cli-release.mjs"]
  PyRel --> ReleaseCheckPy["packages/code-sdk-python/scripts/release_check.py"]
  SecFile --> GitleaksAction[".github/actions/setup-gitleaks/action.yml"]
```

### Diagram 2: Python SDK Release Validation Flow

```mermaid
sequenceDiagram
  participant Workflow as "python-sdk-release.yml"
  participant Checker as "release_check.py"
  participant Builder as "uv build"
  participant Smoker as "Smoke Test"

  Workflow->>Checker: "check_metadata() & check_dist()"
  Checker->>Builder: "uv build --out-dir dist"
  Builder->>Workflow: "twine check --strict"
  Workflow->>Smoker: "Install wheel in empty venv"
  Smoker->>Workflow: "Verify minimax_code.__version__"
```

Sources: [.github/workflows/python-sdk-release.yml:1-139](), [.github/workflows/cli-release.yml:1-169](), [packages/code-sdk-python/scripts/release_check.py:1-168]()

---

# Page: Release and Audit Process

# Release and Audit Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)
- [packages/code-sdk-python/CHANGELOG.md](packages/code-sdk-python/CHANGELOG.md)
- [packages/code-sdk-python/README.md](packages/code-sdk-python/README.md)
- [packages/code-sdk-python/RELEASING.md](packages/code-sdk-python/RELEASING.md)
- [packages/code-sdk-python/pyproject.toml](packages/code-sdk-python/pyproject.toml)
- [packages/code-sdk-python/scripts/release_check.py](packages/code-sdk-python/scripts/release_check.py)
- [packages/code-sdk-python/src/minimax_code/__init__.py](packages/code-sdk-python/src/minimax_code/__init__.py)
- [packages/code-sdk-python/tests/test_release_check.py](packages/code-sdk-python/tests/test_release_check.py)
- [packages/code-sdk-python/uv.lock](packages/code-sdk-python/uv.lock)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/CHANGELOG.zh-CN.md](packages/tui/CHANGELOG.zh-CN.md)

</details>



This page documents the detailed procedures and technical implementation aspects governing the release flow, changelogs (zh-CN/en), release audit, publication authorization, maintainer duties, and Python SDK trusted publishing for the MiniMax Code repository (`minimax-code`). It outlines the end-to-end process from code acceptance to public release, artifact verification, and ongoing stewardship to maintain security, license compliance, and quality assurance across CLI and SDK distributions.

---

## Purpose and Scope

The release and audit process ensures that every published version of `mcode` and `minimax-code-sdk` meets strict quality, security, license, and provenance standards. It delineates the flow of creating release candidates, conducting audits, securing publication authorization, coordinating maintainer roles, and verifying artifact integrity through automated pipelines and trusted publishing channels.

Sources: `docs/maintainers.md:3-52`(), `docs/releasing.md:1-49`(), `packages/code-sdk-python/RELEASING.md:1-21`()

---

## 1. Release Flow Overview and Pipelines

The release flow is a controlled pipeline transforming reviewed and approved code changes into public release artifacts, including source previews, npm CLI packages, and PyPI Python SDK wheels.

### Key Steps

- **Review and merge of PRs:** Contributions land via pull requests reviewed by designated maintainers, requiring independent approval and successful CI verification (`docs/releasing.md:1-25`()).
- **Release candidate creation:** The release coordinator dispatches source candidate workflows or tag triggers that produce history-free source snapshots, cross-platform verification artifacts, and SDK distributions (`docs/releasing.md:75-98`()).
- **Release audit and evidence gathering:** Automated scans, metadata verification, distribution checks, and live-service testing validate candidate quality and integrity (`docs/releasing.md:75-84`()).
- **Publication authorization:** Rights-holders review and approve publication scope and attribution before any source or packages are published (`docs/releasing.md:75-84`()).
- **Handoff and publication:** Coordinated by maintainers, final release assets are uploaded via secure channels (such as PyPI Trusted Publishing), records are updated, and source is imported into the public repository (`docs/releasing.md:101-104`()).

### Diagram: Release Pipeline and Code Entities

```mermaid
flowchart TD
  A["PRMergeAndReview"] --> B["scripts/package-cli-release.mjs"]
  B --> C{"SourceCandidateOrTagTrigger"}
  C --> D[".github/workflows/python-sdk-release.yml"]
  D --> E["packages/code-sdk-python/scripts/release_check.py"]
  E --> F{"PublicTextPolicyAndGitleaks"}
  F -- "Pass" --> G["gh-action-pypi-publish / npm publish"]
  G --> H["PublicIndexAndArtifacts"]
  F -- "Fail" --> I["HoldAndFixRelease"]

  subgraph CodeEntitySpace
    B
    E
  end
```

Sources: `docs/releasing.md:1-49`(), `packages/code-sdk-python/RELEASING.md:1-21`(), `.github/workflows/python-sdk-release.yml:1-140`()

---

## 2. Changelogs and Release Notes (zh-CN / en)

Changelogs serve as the primary user-facing record for changes across versions, categorized by user impact rather than internal directory structure.

### Conventions and Rules

- **Bilingual Maintenance:** Major user-facing packages maintain both English (`CHANGELOG.md`) and Simplified Chinese (`CHANGELOG.zh-CN.md`) changelogs (`packages/code-sdk-python/RELEASING.md:41-48`()).
- **Heading Format:** Headings follow exact version and date formatting standards (e.g., `## X.Y.Z · YYYY-MM-DD`), which are programmatically verified by release scripts like `packages/code-sdk-python/scripts/release_check.py` to ensure alignment with package metadata (`packages/code-sdk-python/scripts/release_check.py:33-36`()).
- **Scope:** Entries cover features, interactions, display modifications, compatibility updates, installation shifts, and shared runtime/agent behaviors affecting user workflows. Internal refactors and test-only adjustments are excluded (`packages/code-sdk-python/RELEASING.md:41-48`()).

Sources: `packages/code-sdk-python/RELEASING.md:41-48`(), `packages/code-sdk-python/scripts/release_check.py:33-36`(), `packages/tui/CHANGELOG.md:1-9`(), `packages/tui/CHANGELOG.zh-CN.md:1-10`()

---

## 3. Release Audit and Verification

The audit validates candidate source code and built artifacts against strict security, license compliance, provenance, build integrity, and functional correctness criteria.

### Audit Components

- **Security Scanning:** Automated use of Gitleaks (`.gitleaks.toml`) to scan complete Git history, source snapshots, and build artifacts for credentials or leaks (`docs/releasing.md:36-38`()).
- **Public Text Policy Checks:** Automated scans using policy scripts to detect internal source references or embedded credentials in distribution packages (`docs/releasing.md:75-84`()).
- **License and Provenance Review:** Confirming package license declarations, third-party notices, and root license files (`docs/releasing.md:75-78`()).
- **Build and Dependency Verification:** Checking bundling of dependencies, native helpers, and capability baselines (`docs/releasing.md:34-39`()).

### Audit Process Diagram

```mermaid
flowchart TD
  SA["public-text-policy.mjs"] --> GL["GitleaksScan"]
  GL --> LV["LicenseAndProvenanceValidation"]
  LV --> BV["BuildAndDistributionChecks"]
  BV --> AO["AuditOutcomeEvaluation"]
  AO -- "Pass" --> RA["ReleaseAuthorization"]
  AO -- "Fail" --> HR["HoldAndIssueResolution"]

  subgraph AuditCodeSpace
    SA
  end
```

Sources: `docs/releasing.md:34-86`(), `packages/code-sdk-python/RELEASING.md:71-86`(), `.github/workflows/python-sdk-release.yml:71-88`()

---

## 4. Publication Authorization and Maintainer Duties

Publication authorization is a formal record ensuring all rights-holders approve the exact release candidate before any public publishing.

### Maintainer Roles and Responsibilities

| Responsibility | Routing / Role | Key Duties |
| --- | --- | --- |
| Repository Admin & Release Coordination | `@hetaoBackend`, Release Coordinator | Manage branch protection, assign reviewers, approve & trigger releases only on verified code (`docs/maintainers.md:3-52`(), `SECURITY.md:9-9`()). |
| Code Review | `CODEOWNERS`: `@hetaoBackend`, Assigned Reviewer | Verify correctness, tests, license, scope; no self-approval on own PRs (`docs/maintainers.md:3-52`()). |
| Security Triage | `@hetaoBackend`, Security Lead | Handle private security reports, appoint responders, coordinate fixes & disclosures (`SECURITY.md:5-9`()). |
| Shared-Source Sync | Assigned Sync Maintainer | Preserve public adaptations, review conflicts, exclude private review history in sync PRs (`docs/releasing.md:77-78`()). |

Sources: `docs/maintainers.md:3-52`(), `docs/publication-authorization.md:1-34`(), `SECURITY.md:5-9`()

---

## 5. Python SDK Trusted Publishing

The Python SDK (`minimax-code-sdk`) is published independently of the CLI to PyPI using PyPI Trusted Publishing via GitHub Actions (`.github/workflows/python-sdk-release.yml`). No static PyPI token is stored in the repository or in GitHub secrets (`packages/code-sdk-python/RELEASING.md:1-21`()).

### Workflow Execution and Metadata Validation

The release workflow is triggered on pushes matching `code-sdk-python-v*` tags or via manual workflow dispatch (`.github/workflows/python-sdk-release.yml:1-30`()). 

1. **Metadata Verification:** The `build` job invokes `packages/code-sdk-python/scripts/release_check.py` (`check_metadata()`) to verify that version declarations across `pyproject.toml`, `src/minimax_code/__init__.py`, and `CHANGELOG.md` are identical and match the release tag (`packages/code-sdk-python/scripts/release_check.py:33-75`()).
2. **Quality Checks:** Runs `ruff check`, `ruff format`, `mypy`, and `pytest -W error` within a locked `uv` environment (`packages/code-sdk-python/RELEASING.md:137-141`()).
3. **Distribution Checks:** Builds the wheel and sdist with `uv build`, validates them with `twine check --strict`, and executes `check_dist()` in `release_check.py` to inspect internal file structures and compute SHA-256 digests (`packages/code-sdk-python/scripts/release_check.py:78-137`()).
4. **Security Scans:** Scans extracted distribution archives with the public text policy validator and Gitleaks (`.github/workflows/python-sdk-release.yml:50-88`()).
5. **Trusted Publication:** The `publish-pypi` job waits for required reviewers on the `pypi` environment and uploads the validated artifacts using `pypa/gh-action-pypi-publish` with OIDC identity tokens (`.github/workflows/python-sdk-release.yml:90-140`()).

### Diagram: Python SDK Build and Trusted Publication

```mermaid
flowchart TD
  A["TagPush:code-sdk-python-v*"] --> B["python-sdk-release.yml build job"]
  B --> C["release_check.py:check_metadata()"]
  C --> D["uv run pytest & ruff & mypy"]
  D --> E["uv build (wheel & sdist)"]
  E --> F["release_check.py:check_dist()"]
  F --> G["GitleaksScan"]
  G --> H{"publish-pypi job"}
  H -- "Approved" --> I["gh-action-pypi-publish (OIDC)"]
  I --> J["PyPI Publication"]

  subgraph PythonSDKCodeSpace
    C
    F
  end
```

Sources: `packages/code-sdk-python/RELEASING.md:1-135`(), `.github/workflows/python-sdk-release.yml:1-140`(), `packages/code-sdk-python/scripts/release_check.py:58-168`()

---

# Summary

The release and audit process in MiniMax Code combines rigorous automated checks, cryptographic digest verifications, multi-platform test suites, and strict publication authorizations. By utilizing PyPI Trusted Publishing for the Python SDK and standardized release candidate workflows for the CLI, the repository maintains reproducible, secure, and compliant public software distributions.

Sources: `docs/releasing.md:1-49`(), `packages/code-sdk-python/RELEASING.md:1-135`(), `docs/publication-authorization.md:1-34`()

---

# Page: Project Governance and Contribution

# Project Governance and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-question.yml](.github/ISSUE_TEMPLATE/03-question.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/workflows/label-issue-product.yml](.github/workflows/label-issue-product.yml)
- [docs/maintainers.md](docs/maintainers.md)

</details>



This section provides a high-level overview of project governance policies, contribution workflows, review ownership, licensing, and security frameworks for the MiniMax Code repository (`minimax-code`). It covers how contributions and issue triage are managed, how maintainers coordinate reviews, and where to find legal and security policies. For deep-dive workflows, templates, licensing specifics, and security reporting, please refer to the child pages.

---

## Contribution and Issue Triage Workflow

Contributions and issue tracking are carefully coordinated to maintain the stability and architectural integrity of the public projection of the internal monorepo (`CONTRIBUTING.md:1-8`, `docs/maintainers.md:1-18`). Issue intake relies on structured YAML templates in `.github/ISSUE_TEMPLATE/` (`.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/ISSUE_TEMPLATE/02-feature-request.yml:1-50`, `.github/ISSUE_TEMPLATE/03-question.yml:1-45`, `.github/ISSUE_TEMPLATE/docs.yml:1-32`), paired with automated workflow processing via `.github/workflows/label-issue-product.yml:1-72`.

Key workflow practices include:
- **Collaborator-only code contributions:** Code and documentation contributions are accepted exclusively from recognized repository collaborators (`CONTRIBUTING.md:5-7`, `docs/maintainers.md:18-19`). External users can report issues, ask questions, and propose enhancements through GitHub issues (`docs/maintainers.md:18-19`).
- **Structured Issue Triage:** Issues are classified using standardized types (`bug`, `enhancement`, `documentation`, `question`) and product scopes (`desktop`, `cli`, `tui`) managed by maintainers and automation (`docs/maintainers.md:20-36`).
- **Local Validation:** Contributors run verification scripts such as `scripts/verify.mjs` to execute checks, tests, and source inventory validation prior to code review (`CONTRIBUTING.md:38-42`).

For detailed contribution workflows, templates, and agent rules, see [Contribution Workflow and Templates](#9.1).

Sources: `CONTRIBUTING.md:1-42`, `docs/maintainers.md:1-36`, `.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/workflows/label-issue-product.yml:1-72`

Title: Issue Intake and Contribution Architecture
```mermaid
graph TD
  User["IssueOrPRSubmission"] --> Templates["IssueTemplates [.github/ISSUE_TEMPLATE/]"]
  Templates --> BugReport["BugReportTemplate [.github/ISSUE_TEMPLATE/01-bug-report.yml]"]
  Templates --> FeatureReq["FeatureRequestTemplate [.github/ISSUE_TEMPLATE/02-feature-request.yml]"]
  Templates --> QuestionTpl["QuestionTemplate [.github/ISSUE_TEMPLATE/03-question.yml]"]
  Templates --> DocsTpl["DocsTemplate [.github/ISSUE_TEMPLATE/docs.yml]"]
  User --> WorkflowAction["GitHubActionWorkflow [.github/workflows/label-issue-product.yml]"]
  WorkflowAction --> TriagePolicy["TriageGuidelines [docs/maintainers.md]"]
  TriagePolicy --> LocalVerify["LocalVerificationScript [scripts/verify.mjs]"]
```
Sources: `.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/workflows/label-issue-product.yml:1-72`, `docs/maintainers.md:1-36`, `CONTRIBUTING.md:38-42`

---

## Project Roles and Review Ownership

Maintainers and designated reviewers enforce architectural boundaries, code quality, and security policies across the repository (`docs/maintainers.md:1-12`). Review routing is governed via `.github/CODEOWNERS`, and pull request validations follow standard checklists [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)() (`CONTRIBUTING.md:11-14`). 

Maintainer responsibilities span repository administration, release coordination, code review, security triage, and shared-source synchronization (`docs/maintainers.md:3-12`). Every pull request requires independent review from someone other than the author (`docs/maintainers.md:8-12`).

For details on review ownership, issue triage states, and maintainer responsibilities, see [Contribution Workflow and Templates](#9.1).

Sources: `docs/maintainers.md:1-12`, `CONTRIBUTING.md:11-14`

---

## Licensing, Notices and Security Policy

The repository maintains strict compliance and legal transparency through dedicated root documents:
- **Licensing:** Project licensing terms are specified in `LICENSE` and accompanied by status documentation in `LICENSE-STATUS.md`, `NOTICE`, and `THIRD_PARTY_NOTICES` (`docs/release-audit.md:12-14`). These files document first-party boundaries and third-party dependencies within `third_party/`.
- **Security Policy:** Security vulnerabilities are handled via a private reporting policy managed through `SECURITY.md:1-20`. Contributors and users must adhere to responsible disclosure guidelines and report sensitive bugs privately rather than via public issues (`SECURITY.md:1-11`).

For exact licensing texts, status inventories, and security policies, see [Licensing, Notices and Security Policy](#9.2).

Sources: `docs/release-audit.md:12-14`, `LICENSE-STATUS.md:1-1`, `SECURITY.md:1-20`

Title: Governance, Licensing and Security Ecosystem
```mermaid
graph TD
  LicenseDoc["LicenseAndNoticeFiles [LICENSE]"] --> LegalCompliance["LegalComplianceModule"]
  StatusDoc["LicenseStatus [LICENSE-STATUS.md]"] --> LegalCompliance
  SecurityDoc["SecurityPolicy [SECURITY.md]"] --> SecurityReporting["PrivateSecurityReporting"]
  MaintainerDoc["MaintainerGuidelines [docs/maintainers.md]"] --> ReleaseCoord["ReleaseCoordination"]
  VerifyScript["VerificationScript [scripts/verify.mjs]"] --> LocalValidation["LocalVerification"]
  ReleaseCoord --> SecurityReporting
  ReleaseCoord --> LocalValidation
```
Sources: `SECURITY.md:1-20`, `docs/maintainers.md:1-60`, `scripts/verify.mjs`, `LICENSE-STATUS.md:1-1`

---

## Links to Child Pages

- **[Contribution Workflow and Templates](#9.1):** Detailed walkthrough of issue templates, pull request checklists, `CODEOWNERS` routing, `AGENTS.md` rules, `.agents/skills` workflows, and spec documents.
- **[Licensing, Notices and Security Policy](#9.2):** Comprehensive licensing texts, third-party attribution notices, security policies, open-source status, and branding assets.

---

Understanding these governance frameworks, contribution paths, and compliance requirements is essential for working safely and effectively within the MiniMax Code codebase.

Sources: `CONTRIBUTING.md:1-20`, `SECURITY.md:1-10`, `docs/maintainers.md:1-20`

---

# Page: Contribution Workflow and Templates

# Contribution Workflow and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-guide/SKILL.md](.agents/skills/cli-guide/SKILL.md)
- [.agents/skills/cross-layer-drift-sweep/SKILL.md](.agents/skills/cross-layer-drift-sweep/SKILL.md)
- [.agents/skills/retro/SKILL.md](.agents/skills/retro/SKILL.md)
- [.agents/skills/verify-all-runtime-sinks/SKILL.md](.agents/skills/verify-all-runtime-sinks/SKILL.md)
- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-question.yml](.github/ISSUE_TEMPLATE/03-question.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/workflows/label-issue-product.yml](.github/workflows/label-issue-product.yml)
- [AGENTS.md](AGENTS.md)
- [docs/maintainers.md](docs/maintainers.md)
- [docs/superpowers/plans/2026-09-23-tui-follow-tail.md](docs/superpowers/plans/2026-09-23-tui-follow-tail.md)
- [docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md](docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md)

</details>



## Purpose and Scope

This page documents the contribution workflow, issue and pull request templates, maintenance policies, AGENTS.md rules, maintainer routing, contributor skills (`.agents/skills/`), and superpower planning specs utilized in the `minimax-code` (`mcode`) repository. It bridges human-readable contribution processes with the codebase's strict verification gates, single sources of truth, and public-source inventory requirements.

---

## 1. Contribution Guidelines and Maintainer Roles

The repository contains the reviewed public projection of an internal monorepo covering the standalone CLI (interactive TUI, headless, and ACP) [CONTRIBUTING.md:1-3](), [AGENTS.md:1-3](). Contributions are accepted exclusively from repository collaborators via feature branches; direct pushes to the default branch are blocked [CONTRIBUTING.md:5](), [AGENTS.md:27]().

### Maintainer Responsibilities and Routing
Repository administration, security triage, code reviews, and shared-source synchronization are governed by explicit maintainer roles defined in `docs/maintainers.md`:
- **Repository Administration & Releases**: Managed by `@hetaoBackend` and designated release coordinators who maintain branch protection, assign reviewers, and coordinate verification before publication [docs/maintainers.md:7]().
- **Code Review**: Requests are routed through `.github/CODEOWNERS` to `@hetaoBackend` and independent collaborators. Authors cannot approve their own pull requests [docs/maintainers.md:8]().
- **Security Triage**: Handled privately via `SECURITY.md` by `@hetaoBackend` and appointed responders [docs/maintainers.md:9]().
- **Shared-Source Synchronization**: Governed by maintainers executing three-way merges while preserving public adaptations and keeping private history out of public pull requests [docs/maintainers.md:10](), [AGENTS.md:31]().

### AGENTS.md Rules and Single Sources of Truth
`AGENTS.md` establishes core monorepo constraints. Because every published file is tracked in `release/public-source.json`, renaming or moving files incurs high synchronization costs; contributors must prefer content changes over layout changes [AGENTS.md:1-4](). Single sources of truth govern package scope (`release/extraction.json`), exports (`scripts/lib/package-exports.mjs`), test suites (`test/vitest-suites.json`), and verification (`scripts/verify.mjs`) [AGENTS.md:33-44]().

```mermaid
flowchart TD
  A["ContributorWorkspace"] --> B["CreateFeatureBranch[feat/fix/docs/refactor]"]
  B --> C["ImplementChanges[PreferredOverLayoutShift]"]
  C --> D["RunLocalVerification[pnpm verify]"]
  D --> E["CheckExtraction[release/extraction.json]"]
  E --> F["SubmitPullRequest"]
  F --> G["MaintainerReview[CODEOWNERS]"]
  G --> H["VerifySourceHistory[scripts/verify.mjs]"]
  H --> I["MergeToDefaultBranch"]
```
Sources:
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-51]()
- `docs/maintainers.md` [docs/maintainers.md:1-60]()
- `AGENTS.md` [AGENTS.md:1-65]()

---

## 2. Issue and Pull Request Templates

Issue tracking relies on structured YAML templates in `.github/ISSUE_TEMPLATE/` [AGENTS.md:1-54](). Blank issues are disabled [.github/ISSUE_TEMPLATE/config.yml:1-1]().

### Issue Template Inventory
- **Bug Reports (`01-bug-report.yml`)**: Captures product/interface selection (Desktop app, CLI - interactive TUI, headless, ACP, or source build), version, OS platform, issue area, optional Desktop log upload ID, steps to reproduce, and redacted error summaries [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-101]().
- **Feature Requests (`02-feature-request.yml`)**: Collects use cases, desired behavior, platforms, and alternatives [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-49]().
- **Usage & Policy Questions (`03-question.yml`)**: Gathers questions on app usage, CLI behavior, or repository policies [.github/ISSUE_TEMPLATE/03-question.yml:1-44]().
- **Documentation Issues (`docs.yml`)**: Tracks documentation path/URL errors and suggested improvements [.github/ISSUE_TEMPLATE/docs.yml:1-31]().

### Automated Product Labeling
The GitHub workflow `.github/workflows/label-issue-product.yml` automatically synchronizes issue labels based on form selections (e.g., mapping `Desktop app` to `desktop` and `CLI - interactive TUI` to `tui`) [.github/workflows/label-issue-product.yml:1-71]().

### Pull Request Template Workflow
Pull requests are governed by `.github/PULL_REQUEST_TEMPLATE.md`, ensuring changes document user-visible behavior, test verification gates (`perf:full`), and public-source inventory checks [.github/PULL_REQUEST_TEMPLATE.md:1-26]().

```mermaid
flowchart LR
  A["IssueFormSubmission[.github/ISSUE_TEMPLATE/*]"] --> B["WorkflowAutomation[.github/workflows/label-issue-product.yml]"]
  B --> C["ApplyProductLabels[desktop/tui]"]
  C --> D["MaintainerTriage[docs/maintainers.md]"]
  D --> E["PullRequestSubmission[.github/PULL_REQUEST_TEMPLATE.md]"]
  E --> F["VerificationGate[scripts/verify.mjs]"]
```
Sources:
- `.github/ISSUE_TEMPLATE/01-bug-report.yml` [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-101]()
- `.github/ISSUE_TEMPLATE/02-feature-request.yml` [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-49]()
- `.github/ISSUE_TEMPLATE/03-question.yml` [.github/ISSUE_TEMPLATE/03-question.yml:1-44]()
- `.github/ISSUE_TEMPLATE/docs.yml` [.github/ISSUE_TEMPLATE/docs.yml:1-31]()
- `.github/ISSUE_TEMPLATE/config.yml` [.github/ISSUE_TEMPLATE/config.yml:1-11]()
- `.github/workflows/label-issue-product.yml` [.github/workflows/label-issue-product.yml:1-71]()

---

## 3. Contributor Skills and Validation Workflows

Specialized agent skills under `.agents/skills/` provide structured protocols for complex workflows:
- **Cross-Layer Drift Sweep (`.agents/skills/cross-layer-drift-sweep/SKILL.md`)**: Guides contributors through sweeping changes across storage, runtime writers, local services, adapters, and TUI representations to prevent stale fields or broken contracts [.agents/skills/cross-layer-drift-sweep/SKILL.md:1-58]().
- **Retrospective (`.agents/skills/retro/SKILL.md`)**: Extracts evidence-backed lessons from development sessions to improve repository guidance [.agents/skills/retro/SKILL.md:1-50]().

### Verification Pipeline
Before submitting a pull request, contributors must execute local verification via `pnpm verify`, which executes the gates defined in `scripts/verify.mjs` and reads test suites from `test/vitest-suites.json` [AGENTS.md:39-57]().

```mermaid
flowchart TD
  A["DeveloperLocalChange"] --> B["CrossLayerSweep[.agents/skills/cross-layer-drift-sweep/]"]
  B --> C["RunVerifyScript[scripts/verify.mjs]"]
  C --> D["TypeCheck[pnpm typecheck]"]
  C --> E["ExecuteVitestSuites[test/vitest-suites.json]"]
  C --> F["CheckSourceInventory[node scripts/source-inventory.mjs]"]
  D --> G["VerificationSuccess"]
  E --> G
  F --> G
```
Sources:
- `.agents/skills/cross-layer-drift-sweep/SKILL.md` [.agents/skills/cross-layer-drift-sweep/SKILL.md:1-58]()
- `.agents/skills/retro/SKILL.md` [.agents/skills/retro/SKILL.md:1-50]()
- `AGENTS.md` [AGENTS.md:33-60]()

---

## 4. Superpowers Implementation Plans and Specs

Major features and architectural refactorings are designed through structured specification files and task-based implementation plans under `docs/superpowers/` [docs/superpowers/plans/2026-09-23-tui-follow-tail.md:1-172](), [docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md:1-103](). 

For instance, the TUI follow-tail preservation feature utilizes a detailed design specification [docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md:1-103]() and an incremental task-based implementation plan [docs/superpowers/plans/2026-09-23-tui-follow-tail.md:1-172]() that coordinates state between `ScrollView`, `TuiChatLayout`, and `TuiAltScreen`.

```mermaid
flowchart LR
  A["DesignSpecification[docs/superpowers/specs/]"] --> B["ImplementationPlan[docs/superpowers/plans/]"]
  B --> C["ScrollView.isFollowingEnd"]
  C --> D["TuiChatLayout.followBottom"]
  C --> E["TuiChatLayout.forceFollowBottom"]
  D --> F["TuiAltScreen"]
  E --> F
```
Sources:
- `docs/superpowers/plans/2026-09-23-tui-follow-tail.md` [docs/superpowers/plans/2026-09-23-tui-follow-tail.md:1-172]()
- `docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md` [docs/superpowers/specs/2026-09-23-tui-follow-tail-design.md:1-103]()

---

# Page: Licensing, Notices and Security Policy

# Licensing, Notices and Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [LICENSE-STATUS.md](LICENSE-STATUS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report.pdf](docs/MiniMax_Code_Technical_Report.pdf)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/README.md](docs/README.md)
- [docs/assets/desktop-download-en.png](docs/assets/desktop-download-en.png)
- [docs/assets/desktop-download-zh.png](docs/assets/desktop-download-zh.png)
- [docs/assets/download.svg](docs/assets/download.svg)
- [docs/assets/node.svg](docs/assets/node.svg)
- [docs/assets/technical-report-overview.png](docs/assets/technical-report-overview.png)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)

</details>



## Purpose and Scope

This page documents the licensing terms, legal notices, and security policies governing the MiniMax Code (`mcode`) project. It outlines legal permissions, attribution requirements, third-party component inventories, and the project's vulnerability reporting and mitigation framework. 

The primary files governing these areas include:
- First-party MIT license text in `[LICENSE:1-21]()`
- License status and scope clarification in `[LICENSE-STATUS.md:1-21]()`
- Copyright and attribution declarations in `[NOTICE:1-6]()`
- Third-party component inventories in `[THIRD_PARTY_NOTICES.md:1-10]()` and `[release/dependency-licenses.json:1-1]()`
- Security protocols and reporting guidelines in `[SECURITY.md:1-21]()`
- Open-source distribution boundaries in `[docs/open-source-status.md:1-25]()`

Sources: `[LICENSE:1-21]()`, `[LICENSE-STATUS.md:1-21]()`, `[NOTICE:1-6]()`, `[SECURITY.md:1-21]()`, `[docs/open-source-status.md:1-25]()`

---

## 1. License Terms and Attribution

### 1.1. Project Default License: MIT License
The root-level `[LICENSE:1-21]()` file declares the MIT License terms under which first-party MiniMax Code software is released. It grants permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software under standard open-source conditions.

Sources: `[LICENSE:1-21]()`, `[README.md:20-27]()`

### 1.2. License Status and Scope
`[LICENSE-STATUS.md:1-21]()` clarifies that while the root workspace and first-party packages default to the MIT license, third-party components retain their original licenses and copyright notices. Bundled forks such as `third_party/sandbox-runtime` operate under their respective open-source licenses `[docs/open-source-status.md:18-27]()`.

Sources: `[LICENSE-STATUS.md:1-21]()`, `[docs/open-source-status.md:18-27]()`

### 1.3. First-Party Notice
The `[NOTICE:1-6]()` file establishes the official copyright attribution for the first-party codebase:
```
MiniMax Code
Copyright 2026 MiniMax Code
```
This notice does not replace specific file-level licenses, package-level manifests, or upstream third-party attributions.

Sources: `[NOTICE:1-6]()`

Sources: `[LICENSE:1-21]()`, `[LICENSE-STATUS.md:1-21]()`, `[NOTICE:1-6]()`

---

## 2. Third-Party Notices and Inventories

Third-party software dependencies are tracked and preserved under their original licenses:
- **Pi terminal code**: Licensed under MIT, referenced in `[docs/open-source-status.md:13-16]()` and package notices.
- **Sandbox runtime fork**: Licensed under Apache-2.0 in `[docs/open-source-status.md:18-27]()`.
- **npm dependencies**: Cataloged in `[release/dependency-licenses.json:1-1]()` and pinned in `pnpm-lock.yaml`.
- **mcode-tools**: Extracted from public npm distribution packages with archive and file-hash verification handled by `[scripts/lib/mcode-tools-artifact.mjs:1-1]()` (cited via `[docs/open-source-status.md:13-16]()`).

Sources: `[docs/open-source-status.md:11-16]()`, `[release/dependency-licenses.json:1-1]()`

---

## Natural Language to Code Entity Mapping: Licensing & Legal

The following diagram illustrates how natural language licensing concepts map to specific codebase files and entities.

```mermaid
flowchart TD
  NL_License[""ProjectDefaultLicense""] --> Code_License[""LICENSE""]
  NL_Status[""LicenseStatusAndScope""] --> Code_Status[""LICENSE-STATUS.md""]
  NL_Notice[""FirstPartyAttribution""] --> Code_Notice[""NOTICE""]
  NL_ThirdParty[""ThirdPartyDependencies""] --> Code_Deps[""release/dependency-licenses.json""]
  NL_DataDir[""UserDataDirectoryDefinition""] --> Code_DataDir[""packages/tui/src/runtime/data-dir.ts""]
```
*Diagram 1: Mapping from natural language compliance concepts to repository files.*

Sources: `[LICENSE:1-21]()`, `[LICENSE-STATUS.md:1-21]()`, `[NOTICE:1-6]()`, `[docs/installation.md:76-84]()`

---

## 3. Security Policy and Vulnerability Management

### 3.1. Security Guidelines (`SECURITY.md`)
`[SECURITY.md:1-21]()` defines the vulnerability management protocol for the project. Because the repository serves as a source preview, maintainers prioritize security issues reported on the default branch without committing to a formal support window or response SLA for older versions `[SECURITY.md:1-3]()`.

Sources: `[SECURITY.md:1-10]()`

### 3.2. Reporting Vulnerabilities
Vulnerabilities should be reported privately via GitHub Security Advisories or by emailing `security.mcode@minimax.io` `[SECURITY.md:5-7]()`. Reporters must include:
- Affected version, operating system, and Node.js runtime version `[SECURITY.md:11-11]()`.
- Minimal reproduction steps and expected versus actual permission boundaries `[SECURITY.md:11-11]()`.
- Redacted evidence using synthetic files and dedicated test accounts `[SECURITY.md:11-11]()`.

Sources: `[SECURITY.md:5-12]()`

### 3.3. Data and Service Boundaries
- **Active Data Directory**: Login state, configuration (`config.yaml`), and sessions reside in `~/.minimax` (or `~/.minimax-<profile>` when profiles are active), defined in `[packages/tui/src/runtime/data-dir.ts]()` (referenced in `[docs/installation.md:76-84]()`). These must remain private and excluded from version control `[SECURITY.md:13-16]()`.
- **Token Brokering**: `mcode-tools` interacts with short-lived access tokens managed by the host lease broker; refresh tokens are never passed to tool execution processes `[SECURITY.md:17-17]()`.
- **Sandboxing and Permissions**: Automated permission classification and sandboxing do not replace manual review of untrusted plugins, MCP servers, or shell scripts `[SECURITY.md:18-18]()`.

Sources: `[SECURITY.md:13-21]()`, `[docs/installation.md:76-84]()`

---

## Natural Language to Code Entity Mapping: Security & Operations

The diagram below maps security policies and release verification workflows to their underlying script implementations and configuration modules.

```mermaid
flowchart TD
  NL_Security[""SecurityPolicyHandler""] --> Code_Security[""SECURITY.md""]
  NL_Candidate[""SourceCandidateWorkflow""] --> Code_Candidate[""scripts/source-candidate.mjs""]
  NL_Extraction[""SharedSourceBaseline""] --> Code_Extraction[""release/extraction.json""]
  NL_Tools[""EmbeddedToolArtifactManager""] --> Code_Tools[""scripts/lib/mcode-tools-artifact.mjs""]
```
*Diagram 2: Mapping security and release policies to automated code modules.*

Sources: `[SECURITY.md:1-21]()`, `[docs/open-source-status.md:11-16]()`, `[docs/releasing.md:86-101]()`

---

## 4. Asset Branding and Community Documentation

Branding assets supporting project visualization and compliance badges reside under `docs/assets/`:
- `[README.md:1-27]()` embeds badge graphics such as `docs/assets/license.svg` (representing first-party MIT status) and `docs/assets/node.svg` (designating supported Node.js runtime ranges).
- Community and contributor documentation are indexed via `[docs/README.md:1-27]()`.

Sources: `[README.md:1-27]()`, `[docs/README.md:1-27]()`

---

## 5. Summary Table of Relevant Files

| File Path | Description | Role / Function |
| --- | --- | --- |
| `[LICENSE]()` | MIT License text | Defines legal terms for first-party source code |
| `[LICENSE-STATUS.md]()` | License status & exceptions | Clarifies boundaries between MIT code and third-party forks |
| `[NOTICE]()` | First-party attribution | Establishes copyright metadata |
| `[THIRD_PARTY_NOTICES.md]()` | Third-party component summary | Enumerates external licenses and attributions |
| `[SECURITY.md]()` | Security policy | Outlines reporting instructions and data boundaries |
| `[docs/open-source-status.md]()` | Source status baseline | Documents release targets, component versions, and boundaries |

Sources: `[LICENSE:1-21]()`, `[LICENSE-STATUS.md:1-21]()`, `[NOTICE:1-6]()`, `[THIRD_PARTY_NOTICES.md:1-10]()`, `[SECURITY.md:1-21]()`, `[docs/open-source-status.md:1-25]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [docs/verification.md](docs/verification.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [release/public-source.json](release/public-source.json)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions and explanations of key terms, architectural concepts, and domain-specific vocabulary used across the `minimax-code` (`mcode`) codebase. Each entry details the core implementation context, data flows, and cites primary code entities and files to assist developers navigating the monorepo. This is a LEAF page with no child pages.

---

## mcode

**Definition:**  
The primary project codename and command-line entry point for the MiniMax coding agent. It encapsulates a multi-package monorepo shipping an interactive terminal UI (TUI), headless automation runners, software development kits, and plugin systems [README.md:1-40](), [package.json:1-15]().

**Implementation Insight:**  
- The core binaries and entry points are bundled in `@minimax-ai/code` and resolved via workspace packages under `@mavis/*` [packages/tui/package.json:1-45]().
- Monorepo packages are segregated into pure agent logic (`agent-core`), runtime hosts (`local-runtime-v2`), protocol definitions (`protocol`), and client interfaces (`tui`, `code-sdk`) [package.json:1-36]().

**Key files:**  
- `packages/agent-core`: Pure TypeScript agent evaluation logic [packages/agent-core/src/index.ts:1-34]()
- `packages/local-runtime-v2`: Modern session management and turn execution service [test/vitest-suites.json:8-10]()
- `packages/tui`: Terminal user interface client and application shell [packages/tui/package.json:1-61]()

Sources: [README.md:1-40](), [packages/agent-core/src/index.ts:1-34](), [packages/tui/package.json:1-61]()

---

## ACP (Agent Client Protocol)

**Definition:**  
An adapter protocol enabling external clients, IDEs, and editors to drive the MiniMax agent execution environment remotely via structured RPC communication.

**Context and Usage:**  
- Implemented via `@agentclientprotocol/sdk` bindings inside the TUI and headless packages [packages/tui/package.json:23]().
- Maps editor tool requests and session coordination messages directly onto canonical runtime events.

Sources: [docs/tui-capabilities.md:82-90](), [packages/tui/package.json:23-25]()

---

## TUI (Terminal User Interface)

**Definition:**  
The primary interactive terminal application interface (`mcode`), providing split-pane rendering, differential screen updates, chat management, model pickers, and interactive permission prompts [docs/tui-capabilities.md:1-35]().

**Implementation:**  
- Hosted entirely inside `packages/tui` [packages/tui/package.json:1-61]() using custom reactive terminal engines, virtual screens, and chat controllers.

Sources: [docs/tui-capabilities.md:1-35](), [packages/tui/package.json:1-61]()

---

## Headless

**Definition:**  
An automated, non-interactive execution mode (`mcode exec`) designed for CI pipelines, shell scripting, code review automation, and structured output formatting without screen rendering.

**Details:**  
- Runs turn execution loops directly through the runtime coordinator while bypassing terminal view allocation and rendering buffers.

Sources: [test/vitest-suites.json:82-90](), [docs/tui-capabilities.md:31-32]()

---

## PTC (Programmatic Tool Calling)

**Definition:**  
A default-on tool optimization strategy where the agent writes and executes sandboxed JavaScript code inside an embedded QuickJS WebAssembly worker (`run_code`) to batch multiple file and search queries into a single evaluation step.

**Implementation:**  
- Orchestrated via `ptc-tool-executor.ts` and tool binding modules [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [packages/agent-core/src/tools/ptc.ts:1-25]().

Sources: [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [packages/agent-core/src/tools/ptc.ts:1-25]()

---

## Pi Turn Runner

**Definition:**  
The central agent execution engine responsible for orchestrating a single LLM "turn," managing history cursors, tool dispatching, retry backoffs, and stream completion handlers [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]().

**Implementation Details:**  
- Encapsulated within the `PiTurnRunner` class [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]().
- Manages turn assembly, preemption checking, reply loop guards, and outbound message normalization [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]().

**Key Functions/Classes:**  
- `PiTurnRunner.runTurn(input)` - Main entry point for executing individual conversation turns [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]()
- `newTurn()` - Constructs isolated per-turn state contexts [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]()

Sources: [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50](), [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]()

---

## @mavis/*

**Definition:**  
Workspace-scoped private npm packages representing internal modules within the monorepo [packages/tui/package.json:25-29]().

**Usage:**  
- Used for internal modular boundaries (`@mavis/agent-tools`, `@mavis/config`, `@mavis/local-runtime-v2`, `@mavis/shared`) to enforce dependency direction rules [packages/tui/package.json:25-29]().

Sources: [packages/tui/package.json:25-29](), [package.json:1-36]()

---

## local-runtime vs local-runtime-v2

**Definition and Differences:**  
- `local-runtime`: The legacy host runtime layer supporting older background tasks, persistence schemas, and SQLite state access.
- `local-runtime-v2`: The modern in-process application service layer containing session management, queue coordination, model system catalogs, and advanced compaction strategies [test/vitest-suites.json:8-10]().

Sources: [test/vitest-suites.json:8-10](), [packages/tui/package.json:28]()

---

## Event Bridge

**Definition:**  
A translation subsystem that converts low-level internal runtime events (`AgentEvent`) into standardized, UI-consumable external event streams (`RuntimeEvent[]`) [packages/agent-core/src/event-bridge/bridge.ts:1-40]().

**Implementation:**  
- Implemented in `packages/agent-core/src/event-bridge/bridge.ts` and companion converter modules [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [packages/agent-core/src/event-bridge/converters.ts:1-30]().

Sources: [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [packages/agent-core/src/event-bridge/converters.ts:1-30]()

---

## Compaction & tool_archive

**Definition:**  
- **Compaction:** Automatic token window reduction mechanisms (`AutomaticContextCompactor`) that summarize older conversation history.
- **tool_archive:** A specific compaction strategy that compresses verbose tool output payloads into persistent archive references to save context tokens [packages/local-runtime-v2/package.json:1-20]().

Sources: [test/vitest-suites.json:8](), [packages/local-runtime-v2/package.json:1-20]()

---

## MCP (Model Context Protocol / Managed Connector Protocol)

**Definition:**  
An open integration framework providing connection pools, server name registries, and authentication management for third-party tools and data sources [test/vitest-suites.json:47-62]().

**Implementation:**  
- Implemented across `packages/agent-modules/mcp` and local-runtime-v2 service layers [test/vitest-suites.json:47-62]().

Sources: [test/vitest-suites.json:47-62]()

---

## Plugin Hooks

**Definition:**  
Lifecycle interception points allowing external extensions or plugins to hook into turn assembly, permission checks, and event processing [docs/hooks.md:1-30]().

**Implementation:**  
- Managed via `packages/agent-modules/plugin-hooks` with capability attribution tracking [packages/agent-core/src/event-bridge/plugin-capability-attribution.ts:1-20]().

Sources: [docs/hooks.md:1-30](), [packages/agent-core/src/event-bridge/plugin-capability-attribution.ts:1-20]()

---

## Runaway Guard

**Definition:**  
A safety module that tracks and terminates runaway command execution loops or infinite reasoning recursion [test/vitest-suites.json:63]().

**Implementation:**  
- Tested and executed via `packages/agent-modules/runaway-guard` [test/vitest-suites.json:63]().

Sources: [test/vitest-suites.json:63]()

---

## System Reminder

**Definition:**  
An agent module that injects contextual policy reminders, time updates, or operating instructions into prompt sequences during turn assembly.

Sources: [test/vitest-suites.json:80]()

---

## Lease Broker

**Definition:**  
A local coordination service that issues and manages short-lived OAuth token leases for isolated tool subprocesses [packages/mcode-tools-host/test/unit/lease-broker.test.ts:1-20]().

**Implementation:**  
- Built on top of `oauth-lease-protocol` in `packages/mcode-tools-host` [test/vitest-suites.json:42]().

Sources: [test/vitest-suites.json:42](), [packages/tui/package.json:42-44]()

---

## Public-Source Inventory

**Definition:**  
A strict JSON whitelist file (`release/public-source.json`) defining all source files permitted for public distribution and open-source sync [release/public-source.json:1-30](), [scripts/source-inventory.mjs:1-40]().

Sources: [release/public-source.json:1-30](), [scripts/source-inventory.mjs:1-40]()

---

## Standalone Boundary

**Definition:**  
A build-time verification rule enforcing that distribution packages compile and execute without importing undeclared host dependencies, validated via `check:standalone` [package.json:20]().

Sources: [package.json:20]()

---

## Skills

**Definition:**  
Modular capability scripts and guidelines stored in `.agents/skills/` that provide domain-specific workflows for the agent [release/public-source.json:4-8]().

Sources: [release/public-source.json:4-8]()

---

## BYOK (Bring Your Own Key)

**Definition:**  
A configuration mode enabling users to provide their own custom API keys for OpenAI, Anthropic, or Gemini endpoints instead of utilizing managed MiniMax accounts [docs/tui-capabilities.md:84-85]().

Sources: [docs/tui-capabilities.md:84-85](), [package.json:6](), [test/vitest-suites.json:77]()

---

## stream-json

**Definition:**  
A structured newline-delimited JSON output protocol (`--output-format=stream-json`) emitted by headless execution modes and consumed by programmatic SDKs like `minimax-code-sdk` [packages/code-sdk-python/README.md:5-10]().

Sources: [packages/code-sdk-python/README.md:5-10]()

---

## Thread / Turn

**Definition:**  
- **Thread:** A persistent session container bound to a working directory (`cwd`) and conversation history.  
- **Turn:** A discrete execution cycle where user inputs are evaluated by the model and tools are invoked.

Sources: [packages/code-sdk-python/README.md:30-50](), [packages/agent-core/src/pi-turn-runner/turn.ts:1-30]()

---

## OSC 7501

**Definition:**  
A terminal program status escape sequence (`app=mcode`) emitted by the TUI to report working, idle, error, or input-blocked states to supporting terminal emulators [docs/tui-capabilities.md:20-35]().

Sources: [docs/tui-capabilities.md:20-35]()

---

## Bridging Natural Language Space to Code Entity Space

### Core Architecture Entity Mapping Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NL1["Pi Turn Runner"]
    NL2["Event Bridge"]
    NL3["Local Runtime V2"]
    NL4["Lease Broker"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE1["PiTurnRunner (packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts)"]
    CE2["EventBridge (packages/agent-core/src/event-bridge/bridge.ts)"]
    CE3["LocalRuntime (packages/local-runtime-v2/src/service/)"]
    CE4["LeaseBroker (packages/mcode-tools-host/src/lease-broker.ts)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50](), [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [test/vitest-suites.json:8-10](), [test/vitest-suites.json:42]()

### Runtime and Tooling Entity Mapping Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace2["Natural Language Space"]
    NL5["Programmatic Tool Calling"]
    NL6["Plugin Hooks"]
    NL7["Public-Source Inventory"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
    CE5["PtcToolExecutor (packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts)"]
    CE6["PluginHooksModule (packages/agent-modules/plugin-hooks/)"]
    CE7["SourceInventory (scripts/source-inventory.mjs)"]
    end

    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
```

Sources: [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [scripts/source-inventory.mjs:1-40](), [test/vitest-suites.json:63]()

---

## Glossary Summary Table

| Term | Description | Key Code / File Location |
| :--- | :--- | :--- |
| `mcode` | Shorthand for MiniMax coding agent codebase | [package.json:1-36]() |
| `ACP` | Agent Client Protocol adapter | [packages/tui/package.json:23]() |
| `TUI` | Terminal User Interface interactive app | [docs/tui-capabilities.md:1-35]() |
| `headless` | Non-interactive execution mode | [docs/tui-capabilities.md:31-32]() |
| `PTC` | Programmatic Tool Calling mechanism | [packages/agent-core/src/tools/ptc.ts:1-25]() |
| `Pi Turn Runner` | Core turn execution engine | [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]() |
| `@mavis/*` | Workspace-scoped internal packages | [packages/tui/package.json:25-29]() |
| `local-runtime-v2` | Modern in-process session and turn host | [test/vitest-suites.json:8-10]() |
| `event bridge` | Converts internal events to RuntimeEvents | [packages/agent-core/src/event-bridge/bridge.ts:1-40]() |
| `compaction` | Automatic context window management | [test/vitest-suites.json:8]() |
| `tool_archive` | Compaction strategy for old tools | [packages/local-runtime-v2/package.json:1-20]() |
| `MCP` | Model Context Protocol service integration | [test/vitest-suites.json:47-62]() |
| `plugin hooks` | Extension points for runtime behavior | [docs/hooks.md:1-30]() |
| `runaway guard` | Execution loop prevention guard | [test/vitest-suites.json:63]() |
| `system reminder` | System prompt injection mechanism | [test/vitest-suites.json:80]() |
| `lease broker` | Short-lived token leasing service | [test/vitest-suites.json:42]() |
| `public-source inventory` | Whitelist of distributed source files | [release/public-source.json:1-30]() |
| `standalone boundary` | Build dependency boundary verification | [package.json:20]() |
| `skills` | Domain-specific agent modules / guides | [release/public-source.json:4-8]() |
| `BYOK` | Bring Your Own Key model provider config | [docs/tui-capabilities.md:84-85]() |
| `stream-json` | Structured CLI event output protocol | [packages/code-sdk-python/README.md:5-10]() |
| `Thread / Turn` | Conversation session & execution cycle | [packages/agent-core/src/pi-turn-runner/turn.ts:1-30]() |
| `OSC 7501` | Terminal program status escape sequence | [docs/tui-capabilities.md:20-35]() |

Sources: [package.json:1-36](), [packages/tui/package.json:23-29](), [docs/tui-capabilities.md:1-85]()