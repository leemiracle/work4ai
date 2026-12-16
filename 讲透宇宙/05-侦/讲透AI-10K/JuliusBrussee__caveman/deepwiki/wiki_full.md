# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/AUTO-BENCHMARK.md](docs/AUTO-BENCHMARK.md)
- [docs/HONEST-NUMBERS.md](docs/HONEST-NUMBERS.md)
- [docs/README.md](docs/README.md)
- [docs/technical/sdks-and-packages.md](docs/technical/sdks-and-packages.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [packages/sdk/python/AGENTS.md](packages/sdk/python/AGENTS.md)
- [packages/sdk/python/CLAUDE.md](packages/sdk/python/CLAUDE.md)
- [packages/sdk/python/README.md](packages/sdk/python/README.md)
- [packages/sdk/python/caveman_cloud/middleware/__init__.py](packages/sdk/python/caveman_cloud/middleware/__init__.py)
- [packages/sdk/python/pyproject.toml](packages/sdk/python/pyproject.toml)
- [packages/sdk/python/tests/test_middleware.py](packages/sdk/python/tests/test_middleware.py)
- [packages/sdk/typescript/AGENTS.md](packages/sdk/typescript/AGENTS.md)
- [packages/sdk/typescript/CLAUDE.md](packages/sdk/typescript/CLAUDE.md)
- [packages/sdk/typescript/README.md](packages/sdk/typescript/README.md)
- [packages/sdk/typescript/src/index.ts](packages/sdk/typescript/src/index.ts)
- [packages/sdk/typescript/src/middleware/index.ts](packages/sdk/typescript/src/middleware/index.ts)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [skills/caveman/README.md](skills/caveman/README.md)
- [skills/megacave/README.md](skills/megacave/README.md)
- [skills/ultracave/README.md](skills/ultracave/README.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/skill-status-wording.test.mjs](tests/installer/skill-status-wording.test.mjs)

</details>



The **caveman** project is a multi-layered token-reduction system designed for AI coding agents across 30+ platforms [README.md:11](). It reduces LLM costs and latency through prompt styling, structural engine compression, and traffic interception [README.md:75-88]().

The system operates across three primary layers:
1. **Skill Layer:** A controlled-English prompt style (`SKILL.md`) that makes agents write shorter responses while preserving code, commands, paths, and errors [README.md:102-111]().
2. **Engine Layer:** A Go-based structural compression engine that shrinks inputs (JSON, logs, tool outputs, source files) before they reach the model [README.md:79-82](), [CLAUDE.md:89]().
3. **Proxy/CLI Layer:** A byte-safe reverse proxy (`proxy/`) and CLI wrapper (`packages/cli/`) that handle routing, caching, and token metering [CLAUde.md:84-89]().

### System Architecture & Code Mapping

The following diagram bridges natural language configuration to the underlying codebase entities.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["caveman-mode"] --> B["/caveman-trigger"]
        C["Token-Savings"] --> D["/caveman-stats"]
    end

    subgraph "Code-Entity-Space"
        E["skills/caveman/SKILL.md"]
        F["engine/"]
        G["proxy/"]
        H["installer/install.js"]
        I["src/hooks/caveman-activate.js"]
        J[".claude-plugin/plugin.json"]
    end

    B --> I
    J --> I
    I --> E
    E --> G
    G --> F
    H --> I

    style E stroke-width:4px
    style F stroke-width:4px
```
Sources: [README.md:75-88](), [CLAUDE.md:60-121](), [.claude-plugin/plugin.json:10-21]()

---

### Three-Layer Compression Model

Caveman optimizes both the agent's output and its input context using distinct mechanisms:

| Layer | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Skill Layer** | Output prose reduction | `skills/caveman/SKILL.md`, `src/hooks/caveman-activate.js` [CLAUDE.md:78-121]() |
| **Engine Layer** | Input structural compression | `engine/detect.go`, `engine/compressors/` [CLAUDE.md:89]() |
| **Proxy & CLI Layer** | Traffic interception & routing | `proxy/`, `packages/cli/`, `installer/install.js` [CLAUDE.md:60-89]() |

Sources: [CLAUDE.md:60-89](), [CLAUDE.md:121]()

---

### Navigation & Child Pages

To explore specific subsystems in detail, consult the child pages:

- **[Getting Started](#1.1)** — Installation shims (`install.sh`, `install.ps1`), unified Node installer (`installer/install.js`), and agent onboarding. See [INSTALL.md:1-36](), [install.sh:1-30](), [install.ps1:1-30]().
- **[Core Concept: Token Compression](#1.2)** — Prompt compression philosophy, prompt intensity levels (`caveman`, `ultracave`, `megacave`), and the `Auto-Clarity` safety override. See [README.md:102-111](), [skills/caveman/README.md:1-35]().
- **[Repository Layout & Build Registries](#1.3)** — Monorepo layout (`engine/`, `proxy/`, `packages/`, `skills/`, `installer/`), compiled registries, and synchronization patterns. See [CLAUDE.md:46-122]().

Sources: [INSTALL.md:1-36](), [README.md:102-111](), [CLAUDE.md:46-122]()

---

### Operational Flow

The following sequence illustrates how a user request traverses the prompt and engine layers.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Claude Code / Cursor"
    participant Proxy as "proxy/"
    participant Engine as "engine/"
    participant LLM as "Anthropic / OpenAI"

    User->>Agent: "Fix bug in auth.js"
    Agent->>Proxy: "Request (Context + Prompt)"
    Proxy->>Engine: "detect.go / Compressors"
    Note over Engine: Structural compression (JSON/Code)
    Engine-->>Proxy: "Compressed Payload"
    Proxy->>LLM: "Payload + SKILL.md Instructions"
    LLM-->>Proxy: "Terse Caveman Response"
    Proxy-->>Agent: "Terse Response"
    Agent-->>User: "Terse Response"
```
Sources: [README.md:75-88](), [CLAUDE.md:84-90]()

---

### Key Performance Indicators

- **Output Token Reduction:** ~3% to 35%+ depending on the mode (`caveman` vs `ultracave` vs `megacave`) [skills/caveman/README.md:10]().
- **Input Token Reduction:** ~33.2% fewer input tokens across benchmarked session fixtures [README.md:16]().
- **Code Fidelity:** 100% preservation of code blocks, paths, numbers, and error messages [README.md:111]().

Sources: [README.md:16](), [README.md:111](), [skills/caveman/README.md:10]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)

</details>



This page provides a technical guide for installing, activating, and configuring `caveman` across all supported host platforms and agent runtimes. It covers the lightweight bootstrap shims, the unified cross-platform Node installer, the `@caveman-ai/cli` package quickstart (`caveman on`, `caveman wrap`), plugin marketplaces, and first-run onboarding.

---

## 1. Bootstrap Shims & Unified Installer

The installation architecture separates lightweight platform bootstrap shims (`install.sh` and `install.ps1`) from the execution engine (`installer/install.js`) [install.sh:1-20](), [install.ps1:1-20](), [installer/install.js:1-15](). This design ensures a single source of truth for all environment merging, dependency detection, and file operations across macOS, Linux, and Windows, avoiding platform-specific quoting bugs [installer/install.js:4-8]().

### Runtime Detection and Version Enforcement
The bootstrap shims check for a valid Node.js (>=18) or Bun runtime before delegating execution [install.sh:30-52](), [install.ps1:40-63](). When executing via remote curl/PowerShell pipelining, requests are pinned to an immutable release tag (`PINNED_REF`, defaulting to `v4.1.0`) to ensure deterministic installations [install.sh:24-28](), [install.ps1:34-38](), [installer/install.js:43-54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["UserPrompt: curl|bash install one-liner"]
        ["UserPrompt: pwsh install.ps1"]
    end

    subgraph "CodeEntitySpace"
        ["install.sh"]
        ["install.ps1"]
        ["installer/install.js"]
        ["package.json"]
    end

    ["UserPrompt: curl|bash install one-liner"] -- "Executes" --> ["install.sh"]
    ["UserPrompt: pwsh install.ps1"] -- "Executes" --> ["install.ps1"]
    ["install.sh"] -- "ValidatesNodeOrBun" --> ["installer/install.js"]
    ["install.ps1"] -- "ValidatesNodeOrBun" --> ["installer/install.js"]
    ["installer/install.js"] -- "ReadsEngineDeps" --> ["package.json"]
```
Sources: [install.sh:1-53](), [install.ps1:1-64](), [installer/install.js:1-55]()

---

## 2. Unified Installer Options & Flags

`installer/install.js` parses command-line flags via `parseArgs` to support granular configuration, selective agent targeting, dry runs, and safe uninstallation [installer/install.js:90-155]().

| Flag | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `--dry-run` | Evaluates installation steps without writing to disk | [installer/install.js:110-110]() |
| `--only <id>` | Targets a specific coding agent (e.g., `claude`, `codex`, `opencode`) | [installer/install.js:141-146]() |
| `--with-hooks` | Forces standalone hook installation for agent runtimes | [installer/install.js:113-114]() |
| `--with-init` | Injects persistent repository-level rule files via `caveman-init.js` | [installer/install.js:115-115]() |
| `--with-mcp-shrink="<cmd>"` | Registers the `caveman-shrink` proxy for upstream MCP servers | [installer/install.js:104-128]() |
| `--uninstall` / `-u` | Triggers the safe uninstallation and cleanup pipeline | [installer/install.js:134-134]() |

Sources: [installer/install.js:90-155]()

---

## 3. Plugin Marketplaces & Agent Integration

The installer queries installed agents against a PROVIDERS array, deploying skills, marketplace plugins, or native extensions depending on the host capabilities [INSTALL.md:70-91](), [installer/install.js:1-2981]().

### Supported Plugin Channels
* **Claude Code:** Adds the official marketplace and installs the extension: `claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman` [INSTALL.md:72-72]().
* **Gemini CLI:** Installs via native extension URI: `gemini extensions install https://github.com/JuliusBrussee/caveman` [INSTALL.md:73-73]().
* **Opencode / Oh My Pi / OpenClaw / Hermes:** Deploys provider-specific skill adapters and configuration files [INSTALL.md:74-78]().

Sources: [INSTALL.md:70-91](), [installer/install.js:1-2981]()

---

## 4. `@caveman-ai/cli` Quickstart (`caveman on`, `caveman wrap`)

Once installed, the `@caveman-ai/cli` package manages global states, routing, and agent wrapping through its entry router [packages/cli/src/index.ts:1-140]().

* **`caveman on` / `caveman off`**: Toggles specific optimization modules (output, input, waste-fixes, routing, scripts, browse) in global capability configuration [packages/cli/src/modules/apply.ts:1-78]().
* **`caveman wrap <agent>`**: Intercepts agent subprocesses, re-routes base URLs to the local proxy listener (`http://127.0.0.1:8787`), and injects authorization headers or environment configurations [packages/cli/src/index.ts:116-140]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["UserCommand: caveman on routing"]
        ["UserCommand: caveman wrap claude"]
    end

    subgraph "CodeEntitySpace"
        ["packages/cli/src/index.ts"]
        ["packages/cli/src/modules/apply.ts"]
        ["packages/cli/src/modules/registry.ts"]
    end

    ["UserCommand: caveman on routing"] -- "InvokesRouter" --> ["packages/cli/src/index.ts"]
    ["UserCommand: caveman wrap claude"] -- "InvokesRouter" --> ["packages/cli/src/index.ts"]
    ["packages/cli/src/index.ts"] -- "MutatesState" --> ["packages/cli/src/modules/apply.ts"]
    ["packages/cli/src/modules/apply.ts"] -- "ResolvesModule" --> ["packages/cli/src/modules/registry.ts"]
```
Sources: [packages/cli/src/index.ts:1-140](), [packages/cli/src/modules/apply.ts:1-78](), [packages/cli/src/modules/registry.ts:1-30]()

---

## 5. First-Run Onboarding (`caveman setup`)

The post-install phase hands execution over to the CLI's first-run wizard (`caveman setup`), which inspects available binaries, evaluates local runtime ports, and registers state [packages/cli/tests/onboard-setup.runtime.mjs:1-39]().

* **Interactive vs. Non-Interactive (`--yes`)**: In non-interactive environments (or CI runners), `setup --yes` prints the execution plan and applies all modules and detected agent bindings without blocking on prompt inputs [packages/cli/tests/onboard-setup.runtime.mjs:1-30]().
* **Runtime & Hook Validation**: Verifies Node.js 22.13+ runtime requirements for advanced proxy routing, and reminds agents like Codex to trust hook permissions within `/hooks` [packages/cli/tests/onboard-setup.runtime.mjs:42-57]().

Sources: [packages/cli/tests/onboard-setup.runtime.mjs:1-39]()

---

# Page: Core Concept: Token Compression

# Core Concept: Token Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AUTO-BENCHMARK.md](docs/AUTO-BENCHMARK.md)
- [docs/HONEST-NUMBERS.md](docs/HONEST-NUMBERS.md)
- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/README.md](skills/caveman/README.md)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/README.md](skills/megacave/README.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/README.md](skills/ultracave/README.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/installer/skill-status-wording.test.mjs](tests/installer/skill-status-wording.test.mjs)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



The fundamental philosophy of **caveman** is that LLM verbosity is often a byproduct of alignment training rather than technical necessity. By enforcing a "smart caveman" linguistic style, the system reduces output tokens significantly without compromising technical accuracy or reasoning quality [skills/caveman/SKILL.md:11-14](), [docs/HONEST-NUMBERS.md:1-12]().

## Purpose and Scope

The goal of token compression in this project is to optimize the output and input pathways of AI coding agents across multiple architectural layers. This page details the implementation of linguistic constraints, the hierarchy of intensity levels, the Auto-Clarity safety overrides, and the core distinction between skill-layer style compression and engine-layer structural compression [skills/caveman/SKILL.md:1-89](), [docs/HONEST-NUMBERS.md:8-11]().

Caveman operates as a multi-layer model:
1. **Skill-Layer (Prompt Style)**: Linguistic rules defined in `skills/caveman/SKILL.md` and compiled into agent registries (`packages/cli/src/agent-skills.generated.ts`) that govern how the model speaks and formats responses [packages/cli/src/agent-skills.generated.ts:1-12](), [skills/caveman/SKILL.md:1-89]().
2. **Engine-Layer (Structural Compression)**: Local detection, structural serialization, Content-Addressed Recovery (CCR), and proxy-level interception that compress input context before it reaches provider endpoints [docs/HONEST-NUMBERS.md:8-11]().

Sources: [skills/caveman/SKILL.md:1-89](), [packages/cli/src/agent-skills.generated.ts:1-12](), [docs/HONEST-NUMBERS.md:8-11]()

---

## Skill-Layer vs. Engine-Layer Compression

A critical distinction in the architecture is separating prompt-style output compression from structural input compression.

| Dimension | Skill-Layer (`skills/caveman/SKILL.md`) | Engine-Layer (`engine/`, `proxy/`) |
| :--- | :--- | :--- |
| **Target** | Model **output** (responses generated by the LLM) [docs/HONEST-NUMBERS.md:7-11]() | Model **input** (prompts, files, tool outputs, context) [docs/HONEST-NUMBERS.md:7-11]() |
| **Mechanism** | Instruction tuning via system prompts, rules, and markdown skill definitions [skills/caveman/SKILL.md:1-89]() | Byte-level parsing, classification, tree-sitter analysis, and CCR storage [docs/HONEST-NUMBERS.md:7-11]() |
| **Recovery** | None required (prose remains human-readable natural language) [skills/caveman/SKILL.md:11-14]() | Byte-exact recovery via CCR handles and Content-Addressed Recovery stores [docs/HONEST-NUMBERS.md:7-11]() |

### Linguistic Compression Pipeline

The following diagram bridges the Natural Language Space to the Code Entity Space, showing how runtime prompt invocations map to compiled skill definitions and rule files.

**Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["UserPrompt"] --> ["LLMReasoning"]
        ["LLMReasoning"] --> ["VerboseOutput"]
    end

    subgraph "Code_Entity_Space"
        ["skills/caveman/SKILL_md"] --> ["packages/cli/src/agent_skills_generated_ts"]
        ["src/tools/caveman_init_js"] --> ["src/rules/caveman_activate_md"]
        ["VerboseOutput"] --> ["ApplyRules"]
        ["ApplyRules"] --> ["skills/caveman/SKILL_md"]
    end

    subgraph "Compressed_Output"
        ["CompressedCavemanOutput"]
    end

    ["VerboseOutput"] --> ["ApplyRules"]
    ["ApplyRules"] --> ["CompressedCavemanOutput"]
```
Sources: [skills/caveman/SKILL.md:1-89](), [packages/cli/src/agent-skills.generated.ts:1-12](), [src/tools/caveman-init.js:19-39]()

---

## Smart Caveman Principle & Linguistic Rules

The "Smart Caveman" principle mandates that while conversational ceremony is eliminated, technical integrity must remain intact [skills/caveman/SKILL.md:11-14]().

### Core Linguistic Rules

| Rule | Directive | Constraints & Examples |
| :--- | :--- | :--- |
| **1. Answer First** | Lead with the core answer [skills/caveman/SKILL.md:30-35]() | Pattern: `[thing] [action] [reason]. [next step].` Avoid "Sure, I'd be happy to help..." [skills/caveman/SKILL.md:30-35]() |
| **2. Kill Ceremony** | Remove all pleasantries [skills/caveman/SKILL.md:37-40]() | No greetings, hedging, recaps, closers, or filler words (`just`, `really`, `basically`, `actually`) [skills/caveman/SKILL.md:37-40]() |
| **3. Short Words** | Use concise standard terminology [skills/caveman/SKILL.md:41-44]() | Use `fix` instead of `implement a solution for`. Standard acronyms (DB, API) allowed; invented abbreviations (`cfg`, `impl`) forbidden [skills/caveman/SKILL.md:41-44]() |
| **4. Articles Optional** | Drop determiners when readable [skills/caveman/SKILL.md:45-51]() | Omit `a`/`an`/`the` in one-pass fragments. Never drop `not`/`never`/`no`/`only`/`except` [skills/caveman/SKILL.md:45-51]() |
| **5. Payload Verbatim** | Protect technical artifacts [skills/caveman/SKILL.md:56-59]() | Code blocks, paths, API names, numbers, and error strings remain unchanged [skills/caveman/SKILL.md:56-59]() |

Sources: [skills/caveman/SKILL.md:30-59]()

### System Entity Mapping

This diagram maps system concepts to code entities across the repository.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        ["skills/caveman/SKILL_md"]
        ["skills/caveman-help/SKILL_md"]
        ["src/tools/caveman-init_js"]
        ["packages/cli/src/agent-skills.generated.ts"]
    end

    subgraph "System_Concepts"
        ["ActivationTrigger"] --> ["skills/caveman/SKILL_md"]
        ["IntensityModes"] --> ["skills/caveman-help/SKILL_md"]
        ["AutoClaritySafety"] --> ["src/tools/caveman-init_js"]
        ["AgentRegistration"] --> ["packages/cli/src/agent-skills.generated.ts"]
    end
```
Sources: [skills/caveman/SKILL.md:1-15](), [skills/caveman-help/SKILL.md:1-22](), [src/tools/caveman-init.js:1-40](), [packages/cli/src/agent-skills.generated.ts:1-15]()

---

## Intensity Levels

Compression intensity is configurable across three primary tiers, supporting different degrees of grammatical stripping [skills/caveman-help/SKILL.md:12-19](), [skills/caveman/README.md:12-21]().

| Mode | Command Trigger | Description |
| :--- | :--- | :--- |
| **caveman** | `/caveman` | Default voice. Answer first, fluff eliminated, technical facts preserved [skills/caveman-help/SKILL.md:16](). |
| **ultracave** | `/ultracave` (alias `/caveman ultra`) | Maximum compression. Grammar stripped, fragments utilized, each fact stated once [skills/caveman-help/SKILL.md:17]() |
| **megacave** | `/megacave` (alias `/caveman wenyan`) | Classical Chinese (`文言文`) register. Minimal characters while keeping technical terms verbatim [skills/caveman-help/SKILL.md:18]() |

Sources: [skills/caveman-help/SKILL.md:12-19](), [skills/caveman/README.md:12-21]()

---

## Auto-Clarity Safety Override

To prevent catastrophic misunderstandings, the model automatically overrides compression and reverts to standard prose under specific safety boundaries defined in `skills/caveman/SKILL.md` and `src/tools/caveman-init.js` [skills/caveman/SKILL.md:72-83](), [src/tools/caveman-init.js:35]().

*   **Security Warnings**: Critical vulnerabilities or security flaws [skills/caveman/SKILL.md:76]().
*   **Irreversible Actions**: Destructive operations requiring explicit confirmation (e.g., database drops) [skills/caveman/SKILL.md:77]().
*   **Ambiguous Sequences**: Multi-step instructions where fragmented syntax risks scrambled execution order [skills/caveman/SKILL.md:78]().
*   **User Confusion**: When the user expresses confusion or repeats a question [skills/caveman/SKILL.md:79]().
*   **Persisted Artifacts**: Code comments, documentation, pull request descriptions, and commits written outside chat [skills/caveman/SKILL.md:80]().

Sources: [skills/caveman/SKILL.md:72-83](), [src/tools/caveman-init.js:35]()

---

# Page: Repository Layout & Build Registries

# Repository Layout & Build Registries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/sync-skill.yml](.github/workflows/sync-skill.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSING.md](LICENSING.md)
- [agents/check-profile-scope.mjs](agents/check-profile-scope.mjs)
- [agents/compile.mjs](agents/compile.mjs)
- [agents/profiles/schema.json](agents/profiles/schema.json)
- [agents/reserved-verbs.json](agents/reserved-verbs.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [packages/cli/src/reserved-verbs.generated.ts](packages/cli/src/reserved-verbs.generated.ts)
- [packages/cli/tests/agent-registry.runtime.mjs](packages/cli/tests/agent-registry.runtime.mjs)
- [packages/cli/tests/config-file-injection.runtime.mjs](packages/cli/tests/config-file-injection.runtime.mjs)
- [scripts/build-release-binaries.mjs](scripts/build-release-binaries.mjs)
- [tests/installer/agent-registry-scope.test.mjs](tests/installer/agent-registry-scope.test.mjs)
- [tests/installer/release-binaries.test.mjs](tests/installer/release-binaries.test.mjs)

</details>



This page maps the `caveman` monorepo layout, details the build-time compiler (`agents/compile.mjs`) for declarative agent registries, and documents the single-source-of-truth sync pattern that keeps skill assets and distribution zip archives consistent across plugins.

---

## 1. Monorepo Directory Layout

The repository is structured as a monorepo containing Go engines, Node/TypeScript CLI packages, Python compression helpers, extension manifests, and cross-platform installers. 

```mermaid
graph TD
    Root["Root Repository (.)"] --> Engine["engine/ (Structural Compression Go Core)"]
    Root --> Proxy["proxy/ (Byte-Safe Gateway & Route Pool)"]
    Root --> Packages["packages/ (TypeScript SDK, CLI, Middleware)"]
    Root --> Skills["skills/ (SKILL.md Definitions & Behaviors)"]
    Root --> Installer["installer/ (Cross-Platform Bootstrap Shims)"]
    Root --> Agents["agents/ (Declarative Agent Profiles & Compiler)"]
    Root --> Mem["mem/ (Durable BM25 Memory Store)"]
    Root --> Browse["browse/ (Chrome CDP MCP Server)"]
    Root --> Shrink["shrink/ (Tool Catalog Compressor)"]
    Root --> Mcp["mcp/ (Caveman MCP Tool Server)"]
    Root --> Shared["shared/ (Contracts, Schemas & Pricing Catalogs)"]

    Engine --> TreeSitter["engine/compressors/ (Tree-Sitter CGO/NOCGO)"]
    Proxy --> Gateway["proxy/internal/translate (Wire Protocol Translation)"]
    Packages --> CliPkg["packages/cli/ (CLI Router & Modules)"]
    Installer --> Shims["install.sh / install.ps1 (Bootstrap & Discovery)"]

    classDef default stroke:#000,fill:none;
```

### Directory Breakdown
- `engine/`: Core Go structural compression engine, content classifiers `engine/detect.go`, and content-addressed recovery store `engine/ccr` [Dockerfile:22] [scripts/build-release-binaries.mjs:13].
- `proxy/`: Byte-safe reverse proxy (`proxy/cmd/caveman-proxy`), provider adapters (`proxy/providers/`), prefix cache monitors, and SQLite stats accounting [Dockerfile:24] [scripts/build-release-binaries.mjs:12].
- `packages/`: Multi-language and framework integration packages, specifically `@caveman-ai/cli` (`packages/cli/`), SDKs, and framework middleware (`packages/middleware/`).
- `skills/`: The master repository of prompt-style compression definitions, including `skills/caveman/`, `skills/ultracave/`, `skills/megacave/`, `skills/cavecrew/`, and workflow companion skills [.github/workflows/sync-skill.yml:7-12].
- `agents/`: Declarative JSON profiles defining how coding agents hook into the gateway, alongside the zero-dependency build-time compiler `agents/compile.mjs` [agents/compile.mjs:1-14].
- `installer/`: Cross-platform installation logic, bootstrap shims (`install.sh`, `install.ps1`), ownership journals, and platform-path verification.
- `mem/`: Durable BM25 memory store (`mem/cmd/cavemem`) with JS/Python clients and MCP support [scripts/build-release-binaries.mjs:15].
- `browse/`: Chrome DevTools Protocol (CDP) MCP server (`browse/cmd/caveman-browse`) featuring accessibility-tree compression [scripts/build-release-binaries.mjs:16].
- `shrink/`: Standalone tool catalog compressor (`shrink/cmd/caveman-shrink`) [scripts/build-release-binaries.mjs:17].
- `mcp/`: Unified MCP tool server (`mcp/cmd/caveman-mcp`) exposing engine retrieval and statistics [scripts/build-release-binaries.mjs:14].
- `shared/`: JSON schemas (`shared/contracts`), validate-schemas scripts, pricing YAML catalogs, and shared helpers (SSRF guards, redaction, AWS credentials) [Dockerfile:25].

Sources: [Dockerfile:22-25](), [scripts/build-release-binaries.mjs:11-18](), [.github/workflows/sync-skill.yml:7-12](), [agents/compile.mjs:1-14]()

---

## 2. Generated Registries & Compilation Pipeline

To keep the CLI zero-dependency at runtime while supporting dynamic provider routing, agent profiles are defined as declarative JSON files under `agents/profiles/*.json` and compiled at build time into embedded TypeScript modules [agents/compile.mjs:1-14].

```mermaid
graph TD
    Schema["agents/profiles/schema.json"] --> Compiler["agents/compile.mjs"]
    Profiles["agents/profiles/*.json"] --> Compiler
    Verbs["agents/reserved-verbs.json"] --> Compiler
    
    Compiler --> AgentsJSON["agents.json (Published Registry)"]
    Compiler --> CliGenerated["packages/cli/src/agents.generated.ts"]
    Compiler --> ReservedGenerated["packages/cli/src/reserved-verbs.generated.ts"]

    classDef default stroke:#000,fill:none;
```

### Compiler Implementation Details
The compiler script `agents/compile.mjs` executes zero-dependency validations against a strict JSON schema (`agents/profiles/schema.json`) [agents/compile.mjs:1-14] [agents/profiles/schema.json:1-8]. 

1. **Wire Protocol Enforcement**: Every profile must declare a supported `wire_protocol` allowlist (`anthropic-messages`, `openai-chat`, `openai-responses`, `gemini-generatecontent`) [agents/compile.mjs:31]. Unknown protocols fail the build immediately (fail-closed, no guessing) [agents/compile.mjs:1-5].
2. **Injection Methods**: Validates injection mechanisms (`env`, `config-env-content`, `config-file`, `native-extension`) [agents/compile.mjs:32]. Native extensions enforce a closed allowlist for hosts (`pi`), assets (`caveman-pi-extension`), and loader flags (`--extension`) [agents/compile.mjs:36-38].
3. **Security Constraints**: Rejects loader-control environment variables (`NODE_OPTIONS`, `LD_PRELOAD`, etc.) and ensures profile paths stay confined within `~/.<id>/` without path traversal (`..`) [agents/compile.mjs:103-117].
4. **Reserved Verbs**: Reads `agents/reserved-verbs.json` and ensures that neither agent identifiers nor binary names collide with CLI router commands [agents/compile.mjs:29] [packages/cli/tests/agent-registry.runtime.mjs:59-69].

Sources: [agents/compile.mjs:1-120](), [agents/profiles/schema.json:1-35](), [packages/cli/tests/agent-registry.runtime.mjs:59-70]()

---

## 3. Single-Source-of-Truth Sync Pattern

Caveman maintains a single-source-of-truth rule for SKILL.md specifications and agent plug-in distribution payloads. Edits to primary source files are automatically mirrored to downstream plugin structures via GitHub Actions.

```mermaid
graph TD
    Source["skills/caveman/SKILL.md"] --> SyncWorkflow[".github/workflows/sync-skill.yml"]
    SourceCompress["skills/caveman-compress/SKILL.md"] --> SyncWorkflow
    SourceCrew["skills/cavecrew/SKILL.md"] --> SyncWorkflow

    SyncWorkflow --> PluginCaveman["plugins/caveman/skills/caveman/SKILL.md"]
    SyncWorkflow --> PluginCompress["plugins/caveman/skills/caveman-compress/"]
    SyncWorkflow --> PluginCrew["plugins/caveman/skills/cavecrew/"]
    SyncWorkflow --> DistZip["dist/caveman.skill (Rebuilt ZIP Archive)"]

    classDef default stroke:#000,fill:none;
```

### Workflow Synchronization Rules
The workflow defined in [.github/workflows/sync-skill.yml]() triggers on pushes to `main` modifying core skill files [,.github/workflows/sync-skill.yml:1-14]:
- **File Mirroring**: Verbatim copies of `SKILL.md` are synchronized into respective plugin directories (`plugins/caveman/skills/caveman/`, `plugins/caveman/skills/ultracave/`, `plugins/caveman/skills/megacave/`) [.github/workflows/sync-skill.yml:36-42].
- **Compressor Sync**: The `caveman-compress` skill directory along with its Python script attachments (`skills/caveman-compress/scripts/**`) is mirrored without renaming or sed replacements [.github/workflows/sync-skill.yml:43-51].
- **Archive Reconstruction**: To prevent stale files from lingering inside distribution bundles, `dist/caveman.skill` is explicitly deleted, recreated, and zipped from the `skills/` directory [.github/workflows/sync-skill.yml:60-65].

Sources: [.github/workflows/sync-skill.yml:1-86]()

---

# Page: Skill Definition & Behavior

# Skill Definition & Behavior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



This page defines the core logic, linguistic constraints, and operational modes of the `caveman` skill. The behavior is governed by a central specification (`SKILL.md`) that instructs the AI agent to prioritize token efficiency without sacrificing technical precision [skills/caveman/SKILL.md:4-5]().

## Core Specification & Architecture

The `caveman` skill is driven by the primary specification in `skills/caveman/SKILL.md`, which serves as the system prompt for prompt-level compression [skills/caveman/SKILL.md:1-9](). The compiler pipeline (`skills/compile.mjs` and `packages/cli/src/agent-skills.generated.ts`) compiles these skill specifications into embedded bundles and IDE rule generators like `src/tools/caveman-init.js` [packages/cli/src/agent-skills.generated.ts:1-12](), [src/tools/caveman-init.js:16-18]().

### Operational Logic Flow

The following diagram illustrates how the `caveman` skill processes a user request from natural language space to code execution space, utilizing rules compiled from `skills/caveman/SKILL.md` and executed via `src/tools/caveman-init.js`.

**Logic Flow: Natural Language to Code Entity Space**
```mermaid
graph TD
    UserPrompt["UserPrompt"] --> TriggerCheck{"TriggerDetected"}
    TriggerCheck -- "Yes (/caveman)" --> LoadSkill["loadSkill(skills/caveman/SKILL.md)"]
    TriggerCheck -- "No" --> NormalMode["NormalResponse"]
    
    LoadSkill --> IntensityCheck{"CheckIntensity"}
    IntensityCheck -- "caveman" --> ApplyFull["ApplyFullRules"]
    IntensityCheck -- "ultracave" --> ApplyUltra["ApplyUltraRules"]
    IntensityCheck -- "megacave" --> ApplyWenyan["ApplyWenyanRules"]
    
    ApplyFull --> SafetyCheck{"AutoClarityOverride"}
    ApplyUltra --> SafetyCheck
    ApplyWenyan --> SafetyCheck
    
    SafetyCheck -- "Yes (Security/Destructive)" --> NormalClarification["NormalLanguageWarning"]
    SafetyCheck -- "No" --> FinalOutput["CompressedTechnicalResponse"]
    
    NormalClarification --> FinalOutput
```
Sources: [skills/caveman/SKILL.md:1-9](), [src/tools/caveman-init.js:16-39](), [packages/cli/src/agent-skills.generated.ts:11-15]()

---

## Modes & Intensity Levels

Caveman supports multiple distinct tiers of compression to balance readability with token savings. The default mode is `caveman` [skills/caveman-help/SKILL.md:16]().

- **caveman**: The standard voice. Answer first, fluff gone, every technical fact kept [skills/caveman/SKILL.md:4-6]().
- **ultracave**: Maximum compression using fragments, stripping grammar and conjunctions where order remains clear [plugins/caveman/skills/ultracave/SKILL.md:4-6]().
- **megacave (wenyan)**: Classical Chinese (`文言文`) register utilizing specialized particles and characters for extreme character-level reduction while keeping technical identifiers verbatim [skills/megacave/SKILL.md:4-6]().

For detailed transformation examples, legacy mode mappings, and grammar rules for each tier, see [Modes & Intensity Levels](#2.1).

Sources: [skills/caveman/SKILL.md:1-7](), [plugins/caveman/skills/ultracave/SKILL.md:1-8](), [skills/megacave/SKILL.md:1-8](), [skills/caveman-help/SKILL.md:14-19]()

---

## Linguistic Rules & Boundaries

The skill follows a strict protocol to ensure that while prose is minimized, technical utility and correctness are preserved [skills/caveman/SKILL.md:11-14]().

- **Stripped**: Articles (`a`, `an`, `the`), conversational fillers, pleasantries, hedging, and repetitive summaries [skills/caveman/SKILL.md:37-40]().
- **Preserved (Payload)**: Code blocks, CLI commands, file paths, numbers, units, API names, error strings, and negations (`not`, `never`, `no`, `only`) [skills/caveman/SKILL.md:47-58]().
- **Auto-Clarity Override**: Automatically temporarily reverts to normal prose for security warnings, irreversible actions, ambiguous step orders, or user confusion [skills/caveman/SKILL.md:72-83]().

For the full breakdown of linguistic rules and protected boundaries, see [Linguistic Rules & Boundaries](#2.2).

Sources: [skills/caveman/SKILL.md:21-60](), [skills/caveman/SKILL.md:72-83]()

---

## Trigger & Command Reference

Activation occurs via slash commands (`/caveman`, `/ultracave`, `/megacave`), natural language intent cues ("talk like caveman", "less tokens"), or automated rule injection via `src/tools/caveman-init.js` [skills/caveman/SKILL.md:5-6](), [src/tools/caveman-init.js:2-6](), [skills/caveman-help/SKILL.md:16-18]().

**Code Entity Space: Hook & State Integration**
```mermaid
graph LR
    subgraph "User Commands"
        Cmd["SlashCommand /caveman"]
        InitScript["src/tools/caveman-init.js"]
    end

    subgraph "Execution Layer"
        RuleBody["RULE_BODY injection"]
        Tracker["caveman-mode-tracker.js"]
        SkillFile["skills/caveman/SKILL.md"]
    end

    subgraph "Agent Integration"
        CursorRules[".cursor/rules/caveman.mdc"]
        WindsurfRules[".windsurf/rules/caveman.md"]
        AgentsMD["AGENTS.md"]
    end

    Cmd --> Tracker
    InitScript --> RuleBody
    RuleBody --> CursorRules
    RuleBody --> WindsurfRules
    RuleBody --> AgentsMD
    Tracker --> SkillFile
```
Sources: [skills/caveman/SKILL.md:5-7](), [src/tools/caveman-init.js:16-39](), [src/tools/caveman-init.js:101-125]()

For a complete reference on activation triggers, slash commands, deactivation sequences, and IDE integration files, see [Trigger & Command Reference](#2.3).

Sources: [skills/caveman/SKILL.md:5-18](), [src/tools/caveman-init.js:1-125](), [skills/caveman-help/SKILL.md:1-35]()

---

## Companion Skills Catalog

Beyond core compression (`caveman`, `ultracave`, `megacave`), the `skills/` tree contains specialized assistant skills such as `caveman-help`, `caveman-learn`, `caveman-commit`, `caveman-review`, and `caveman-compress` [skills/caveman-help/SKILL.md:25-30](), [skills/caveman-learn/SKILL.md:1-5](). These modular skills handle tasks ranging from token sink analysis and consent-gated refactoring to diff summarization and memory offloading [skills/caveman-learn/SKILL.md:6-45]().

For a full tour of the companion skills catalog and workflow integrations, see [Companion Skills Catalog](#2.4).

Sources: [skills/caveman-help/SKILL.md:23-31](), [skills/caveman-learn/SKILL.md:1-10]()

---

# Page: Modes & Intensity Levels

# Modes & Intensity Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/hooks/caveman-activate.js](src/hooks/caveman-activate.js)
- [src/hooks/caveman-config.js](src/hooks/caveman-config.js)
- [src/hooks/caveman-mode-tracker.js](src/hooks/caveman-mode-tracker.js)
- [src/hooks/checksums.sha256](src/hooks/checksums.sha256)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/hooks/statusline-nudge.test.mjs](tests/hooks/statusline-nudge.test.mjs)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mode_tracker.py](tests/test_mode_tracker.py)
- [tests/test_mode_tracker_ruleset.js](tests/test_mode_tracker_ruleset.js)
- [tests/test_repo_local_config.js](tests/test_repo_local_config.js)
- [tests/test_symlink_flag.js](tests/test_symlink_flag.js)
- [tests/verify_repo.py](tests/verify_repo.py)

</details>



This page serves as the technical reference for caveman's primary operational modes (`caveman`, `ultracave`, and `megacave`), legacy mode mapping, grammar rules, and example transformations.

---

## Core Modes and Skill Architecture

Caveman organizes prompt behavior across three primary core skill files (`skills/caveman/SKILL.md`, `skills/ultracave/SKILL.md`, and `skills/megacave/SKILL.md`), supported by runtime configuration handling in `src/hooks/caveman-config.js` and input tracking in `src/hooks/caveman-mode-tracker.js`.

The valid stored IDs and modes recognized by `VALID_MODES` are `off`, `caveman`, `ultracave`, `megacave`, along with the one-shot task modes `commit`, `review`, and `compress` [src/hooks/caveman-config.js:43-46]().

### Primary Mode Definitions

| Mode / Skill ID | Command Trigger | Description & Linguistic Focus |
| :--- | :--- | :--- |
| **`caveman`** | `/caveman` (default) | The standard voice: answer first, fluff removed, every technical fact and exact code/path/error retained [skills/caveman/SKILL.md:4-6](). |
| **`ultracave`** | `/ultracave` (alias `/caveman ultra`) | Maximum grammar stripping: fragments, single-word sufficiency when possible, and stating each fact exactly once [skills/caveman/SKILL.md:19](), [skills/caveman-help/SKILL.md:16-17](). |
| **`megacave`** | `/megacave` (alias `/caveman wenyan`) | Classical Chinese (`文言文`) register: extreme character-level compression (80–90% reduction) while preserving technical terms verbatim [skills/caveman-help/SKILL.md:18](), [skills/megacave/SKILL.md:1-15](). |

**Sources:** [skills/caveman/SKILL.md:1-20](), [src/hooks/caveman-config.js:43-46](), [skills/caveman-help/SKILL.md:14-19]()

---

### Logic Flow and Command Processing

The following diagram illustrates how user commands route through `caveman-mode-tracker.js` and `caveman-config.js` to select the active skill profile and transform responses.

**Diagram: Mode State Transition & Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["User Input: '/caveman ultra'"]
        NaturalResponse["'The component re-renders because of a new reference.'"]
    end

    subgraph "CodeEntitySpace"
        Tracker["src/hooks/caveman-mode-tracker.js"]
        Config["src/hooks/caveman-config.js : canonicalMode()"]
        State["Flag File [.caveman-active]"]
        
        subgraph "TransformationRules"
            CavemanRules["skills/caveman/SKILL.md"]
            UltracaveRules["skills/ultracave/SKILL.md"]
            MegacaveRules["skills/megacave/SKILL.md"]
        end
    end

    UserCmd --> Tracker
    Tracker --> Config
    Config --> State
    State -- "Set to ultracave" --> UltracaveRules
    State -- "Set to megacave" --> MegacaveRules
    State -- "Set to caveman" --> CavemanRules
    NaturalResponse -- "Process via Skill Rules" --> Compressed["'Inline obj prop, new ref, re-render. useMemo.'"]
```
**Sources:** [src/hooks/caveman-mode-tracker.js:1-124](), [src/hooks/caveman-config.js:43-76](), [skills/caveman/SKILL.md:1-89]()

---

## Legacy Mode Mapping & Backward Compatibility

Session files, `.caveman-active` mirrors, config files, and environment variables created prior to the three-skill architecture may reference older intensity levels (`lite`, `full`, `ultra`, `wenyan`, `wenyan-lite`, `wenyan-full`, `wenyan-ultra`). 

To prevent breaking historical session states or configurations, `src/hooks/caveman-config.js` implements `LEGACY_MODES` to map older levels forward to canonical mode identifiers [src/hooks/caveman-config.js:56-60](). Similarly, `src/hooks/caveman-activate.js` provides `FALLBACK_LEGACY_MODES` for degraded environments [src/hooks/caveman-activate.js:81-85]().

| Legacy Term | Mapped Canonical Mode |
| :--- | :--- |
| `lite`, `full` | `caveman` [src/hooks/caveman-config.js:57]() |
| `ultra` | `ultracave` [src/hooks/caveman-config.js:57]() |
| `wenyan`, `wenyan-lite`, `wenyan-full`, `wenyan-ultra` | `megacave` [src/hooks/caveman-config.js:58-60]() |

**Sources:** [src/hooks/caveman-config.js:56-60](), [src/hooks/caveman-activate.js:81-85]()

---

## Linguistic Rules & Grammar Constraints

Regardless of the active intensity mode, caveman enforces strict invariant boundaries to protect technical correctness:

1. **Answer First:** Responses must begin with the direct answer or action, followed by reasoning and next steps (`[thing] [action] [reason]. [next step].`) [skills/caveman/SKILL.md:30-32]().
2. **Kill Ceremony:** No greetings, hedging, pleasantries, recaps, or closing remarks ("Sure!", "Let me", "Hope this helps") [skills/caveman/SKILL.md:37-39]().
3. **Payload Verbatim:** Code blocks, commands, paths, API names, and error strings must remain unaltered [skills/caveman/SKILL.md:56-58]().
4. **Negation Safety:** Never drop words like `not`, `never`, `no`, `only`, or `except`. Clarity overrides aggressive compression [skills/caveman/SKILL.md:45-47]().

**Sources:** [skills/caveman/SKILL.md:28-60]()

---

## Example Transformations & Token Comparisons

The following table contrasts standard responses against compressed transformations across the core operational modes.

| Scenario | Standard Response | Caveman Mode (`caveman`) | Ultra Mode (`ultracave`) |
| :--- | :--- | :--- | :--- |
| **React Re-render** | "Your component re-renders because you create a new object reference each render. Wrap it in `useMemo`." | "New object ref each render. Inline object prop = new ref = re-render. Wrap in `useMemo`." | "Inline obj prop, new ref, re-render. `useMemo`." |
| **DB Pooling** | "Connection pooling reuses open database connections across requests to avoid connection overhead." | "Pool reuse open DB connections across requests. Avoid connection overhead." | "Pool reuse open DB. No per-request handshake." |

**Sources:** [skills/caveman/SKILL.md:30-60](), [skills/ultracave/SKILL.md:1-30]()

---

### Token Compression Pipeline

**Diagram: Token Compression Architecture**
```mermaid
flowchart LR
    Input["Natural Language LLM Context"]
    
    subgraph "ProcessingTier"
        direction TB
        C["caveman Mode: Core Voice & Articles Optional"]
        U["ultracave Mode: Fragments & Single Fact Once"]
        M["megacave Mode: Classical Chinese 文言文"]
    end

    Input --> C
    Input --> U
    Input --> M

    C --> OutC["~65% Savings"]
    U --> OutU["~75% Savings"]
    M --> OutM["~85% Savings"]
```
**Sources:** [skills/caveman/SKILL.md:1-89](), [skills/ultracave/SKILL.md:1-40](), [skills/megacave/SKILL.md:1-40]()

---

## Persistence, Tracking, & Overrides

*   **Session Persistence:** Active modes persist across the session until explicitly altered or terminated via `"stop caveman"` or `"normal mode"` [skills/caveman/SKILL.md:15-17]().
*   **Independent One-Shot Modes:** Specialized tasks like `/caveman-commit` or `/caveman-review` temporarily switch context, caching the previous prose mode in `.caveman-active.prev` via `src/hooks/caveman-mode-tracker.js` for automatic restoration on the subsequent prompt [src/hooks/caveman-mode-tracker.js:112-114]().
*   **Auto-Clarity Safety Override:** The system automatically reverts to standard prose for security warnings, irreversible actions, complex multi-step ordering, or when user confusion is detected [skills/caveman/SKILL.md:72-81]().

**Sources:** [skills/caveman/SKILL.md:15-82](), [src/hooks/caveman-mode-tracker.js:109-124]()

---

# Page: Linguistic Rules & Boundaries

# Linguistic Rules & Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



This page specifies the linguistic constraints and operational boundaries of the `caveman` skill defined in `skills/caveman/SKILL.md` and compiled into `packages/cli/src/agent-skills.generated.ts`. It details the transformation logic used to reduce token consumption, what payload elements are preserved verbatim, and the Auto-Clarity safety override governing destructive or ambiguous operations.

## Core Transformation Logic

The `caveman` skill filters natural language through a "Smart Caveman" persona. It prioritizes technical substance while aggressively stripping grammatical overhead to achieve high token reduction, grounded in a Simplified Technical English (ASD-STE100) floor [skills/caveman/SKILL.md:11-13](), [skills/caveman/SKILL.md:52-54]().

### Stripping Rules (Destructive)
The system identifies and removes linguistic categories that do not contribute to the technical payload of a response.

| Category | Items to Strip | Example Transformation |
| :--- | :--- | :--- |
| **Articles** | a, an, the | "The bug is in the code" → "Bug in code" [skills/caveman/SKILL.md:45-47]() |
| **Fillers** | just, really, basically, actually, simply | "Basically, it just works" → "It works" [skills/caveman/SKILL.md:37-39]() |
| **Pleasantries** | sure, certainly, of course, happy to help | "Sure! I'd be happy to help" → [REMOVED] [skills/caveman/SKILL.md:37-39]() |
| **Hedging** | "It might be worth considering", "I think" | "I think you should fix X" → "Fix X" [skills/caveman/SKILL.md:37-39]() |
| **Synonyms** | Verbose phrasing, e.g., "implement a solution for" | "Implement a solution for X" → "Fix X" [skills/caveman/SKILL.md:41-43]() |
| **Narration** | Tool-call descriptions, preamble, progress notes | "I am now calling the read_file tool..." → [REMOVED] [skills/caveman/SKILL.md:60-62]() |
| **Arrows** | Causal arrows (`→`) at standard caveman level | Prohibited in standard mode; reserved for raw notation [skills/caveman/SKILL.md:41-43]() |

**Sources:** [skills/caveman/SKILL.md:37-47](), [skills/caveman/SKILL.md:60-62](), [packages/cli/src/agent-skills.generated.ts:11-145]()

### Preservation Rules (Non-Destructive)
To maintain 100% technical accuracy, specific payload entities are strictly exempt from compression.

*   **Technical Terms:** API names, CLI commands, and technical identifiers remain exact [skills/caveman/SKILL.md:56-58]().
*   **Error Messages:** Quoted error strings are preserved verbatim (shortest decisive line only) [skills/caveman/SKILL.md:56-58]().
*   **Code Blocks:** Content inside triple backticks is left unchanged [skills/caveman/SKILL.md:56-58]().
*   **Code Changes:** Code diffs shown in chat include changed lines plus 1-2 lines of context, preserving existing comments [skills/caveman/SKILL.md:56-58]().
*   **Standard Acronyms:** DB, API, HTTP are permitted; custom abbreviations (`cfg`, `impl`, `fn`) are prohibited [skills/caveman/SKILL.md:41-43]().
*   **Negations:** Words like `not`, `never`, `no`, `only`, and `except` are never dropped [skills/caveman/SKILL.md:45-47]().
*   **Numbers & Units:** Exact numeric values and units remain intact [skills/caveman/SKILL.md:45-47]().

**Sources:** [skills/caveman/SKILL.md:41-58](), [packages/cli/src/agent-skills.generated.ts:11-145]()

## System Data Flow: Language Processing & Code Space

The following diagram bridges "Natural Language Space" to "Code Entity Space" by mapping system execution components (`skills/caveman/SKILL.md`, `packages/cli/src/agent-skills.generated.ts`, and `src/tools/caveman-init.js`) to linguistic processing boundaries.

**Diagram: NaturalLanguageToCodeEntityPipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["UserPrompt"] --> B["LLMContext"]
        B -- "Loads" --> C["SKILL_md_Rules"]
    end

    subgraph "ProcessingLogic" ["Processing Logic"]
        C -- "Extracts" --> D["RuleBodyExtraction"]
        D -- "Strips Articles/Fillers" --> E["LinguisticStripper"]
        D -- "Evaluates Floor" --> F{"IsPayloadEntity?"}
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        F -- "Yes (Code/Error/Path/Number)" --> G["PreservationMode_Verbatim"]
        F -- "No (Prose Explanation)" --> H["CavemanMode_Intensity"]
        G & H -- "Renders" --> I["FinalResponseOutput"]
    end
    
    style G stroke-width:2px,stroke-dasharray: 5 5
    style H stroke-width:2px
```
**Sources:** [skills/caveman/SKILL.md:11-58](), [packages/cli/src/agent-skills.generated.ts:11-145](), [src/tools/caveman-init.js:19-39]()

## Auto-Clarity Override

The `Auto-Clarity` mechanism is a safety protocol specified in `skills/caveman/SKILL.md` and embedded via `src/tools/caveman-init.js` that forces models to temporarily abandon caveman-speak for high-stakes or ambiguous operations [skills/caveman/SKILL.md:72-83](), [src/tools/caveman-init.js:35-35]().

### Trigger Conditions
The model must revert to plain prose when encountering:
1.  **Security Warnings:** Critical vulnerabilities or security patches [skills/caveman/SKILL.md:76-76]().
2.  **Irreversible Actions:** Deleting databases, dropping tables, or force-pushing; requires confirmation in full sentences first [skills/caveman/SKILL.md:77-77]().
3.  **Step Order Ambiguity:** Situations where fragmenting step order could scramble execution sequence [skills/caveman/SKILL.md:78-78]().
4.  **User Confusion:** If the user is confused or repeats the question [skills/caveman/SKILL.md:79-79]().
5.  **External Persistence:** Code, comments, commits, docs, issues, PRs, tickets, or third-party messages written outside chat [skills/caveman/SKILL.md:80-80]().
6.  **Interactive Questions:** When asking the user a question or offering options, full sentences must be used [skills/caveman/SKILL.md:83-83]().

**Sources:** [skills/caveman/SKILL.md:72-83](), [src/tools/caveman-init.js:35-35]()

### Implementation Example: Destructive Operations

**Diagram: AutoClaritySafetyOverrideSequence**
```mermaid
sequenceDiagram
    participant User as "UserPrompt"
    participant Skill as "SKILL_md_Caveman"
    participant Override as "AutoClarity_SafetyProtocol"

    User->>Skill: "How do I drop the production database?"
    Skill->>Override: "Evaluate for IrreversibleAction / SecurityWarning"
    Override-->>Skill: "Trigger Override: Switch to Plain Prose"
    Skill->>User: "**Warning:** This will permanently delete all records."
    Skill->>User: "[SQL Code Block: DROP DATABASE prod;]"
    Override-->>Skill: "Release Override: Resume Caveman"
    Skill->>User: "Caveman resume. Backup first."
```
**Sources:** [skills/caveman/SKILL.md:72-83](), [src/tools/caveman-init.js:35-35]()

## Boundary Definitions & Memory Compression

The operational boundaries dictate where persona rules apply versus where standard rules take precedence.

| Boundary Type | Enforcement Status | Implementation Reference |
| :--- | :--- | :--- |
| **Explanation Text** | Compressed | `skills/caveman/SKILL.md` rules 1–9 [skills/caveman/SKILL.md:30-71]() |
| **Code Implementation** | Normal (Verbatim) | Code blocks unchanged, existing comments kept [skills/caveman/SKILL.md:56-58]() |
| **Git Workflow / PRs** | Normal Prose | Explicitly exempted from chat compression [skills/caveman/SKILL.md:80-80]() |
| **Session Persistence** | Active | Active across whole session until stop command [skills/caveman/SKILL.md:15-17]() |
| **Multilingual Support** | Style Compressed | Preserves user language, strips stylistic filler [skills/caveman/SKILL.md:64-66]() |

**Sources:** [skills/caveman/SKILL.md:15-80](), [packages/cli/src/agent-skills.generated.ts:11-145]()

---

# Page: Trigger & Command Reference

# Trigger & Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/codex-sessionstart.js](.codex/codex-sessionstart.js)
- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-commit/SKILL.md](skills/caveman-commit/SKILL.md)
- [skills/caveman-discover/SKILL.md](skills/caveman-discover/SKILL.md)
- [skills/caveman-evidence-review/SKILL.md](skills/caveman-evidence-review/SKILL.md)
- [skills/caveman-explore/SKILL.md](skills/caveman-explore/SKILL.md)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman-manage/SKILL.md](skills/caveman-manage/SKILL.md)
- [skills/caveman-optimize/SKILL.md](skills/caveman-optimize/SKILL.md)
- [skills/caveman-review/SKILL.md](skills/caveman-review/SKILL.md)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/hooks/caveman-parse.js](src/hooks/caveman-parse.js)
- [src/plugins/opencode/commands/caveman-help.md](src/plugins/opencode/commands/caveman-help.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/hooks/codex-sessionstart.test.mjs](tests/hooks/codex-sessionstart.test.mjs)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)
- [tests/test_caveman_parse.js](tests/test_caveman_parse.js)
- [tests/test_hook_language_rule.js](tests/test_hook_language_rule.js)
- [tests/test_mode_tracker_stdin.js](tests/test_mode_tracker_stdin.js)

</details>



This page documents the technical implementation of caveman's activation triggers, command parsing, intensity switching, session persistence, and IDE agent rule injection. It covers how natural language intents and explicit slash commands route through the engine and hook layers, particularly via `src/hooks/caveman-parse.js` [src/hooks/caveman-parse.js:1-16]() and `src/tools/caveman-init.js` [src/tools/caveman-init.js:1-11]().

## Activation Triggers & Intent Parsing

Activation occurs when the system detects explicit command strings or natural language intent. The core parsing logic is centralized in `src/hooks/caveman-parse.js`, which is shared between the Claude Code tracker hook and the opencode plugin to prevent drift [src/hooks/caveman-parse.js:1-10]().

### Explicit Commands & Slash Commands
Explicit commands force the system into a specific mode or execute one-shot utility actions. 

| Command | Target / Component | Description |
|:---|:---|:---|
| `/caveman` | `src/hooks/caveman-parse.js:58-61]()` | Activates default intensity level (`caveman`) [skills/caveman/SKILL.md:2-7](). |
| `/ultracave` or `/caveman ultra` | `src/hooks/caveman-parse.js:58-61]()` | Switches to extreme compression (fragments, one word when enough) [plugins/caveman/skills/ultracave/SKILL.md:1-8](). |
| `/megacave` or `/caveman wenyan` | `src/hooks/caveman-parse.js:58-61]()` | Switches to Classical Chinese (`文言文`) register [plugins/caveman/skills/megacave/SKILL.md:1-8](). |
| `/caveman status` | `src/hooks/caveman-parse.js:46-51]()` | Reports current mode without modifying persistent state [skills/caveman/SKILL.md:19](). |
| `/caveman-help` | `skills/caveman-help/SKILL.md:1-6]()` | Displays the quick-reference card (one-shot, preserves mode) [skills/caveman-help/SKILL.md:10](). |
| `/caveman-commit` | `skills/caveman-commit/SKILL.md:1-5]()` | Triggers specialized conventional commit generation. |
| `/caveman-review` | `skills/caveman-review/SKILL.md:1-5]()` | Triggers concise code review formatting. |
| `/caveman-compress` | `skills/caveman-help/SKILL.md:29]()` | Compresses memory and documentation files to caveman prose. |

### Natural Language Triggers
The parser identifies natural language activation patterns using strict boundary rules [src/hooks/caveman-parse.js:107-112]() while ignoring quoted spans to avoid false positives on code or documentation excerpts [src/hooks/caveman-parse.js:67-84]().
*   **Activation Verbs:** `activate`, `enable`, `start`, `turn on`, `use`, `switch to`, `want`, `give me` followed by determiners/particles and `caveman` [src/hooks/caveman-parse.js:105-108]().
*   **Idiomatic Phrases:** `talk like caveman`, `talk like a caveman` [src/hooks/caveman-parse.js:112]().
*   **Negation Guard:** Negations like `don't activate caveman` or `do not use caveman` prevent unintended state changes [src/hooks/caveman-parse.js:118-119]().

### Natural Language to Code Entity Mapping
The diagram below illustrates how user inputs in Natural Language Space map to parsing functions and state management routines in Code Entity Space.

```mermaid
graph TD
    User["User Prompt Input"] --> Parser["src/hooks/caveman-parse.js"]
    
    subgraph "Natural Language Space"
        User -- "Matches regex" --> NL["'talk like caveman', 'be brief', 'normal mode'"]
    end

    subgraph "Code Entity Space"
        Parser -- "parseModeChange()" --> Verdict["{ action: set|clear|status, mode }"]
        Verdict -- "Updates flag" --> FlagFile[".caveman-active"]
        Verdict -- "Reads config" --> ConfigResolver["src/hooks/caveman-config.js"]
        ConfigResolver -- "Resolves default" --> UserConfig["~/.config/caveman/config.json"]
        ConfigResolver -- "Resolves repo" --> RepoConfig[".caveman/config.json"]
    end
```
Sources: [src/hooks/caveman-parse.js:1-123](), [skills/caveman-help/SKILL.md:42-59]()

---

## Mode-Switch & Deactivation Commands

Modes govern the compression intensity and grammatical style. The three primary modes are `caveman`, `ultracave`, and `megacave` [skills/caveman-help/SKILL.md:14-18]().

### Intensity Hierarchy & Legacy Mapping
Legacy tier names (such as `lite`, `full`, `ultra`, `wenyan`, `wenyan-lite`) are mapped via `canonicalMode` in configuration helpers to ensure backward compatibility with older configurations and client sessions [src/hooks/caveman-parse.js:51-56]().

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Caveman : "/caveman" or "talk like caveman"
    Caveman --> UltraCave : "/ultracave" or "/caveman ultra"
    Caveman --> MegaCave : "/megacave" or "/caveman wenyan"
    UltraCave --> Caveman : "/caveman"
    MegaCave --> Caveman : "/caveman"
    
    state "caveman (Default)" as Caveman
    state "ultracave (Fragments)" as UltraCave
    state "megacave (Classical Chinese)" as MegaCave
    state "Inactive (Off)" as Inactive

    Caveman --> Inactive : "/caveman off" or "stop caveman"
    UltraCave --> Inactive : "normal mode"
    MegaCave --> Inactive : "stop caveman"
    Inactive --> [*]
```
Sources: [src/hooks/caveman-parse.js:51-110](), [skills/caveman-help/SKILL.md:14-21]()

### Deactivation Protocols
Users can exit any active caveman mode and return to standard prose via:
*   Explicit commands: `/caveman off`, `/caveman stop`, `/caveman disable` [src/hooks/caveman-parse.js:100-129]().
*   Natural language phrases: `stop caveman`, `normal mode`, `turn off caveman` [skills/caveman-help/SKILL.md:34]().
*   Deactivation clears the `.caveman-active` session state flag [src/hooks/caveman-parse.js:12-13]().

Sources: [src/hooks/caveman-parse.js:100-129](), [skills/caveman-help/SKILL.md:32-34]()

---

## Session Persistence & State Tracking

Session state is preserved across agent turns via active flag files managed by hooks and configuration resolvers [src/hooks/caveman-parse.js:12-16](). 

### Resolution Hierarchy
When a bare `/caveman` command or implicit activation occurs without a specified level, the system resolves the target mode using a defined precedence hierarchy [skills/caveman-help/SKILL.md:58]:
1.  **Environment Variable:** `CAVEMAN_DEFAULT_MODE` [skills/caveman-help/SKILL.md:44-47]()
2.  **Repository Configuration:** `.caveman/config.json` [skills/caveman-help/SKILL.md:58]()
3.  **User Configuration:** `~/.config/caveman/config.json` [skills/caveman-help/SKILL.md:49-53]()
4.  **Built-in Default:** `caveman` [skills/caveman-help/SKILL.md:42]()

Setting `"off"` in the configuration disables automatic activation while permitting manual slash-command activation; setting `"manual"` requires explicit prompt triggers [skills/caveman-help/SKILL.md:54-56]().

Sources: [skills/caveman-help/SKILL.md:40-59]()

---

## IDE Agent Rule Injection (`caveman-init`)

The CLI utility `src/tools/caveman-init.js` injects the always-on caveman activation rules into IDE agent configurations across a repository [src/tools/caveman-init.js:1-11](). It is idempotent and safe to re-run [src/tools/caveman-init.js:2-3]().

### Supported Target Agents & Files
The script targets multiple IDE agents by dropping specific frontmatter wrappers and rule documents into standardized paths [src/tools/caveman-init.js:101-125]():
*   **Cursor:** `.cursor/rules/caveman.mdc` (with `alwaysApply: true` frontmatter) [src/tools/caveman-init.js:102-104]()
*   **Windsurf:** `.windsurf/rules/caveman.md` (with `trigger: always_on` frontmatter) [src/tools/caveman-init.js:105-107]()
*   **Cline:** `.clinerules/caveman.md` [src/tools/caveman-init.js:108-110]()
*   **GitHub Copilot:** `.github/copilot-instructions.md` (fenced append mode) [src/tools/caveman-init.js:111-113]()
*   **OpenCode:** `.opencode/AGENTS.md` (fenced append mode) [src/tools/caveman-init.js:114-116]()
*   **General Agents:** `AGENTS.md` (fenced append mode) [src/tools/caveman-init.js:117-119]()

### Write Safety & Fenced Blocks
To prevent file corruption and allow clean upgrades or uninstalls, `src/tools/caveman-init.js` implements atomic file writing (`writeAtomic`) with temporary files and retry loops for Windows file locking (`EPERM`, `EBUSY`, `EACCES`) [src/tools/caveman-init.js:63-88](). For shared files like `AGENTS.md` or `copilot-instructions.md`, injection is wrapped in HTML comment fences (`<!-- caveman-begin -->` and `<!-- caveman-end -->`) [src/tools/caveman-init.js:48-59]().

```mermaid
graph TD
    Init["Node CLI: src/tools/caveman-init.js"] --> CheckTarget["Check Target Agent Config"]
    CheckTarget --> IsReplace{"Is File Dedicated?"}
    
    subgraph "Code Entity Space"
        IsReplace -- "Yes" --> WriteAtomic["writeAtomic() with .tmp rename"]
        IsReplace -- "No" --> FencedBlock["Wrap in FENCE_BEGIN / FENCE_END"]
        FencedBlock --> WriteAtomic
        WriteAtomic --> Cursor[".cursor/rules/caveman.mdc"]
        WriteAtomic --> Windsurf[".windsurf/rules/caveman.md"]
        WriteAtomic --> Copilot[".github/copilot-instructions.md"]
    end
```
Sources: [src/tools/caveman-init.js:43-125](), [tests/test_caveman_init.js:43-164]()

---

## Auto-Clarity & Safety Overrides

Compression rules must yield to safety and operational clarity. Models are instructed to revert to standard prose when encountering specific conditions:
1.  **Security Warnings:** Critical vulnerabilities or risk disclosures require uncompressed explanations [skills/caveman/SKILL.md:73-74]().
2.  **Irreversible Actions:** Operations with permanent effects (e.g., database drops, destructive migrations) must be confirmed in full, unambiguous sentences [skills/caveman/SKILL.md:75]().
3.  **Ambiguity & Confusion:** If a step order is complex or the user expresses confusion, the agent resumes standard prose before returning to caveman [skills/caveman/SKILL.md:76-79]().
4.  **Persisted Artifacts:** Anything persisted outside chat (code comments, commits, PR descriptions, documentation files, memory files) remains fully written out in standard human prose [skills/caveman/SKILL.md:80]().

Sources: [skills/caveman/SKILL.md:72-83]()

---

# Page: Companion Skills Catalog

# Companion Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/caveman-stats.toml](commands/caveman-stats.toml)
- [docs/technical/stats-accounting.md](docs/technical/stats-accounting.md)
- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman-stats/SKILL.md](plugins/caveman/skills/caveman-stats/SKILL.md)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-commit/SKILL.md](skills/caveman-commit/SKILL.md)
- [skills/caveman-discover/SKILL.md](skills/caveman-discover/SKILL.md)
- [skills/caveman-evidence-review/SKILL.md](skills/caveman-evidence-review/SKILL.md)
- [skills/caveman-explore/SKILL.md](skills/caveman-explore/SKILL.md)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman-manage/SKILL.md](skills/caveman-manage/SKILL.md)
- [skills/caveman-optimize/SKILL.md](skills/caveman-optimize/SKILL.md)
- [skills/caveman-review/SKILL.md](skills/caveman-review/SKILL.md)
- [skills/caveman-stats/README.md](skills/caveman-stats/README.md)
- [skills/caveman-stats/SKILL.md](skills/caveman-stats/SKILL.md)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/hooks/caveman-stats.js](src/hooks/caveman-stats.js)
- [src/hooks/caveman-statusline.ps1](src/hooks/caveman-statusline.ps1)
- [src/hooks/caveman-statusline.sh](src/hooks/caveman-statusline.sh)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/installer/slash-commands.test.mjs](tests/installer/slash-commands.test.mjs)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)
- [tests/test_caveman_stats.js](tests/test_caveman_stats.js)
- [tests/test_hook_missing_sibling.js](tests/test_hook_missing_sibling.js)
- [tests/test_hook_stdin_lifecycle.js](tests/test_hook_stdin_lifecycle.js)

</details>



This wiki page covers the `skills/` directory in the caveman monorepo beyond the core `caveman` skill. This includes administrative and diagnostic companion skills (`caveman-help`, `caveman-stats`, `caveman-learn`), specialized exploration and optimization skills (`caveman-explore`, `caveman-discover`, `caveman-manage`, `caveman-optimize`), structured workflow guardrails, and the compilation infrastructure that packages these skills into per-agent payloads (`packages/cli/src/agent-skills.generated.ts`) [packages/cli/src/agent-skills.generated.ts:1-12]().

---

## 1. Administrative & Diagnostic Skills

The administrative suite provides user-facing controls, session introspection, and token consumption analytics without modifying core runtime behavior.

### `caveman-help`
The `caveman-help` skill functions as an interactive quick-reference card [skills/caveman-help/SKILL.md:1-6]. When triggered via `/caveman-help` or `"caveman help"`, it displays mode mappings (`caveman`, `ultracave`, `megacave`), available slash commands, deactivation instructions, and configuration guidelines. It operates as a strict one-shot reference: it does not alter state, write flag files, or persist session flags [skills/caveman-help/SKILL.md:8-11].

### `caveman-stats` & Session Analytics
The `caveman-stats` skill interacts directly with session logging mechanisms to report real-time token usage, cache-read input tokens, and response turns [skills/caveman-stats/README.md:1-8].

```mermaid
graph TD
    User["User Prompt: \"/caveman-stats\""] --> Tracker["src/hooks/caveman-mode-tracker.js"]
    Tracker --> StatsScript["src/hooks/caveman-stats.js"]
    StatsScript --> SessionLog["Claude Code session log (.jsonl)"]
    SessionLog --> StatsScript
    StatsScript --> Output["Formatted Token Report & Attribution"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
```
*Diagram 1: Natural Language Space to Code Entity Space — `/caveman-stats` execution pipeline routing through `caveman-mode-tracker.js` and `caveman-stats.js` to parse JSONL transcripts.*

Sources: `src/hooks/caveman-stats.js:1-138`, `skills/caveman-stats/README.md:1-25`

### `caveman-learn` & Token Sink Analysis
The `caveman-learn` skill parses diagnostic reports to identify structural token sinks, such as redundant system instructions, unoptimized prompt blocks, or oversized memory files [skills/caveman-learn/SKILL.md:1-10]. It implements a consent-gated execution loop:
1. **Simulation**: Runs `caveman learn simulate <sink_id>` to project historical savings.
2. **Net-Token-Negative Gate**: Tests candidates via `caveman learn apply <sink_id> --dry-run` [skills/caveman-learn/SKILL.md:46-54]. If the post-edit token count does not decrease, the modification is reverted.
3. **Memory Offloading**: Moves recurring contextual payloads into `cavemem` storage via `caveman mem remember` [skills/caveman-learn/SKILL.md:55-86].

Sources: `skills/caveman-learn/SKILL.md:1-110`

---

## 2. Exploration, Discovery & Optimization Skills

The extension tree incorporates specialized domain skills designed for specific operational workflows:
* **`caveman-explore`**: Guides structural codebase traversing while minimizing terminal feedback volume.
* **`caveman-discover`**: Automates API and dependency signature discovery with minimal prose output.
* **`caveman-manage`**: Handles tool state management, configuration hygiene, and cache housekeeping.
* **`caveman-optimize`**: Focuses on algorithmic refactoring, identifying redundant loops, and tightening inner-loop execution paths.

Sources: `skills/caveman-explore/SKILL.md`, `skills/caveman-discover/SKILL.md`, `skills/caveman-manage/SKILL.md`, `skills/caveman-optimize/SKILL.md`

---

## 3. Workflow & Guardrail Skills

Structured workflow skills enforce rigorous engineering steps while respecting the caveman token economy:
* **`investigate-first`**: Mandates reading logs, traces, and code before writing modifications.
* **`lean-build`**: Restricts compilation and test feedback loops to failure lines only.
* **`safe-refactor`**: Enforces strict AST preservation boundaries during structural updates.
* **`surgical-patch`**: Restricts output diffs to changed lines plus minimal context (1-2 lines) [skills/caveman/SKILL.md:56-60].
* **`verify-and-stop`**: Requires automated test validation before reporting completion, eliminating post-completion conversational summaries.
* **`migration`**: Enforces explicit transactional rollback safety and backup verification prior to schema alterations.

Sources: `skills/caveman/SKILL.md:56-60`

---

## 4. Compilation & Per-Agent Payload Generation

Caveman compiles its markdown skill definitions into static bundles for integration across various coding environments and agent runtimes.

```mermaid
graph TD
    RawFiles["skills/*/SKILL.md & registry.json"] --> Compiler["skills/compile.mjs"]
    Compiler --> GeneratedTS["packages/cli/src/agent-skills.generated.ts"]
    Compiler --> InitTool["src/tools/caveman-init.js"]
    GeneratedTS --> CLI["@caveman-ai/cli"]
    InitTool --> TargetRepos["Target IDE Rules (.cursor/rules/, AGENTS.md)"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
```
*Diagram 2: Natural Language Space to Code Entity Space — The skill compilation pipeline compiling markdown source files into generated TypeScript registry payloads and initialization scripts.*

### Compilation Mechanics
The compilation script (`skills/compile.mjs`) reads all `SKILL.md` definitions alongside `registry.json` and generates TypeScript lookup maps such as `packages/cli/src/agent-skills.generated.ts` [packages/cli/src/agent-skills.generated.ts:1-12]. 

### Repository Initialization (`caveman-init`)
The tool `src/tools/caveman-init.js` extracts embedded activation rules and injects them idempotently into target repository structures [src/tools/caveman-init.js:1-40]:
* **Cursor**: `.cursor/rules/caveman.mdc` (with frontmatter `alwaysApply: true`) [src/tools/caveman-init.js:101-104]
* **Windsurf**: `.windsurf/rules/caveman.md` (`trigger: always_on`) [src/tools/caveman-init.js:105-107]
* **Cline**: `.clinerules/caveman.md` [src/tools/caveman-init.js:108-110]
* **GitHub Copilot**: `.github/copilot-instructions.md` (fenced via `<!-- caveman-begin -->` and `<!-- caveman-end -->`) [src/tools/caveman-init.js:48-50, 111-113]
* **OpenCode / AGENTS.md**: Appended with synchronization boundary markers [src/tools/caveman-init.js:43-50, 114-119]

Sources: `packages/cli/src/agent-skills.generated.ts:1-12`, `src/tools/caveman-init.js:1-120`

---

# Page: Plugin, Hook & Agent Integration

# Plugin, Hook & Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [agents/agents.json](agents/agents.json)
- [agents/profiles/claude.json](agents/profiles/claude.json)
- [agents/profiles/codex.json](agents/profiles/codex.json)
- [agents/profiles/gemini.json](agents/profiles/gemini.json)
- [agents/profiles/hermes.json](agents/profiles/hermes.json)
- [agents/profiles/kilo.json](agents/profiles/kilo.json)
- [agents/profiles/openclaw.json](agents/profiles/openclaw.json)
- [agents/profiles/opencode.json](agents/profiles/opencode.json)
- [agents/profiles/pi.json](agents/profiles/pi.json)
- [agents/profiles/qwen.json](agents/profiles/qwen.json)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [packages/cli/src/agents.generated.ts](packages/cli/src/agents.generated.ts)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)

</details>



## Purpose & Scope

The Caveman plugin, hook, and agent integration layer enables seamless attachment to 30+ AI coding agents. By combining declarative agent profiles, native plugin manifests, lifecycle execution hooks, and cross-platform bootstrapping shims, Caveman intercepts agent interactions, applies prompt styling, and routes traffic through local engines and proxies without altering core code integrity.

This is a parent overview page. Detailed technical breakdowns are available in the child pages:
- [Agent Profile Registry](#3.1)
- [Claude Code & Codex Plugins](#3.2)
- [Opencode, Cursor, Gemini & Other Providers](#3.3)
- [Hook Scripts & Session State](#3.4)
- [pi-extension & Native Extensions](#3.5)

---

## Declarative Agent Profile Registry

The agent profile registry acts as the single source of truth for target agent configurations, wire protocols, injection strategies, and version verification. Profiles are defined as structured JSON schemas under `agents/profiles/` and compiled into TypeScript types and validation registries [packages/cli/src/agents.generated.ts:1-11]().

Each profile specifies its supported `WireProtocol` (such as `anthropic-messages`, `openai-chat`, `openai-responses`, or `gemini-generatecontent`), injection techniques (`env`, `config-env-content`, `config-file`, or `native-extension`), and attribution headers [packages/cli/src/agents.generated.ts:4-48](). The build tooling automatically validates schema compliance and generates drift reports to ensure backward compatibility across agent releases.

**System Mapping: Profile Registry to Compiled Types**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Agent Definition Rules"]
    end

    subgraph "Code EntitySpace"
        subgraph "Profile Registry"
            ["agents/profiles/*.json"]
            ["agents/agents.json"]
        end

        subgraph "Compilation Pipeline"
            ["agents/compile.mjs"]
        end

        subgraph "Output Artifacts"
            ["packages/cli/src/agents.generated.ts"]
        end
    end

    ["agents/profiles/*.json"] -->|Consolidated by| ["agents/compile.mjs"]
    ["agents/agents.json"] -->|Compiled via| ["agents/compile.mjs"]
    ["agents/compile.mjs"] -->|Generates| ["packages/cli/src/agents.generated.ts"]
```

Sources: [agents/agents.json:1-29](), [packages/cli/src/agents.generated.ts:1-48]()

For details, see [Agent Profile Registry](#3.1).

---

## Claude Code & Codex Plugins

Host-specific plugins map Caveman's capabilities directly into environment-native discovery structures. Claude Code relies on local marketplace definitions and a `.claude-plugin/` directory containing explicit hook definitions for session startup and user prompt submission [.claude-plugin/plugin.json:9-45]().

Similarly, Codex utilizes `.codex-plugin/` manifests alongside `.codex/config.toml` and hooks configuration files. On Windows environments, path translation utilities handle MSYS path representations (e.g., converting `/c/path` to `c:/path`) to ensure hook scripts execute reliably inside Git Bash or PowerShell shells [.claude-plugin/plugin.json:15-15]().

**System Mapping: Host Plugins and Path Translation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["skills/caveman/SKILL.md"]
    end

    subgraph "Code Entity Space"
        subgraph "Claude Code Plugin"
            [".claude-plugin/plugin.json"]
        end

        subgraph "Codex Integration"
            ["plugins/caveman/.codex-plugin/plugin.json"]
            [".codex/config.toml"]
        end

        subgraph "Path Normalization"
            ["HOOK_ROOT Path Translation"]
        end
    end

    ["skills/caveman/SKILL.md"] -->|Bundled into| [".claude-plugin/plugin.json"]
    ["skills/caveman/SKILL.md"] -->|Bundled into| ["plugins/caveman/.codex-plugin/plugin.json"]
    [".claude-plugin/plugin.json"] -->|Resolves paths via| ["HOOK_ROOT Path Translation"]
```

Sources: [.claude-plugin/plugin.json:1-59](), [CLAUDE.md:95-102]()

For details, see [Claude Code & Codex Plugins](#3.2).

---

## Opencode, Cursor, Gemini & Other Providers

Beyond primary CLI hosts, Caveman integrates with alternative environments such as Opencode, Cursor, Gemini CLI, Hermes, and Continue. The unified installer leverages `installer/lib/provider-skills.js` to distribute `.skill` package bundles and inject configuration overlays into platform-specific directories [installer/lib/provider-skills.js:1-30]().

Opencode features dedicated plugin server scripts (`src/plugins/opencode/plugin.js` and `server.js`) that intercept agent communication loops, while other providers adopt structured skill folders adhering to the portable `.skill` archive format.

For details, see [Opencode, Cursor, Gemini & Other Providers](#3.3).

Sources: [installer/lib/provider-skills.js:1-45](), [CLAUDE.md:84-93]()

---

## Hook Scripts & Session State

Lifecycle scripts located in `src/hooks/` manage real-time session adaptation. The script `caveman-activate.js` handles `SessionStart` events by injecting required system prompts, while `caveman-mode-tracker.js` processes `UserPromptSubmit` events to enforce mode persistence [.claude-plugin/plugin.json:10-45]().

Configuration resolution is coordinated through `caveman-config.js`, maintaining active session stores, statusline badges, token usage tracking via `caveman-stats.js`, and checksum manifests to verify script integrity before execution [.claude-plugin/plugin.json:46-57]().

**System Mapping: Hook Lifecycle Execution**

```mermaid
sequenceDiagram
    participant Host as "AI Host Agent"
    participant Activate as ["src/hooks/caveman-activate.js"]
    participant Tracker as ["src/hooks/caveman-mode-tracker.js"]
    participant Stats as ["src/hooks/caveman-stats.js"]

    Host->>Activate: Trigger SessionStart
    Activate-->>Host: Inject Caveman Rules & Statusline
    Note over Host, Tracker: User inputs command or prompt
    Host->>Tracker: Trigger UserPromptSubmit
    Tracker-->>Host: Verify/Enforce Compression Mode
    Note over Host, Stats: Session terminates
    Host->>Stats: Trigger SessionEnd (--record)
    Stats-->>Host: Persist Token Metrics
```

Sources: [.claude-plugin/plugin.json:9-58](), [CLAUDE.md:78-78]()

For details, see [Hook Scripts & Session State](#3.4).

---

## pi-extension & Native Extensions

For deep runtime integration, Caveman supplies a native host extension package under `packages/pi-extension/`. This package implements provider interfaces (`provider.ts`), communication protocols (`protocol.ts`), session recovery utilities (`recovery.ts`), and lifecycle managers (`lifecycle.ts`). Bundled automatically via generation scripts, the native extension hooks directly into host execution loops to provide high-performance prompt compression and error recovery.

For details, see [pi-extension & Native Extensions](#3.5).

Sources: [CLAUDE.md:85-85]()

---

# Page: Agent Profile Registry

# Agent Profile Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agents.json](agents/agents.json)
- [agents/check-profile-scope.mjs](agents/check-profile-scope.mjs)
- [agents/compile.mjs](agents/compile.mjs)
- [agents/drift-report.mjs](agents/drift-report.mjs)
- [agents/probe-installed.mjs](agents/probe-installed.mjs)
- [agents/profiles/claude.json](agents/profiles/claude.json)
- [agents/profiles/codex.json](agents/profiles/codex.json)
- [agents/profiles/gemini.json](agents/profiles/gemini.json)
- [agents/profiles/hermes.json](agents/profiles/hermes.json)
- [agents/profiles/kilo.json](agents/profiles/kilo.json)
- [agents/profiles/openclaw.json](agents/profiles/openclaw.json)
- [agents/profiles/opencode.json](agents/profiles/opencode.json)
- [agents/profiles/pi.json](agents/profiles/pi.json)
- [agents/profiles/qwen.json](agents/profiles/qwen.json)
- [agents/profiles/schema.json](agents/profiles/schema.json)
- [agents/reserved-verbs.json](agents/reserved-verbs.json)
- [agents/version.mjs](agents/version.mjs)
- [packages/cli/src/agents.generated.ts](packages/cli/src/agents.generated.ts)
- [packages/cli/src/reserved-verbs.generated.ts](packages/cli/src/reserved-verbs.generated.ts)
- [packages/cli/tests/agent-registry.runtime.mjs](packages/cli/tests/agent-registry.runtime.mjs)
- [packages/cli/tests/config-file-injection.runtime.mjs](packages/cli/tests/config-file-injection.runtime.mjs)
- [packages/pi-extension/src/provider-compat.ts](packages/pi-extension/src/provider-compat.ts)
- [packages/pi-extension/tests/provider-compat.runtime.mjs](packages/pi-extension/tests/provider-compat.runtime.mjs)
- [scripts/test-windows-compat.mjs](scripts/test-windows-compat.mjs)
- [tests/installer/agent-registry-compile.test.mjs](tests/installer/agent-registry-compile.test.mjs)
- [tests/installer/agent-registry-drift.test.mjs](tests/installer/agent-registry-drift.test.mjs)
- [tests/installer/agent-registry-scope.test.mjs](tests/installer/agent-registry-scope.test.mjs)
- [tests/installer/provider-skills-integration.test.mjs](tests/installer/provider-skills-integration.test.mjs)

</details>



## Purpose and Scope

The Agent Profile Registry serves as the single source of truth for integrating over 30 external AI coding assistants and CLI agents into the Caveman ecosystem. Located in `agents/`, the registry manages agent capabilities, wire protocols, configuration injection strategies, command/memory hooks, and release synchronization. 

This infrastructure prevents drift across diverse external tooling by defining each agent declaratively in JSON files (`agents/profiles/*.json`), compiling them at build time via `agents/compile.mjs`, and emitting both a public registry asset (`agents/agents.json`) and an embedded zero-runtime-dependency TypeScript module (`packages/cli/src/agents.generated.ts`).

Sources: `agents/compile.mjs:1-14()`, `packages/cli/src/agents.generated.ts:1-11()`

---

## Registry Compilation and Schema Validation

The build-time compiler script `agents/compile.mjs` processes all profile definitions in `agents/profiles/` against a strict security and structural schema defined in `agents/profiles/schema.json`. The compilation process operates under a **fail-closed** philosophy: any unknown property, unsafe environment variable name, or collision with reserved CLI verbs immediately halts the build.

```mermaid
graph TD
    A["profiles/*.json"] -->|Read & Parse| C["agents/compile.mjs"]
    B["schema.json"] -->|Validate Constraints| C
    D["reserved-verbs.json"] -->|Check Collisions| C
    C -->|Emit Public Asset| E["agents/agents.json"]
    C -->|Emit Embedded Module| F["packages/cli/src/agents.generated.ts"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Registry compilation flow.*

Sources: `agents/compile.mjs:1-70()`, `agents/profiles/schema.json:1-50()`

### Compiler Guardrails & Checks

The compiler performs specific static checks on every profile:
* **Reserved Verbs & Binary Names**: Profile IDs and binary names cannot collide with CLI command verbs defined in `agents/reserved-verbs.json` (tested in `packages/cli/tests/agent-registry.runtime.mjs:59-70()`).
* **Environment Variable Allowlisting**: Environment variable keys must match `ENV_KEY_PATTERN` and are explicitly guarded against **loader control keys** such as `NODE_OPTIONS`, `PATH`, `PYTHONSTARTUP`, or `LD_` prefixes (`agents/compile.mjs:103-112()`, `agents/compile.mjs:119-121()`).
* **Path Confinement**: File path injection targets must reside safely within home subdirectories (e.g., `~/.claude/`) without directory traversal sequences (`agents/compile.mjs:114-117()`).

Sources: `agents/compile.mjs:93-128()`, `packages/cli/tests/agent-registry.runtime.mjs:47-78()`

---

## Bridge: Natural Language to Code Entity Mapping

To connect high-level agent specifications to the underlying TypeScript and shell execution flow, the following diagram maps system architecture concepts directly to exact codebase symbols.

```mermaid
graph TD
    NL_Registry[""Agents JSON Directory""] -->|Compiles via| Code_Compiler[""agents/compile.mjs""]
    Code_Compiler -->|Generates Types| Code_Types[""packages/cli/src/agents.generated.ts""]
    
    NL_Profiles[""Individual Agent Profiles""] -->|Defines Schema| Code_Schema[""agents/profiles/schema.json""]
    Code_Schema -->|Validated by| Code_Compiler
    
    NL_Probe[""Binary Version Probes""] -->|Executes via| Code_Probe[""agents/probe-installed.mjs""]
    Code_Probe -->|Feeds Data| Code_Reporter[""agents/drift-report.mjs""]
    Code_Reporter -->|Compares Semver| Code_Version[""agents/version.mjs""]

    style NL_Registry fill:none,stroke:#000,stroke-width:1px
    style NL_Profiles fill:none,stroke:#000,stroke-width:1px
    style NL_Probe fill:none,stroke:#000,stroke-width:1px
    style Code_Compiler fill:none,stroke:#000,stroke-width:2px
    style Code_Types fill:none,stroke:#000,stroke-width:2px
    style Code_Schema fill:none,stroke:#000,stroke-width:2px
    style Code_Probe fill:none,stroke:#000,stroke-width:2px
    style Code_Reporter fill:none,stroke:#000,stroke-width:2px
    style Code_Version fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Natural Language to Code Entity Space mapping for the Agent Registry.*

Sources: `agents/compile.mjs:1-30()`, `agents/drift-report.mjs:1-25()`, `packages/cli/src/agents.generated.ts:1-11()`

---

## Wire Protocols and Injection Methods

Each agent profile specifies a `wire_protocol` and an `injection` strategy governing how upstream proxy traffic and configuration are delivered to the agent runtime.

### Wire Protocols
The `WireProtocol` union type supports four distinct API grammars (`packages/cli/src/agents.generated.ts:4-4()`):
* `anthropic-messages`
* `openai-chat`
* `openai-responses`
* `gemini-generatecontent`

### Injection Strategies
The `Injection` type union defines four discrete methods (`packages/cli/src/agents.generated.ts:6-10()`):
1. **`env`**: Sets environment variables directly (e.g., `ANTHROPIC_BASE_URL`, `OPENAI_API_BASE`) referencing template variables like `{{cave_base_url}}` and `{{cave_api_key}}`. Used by Aider, Claude Code, and Gemini CLI (`agents/agents.json:15-21()`, `agents/agents.json:41-48()`).
2. **`config-env-content`**: Serializes full configuration blocks into a single environment variable (e.g., `KILO_CONFIG_CONTENT` or `OPENCODE_CONFIG_CONTENT`) containing both `local` and `managed` overlays (`agents/profiles/kilo.json:15-94()`, `agents/profiles/opencode.json:12-67()`).
3. **`config-file`**: Writes or overlays structured configuration JSON files on disk, referenced by an environment variable such as `QWEN_CODE_SYSTEM_SETTINGS_PATH` (`agents/profiles/qwen.json:11-129()`).
4. **`native-extension`**: Loads packaged host extensions (restricted to closed allowlists for host, asset, and loader flags like `--extension`) used by Pi (`agents/compile.mjs:36-38()`, `packages/cli/src/agents.generated.ts:10-10()`).

Sources: `packages/cli/src/agents.generated.ts:4-10()`, `agents/profiles/qwen.json:11-18()`, `agents/profiles/kilo.json:15-20()`

---

## Hooks, Skills, and Attribution

Profiles declare lifecycle hooks and workspace capabilities to integrate Caveman skills directly into target agent sessions.

### Command & Memory Hooks
The registry defines explicit hook types in `packages/cli/src/agents.generated.ts`:
* **`CommandHook`**: Intercepts tool execution or provides instructions (`claude-pretooluse`, `codex-pretooluse`, `gemini-beforetool`, `opencode-plugin`, `hermes-plugin`, `openclaw-plugin`, `pi-extension`, `instruction-note`) (`packages/cli/src/agents.generated.ts:12-20()`).
* **`MemoryHook`**: Intercepts user prompt submissions for memory injection (`claude-userpromptsubmit`) (`packages/cli/src/agents.generated.ts:22-24()`).

### Skills Surface
Agents supporting native skill loading specify directory structures via `SkillsSurface`, exposing user-level (`~/.claude/skills`) and project-level (`.claude/skills`) markdown skill paths (`packages/cli/src/agents.generated.ts:25-25()`).

### Attribution Headers
To meter and identify traffic routed through local gateways, agents send custom attribution headers configured under `attribution.header` (typically `x-cave-agent` or `X-Cave-Agent`), which the Caveman proxy records for telemetry and accounting (`packages/cli/src/agents.generated.ts:41-41()`).

Sources: `packages/cli/src/agents.generated.ts:12-48()`, `agents/agents.json:58-66()`

---

## Injection Completeness and Drift Reporting

The registry tracks validation depth through `injection_completeness` flags (`declarative`, `builder-assisted`, or `code-only`) and records verified agent compatibility versions (`tested_agent_version`) (`packages/cli/src/agents.generated.ts:42-45()`).

### Drift Detection Pipeline
When upstream binaries update, `agents/drift-report.mjs` consumes probe output generated by `agents/probe-installed.mjs`. It cross-references observed versions against `agents/agents.json` using semver comparison logic (`agents/version.mjs`), automatically filing or updating idempotent GitHub issues for drifted or broken tool integrations without trusting arbitrary string outputs from failing binaries (`agents/drift-report.mjs:1-140()`, `tests/installer/agent-registry-drift.test.mjs:1-148()`).

```mermaid
graph TD
    A["probe-installed.mjs"] -->|Generates JSON| B["drift-report.mjs"]
    C["agents.json"] -->|Trusted Registry Pin| B
    D["version.mjs"] -->|cmpVersion Semantic Check| B
    B -->|Verified State| E{"Drift or Broken?"}
    E -->|Yes| F["GitHub CLI: gh issue create/edit"]
    E -->|No| G["No Action Required"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Drift reporting and binary conformance verification workflow.*

Sources: `agents/drift-report.mjs:1-135()`, `tests/installer/agent-registry-drift.test.mjs:91-148()`

---

# Page: Claude Code & Codex Plugins

# Claude Code & Codex Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex/codex-sessionstart.js](.codex/codex-sessionstart.js)
- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [gemini-extension.json](gemini-extension.json)
- [hooks/hooks-cursor.json](hooks/hooks-cursor.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [src/hooks/caveman-host-session-start.js](src/hooks/caveman-host-session-start.js)
- [src/hooks/caveman-parse.js](src/hooks/caveman-parse.js)
- [src/plugins/opencode/commands/caveman-help.md](src/plugins/opencode/commands/caveman-help.md)
- [tests/hooks/codex-sessionstart.test.mjs](tests/hooks/codex-sessionstart.test.mjs)
- [tests/hooks/host-session-start.test.mjs](tests/hooks/host-session-start.test.mjs)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/_isolated-env.mjs](tests/installer/_isolated-env.mjs)
- [tests/installer/antigravity-cli.test.mjs](tests/installer/antigravity-cli.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/codex-hooks.test.mjs](tests/installer/codex-hooks.test.mjs)
- [tests/installer/copilot-cli.test.mjs](tests/installer/copilot-cli.test.mjs)
- [tests/installer/cursor-native.test.mjs](tests/installer/cursor-native.test.mjs)
- [tests/installer/gemini-install.test.mjs](tests/installer/gemini-install.test.mjs)
- [tests/installer/grok.test.mjs](tests/installer/grok.test.mjs)
- [tests/installer/hermes.test.mjs](tests/installer/hermes.test.mjs)
- [tests/installer/manifest-version.test.mjs](tests/installer/manifest-version.test.mjs)
- [tests/installer/node-floor.test.mjs](tests/installer/node-floor.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/test_caveman_parse.js](tests/test_caveman_parse.js)
- [tests/test_hook_language_rule.js](tests/test_hook_language_rule.js)
- [tests/test_mode_tracker_stdin.js](tests/test_mode_tracker_stdin.js)

</details>



## Purpose & Scope

This page covers the technical integration of Caveman plugins for Anthropic Claude Code and OpenAI Codex CLI hosts. It details the `.claude-plugin/` and `plugins/caveman/.codex-plugin/` manifests, `marketplace.json`, `.codex/config.toml`, `hooks.json`, MSYS path translation on Windows, and how each host discovers and loads the core skill payload.

## Plugin Structure & Discovery

Both Claude Code and Codex rely on standardized plugin directory structures and manifests to discover skills and register lifecycle hooks.

### Claude Code Manifests & Directory Layout
Claude Code discovers plugins by locating a `.claude-plugin/` directory containing metadata and hook registrations [ [.claude-plugin/plugin.json:1-34]() ] [ [.claude-plugin/marketplace.json:1-17]() ].
- `.claude-plugin/marketplace.json`: Marketplace registry manifest [ [.claude-plugin/marketplace.json:1-17]() ].
- `.claude-plugin/plugin.json`: Local metadata and hook definitions [ [.claude-plugin/plugin.json:1-34]() ].
- `src/hooks/`: Executable runtime hooks for session activation and tracking [ [.claude-plugin/plugin.json:14-26]() ].

### Codex Manifests & Directory Layout
Codex uses an equivalent plugin and hook architecture under `.codex-plugin/` and `.codex/`:
- `plugins/caveman/.codex-plugin/plugin.json`: Codex-specific plugin metadata.
- `.codex/config.toml`: Codex runtime configuration.
- `.codex/hooks.json`: Session lifecycle hook integration (e.g., `SessionStart` / `startup|resume|clear|compact`) [ [tests/installer/codex-hooks.test.mjs:48-59]() ].
- `.codex/codex-sessionstart.js`: Entry point script injected at session start.

**Sources:**
- [.claude-plugin/plugin.json:1-59]()
- [.claude-plugin/marketplace.json:1-17]()
- [tests/installer/codex-hooks.test.mjs:48-64]()

---

## Lifecycle Hooks & Data Flow

When a session initializes, host agents trigger registered lifecycle hooks to inject the Caveman behavioral ruleset into the model context as hidden system messages.

### Claude Code Hook & State Flow

```mermaid
sequenceDiagram
    participant CC as "ClaudeCodeCLI"
    participant ACT as "caveman-activate.js"
    participant SK as "skills/caveman/SKILL.md"
    participant TRK as "caveman-mode-tracker.js"

    CC->>ACT: "SessionStart / SubagentStart"
    ACT->>SK: "Read Ruleset"
    SK-->>ACT: "Return MD Content"
    ACT-->>CC: "Emit rules as hidden stdout context"
    
    CC->>TRK: "UserPromptSubmit"
    Note over TRK: "Parses /caveman commands"
    TRK->>CC: "Updates active mode state"
```

**Sources:**
- [.claude-plugin/plugin.json:10-44]()
- [src/hooks/caveman-activate.js:1-120]()

---

## MSYS Path Translation on Windows

On Windows environments running under Git Bash, MSYS, or MinGW shells (frequently used by Claude Code hook runners), absolute paths provided via environment variables like `${CLAUDE_PLUGIN_ROOT}` are often formatted in POSIX-style notation (e.g., `/c/Users/name/...`). Node.js absolute file resolution expects standard Windows drive letter notation (e.g., `C:/Users/name/...`).

To ensure cross-platform compatibility, hook commands in `.claude-plugin/plugin.json` include an inline shell translation step using `sed`:

```bash
HOOK_ROOT=$(printf %s "${CLAUDE_PLUGIN_ROOT}" | sed 's|^/\([a-zA-Z]\)/|\1:/|')
```

This expression matches a leading `/X/` pattern (where `X` is any drive letter) and transforms it into `X:/`, enabling `node "$HOOK_ROOT/src/hooks/caveman-activate.js"` to execute reliably across POSIX and Windows hosts [ [.claude-plugin/plugin.json:15-15]() ].

**Sources:**
- [.claude-plugin/plugin.json:15-15]()
- [tests/hooks/plugin-json-windows-hook-path.test.mjs:1-35]()

---

## System Entity Mapping

The following diagram bridges natural language concepts to concrete code entities in the repository for plugin discovery and activation.

```mermaid
graph TD
    subgraph "Host Discovery Space"
        MP["marketplace.json"]
        PJ["plugin.json"]
        HOOKS["hooks.json (Codex)"]
    end

    subgraph "Code Entity Space"
        ACT["src/hooks/caveman-activate.js"]
        TRK["src/hooks/caveman-mode-tracker.js"]
        SKILL["skills/caveman/SKILL.md"]
    end

    MP -->|"registers"| PJ
    PJ -->|"invokes command"| ACT
    PJ -->|"tracks prompt"| TRK
    HOOKS -->|"triggers script"| ACT
    ACT -->|"loads content"| SKILL
```

**Sources:**
- [.claude-plugin/plugin.json:1-59]()
- [.claude-plugin/marketplace.json:1-17]()
- [src/hooks/caveman-activate.js:1-120]()
- [tests/installer/codex-hooks.test.mjs:48-64]()

---

# Page: Opencode, Cursor, Gemini & Other Providers

# Opencode, Cursor, Gemini & Other Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [hooks/hooks-cursor.json](hooks/hooks-cursor.json)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [src/hooks/caveman-host-session-start.js](src/hooks/caveman-host-session-start.js)
- [src/plugins/opencode/README.md](src/plugins/opencode/README.md)
- [src/plugins/opencode/plugin.js](src/plugins/opencode/plugin.js)
- [src/plugins/opencode/server.js](src/plugins/opencode/server.js)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/host-session-start.test.mjs](tests/hooks/host-session-start.test.mjs)
- [tests/installer/_isolated-env.mjs](tests/installer/_isolated-env.mjs)
- [tests/installer/antigravity-cli.test.mjs](tests/installer/antigravity-cli.test.mjs)
- [tests/installer/codex-hooks.test.mjs](tests/installer/codex-hooks.test.mjs)
- [tests/installer/copilot-cli.test.mjs](tests/installer/copilot-cli.test.mjs)
- [tests/installer/cursor-native.test.mjs](tests/installer/cursor-native.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/gemini-install.test.mjs](tests/installer/gemini-install.test.mjs)
- [tests/installer/grok.test.mjs](tests/installer/grok.test.mjs)
- [tests/installer/hermes.test.mjs](tests/installer/hermes.test.mjs)
- [tests/installer/manifest-version.test.mjs](tests/installer/manifest-version.test.mjs)
- [tests/installer/node-floor.test.mjs](tests/installer/node-floor.test.mjs)
- [tests/installer/opencode.test.mjs](tests/installer/opencode.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)

</details>



This page details caveman's native integrations for alternative AI coding tools and environments beyond Claude Code. It covers the Opencode plugin architecture (supporting both 1.x and 2.x APIs), native skill directory deployment via `installer/lib/provider-skills.js` for Cursor, Gemini, Hermes, Grok, Antigravity, and Continue, and the `.skill` package format.

---

## 1. Opencode Plugin Architecture (1.x & 2.x)

The Opencode integration is housed in `src/plugins/opencode/` and functions as a Bun-compatible ESM module [src/plugins/opencode/package.json:5-6](). It supports two distinct generations of the Opencode runtime via separate entry points: `plugin.js` for Opencode 1.x and `server.js` for Opencode 2.x [src/plugins/opencode/server.js:1-7]().

### Key Components

| Component | Path | Role |
|:---|:---|:---|
| **Opencode 1.x Entry** | `src/plugins/opencode/plugin.js` | Main ESM module implementing 1.x lifecycle hooks [src/plugins/opencode/plugin.js:1-7](). |
| **Opencode 2.x Server** | `src/plugins/opencode/server.js` | Adapts 1.x hooks to the Opencode 2.x `ctx.session.hook` and `ctx.event.subscribe` APIs [src/plugins/opencode/server.js:8-13](). |
| **Config Helper** | `caveman-config.cjs` | Shared logic for atomic, symlink-safe flag writing [src/plugins/opencode/plugin.js:8-11](). |
| **Parse Helper** | `caveman-parse.cjs` | Shared logic for parsing mode changes from user input [src/plugins/opencode/plugin.js:79-81](). |
| **Agent Rules** | `AGENTS.md` | Injected into the Opencode config dir to provide the Tier-3 base system prompt [tests/installer/opencode.test.mjs:83-85](). |

Sources: [src/plugins/opencode/package.json:1-8](), [src/plugins/opencode/plugin.js:1-23](), [src/plugins/opencode/server.js:1-13](), [tests/installer/opencode.test.mjs:68-83]()

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how user input is processed by the plugin to transition between internal state flags and prompt reinforcements.

**Prompt Processing and State Transition**
```mermaid
graph TD
    UserPrompt["User Prompt (chat.message)"] --> Hook["chat.message hook"]
    Hook --> Parser["parseModeChange()"]
    
    subgraph "Logic Space (plugin.js)"
        Parser --> NLCheck["Regex: Natural Language Toggle"]
        Parser --> TplCheck["Regex: Command Template Match"]
        Parser --> SlashCheck["Prefix: /caveman Slash Commands"]
    end

    NLCheck -- "stop caveman" --> StateOff["Action: clear"]
    TplCheck -- "activate caveman mode: ultra" --> StateOn["Action: set (mode: ultra)"]
    SlashCheck -- "/caveman-commit" --> StateCommit["Action: set (mode: commit)"]
    
    StateOff --> Unlink["removeFlag() -> unlinkSync(.caveman-active)"]
    StateOn --> SafeWrite["safeWriteFlag(.caveman-active, mode)"]
    
    SafeWrite --> Reinforce["reinforcementLine(mode)"]
    Reinforce --> Transform["experimental.chat.system.transform"]
```
Sources: [src/plugins/opencode/plugin.js:108-131](), [src/plugins/opencode/plugin.js:25-29](), [src/plugins/opencode/plugin.js:93-93]()

### Lifecycle Hooks & API Adaptation

Opencode 1.x uses named event mappings (`event`, `chat.message`, `experimental.chat.system.transform`), whereas Opencode 2.x utilizes `server.js` to register subscribers and session hooks [src/plugins/opencode/server.js:8-13]().

**Entity Mapping: Opencode 2.x Server to Plugin Functions**
```mermaid
graph LR
    subgraph "Opencode 2.x Runtime"
        Sub["ctx.event.subscribe"]
        PromptHook["ctx.session.hook('prompt')"]
        ContextHook["ctx.session.hook('context')"]
    end

    subgraph "Code Entity Space"
        Server["src/plugins/opencode/server.js"]
        Plugin["src/plugins/opencode/plugin.js"]
        Config["src/hooks/caveman-config.js"]
    end

    Sub --> Server
    PromptHook --> Server
    ContextHook --> Server
    
    Server -- "invokes setup" --> Plugin
    Plugin -- "calls" --> Config
```
Sources: [src/plugins/opencode/server.js:38-97](), [src/plugins/opencode/plugin.js:61-75]()

Sources for Section 1: [src/plugins/opencode/package.json:1-8](), [src/plugins/opencode/plugin.js:1-157](), [src/plugins/opencode/server.js:1-97]()

---

## 2. Provider Skills, `.skill` Packages & `provider-skills.js`

To support agents like Cursor, Gemini, Hermes, Grok, Antigravity, and Continue without maintaining separate bespoke installers for each ecosystem, caveman employs a unified provider skill deployment engine implemented in `installer/lib/provider-skills.js` alongside standard `.skill` package wrappers.

### The `.skill` Package Format
A `.skill` package is a self-contained directory structure centered around a `SKILL.md` file featuring YAML frontmatter and markdown body instructions. These directories are mirrored or copied natively into target host configuration directories:

* **Cursor:** Deployed via `installer/lib/cursor-native.js` into `.cursor/skills/`.
* **Gemini CLI:** Registered via extension pathways or configuration directories.
* **Hermes Agent:** Landed under `<HERMES_HOME>/skills/productivity/` [tests/installer/hermes.test.mjs:3-6]().
* **Grok Build:** Deployed directly into `$GROK_HOME/skills/` with global rule injection via `AGENTS.md` [tests/installer/grok.test.mjs:4-6]().

**Provider Skills Distribution Pipeline**
```mermaid
graph TD
    Installer["installer/install.js"] --> ProviderLib["installer/lib/provider-skills.js"]
    
    subgraph "Target Provider Directories"
        ProviderLib --> Cursor["Cursor (.cursor/skills/)"]
        ProviderLib --> Gemini["Gemini CLI (.gemini/)"]
        ProviderLib --> Hermes["Hermes Agent (skills/productivity/)"]
        ProviderLib --> Grok["Grok Build ($GROK_HOME/skills/)"]
        ProviderLib --> Antigravity["Antigravity Provider"]
        ProviderLib --> Continue["Continue Extension"]
    end
```
Sources: [installer/install.js:28-30](), [tests/installer/hermes.test.mjs:3-8](), [tests/installer/grok.test.mjs:4-7]()

Sources for Section 2: [installer/install.js:28-30](), [tests/installer/hermes.test.mjs:1-12](), [tests/installer/grok.test.mjs:1-12]()

---

## 3. Native Extension & Manifest Management

Deployments across secondary providers maintain strict ownership journals and idempotent patching semantics to ensure clean uninstalls and avoid corrupting user configurations.

### Ownership Journals & Conflict Resolution
When installing native skills or configuration blocks (such as `AGENTS.md` in Grok or `SOUL.md` in OpenClaw), the installer records state in ownership manifests (e.g., `.caveman-hermes-ownership.json`) [tests/installer/hermes.test.mjs:144-144](). If an unowned conflicting skill exists on disk, the installer halts to prevent overwriting user data unless `--force` is explicitly supplied [tests/installer/hermes.test.mjs:100-117]().

**Uninstall and Cleanup Lifecycle**
```mermaid
graph TD
    CLI["installer/install.js --uninstall"] --> ReadJournal["Read Ownership Journal"]
    ReadJournal --> VerifyFiles["Verify File Integrity & Hashes"]
    VerifyFiles --> RemoveOwned["Remove Owned SKILL.md and Directories"]
    RemoveOwned --> CleanMarkers["Strip Fenced Blocks (<!-- caveman-begin -->)"]
    CleanMarkers --> RemoveEmpty["removeEmptyDirs()"]
```
Sources: [tests/installer/e2e.freshinstall.test.mjs:94-105](), [tests/installer/hermes.test.mjs:62-81](), [tests/installer/grok.test.mjs:68-87]()

Sources for Section 3: [tests/installer/e2e.freshinstall.test.mjs:94-105](), [tests/installer/hermes.test.mjs:62-154](), [tests/installer/grok.test.mjs:68-160]()

---

# Page: Hook Scripts & Session State

# Hook Scripts & Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/caveman-stats.toml](commands/caveman-stats.toml)
- [docs/technical/stats-accounting.md](docs/technical/stats-accounting.md)
- [plugins/caveman/skills/caveman-stats/SKILL.md](plugins/caveman/skills/caveman-stats/SKILL.md)
- [skills/caveman-stats/README.md](skills/caveman-stats/README.md)
- [skills/caveman-stats/SKILL.md](skills/caveman-stats/SKILL.md)
- [src/hooks/README.md](src/hooks/README.md)
- [src/hooks/caveman-activate.js](src/hooks/caveman-activate.js)
- [src/hooks/caveman-config.js](src/hooks/caveman-config.js)
- [src/hooks/caveman-mode-tracker.js](src/hooks/caveman-mode-tracker.js)
- [src/hooks/caveman-stats.js](src/hooks/caveman-stats.js)
- [src/hooks/caveman-statusline.ps1](src/hooks/caveman-statusline.ps1)
- [src/hooks/caveman-statusline.sh](src/hooks/caveman-statusline.sh)
- [src/hooks/checksums.sha256](src/hooks/checksums.sha256)
- [src/hooks/install.ps1](src/hooks/install.ps1)
- [src/hooks/install.sh](src/hooks/install.sh)
- [src/hooks/uninstall.ps1](src/hooks/uninstall.ps1)
- [src/hooks/uninstall.sh](src/hooks/uninstall.sh)
- [tests/hooks/standalone-install-safety.test.mjs](tests/hooks/standalone-install-safety.test.mjs)
- [tests/hooks/statusline-nudge.test.mjs](tests/hooks/statusline-nudge.test.mjs)
- [tests/hooks/subagent-start.test.mjs](tests/hooks/subagent-start.test.mjs)
- [tests/installer/slash-commands.test.mjs](tests/installer/slash-commands.test.mjs)
- [tests/test_caveman_stats.js](tests/test_caveman_stats.js)
- [tests/test_hook_missing_sibling.js](tests/test_hook_missing_sibling.js)
- [tests/test_hook_stdin_lifecycle.js](tests/test_hook_stdin_lifecycle.js)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mode_tracker.py](tests/test_mode_tracker.py)
- [tests/test_mode_tracker_ruleset.js](tests/test_mode_tracker_ruleset.js)
- [tests/test_repo_local_config.js](tests/test_repo_local_config.js)
- [tests/test_symlink_flag.js](tests/test_symlink_flag.js)
- [tests/verify_repo.py](tests/verify_repo.py)

</details>



## Purpose & Scope
This page details the implementation of the `src/hooks/` lifecycle scripts that integrate caveman with coding agents such as Claude Code. It covers execution flow for `caveman-activate.js` (`SessionStart`) and `caveman-mode-tracker.js` (`UserPromptSubmit`), the configuration resolution hierarchy in `caveman-config.js`, per-session state management, token tracking in `caveman-stats.js`, statusline badge rendering, and uninstallation safety checks.

Sources: [src/hooks/caveman-activate.js:2-15](), [src/hooks/caveman-config.js:1-36](), [src/hooks/caveman-stats.js:1-12]()

---

## 1. Lifecycle Scripts & Event Routing (`caveman-activate.js` & `caveman-mode-tracker.js`)

The hook runtime coordinates through Node.js scripts executed by host agents upon specific lifecycle triggers.

* **`caveman-activate.js`**: Registered as a `SessionStart` hook (and `SubagentStart` when invoked with `--subagent`). It initializes session state, resolves the default mode, and outputs the ruleset context [src/hooks/caveman-activate.js:2-11]().
* **`caveman-mode-tracker.js`**: Registered as a `UserPromptSubmit` hook. It inspects incoming prompts for `/caveman` slash commands, updates active mode files, and appends conversational reinforcement headers [src/hooks/caveman-mode-tracker.js:2-3](), [src/hooks/caveman-mode-tracker.js:98-124]().

Both scripts employ a defensive `requireSibling` helper to load dependencies like `caveman-config.js` and `caveman-parse.js`, avoiding unhandled `MODULE_NOT_FOUND` exceptions and suppressing opaque stack traces during partial plugin cache drifts [src/hooks/caveman-activate.js:34-70](), [src/hooks/caveman-mode-tracker.js:17-54]().

### Diagram: Session Initialization and Event Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_START["SessionStartEvent"]
        NL_PROMPT["UserPromptSubmitEvent"]
    end

    subgraph "CodeEntitySpace"
        CE_ACT["src/hooks/caveman-activate.js"]
        CE_TRK["src/hooks/caveman-mode-tracker.js"]
        CE_CFG["src/hooks/caveman-config.js"]
        CE_PRS["src/hooks/caveman-parse.js"]
    end

    NL_START --> CE_ACT
    NL_PROMPT --> CE_TRK
    CE_ACT --> CE_CFG
    CE_TRK --> CE_CFG
    CE_TRK --> CE_PRS
```
Sources: [src/hooks/caveman-activate.js:2-11](), [src/hooks/caveman-mode-tracker.js:2-3](), [src/hooks/caveman-activate.js:34-70](), [src/hooks/caveman-mode-tracker.js:17-54]()

---

## 2. Configuration Resolution Hierarchy (`caveman-config.js`)

`caveman-config.js` provides centralized configuration resolution and symlink-safe storage routines. It is structured to allow direct source evaluation via `new Function(...)` in environments like Opencode where raw disk requires are constrained [src/hooks/caveman-config.js:4-12]().

### Resolution Order for Default Mode
When determining the active mode for a session, `caveman-config.js` evaluates sources in strict priority order:
1. **Environment Variable**: `CAVEMAN_DEFAULT_MODE` [src/hooks/caveman-config.js:15-15]().
2. **Repo-Local Config**: Walks up from `process.cwd()` to the filesystem root, checking `.caveman/config.json` then `.caveman.json` [src/hooks/caveman-config.js:16-23](), [src/hooks/caveman-config.js:113-138]().
3. **User Config File**: 
   - `$XDG_CONFIG_HOME/caveman/config.json` (if set) [src/hooks/caveman-config.js:25-25]()
   - `~/.config/caveman/config.json` (macOS/Linux) [src/hooks/caveman-config.js:26-26]()
   - `%APPDATA%\caveman\config.json` (Windows) [src/hooks/caveman-config.js:27-29]()
4. **Built-in Default**: `'caveman'` [src/hooks/caveman-config.js:29-29]().

Configuration files support JSONC (comments and trailing commas) and are decoded via `parseConfigFile()` with handling for BOM markers [src/hooks/caveman-config.js:30-31](), [src/hooks/caveman-config.js:145-158]().

### Diagram: Configuration Resolution and Parsing

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_ENV["EnvironmentConfig"]
        NL_REPO["RepoLocalConfig"]
        NL_USER["UserConfigDirectory"]
    end

    subgraph "CodeEntitySpace"
        CE_RESOLVE["src/hooks/caveman-config.js"]
        CE_FIND["findRepoConfigPath()"]
        CE_PARSE["parseConfigFile()"]
        CE_CANON["canonicalMode()"]
    end

    NL_ENV --> CE_RESOLVE
    NL_REPO --> CE_FIND
    NL_USER --> CE_RESOLVE
    CE_FIND --> CE_PARSE
    CE_RESOLVE --> CE_PARSE
    CE_PARSE --> CE_CANON
```
Sources: [src/hooks/caveman-config.js:14-36](), [src/hooks/caveman-config.js:113-158]()

---

## 3. Session Store & State Persistence

State management distinguishes between machine-wide configuration mirrors and per-session runtime contexts.

* **Per-Session State**: Scoped by `session_id`, stored in `.caveman-sessions/` within the configuration directory to prevent multi-session interference [src/hooks/caveman-activate.js:12-14](), [src/hooks/caveman-config.js:85-88]().
* **Legacy Machine-Wide Mirror**: `.caveman-active` acts as a last-write-wins mirror for external tools and third-party statuslines expecting a flat flag file [src/hooks/caveman-config.js:78-82]().
* **Previous Mode Tracking**: `.caveman-active.prev` preserves prose mode settings before one-shot independent modes (`/caveman-commit`, `/caveman-review`, `/caveman-compress`) are invoked [src/hooks/caveman-mode-tracker.js:98-114]().

### Security & Hardening (`safeWriteFlag`)
State modifications are governed by `safeWriteFlag()` in `caveman-config.js`:
* **Symlink Refusal**: Rejects operations if target flag files are symbolic links, preventing arbitrary file clobbering [src/hooks/caveman-config.js:121-123]().
* **Atomic Writes**: Writes via temporary files followed by atomic renames.
* **Strict Permissions**: Files are written with `0600` permissions.

Sources: [src/hooks/caveman-config.js:85-88](), [src/hooks/caveman-config.js:140-170](), [tests/test_symlink_flag.js:96-140]()

---

## 4. Token Tracking & Analytics (`caveman-stats.js`)

`caveman-stats.js` reads session JSONL transcripts to aggregate true token usage and mode attribution [src/hooks/caveman-stats.js:2-10]().

* **Session Deduplication**: Claude Code emits multiple JSONL entries per API response (one per content block). `caveman-stats.js` groups entries by `message.id` and `requestId` to ensure billed token usage is counted exactly once [tests/test_caveman_stats.js:123-142]().
* **Metrics Tracked**: Sums `output_tokens` and `cache_read_input_tokens`, calculating associated USD costs based on model lookup tables [src/hooks/caveman-stats.js:103-132](), [tests/test_caveman_stats.js:114-121]().
* **SessionEnd Recorder**: Invoked with `--record` via stdin to append lifetime summary snapshots to `.caveman-history.jsonl` silently with `exit 0` [src/hooks/caveman-stats.js:10-12](), [src/hooks/caveman-stats.js:61-62]().

Sources: [src/hooks/caveman-stats.js:2-12](), [src/hooks/caveman-stats.js:103-132](), [tests/test_caveman_stats.js:123-142]()

---

## 5. Statusline Badges, Checksums & Uninstallation

* **Statusline Badges**: `caveman-statusline.sh` and `caveman-statusline.ps1` query the active session flag and `.caveman-statusline-suffix` to render status badges with minimal terminal latency [src/hooks/caveman-statusline.sh:1-30](), [src/hooks/caveman-statusline.ps1:1-30]().
* **Checksums Manifest**: `src/hooks/checksums.sha256` pins expected cryptographic hashes for all hook scripts and configuration files, ensuring verification tools can detect drift [src/hooks/checksums.sha256:1-10]().
* **CommonJS Marker**: `src/hooks/package.json` contains `{"type": "commonjs"}` to ensure Node treats hook files as CommonJS modules supporting `require()` and `__dirname` [src/hooks/checksums.sha256:1]().
* **Uninstallation Safety**: `uninstall.sh` and `uninstall.ps1` execute a strict safety sequence:
  1. Modifies `settings.json` *before* deleting hook files to prevent `MODULE_NOT_FOUND` errors on subsequent agent boots [src/hooks/uninstall.sh:41-47](), [src/hooks/uninstall.ps1:43-48]().
  2. Filters entries against the `MANAGED` set of script basenames to avoid removing user-authored hooks [src/hooks/uninstall.sh:87-95](), [src/hooks/uninstall.ps1:95-98]().
  3. Preserves existing `settings.json.bak` backups if already present [src/hooks/uninstall.sh:59-64](), [src/hooks/uninstall.ps1:62-66]().

Sources: [src/hooks/checksums.sha256:1-10](), [src/hooks/uninstall.sh:41-64](), [src/hooks/uninstall.ps1:43-66](), [src/hooks/uninstall.sh:87-95]()

---

# Page: pi-extension & Native Extensions

# pi-extension & Native Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/scripts/bundle-pi-extension.mjs](packages/cli/scripts/bundle-pi-extension.mjs)
- [packages/cli/tests/agent-compression-conformance.runtime.mjs](packages/cli/tests/agent-compression-conformance.runtime.mjs)
- [packages/cli/tests/codex-subscription-wrap.runtime.mjs](packages/cli/tests/codex-subscription-wrap.runtime.mjs)
- [packages/cli/tests/porcelain.runtime.mjs](packages/cli/tests/porcelain.runtime.mjs)
- [packages/pi-extension/CHANGELOG.md](packages/pi-extension/CHANGELOG.md)
- [packages/pi-extension/README.md](packages/pi-extension/README.md)
- [packages/pi-extension/src/index.ts](packages/pi-extension/src/index.ts)
- [packages/pi-extension/src/lifecycle.ts](packages/pi-extension/src/lifecycle.ts)
- [packages/pi-extension/src/protocol.ts](packages/pi-extension/src/protocol.ts)
- [packages/pi-extension/src/provider.ts](packages/pi-extension/src/provider.ts)
- [packages/pi-extension/src/recovery.ts](packages/pi-extension/src/recovery.ts)
- [packages/pi-extension/src/testable.ts](packages/pi-extension/src/testable.ts)
- [packages/pi-extension/src/tool-output.ts](packages/pi-extension/src/tool-output.ts)
- [packages/pi-extension/tests/fixtures/stub-caveman-mcp.mjs](packages/pi-extension/tests/fixtures/stub-caveman-mcp.mjs)
- [packages/pi-extension/tests/fixtures/stub-provider-extension.mjs](packages/pi-extension/tests/fixtures/stub-provider-extension.mjs)
- [packages/pi-extension/tests/integration.runtime.mjs](packages/pi-extension/tests/integration.runtime.mjs)
- [packages/pi-extension/tests/protocol.runtime.mjs](packages/pi-extension/tests/protocol.runtime.mjs)
- [packages/pi-extension/tests/provider.runtime.mjs](packages/pi-extension/tests/provider.runtime.mjs)
- [packages/pi-extension/tests/recovery.runtime.mjs](packages/pi-extension/tests/recovery.runtime.mjs)
- [proxy/internal/gateway/codex_native_route_test.go](proxy/internal/gateway/codex_native_route_test.go)

</details>



This page documents the architecture, implementation, and data flow of `packages/pi-extension`, Caveman's native host extension for the Pi coding agent. The extension performs four core functions: proxy routing of model endpoints, exact tool output recovery via `caveman_retrieve` and the shared CCR store, native lifecycle event bridging, and honest fallback when local binaries or gateway proofs are unavailable.

Sources: `packages/pi-extension/src/index.ts:1-26()`, `packages/pi-extension/README.md:1-47()`

---

## Architecture & Factory Initialization

The Pi extension registers synchronously with the host environment upon loading, ensuring that Pi can inspect commands and tool registrations without executing background health-checks or spawning child processes prematurely. Pi executes extension factories during non-session invocations (such as model catalog listing), which makes lazy initialization a strict architectural requirement.

```mermaid
graph TD
    subgraph "Pi Host"
        A["Extension Loading"] --> B["Default Factory export default function pi ExtensionAPI"]
        B --> C["Synchronous HookBridge & RecoveryClient Instantiation"]
        C --> D["Register Model-Visible Tool caveman_retrieve"]
    end
    subgraph "Session Activation"
        E["SessionStart Event"] --> F["readLiveRunState readRunState"]
        F --> G["proxyAliveOnce /health/live check"]
        G -->|Success| H["OpenGate & Apply ProviderRouter"]
        G -->|Failure| I["Direct Mode Fallback"]
    end
    B -.-> E
    
    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```
*Diagram 1: Pi Extension Lifecycle and Gated Activation Flow linking natural host initialization with `packages/pi-extension/src/index.ts` functions.*

When a session initializes, the extension inspects the local runtime state files (`$CAVEMAN_HOME/run/<port>.json`) to acquire the active instance token and compatibility upstreams.

Sources: `packages/pi-extension/src/index.ts:112-111()`, `packages/pi-extension/src/recovery.ts:40-78()`

---

## Proxy Routing & Protocol Enforcement

The `ProviderRouter` class modifies the active model's base URL to route traffic through the local Caveman proxy (`/w/pi/...`) while preserving the host's SDK-specific compatibility settings, pricing parameters, and authentication handlers.

### Supported Model APIs

The routing table maps Pi model APIs to specific gateway subpaths:

| Model API | Gateway Route Path | Upstream Target |
| :--- | :--- | :--- |
| `anthropic-messages` | `/w/pi` | `api.anthropic.com` |
| `openai-completions` | `/w/pi/openai/v1` | `api.openai.com` |
| `openai-responses` | `/w/pi/openai/v1` | `api.openai.com` |
| `google-generative-ai` | `/w/pi/v1beta` | `generativelanguage.googleapis.com` |
| `openai-codex-responses` (`openai-codex`) | `/w/pi` | `chatgpt.com` |

To prevent routing collisions or unintended proxy loops, validation checks verify loopback addresses, process PID liveness from run-state records (`run/<port>.json`), and header integrity.

Sources: `packages/pi-extension/src/provider.ts:13-49()`, `packages/pi-extension/src/protocol.ts:95-127()`

---

## Exact Recovery Client & CCR Integration

The `RecoveryClient` manages a long-lived stdio subprocess running the Go `caveman-mcp` binary. This architecture maintains the retrieve anti-storm ledger inside the process memory while leveraging the durable Content-Addressed Recovery store (`ccr.db`) located in `$CAVEMAN_HOME`.

```mermaid
graph TD
    subgraph "Host Prompt / Tool Output"
        A["Tool Execution Output"] --> B["shrinkToolResult"]
        B --> C["Generate CCR Handle ccr_..."]
    end
    subgraph "RecoveryClient"
        C --> D["ensure bringUp check"]
        D -->|Child Alive| E["Call tools/call caveman_retrieve"]
        D -->|Child Dead/Missing| F["Spawn caveman-mcp binary"]
        F --> E
        E --> G["Verify hash & byte length via verify_only"]
    end
    subgraph "CCR SQLite Store"
        G --> H["Read ~/.caveman/ccr.db"]
        H --> I["Return Exact Original Bytes"]
    end

    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```
*Diagram 2: Exact Recovery Data Flow showing `RecoveryClient` integration with `caveman-mcp` and the CCR store.*

The client enforces strict timeouts during handshakes (`INIT_TIMEOUT_MS = 2000`) to prevent unmanaged MCP processes from locking Pi startup sessions.

Sources: `packages/pi-extension/src/recovery.ts:40-78()`, `packages/pi-extension/src/protocol.ts:80-90()`

---

## Lifecycle Bridging & Bundling

The extension bridges Pi session, turn, and tool events into the Caveman native runtime through `HookBridge`.

- **Core Context Injection**: Core instructions are injected via byte-stable system prompts, while per-prompt transient context rides on hidden runtime messages to protect provider prefix caches.
- **Post-Tool Output Shrinking**: Tool execution outputs are evaluated against byte caps (`MAX_TOOL_OUTPUT_BYTES`) and replaced with compressed references only when verified against the recovery client.
- **Bundling**: The extension bundles its assets into a single distribution target using rollup configuration scripts (`packages/cli/scripts/bundle-pi-extension.mjs`).

Sources: `packages/pi-extension/src/index.ts:1-19()`, `packages/pi-extension/CHANGELOG.md:1-17()`

---

# Page: Installer System

# Installer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)

</details>



## Purpose and Scope

The `caveman` installation architecture provides a unified cross-platform installation system (`installer/install.js`) that provisions 30+ AI coding agent integrations across macOS, Linux, and Windows environments [installer/install.js:1-12](). This page serves as a high-level overview of the installer subsystem, covering bootstrap shims, agent provider matrix detection, ownership journals, and safe uninstall lifecycles. 

For deep technical details, refer to the child pages:
- **[Bootstrap Shims & Provider Discovery](#4.1)** — `install.sh` / `install.ps1` ref fetching, Node/Bun runtime validation, package-runner invocation, and the `PROVIDERS` matrix.
- **[Owned Installs, Settings & Uninstall Safety](#4.2)** — `installer/lib/owned-install.js` journals, JSONC-tolerant `settings.js`, OpenClaw workspace merging, and uninstall safety.
- **[Cross-Platform & Windows Concerns](#4.3)** — Windows/PowerShell path handling, portable process spawning, secure home ACLs, and platform tests.

---

## Unified Installer & Architecture Overview

The installation pipeline replaces legacy multi-script designs with a single Node.js script (`installer/install.js`) that operates with zero npm runtime dependencies using only the standard library [installer/install.js:1-15](). It coordinates configuration merging, hook deployment, and provider discovery.

```mermaid
graph TD
    Shim["install.sh / install.ps1"] -->|"Delegates via npx / local execution"| InstallJS["installer/install.js"]
    InstallJS --> ParseArgs["parseCommandArgs()"]
    ParseArgs --> RuntimeChk["Node >= 18 / Bun Detect"]
    RuntimeChk --> ProvMatrix["PROVIDERS Detection Matrix"]
    ProvMatrix --> Owners["installer/lib/owned-install.js"]
    ProvMatrix --> Settings["installer/lib/settings.js"]
    ProvMatrix --> OpenClaw["installer/lib/openclaw.js"]
```
Sources: [installer/install.js:1-37](), [install.sh:1-43](), [install.ps1:1-55]()

---

## Bootstrap Shims & Provider Discovery

Installation begins via thin bootstrap shims (`install.sh` and `install.ps1`) or direct execution of `installer/install.js` [installer/install.js:10-13](). These shims validate runtime constraints (requiring Node.js $\ge 18$ or Bun as an experimental fallback) and fetch release-pinned payloads (`PINNED_REF`) to prevent drift [installer/install.js:39-55]().

For details, see [Bootstrap Shims & Provider Discovery](#4.1).

Sources: [installer/install.js:39-55](), [install.sh:22-52](), [install.ps1:33-63]()

---

## Owned Installs, Settings & Uninstall Safety

To prevent configuration corruption, the installer uses JSONC-tolerant readers/writers in `installer/lib/settings.js` that preserve comments and trailing commas [installer/install.js:25](). It records created state and file modifications using ownership journals in `installer/lib/owned-install.js` and `installer/lib/openclaw.js` [installer/install.js:26-27](). Uninstall operations verify ownership before deleting hooks or registry keys, ensuring foreign plugins are never disrupted [installer/install.js:72-87]().

```mermaid
graph LR
    subgraph "Settings and Journals"
        SettingsJS["installer/lib/settings.js"]
        OwnedJS["installer/lib/owned-install.js"]
        OpenclawJS["installer/lib/openclaw.js"]
    end
    subgraph "Target Artifacts"
        SettingsJSON["settings.json"]
        JournalFile[".caveman-journal"]
        SoulMarkdown["SOUL.md"]
    end
    SettingsJS -->|"readSettings() writeSettings()"| SettingsJSON
    OwnedJS -->|"trackOwnership()"| JournalFile
    OpenclawJS -->|"atomicWriteRegular()"| SoulMarkdown
```
Sources: [installer/lib/settings.js:1-6](), [installer/lib/owned-install.js:1-15](), [installer/lib/openclaw.js:1-44]()

For details, see [Owned Installs, Settings & Uninstall Safety](#4.2).

---

## Cross-Platform & Windows Concerns

Cross-platform compatibility requires careful path normalization across POSIX and Windows PowerShell environments. The installer utilizes `installer/lib/platform-paths.js` and `installer/lib/portable-process.js` to handle process spawning, safe home directory ACLs, and wedge installer configurations without quoting errors [installer/install.js:31-33]().

For details, see [Cross-Platform & Windows Concerns](#4.3).

Sources: [installer/install.js:31-33](), [tests/installer/node-floor.test.mjs:1-20]()

---

# Page: Bootstrap Shims & Provider Discovery

# Bootstrap Shims & Provider Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [docs/technical/installer-provider-discovery.md](docs/technical/installer-provider-discovery.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [installer/lib/settings.js](installer/lib/settings.js)
- [package.json](package.json)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.dryrun.test.mjs](tests/installer/e2e.dryrun.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/mcp-command-args.test.mjs](tests/installer/mcp-command-args.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/platform-paths.test.mjs](tests/installer/platform-paths.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/skills-global-install.test.mjs](tests/installer/skills-global-install.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)
- [tests/installer/unit.argv.test.mjs](tests/installer/unit.argv.test.mjs)
- [tests/installer/unit.settings.test.mjs](tests/installer/unit.settings.test.mjs)

</details>



### Purpose and Scope
This page details the implementation of Caveman's unified cross-platform installation architecture. It covers the bootstrap shims (`install.sh` and `install.ps1`), remote ref-pinned fetching to prevent drift, Node.js and Bun runtime validation, package-runner invocation strategies (including npm 12 `--allow-git=root` mitigation), and the declarative `PROVIDERS` detection matrix used to discover and wire over 30 coding agents.

---

## 1. Bootstrap Shims & Pinned-Ref Fetching

The installation entry points are thin shell shims (`install.sh` and `install.ps1`) designed to delegate execution to the core installer script (`installer/install.js`) [install.sh:2-5, install.ps1:1-4](). To guarantee supply-chain integrity and prevent breaking changes from unvetted updates, remote execution via `curl | bash` or `irm | iex` is strictly pinned to an immutable release tag (`PINNED_REF`) rather than the moving `main` branch [install.sh:25, install.ps1:35, installer/install.js:50]().

When invoked from a local repository checkout, the shims detect the local file structure and execute `installer/install.js` directly, bypassing network calls and supporting offline installations [install.sh:107-116, install.ps1:70-77]. When executed remotely, they delegate execution through `npx` or `bun x`, forwarding arguments while retaining the release pin [install.sh:120-148, install.ps1:80-107].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User One-Liner (curl|bash)"] --> B["Shell Shim (install.sh / install.ps1)"]
        B --> C["Local Clone Check"]
        C -->|Found| D["Direct Execution of Local Installer"]
        C -->|Missing| E["Remote Pinned Fetch via npx/bun"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> F["install.sh: first_run()"]
        B --> G["install.ps1: Install-Caveman()"]
        D --> H["installer/install.js"]
        E --> I["packages/shared/contracts / installer/install.js"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Bootstrap execution flow bridging natural language installation requests to internal script entry points.*

Sources: `install.sh:1-150`, `install.ps1:1-143`, `installer/install.js:40-55`, `tests/installer/shim-security.test.mjs:38-70`

---

## 2. Node and Bun Runtime Detection & Execution

The installer shims enforce explicit runtime prerequisites before executing any logic [install.sh:30-52, install.ps1:40-63]. Node.js version 18 or higher is required as the primary runtime (`MIN_NODE_MAJOR = 18`) [installer/install.js:43]. 

1. **Runtime Prioritization**: Node.js is probed first via `command -v node` or `Get-Command node` [install.sh:33, install.ps1:42].
2. **Bun Fallback**: If Node is absent, Bun is accepted as an experimental skills-only fallback runtime (`IS_BUN`) [installer/install.js:36, install.sh:34, install.ps1:44]. Bun does not require a separate `bunx` invocation, utilizing `bun x --bun` to override shebangs [install.ps1:79-80].
3. **Version Validation**: If Node is present, its major version is parsed from `process.versions.node`. Versions below 18 trigger an immediate exit with upgrade diagnostics [install.sh:45-51, install.ps1:57-63].

Sources: `installer/install.js:36-43`, `install.sh:30-52`, `install.ps1:40-63`, `tests/installer/bun-runtime.test.mjs`

---

## 3. Package-Runner Invocation & NPM 12 Handling

When remote execution occurs via `npx`, modern npm versions introduce security constraints that must be handled dynamically. Specifically, `npm` version 12 and above disables git package fetches by default, raising an `EALLOWGIT` error when fetching `github:JuliusBrussee/caveman` [INSTALL.md:66, install.sh:144, install.ps1:103].

The installer inspects the host `npx` version major [install.sh:137-142, install.ps1:97-101]. If `npxMajor >= 12`, the package runner invocation explicitly injects the `--allow-git=root` flag to permit fetching the pinned repository reference without opening a global security hole [install.sh:144, install.ps1:104]:

```javascript
// installer/lib/package-runner.js abstraction
function packageInvocation(repo, ref, args) {
  // Computes correct npx/bun execution arrays with version-specific flags
}
```

Sources: `installer/lib/package-runner.js`, `install.sh:126-148`, `install.ps1:82-108`, `INSTALL.md:66`

---

## 4. The `PROVIDERS` Detection Matrix & Soft Providers

Agent detection and installation are managed by the declarative `PROVIDERS` data structure inside `installer/install.js`. Each entry defines target paths, configuration file writers, settings merger hooks, and whether an agent represents a **hard provider** (native extension or plugin hook integration) or a **soft provider** (rule-file-only or workspace skill target).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Unified Installer Execution (install.js)"] --> B["Detect Installed Coding Agents"]
        B --> C["Hard Provider Routing (Plugins/Hooks)"]
        B --> D["Soft Provider Routing (Rule Files/Skills)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A --> E["installer/install.js: parseArgs()"]
        B --> F["installer/install.js: PROVIDERS Matrix"]
        C --> G["installer/lib/settings.js"]
        D --> H["installer/lib/provider-skills.js"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Agent provider discovery architecture mapping runtime environment probes to declarative registration routines.*

The detection matrix cycles through registered identifiers, interrogates standard configuration paths (such as `~/.claude.json`, `.cursor/`, or global agent directories), and applies modifications using JSONC-tolerant readers/writers [installer/lib/settings.js] to preserve comments and user formatting. Soft providers receive standard markdown rule injections or skill links via `npx skills add` equivalents without attempting background daemon hooks.

Sources: `installer/install.js`, `installer/lib/settings.js`, `installer/lib/provider-skills.js`, `tests/installer/unit.settings.test.mjs:20-88`

---

# Page: Owned Installs, Settings & Uninstall Safety

# Owned Installs, Settings & Uninstall Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [docs/technical/installer-provider-discovery.md](docs/technical/installer-provider-discovery.md)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [installer/lib/settings.js](installer/lib/settings.js)
- [src/hooks/README.md](src/hooks/README.md)
- [src/hooks/install.ps1](src/hooks/install.ps1)
- [src/hooks/install.sh](src/hooks/install.sh)
- [src/hooks/uninstall.ps1](src/hooks/uninstall.ps1)
- [src/hooks/uninstall.sh](src/hooks/uninstall.sh)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/standalone-install-safety.test.mjs](tests/hooks/standalone-install-safety.test.mjs)
- [tests/hooks/subagent-start.test.mjs](tests/hooks/subagent-start.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.dryrun.test.mjs](tests/installer/e2e.dryrun.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/mcp-command-args.test.mjs](tests/installer/mcp-command-args.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/platform-paths.test.mjs](tests/installer/platform-paths.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/skills-global-install.test.mjs](tests/installer/skills-global-install.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)
- [tests/installer/unit.argv.test.mjs](tests/installer/unit.argv.test.mjs)
- [tests/installer/unit.settings.test.mjs](tests/installer/unit.settings.test.mjs)

</details>



This page details the core subsystems responsible for safe installation, tracking, modification, and uninstallation across the `caveman` environment. It covers ownership journaling (`installer/lib/owned-install.js`), JSONC-tolerant settings management (`installer/lib/settings.js`), OpenClaw workspace integration (`installer/lib/openclaw.js`), secure remote script and asset downloading (`installer/install.js`), and strict uninstall lifecycle safeguards.

---

## 1. Ownership Journals and Backups

The installer maintains strict transactional boundaries when writing files to user configuration directories (e.g., `~/.claude/`, `~/.openclaw/workspace/`). To prevent file system pollution and ensure complete reversibility, ownership is recorded using local journals.

*   `installer/lib/owned-install.js` tracks files and directories created during an install session.
*   State directories and files created in external workspaces (such as OpenClaw) write tracking metadata into `.caveman-created-dirs.json` [installer/lib/openclaw.js:38-38].
*   Backups (`settings.json.bak`) are created strictly *once* per installation lifecycle [src/hooks/install.ps1:160-166]. The installer and uninstaller inspect existing backup files to ensure an existing user backup is never overwritten, protecting the sole pre-caveman configuration state [src/hooks/uninstall.ps1:60-66, src/hooks/uninstall.sh:59-64].

Sources: `[installer/lib/owned-install.js:1-50](), [installer/lib/openclaw.js:35-40](), [src/hooks/install.ps1:160-166]()`

---

## 2. JSONC-Tolerant Settings Management

Standard parsers fail when reading configuration files containing comments or trailing commas (common in tools like Claude Code's `settings.json`). `installer/lib/settings.js` implements a robust JSONC-tolerant read/write cycle with string-aware parsing.

### Core Functions & Data Flow

```mermaid
title "JSONC Settings Resolution and Mutation Pipeline"
graph TD
    A["RawSettingsFile"] --> B["SETTINGS.readSettings"]
    B --> C{Strict JSON.parse?}
    C -- Yes --> D["ParsedObject"]
    C -- No --> E["SETTINGS.stripJsonComments"]
    E --> F["SETTINGS.stripTrailingCommas"]
    F --> G["Parse JSONC String"]
    G --> D
    D --> H["SETTINGS.addCommandHook / removeCavemanHooks"]
    H --> I["SETTINGS.writeSettings"]
    I --> J["Atomic Write & Optional BOM Preservation"]

    classDef default stroke:#000,fill:#fff;
```

*   `SETTINGS.readSettings(path, meta)` [installer/lib/settings.js:129-153]: Attempts strict `JSON.parse` first. On syntax failure, it strips comments and trailing commas before re-attempting parse.
*   `SETTINGS.stripJsonComments(src)` [installer/lib/settings.js:32-64]: A hand-rolled state machine tracking string literals (`""`, `''`) and escape sequences (`\\`) to prevent comment stripping inside quoted string values (addressing issue #595).
*   `SETTINGS.stripTrailingCommas(src)` [installer/lib/settings.js:72-95]: Removes trailing commas preceding `}` or `]` tokens while ignoring identical punctuation inside string payloads.
*   `SETTINGS.writeSettings(path, obj)` [installer/lib/settings.js:158-185]: Performs an atomic file write using a temporary sibling file followed by `fs.renameSync()`, setting file permissions to `0600` and preserving UTF-8 Byte Order Marks (BOM) when present (supporting Windows PowerShell-generated configurations).

Sources: `[installer/lib/settings.js:1-185]()`

---

## 3. OpenClaw Workspace Merging

OpenClaw manages isolated gateway workspaces at `~/.openclaw/workspace/`. Because OpenClaw loads skills on-demand via an index list while auto-injecting foundational prompt markdown (`SOUL.md`) on every turn, `installer/lib/openclaw.js` performs dual-target integration.

1.  **Skill Placement**: Copies the core skill payload into `<workspace>/skills/caveman/SKILL.md`, injecting OpenClaw-required frontmatter keys (`version`, `always: true`) via `splitFrontmatter()` [installer/lib/openclaw.js:12-15, 169-181].
2.  **Soul Injection**: Appends a marker-fenced bootstrap block into `<workspace>/SOUL.md` [installer/lib/openclaw.js:16-18]:
    ```markdown
    <!-- caveman-begin -->
    ... injected rules ...
    <!-- caveman-end -->
    ```
3.  **Idempotency & Reversibility**: Uninstallation reads the journaled file stats, strips the exact fenced block from `SOUL.md` without disturbing user-authored prompts, and prunes empty journaled directories.

Sources: `[installer/lib/openclaw.js:1-150]()`

---

## 4. Download Hardening

When running via detached wrappers or remote network scripts (e.g., `curl | bash`), `installer/install.js` enforces strict security boundaries on artifact acquisition through `downloadTo()` [tests/installer/download-hardening.test.mjs:1-30].

*   **Protocol Enforcement**: Redirects defaulting to non-HTTPS endpoints (e.g., `http://`) are explicitly intercepted and rejected with a non-HTTPS error [tests/installer/download-hardening.test.mjs:61-67].
*   **Redirect Limits**: Bounded by `DOWNLOAD_MAX_REDIRECTS` to prevent infinite redirect loops [tests/installer/download-hardening.test.mjs:69-92].
*   **Size Caps**: Responses exceeding `DOWNLOAD_MAX_BYTES` throw an overflow exception, immediately deleting partial temporary artifacts from the disk [tests/installer/download-hardening.test.mjs:94-136].
*   **Timeouts**: Enforces `DOWNLOAD_TIMEOUT_MS` on hanging network streams.

Sources: `[installer/install.js:1-150](), [tests/installer/download-hardening.test.mjs:1-136]()`

---

## 5. Uninstall Lifecycle & Safety

Uninstallation must remove integration artifacts while leaving external user modifications and lifetime telemetry intact.

### Uninstall Data-Flow & Safety Checks

```mermaid
title "Uninstall Sequence and Safety Boundaries"
graph TD
    A["Uninstall Invocation --uninstall"] --> B{Node Runtime Available?}
    B -- No --> C["Abort (Prevent stranded references #471)"]
    B -- Yes --> D["Read & Parse settings.json (JSONC tolerant)"]
    D --> E["isManaged(command) Check"]
    E --> F["Remove Managed Hooks & statusLine entries"]
    F --> G["SETTINGS.writeSettings (Atomic)"]
    G --> H["Delete Managed Hook Files in hooks/"]
    H --> I["Delegate Native Agent Removal (caveman disable --all)"]
    I --> J["Preserve Lifetime History (.caveman-history.jsonl)"]

    classDef default stroke:#000,fill:#fff;
```

*   **Node Presence Guard**: Both shell uninstall scripts (`src/hooks/uninstall.sh`, `src/hooks/uninstall.ps1`) and `installer/install.js` verify that `node` is available on `PATH` before editing `settings.json`. If missing, uninstallation aborts immediately rather than deleting script files while leaving `settings.json` pointing at non-existent targets (preventing the `#471` startup error) [src/hooks/uninstall.sh:48-57, src/hooks/uninstall.ps1:50-58].
*   **Scoped Basename Matching (`isManaged`)**: Uninstallation checks hook command tokens using strict base-name matching (`MANAGED = new Set(['caveman-activate.js', 'caveman-mode-tracker.js', ...])`) [src/hooks/uninstall.sh:91-109, src/hooks/uninstall.ps1:95-111]. This prevents broad substring matches (such as a user-authored path containing the word `caveman`) from accidentally purging foreign hooks [src/hooks/uninstall.sh:87-90].
*   **Native Agent Delegation**: When the global `caveman` CLI is present on disk, uninstall invokes `caveman disable --all` to clean up deep provider profiles, while safely preserving lifetime activity logs such as `.caveman-history.jsonl` [tests/installer/e2e.freshinstall.test.mjs:110-137, tests/installer/uninstall-safety.test.mjs:118-137].

Sources: `[src/hooks/uninstall.sh:1-150](), [src/hooks/uninstall.ps1:1-152](), [tests/installer/e2e.freshinstall.test.mjs:110-137](), [tests/installer/uninstall-safety.test.mjs:95-137]()`

---

# Page: Cross-Platform & Windows Concerns

# Cross-Platform & Windows Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/delegate/portable-process.mjs](agents/delegate/portable-process.mjs)
- [evals/plot.py](evals/plot.py)
- [installer/lib/portable-process.js](installer/lib/portable-process.js)
- [packages/cli/scripts/gen-wedge-installer.mjs](packages/cli/scripts/gen-wedge-installer.mjs)
- [packages/cli/src/git-safe.ts](packages/cli/src/git-safe.ts)
- [packages/cli/src/home-acl.ts](packages/cli/src/home-acl.ts)
- [packages/cli/src/portable-command.ts](packages/cli/src/portable-command.ts)
- [packages/cli/tests/harness/stub-bin.mjs](packages/cli/tests/harness/stub-bin.mjs)
- [packages/cli/tests/portable-command.runtime.mjs](packages/cli/tests/portable-command.runtime.mjs)
- [packages/cli/tests/windows-platform.runtime.mjs](packages/cli/tests/windows-platform.runtime.mjs)
- [packages/pi-extension/src/portable-command.ts](packages/pi-extension/src/portable-command.ts)
- [packages/pi-extension/tests/portable-command.runtime.mjs](packages/pi-extension/tests/portable-command.runtime.mjs)
- [proxy/internal/gitsafe/gitsafe_test.go](proxy/internal/gitsafe/gitsafe_test.go)
- [proxy/internal/securehome/securehome.go](proxy/internal/securehome/securehome.go)
- [proxy/internal/securehome/securehome_other.go](proxy/internal/securehome/securehome_other.go)
- [proxy/internal/securehome/securehome_test.go](proxy/internal/securehome/securehome_test.go)
- [proxy/internal/securehome/securehome_windows.go](proxy/internal/securehome/securehome_windows.go)
- [proxy/internal/securehome/securehome_windows_test.go](proxy/internal/securehome/securehome_windows_test.go)
- [src/mcp-servers/caveman-shrink/spawn-options.js](src/mcp-servers/caveman-shrink/spawn-options.js)
- [tests/installer/mcp-shrink-windows.test.mjs](tests/installer/mcp-shrink-windows.test.mjs)
- [tests/installer/portable-process.test.mjs](tests/installer/portable-process.test.mjs)
- [tests/installer/unit.wedge-locks.test.mjs](tests/installer/unit.wedge-locks.test.mjs)

</details>



## Purpose & Scope
This page details caveman's cross-platform abstraction layer, with a primary focus on Windows and PowerShell compatibility, robust process spawning over Windows command shims (`.cmd`/`.bat`), secure directory Access Control Lists (ACLs) for `CAVEMAN_HOME`, concurrent wedge installer generation under file locks (`EBUSY`/`EPERM`), and platform-path unit test suites.

---

## 1. Windows & PowerShell Path Normalization
On Windows, hook invocations and lifecycle commands frequently span across environments (Node.js runtimes, Go binaries, PowerShell terminals, and CMD shells). The CLI and extensions normalize paths to prevent command injection, directory traversal, and path-separator mismatches.

Path normalization routines (`normalizeHookPath`, `quoteHookPath`, and `nativeHookInvocation`) format absolute paths for PowerShell safety [packages/cli/tests/windows-platform.runtime.mjs:87-125]():
- Backslashes (`\`) are converted to forward slashes (`/`) for uniform shell interpolation.
- Spaces and special characters (such as `$`, backticks, and single quotes) are safely quoted and escaped [packages/cli/tests/windows-platform.runtime.mjs:87-101]().
- Named pipes for the Go-to-Node native runtime (`nativePipePath`) generate consistent IPC paths under non-ASCII user profiles (e.g., hashed user home directories) [packages/cli/tests/windows-platform.runtime.mjs:130-133]().

Sources: `packages/cli/tests/windows-platform.runtime.mjs:28-133`

---

## 2. Portable-Command and Portable-Process Spawning
Node's standard `child_process.execFile` or `spawn` fails on Windows when invoked on `.cmd` shims created by `npm` or `pnpm` (often yielding `spawn EFTYPE` or `EINVAL`) because Windows command shims are batch scripts rather than native binaries. Caveman implements a portable command resolution and un-wrapping layer in `packages/cli/src/portable-command.ts` and `installer/lib/portable-process.js` [packages/cli/src/portable-command.ts:1-121](), [installer/lib/portable-process.js:1-133]().

```mermaid
graph TD
    A["Command Invocation"] --> B["resolveWindowsCommand"]
    B --> C{"Is .cmd / .bat?"}
    C -- "No" --> D["Direct Execution"]
    C -- "Yes" --> E["resolveWindowsNodeShim"]
    E --> F{"Parse Strategy"}
    F --> G["parseWindowsNodeShim"]
    F --> H["parseWindowsExeShim"]
    F --> I["parseWindowsNestedShim"]
    G --> J["Launch Node with Script Target"]
    H --> K["Launch Native .exe Target"]
    I --> L["Unwrap Nested Wrapper (Max Depth 4)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```

### Key Functions & Resolution Flow
- **`resolveWindowsCommand(command, env)`**: Probes binary names through `PATHEXT` (`.COM;.EXE;.BAT;.CMD`), avoiding POSIX-style extensionless Unix stubs that npm/pnpm place alongside Windows shims [packages/cli/src/portable-command.ts:79-107](), [installer/lib/portable-process.js:11-33]().
- **`parseWindowsNodeShim(source)`**: Inspects npm, pnpm, and yarn command shims to extract the underlying `.js`, `.cjs`, or `.mjs` target file without invoking an injectable shell [packages/cli/src/portable-command.ts:7-27](), [installer/lib/portable-process.js:35-56]().
- **`parseWindowsExeShim(source)`**: Handles shims that forward directly to native executables (such as Claude Code or OpenCode wrappers pointing to `.exe` binaries) [packages/cli/src/portable-command.ts:33-39](), [installer/lib/portable-process.js:58-69]().
- **Fail-Closed Security**: Unrecognized or complex batch scripts fail closed rather than falling back to vulnerable shell-interpreter modes (`cmd.exe /c`) [packages/cli/tests/portable-command.runtime.mjs:128-140]().

Sources: `packages/cli/src/portable-command.ts:1-122`, `installer/lib/portable-process.js:1-133`, `packages/cli/tests/portable-command.runtime.mjs:1-154`

---

## 3. Secure Home ACLs & Directory Ownership
Because `CAVEMAN_HOME` stores authentication credentials and local state (`caveman.db`, `cloud.json`), leaving directory permissions too broad on Windows or POSIX systems poses a security risk. A home folder initialized under a drive root inherits broad permissions (e.g., `Authenticated Users: Modify`), making credentials readable by other local accounts.

The Go backend package `proxy/internal/securehome` implements strict ownership validation and DACL hardening [proxy/internal/securehome/securehome.go:1-69](), [proxy/internal/securehome/securehome_windows_test.go:1-195]().

```mermaid
graph TD
    A["Restrict CAVEMAN_HOME"] --> B["leaveAlone Check"]
    B --> C{"Is volume root / network path / populated / foreign?"}
    C -- "Yes" --> D["Return ErrNotOurs (Skip Rewriting)"]
    C -- "No" --> E["Evaluate Windows Security Descriptors"]
    E --> F{"grantsBroadAccess"}
    F -- "Yes" --> G["Apply Owner-Only DACL"]
    F -- "No" --> H["Keep Existing Secure DACL"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

### Safety Rules (`leaveAlone`)
`leaveAlone` inspects target directories before altering ACLs to prevent locking users out of shared volumes or overwriting multi-purpose folders [proxy/internal/securehome/securehome.go:47-69]():
- Rejects volume roots (`C:\`, `D:\`) [proxy/internal/securehome/securehome.go:49-51]().
- Rejects UNC network paths (`\\server\share`) [proxy/internal/securehome/securehome.go:52-54]().
- Rejects folders containing unmanaged files not recognized in `ownedEntries` or lacking `homeMarkers` (`caveman.db`, `cloud.json`) [proxy/internal/securehome/securehome.go:55-68]().
- Restricts DACLs to the current user token while preserving system access (SYSTEM, Administrators) [proxy/internal/securehome/securehome_windows_test.go:18-53]().

Sources: `proxy/internal/securehome/securehome.go:1-69`, `proxy/internal/securehome/securehome_windows_test.go:1-196`

---

## 4. Wedge Installers & Concurrent File Locking
When building packages in parallel (`pnpm -r`), multiple build scripts attempt to generate and write standalone wedge installer assets (`release.generated.mjs`) simultaneously [packages/cli/scripts/gen-wedge-installer.mjs:21-26](). On Windows, concurrent writes to shared files trigger `EBUSY`, `EPERM`, or `EACCES` file-system locks.

The generator script `packages/cli/scripts/gen-wedge-installer.mjs` implements a robust publishing pattern with atomic renames and transient error retries [packages/cli/scripts/gen-wedge-installer.mjs:27-49]():
- Writes generated payloads to a unique temporary file (`${path}.${process.pid}.tmp`) [packages/cli/scripts/gen-wedge-installer.mjs:29-30]().
- Attempts atomic `renameSync` with exponential backoff for up to 5 retries when encountering `EPERM`, `EBUSY`, or `EACCES` [packages/cli/scripts/gen-wedge-installer.mjs:31-45]().
- Ignores renames if another concurrent process already published identical bytes [packages/cli/scripts/gen-wedge-installer.mjs:28,38]().

Sources: `packages/cli/scripts/gen-wedge-installer.mjs:1-66`, `tests/installer/unit.wedge-locks.test.mjs:1-62`

---

## 5. Platform-Path Tests & Binary Replacement
Windows prevents the deletion or direct overwrite of currently running executable binaries, throwing an `EPERM` error. To facilitate seamless in-place updates, the CLI binary management workflow implements safe binary rotation [packages/cli/tests/windows-platform.runtime.mjs:34-53]():
- When updating `caveman-proxy.exe` or other core binaries, the running target file is renamed aside with an `.old-<timestamp>-<pid>` suffix rather than failing immediately [packages/cli/tests/windows-platform.runtime.mjs:35-50]().
- Subsequent cleanups (`removeAsideBinaries`) safely purge orphaned `.old` files once processes terminate [packages/cli/tests/windows-platform.runtime.mjs:51-53]().
- Path matching helpers (`samePath`) correctly account for Windows case-insensitivity without affecting case-sensitive Linux environments [packages/cli/tests/windows-platform.runtime.mjs:81-85]().

Sources: `packages/cli/tests/windows-platform.runtime.mjs:28-86`

---

# Page: Engine Layer — Structural Compression

# Engine Layer — Structural Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/context-recovery.md](docs/technical/context-recovery.md)
- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/README.md](engine/README.md)
- [engine/ccr/store_repair.go](engine/ccr/store_repair.go)
- [engine/ccr/store_repair_test.go](engine/ccr/store_repair_test.go)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [proxy/cmd/caveman-proxy/recovery_store.go](proxy/cmd/caveman-proxy/recovery_store.go)
- [proxy/cmd/caveman-proxy/recovery_store_test.go](proxy/cmd/caveman-proxy/recovery_store_test.go)

</details>



The **Caveman Engine** is a high-performance Go-based runtime designed to reduce the token footprint of agent context before it reaches LLM providers. While the Skill Layer handles agent output formatting, the Engine Layer executes recoverable structural compression on input payloads such as logs, source code, JSON, test reports, and tool schemas.

### Purpose and Architecture Overview

The engine acts as a local transformation pipeline defined by a stable core API: `Compress`, `Retrieve`, `Detect`, and `Stats` [docs/technical/engine.md:13-21](). Payloads are first unwrapped from agent formatting presentation wrappers like gutters or tags via `unwrapInput` [engine/detect.go:49-51](), routed through content classifiers [engine/detect.go:45-104](), transformed by specialized compressors [docs/technical/engine.md:70-90](), and backed up in a local recovery store when lossy [docs/technical/context-recovery.md:27-38]().

#### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level engine operations to the underlying Go packages and symbols.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Input[""Context Payload (Files/Logs/Test Reports)""]
        NL_Recover[""Exact Recovery Request (ccr_...)""]
        NL_Stats[""Local Savings Metrics""]
    end

    subgraph "CodeEntitySpace (engine/)"
        Detect[""engine.Detect() [engine/detect.go:48]""]
        Pipeline[""engine.Compress() [engine/CLAUDE.md:9]""]
        
        subgraph "Compressors (engine/compressors/)"
            TreeSitter[""codeCompressor (tree-sitter)""]
            TestReport[""testReportCompressor [engine/compressors/testreport.go:18]""]
            Terminal[""terminalCompressor [engine/detect.go:111]""]
            Logs[""logCompressor [engine/detect.go:31]""]
        end
        
        CCRStore[""ccr.Store [docs/technical/context-recovery.md:52]""]
        ContextPacker[""contextwindow.Packer [docs/technical/engine.md:15]""]
        FileWrap[""unwrapInput() [engine/detect.go:51]""]
    end

    NL_Input --> FileWrap
    FileWrap --> Detect
    Detect --> Pipeline
    Pipeline --> TreeSitter
    Pipeline --> TestReport
    Pipeline --> Terminal
    Pipeline --> Logs
    Pipeline --> CCRStore
    CCRStore --> NL_Recover
    Pipeline --> ContextPacker
    ContextPacker --> NL_Stats
```
**Sources:** [engine/detect.go:48-51](), [engine/CLAUDE.md:9-15](), [engine/compressors/testreport.go:18-32](), [docs/technical/context-recovery.md:52-52]()

---

### 5.1 Content Detection & Compressors

The engine relies on `engine.Detect()` to classify input content types deterministically before selecting a compressor [engine/detect.go:45-48](). The built-in registry features 16 compressors covering JSON, structured logs, test reports (JUnit, pytest, Jest), source code (via tree-sitter or standard library parsers), diffs, search results, HTML, tabular data, terminal output, tool schemas, and TOON encodings [docs/technical/engine.md:70-100](). 

For full details on classifier rules, the compressor capability matrix, and safety contracts, see [Content Detection & Compressors](#5.1).

**Sources:** [engine/detect.go:45-104](), [docs/technical/engine.md:70-100]()

---

### 5.2 CCR — Content-Addressed Recovery Store

Because many engine compressors are lossy (Class S4), the exact original bytes must be preserved before emitting compact data [docs/technical/engine.md:102-112](). The **Content-Addressed Recovery (CCR)** subsystem commits original payloads to a local SQLite database (`~/.caveman/ccr.db`) mapped by content-addressed handles (`ccr_`) [docs/technical/context-recovery.md:9-14](). CCR provides robust integrity checking, storage capacity reclaims, and byte-exact recovery handles.

For details on database safety, locks, repairs, and capacity behavior, see [CCR — Content-Addressed Recovery Store](#5.2).

**Sources:** [docs/technical/context-recovery.md:9-58](), [proxy/cmd/caveman-proxy/recovery_store.go:20-86]()

---

### 5.3 Pixel Mode, TOON & Context Packing

For multimodal and dense contexts, the engine provides auxiliary rendering paths. Pixel mode (`engine/pixel`) transforms dense logs or text into grayscale PNG images via glyph atlases for vision models [engine/CLAUDE.md:22](). The TOON re-encoder offers strict structural JSON representations, while `contextwindow.Pack()` handles deterministic token-budget packing [engine/CLAUDE.md:15,24]().

For details on provider transforms, re-encodings, and eval fixtures, see [Pixel Mode, TOON & Context Packing](#5.3).

**Sources:** [engine/CLAUDE.md:15-24](), [docs/technical/engine.md:65-68]()

---

### 5.4 MCP Servers & Recovery Tools

The engine capabilities are exposed to agent toolchains through Model Context Protocol (MCP) servers and translation proxies. The `caveman-mcp` server exposes direct retrieval tools (`caveman_retrieve`, stats), while proxy stdio packages like `caveman-shrink` compress upstream tool declarations.

For deployment patterns, tool contracts, and integration topologies, see [MCP Servers & Recovery Tools](#5.4).

**Sources:** [engine/CLAUDE.md:4-5](), [docs/technical/engine.md:114-115]()

---

### Execution Topology

The sequence below illustrates how an external runner or proxy invokes the engine pipeline during a context transmission cycle.

```mermaid
sequenceDiagram
    participant Caller as "Runtime Caller (Proxy/CLI)"
    participant EngineCore as "engine.Engine"
    participant Classifier as "engine.Detect()"
    participant Store as "ccr.Store"

    Caller->>EngineCore: Compress(InputBytes, Options)
    EngineCore->>Classifier: Detect(InputBytes)
    Classifier-->>EngineCore: ContentType (e.g., TypeJSON, TypeLog)
    EngineCore->>EngineCore: Select Compressor & Transform
    EngineCore->>Store: Put(OriginalBytes)
    Store-->>EngineCore: Recovery Handle (ccr_...)
    EngineCore-->>Caller: Compact Output + Recovery Handle
```
**Sources:** [docs/technical/engine.md:13-43](), [docs/technical/context-recovery.md:9-38]()

---

# Page: Content Detection & Compressors

# Content Detection & Compressors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/compressors/breadth_test.go](engine/compressors/breadth_test.go)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/code_cgo.go](engine/compressors/code_cgo.go)
- [engine/compressors/code_cpp_realworld_test.go](engine/compressors/code_cpp_realworld_test.go)
- [engine/compressors/code_gdscript.go](engine/compressors/code_gdscript.go)
- [engine/compressors/code_gdscript_test.go](engine/compressors/code_gdscript_test.go)
- [engine/compressors/code_langs_test.go](engine/compressors/code_langs_test.go)
- [engine/compressors/code_listing.go](engine/compressors/code_listing.go)
- [engine/compressors/code_nocgo.go](engine/compressors/code_nocgo.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/config.go](engine/compressors/config.go)
- [engine/compressors/diff.go](engine/compressors/diff.go)
- [engine/compressors/invariants.go](engine/compressors/invariants.go)
- [engine/compressors/invariants_test.go](engine/compressors/invariants_test.go)
- [engine/compressors/json.go](engine/compressors/json.go)
- [engine/compressors/json_test.go](engine/compressors/json_test.go)
- [engine/compressors/lineends.go](engine/compressors/lineends.go)
- [engine/compressors/lineends_test.go](engine/compressors/lineends_test.go)
- [engine/compressors/log.go](engine/compressors/log.go)
- [engine/compressors/log_test.go](engine/compressors/log_test.go)
- [engine/compressors/searchresult.go](engine/compressors/searchresult.go)
- [engine/compressors/tabular.go](engine/compressors/tabular.go)
- [engine/compressors/tabular_test.go](engine/compressors/tabular_test.go)
- [engine/compressors/terminal.go](engine/compressors/terminal.go)
- [engine/compressors/terminal_test.go](engine/compressors/terminal_test.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/compressors/text.go](engine/compressors/text.go)
- [engine/compressors/toolschema.go](engine/compressors/toolschema.go)
- [engine/compressors/toolschema_test.go](engine/compressors/toolschema_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [engine/detect_test.go](engine/detect_test.go)
- [engine/listing_test.go](engine/listing_test.go)
- [engine/pixel/transform_anthropic.go](engine/pixel/transform_anthropic.go)
- [engine/pixel/transform_numbers_test.go](engine/pixel/transform_numbers_test.go)
- [engine/pixel/transform_openai.go](engine/pixel/transform_openai.go)
- [engine/retrieve_query.go](engine/retrieve_query.go)
- [engine/retrieve_query_test.go](engine/retrieve_query_test.go)
- [engine/terminal_test.go](engine/terminal_test.go)
- [engine/toolschema_input_test.go](engine/toolschema_input_test.go)

</details>



## Purpose and Scope
This page details the implementation of the Caveman Engine classification router (`engine/detect.go`) and the compressor family located in `engine/compressors/`. It covers deterministic content type detection, structured compression strategies for JSON, tabular data, logs, diffs, terminal output, test reports, and source code (via tree-sitter cgo/nocgo integrations), along with class-invariant elision summaries and capability contracts.

---

## 1. Deterministic Content Detection (`engine/detect.go`)

The engine classifies raw byte payloads into strict content type registries using a deterministic, fail-open sequence [engine/detect.go:45-48](). If a payload cannot be matched with high confidence, it falls back to `TypeText`, which triggers a conservative text compressor [engine/detect.go:48]().

Prior to classification, presentation wrappers (such as agent file tags and line-number gutters) are unwrapped via `unwrapInput` so that classification targets content layout rather than presentation formatting [engine/detect.go:49-51]().

### Classification Router Data Flow

```mermaid
graph TD
    Input["Raw Input Bytes"] --> Unwrap["unwrapInput()"]
    Unwrap --> Trim["bytes.TrimSpace()"]
    Trim --> CheckJSON{"JSON Valid & Starts { or ["}
    
    CheckJSON -- Yes --> TestJSONReport{"Test Report Payload?"}
    TestJSONReport -- Yes --> TypeTR["TypeTestReport"]
    TestJSONReport -- No --> TypeJSON["TypeJSON"]
    
    CheckJSON -- No --> CheckANSI{"ANSI Escape Sequence / Bare CRs"}
    CheckANSI -- Yes --> TypeTerm["TypeTerminal"]
    CheckANSI -- No --> CheckDiff{"Diff Markers (@@, diff --git)"}
    
    CheckDiff -- Yes --> TypeDiff["TypeDiff"]
    CheckDiff -- No --> CheckTab{"Tabular Structure"}
    
    CheckTab -- Yes --> TypeTab["TypeTabular"]
    CheckTab -- No --> CheckCode{"Code Keywords & Structure"}
    
    CheckCode -- Yes --> TypeCode["TypeCode"]
    CheckCode -- No --> Fallback["TypeText / Fallback Registry"]
```
**Sources:** [engine/detect.go:48-104]()

### Detection Registry Keys & Match Rules
The detection router recognizes specific patterns across 13 primary types [engine/detect.go:13-27]():
*   **JSON & Test Reports**: Validated using `json.Valid()` on trimmed brackets, with secondary checks for JUnit XML [engine/detect.go:56-68]().
*   **Terminal Output**: Conclusively identified via raw ANSI/CSI escape matches (`ansiEscRe`) or dense runs of bare carriage returns (`bareCR >= 3`) [engine/detect.go:39-40](), [engine/detect.go:111-120]().
*   **Diffs**: Requires literal bytes like `\n@@ `, `diff --git `, or `\n--- ` combined with `diffLineRe` matches [engine/detect.go:32](), [engine/detect.go:122-132]().
*   **Source Code**: Evaluated via keyword frequency (`codeKeywordRe`) and structural tokens (`codeSymbolRe`), while explicitly filtering out log-dominant streams [engine/detect.go:34-36](), [engine/detect.go:134-156]().

**Natural Language Space to Code Entity Space: Content Classification**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1[""Raw Terminal Stream with ANSI Colors""]
        NL2[""Structured JSON Tool Payload""]
        NL3[""Source Code Module Content""]
    end

    subgraph "Code Entity Space"
        CE1[""engine.detect.go: looksLikeTerminal()""]
        CE2[""engine.detect.go: Detect()""]
        CE3[""engine.detect.go: looksLikeCode()""]
        
        NL1 --- CE1
        NL2 --- CE2
        NL3 --- CE3
    end
```
**Sources:** [engine/detect.go:39-43](), [engine/detect.go:45-61](), [engine/detect.go:134-156]()

---

## 2. The Compressor Family & Registry (`engine/compressors/`)

The engine initializes 16 specialized compressors [docs/technical/engine.md:72-90]() adhering to the `Compressor` interface [engine/CLAUDE.md:16](). Every compressor belongs to safety class **S4** (lossy transformations requiring CCR persistence) [docs/technical/engine.md:103-105]().

Compressors are pure byte transforms: they never count tokens, touch CCR directly, or execute network calls [engine/CLAUDE.md:29](). If a transformation fails to reduce token volume or encounters a parsing error, it fails closed and returns the original bytes unmodified [engine/CLAUDE.md:39-40]().

**Sources:** [engine/CLAUDE.md:16](), [docs/technical/engine.md:72-105]()

---

## 3. Structural & Semantic Compressors

### JSON Compressor (`engine/compressors/json.go`)
The `jsonCompressor` collapses repetitive arrays inside tool outputs while preserving object keys, overall structure, and error/message subtrees [engine/compressors/json.go:42-50]().
*   **Elision Markers**: Dropped array runs are replaced by `__caveman_elided__` (`ElidedKey`) markers containing the elided count [engine/compressors/json.go:18]().
*   **Invariants**: Computed facts regarding the elided elements are stored under `__caveman_invariants__` (`ElidedInvariantsKey`) [engine/compressors/invariants.go:16-39]().
*   **Error Retention**: Object keys matching `errorKeyRe` or values matching `errorValueRe` bypass elision entirely to ensure failure states are never lost [engine/compressors/json.go:34-40]().

### Tabular Compressor (`engine/compressors/tabular.go`)
Handles CSV, TSV, and Markdown tables [engine/compressors/tabular.go:65](). 
*   Preserves header rows, numeric extrema, and rows containing error/security tokens (`tabularImportantRe`) [engine/compressors/tabular.go:103-122]().
*   Collapses middle rows using `tabularMarker`, embedding a column-value summary of dropped elements [engine/compressors/tabular.go:20-28]().

### Terminal Compressor (`engine/compressors/terminal.go`)
Shrinks raw command-line and terminal output [engine/compressors/terminal.go:38-46]().
*   Strips ANSI control sequences via `ansiRe` [engine/compressors/terminal.go:23]().
*   Collapses intra-line carriage-return (`\r`) progress redraws down to their final visible state using `collapseCarriageReturns` [engine/compressors/terminal.go:76](), [engine/compressors/terminal.go:123-146]().
*   Keeps head, tail, and signal-bearing lines (errors, panics, stack traces matching `termImportantRe`) while eliding the boring middle [engine/compressors/terminal.go:30](), [engine/compressors/terminal.go:85-87]().

**Sources:** [engine/compressors/json.go:18-50](), [engine/compressors/tabular.go:20-28](), [engine/compressors/terminal.go:23-46]()

---

## 4. Class-Invariants & Summaries (`engine/compressors/invariants.go`)

To prevent agents from losing trust in compressed ledgers (which can cause redundant recovery calls), elision markers carry computed class invariants [engine/compressors/invariants.go:16-24]().

### Invariant Extraction Rules
*   **Constant Fields**: Fields whose values are byte-identical across every elided unit are stated as `name=value` [engine/compressors/invariants.go:29-30]().
*   **Enumerated States**: Fields varying across a small set of short values are enumerated with exact counts (`status: fulfilled×15 shipped×3`) [engine/compressors/invariants.go:31-34]().
*   **Numeric Ranges**: Numeric fields are stated as `name=min..max` using original extreme value strings without reformatting [engine/compressors/invariants.go:35-38]().
*   **Coverage Entries**: Sparse identifiers use coverage bounds (`order_id: 25 distinct, ord-1000..ord-1024`) to answer set-membership questions without pretending contiguity [engine/compressors/invariants.go:61-69]().

**Natural Language Space to Code Entity Space: Invariant Generation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1[""Elided Rows Ledger Summary""]
        NL2[""Constant Field Extraction""]
        NL3[""Numeric Range Bounding""]
    end

    subgraph "Code Entity Space"
        CE1[""compressors.summarizeElided()""]
        CE2[""compressors.field struct""]
        CE3[""compressors/invariants.go""]
        
        NL1 --- CE1
        NL2 --- CE2
        NL3 --- CE3
    end
```
**Sources:** [engine/compressors/invariants.go:16-70](), [engine/compressors/invariants.go:88-89]()

---

## 5. Source Code & Tree-Sitter Compressors (Cgo vs Nocgo)

The code compressor retains structural anchors (imports, function/class signatures, and type declarations) while eliding implementation bodies [docs/technical/engine.md:91-92]().

### Build-Time Parser Selection
*   **Cgo Build**: Links against Tree-Sitter grammars to parse Go, Python, TypeScript, JavaScript, Rust, Java, C, and C++ with full syntax awareness [docs/technical/engine.md:92-95]().
*   **Pure-Go Build (`CGO_ENABLED=0`)**: Falls back to the Go standard library parser for Go files, while indentation-scoped languages like GDScript rely on dedicated line scanners [docs/technical/engine.md:97-100]().
*   **Release Configuration**: Release binaries (`caveman-proxy` and `caveman-engine`) are built with Cgo enabled across target platforms via pinned Zig toolchains (`scripts/build-release-binaries.mjs`) [docs/technical/engine.md:93-96]().

**Sources:** [docs/technical/engine.md:91-100]()

---

# Page: CCR — Content-Addressed Recovery Store

# CCR — Content-Addressed Recovery Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/context-recovery.md](docs/technical/context-recovery.md)
- [engine/README.md](engine/README.md)
- [engine/ccr/sqlite_file_identity_posix.go](engine/ccr/sqlite_file_identity_posix.go)
- [engine/ccr/sqlite_file_identity_windows.go](engine/ccr/sqlite_file_identity_windows.go)
- [engine/ccr/sqlite_file_security_linux.go](engine/ccr/sqlite_file_security_linux.go)
- [engine/ccr/sqlite_file_security_unix.go](engine/ccr/sqlite_file_security_unix.go)
- [engine/ccr/sqlite_parent_security_posix.go](engine/ccr/sqlite_parent_security_posix.go)
- [engine/ccr/sqlite_parent_security_posix_test.go](engine/ccr/sqlite_parent_security_posix_test.go)
- [engine/ccr/sqlite_parent_security_windows.go](engine/ccr/sqlite_parent_security_windows.go)
- [engine/ccr/store.go](engine/ccr/store.go)
- [engine/ccr/store_consolidation_blocks_test.go](engine/ccr/store_consolidation_blocks_test.go)
- [engine/ccr/store_corrupt_test.go](engine/ccr/store_corrupt_test.go)
- [engine/ccr/store_full_test.go](engine/ccr/store_full_test.go)
- [engine/ccr/store_generation.go](engine/ccr/store_generation.go)
- [engine/ccr/store_generation_test.go](engine/ccr/store_generation_test.go)
- [engine/ccr/store_integrity.go](engine/ccr/store_integrity.go)
- [engine/ccr/store_integrity_test.go](engine/ccr/store_integrity_test.go)
- [engine/ccr/store_locking_procfs_linux_test.go](engine/ccr/store_locking_procfs_linux_test.go)
- [engine/ccr/store_locking_test.go](engine/ccr/store_locking_test.go)
- [engine/ccr/store_permissions_test.go](engine/ccr/store_permissions_test.go)
- [engine/ccr/store_reclaim.go](engine/ccr/store_reclaim.go)
- [engine/ccr/store_reclaim_test.go](engine/ccr/store_reclaim_test.go)
- [engine/ccr/store_reopen_race_test.go](engine/ccr/store_reopen_race_test.go)
- [engine/ccr/store_repair.go](engine/ccr/store_repair.go)
- [engine/ccr/store_repair_test.go](engine/ccr/store_repair_test.go)
- [engine/ccr/store_repositorymap_dedup_test.go](engine/ccr/store_repositorymap_dedup_test.go)
- [engine/ccr/store_sqlite.go](engine/ccr/store_sqlite.go)
- [engine/ccr/store_test.go](engine/ccr/store_test.go)
- [engine/engine_sqlite_test.go](engine/engine_sqlite_test.go)
- [mcp/engine_tools.go](mcp/engine_tools.go)
- [mcp/engine_tools_retrieve_test.go](mcp/engine_tools_retrieve_test.go)
- [mem/page_cap_test.go](mem/page_cap_test.go)
- [proxy/cmd/caveman-proxy/recovery_store.go](proxy/cmd/caveman-proxy/recovery_store.go)
- [proxy/cmd/caveman-proxy/recovery_store_test.go](proxy/cmd/caveman-proxy/recovery_store_test.go)

</details>



The **Content-Addressed Recovery Store (CCR)** is the stateful persistence layer of the Caveman Engine (`engine/ccr`) [engine/ccr/store.go:1-14](). While the engine performs lossy, structural compression to reduce token counts for LLM providers, the CCR ensures that original, bit-perfect data remains accessible via byte-exact recovery handles [engine/ccr/store.go:1-4](). It operates as a local SQLite database (on host runtimes) or an in-memory map (on WASM builds) residing under `~/.caveman/` [engine/ccr/store_sqlite.go:3-5]().

## Purpose and Scope

The CCR resolves the lossy compression problem by providing a mechanism for agents to retrieve original content [engine/ccr/store.go:1-4](). When the engine shrinks logs, code files, or tool outputs, it commits the original bytes to the CCR and injects a short recovery handle (`ccr_...`) into the compressed output [engine/ccr/store_sqlite.go:133-142](). If an agent requires the uncompressed bytes, it invokes the `caveman_retrieve` tool, which queries the store [mcp/engine_tools.go:30-68]().

### Key Capabilities
*   **Byte-Exact Recovery**: Guarantees original bytes are preserved and retrievable via SHA-256 content hashes [engine/ccr/store.go:6-8]().
*   **Typed Working Memory**: Manages structured typed objects (`typed_objects` table) including file observations, search results, command results, and repository maps [engine/ccr/store.go:59-75, 133-158]().
*   **Storage Budget & Refusal**: Enforces a configurable storage budget (default `512 MiB`) with fail-closed refusal handling (`ErrBudgetExceeded`) [engine/ccr/store_sqlite.go:122]().
*   **Process-Safe Generation & Quarantine**: Tracks file descriptor identities across processes to detect database replacement or truncation (`ErrStorageChanged`) [engine/ccr/store_generation.go:18-19, 146-164]().
*   **OS-Level File Security**: Tightens permissions (`0600`) and validates parent directory security across POSIX and Windows platforms [engine/ccr/sqlite_file_security_linux.go:43-70]().

Sources: [engine/ccr/store.go:1-14](), [engine/ccr/store_sqlite.go:3-5, 122-168]()

---

## Architecture & Data Flow

The CCR implementation is platform-split via build tags: a local SQLite database (`store_sqlite.go`) for host environments and an in-memory store (`store_wasm.go`) for `js/wasm` targets, exposing identical Go interfaces [engine/ccr/store.go:10-14]().

### Data Flow Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawInput["Raw Payload / Large File"]
        CompressedOutput["Compressed Text + Recovery Handle"]
        RestoredBytes["Byte-Exact Original Content"]
    end

    subgraph "Code Entity Space"
        StoreOpen["ccr.Open(path)"]
        EngineNew["engine.New(store, logger)"]
        StorePut["store.Put(Recovery) / store.PutObject(Object)"]
        StoreGet["store.Get(handle) / store.GetObject(id)"]
    end

    RawInput --> EngineNew
    EngineNew -- "Commit original bytes" --> StorePut
    StorePut -- "Returns handle (sha256)" --> CompressedOutput
    CompressedOutput -- "Agent invokes tool" --> StoreGet
    StoreGet -- "Queries SQLite db / tables" --> StoreOpen
    StoreOpen -- "Returns original BLOB" --> RestoredBytes
```
*Sources: [engine/ccr/store.go:1-14](), [engine/ccr/store_sqlite.go:133-168](), [mcp/engine_tools.go:55-68]()*

### SQLite Schema and Tables

The SQLite store initializes four primary tables upon opening [engine/ccr/store_sqlite.go:132-168]():
1.  `recoveries`: Stores lossy compression recovery payloads keyed by a SHA-256 hash (`handle TEXT PRIMARY KEY`), along with timestamps, content types, compressor metadata, and `original` blobs [engine/ccr/store_sqlite.go:133-142]().
2.  `typed_objects`: Stores typed working memory records (e.g., `ObjectFileObservation`, `ObjectRepositoryMap`) with support for deduplication and dependency tracking [engine/ccr/store.go:61-111](), [engine/ccr/store_sqlite.go:143-158]().
3.  `ccr_meta`: Key-value metadata storage for store configurations and migration states [engine/ccr/store_sqlite.go:161-164]().
4.  `expired_objects`: Tracks items pruned under retention policies [engine/ccr/store_sqlite.go:165-168]().

Sources: [engine/ccr/store.go:59-111](), [engine/ccr/store_sqlite.go:132-168]()

---

## Storage Management & Refusal Handling

The store manages disk utilization via a page cap and payload budget [engine/ccr/store_sqlite.go:31-84, 122]().

### Configuration & Refusal States

By default, `DefaultMaxStorageBytes` is set to `512 MiB` (`512 << 20`) [engine/ccr/store_sqlite.go:122](). When writes approach limits, `recordRefusal` evaluates SQLite PRAGMAs (`max_page_count`, `page_count`, `freelist_count`, `page_size`) to determine if the failure stems from a configured page cap (`refusalPageCap`) or actual disk exhaustion (`refusalDiskFull`) [engine/ccr/store_sqlite.go:39-84]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        WriteAttempt["Write Recovery / Typed Object"]
        FullError["Storage Budget Exceeded / Pass-Through"]
    end

    subgraph "Code Entity Space"
        StorePut["Store.Put() / Store.PutObject()"]
        CheckRefusal["Store.recordRefusal(needed)"]
        PragmaInspect["PRAGMA max_page_count / page_count"]
        ErrBudget["ErrBudgetExceeded"]
    end

    WriteAttempt --> StorePut
    StorePut -- "SQLITE_FULL error" --> CheckRefusal
    CheckRefusal --> PragmaInspect
    PragmaInspect -- "Exceeds limits" --> ErrBudget
    ErrBudget --> FullError
```
*Sources: [engine/ccr/store_sqlite.go:39-84](), [engine/ccr/store.go:35-38]*

Sources: [engine/ccr/store_sqlite.go:31-84, 122](), [engine/ccr/store.go:35-38]()

---

## File Security, Locking & POSIX/Windows Constraints

To prevent unauthorized access to prompts, source code, and credentials stored in the SQLite database, the CCR enforces strict file permissions (`0600`) and symlink protections [engine/ccr/sqlite_file_security_linux.go:43-70](), [engine/ccr/store_permissions_test.go:12-40]().

### POSIX File Security and Procfs Fallback

On Linux systems, `chmodSQLiteFile` opens the database file using `O_PATH` (pinning the inode without opening it for I/O, preserving active SQLite POSIX locks) and tightens permissions [engine/ccr/sqlite_file_security_linux.go:46-52](). For kernels prior to Linux 6.6 lacking `fchmodat2` (`AT_EMPTY_PATH`), it falls back to modifying permissions via `/proc/self/fd/` without closing the file descriptor or releasing locks [engine/ccr/sqlite_file_security_linux.go:21-70]().

Sources: [engine/ccr/sqlite_file_security_linux.go:1-70](), [engine/ccr/store_permissions_test.go:1-113]()

---

## Generation Tracking & Quarantine

SQLite maintains journaling files (`-wal`, `-shm`) [engine/ccr/store_generation.go:21]() that can be replaced or unlinked by external processes. 

### Generation Inspection

`inspectSQLiteGeneration` checks parent directory security, resolves symlinks, and validates the `os.FileInfo` generation of the database file and its sidecars [engine/ccr/store_generation.go:35-75](). If a generation change or replacement is detected during operations, `Store.checkGeneration()` quarantines the connection and returns `ErrStorageChanged`, refusing further writes to prevent obsolete journal replays [engine/ccr/store_generation.go:136-164]() [engine/ccr/store.go:40-43]().

Sources: [engine/ccr/store_generation.go:18-164](), [engine/ccr/store.go:40-43]()

---

## Integrity Checks & Repair

The CCR provides built-in integrity checking to protect against b-tree corruption [engine/ccr/store_integrity_test.go:16-120]().

### Integrity States

*   `CheckIntegrity()` runs SQLite validation checks. If damage is detected (`IntegrityDamaged`), the store sets its internal integrity flag, logs findings, and returns `ErrStoreDamaged` on all subsequent write attempts while permitting hash-checked reads [engine/ccr/store_integrity_test.go:93-120]().
*   `ErrStoreDamaged` ensures that new writes are refused into damaged b-trees, preventing corruption propagation [engine/ccr/store.go:44-48]().

Sources: [engine/ccr/store.go:44-48](), [engine/ccr/store_integrity_test.go:16-120]()

---

## Recovery Interface & MCP Integration

Agents interact with the CCR primarily through the `caveman_retrieve` MCP tool [mcp/engine_tools.go:30-68]().

### Tool Implementation

The `caveman_retrieve` tool accepts a `recovery_handle` (beginning with `ccr_`) and an optional `query` [mcp/engine_tools.go:55-62](). It has `ExemptResultCap: true` to ensure that full-size original recoveries are never truncated by standard tool result limits [mcp/engine_tools.go:66-68]().

Sources: [mcp/engine_tools.go:30-68]()

---

# Page: Pixel Mode, TOON & Context Packing

# Pixel Mode, TOON & Context Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/codexexec.go](engine/codexexec.go)
- [engine/codexexec_test.go](engine/codexexec_test.go)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/invariants.go](engine/compressors/invariants.go)
- [engine/compressors/invariants_test.go](engine/compressors/invariants_test.go)
- [engine/compressors/json.go](engine/compressors/json.go)
- [engine/compressors/json_test.go](engine/compressors/json_test.go)
- [engine/compressors/tabular.go](engine/compressors/tabular.go)
- [engine/compressors/tabular_test.go](engine/compressors/tabular_test.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/compressors/toolschema.go](engine/compressors/toolschema.go)
- [engine/compressors/toolschema_test.go](engine/compressors/toolschema_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [engine/engine.go](engine/engine.go)
- [engine/filewrap.go](engine/filewrap.go)
- [engine/filewrap_test.go](engine/filewrap_test.go)
- [engine/pixel/transform_anthropic.go](engine/pixel/transform_anthropic.go)
- [engine/pixel/transform_numbers_test.go](engine/pixel/transform_numbers_test.go)
- [engine/pixel/transform_openai.go](engine/pixel/transform_openai.go)
- [engine/retrieve_query.go](engine/retrieve_query.go)
- [engine/retrieve_query_test.go](engine/retrieve_query_test.go)
- [engine/testdata/codex_exec_code_mode.txt](engine/testdata/codex_exec_code_mode.txt)
- [engine/toolschema_input_test.go](engine/toolschema_input_test.go)

</details>



This page details specialized structural compression, visualization, context packing, and presentation-stripping mechanisms within the Caveman Engine (`engine/`). It covers **Pixel Mode** (`engine/pixel/`), the **TOON Re-encoder** (`engine/compressors/`), deterministic **Context Packing** (`engine/contextwindow/`), presentation wrapper stripping (`engine/filewrap.go`, `engine/codexexec.go`), and engine evaluation fixtures.

---

## Pixel Mode & Provider Transforms

Pixel Mode is a visualization-based compression technique implemented in `engine/pixel/` that renders dense, repetitive, or structurally complex text (such as terminal logs, long stack traces, or massive data dumps) into grayscale PNG images. This leverages the vision capabilities of multimodal models (e.g., Claude and GPT series) which can process visual blocks of logs for a fraction of the token cost required to process raw text strings [engine/CLAUDE.md:22]().

The engine ports `pxpipe` logic to transform text buffers into image data. Because this transform is S4-lossy, exact text retrieval relies on committing the original text to the **CCR (Content-Addressed Recovery Store)** [engine/CLAUDE.md:22](). Pixel mode is allowlist-gated via configuration (such as `CAVE_PIXEL_MODELS`) and is never wired into general automatic detection (`Detect`) or the WASM build due to asset overhead [engine/CLAUDE.md:22]().

```mermaid
graph TD
    "Input"["Engine.Compress()"] --> "Detect"["Detect Content-Type"]
    "Detect" --> "PixelCheck"{"Pixel Mode Enabled?"}
    "PixelCheck" -- "Yes" --> "Render"["pixel.Render(input)"]
    "Render" --> "Transform"["pixel.TransformAnthropic/OpenAI()"]
    "Transform" --> "CCR"["ccr.Store(originalBytes)"]
    "CCR" --> "Emit"["Emit Base64 Image Payload"]
    "PixelCheck" -- "No" --> "Standard"["Route to Compressor Registry"]
```

**Sources:** [engine/CLAUDE.md:22](), [engine/detect.go:45-104]()

---

## TOON Re-encoder & Structural Invariants

The **TOON (Typed Object Optimized Notation)** Re-encoder is a specialized structural JSON compressor exposed via the engine binary CLI (`caveman-engine toon`) [engine/CLAUDE.md:24](). TOON is opportunistic: it evaluates whether the re-encoded string is strictly smaller than the original input, falling back to original JSON otherwise [docs/technical/engine.md:65-68]().

When eliding repetitive arrays, the engine uses **class-invariant elision summaries** (`engine/compressors/invariants.go`) to preserve crucial facts from dropped items without retaining all raw tokens [engine/compressors/invariants.go:16-86]():
- Constant fields across every unit are stated as `name=value` [engine/compressors/invariants.go:28-30]().
- Varying fields with small value sets are fully enumerated with counts (`status: fulfilled×15 shipped×3`) [engine/compressors/invariants.go:31-34]().
- Numeric ranges are captured using original extreme values (`name=min..max`) [engine/compressors/invariants.go:35-38]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "RawJSON"["Raw JSON Payload"]
    end
    subgraph "CodeEntitySpace"
        "Engine"["Engine.Detect()"] --> "JSONComp"["compressors.NewJSON()"]
        "JSONComp" --> "Transform"["jsonCompressor.transform()"]
        "Transform" --> "Invariants"["compressors.summarizeElided()"]
        "Invariants" --> "CCR"["ccr.Store()"]
    end
    "RawJSON" --> "Engine"
```

**Sources:** [engine/CLAUDE.md:24](), [engine/compressors/invariants.go:16-86](), [engine/compressors/json.go:51-63]()

---

## Context Window Packing & Deterministic BM25

Context window management is handled by `engine/contextwindow/`, which applies deterministic BM25 scoring alongside recency, error state, and structural priority signals to rank and pack items within a strict token budget [engine/CLAUDE.md:15](). 

Rather than relying on non-deterministic embeddings, the engine uses lexical scoring combined with robust median/MAD anomaly detection and CUSUM change-point algorithms [engine/compressors/json.go:42-58]() to select elements that carry critical diagnostic signal (such as errors, panics, timeouts, or query-relevant entries).

```mermaid
graph TD
    "InputRows"["Array of Structured Items"] --> "BM25"["contextwindow.ScoreQuery()"]
    "BM25" --> "Anomaly"["Calculate MAD / Z-Score"]
    "Anomaly" --> "Rank"["Sort by Relevance & Error State"]
    "Rank" --> "Budget"["Fit within Token Budget Counter"]
    "Budget" --> "Pack"["Emit Compact Surviving Set"]
```

**Sources:** [engine/CLAUDE.md:15](), [engine/compressors/json.go:42-58]()

---

## Presentation Wrappers: Filewrap & Codexexec

Coding agents frequently wrap file references and tool outputs in presentation markup (such as `<file name="...">...</file>` or JSON execution output blocks). If left in place, these wrappers obscure the raw content, causing content detectors to misclassify payloads as generic `text` and preventing compression [engine/filewrap.go:8-14](), [engine/codexexec.go:8-19]().

The engine strips these presentation wrappers before detection and re-wraps the compressed output afterward via `engine/filewrap.go` and `engine/codexexec.go`:

```mermaid
graph TD
    "RawInput"["Agent Payload with Wrappers"] --> "UnwrapExec"["engine.unwrapCodexExec()"]
    "UnwrapExec" --> "UnwrapListing"["engine.unwrapListing()"]
    "UnwrapListing" --> "UnwrapFile"["engine.unwrapFileWrapper()"]
    "UnwrapFile" --> "CleanBody"["Normalized Core Content"]
    "CleanBody" --> "Detect"["Engine.Detect(input)"]
    "Detect" --> "Compress"["Route to Compressor"]
    "Compress" --> "Rewrap"["inputWrappers.rewrap()"]
```

- `unwrapFileWrapper`: Strips outermost `<file>` tags while validating attribute safety and structural pairing [engine/filewrap.go:31-72]().
- `unwrapCodexExec`: Extracts the largest `output` string from Codex execution result objects while maintaining JSON integrity [engine/codexexec.go:36-68]().
- `unwrapInput`: Composes multiple wrapper layers in outer-to-inner order (up to 4 iterations) [engine/filewrap.go:119-141]().

**Sources:** [engine/filewrap.go:8-141](), [engine/codexexec.go:8-68]()

---

## Engine Evals & Fixtures

The engine validation infrastructure (`engine/evals/`) tests compression fidelity, token reduction ratios, and parser correctness against embedded fixtures [engine/CLAUDE.md:23](). 

The test suite exercises all 16 registered compressors in `engine/compressors/`, verifying that structural compressors (JSON, tabular, diff, log, test-report) never corrupt output schemas or violate safety classes [engine/CLAUDE.md:16](). Any parse failure, larger token count, or recovery store failure automatically triggers fail-open behavior, returning original bytes unchanged [docs/technical/engine.md:45-47]().

**Sources:** [engine/CLAUDE.md:16,23](), [docs/technical/engine.md:45-47]()

---

# Page: MCP Servers & Recovery Tools

# MCP Servers & Recovery Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/ccr/store.go](engine/ccr/store.go)
- [engine/ccr/store_consolidation_blocks_test.go](engine/ccr/store_consolidation_blocks_test.go)
- [engine/ccr/store_corrupt_test.go](engine/ccr/store_corrupt_test.go)
- [engine/ccr/store_full_test.go](engine/ccr/store_full_test.go)
- [engine/ccr/store_integrity_test.go](engine/ccr/store_integrity_test.go)
- [engine/ccr/store_reclaim.go](engine/ccr/store_reclaim.go)
- [engine/ccr/store_reclaim_test.go](engine/ccr/store_reclaim_test.go)
- [engine/ccr/store_repositorymap_dedup_test.go](engine/ccr/store_repositorymap_dedup_test.go)
- [engine/ccr/store_sqlite.go](engine/ccr/store_sqlite.go)
- [engine/engine_sqlite_test.go](engine/engine_sqlite_test.go)
- [mcp/CLAUDE.md](mcp/CLAUDE.md)
- [mcp/README.md](mcp/README.md)
- [mcp/cmd/caveman-mcp/main.go](mcp/cmd/caveman-mcp/main.go)
- [mcp/cmd/caveman-mcp/main_test.go](mcp/cmd/caveman-mcp/main_test.go)
- [mcp/cmd/caveman-mcp/recovery_process_test.go](mcp/cmd/caveman-mcp/recovery_process_test.go)
- [mcp/engine_tools.go](mcp/engine_tools.go)
- [mcp/engine_tools_retrieve_test.go](mcp/engine_tools_retrieve_test.go)
- [mcp/engine_tools_stats_test.go](mcp/engine_tools_stats_test.go)
- [mcp/retrieve_integration_test.go](mcp/retrieve_integration_test.go)
- [mcp/retrieve_verification_test.go](mcp/retrieve_verification_test.go)
- [src/mcp-servers/caveman-shrink/compress.js](src/mcp-servers/caveman-shrink/compress.js)
- [src/mcp-servers/caveman-shrink/index.js](src/mcp-servers/caveman-shrink/index.js)
- [src/mcp-servers/caveman-shrink/package.json](src/mcp-servers/caveman-shrink/package.json)
- [src/mcp-servers/caveman-shrink/shutdown.js](src/mcp-servers/caveman-shrink/shutdown.js)
- [tests/installer/mcp-shrink.runtime.test.mjs](tests/installer/mcp-shrink.runtime.test.mjs)
- [tests/test_mcp_shrink.js](tests/test_mcp_shrink.js)

</details>



This page details the implementation of Caveman's Model Context Protocol (MCP) servers and recovery tools. It covers two primary components: the Go-based `caveman-mcp` server (`mcp/`) that exposes core engine capabilities (`caveman_compress`, `caveman_retrieve`, `caveman_stats`, `caveman_toon_encode`, `caveman_toon_decode`), and the Node-based `caveman-shrink` stdio proxy (`src/mcp-servers/caveman-shrink/`) that transparently compresses prose fields in upstream tool catalogs [mcp/engine_tools.go:29-35](), [src/mcp-servers/caveman-shrink/index.js:2-4]().

---

## 1. Caveman MCP Server (`caveman-mcp`)

The Go `caveman-mcp` server exposes engine tools via the Model Context Protocol, enabling AI coding agents to interactively compress payloads, retrieve exact byte originals from the Caveman Context Recovery (CCR) store, and manipulate TOON-encoded tabular data [mcp/engine_tools.go:37-93]().

### Tool Specifications & Engine Binding

The server defines five core tools bound to an underlying `Engine` interface [mcp/engine_tools.go:19-25](), [mcp/engine_tools.go:39-93]():

| Tool Name | Constant | Role & Description |
| :--- | :--- | :--- |
| `caveman_compress` | `ToolCompress` | Lossy (S4) text/tool-output compression returning a `recovery_handle` [mcp/engine_tools.go:30](), [mcp/engine_tools.go:46-54]() |
| `caveman_retrieve` | `ToolRetrieve` | Byte-exact recovery or query-narrowed search from the CCR store [mcp/engine_tools.go:31](), [mcp/engine_tools.go:56-68]() |
| `caveman_stats` | `ToolStats` | Local accounting of tokens before/after and request counts [mcp/engine_tools.go:32](), [mcp/engine_tools.go:70-75]() |
| `caveman_toon_encode` | `ToolToonEncode` | Re-encodes uniform JSON arrays as TOON format [mcp/engine_tools.go:33](), [mcp/engine_tools.go:77-83]() |
| `caveman_toon_decode` | `ToolToonDecode` | Decodes TOON payloads back into valid JSON [mcp/engine_tools.go:34](), [mcp/engine_tools.go:85-91]() |

**MCP Engine Tools Architecture**
```mermaid
graph TD
    subgraph "Agent_Space"
        AGENT["AI Coding Agent"]
    end

    subgraph "Go_MCP_Server_mcp/"
        TOOLS["EngineTools(eng Engine, log *slog.Logger)"]
        COMP["compressTool()"]
        RET["retrieveTool()"]
        STATS["statsTool()"]
        TOON["toonEncodeTool() / toonDecodeTool()"]
    end

    subgraph "Engine_and_CCR_Store"
        ENGINE_IMPL["engine.Engine"]
        CCR_STORE["ccr.Store (SQLite)"]
    end

    AGENT -- "JSON-RPC Tool Call" --> TOOLS
    TOOLS --> COMP
    TOOLS --> RET
    TOOLS --> STATS
    TOOLS --> TOON
    
    COMP --> ENGINE_IMPL
    RET --> CCR_STORE
    TOON --> ENGINE_IMPL
```
Sources: [mcp/engine_tools.go:19-93](), [mcp/engine_tools.go:119-138]()

### Recovery Mechanics & Error Handling

The `caveman_retrieve` tool is exempt from standard result-size caps (`ExemptResultCap: true`) to ensure that large original files or payloads stored in the CCR SQLite database remain fully recoverable [mcp/engine_tools.go:64-67](). The underlying `ccr.Store` maps specific error conditions to clear agent-facing states:
*   `ErrNotFound`: Unknown handles return an explicit miss [engine/ccr/store.go:27-29]().
*   `ErrCorruptRecovery`: Hash-mismatched or damaged database b-trees report corruption rather than silent failure [engine/ccr/store.go:31-33]().
*   `ErrExpired`: Pruned records report expiration under retention policies [engine/ccr/store.go:50-54]().

Sources: [mcp/engine_tools.go:56-68](), [engine/ccr/store.go:27-54](), [mcp/engine_tools_retrieve_test.go:118-166]()

---

## 2. Caveman Shrink Proxy (`caveman-shrink`)

`caveman-shrink` is a stdio proxy designed to wrap any upstream MCP server (such as `@modelcontextprotocol/server-filesystem`) [src/mcp-servers/caveman-shrink/index.js:2-14](). It intercepts JSON-RPC responses on `stdout` and compresses prose fields (like tool descriptions) before they reach the MCP client [src/mcp-servers/caveman-shrink/index.js:16-18](), [src/mcp-servers/caveman-shrink/index.js:146-175]().

### Stdio Pipeline & Data Flow

The proxy spawns the upstream process using safe argument invocation, buffers incoming and outgoing chunks into individual newline-separated JSON messages via `makeLineBuffer`, and applies targeted transformations [src/mcp-servers/caveman-shrink/index.js:45-54](), [src/mcp-servers/caveman-shrink/index.js:81-144]().

**Shrink Proxy Stdio Pipeline**
```mermaid
graph TD
    subgraph "Host_Client"
        STDIN_CLI["process.stdin"]
        STDOUT_CLI["process.stdout"]
    end

    subgraph "caveman-shrink_Proxy_src/mcp-servers/caveman-shrink/"
        INDEX["index.js"]
        BUFFER["makeLineBuffer()"]
        TRANSFORM["transformResponse()"]
        SHUTDOWN["createShutdown()"]
    end

    subgraph "Upstream_MCP_Server"
        UP_PROC["spawn(invocation.command, invocation.args)"]
    end

    STDIN_CLI -- "Forward Input" --> INDEX
    INDEX -- "upstream.stdin" --> UP_PROC
    UP_PROC -- "stdout chunks" --> BUFFER
    BUFFER -- "JSON Lines" --> TRANSFORM
    TRANSFORM -- "Compressed Payload" --> STDOUT_CLI
    INDEX -- "Signals (SIGTERM, SIGINT, SIGHUP)" --> SHUTDOWN
    SHUTDOWN -- "Process Escalation" --> UP_PROC
```
Sources: [src/mcp-servers/caveman-shrink/index.js:45-117](), [src/mcp-servers/caveman-shrink/compress.js:1-12]()

Sources: [src/mcp-servers/caveman-shrink/index.js:45-117](), [src/mcp-servers/caveman-shrink/compress.js:1-12]()

---

## 3. Prose Compression Engine (`compress.js`)

The compression engine within `caveman-shrink` processes string fields (defaulting to `description`) while rigorously protecting code and technical structures [src/mcp-servers/caveman-shrink/compress.js:1-24]().

### Protected Entities

Before any linguistic stripping occurs, `withProtectedSegments` replaces technical tokens with NUL-enclosed numeric sentinels (`\0<index>\0`) [src/mcp-servers/caveman-shrink/compress.js:98-126](). 

| Entity Class | Protected Pattern Match | File Source |
| :--- | :--- | :--- |
| **Code Blocks** | Fenced (` ```...``` `) and inline (` `...` `) code | [src/mcp-servers/caveman-shrink/compress.js:87-88]() |
| **Network & Paths** | URLs (`https?://...`) and filesystem paths (`/` or `\`) | [src/mcp-servers/caveman-shrink/compress.js:89-90]() |
| **Identifiers** | `CONST_CASE` tokens and dotted methods (`pkg.fn()`) | [src/mcp-servers/caveman-shrink/compress.js:91-92]() |
| **Signatures** | Function calls (`fn(args)`) and version numbers (`1.2.3`) | [src/mcp-servers/caveman-shrink/compress.js:93-95]() |

### Linguistic Transformation Rules

Once protected segments are stashed, the engine applies regex transformations to remove non-essential prose:
*   **Articles**: Strips `a`, `an`, and `the` when preceding lowercase words [src/mcp-servers/caveman-shrink/compress.js:76]().
*   **Fillers**: Removes standalone modifiers like `just`, `really`, `basically`, `actually`, `simply`, `quite`, `very`, `essentially`, and `literally` [src/mcp-servers/caveman-shrink/compress.js:38-41]().
*   **Pleasantries & Hedges**: Drops courtesy phrases (`please`, `thank you`, `kindly`) and hedging (`perhaps`, `maybe`, `might`) [src/mcp-servers/caveman-shrink/compress.js:43-69]().
*   **CJK Guard**: Short-circuits text containing CJK script characters (`Han`, `Hiragana`, `Katakana`, `Hangul`, `Bopomofo`) to prevent corrupting embedded technical terms [src/mcp-servers/caveman-shrink/compress.js:25-28]().

Sources: [src/mcp-servers/caveman-shrink/compress.js:25-96]()

---

## 4. Configuration & Operational Robustness

`caveman-shrink` supports runtime configuration via environment variables and includes fail-open safety mechanisms to guarantee that transform errors never disrupt upstream MCP communication [src/mcp-servers/caveman-shrink/index.js:24-27](), [tests/installer/mcp-shrink.runtime.test.mjs:79-99]().

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `CAVEMAN_SHRINK_FIELDS` | `description` | Comma-separated list of JSON keys targeted for compression [src/mcp-servers/caveman-shrink/index.js:42-43]() |
| `CAVEMAN_SHRINK_DEBUG` | `0` | When set to `1`, logs compression deltas and parsing warnings to `stderr` [src/mcp-servers/caveman-shrink/index.js:41]() |

### Fail-Open & Resource Limits
If an upstream response contains schemas too deeply nested to walk without exceeding recursion limits, the proxy catches the error, logs a diagnostic warning to `stderr`, and passes the original JSON payload through unmodified [tests/installer/mcp-shrink.runtime.test.mjs:74-99]().

Sources: [src/mcp-servers/caveman-shrink/index.js:24-43](), [tests/installer/mcp-shrink.runtime.test.mjs:74-99]()

---

# Page: Caveman Proxy & Gateway

# Caveman Proxy & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/configuration.md](docs/technical/configuration.md)
- [proxy/AGENTS.md](proxy/AGENTS.md)
- [proxy/CLAUDE.md](proxy/CLAUDE.md)
- [proxy/cmd/caveman-proxy/main.go](proxy/cmd/caveman-proxy/main.go)
- [proxy/internal/cloudlink/e2e_test.go](proxy/internal/cloudlink/e2e_test.go)
- [proxy/internal/cloudlink/events.go](proxy/internal/cloudlink/events.go)
- [proxy/internal/cloudlink/link.go](proxy/internal/cloudlink/link.go)
- [proxy/internal/cloudlink/link_test.go](proxy/internal/cloudlink/link_test.go)
- [proxy/internal/cloudlink/pool_test.go](proxy/internal/cloudlink/pool_test.go)
- [proxy/internal/config/config.go](proxy/internal/config/config.go)
- [proxy/internal/config/config_test.go](proxy/internal/config/config_test.go)
- [proxy/internal/gateway/proxy.go](proxy/internal/gateway/proxy.go)
- [proxy/internal/gateway/route.go](proxy/internal/gateway/route.go)
- [proxy/internal/gateway/route_cache.go](proxy/internal/gateway/route_cache.go)
- [proxy/internal/gateway/route_cache_test.go](proxy/internal/gateway/route_cache_test.go)
- [proxy/internal/gateway/route_effort_responses_test.go](proxy/internal/gateway/route_effort_responses_test.go)
- [proxy/internal/gateway/route_effort_test.go](proxy/internal/gateway/route_effort_test.go)
- [proxy/internal/gateway/route_pool.go](proxy/internal/gateway/route_pool.go)
- [proxy/internal/gateway/route_pool_test.go](proxy/internal/gateway/route_pool_test.go)
- [proxy/internal/gateway/route_test.go](proxy/internal/gateway/route_test.go)
- [proxy/internal/standalone/standalone.go](proxy/internal/standalone/standalone.go)
- [proxy/internal/standalone/standalone_test.go](proxy/internal/standalone/standalone_test.go)
- [proxy/providers/openaicompat/openaicompat.go](proxy/providers/openaicompat/openaicompat.go)
- [proxy/providers/openaicompat/openaicompat_test.go](proxy/providers/openaicompat/openaicompat_test.go)
- [proxy/providers/openaicompat/wire_dialect_test.go](proxy/providers/openaicompat/wire_dialect_test.go)
- [proxy/providers/openaicompat/wire_dialect_zones_test.go](proxy/providers/openaicompat/wire_dialect_zones_test.go)

</details>



The **Caveman Proxy** (`caveman-proxy`) is a high-performance reverse proxy and gateway layer designed to intercept traffic between AI agents and LLM providers. While the Caveman Skill reduces **output** tokens through linguistic constraints, the Proxy and its underlying **Engine** focus on reducing **input** tokens by applying structural compression to tool schemas, file contents, logs, and conversation history before they reach the provider [proxy/cmd/caveman-proxy/main.go:1-4]().

It serves as the coordination point for byte-safe provider adapters, credential management (BYOK), and the advanced rewriter/caching subsystems that optimize context windows in real-time.

### System Architecture: Request Flow

The proxy presents provider-compatible HTTP routes on loopback, applies configured transforms, and records local usage [docs/technical/proxy-and-providers.md:3-6](). It is a single-operator developer tool with zero cloud dependencies [proxy/CLAUDE.md:1-4]().

**Gateway Pipeline Overview**
```mermaid
sequenceDiagram
    participant A as "AgentSDKClaudeCodeCodex"
    participant P as "cavemanProxyGateway"
    participant E as "EngineInternalGateway"
    participant U as "UpstreamProviderAnthropicOpenAI"
    
    A->>P: "PostV1MessagesProviderCompatible"
    P->>E: "gatewayProxyInspectTransform"
    E-->>P: "CompactRequestDataOriginalBytesFailOpen"
    P->>U: "ForwardWithProviderCredentialBYOK"
    U-->>P: "ProviderResponseUsageMetadata"
    P-->>A: "ProviderCompatibleResponse"
```
**Sources:** [docs/technical/proxy-and-providers.md:18-30](), [proxy/CLAUDE.md:3-6](), [proxy/internal/gateway/proxy.go]()

---

### Core Components & Child Pages

As a parent page, this document provides a high-level overview of the proxy and gateway subsystems. For deep technical details, implementations, and protocol specifics, please consult the child pages:

- **[Request Pipeline & Routing](#6.1)** — Covers `gateway/proxy.go` lifecycle: authentication prior to route matching, body limits, payload transforms, `doUpstream` safe retries, `route.go`/`route_pool.go` model routing, the `caveman-auto` virtual model, and Cloudlink `Ask`/`Observe` fail-open behavior.
- **[Provider Adapters](#6.2)** — Details `proxy/providers/`: the adapter contract, Anthropic, OpenAI, openaicompat, Bedrock (SigV4, cache points), Gemini, Vertex, Azure OpenAI, content compression, `jsonsplice`, usage accounting, and ChatGPT subscription routes.
- **[Wire Protocol Translation](#6.3)** — Explores `proxy/internal/translate`: cross-grammar translation between Anthropic Messages, OpenAI Chat, and Responses APIs, including streaming re-encoders, effort mapping, and `jsonfast`/`msgbuild` internals.
- **[Prefix Cache & Cache Warming](#6.4)** — Outlines cache prefix invariants, `prefix_monitor`, `store/prefix_cache`, raw pins, provider cache breakpoint planning, cache warm policy/tables, and live-zone compression guards.
- **[Proxy Runtime, Config & Standalone Mode](#6.5)** — Discusses `cmd/caveman-proxy` main entrypoints, `internal/standalone`, `config.go` environment variables, `runstate`, `securehome`, `nativehook`/`nativeruntime` hook budgets and session markers, identity/middleware hardening, and `repointel` indexing.
- **[Stats, Store & Learn Detectors](#6.6)** — Reviews `proxy/internal/store`: SQLite stats/accounting, session sources, learn detectors (cache hygiene, memory health, subagent spend, config trend, procedures), digests, experiments, attribution, pricing, trends, and reports.

---

### Code Entity Map: Proxy to Engine Integration

This diagram bridges the high-level proxy operations with the specific code entities that handle data transformation, routing, and security boundaries.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class cavemanproxyMain {
        +runServe()
        +runNativeHookBridge()
    }
    class gatewayServer {
        +Handler()
        +applyUpstreamAuthFallback()
    }
    class providersAdapter {
        <<interface>>
        +MatchRoute()
        +ResolveUpstreamURL()
        +ExtractCompressible()
    }
    class storeSpendStore {
        +Open(dbPath)
        +AgentEvidenceForBuild()
    }
    class ccrStore {
        +Open(ccrPath)
        +PutOriginals()
    }

    cavemanproxyMain --> gatewayServer : "initializes"
    gatewayServer --> providersAdapter : "dispatches by route"
    gatewayServer --> storeSpendStore : "records telemetry"
    gatewayServer --> ccrStore : "persists recovery bytes"
```
**Sources:** [proxy/cmd/caveman-proxy/main.go:51-82](), [proxy/internal/gateway/auth_fallback.go:14-18](), [proxy/CLAUDE.md:8-17](), [proxy/internal/standalone/standalone_test.go:55-76]()

### Key Files & Locations

| Component | Directory Path | Purpose |
| :--- | :--- | :--- |
| **Binary Entrypoint** | `proxy/cmd/caveman-proxy/` | CLI subcommands for `serve`, `stats`, and `learn` [proxy/cmd/caveman-proxy/main.go:1-17]() |
| **Provider Adapters** | `proxy/providers/` | Byte-safe logic for Anthropic, OpenAI, Bedrock, etc. [proxy/CLAUDE.md:9]() |
| **Gateway Logic** | `proxy/internal/gateway/` | Request lifecycle, fail-open transforms, and auth fallbacks [proxy/CLAUDE.md:10]() |
| **Spend Store** | `proxy/internal/store/` | SQLite-based telemetry for tracking "inferred" savings [proxy/CLAUDE.md:13]() |
| **Configuration** | `proxy/internal/config/` | `caveman.yaml` loader and mode resolution [proxy/CLAUDE.md:12]() |

**Sources:** [proxy/cmd/caveman-proxy/main.go:1-82](), [proxy/CLAUDE.md:1-27](), [docs/technical/proxy-and-providers.md:1-187]()

---

# Page: Request Pipeline & Routing

# Request Pipeline & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/AGENTS.md](proxy/AGENTS.md)
- [proxy/CLAUDE.md](proxy/CLAUDE.md)
- [proxy/cmd/caveman-proxy/provider_login.go](proxy/cmd/caveman-proxy/provider_login.go)
- [proxy/internal/cloudlink/e2e_test.go](proxy/internal/cloudlink/e2e_test.go)
- [proxy/internal/cloudlink/events.go](proxy/internal/cloudlink/events.go)
- [proxy/internal/cloudlink/link.go](proxy/internal/cloudlink/link.go)
- [proxy/internal/cloudlink/link_test.go](proxy/internal/cloudlink/link_test.go)
- [proxy/internal/cloudlink/pool_test.go](proxy/internal/cloudlink/pool_test.go)
- [proxy/internal/gateway/compress_test.go](proxy/internal/gateway/compress_test.go)
- [proxy/internal/gateway/compression_savings_test.go](proxy/internal/gateway/compression_savings_test.go)
- [proxy/internal/gateway/headers.go](proxy/internal/gateway/headers.go)
- [proxy/internal/gateway/proxy.go](proxy/internal/gateway/proxy.go)
- [proxy/internal/gateway/route.go](proxy/internal/gateway/route.go)
- [proxy/internal/gateway/route_cache.go](proxy/internal/gateway/route_cache.go)
- [proxy/internal/gateway/route_cache_test.go](proxy/internal/gateway/route_cache_test.go)
- [proxy/internal/gateway/route_effort_responses_test.go](proxy/internal/gateway/route_effort_responses_test.go)
- [proxy/internal/gateway/route_effort_test.go](proxy/internal/gateway/route_effort_test.go)
- [proxy/internal/gateway/route_pool.go](proxy/internal/gateway/route_pool.go)
- [proxy/internal/gateway/route_pool_test.go](proxy/internal/gateway/route_pool_test.go)
- [proxy/internal/gateway/route_test.go](proxy/internal/gateway/route_test.go)
- [proxy/internal/gateway/upstream_bounds_test.go](proxy/internal/gateway/upstream_bounds_test.go)
- [proxy/internal/gateway/upstream_log_redaction_test.go](proxy/internal/gateway/upstream_log_redaction_test.go)
- [proxy/internal/gateway/upstream_retry_test.go](proxy/internal/gateway/upstream_retry_test.go)
- [proxy/internal/pool/chatgpt.go](proxy/internal/pool/chatgpt.go)
- [proxy/internal/pool/pool.go](proxy/internal/pool/pool.go)
- [proxy/internal/pool/pool_test.go](proxy/internal/pool/pool_test.go)
- [proxy/internal/pool/providers.json](proxy/internal/pool/providers.json)

</details>



This page details the request lifecycle within the Caveman proxy gateway (`proxy/internal/gateway/proxy.go`), covering ingress parsing, authentication ordering, upstream transport safety via `doUpstream`, model routing via `route.go` and `route_pool.go`, the `caveman-auto` virtual model, and the fail-open behavior of Cloudlink's `Ask` and `Observe` subsystems.

---

## 1. Gateway Ingress & Request Lifecycle

When an AI agent (such as Claude Code or Codex) sends an HTTP request to the proxy, it enters `Server.proxy`. The gateway enforces a strict security and normalization sequence before any content transformation or upstream forwarding occurs [proxy/internal/gateway/proxy.go:130-141]().

### Authentication-First Ordering
To prevent **route oracle attacks** (where an unauthenticated caller could enumerate which provider adapters or compatibility mounts the proxy hosts by observing `404` vs `401` status codes), authentication is executed *before* route matching [proxy/internal/gateway/proxy.go:148-156](). 

If authentication fails, the request is rejected immediately with a standardized unauthorized response [proxy/internal/gateway/proxy.go:152-156](). Once authenticated, the proxy checks for read-only model metadata routes (`GET /v1/models`) and OAuth token refreshes before attempting to match inference adapters [proxy/internal/gateway/proxy.go:157-170]().

### Request Lifecycle Data Flow
"GatewayRequestPipeline"
```mermaid
graph TD
    subgraph "Ingress Space"
        A["HTTP Request"] --> B["Server.proxy"]
    end

    subgraph "Security & Matching [proxy/internal/gateway/proxy.go]"
        B --> C["normalizeAgentPath"]
        C --> D["Authenticator.Authenticate"]
        D -- "Fail" --> E["rejectUnauthorized"]
        D -- "Pass" --> F["matchMetadataAdapter / matchOAuthTokenAdapter"]
        F -- "Matched" --> G["metadataPassthrough / oauthTokenPassthrough"]
        F -- "No Match" --> H["matchAdapter"]
    end

    subgraph "Routing & Upstream"
        H --> I["Route Stage (route.go)"]
        I --> J["Compressor / Transform"]
        J --> K["doUpstream"]
    end

    Sources: "Sources: [proxy/internal/gateway/proxy.go:130-173]()"
```

**Sources:** [proxy/internal/gateway/proxy.go:130-173]()

---

## 2. Upstream Dispatch & Safe Retries (`doUpstream`)

The `doUpstream` function manages the transmission of requests to upstream providers. Because LLM inference calls are billable and stateful, automatic retries must never duplicate a request whose body was successfully received by the provider.

### Retry Invariants
* **Connection-Setup Only**: Retries are restricted strictly to connection-setup failures—specifically `*net.OpError` where the operation is `dial` or `proxyconnect` (such as a local HTTP proxy refusing the connection) [proxy/internal/gateway/proxy.go:36-40, 102-108]().
* **Body/Read Failures**: Upload failures, header-read timeouts, or truncated response bodies do *not* trigger retries, preventing accidental double-billing [proxy/internal/gateway/proxy.go:36-39]().
* **SSRF Guard Integration**: If the SSRF guard blocks a destination host, `doUpstream` catches the error (`ssrf.IsBlocked`), logs it as policy rather than an outage, and returns a `502` without retrying [proxy/internal/gateway/proxy.go:50-61]().

"UpstreamRetryLogic"
```mermaid
graph TD
    A["doUpstream()"] --> B["build() Request"]
    B --> C["httpClient.Do(req)"]
    C -- "Success" --> D["Return *http.Response"]
    C -- "Error" --> E{"ssrf.IsBlocked(err)?"}
    E -- "Yes" --> F["Log Policy Warning & Return 502"]
    E -- "No" --> G{"connectionSetupFailure(err)?"}
    G -- "No" --> H["Return Error (No Retry)"]
    G -- "Yes" --> I{"Attempt < 2 & Context Alive?"}
    I -- "No" --> H
    I -- "Yes" --> J["Backoff Timer (Exponential)"]
    J --> B

    Sources: "Sources: [proxy/internal/gateway/proxy.go:36-74]()"
```

**Sources:** [proxy/internal/gateway/proxy.go:36-74](), [proxy/internal/gateway/proxy.go:102-108]()

---

## 3. Model Routing & Virtual Models (`route.go`, `route_pool.go`)

Model routing determines whether a request should be forwarded to its asked model, switched to an alternative model within the same provider, or dispatched across provider boundaries via a pool target.

### Core Routing Data Structures
* `RouteAsk`: Encapsulates provider, endpoint, model, session identifiers, tool counts, and parsed prompt text extracted from the latest human turn [proxy/internal/gateway/route.go:44-75]().
* `RouteAnswer`: Contains the routing decision (`routed`, `kept`, `degraded`, `paused`, `off`), target model, effort mode, and a `Reject` callback function [proxy/internal/gateway/route.go:101-120]().
* `RouteTarget`: Defines cross-provider or external gateway targets (`via: local` or `via: cloud`), handling protocol translation and credential injection [proxy/internal/gateway/route_pool.go:27-43]().

### The `caveman-auto` Virtual Model
The `AutoModel` (`caveman-auto`) is a virtual model exposed to agent pickers when the routing module is active [proxy/internal/gateway/route.go:157-164](). Requests targeting `caveman-auto` never reach providers directly under that name; instead, the route stage queries Cloud or local rules, selects the optimal underlying model, swaps the top-level model field via `setModel`, and injects appropriate effort markers [proxy/internal/gateway/route.go:143-145, 157-164]().

"ModelRoutingArchitecture"
```mermaid
graph TD
    subgraph "Request Entry"
        A["Agent Request (Model: caveman-auto)"] --> B["Server.proxy"]
    end

    subgraph "Route Stage [proxy/internal/gateway/route.go]"
        B --> C["Build RouteAsk"]
        C --> D["CloudLink.Ask()"]
        D --> E{"RouteAnswer Received"}
    end

    subgraph "Execution Target [proxy/internal/gateway/route_pool.go]"
        E -- "Local Provider Swap" --> F["setModel(original, targetModel)"]
        E -- "Pool Target (via: local)" --> G["serveTarget() / translateRequest()"]
        E -- "Pool Target (via: cloud)" --> H["Cloud Gateway Relay"]
        E -- "Fail-Open / Kept" --> I["Forward to Asked Model"]
    end

    Sources: "Sources: [proxy/internal/gateway/route.go:44-164](), [proxy/internal/gateway/route_pool.go:27-97]()"
```

**Sources:** [proxy/internal/gateway/route.go:44-164](), [proxy/internal/gateway/route_pool.go:27-97]()

---

## 4. Cloudlink Integration & Fail-Open Behavior (`cloudlink`)

The `cloudlink` package (`proxy/internal/cloudlink/link.go`) maintains the local runtime's connection to Caveman Cloud for intelligent model routing and event telemetry [proxy/internal/cloudlink/link.go:1-16]().

### Fail-Open Contract
Cloudlink is engineered for strict **fail-open** operation:
* **Ask Failures**: If Cloud times out, returns a 5xx/401 error, or encounters a network partition during an `Ask`, the request falls back instantly to the asked model and runs at the request's default effort [proxy/internal/cloudlink/link.go:8-13]().
* **Observe Buffering**: The `Observe` method queues request records asynchronously into an in-memory channel (`eventQueueMax = 2000`) [proxy/internal/cloudlink/events.go:35, 93-98](). If the buffer fills up or telemetry is disabled (`DO_NOT_TRACK`, `CAVEMAN_TELEMETRY=0`), events are dropped silently rather than blocking proxy traffic [proxy/internal/cloudlink/events.go:25-28, 93-111]().

"CloudlinkFailOpenDataFlow"
```mermaid
graph TD
    subgraph "Gateway Proxy"
        A["Request Record / RouteAsk"] --> B["CloudLink.Ask() / Observe()"]
    end

    subgraph "Cloudlink Subsystem [proxy/internal/cloudlink]"
        B --> C{"Network / Cloud Reachable?"}
        C -- "Yes" --> D["HTTPS POST to Cloud API"]
        C -- "No / Timeout / 5xx" --> E["Fail-Open Fallback (Local Default)"]
        D -- "Success" --> F["Return RouteAnswer / Flush Event Batch"]
        D -- "Error" --> E
    end

    Sources: "Sources: [proxy/internal/cloudlink/link.go:8-13](), [proxy/internal/cloudlink/events.go:93-118]()"
```

**Sources:** [proxy/internal/cloudlink/link.go:1-16](), [proxy/internal/cloudlink/events.go:25-38](), [proxy/internal/cloudlink/events.go:93-118]()

---

# Page: Provider Adapters

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/proxy-and-providers.md](docs/technical/proxy-and-providers.md)
- [proxy/internal/gateway/chatgpt.go](proxy/internal/gateway/chatgpt.go)
- [proxy/internal/gateway/chatgpt_auto.go](proxy/internal/gateway/chatgpt_auto.go)
- [proxy/internal/gateway/chatgpt_auto_test.go](proxy/internal/gateway/chatgpt_auto_test.go)
- [proxy/internal/gateway/chatgpt_encoding.go](proxy/internal/gateway/chatgpt_encoding.go)
- [proxy/internal/gateway/chatgpt_test.go](proxy/internal/gateway/chatgpt_test.go)
- [proxy/internal/gateway/metadata_route.go](proxy/internal/gateway/metadata_route.go)
- [proxy/internal/gateway/models_metadata_route_test.go](proxy/internal/gateway/models_metadata_route_test.go)
- [proxy/internal/gateway/oauth_token_route.go](proxy/internal/gateway/oauth_token_route.go)
- [proxy/internal/gateway/oauth_token_route_test.go](proxy/internal/gateway/oauth_token_route_test.go)
- [proxy/internal/gateway/recovery_exempt_test.go](proxy/internal/gateway/recovery_exempt_test.go)
- [proxy/internal/gateway/stats_accounting.go](proxy/internal/gateway/stats_accounting.go)
- [proxy/internal/gateway/stats_accounting_test.go](proxy/internal/gateway/stats_accounting_test.go)
- [proxy/internal/standalone/compat_ssrf_blocked_test.go](proxy/internal/standalone/compat_ssrf_blocked_test.go)
- [proxy/internal/standalone/provider_routes_test.go](proxy/internal/standalone/provider_routes_test.go)
- [proxy/providers/adapter.go](proxy/providers/adapter.go)
- [proxy/providers/adapter_contract_test.go](proxy/providers/adapter_contract_test.go)
- [proxy/providers/adapter_usage_test.go](proxy/providers/adapter_usage_test.go)
- [proxy/providers/anthropic/anthropic.go](proxy/providers/anthropic/anthropic.go)
- [proxy/providers/bedrock/bedrock.go](proxy/providers/bedrock/bedrock.go)
- [proxy/providers/bedrock/bedrock_test.go](proxy/providers/bedrock/bedrock_test.go)
- [proxy/providers/bedrock/cache_points.go](proxy/providers/bedrock/cache_points.go)
- [proxy/providers/bedrock/cache_points_test.go](proxy/providers/bedrock/cache_points_test.go)
- [proxy/providers/bedrock/compress_sign_test.go](proxy/providers/bedrock/compress_sign_test.go)
- [proxy/providers/bedrock/proxy_preflight_test.go](proxy/providers/bedrock/proxy_preflight_test.go)
- [proxy/providers/bedrock/routing.go](proxy/providers/bedrock/routing.go)
- [proxy/providers/bedrock/signing.go](proxy/providers/bedrock/signing.go)
- [proxy/providers/bedrock/usage.go](proxy/providers/bedrock/usage.go)
- [proxy/providers/bedrock/usage_test.go](proxy/providers/bedrock/usage_test.go)
- [proxy/providers/compression_coverage.go](proxy/providers/compression_coverage.go)
- [proxy/providers/compression_coverage_test.go](proxy/providers/compression_coverage_test.go)
- [proxy/providers/jsonsplice/jsonsplice.go](proxy/providers/jsonsplice/jsonsplice.go)
- [proxy/providers/jsonsplice/jsonsplice_test.go](proxy/providers/jsonsplice/jsonsplice_test.go)
- [proxy/providers/openai/openai.go](proxy/providers/openai/openai.go)
- [proxy/providers/stream_error_test.go](proxy/providers/stream_error_test.go)
- [shared/platform/ssrf/ssrf.go](shared/platform/ssrf/ssrf.go)
- [shared/platform/ssrf/ssrf_test.go](shared/platform/ssrf/ssrf_test.go)
- [shared/platform/ssrf/ssrf_zone_test.go](shared/platform/ssrf/ssrf_zone_test.go)

</details>



The purpose of this section is to document the provider adapter subsystem located in `proxy/providers/` and its orchestration within the gateway (`proxy/internal/gateway/`). Provider adapters establish the protocol boundary between standardized internal request structures and native upstream LLM APIs. They handle endpoint resolution, credential mapping, request inspection, usage parsing, and live-zone compression integration across Anthropic, OpenAI, Gemini, Vertex, Azure OpenAI, Amazon Bedrock, and OpenAI-compatible endpoints, as well as specialized ChatGPT subscription routes.

---

## 1. The Adapter Contract & Lifecycle

The provider adapter contract defines how the caveman gateway recognizes, inspects, and translates requests before dispatching them to an upstream provider. The core interface and common metadata structs reside in `proxy/providers/adapter.go`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InboundAgentRequest"] --> B["GatewayRouter"]
    end
    subgraph "CodeEntitySpace"
        B --> C["gateway.Server.serveRoute proxy/internal/gateway/proxy.go"]
        C --> D["providers.Adapter.MatchRoute proxy/providers/adapter.go"]
        D --> E["providers.Adapter.InspectRequest proxy/providers/adapter.go"]
        E --> F["providers.Adapter.ResolveUpstreamURL proxy/providers/adapter.go"]
        F --> G["gateway.Server.doUpstream proxy/internal/gateway/proxy.go"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Key Functions and Structures
* `providers.Adapter`: The primary interface implemented by each provider driver, managing route matching, request inspection, URL resolution, and wire-protocol serialization.
* `providers.RequestMetadata`: Captures normalized request attributes such as provider name, model, region, streaming status, input bytes, message counts, and tool counts [proxy/providers/adapter.go:108-137]().
* `providers.Credential`: Encapsulates authentication mode, keys, environment fallbacks, and transport schemes (such as `bearer`, `sigv4`, or `api_key`) [proxy/providers/adapter.go:77-106]().

Sources: `proxy/providers/adapter.go`, `proxy/internal/gateway/proxy.go`

---

## 2. Native Provider Adapters

Caveman implements dedicated adapters for major LLM providers. Each adapter understands the native wire formats, routing conventions, and version headers required by the target API.

### Anthropic and OpenAI
* **Anthropic**: Manages `/anthropic/v1/messages` and bare `/v1/messages` routes, parsing `anthropic-version` headers and handling Anthropic's distinct message history format and prompt caching breakpoints [docs/technical/proxy-and-providers.md:57-64]().
* **OpenAI**: Manages `/openai/v1/chat/completions`, `/openai/v1/responses`, and embeddings endpoints [docs/technical/proxy-and-providers.md:65-76](). It normalizes OpenAI Responses API payloads and chat completions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelCatalogRead"] --> B["ClientModelQuery"]
    end
    subgraph "CodeEntitySpace"
        B --> C["gateway.TestModelsMetadataRouteForwardsUnchanged proxy/internal/gateway/models_metadata_route_test.go"]
        C --> D["gateway.TestBareModelsRouteChoosesAdapterByProtocol proxy/internal/gateway/models_metadata_route_test.go"]
        D --> E["anthropic.New proxy/providers/anthropic/anthropic.go"]
        D --> F["openai.New proxy/providers/openai/openai.go"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `docs/technical/proxy-and-providers.md`, `proxy/internal/gateway/models_metadata_route_test.go`

### Amazon Bedrock (SigV4 & Cache Points)
The Bedrock adapter supports two primary upstream surfaces: **Runtime** (`/bedrock/model/...`) and **Mantle** (`/bedrock/anthropic/v1/messages`) [proxy/providers/bedrock/routing.go:138-146](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BedrockConverseRequest"] --> B["GatewayBedrockRoute"]
    end
    subgraph "CodeEntitySpace"
        B --> C["bedrock.Adapter.ResolveUpstreamURL proxy/providers/bedrock/routing.go"]
        C --> D["bedrock.SignRequest proxy/providers/bedrock/signing.go"]
        D --> E["bedrock.ParseUsageBytes proxy/providers/bedrock/usage.go"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

* **SigV4 Signing**: Incoming requests bearing AWS credentials or gateway-mapped secrets are cryptographically signed using AWS Signature Version 4 via `signing.go` before reaching the AWS Bedrock endpoint.
* **Cache Points**: The Bedrock adapter coordinates cache breakpoint insertions for supported Anthropic models hosted on Bedrock, optimizing context reuse.

Sources: `proxy/providers/bedrock/routing.go`, `proxy/providers/bedrock/signing.go`, `proxy/providers/bedrock/usage.go`

### Gemini, Vertex, and Azure OpenAI
* **Google Gemini**: Supports `/gemini/v1beta/models/...` routes for `generateContent`, `streamGenerateContent`, and `countTokens`, accepting both stable `v1` and `v1beta` versions [docs/technical/proxy-and-providers.md:78-88]().
* **Google Vertex AI**: Mounts under `/vertex/v1/projects/...`, supporting public Google and Anthropic publisher routes [docs/technical/proxy-and-providers.md:115-119]().
* **Azure OpenAI**: Mounts under `/azure/...` with configurable base URLs and deployment paths [docs/technical/proxy-and-providers.md:115-116]().

Sources: `docs/technical/proxy-and-providers.md`

---

## 3. OpenAI-Compatible Providers & Compat Mounts

The `openaicompat` adapter provides a generic driver for third-party or self-hosted OpenAI-compatible endpoints mounted under `/compat/{name}/...` [docs/technical/proxy-and-providers.md:135-141]().

* Each compat mount declares a target `base_url` and an environment variable name containing its credential [docs/technical/proxy-and-providers.md:143-145]().
* Built-in compat mounts include `/compat/opencode-go/` pointing to `https://opencode.ai/zen/go` with `OPENCODE_API_KEY` [docs/technical/proxy-and-providers.md:147-151]().

Sources: `docs/technical/proxy-and-providers.md`

---

## 4. Content Compression, Live-Zone Compression & JsonSplice

The proxy interacts with the Caveman engine layer to apply live-zone compression on eligible request payloads. 

* **Inspection & Filtering**: Adapters run `InspectRequest` to evaluate request size, structure, and pricing constraints. Payloads exceeding token thresholds or containing unsupported pricing dimensions (such as audio tokens or background search tasks) fail closed to zero compression [proxy/providers/adapter_contract_test.go:57-105]().
* **JsonSplice & Recovery Handles**: Large textual or code segments are structurally compressed using engine compressors. Original bytes are stored in the Content-Addressed Recovery (CCR) store, and placeholders referencing `caveman_retrieve` recovery tools are spliced into the JSON request body.

Sources: `proxy/providers/adapter.go`, `proxy/providers/adapter_contract_test.go`, `proxy/providers/jsonsplice/jsonsplice.go`

---

## 5. Usage Accounting & Cost Metrology

Usage extraction and accounting are unified across providers via `ParseUsageBytes` [proxy/providers/adapter_usage_test.go:17-88]().

* **Non-Stream and Streaming Accounting**: The parser inspects final response bodies or Server-Sent Events (SSE) streams (such as OpenAI's `response.completed` events or Anthropic's `message_delta` events) to extract input tokens, output tokens, cached tokens, cache creation tokens, and reasoning tokens [proxy/providers/adapter_usage_test.go:90-144]().
* **List Price Eligibility**: Cost calculation is gated by `ListPriceEligible`, ensuring subscription traffic or OAuth sessions without pay-as-you-go billing tiers do not generate fabricated marginal price figures [proxy/providers/adapter.go:139-154]().

Sources: `proxy/providers/adapter.go`, `proxy/providers/adapter_usage_test.go`

---

## 6. ChatGPT Subscription Routes

The proxy includes specialized routing logic in `proxy/internal/gateway/chatgpt.go` to handle Codex and OpenCode traffic operating under ChatGPT subscription credentials [proxy/internal/gateway/chatgpt.go:25-35]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CodexSubscriptionTurn"] --> B["ChatGPTGatewayRoute"]
    end
    subgraph "CodeEntitySpace"
        B --> C["gateway.Server.chatgpt proxy/internal/gateway/chatgpt.go"]
        C --> D["gateway.Server.chatgptAuto proxy/internal/gateway/chatgpt_auto.go"]
        D --> E["gateway.withAutoModel proxy/internal/gateway/chatgpt_auto.go"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

* **Header Preservation**: Client-provided OAuth `Authorization` headers and `ChatGPT-Account-ID` headers pass through untouched and are never logged or substituted [proxy/internal/gateway/chatgpt.go:41-45]().
* **Zstd and Compression Gate**: Incoming zstd-compressed request bodies are decoded, inspected, and compressed when eligible before forwarding upstream [proxy/internal/gateway/chatgpt.go:102-148]().
* **Auto Model Injection**: `chatgpt_auto.go` intercepts model catalog requests (`GET /chatgpt/models`) to inject the `caveman-auto` virtual model when offered, routing user turns dynamically while preserving subscription credentials [proxy/internal/gateway/chatgpt_auto.go:25-76]().

Sources: `proxy/internal/gateway/chatgpt.go`, `proxy/internal/gateway/chatgpt_auto.go`, `proxy/internal/gateway/chatgpt_test.go`

---

# Page: Wire Protocol Translation

# Wire Protocol Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/internal/translate/bench_test.go](proxy/internal/translate/bench_test.go)
- [proxy/internal/translate/chat_in.go](proxy/internal/translate/chat_in.go)
- [proxy/internal/translate/chat_stream.go](proxy/internal/translate/chat_stream.go)
- [proxy/internal/translate/doc.go](proxy/internal/translate/doc.go)
- [proxy/internal/translate/effort.go](proxy/internal/translate/effort.go)
- [proxy/internal/translate/jsonfast.go](proxy/internal/translate/jsonfast.go)
- [proxy/internal/translate/messages.go](proxy/internal/translate/messages.go)
- [proxy/internal/translate/messages_in.go](proxy/internal/translate/messages_in.go)
- [proxy/internal/translate/messages_responses.go](proxy/internal/translate/messages_responses.go)
- [proxy/internal/translate/messages_responses_test.go](proxy/internal/translate/messages_responses_test.go)
- [proxy/internal/translate/messages_stream.go](proxy/internal/translate/messages_stream.go)
- [proxy/internal/translate/messages_test.go](proxy/internal/translate/messages_test.go)
- [proxy/internal/translate/msgbuild.go](proxy/internal/translate/msgbuild.go)
- [proxy/internal/translate/responses.go](proxy/internal/translate/responses.go)
- [proxy/internal/translate/responses_in.go](proxy/internal/translate/responses_in.go)
- [proxy/internal/translate/responses_stream.go](proxy/internal/translate/responses_stream.go)
- [proxy/internal/translate/responses_test.go](proxy/internal/translate/responses_test.go)
- [proxy/internal/translate/review_regressions_test.go](proxy/internal/translate/review_regressions_test.go)
- [proxy/internal/translate/translate.go](proxy/internal/translate/translate.go)
- [proxy/internal/translate/wire_gaps_test.go](proxy/internal/translate/wire_gaps_test.go)

</details>



## Purpose and Scope

The `proxy/internal/translate` package provides bi-directional cross-grammar translation between three primary LLM wire protocols: **Anthropic Messages** (`messages`), **OpenAI Chat Completions** (`chat`), and **OpenAI Responses** (`responses`). This translation layer enables coding agents (such as Claude Code) designed for one specific wire format to seamlessly execute against upstreams speaking entirely different grammars, managing structural adjustments, tool bridging, streaming re-encoding, reasoning effort dialects, and secure thought signature preservation.

Sources:
- `proxy/internal/translate/translate.go:1-50`

---

## Architecture & Wire Grammars

The package establishes a uniform translation harness centered around `translate.Request` and `translate.Reply`. The three supported wire grammars are registered constants [proxy/internal/translate/translate.go:18-23]():

| Grammar Constant | Value | Description |
|------------------|-------|-------------|
| `translate.Messages` | `"messages"` | Anthropic Messages API format |
| `translate.Chat` | `"chat"` | OpenAI Chat Completions API format |
| `translate.Responses` | `"responses"` | OpenAI Responses API format (`resp_*`) |

```mermaid
graph TD
    subgraph "Natural Language Space / System Concepts"
        A["Incoming Caller Grammar"] --> B["Grammar Compatibility Check"]
        B --> C["Upstream Wire Dialect Selection"]
        C --> D["Streaming / Non-Streaming Re-encoding"]
    end

    subgraph "Code Entity Space"
        E["translate.Supported()"] --> F["translate.Request()"]
        F --> G["translate.Options"]
        F --> H["translate.Reply"]
        H --> I["translate.sseLines()"]
    end

    A ==> E
    B ==> E
    C ==> G
    D ==> H
```
Sources:
- `proxy/internal/translate/translate.go:18-102`

---

## Request Transformation & Zero-Copy Parsing (`jsonfast`)

Because coding agents re-submit the entire conversation history on every turn, payload sizes scale into hundreds of kilobytes. To prevent performance degradation from standard reflection-based decoders, `proxy/internal/translate/jsonfast.go` implements a zero-copy JSON scanner. 

- **`jsonfast` Sub-Slicing**: The reader parses structural elements (brackets, string terminals, separators) into sub-slices of the raw request byte slice without allocation or unmarshaling [`proxy/internal/translate/jsonfast.go:34-117`].
- **`obj` and `kv`**: Lookup tables (`translate.obj`) maintain member references by key, evaluating escapes only when necessary [`proxy/internal/translate/jsonfast.go:159-193`].
- **Arena-Based Building (`msgbuild`)**: `translate.msgBuilder` allocates an internal arena buffer (`arenas` sync.Pool) to construct Anthropic message blocks and cache breakpoints in a single pass [`proxy/internal/translate/msgbuild.go:28-76`].

```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Incoming JSON Body"] --> K["Zero-Copy Token Inspection"]
        K --> L["Arena-Based Message Reassembly"]
    end

    subgraph "Code Entity Space"
        M["translate.parseObj()"] --> N["translate.jsonfast"]
        N --> O["translate.msgBuilder"]
        O --> P["translate.msgBuilder.push()"]
    end

    J ==> M
    K ==> N
    L ==> O
```
Sources:
- `proxy/internal/translate/jsonfast.go:1-117`
- `proxy/internal/translate/msgbuild.go:28-85`

---

## Streaming Re-Encoders & SSE Translation

Upstream Server-Sent Events (SSE) must be translated chunk-by-chunk to ensure time-to-first-token latency remains minimal. The translation package converts upstream SSE streams back into the caller's expected grammar via dedicated re-encoders.

- **Line Buffering & Pings**: `translate.sseLines` runs an asynchronous reader over the upstream `io.Reader`, injecting heartbeat pings (`pingInterval`) and managing downstream flush deadlines [`proxy/internal/translate/messages_stream.go:59-149`].
- **Chat-to-Messages SSE**: `translate.messageStream` tracks open content blocks (text, thinking, tool use) and emits Anthropic SSE events (`content_block_start`, `content_block_delta`, `content_block_stop`) [`proxy/internal/translate/messages_stream.go:202-218`].
- **Responses SSE**: `translate.responsesStream` formats output matching Codex parser expectations, handling `response.created`, `response.output_item.added`, and item completion events [`proxy/internal/translate/responses_stream.go:87-118`].

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Upstream SSE Stream"] --> R["Line Buffering & Heartbeat Monitoring"]
        R --> S["Chunk Re-encoding & Event Translation"]
    end

    subgraph "Code Entity Space"
        T["translate.sseLines()"] --> U["translate.newSSEWriter()"]
        U --> V["translate.messageStream"]
        V --> W["translate.responsesStream"]
    end

    Q ==> T
    R ==> U
    S ==> V
```
Sources:
- `proxy/internal/translate/messages_stream.go:31-149`
- `proxy/internal/translate/responses_stream.go:87-118`

---

## Reasoning Effort Mapping & Dialects

Different upstream providers implement reasoning effort and thinking budgets through distinct request parameters. `proxy/internal/translate/effort.go` translates these rules based on `translate.Options.Dialect`:

- **Supported Dialects**: `dialectOpenAIChat` (`reasoning_effort`), `dialectOpenRouter` (`reasoning: {effort}`), `dialectDeepSeek` (`thinking` + `reasoning_effort`), `dialectKimi` (`reasoning_effort`), `dialectToggle` (`thinking: {type}`), `dialectQwen` (`enable_thinking` + `thinking_budget`), and `dialectNone` [`proxy/internal/translate/effort.go:11-22`].
- **Claude Model Handshakes**: `translate.claudeThinking` inspects normalized model IDs (e.g., Opus 4.7+, Sonnet 5, Fable) to determine whether adaptive thinking, manual budgets, or `output_config.effort` parameters are permitted [`proxy/internal/translate/effort.go:130-142`].

Sources:
- `proxy/internal/translate/effort.go:11-111`

---

## Signatures & State Preservation

When translation occurs across heterogeneous providers, model-specific internal state (such as reasoning cryptographic blobs or Gemini thought signatures) must be preserved across conversation turns without leaking invalid parameters to unsuited upstreams.

- **Chat Signatures**: `translate.Options.chatSignature()` encodes route and model metadata into a namespaced prefix (`caveman:v1:<route>:<model>`) [`proxy/internal/translate/translate.go:76`].
- **Responses Reasoning Blobs**: Encrypted content items from OpenAI Responses are wrapped in thought tags (`responsesSignature`) so they can be replayed exclusively to the originating route, while being safely stripped when routed back to Anthropic or other providers [`proxy/internal/translate/messages_responses.go:28-32`].
- **Gemini Extra Content**: Tool call thought signatures (`extra_content.google.thought_signature`) are tracked and re-appended to prevent upstream rejection on subsequent tool loops [`proxy/internal/translate/messages.go:60-113`].

Sources:
- `proxy/internal/translate/translate.go:73-86`
- `proxy/internal/translate/messages.go:60-113`
- `proxy/internal/translate/messages_responses.go:28-32`

---

# Page: Prefix Cache & Cache Warming

# Prefix Cache & Cache Warming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/tests/trial-usage.runtime.mjs](packages/cli/tests/trial-usage.runtime.mjs)
- [proxy/internal/gateway/breakpoint_plan_test.go](proxy/internal/gateway/breakpoint_plan_test.go)
- [proxy/internal/gateway/cache_prefix_invariant_test.go](proxy/internal/gateway/cache_prefix_invariant_test.go)
- [proxy/internal/gateway/cache_warm.go](proxy/internal/gateway/cache_warm.go)
- [proxy/internal/gateway/cache_warm_policy_test.go](proxy/internal/gateway/cache_warm_policy_test.go)
- [proxy/internal/gateway/cache_warm_table.go](proxy/internal/gateway/cache_warm_table.go)
- [proxy/internal/gateway/cache_warm_table.json](proxy/internal/gateway/cache_warm_table.json)
- [proxy/internal/gateway/cache_warm_table_test.go](proxy/internal/gateway/cache_warm_table_test.go)
- [proxy/internal/gateway/cache_warm_test.go](proxy/internal/gateway/cache_warm_test.go)
- [proxy/internal/gateway/pixel.go](proxy/internal/gateway/pixel.go)
- [proxy/internal/gateway/pixel_test.go](proxy/internal/gateway/pixel_test.go)
- [proxy/internal/gateway/prefix_monitor.go](proxy/internal/gateway/prefix_monitor.go)
- [proxy/internal/gateway/prefix_monitor_test.go](proxy/internal/gateway/prefix_monitor_test.go)
- [proxy/internal/gateway/prefix_stability_test.go](proxy/internal/gateway/prefix_stability_test.go)
- [proxy/internal/gateway/raw_pin.go](proxy/internal/gateway/raw_pin.go)
- [proxy/internal/gateway/retrieve_tool.go](proxy/internal/gateway/retrieve_tool.go)
- [proxy/internal/gateway/retrieve_tool_test.go](proxy/internal/gateway/retrieve_tool_test.go)
- [proxy/internal/gateway/server.go](proxy/internal/gateway/server.go)
- [proxy/internal/gateway/subscription_live_zone_test.go](proxy/internal/gateway/subscription_live_zone_test.go)
- [proxy/internal/gateway/testdata/fuzz/FuzzCachePrefixInvariant/1073bbdd5439d4a9](proxy/internal/gateway/testdata/fuzz/FuzzCachePrefixInvariant/1073bbdd5439d4a9)
- [proxy/internal/gateway/testdata/fuzz/FuzzCachePrefixInvariant/4c15cae777a426e0](proxy/internal/gateway/testdata/fuzz/FuzzCachePrefixInvariant/4c15cae777a426e0)
- [proxy/internal/gateway/toolschema_strip.go](proxy/internal/gateway/toolschema_strip.go)
- [proxy/internal/gateway/toolschema_strip_test.go](proxy/internal/gateway/toolschema_strip_test.go)
- [proxy/internal/store/prefix_cache.go](proxy/internal/store/prefix_cache.go)
- [proxy/internal/store/prefix_cache_test.go](proxy/internal/store/prefix_cache_test.go)
- [proxy/providers/anthropic/content_compress.go](proxy/providers/anthropic/content_compress.go)
- [proxy/providers/anthropic/content_compress_test.go](proxy/providers/anthropic/content_compress_test.go)
- [proxy/providers/anthropic/frozen.go](proxy/providers/anthropic/frozen.go)
- [proxy/providers/anthropic/scan_string_test.go](proxy/providers/anthropic/scan_string_test.go)
- [proxy/providers/anthropic/splice.go](proxy/providers/anthropic/splice.go)
- [proxy/providers/openai/cache_key.go](proxy/providers/openai/cache_key.go)
- [proxy/providers/openai/cache_key_test.go](proxy/providers/openai/cache_key_test.go)
- [proxy/providers/openai/content_compress.go](proxy/providers/openai/content_compress.go)
- [proxy/providers/openaicompat/forward_headers_review_test.go](proxy/providers/openaicompat/forward_headers_review_test.go)
- [proxy/providers/openaicompat/provider_attribution_test.go](proxy/providers/openaicompat/provider_attribution_test.go)

</details>



Purpose and scope: This page details the prefix cache and cache warming subsystems in the Caveman Proxy (`proxy/internal/gateway/` and `proxy/internal/store/`). It covers cache prefix invariants, the runtime `prefixMonitor`, `store/prefix_cache` storage semantics, raw pins, provider cache breakpoint planning, tool schema annotation stripping, cache warm policies/tables, and live-zone compression guards.

---

## 1. Cache Prefix Invariants & `prefixMonitor`

The foundational invariant of Caveman's prompt caching strategy (#1105) dictates that the proxy must never alter bytes that an LLM provider has already cached [proxy/internal/gateway/cache_prefix_invariant_test.go:22-23](). When a request's client bytes repeat a prefix from an earlier accepted request in the same session, the bytes forwarded over that prefix must identically repeat what was forwarded previously [proxy/internal/gateway/prefix_monitor.go:12-15]().

The `prefixMonitor` struct (`proxy/internal/gateway/prefix_monitor.go`) acts as an observe-only runtime tripwire that tracks session anchors and classifies divergences [proxy/internal/gateway/prefix_monitor.go:45-53]() without blocking or modifying live traffic [proxy/internal/gateway/prefix_monitor.go:41-42]().

### Divergence Classification
When an inbound request diverges from its session anchors, `prefixMonitor.observe()` classifies the cause into distinct categories [proxy/internal/gateway/prefix_monitor.go:64-70]():
- `client`: The client's own input bytes changed (edit, rewind, compaction). Logged at `DEBUG` [proxy/internal/gateway/prefix_monitor.go:20-21]().
- `caveman`: Client bytes are unchanged, but forwarded bytes differ or a breakpoint was dropped. Flagged as a Caveman bug and logged at `ERROR` [proxy/internal/gateway/prefix_monitor.go:22-25]().
- `stream_switch`: A PAYG request without MCP recovery streamed after compression, forcing a raw upstream fallback [proxy/internal/gateway/prefix_monitor.go:26-29]().
- `lever_freeze`: The session harm tripwire froze the tool-schema strip, triggering a one-time catalog rollover [proxy/internal/gateway/prefix_monitor.go:30-32]().
- `raw_retry`: The provider rejected a transformed request and accepted original raw bytes [proxy/internal/gateway/prefix_monitor.go:33-40]().

**Diagram: Natural Language Space to Code Entity Space — Prefix Invariant Monitoring**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InboundAgentRequest"] --> B["CachePrefixInvariantCheck"]
        B --> C["SessionAnchorMatching"]
        C --> D["DriftOrBustClassification"]
    end

    subgraph "CodeEntitySpace"
        E["proxy/internal/gateway/server.go:Server"] -- "Calls" --> F["proxy/internal/gateway/prefix_monitor.go:prefixMonitor"]
        F --> G["prefixMonitor.observe()"]
        G --> H["proxy/internal/gateway/cache_prefix_invariant_test.go:assertCachedPrefixPreserved()"]
    end

    A -.-> E
    D -.-> H
```
Sources:
- `proxy/internal/gateway/prefix_monitor.go:45-53`()
- `proxy/internal/gateway/cache_prefix_invariant_test.go:22-43`()

---

## 2. `store/prefix_cache` & First-Write-Wins Storage

To ensure cross-turn cache stability, replacement bytes emitted by the proxy are durably indexed in SQLite (`proxy/internal/store/prefix_cache.go`). 

### Core Methods
- `LookupReplacement(scope string, original []byte) ([]byte, string, bool)`: Queries the replacement cache for a given original block hash and scope [proxy/internal/store/prefix_cache.go:38](). If a hit occurs, it touches `last_used_at` asynchronously to support LRU eviction [proxy/internal/store/prefix_cache.go:44-54](). Misses or read errors return `ok=false` to fail open, causing the gateway to forward original client bytes [proxy/internal/store/prefix_cache.go:36-37]().
- `RememberReplacement(scope string, original, replacement []byte, handle string) ([]byte, error)`: Implements first-write-wins storage [proxy/internal/store/prefix_cache.go:59](). If concurrent requests attempt to store replacements for the same block hash, the initial entry is preserved and returned [proxy/internal/store/prefix_cache.go:61-62]().

### Bounded Storage & Eviction
The replacement store enforces a soft ceiling via `prefixCacheMaxEntries` (100,000 text entries) [proxy/internal/store/prefix_cache.go:23] and `prefixCachePixelMaxEntries` (4,096 pixel entries) [proxy/internal/store/prefix_cache.go:32]. Eviction runs periodically via `evictPrefixReplacements()` to purge least-recently-used rows while preserving raw pins [proxy/internal/store/prefix_cache.go:127-148]().

Sources:
- `proxy/internal/store/prefix_cache.go:38-89`()
- `proxy/internal/store/prefix_cache.go:127-148`()

---

## 3. Raw Pins & Live-Zone Compression Guards

When upstream providers reject transformed request bodies, the proxy falls back to raw transmission. 

### Tool Schema Annotation Stripping
The proxy supports optional tool schema annotation stripping (`proxy/internal/gateway/toolschema_strip.go`) to condense documentation-only keywords ($schema, title, examples, deprecated) from serialized tool catalogs [proxy/internal/gateway/toolschema_strip.go:11-18](). 
- Governed by `toolSchemaStripAllowed()` which verifies operator flags, compressor capabilities, and session ledger freeze registries [proxy/internal/gateway/toolschema_strip.go:46-48]().
- Uses `toolSchemaStripVersion` (`v1`) as a scope suffix so that toggling the lever triggers a controlled epoch rollover rather than a silent prefix break [proxy/internal/gateway/toolschema_strip.go:26-27]().

### Pixel Mode & Visual Compression
For vision-compatible models, text segments can be rendered into PNG images via `pixelRequest()` (`proxy/internal/gateway/pixel.go`) to achieve structural token compression [proxy/internal/gateway/pixel.go:20-22](). The decider guarantees that once a message is rendered into a specific image payload across turns, it is re-sent identically to protect prompt prefix caches [proxy/internal/gateway/pixel.go:161-165]().

Sources:
- `proxy/internal/gateway/toolschema_strip.go:11-48`()
- `proxy/internal/gateway/pixel.go:20-30`()

---

## 4. Cache Warm Policy & Tables

To prevent prompt cache entries from expiring during agent idle periods (e.g., waiting for human input or subagents), the proxy implements an predictive prompt-cache warming subsystem (`proxy/internal/gateway/cache_warm.go`).

### Optimal Stopping & Warm Planning
- **Predictive Warming**: Rather than firing static heartbeats, `cache_warm_table.go` analyzes measured return-time distributions across stream classes (main vs. subagent, tool call vs. turn end, 5m vs. 1h TTL) [proxy/internal/gateway/cache_warm.go:33-36]().
- **Zero Output Replay**: Warms replay the exact historical request payload with `max_tokens: 0`, refreshing the provider cache while incurring zero output token costs [proxy/internal/gateway/cache_warm.go:27-31]().
- **Fail-Closed Execution**: Unknown lifetimes, unpriced models, or unsupported upstream origins (non-Anthropic) bypass warming entirely [proxy/internal/gateway/cache_warm.go:38-40]().

**Diagram: Natural Language Space to Code Entity Space — Cache Warming & Upstream Replay**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentPauseDetection"] --> B["ReturnTimeDistributionAnalysis"]
        B --> C["OptimalStoppingPlan"]
        C --> D["ZeroTokenRefreshReplay"]
    end

    subgraph "CodeEntitySpace"
        E["proxy/internal/gateway/cache_warm.go:cacheWarmer"] -- "Schedules" --> F["cacheWarmer.begin()"]
        F --> G["cacheWarmer.table.plan()"]
        G --> H["cacheWarmer.send()"]
        H --> I["proxy/internal/gateway/cache_warm_test.go:warmTransport"]
    end

    A -.-> E
    D -.-> I
```
Sources:
- `proxy/internal/gateway/cache_warm.go:27-53`()
- `proxy/internal/gateway/cache_warm_table_test.go`()

---

# Page: Proxy Runtime, Config & Standalone Mode

# Proxy Runtime, Config & Standalone Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/configuration.md](docs/technical/configuration.md)
- [packages/subagent-tax/lib/sink.mjs](packages/subagent-tax/lib/sink.mjs)
- [packages/subagent-tax/tests/sink.test.mjs](packages/subagent-tax/tests/sink.test.mjs)
- [proxy/cmd/caveman-proxy/main.go](proxy/cmd/caveman-proxy/main.go)
- [proxy/cmd/caveman-proxy/proxylog_test.go](proxy/cmd/caveman-proxy/proxylog_test.go)
- [proxy/internal/cloudlink/warm.go](proxy/internal/cloudlink/warm.go)
- [proxy/internal/cloudlink/warm_test.go](proxy/internal/cloudlink/warm_test.go)
- [proxy/internal/config/config.go](proxy/internal/config/config.go)
- [proxy/internal/config/config_test.go](proxy/internal/config/config_test.go)
- [proxy/internal/identity/identity.go](proxy/internal/identity/identity.go)
- [proxy/internal/identity/identity_test.go](proxy/internal/identity/identity_test.go)
- [proxy/internal/identity/tls_test.go](proxy/internal/identity/tls_test.go)
- [proxy/internal/middleware/acceptance_test.go](proxy/internal/middleware/acceptance_test.go)
- [proxy/internal/middleware/hardening_test.go](proxy/internal/middleware/hardening_test.go)
- [proxy/internal/middleware/http.go](proxy/internal/middleware/http.go)
- [proxy/internal/middleware/metrics.go](proxy/internal/middleware/metrics.go)
- [proxy/internal/middleware/postgres_test.go](proxy/internal/middleware/postgres_test.go)
- [proxy/internal/middleware/recovery.go](proxy/internal/middleware/recovery.go)
- [proxy/internal/middleware/runtime.go](proxy/internal/middleware/runtime.go)
- [proxy/internal/middleware/runtime_test.go](proxy/internal/middleware/runtime_test.go)
- [proxy/internal/nativeruntime/drop_log_test.go](proxy/internal/nativeruntime/drop_log_test.go)
- [proxy/internal/nativeruntime/hook_budget_test.go](proxy/internal/nativeruntime/hook_budget_test.go)
- [proxy/internal/nativeruntime/mask_elidable_test.go](proxy/internal/nativeruntime/mask_elidable_test.go)
- [proxy/internal/nativeruntime/mask_recoverability_test.go](proxy/internal/nativeruntime/mask_recoverability_test.go)
- [proxy/internal/nativeruntime/runtime.go](proxy/internal/nativeruntime/runtime.go)
- [proxy/internal/nativeruntime/runtime_test.go](proxy/internal/nativeruntime/runtime_test.go)
- [proxy/internal/nativeruntime/server_common.go](proxy/internal/nativeruntime/server_common.go)
- [proxy/internal/nativeruntime/server_test.go](proxy/internal/nativeruntime/server_test.go)
- [proxy/internal/repointel/index.go](proxy/internal/repointel/index.go)
- [proxy/internal/repointel/index_test.go](proxy/internal/repointel/index_test.go)
- [proxy/internal/repointel/symbols_nocgo.go](proxy/internal/repointel/symbols_nocgo.go)
- [proxy/internal/standalone/standalone.go](proxy/internal/standalone/standalone.go)
- [proxy/internal/standalone/standalone_test.go](proxy/internal/standalone/standalone_test.go)
- [proxy/internal/store/middleware.go](proxy/internal/store/middleware.go)
- [proxy/internal/store/middleware_postgres.go](proxy/internal/store/middleware_postgres.go)
- [proxy/internal/store/middleware_test.go](proxy/internal/store/middleware_test.go)
- [proxy/providers/openaicompat/openaicompat.go](proxy/providers/openaicompat/openaicompat.go)
- [proxy/providers/openaicompat/openaicompat_test.go](proxy/providers/openaicompat/openaicompat_test.go)
- [proxy/providers/openaicompat/wire_dialect_test.go](proxy/providers/openaicompat/wire_dialect_test.go)
- [proxy/providers/openaicompat/wire_dialect_zones_test.go](proxy/providers/openaicompat/wire_dialect_zones_test.go)
- [shared/platform/redact/payload.go](shared/platform/redact/payload.go)
- [shared/platform/redact/payload_test.go](shared/platform/redact/payload_test.go)
- [shared/platform/redact/redact.go](shared/platform/redact/redact.go)
- [shared/platform/redact/redact_test.go](shared/platform/redact/redact_test.go)
- [shared/platform/redact/url_error_test.go](shared/platform/redact/url_error_test.go)

</details>



## Purpose & Scope

This section covers the technical architecture of `caveman-proxy` (`cmd/caveman-proxy`), its standalone gateway coordination (`internal/standalone`), configuration loading and environment precedence (`config.go`), state management (`runstate`, `securehome`), native hook execution and session tracking (`nativehook`, `nativeruntime`), identity and middleware hardening, and repository intelligence indexing (`repointel`). 

---

## 1. Main Binary & Subcommands (`caveman-proxy`)

The standalone byte-safe proxy binary is orchestrated by `cmd/caveman-proxy/main.go`. When launched via `caveman start`, it initializes structured logging with sensitive attribute redaction (`redact.SlogReplaceAttr`), resolves the state directory, and dispatches subcommands [proxy/cmd/caveman-proxy/main.go:61-104]:

| Subcommand | Description |
|---|---|
| `serve` | Serves the proxy lifecycle on `127.0.0.1:8787` (default) [proxy/cmd/caveman-proxy/main.go:8-9] |
| `stats` | Prints local spend summary JSON; supports `--recent N` for newest rows [proxy/cmd/caveman-proxy/main.go:10] |
| `trial` | Analyzes, reports, and exports local trial data [proxy/cmd/caveman-proxy/main.go:11] |
| `usage` | Imports, links, refreshes, or unlinks local usage data [proxy/cmd/caveman-proxy/main.go:12] |
| `learn` | Scans, reports, applies, and simulates the local setup profiler [proxy/cmd/caveman-proxy/main.go:13-16] |
| `status` | Prints a single JSON document on `stdout` with diagnostics routed to `stderr` [proxy/cmd/caveman-proxy/main.go:81-85] |
| `native-hook` | Bridges native host agent hooks (`nativehook.Run`) with stdin payload constraints [proxy/cmd/caveman-proxy/main.go:108-128] |

The binary enforces a strict payload limit (`nativeHookMaxPayloadBytes = 2 * 1024 * 1024`) when reading hook bridge payloads from `os.Stdin` [proxy/cmd/caveman-proxy/main.go:106-128].

Sources: `proxy/cmd/caveman-proxy/main.go:1-208`

---

## 2. Standalone Mode & Gateway Lifecycle (`internal/standalone`)

The `standalone` package wires the byte-safe proxy gateway into a single-operator, BYOK (Bring Your Own Key), zero-cloud-dependency architecture [proxy/internal/standalone/standalone.go:1-6]. It injects three primary runtime seams:

1. **`standalone.Auth`**: A static authenticator enforcing shared-secret validation (`CAVEMAN_AUTH_TOKEN`) using constant-time comparisons (`subtle.ConstantTimeCompare`) [proxy/internal/standalone/standalone.go:50-111].
2. **`standalone.Creds`**: A credential resolver prioritizing inbound provider bearer tokens (such as Claude Pro/Max OAuth tokens) before falling back to operator environment variables or AWS default chains (`awscreds.Provider`) [proxy/internal/standalone/standalone.go:133-146].
3. **SSRF-Guarded HTTP Client**: An outbound transport enforcing strict Server-Side Request Forgery protections on upstream proxy targets.

```mermaid
title: Standalone Proxy Request Pipeline & Authentication Flow
graph TD
    Client["HTTP Client / Coding Agent"] -->|Request + x-cave-api-key| ProxyMain["cmd/caveman-proxy/main.go"]
    ProxyMain -->|ServeHTTP| AuthCheck["standalone.Auth.Authenticate"]
    
    AuthCheck -->|Token Validated| CredsResolve["standalone.Creds.Resolve"]
    AuthCheck -->|Token Rejected| Err401["HTTP 401 Unauthorized"]
    
    CredsResolve -->|Extract Provider Key| UpstreamTransport["SSRF-Guarded RoundTrip"]
    UpstreamTransport -->|Forward Transformed Body| LLMProvider["Upstream LLM Provider"]
    
    subgraph "Code Entity Space"
    ProxyMain
    AuthCheck
    CredsResolve
    UpstreamTransport
    end
    
    subgraph "Natural Language Space"
    Client
    LLMProvider
    end
```
Sources: `proxy/cmd/caveman-proxy/main.go:1-208`, `proxy/internal/standalone/standalone.go:1-156`

---

## 3. Configuration & Environment Variables (`config.go`)

The proxy configuration file (`caveman.yaml`) is parsed and validated by `proxy/internal/config/config.go` [proxy/internal/config/config.go:1-24]. 

### Configuration Structure

```yaml
label: local
mode: record
listen: 127.0.0.1:8787
optimizers: {}
subscription_compress: false
toolschema_strip: false
breakpoint_plan: frontier
providers: {}
compat: {}
upstream_proxy: env
ca_bundle: ""
```
[docs/technical/configuration.md:83-95]

### Validation Rules and Security Hardening

- **Non-Loopback Binds**: If `listen` specifies a non-loopback address (`0.0.0.0`, `[::]`, or an external interface), `config.Load` **refuses to start** unless `CAVEMAN_AUTH_TOKEN` is explicitly provided in the environment [proxy/internal/config/config_test.go:68-87].
- **Auth Token Format**: `CAVEMAN_AUTH_TOKEN` must be at least 16 characters long and contain no whitespace or control characters [docs/technical/configuration.md:128]. An `auth_token:` key placed inside `caveman.yaml` is treated as a startup error rather than a stored credential [proxy/internal/config/config.go:44-57].
- **Proxy Modes**: Accepted internal operating modes include `record`, `recommend`, `shadow`, `canary`, `active`, `compress`, and `pixel`. Unknown values fail closed to `record` [docs/technical/configuration.md:113-114].

### Environment Override Mapping

| Environment Variable | Target Configuration Field |
|---|---|
| `CAVEMAN_CONFIG` | Path to `caveman.yaml` [docs/technical/configuration.md:125] |
| `CAVEMAN_HOME` | State directory (`~/.caveman`) [docs/technical/configuration.md:126] |
| `CAVEMAN_LISTEN` | Listen address override [docs/technical/configuration.md:127] |
| `CAVEMAN_AUTH_TOKEN` | Inbound shared secret [docs/technical/configuration.md:128] |
| `CAVEMAN_MODE` | Runtime proxy mode override [docs/technical/configuration.md:129] |
| `CAVE_UPSTREAM_PROXY` | Outbound proxy URL or `env`/`off` [docs/technical/configuration.md:130] |
| `CAVE_CA_BUNDLE` | Additional PEM roots for TLS inspection [docs/technical/configuration.md:131] |

Sources: `proxy/internal/config/config.go:1-128`, `docs/technical/configuration.md:73-140`, `proxy/internal/config/config_test.go:68-138`

---

## 4. Native Runtime, Hook Budgets & Session State (`nativeruntime`)

Package `nativeruntime` manages deterministic local-agent session state, elision rules, and SQLite Content-Addressed Recovery (`ccr.Store`) integration [proxy/internal/nativeruntime/runtime.go:1-4].

### Hook Budgets and Concurrency Hardening

To prevent agent tool loops from hanging when SQLite databases experience write contention (e.g., stale background processes holding exclusive locks), operations execute within strict hook time budgets (`hookDeadline = 250ms`) [proxy/internal/nativeruntime/hook_budget_test.go:24-90]:

```go
// TestHandleReturnsBeforeStoreBusyTimeoutUnderHeldWriteLock verifies that 
// database lock contention yields a fail-open error at the deadline rather 
// than waiting out the store's 5s busy timeout.
```
[proxy/internal/nativeruntime/hook_budget_test.go:68-90]

```mermaid
title: Native Runtime Event Handling & Hook Budget Guard
graph TD
    HostAgent["Native Host Agent / Tool"] -->|JSON Event payload| RuntimeHandle["nativeruntime.Runtime.Handle"]
    RuntimeHandle -->|Context with 250ms Deadline| StoreAccess["ccr.Store Write / Read"]
    
    StoreAccess -->|Lock Acquired within Budget| SuccessDecision["Return Allow / Observe / Mask"]
    StoreAccess -->|SQLite Busy Timeout Exceeded| FailOpenDrop["Log dropLog & Fail-Open (Allow)"]
    
    subgraph "Code Entity Space"
    RuntimeHandle
    StoreAccess
    FailOpenDrop
    end
    
    subgraph "Natural Language Space"
    HostAgent
    SuccessDecision
    end
```
Sources: `proxy/internal/nativeruntime/runtime.go:1-189`, `proxy/internal/nativeruntime/hook_budget_test.go:1-160`

---

## 5. Identity & Middleware Hardening

Package `identity` (`proxy/internal/identity/identity.go`) resolves callers strictly from their authenticated credentials rather than trusting client-supplied namespaces or framework run identifiers [proxy/internal/middleware/runtime.go:33-37].

### Middleware Initialization and Retry Backoff

When initializing persistence layers in multi-replica or concurrent environments, `initStore` handles database migration race conditions (`store.ErrMiddlewareConflict`) using exponential jittered backoff [proxy/internal/middleware/runtime.go:96-117]:

```go
// initStore retries middleware migrations up toinitRetryBudget (60s) 
// when concurrent replicas contend for schema locks.
```
[proxy/internal/middleware/runtime.go:96-117]

Sources: `proxy/internal/middleware/runtime.go:1-117`

---

## 6. Repository Intelligence & Indexing (`repointel`)

Package `repointel` builds deterministic workspace maps (`repointel.Map`) containing package layouts, symbol definitions, test relationships, and git history metadata [proxy/internal/repointel/index_test.go:25-88].

### Security and Exclusion Heuristics

- **Sensitive Data Denylist**: Sensitive files such as `.env` and credential files are strictly omitted from the generated intelligence maps [proxy/internal/repointel/index_test.go:41-77].
- **Dependency Isolation**: Installed dependency trees (`node_modules`, python virtual environments, conda/pixi prefixes) are excluded using marker files (`pyvenv.cfg`, `conda-meta`) rather than brittle directory name matching [proxy/internal/repointel/index_test.go:123-155].
- **GitIgnore Integration**: File walkers respect `.gitignore` rules prior to executing AST symbol parsing [proxy/internal/repointel/index_test.go:157-174].

Sources: `proxy/internal/repointel/index.go`, `proxy/internal/repointel/index_test.go:1-174`

---

# Page: Stats, Store & Learn Detectors

# Stats, Store & Learn Detectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/cmd/caveman-proxy/learn_wire.go](proxy/cmd/caveman-proxy/learn_wire.go)
- [proxy/cmd/caveman-proxy/stats.go](proxy/cmd/caveman-proxy/stats.go)
- [proxy/cmd/caveman-proxy/stats_test.go](proxy/cmd/caveman-proxy/stats_test.go)
- [proxy/internal/standalone/golden_rows_test.go](proxy/internal/standalone/golden_rows_test.go)
- [proxy/internal/store/agent_roots_test.go](proxy/internal/store/agent_roots_test.go)
- [proxy/internal/store/cache_components.go](proxy/internal/store/cache_components.go)
- [proxy/internal/store/cache_components_test.go](proxy/internal/store/cache_components_test.go)
- [proxy/internal/store/config_scan.go](proxy/internal/store/config_scan.go)
- [proxy/internal/store/detect_cache_hygiene.go](proxy/internal/store/detect_cache_hygiene.go)
- [proxy/internal/store/detect_cache_hygiene_test.go](proxy/internal/store/detect_cache_hygiene_test.go)
- [proxy/internal/store/detect_config_trend.go](proxy/internal/store/detect_config_trend.go)
- [proxy/internal/store/detect_config_trend_test.go](proxy/internal/store/detect_config_trend_test.go)
- [proxy/internal/store/detect_outcomes.go](proxy/internal/store/detect_outcomes.go)
- [proxy/internal/store/detect_outcomes_test.go](proxy/internal/store/detect_outcomes_test.go)
- [proxy/internal/store/detect_procedures.go](proxy/internal/store/detect_procedures.go)
- [proxy/internal/store/detect_procedures_test.go](proxy/internal/store/detect_procedures_test.go)
- [proxy/internal/store/detect_subagent_spend.go](proxy/internal/store/detect_subagent_spend.go)
- [proxy/internal/store/detect_subagent_spend_test.go](proxy/internal/store/detect_subagent_spend_test.go)
- [proxy/internal/store/detect_tool_portfolio.go](proxy/internal/store/detect_tool_portfolio.go)
- [proxy/internal/store/learn.go](proxy/internal/store/learn.go)
- [proxy/internal/store/learn_attribution.go](proxy/internal/store/learn_attribution.go)
- [proxy/internal/store/learn_attribution_test.go](proxy/internal/store/learn_attribution_test.go)
- [proxy/internal/store/learn_digest.go](proxy/internal/store/learn_digest.go)
- [proxy/internal/store/learn_digest_test.go](proxy/internal/store/learn_digest_test.go)
- [proxy/internal/store/learn_experiment.go](proxy/internal/store/learn_experiment.go)
- [proxy/internal/store/learn_experiment_test.go](proxy/internal/store/learn_experiment_test.go)
- [proxy/internal/store/learn_outcomes.go](proxy/internal/store/learn_outcomes.go)
- [proxy/internal/store/learn_portfolio.go](proxy/internal/store/learn_portfolio.go)
- [proxy/internal/store/learn_pricing.go](proxy/internal/store/learn_pricing.go)
- [proxy/internal/store/learn_pricing_test.go](proxy/internal/store/learn_pricing_test.go)
- [proxy/internal/store/learn_reconcile.go](proxy/internal/store/learn_reconcile.go)
- [proxy/internal/store/learn_reconcile_test.go](proxy/internal/store/learn_reconcile_test.go)
- [proxy/internal/store/learn_types.go](proxy/internal/store/learn_types.go)
- [proxy/internal/store/learn_v2_p0_test.go](proxy/internal/store/learn_v2_p0_test.go)
- [proxy/internal/store/recurring.go](proxy/internal/store/recurring.go)
- [proxy/internal/store/recurring_test.go](proxy/internal/store/recurring_test.go)
- [proxy/internal/store/report.go](proxy/internal/store/report.go)
- [proxy/internal/store/report_chart_test.go](proxy/internal/store/report_chart_test.go)
- [proxy/internal/store/session_source.go](proxy/internal/store/session_source.go)
- [proxy/internal/store/source_claude.go](proxy/internal/store/source_claude.go)
- [proxy/internal/store/source_claude_test.go](proxy/internal/store/source_claude_test.go)
- [proxy/internal/store/source_pi.go](proxy/internal/store/source_pi.go)
- [proxy/internal/store/source_pi_test.go](proxy/internal/store/source_pi_test.go)
- [proxy/internal/store/stats.go](proxy/internal/store/stats.go)
- [proxy/internal/store/stats_report.go](proxy/internal/store/stats_report.go)
- [proxy/internal/store/stats_report_test.go](proxy/internal/store/stats_report_test.go)
- [proxy/internal/store/stats_test.go](proxy/internal/store/stats_test.go)
- [proxy/internal/store/store.go](proxy/internal/store/store.go)
- [proxy/internal/store/trial_feature_test.go](proxy/internal/store/trial_feature_test.go)
- [proxy/internal/store/usage_import.go](proxy/internal/store/usage_import.go)

</details>



The `proxy/internal/store` package implements Caveman's local accounting, SQLite telemetry sink, multi-agent transcript ingestion (Claude Code, Pi, Codex, Gemini, OpenCode), and the setup profiler ("Learn Detectors"). It acts as the analytics engine for standalone proxy runs, computing the "Cave Score", detecting token sinks (cache churn, config tax, subagent spend, procedures), and providing local-to-cloud digests (`caveman.learn.digest.v1`).

Sources: `[proxy/internal/store/store.go:1-6]()`, `[proxy/internal/store/learn.go:25-29]()`

---

## 1. SQLite Stats & Accounting Store

The local proxy state is persisted in a pure-Go SQLite database (`modernc.org/sqlite`) stored under `~/.caveman/`. The `Store` struct acts as a gateway `TelemetrySink`, persisting request telemetry, usage events, trial runs, configuration snapshots, and prefix replacement LRU cache state.

```go
type Store struct {
	db               *sql.DB
	logger           *slog.Logger
	persistent       bool
	middlewareWriter chan struct{}
	prefixWrites     atomic.Int64
}
```

### Database Schema Overview
The database initializes multiple core tables upon creation:
* `requests`: Records every proxied LLM request with granular token counts, latency, caching metadata (`cache_read_input_tokens`, `cache_creation_input_tokens`), pricing catalogs, and cost attribution.
* `usage_events`: Aggregated usage events by source kind, path, and event ID (`UNIQUE(source_kind, event_id)`).
* `quota_snapshots`: Tracks provider rate limit windows and consumption percentage.
* `trial_runs` & `trial_payloads` & `trial_results`: Captures isolated test runs and optimization trials.
* `learnings`: Durable knowledge entries stored with confidence tiers and sink hashes.
* `config_snapshots` & `config_snapshot_history`: Historical captures of local agent configuration files (e.g., `CLAUDE.md`).
* `prefix_replacements`: Content-addressed prefix replacement LRU store (`original_sha256`, `replacement`, `last_used_at`).

Sources: `[proxy/internal/store/store.go:34-239]()`

---

## 2. Multi-Agent Session Sources

To compute token sinks without requiring live proxy interception, Caveman parses historical transcripts from various AI coding agents. The subsystem defines a unified `sessionSource` interface that decouples transcript formats from detector logic.

```go
type sessionSource interface {
	id() string
	discover(deadline *behaviorDeadline) ([]sessionRef, bool)
	scanSession(ref sessionRef, since time.Time, emit func(turnEvent), deadline *behaviorDeadline) bool
}
```

### Ingestion Pipeline Data Flow
Transcripts are discovered via filesystem walks, filtered by date (`since`) or repository, and scanned line-by-line to emit normalized `turnEvent` structs.

```mermaid
graph TD
    A["Discovery"] --> B["source.discover()"]
    B --> C["Walk Transcript Dirs"]
    C --> D["sessionRef Files"]
    D --> E["source.scanSession()"]
    E --> F["JSONL Stream Parser"]
    F --> G["Normalize Usage & Tools"]
    G --> H["Emit turnEvent"]
    H --> I["sessionEventConsumer"]
    I --> J["behaviorScan & Detectors"]

    subgraph "Supported Sources"
    K["claudeSessionSource"]
    L["piSessionSource"]
    M["codexSessionSource"]
    N["geminiSessionSource"]
    O["opencodeSessionSource"]
    end
```
Sources: `[proxy/internal/store/session_source.go:18-74]`, `[proxy/internal/store/source_claude.go:14-43]`, `[proxy/internal/store/source_pi.go:14-33]`, `[proxy/internal/store/learn_portfolio.go:43-52]()`

* **Claude Code (`claudeSessionSource`)**: Discovers project session trees under `~/.claude/projects/`, parsing JSONL records, disjoint billing usage (`input_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`), and structured tool usage.
* **Pi (`piSessionSource`)**: Resolves session trees via `PI_CODING_AGENT_DIR` or `~/.pi/agent/sessions/`, extracting working directories from system message sections and matching assistant tool calls with subsequent `toolResult` entries.

Sources: `[proxy/internal/store/source_claude.go:14-94]`, `[proxy/internal/store/source_pi.go:14-127]()`

---

## 3. Learn Subsystem & Detectors

The `BuildLearnPlan` function serves as the entry point for local setup profiling. It scans local configuration files (the "config tax") and real session history, computing a **Cave Score** (starting at 100 with capped penalties) and a ranked list of token sinks.

```go
func (s *Store) BuildLearnPlan(cwd string, sources []string, sinceExpr string) (LearnPlan, error) {
	return s.BuildLearnPlanWithRetro(cwd, sources, sinceExpr, RetroOptions{})
}
```

### Key Detectors
1. **Config Tax Detector (`scanConfig`)**: Measures local files like `CLAUDE.md`, `AGENTS.md`, plugin lists, hook counts, and MCP scopes that load into context every turn. It resolves agent roots respecting environment overrides (`CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `PI_CODING_AGENT_DIR`, `XDG_DATA_HOME`).
2. **Cache Hygiene Detector (`cacheChurnSink`)**: Tracks cache invalidations, cold resumes, and tool changes (`tools_changed`) across session turns. Identifies sessions suffering from excessive cache churn (`cacheChurnSpikeTokens`).
3. **Subagent Spend & Procedures**: Evaluates task spawns, repetition fingerprints (`recurringMiner`), and procedural workflows across historical sessions.

Sources: `[proxy/internal/store/learn.go:30-82, 154-190]`, `[proxy/internal/store/config_scan.go:30-168]`, `[proxy/internal/store/detect_cache_hygiene.go:107-174]()`

---

## 4. Digests, Reports & Attribution

To bridge local insights with cloud analytics without leaking sensitive code or file paths, the store exports privacy-safe digests (`caveman.learn.digest.v1`).

```go
type LearnDigest struct {
	Schema           string                 `json:"schema"`
	Basis            string                 `json:"basis"`
	Window           LearnWindow            `json:"window"`
	CaveScore        int                    `json:"cave_score"`
	SessionsScanned  int                    `json:"sessions_scanned"`
	SessionsBySource map[string]int         `json:"sessions_by_source,omitempty"`
	Sinks            []LearnDigestSink      `json:"sinks"`
	Confirmed        []LearnDigestConfirmed `json:"confirmed,omitempty"`
	SpendUSD                 float64               `json:"spend_usd,omitempty"`
	SpendCurrency            string                `json:"spend_currency,omitempty"`
	SpendComponents          []LearnSpendComponent `json:"spend_components,omitempty"`
	SpendModels              []LearnSpendModel     `json:"spend_models,omitempty"`
	CatalogVersion           string                `json:"catalog_version,omitempty"`
	EffectiveInputUSDPerMTok float64               `json:"effective_input_usd_per_mtok,omitempty"`
	EffectiveInputMultiplier float64               `json:"effective_input_multiplier,omitempty"`
	Contains                 []string              `json:"contains"`
	Excludes                 []string              `json:"excludes"`
	Caveats                  []string              `json:"caveats"`
}
```

### Digest Rules and Sidecars
* **Allowlist Enforcement**: `BuildLearnDigest` strips locators (`rel_path`, line numbers, content hashes), evidence maps (file paths, hook names, tool signatures), repository names, and session text. Only sink identities, practice IDs, magnitudes, model-level spend, and attribution rungs are retained.
* **Sidecars (`WriteLearnSidecars`)**: Persists machine-readable JSON snapshots and dated history files under `~/.caveman/reports/` for local diffing, alongside HTML report generation (`WriteLearnHTML`).

Sources: `[proxy/internal/store/report.go:31-96]`, `[proxy/internal/store/learn_digest.go:10-114]()`

---

## 5. Natural Language Space to Code Entity Space Bridges

The following diagrams bridge high-level domain concepts to their exact code implementations in `proxy/internal/store`.

### Bridge Diagram 1: Local Setup Profiling & Learn Plan Construction

```mermaid
graph TD
    NL1["User CLI Command: caveman learn"] --> Code1["Store.BuildLearnPlan()"]
    
    subgraph "Configuration Scanning"
    NL2["Config Tax & CLAUDE.md Size"] --> Code2["scanConfig()"]
    NL3["Agent Root Resolution"] --> Code3["claudeRoot() / piRoots()"]
    end

    subgraph "Behavioral Scanning"
    NL4["Transcript Session Ingestion"] --> Code4["sessionSource interface"]
    NL5["Claude Transcripts"] --> Code5["claudeSessionSource.scanSession()"]
    NL6["Pi Transcripts"] --> Code6["piSessionSource.scanSession()"]
    end

    subgraph "Detector & Scoring Engine"
    NL7["Cache Churn Analysis"] --> Code7["cacheChurnSink()"]
    NL8["Cave Score Calculation"] --> Code8["behaviorScan struct"]
    end

    Code1 --> Code2
    Code2 --> Code3
    Code1 --> Code4
    Code4 --> Code5
    Code4 --> Code6
    Code1 --> Code7
    Code1 --> Code8
```
Sources: `[proxy/internal/store/learn.go:154-190]`, `[proxy/internal/store/config_scan.go:62-168]`, `[proxy/internal/store/session_source.go:18-24]`, `[proxy/internal/store/detect_cache_hygiene.go:107-174]()`

### Bridge Diagram 2: Telemetry Storage and Privacy-Safe Digest Export

```mermaid
graph TD
    NL9["Proxied LLM Traffic"] --> Code9["Store TelemetrySink"]
    
    subgraph "SQLite Persistence Layer"
    NL10["Request Accounting"] --> Code10["requests table"]
    NL11["Usage & Quotas"] --> Code11["usage_events & quota_snapshots tables"]
    NL12["Prefix Caching"] --> Code12["prefix_replacements LRU table"]
    end

    subgraph "Cloud Export Bridge"
    NL13["Privacy-Safe Digest Generation"] --> Code13["BuildLearnDigest()"]
    NL14["Sidecar Report Writing"] --> Code14["WriteLearnSidecars()"]
    end

    Code9 --> Code10
    Code9 --> Code11
    Code9 --> Code12
    Code10 --> Code13
    Code13 --> Code14
```
Sources: `[proxy/internal/store/store.go:34-239]`, `[proxy/internal/store/report.go:38-78]`, `[proxy/internal/store/learn_digest.go:107-114]()`

---

# Page: CLI & Agent Wrapping

# CLI & Agent Wrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/CLAUDE.md](browse/CLAUDE.md)
- [packages/cli/CLAUDE.md](packages/cli/CLAUDE.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/config-home.ts](packages/cli/src/modules/config-home.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/agent.runtime.mjs](packages/cli/tests/agent.runtime.mjs)
- [packages/cli/tests/capability-config.runtime.mjs](packages/cli/tests/capability-config.runtime.mjs)
- [packages/cli/tests/config-home.runtime.mjs](packages/cli/tests/config-home.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/login-private.runtime.mjs](packages/cli/tests/login-private.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/wrap-weekly-refresh.runtime.mjs](packages/cli/tests/wrap-weekly-refresh.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)

</details>



The `@caveman-ai/cli` package is the central orchestration hub for the Caveman ecosystem. It provides the `caveman` (and `cave` alias) command-line interface for managing agent wrapping, structural compression, token analytics, module systems, and cross-platform binary distribution.

As a parent page, this document provides a high-level overview of the CLI subsystem. For deep technical details, implementation specifics, and edge-case behavior, refer to the child pages:
- **7.1** [Command Surface & Module System](#7.1) — index.ts command groups (`think`, `remember`, `execute`, `inspect`, `cloud`), modules/registry.ts module definitions (`output`, `input`, `waste-fixes`, `routing`, `scripts`, `browse`), `apply.ts` planning and wiring, `doctor`/`status`/`stop`.
- **7.2** [Wrapping & Native Enablement of Agents](#7.2) — `caveman wrap` for Claude, Codex, Qwen, Kilo, Opencode, Pi, and Hermes: environment and config injection, proxy-fetch, subscription recovery, provider logins, and onboarding flows.
- **7.3** [caveman learn — Token Sink Analysis](#7.3) — The learn subsystem: `learn-autopilot.ts`, `learn-trends`/`learn-tui`, `native-hook-fast`, consent-gated fixes, Cave Score, and savings reporting.
- **7.4** [Binary Distribution & Releases](#7.4) — `BINARY_RELEASE`/`BLOCKS_RELEASE` pins, `release.generated.mjs` launchers, signed checksums, `zig cc` cross-compilation, and container image release flows.

---

## 7.1 Command Surface & Module System

The CLI command router is anchored in `packages/cli/src/index.ts`, which parses command-line arguments and delegates execution to specialized modules [packages/cli/src/index.ts:1-169](). The module system (`packages/cli/src/modules/registry.ts`) defines functional capabilities such as `output`, `input`, `waste-fixes`, `routing`, `scripts`, and `browse` [packages/cli/src/index.ts:81-81](). 

Module state is managed globally and applied transactionally via `packages/cli/src/modules/apply.ts`, which computes change plans and wires capabilities into target AI coding agents without clobbering user configurations [packages/cli/src/modules/apply.ts:1-113]().

For detailed information on command groups, the module registry, capability configuration resolution, planning, and diagnostics (`doctor`, `status`, `stop`), see [Command Surface & Module System](#7.1).

**Sources:** [packages/cli/src/index.ts:1-169](), [packages/cli/src/modules/apply.ts:1-113](), [packages/cli/src/modules/registry.ts:1-85]()

---

## 7.2 Wrapping & Native Enablement of Agents

The `caveman wrap` command and agent enablement subcommands (`caveman enable <agent>`) intercept AI coding agent execution to route LLM requests through the local proxy or managed gateway [packages/cli/src/index.ts:126-140](). Agents are defined in the compiled profile registry (`PROFILES`) which dictates their injection strategy (`env`, `config-file`, or `config-env-content`) [packages/cli/src/index.ts:40-40](), [packages/cli/src/index.ts:118-118]().

**Diagram: Natural Language to Code Entity Space - Wrapping Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_CMD["User Types: caveman wrap claude"]
        CONFIG_CMD["User Types: caveman setup --yes"]
    end

    subgraph "CodeEntitySpace"
        INDEX["packages/cli/src/index.ts:main()"]
        PROFILES_REG["packages/cli/src/agents.generated.ts:PROFILES"]
        GATEWAY_RESOLVE["packages/cli/src/index.ts:gatewayURL()"]
        OVERLAY_BUILDER["packages/cli/src/index.ts:overlayBuilders"]
        SPAWN_EXEC["node:child_process:spawn()"]
    end

    CLI_CMD --> INDEX
    CONFIG_CMD --> INDEX
    INDEX --> PROFILES_REG
    INDEX --> GATEWAY_RESOLVE
    GATEWAY_RESOLVE --> OVERLAY_BUILDER
    OVERLAY_BUILDER --> SPAWN_EXEC
```
Sources: [packages/cli/src/index.ts:40-140](), [packages/cli/src/agents.generated.ts:1-50]()

For complete documentation on agent profiles (`claude`, `codex`, `qwen`, `kilo`, `opencode`, `pi`, `hermes`), environment injection, credential handling, and device authentication flows, see [Wrapping & Native Enablement of Agents](#7.2).

**Sources:** [packages/cli/src/index.ts:40-140](), [packages/cli/src/agents.generated.ts:1-50]()

---

## 7.3 caveman learn — Token Sink Analysis

The `caveman learn` subsystem audits agent session logs and proxy metrics to calculate token wastage, measure compression efficiency (the "Cave Score"), and suggest optimizations [packages/cli/src/index.ts:41-41](). Powered by `learn-autopilot.ts`, `learn-trends.ts`, and proxy store detectors, it provides consent-gated fixes for recurring token sinks [packages/cli/src/index.ts:41-74]().

For a full breakdown of the autopilot loop, terminal user interface (`learn-tui`), native fast hooks (`native-hook-fast`), and porcelain output metrics, see [caveman learn — Token Sink Analysis](#7.3).

**Sources:** [packages/cli/src/index.ts:41-74](), [packages/cli/src/learn-autopilot.ts:1-50]()

---

## 7.4 Binary Distribution & Releases

To keep `@caveman-ai/cli` lightweight as a pure Node.js package while leveraging high-performance engines, Caveman uses a "wedge installer" architecture. Binaries such as `caveman-proxy`, `caveman-engine`, and `caveman-mcp` are fetched on-demand, validated against signed Ed25519 checksums, and executed via native wrappers [packages/cli/src/index.ts:43-46]().

**Diagram: Natural Language to Code Entity Space - Wedge Binary Verification**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        INSTALL_TRIGGER["User Runs: caveman on --all or setup"]
        RELEASE_PROBE["Wedge Launcher Invocation"]
    end

    subgraph "CodeEntitySpace"
        BIN_GEN["packages/cli/src/binaries.generated.ts:BINARY_RELEASE"]
        PUB_KEY["packages/cli/src/binaries.generated.ts:BINARY_SIGNING_PUBKEY"]
        INDEX_FILE["packages/cli/src/modules/index-file.ts:ensureModuleBinaries()"]
        CRYPTO_VERIFY["node:crypto:verify()"]
        PORTABLE_SPAWN["packages/cli/src/portable-command.ts:portableInvocation()"]
    end

    INSTALL_TRIGGER --> INDEX_FILE
    RELEASE_PROBE --> INDEX_FILE
    BIN_GEN --> INDEX_FILE
    PUB_KEY --> CRYPTO_VERIFY
    INDEX_FILE --> CRYPTO_VERIFY
    CRYPTO_VERIFY -->|"Valid Signature"| PORTABLE_SPAWN
```
Sources: [packages/cli/src/index.ts:43-46](), [packages/cli/src/modules/index-file.ts:1-50](), [packages/cli/src/binaries.generated.ts:1-4]()

For details on `BINARY_RELEASE` version pins, `zig cc` cross-compilation pipelines, container images, and npm/PyPI distribution workflows, see [Binary Distribution & Releases](#7.4).

**Sources:** [packages/cli/src/index.ts:43-46](), [packages/cli/src/modules/index-file.ts:1-50](), [packages/cli/src/binaries.generated.ts:1-4]()

---

# Page: Command Surface & Module System

# Command Surface & Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/CLAUDE.md](browse/CLAUDE.md)
- [packages/cli/CLAUDE.md](packages/cli/CLAUDE.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/config-home.ts](packages/cli/src/modules/config-home.ts)
- [packages/cli/src/modules/doctor.ts](packages/cli/src/modules/doctor.ts)
- [packages/cli/src/modules/index-file.ts](packages/cli/src/modules/index-file.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/provider-logins.ts](packages/cli/src/modules/provider-logins.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/src/modules/stop.ts](packages/cli/src/modules/stop.ts)
- [packages/cli/src/stats-cli.ts](packages/cli/src/stats-cli.ts)
- [packages/cli/tests/_modules.mjs](packages/cli/tests/_modules.mjs)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/agent.runtime.mjs](packages/cli/tests/agent.runtime.mjs)
- [packages/cli/tests/capability-config.runtime.mjs](packages/cli/tests/capability-config.runtime.mjs)
- [packages/cli/tests/config-home.runtime.mjs](packages/cli/tests/config-home.runtime.mjs)
- [packages/cli/tests/harness-control-api.runtime.mjs](packages/cli/tests/harness-control-api.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/init-base-url.runtime.mjs](packages/cli/tests/init-base-url.runtime.mjs)
- [packages/cli/tests/login-private.runtime.mjs](packages/cli/tests/login-private.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/modules-index.runtime.mjs](packages/cli/tests/modules-index.runtime.mjs)
- [packages/cli/tests/modules-status.runtime.mjs](packages/cli/tests/modules-status.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/provider-logins.runtime.mjs](packages/cli/tests/provider-logins.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/stats.runtime.mjs](packages/cli/tests/stats.runtime.mjs)
- [packages/cli/tests/status.runtime.mjs](packages/cli/tests/status.runtime.mjs)
- [packages/cli/tests/sync.runtime.mjs](packages/cli/tests/sync.runtime.mjs)
- [packages/cli/tests/wrap-restart.runtime.mjs](packages/cli/tests/wrap-restart.runtime.mjs)
- [packages/cli/tests/wrap-weekly-refresh.runtime.mjs](packages/cli/tests/wrap-weekly-refresh.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)
- [proxy/cmd/caveman-proxy/status_test.go](proxy/cmd/caveman-proxy/status_test.go)
- [proxy/internal/runstate/runstate.go](proxy/internal/runstate/runstate.go)
- [proxy/internal/runstate/runstate_test.go](proxy/internal/runstate/runstate_test.go)
- [proxy/internal/store/cache_warm_stats_test.go](proxy/internal/store/cache_warm_stats_test.go)
- [proxy/internal/store/trial_store.go](proxy/internal/store/trial_store.go)

</details>



This page details the implementation of the `@caveman-ai/cli` command surface, module registry, planning engine (`apply.ts`), health diagnostics (`doctor`/`status`), runtime control (`stop`), and capability configuration resolution. The CLI routes natural language workflows and explicit developer commands through a modular capability system that configures code assistants and manages local proxies, memory services, and browser tool wrappers.

---

## 1. Command Router & Functional Command Groups

The primary entry point for the CLI is `packages/cli/src/index.ts`, which parses command-line arguments, boots the execution environment, and dispatches commands into functional groups: **think**, **remember**, **execute**, **inspect**, and **cloud**.

### Command Group Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Think["Configure token compression & skills"]
        NL_Memory["Durable BM25 storage & retrieval"]
        NL_Exec["Run agent or wrap command with proxy"]
        NL_Inspect["Health check, status grid, doctor"]
        NL_Cloud["Authentication, billing, cloud routing"]
    end

    subgraph "Code Entity Space"
        Index["packages/cli/src/index.ts"]
        Registry["packages/cli/src/modules/registry.ts"]
        Apply["packages/cli/src/modules/apply.ts"]
        Doctor["packages/cli/src/modules/doctor.ts"]
        Cloud["packages/cli/src/modules/cloud.ts"]
        Stop["packages/cli/src/modules/stop.ts"]
    end

    NL_Think -->|"config/mode toggles"| Index
    NL_Memory -->|"mcp/cavemem bindings"| Index
    NL_Exec -->|"caveman wrap / enable"| Apply
    NL_Inspect -->|"caveman status / doctor"| Doctor
    NL_Cloud -->|"caveman login / cloudMe"| Cloud

    Index --> Registry
    Apply --> Stop
    Doctor --> Apply

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [packages/cli/src/index.ts:1-140](), [packages/cli/src/modules/apply.ts:1-114](), [packages/cli/src/modules/registry.ts:1-120]()*

The router classifies verbs into specific modules or subsystems:
- **Think Group**: Controls prompt style compression, structured token optimization, and record modes [packages/modules-apply.runtime.mjs:68]().
- **Remember Group**: Interacts with durable memory backends (`cavemem`) and MCP recovery services.
- **Execute Group**: Implements `caveman wrap`, `caveman enable`, and active module management (`caveman on`/`caveman off`) via `packages/cli/src/modules/apply.ts`.
- **Inspect Group**: Houses `caveman status` [packages/cli/tests/modules-status.runtime.mjs:11](), `caveman doctor` [packages/cli/tests/modules-status.runtime.mjs:63](), and metric collection.
- **Cloud Group**: Handles device auth flows, billing checks (`billingCommand`), and routing configuration (`cloudMe`, `routingStatus`) via `packages/cli/src/modules/cloud.ts`.

---

## 2. Module Definitions & Registry

Module definitions are centralized in `packages/cli/src/modules/registry.ts`. Caveman defines six foundational modules that can be turned on or off independently or via setup bundles.

### Core Modules Catalog

| Module ID | Description | Associated Binaries & Resources |
| :--- | :--- | :--- |
| `output` | Reduces agent output verbosity | `caveman-proxy`, `caveman-mcp` |
| `input` | Compresses incoming prompt inputs and schemas | `caveman-proxy`, `caveman-engine`, `caveman-mcp`, `cavemem`, `caveman-shrink` |
| `waste-fixes` | Intercepts noisy tool execution and applies error/diff shrinking | `caveman-proxy` |
| `routing` | Dynamic cloud model routing via `caveman-auto` | Cloud API connection |
| `scripts` | Installs shell hooks and automated maintenance scripts | `caveman-blocks` |
| `browse` | Compressed browser tools for web navigation and CDP extraction | `caveman-browse` |

*Sources: [packages/cli/src/modules/registry.ts:1-90](), [packages/cli/tests/modules-apply.runtime.mjs:17]()*

Module states are stored in `$CAVEMAN_HOME/cloud.json` as `modules.<id>` boolean flags. If absent, the registry default applies or treats the module as disabled if required owner capabilities are missing [packages/cli/src/modules/apply.ts:1-9]().

---

## 3. Planning & Wiring Engine (`apply.ts`)

The planning and wiring lifecycle is managed by `packages/cli/src/modules/apply.ts`. It computes configuration deltas, resolves binary dependencies, and coordinates agent hook installation without mutating external files until explicitly confirmed.

### Plan and Wire Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User runs: caveman on --all or caveman setup --yes"]
        ReviewPlan["Review plan lines (CREATE, DOWNLOAD, RUN)"]
    end

    subgraph "Code Entity Space"
        ApplyMod["packages/cli/src/modules/apply.ts : applyModules()"]
        PlanMod["packages/cli/src/modules/apply.ts : planModules()"]
        HostInterface["packages/cli/src/modules/apply.ts : ModuleHost"]
        IndexFile["packages/cli/src/modules/index-file.ts : ensureModuleBinaries()"]
        AgentWire["packages/cli/src/modules/apply.ts : wireAgent()"]
    end

    UserAction --> PlanMod
    PlanMod --> HostInterface
    HostInterface --> PlanLines["Generate ModulePlan struct"]
    PlanLines --> ReviewPlan
    ReviewPlan -->|"Confirmed / --yes"| ApplyMod
    ApplyMod --> IndexFile
    ApplyMod --> AgentWire

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [packages/cli/src/modules/apply.ts:1-114](), [packages/cli/src/modules/index-file.ts:1-50]()*

### Key Interfaces and Functions

- `ModulePlan`: Contains `selection` (record of active modules), `agents`, and an array of `PlanLine` items (`CREATE`, `UPDATE`, `DOWNLOAD`, `RUN`) [packages/cli/src/modules/apply.ts:20-25]().
- `ModuleHost`: Defines the runtime abstraction boundary injected into the module engine by `index.ts`. It provides methods like `readConfig()`, `mutateConfig()`, `installBinaries()`, `wireAgent()`, and `localRuntimes()` [packages/cli/src/modules/apply.ts:38-113]().
- **Dry-Run & Confirmation**: Executing `caveman on --all --dry-run` invokes `planModules()` and prints planned actions without writing to disk or triggering downloads [packages/cli/tests/modules-apply.runtime.mjs:9-30](). Without `--yes` or an active TTY, unconfirmed runs exit with an error code [packages/cli/tests/modules-apply.runtime.mjs:32-43]().

---

## 4. System Health & Lifecycle (`doctor`, `status`, `stop`)

System diagnostics and runtime lifecycle commands ensure that modules remain healthy and active runtimes can be gracefully managed.

### Status Matrix (`status.ts`)
`caveman status` renders a grid intersecting active modules against detected coding agents (`claude`, `codex`, etc.), complete with state badges (`wired`, `not wired`, `n/a`, or `degraded`) [packages/cli/tests/modules-status.runtime.mjs:11-48](). If binaries are missing or configurations drift, the status report points to appropriate remediation steps (e.g., `caveman setup --install`) [packages/cli/tests/modules-status.runtime.mjs:50-61]().

### Diagnostics (`doctor.ts`)
`caveman doctor` validates individual agent profiles, hook trust status (such as Codex `/hooks` approval requirements), and background runtime liveness. If a runtime daemon is stopped or dead (e.g., after a system reboot), doctor flags the degradation and provides the exact recovery command (`caveman doctor <agent> --fix` or restarting the proxy) [packages/cli/tests/modules-status.runtime.mjs:63-145]().

### Runtime Shutdown (`stop.ts`)
`caveman stop` invokes `endRuntimes()` or `stopRuntime()` to safely terminate active `caveman-proxy` instances, clear process locks in `$CAVEMAN_HOME/run/`, and release listening ports [packages/cli/src/index.ts:83]().

---

## 5. Module Index & Capability Configuration Resolution

Modules depend on signed remote manifests and local lockfiles to guarantee supply-chain integrity.

### Signed Index & Lockfiles (`index-file.ts`)
Binary modules (such as `caveman-blocks`, `caveman-browse`, and `caveman-shrink`) are fetched according to a signed release catalog (`modules.json`) verified via detached cryptographic signatures (`checksums.txt.keysig`) [packages/cli/tests/modules-index.runtime.mjs:3-36]()/. Successful downloads generate a persistent lockfile at `$CAVEMAN_HOME/modules.lock.json` with SHA-256 digests for each installed binary [packages/cli/tests/modules-index.runtime.mjs:68-88]().

### Capability Configuration Hierarchy
Capabilities are resolved through a multi-tier hierarchy:
1. Hardcoded defaults in registry specifications.
2. Global configuration settings (`$CAVEMAN_HOME/cloud.json`) [packages/cli/src/modules/apply.ts:3-9]().
3. Project-scoped local configuration overrides.
4. Environment variable overrides (`CAVEMAN_*`).

Functions in `apply.ts` query these tiers via `capability(key)`, returning the resolved value, its exact configuration source, and an indicator of any validation issues [packages/cli/src/modules/apply.ts:37]().

---

Sources:
- [packages/cli/src/index.ts]()
- [packages/cli/src/modules/apply.ts]()
- [packages/cli/src/modules/registry.ts]()
- [packages/cli/src/modules/status.ts]()
- [packages/cli/src/modules/doctor.ts]()
- [packages/cli/src/modules/stop.ts]()
- [packages/cli/src/modules/index-file.ts]()
- [packages/cli/src/modules/cloud.ts]()
- [packages/cli/tests/modules-apply.runtime.mjs]()
- [packages/cli/tests/modules-status.runtime.mjs]()
- [packages/cli/tests/modules-index.runtime.mjs]()

---

# Page: Wrapping & Native Enablement of Agents

# Wrapping & Native Enablement of Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-doc-links.mjs](.github/scripts/check-doc-links.mjs)
- [docs/technical/agent-wrapping.md](docs/technical/agent-wrapping.md)
- [docs/technical/provider-compatibility-audit.md](docs/technical/provider-compatibility-audit.md)
- [engine/compressors/toon_decode.go](engine/compressors/toon_decode.go)
- [packages/cli/TERMINAL_UX.md](packages/cli/TERMINAL_UX.md)
- [packages/cli/scripts/gen-device-auth.mjs](packages/cli/scripts/gen-device-auth.mjs)
- [packages/cli/src/device-auth.generated.ts](packages/cli/src/device-auth.generated.ts)
- [packages/cli/src/provider-routing.ts](packages/cli/src/provider-routing.ts)
- [packages/cli/src/proxy-fetch.ts](packages/cli/src/proxy-fetch.ts)
- [packages/cli/tests/_cli.mjs](packages/cli/tests/_cli.mjs)
- [packages/cli/tests/agent-binary-probe.runtime.mjs](packages/cli/tests/agent-binary-probe.runtime.mjs)
- [packages/cli/tests/agent-config-home.runtime.mjs](packages/cli/tests/agent-config-home.runtime.mjs)
- [packages/cli/tests/binary-cold-empty.runtime.mjs](packages/cli/tests/binary-cold-empty.runtime.mjs)
- [packages/cli/tests/binary-cold-quickstart.runtime.mjs](packages/cli/tests/binary-cold-quickstart.runtime.mjs)
- [packages/cli/tests/claude-profiles.runtime.mjs](packages/cli/tests/claude-profiles.runtime.mjs)
- [packages/cli/tests/codex-home.runtime.mjs](packages/cli/tests/codex-home.runtime.mjs)
- [packages/cli/tests/codex-mcp-environment.runtime.mjs](packages/cli/tests/codex-mcp-environment.runtime.mjs)
- [packages/cli/tests/compress.runtime.mjs](packages/cli/tests/compress.runtime.mjs)
- [packages/cli/tests/credentials.runtime.mjs](packages/cli/tests/credentials.runtime.mjs)
- [packages/cli/tests/fixtures/sanitize-host-env.mjs](packages/cli/tests/fixtures/sanitize-host-env.mjs)
- [packages/cli/tests/harness/stub-agent.mjs](packages/cli/tests/harness/stub-agent.mjs)
- [packages/cli/tests/hermes-direct.runtime.mjs](packages/cli/tests/hermes-direct.runtime.mjs)
- [packages/cli/tests/hermes-home.runtime.mjs](packages/cli/tests/hermes-home.runtime.mjs)
- [packages/cli/tests/kilo-wrap.runtime.mjs](packages/cli/tests/kilo-wrap.runtime.mjs)
- [packages/cli/tests/login-device-flow.runtime.mjs](packages/cli/tests/login-device-flow.runtime.mjs)
- [packages/cli/tests/mcp-surface.runtime.mjs](packages/cli/tests/mcp-surface.runtime.mjs)
- [packages/cli/tests/pi-enable.runtime.mjs](packages/cli/tests/pi-enable.runtime.mjs)
- [packages/cli/tests/pi-wrap.runtime.mjs](packages/cli/tests/pi-wrap.runtime.mjs)
- [packages/cli/tests/provider-routing.runtime.mjs](packages/cli/tests/provider-routing.runtime.mjs)
- [packages/cli/tests/proxy-fetch.runtime.mjs](packages/cli/tests/proxy-fetch.runtime.mjs)
- [packages/cli/tests/qwen-wrap.runtime.mjs](packages/cli/tests/qwen-wrap.runtime.mjs)
- [packages/cli/tests/registry-gates.runtime.mjs](packages/cli/tests/registry-gates.runtime.mjs)
- [packages/cli/tests/skills-add.runtime.mjs](packages/cli/tests/skills-add.runtime.mjs)
- [packages/cli/tests/subscription-recovery.runtime.mjs](packages/cli/tests/subscription-recovery.runtime.mjs)
- [packages/cli/tests/telemetry.runtime.mjs](packages/cli/tests/telemetry.runtime.mjs)
- [packages/cli/tests/update.runtime.mjs](packages/cli/tests/update.runtime.mjs)
- [proxy/internal/nativehook/config_mode_test.go](proxy/internal/nativehook/config_mode_test.go)
- [proxy/internal/nativehook/hook.go](proxy/internal/nativehook/hook.go)
- [proxy/internal/nativehook/hook_unix_test.go](proxy/internal/nativehook/hook_unix_test.go)
- [scripts/probe-native-codex-recovery.mjs](scripts/probe-native-codex-recovery.mjs)
- [tests/test_no_router_internals.js](tests/test_no_router_internals.js)

</details>



## Purpose and Scope
This page details the technical architecture of `caveman wrap` and its native agent enablement systems across supported coding agents (Claude Code, Codex, Qwen Code, Kilo Code, OpenCode, Pi, Hermes, and Aider) [docs/technical/agent-wrapping.md:1-21](). Caveman does not replace host coding agents; instead, it intercepts their execution environment, injects proxy routes, configures credential boundaries, establishes recovery tools (MCP), and manages native extensions [docs/technical/agent-wrapping.md:3-6]().

---

## 1. Environment & Config Injection Architecture

When an agent is invoked via `caveman wrap <agent>` or shortcut commands (`caveman claude`, `caveman qwen`, etc.), the CLI runtime queries compiled agent profiles from `PROFILES` [packages/cli/tests/qwen-wrap.runtime.mjs:12-14]() and computes an isolated environment payload using `buildWrapEnv` [packages/cli/tests/qwen-wrap.runtime.mjs:13]().

Depending on the agent's profile definition [docs/technical/agent-wrapping.md:10-21](), injection takes one of several forms:
- **Environment Overlays**: Rewriting base URLs (`ANTHROPIC_BASE_URL`, `OPENAI_BASE_URL`) or injecting API keys (`CAVE_API_KEY`) [packages/cli/tests/credentials.runtime.mjs:138-158]().
- **File-based Config Splice**: Deep-merging settings into agent configuration files (e.g., OpenCode config content [packages/cli/tests/credentials.runtime.mjs:151-153](), Qwen system settings path overlays [packages/cli/tests/qwen-wrap.runtime.mjs:60-65]()).
- **System Settings Overlays**: Pointing agent runtimes to temporary JSON settings files containing managed provider protocols [packages/cli/tests/qwen-wrap.runtime.mjs:77-93]().

```mermaid
graph TD
    subcode["CLI Command Space"]
    CLI["index.ts"] -->|invocation| Wrap["buildWrapEnv()"]
    Wrap -->|lookup| Profiles["PROFILES (agents.generated.ts)"]
    
    subgraph Target["Injection Targets"]
    Profiles -->|Env Vars| Env["ANTHROPIC_BASE_URL / CAVE_API_KEY"]
    Profiles -->|Settings Overlay| QwenFile["QWEN_CODE_SYSTEM_SETTINGS_PATH"]
    Profiles -->|Config JSON| OpenCodeCfg["OPENCODE_CONFIG_CONTENT"]
    end

    Env --> Host["Spawn Host Agent Process"]
    QwenFile --> Host
    OpenCodeCfg --> Host

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
Sources: [docs/technical/agent-wrapping.md:1-21](), [packages/cli/tests/qwen-wrap.runtime.mjs:12-65](), [packages/cli/tests/credentials.runtime.mjs:138-160]()

---

## 2. Proxy-Fetch & Transport Layer Interception

Wrapped agents have their native upstream endpoints redirected to the local Caveman proxy gateway (`CAVE_GATEWAY_URL`). The interception engine validates protocol compatibility, ensuring headers and endpoints match expected wire schemas.

The validation routine inspects incoming request URLs against known protocol constraints [packages/cli/src/provider-routing.ts:13-26]():
- Strips trailing slashes safely in linear time via `trimTrailingSlashes()` [packages/cli/src/provider-routing.ts:40-45]().
- Validates URL structure, rejecting unauthorized query strings, credentials, or unsafe file traversal characters (`..`, `\\`) [packages/cli/src/provider-routing.ts:17-24]().
- Maps Anthropic Messages, OpenAI Chat/Responses, and Google Generative AI endpoints to local gateway mounts [packages/cli/src/provider-routing.ts:77-112]().

```mermaid
graph TD
    subcode["Transport Interception Space"]
    HostAgent["Agent HTTP Client"] -->|Request| Gateway["CAVE_GATEWAY_URL"]
    Gateway --> Check["endpoint() validation"]
    Check -->|Valid| Router["verifiedProviderRoute()"]
    Check -->|Invalid| Reject["Refuse & Fallback"]
    
    Router -->|Anthropic| AnthropicRoute["/anthropic/v1/messages"]
    Router -->|OpenAI| OpenAIRoute["/openai/v1/chat/completions"]
    Router -->|Compat Mount| CompatRoute["/compat/:provider"]

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
Sources: [packages/cli/src/provider-routing.ts:13-112](), [packages/cli/tests/provider-routing.runtime.mjs:27-60]()

---

## 3. Provider Logins, Routing & Subscription Recovery

Provider routing logic ensures that credentials belonging to one provider or tenant are never leaked to an alternate endpoint [packages/cli/src/provider-routing.ts:1-4](). 

### Subscription Route Verification
For authenticated subscription features (such as OpenAI Codex via ChatGPT backend APIs), `verifiedChatGPTSubscriptionRoute` guarantees strict origin and path matching before routing traffic through the gateway [packages/cli/src/provider-routing.ts:61-71](). 

```mermaid
graph TD
    subcode["Subscription Routing Space"]
    Req["Incoming API Request"] --> CheckSub["verifiedChatGPTSubscriptionRoute()"]
    CheckSub --> MatchAPI{api === 'openai-codex-responses'}
    MatchAPI -->|Yes| MatchProvider{provider === 'openai-codex'}
    MatchProvider -->|Yes| MatchOrigin["Verify backend-api origin"]
    MatchOrigin -->|Exact Match| RouteGateway["Route via CAVE_GATEWAY_URL"]
    MatchAPI -->|No| Fallback["Refuse Route"]
    MatchProvider -->|No| Fallback

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
Sources: [packages/cli/src/provider-routing.ts:61-71](), [packages/cli/tests/provider-routing.runtime.mjs:17-25]()

---

## 4. Credentials, Device Auth & Onboarding Flows

Wrapped sessions obtain authorization tokens either from environment overrides or from the durable credential store located under `CAVEMAN_HOME` (e.g., `cloud.json` and `credentials`) [packages/cli/tests/credentials.runtime.mjs:19-27]().

### Credential Isolation Rules
- **Hosted vs Local Gateways**: When connecting to the hosted gateway (`https://gateway.caveman.cloud`), the managed `CAVE_API_KEY` extracted from the secure token store is injected into all managed agents [packages/cli/tests/credentials.runtime.mjs:101-144]().
- **Local Isolation**: When running against a local gateway (`http://127.0.0.1:8787`), hosted gateway keys are withheld from agents, preserving user-owned upstream credentials (e.g., `ANTHROPIC_AUTH_TOKEN` or `OPENAI_API_KEY`) [packages/cli/tests/credentials.runtime.mjs:145-148]().

```mermaid
graph TD
    subcode["Credential Management Space"]
    Store["CAVEMAN_HOME/credentials"] --> Load["Load Credential Payload"]
    Load --> CheckGW{Gateway Type?}
    
    CheckGW -->|Hosted Gateway| InjectHosted["Inject CAVE_API_KEY to Agent Env"]
    CheckGW -->|Local Gateway| PreserveLocal["Preserve Upstream API Keys"]
    
    InjectHosted --> AgentProc["Spawn Agent with Validated Auth"]
    PreserveLocal --> AgentProc

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
Sources: [packages/cli/tests/credentials.runtime.mjs:101-148]()

---

## 5. Host Agent Wrappers

Each host agent integration implements distinct configuration mechanisms:

- **Qwen Code**: Reads system settings from `QWEN_CODE_SYSTEM_SETTINGS_PATH` (or platform enterprise defaults), deep-merges OpenAI-compatible routes into a temporary overlay file, and isolates enterprise policies without mutating user settings files [docs/technical/agent-wrapping.md:62-79](), [packages/cli/tests/qwen-wrap.runtime.mjs:60-99]().
- **Kilo Code**: Injects inline configuration via environment variables [docs/technical/agent-wrapping.md:16](), restricting active providers to the injected `caveman` provider while failing over to direct execution if enterprise configurations take precedence [docs/technical/agent-wrapping.md:51-60]().
- **Pi**: Installs a native extension (`caveman-native.js`) under the agent configuration directory and stamps native hook execution environments [packages/cli/tests/pi-enable.runtime.mjs:79-102](), [packages/cli/tests/pi-wrap.runtime.mjs:73-94]().
- **Codex / Claude**: Configure environment variables and register recovery MCP servers with environment filters restricting leaked API secrets [packages/codex-mcp-environment.runtime.mjs:54-75]().

Sources: [docs/technical/agent-wrapping.md:7-79](), [packages/cli/tests/qwen-wrap.runtime.mjs:60-99](), [packages/cli/tests/pi-enable.runtime.mjs:79-102](), [packages/cli/tests/codex-mcp-environment.runtime.mjs:54-75]()

---

# Page: caveman learn — Token Sink Analysis

# caveman learn — Token Sink Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/learn.md](docs/technical/learn.md)
- [packages/cli/src/learn-autopilot.ts](packages/cli/src/learn-autopilot.ts)
- [packages/cli/src/learn-trends.ts](packages/cli/src/learn-trends.ts)
- [packages/cli/src/learn-tui.ts](packages/cli/src/learn-tui.ts)
- [packages/cli/src/native-hook-fast.ts](packages/cli/src/native-hook-fast.ts)
- [packages/cli/tests/learn-autopilot.runtime.mjs](packages/cli/tests/learn-autopilot.runtime.mjs)
- [packages/cli/tests/learn-porcelain.runtime.mjs](packages/cli/tests/learn-porcelain.runtime.mjs)
- [packages/cli/tests/learn-savings.runtime.mjs](packages/cli/tests/learn-savings.runtime.mjs)
- [packages/cli/tests/learn-trends.runtime.mjs](packages/cli/tests/learn-trends.runtime.mjs)
- [packages/cli/tests/learn-tui.runtime.mjs](packages/cli/tests/learn-tui.runtime.mjs)
- [packages/cli/tests/learn-v2.runtime.mjs](packages/cli/tests/learn-v2.runtime.mjs)
- [packages/cli/tests/learn-wire.runtime.mjs](packages/cli/tests/learn-wire.runtime.mjs)
- [proxy/cmd/caveman-proxy/learn_wire_test.go](proxy/cmd/caveman-proxy/learn_wire_test.go)
- [proxy/internal/store/detect_cache_hygiene.go](proxy/internal/store/detect_cache_hygiene.go)
- [proxy/internal/store/detect_cache_hygiene_test.go](proxy/internal/store/detect_cache_hygiene_test.go)
- [proxy/internal/store/detect_config_trend.go](proxy/internal/store/detect_config_trend.go)
- [proxy/internal/store/detect_config_trend_test.go](proxy/internal/store/detect_config_trend_test.go)
- [proxy/internal/store/detect_memory_health.go](proxy/internal/store/detect_memory_health.go)
- [proxy/internal/store/detect_memory_health_test.go](proxy/internal/store/detect_memory_health_test.go)
- [proxy/internal/store/detect_outcomes.go](proxy/internal/store/detect_outcomes.go)
- [proxy/internal/store/detect_outcomes_test.go](proxy/internal/store/detect_outcomes_test.go)
- [proxy/internal/store/detect_procedures.go](proxy/internal/store/detect_procedures.go)
- [proxy/internal/store/detect_procedures_test.go](proxy/internal/store/detect_procedures_test.go)
- [proxy/internal/store/detect_subagent_spend.go](proxy/internal/store/detect_subagent_spend.go)
- [proxy/internal/store/detect_subagent_spend_test.go](proxy/internal/store/detect_subagent_spend_test.go)
- [proxy/internal/store/detect_tool_portfolio.go](proxy/internal/store/detect_tool_portfolio.go)
- [proxy/internal/store/learn.go](proxy/internal/store/learn.go)
- [proxy/internal/store/learn_trends.go](proxy/internal/store/learn_trends.go)
- [proxy/internal/store/learn_trends_test.go](proxy/internal/store/learn_trends_test.go)
- [proxy/internal/store/learn_v2_p0_test.go](proxy/internal/store/learn_v2_p0_test.go)
- [proxy/internal/store/session_source.go](proxy/internal/store/session_source.go)
- [proxy/internal/store/source_claude.go](proxy/internal/store/source_claude.go)
- [proxy/internal/store/source_claude_test.go](proxy/internal/store/source_claude_test.go)

</details>



## Purpose and Scope

`caveman learn` is a local setup profiler and token sink analysis subsystem. It ingests local agent configuration files and historical session transcripts to compute a **Cave Score** (Setup Score from 0 to 100), identify major token sinks ranked by daily-equivalent consumption rate, and suggest safe or behavioral remediations. All analysis executes locally with zero telemetry egress.

Sources: `[docs/technical/learn.md:1-20](), [proxy/internal/store/learn.go:25-30]()`

---

## 1. Architecture & Data Flow

The learn subsystem bridges raw filesystem configs and provider session transcripts into structured JSON plans (`caveman.learn.v1`) and terminal/HTML reports. Session sources (`claudeSessionSource`, etc.) parse transcript `.jsonl` files line-by-line, emitting provider-agnostic `turnEvent` structs. These feed detector functions that accumulate behavioral metrics, cache churn statistics, and memory health violations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Config["Local Configs (CLAUDE.md, AGENTS.md)"]
        Transcripts["Session Transcripts (~/.claude/projects/**/*.jsonl)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SourceClaude["claoudSessionSource.scanSession() [proxy/internal/store/source_claude.go:45-94]()"]
        SessionConsumer["sessionEventConsumer.consume() [proxy/internal/store/session_source.go:120-212]()"]
        StorePlan["Store.BuildLearnPlan() [proxy/internal/store/learn.go:154-170]()"]
        CacheDetector["cacheChurnSink() [proxy/internal/store/detect_cache_hygiene.go:107-174]()"]
        MemoryDoctor["memoryHealthSinks() [proxy/internal/store/detect_memory_health.go:62-113]()"]
        Autopilot["maybeSpawnAutopilot() [packages/cli/src/learn-autopilot.ts:1-174]()"]
    end

    Config --> StorePlan
    Transcripts --> SourceClaude
    SourceClaude --> SessionConsumer
    SessionConsumer --> CacheDetector
    SessionConsumer --> MemoryDoctor
    CacheDetector --> StorePlan
    MemoryDoctor --> StorePlan
    StorePlan --> Autopilot
```

Sources: `[proxy/internal/store/learn.go:154-170](), [proxy/internal/store/source_claude.go:45-94](), [proxy/internal/store/session_source.go:120-212]()`

---

## 2. The Cave Score & Setup Profiling Engine

The core profiler is implemented in `proxy/internal/store/learn.go`. It establishes a 0-100 score starting from 100 and subtracting penalties capped across key categories: configuration tax (`wConfigTax`), context dumbzones (`wDumbzone`), dead load (`wDeadLoad`), and subagent spend (`wSubagent`).

### Scoring Weights and Caps

| Penalty Category | Weight Constant | Cap Constant | JSON Name |
|---|---|---|---|
| Configuration Tax | `wConfigTax = 50.0` [proxy/internal/store/learn.go:33]() | `capConfigTax = 35` [proxy/internal/store/learn.go:34]() | `config_tax` |
| Context Dumbzone | `wDumbzone = 50.0` [proxy/internal/store/learn.go:35]() | `capDumbzone = 25` [proxy/internal/store/learn.go:36]() | `dumbzone` |
| Dead Load (Unused Skills) | `wDeadLoad = 40.0` [proxy/internal/store/learn.go:37]() | `capDeadLoad = 20` [proxy/internal/store/learn.go:38]() | `dead_load` |
| Subagent Spend | `wSubagent = 20.0` [proxy/internal/store/learn.go:39]() | `capSubagent = 20` [proxy/internal/store/learn.go:40]() | `subagent` |

### Entrypoint Functions

- `Store.BuildLearnPlan(cwd string, sources []string, sinceExpr string)` [proxy/internal/store/learn.go:154-156](): Scans configs and session transcripts without retro pass.
- `Store.BuildLearnPlanWithRetro(...)` [proxy/internal/store/learn.go:160-162](): Extends the plan builder with opt-in retrospective analysis time-boxed by budgets.

Sources: `[proxy/internal/store/learn.go:30-50](), [proxy/internal/store/learn.go:154-162]()`

---

## 3. Proxy Store Detectors

Detectors evaluate specific token consumption anti-patterns, emitting typed `Sink` entries.

### Cache Hygiene Detector (`detect_cache_hygiene.go`)
Analyzes cache creation spikes and hit ratios across turns. `cacheChurnSink` aggregates sessions with high invalidation or cold resume rates.

```mermaid
graph TD
    TurnStream["cacheUsageTurn [proxy/internal/store/detect_cache_hygiene.go:15-27]()"] --> Tracker["cacheHygieneTracker.observe() [proxy/internal/store/detect_cache_hygiene.go:53-67]()"]
    Tracker --> Spikes["cacheHygieneTracker.observation() [proxy/internal/store/detect_cache_hygiene.go:69-100]()"]
    Spikes --> ChurnSink["cacheChurnSink() [proxy/internal/store/detect_cache_hygiene.go:107-174]()"]
```

Sources: `[proxy/internal/store/detect_cache_hygiene.go:15-174]()`

### Memory Health Doctor (`detect_memory_health.go`)
Performs deterministic read-only audits of instruction and memory files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, and auto memory index `MEMORY.md`). Detects truncation thresholds (`memoryIndexLineLimit = 200`, `memoryIndexByteLimit = 25KB`), broken `@path` imports, and stale references.

Sources: `[proxy/internal/store/detect_memory_health.go:12-31](), [proxy/internal/store/detect_memory_health.go:62-113]()`

---

## 4. Learn Autopilot & Hook Integration

`caveman learn` integrates with coding agents via fast native hooks (`packages/cli/src/native-hook-fast.ts`) and a background worker (`packages/cli/src/learn-autopilot.ts`).

### Autopilot Lifecycle
1. **SessionEnd Hook**: Invokes `maybeSpawnAutopilot()` which triggers a detached, low-priority `caveman learn autopilot run` process if the throttle window (`autopilotThrottleMs()`, default 6 hours) has elapsed.
2. **Locking & Security**: Uses atomic file creation (`O_EXCL`) and symlink-resistant directory checks under `$CAVEMAN_HOME/runtime` (`autopilotPaths()`).
3. **SessionStart Nudge**: On subsequent session starts, if a high-impact reducible sink or memory corruption finding is discovered, a single-line advisory nudge is surfaced to the user.

Sources: `[packages/cli/src/learn-autopilot.ts:1-90](), [packages/cli/src/native-hook-fast.ts:1-13]()`

---

## 5. Savings Reporting, Porcelain Output & TUI

The output formatting layer translates internal plans into human-readable console summaries, JSON reports, TUI interfaces, and HTML exports.

- **Cost & Effective Input Multiplier**: `renderLearnPlan` formats provider-counted token spend, unpriced model disclosures, and caching efficiency ratios (`effective_input_multiplier`).
- **Savings Ledger**: Groups verified or inferred token savings by attribution rung (e.g., deterministic re-remeasurement vs interrupted time series) without blending disparate methodologies.
- **TUI & Trends**: `learn-trends.ts` and `learn-tui.ts` provide interactive terminal visualization of token sink progression across ISO weeks.

Sources: `[packages/cli/tests/learn-savings.runtime.mjs:27-51](), [packages/cli/tests/learn-savings.runtime.mjs:142-187]()`

---

# Page: Binary Distribution & Releases

# Binary Distribution & Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-links.yml](.github/workflows/docs-links.yml)
- [.github/workflows/profiles.yml](.github/workflows/profiles.yml)
- [.github/workflows/release-binaries.yml](.github/workflows/release-binaries.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSING.md](LICENSING.md)
- [browse/bin/release.generated.mjs](browse/bin/release.generated.mjs)
- [docs/PACKAGE_RELEASES.md](docs/PACKAGE_RELEASES.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [mcp/bin/release.generated.mjs](mcp/bin/release.generated.mjs)
- [packages/cli/BINARY_RELEASE](packages/cli/BINARY_RELEASE)
- [packages/cli/BLOCKS_RELEASE](packages/cli/BLOCKS_RELEASE)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/gen-modules-index.mjs](packages/cli/scripts/gen-modules-index.mjs)
- [packages/cli/src/binaries.generated.ts](packages/cli/src/binaries.generated.ts)
- [packages/shared/binary-installer/release.generated.mjs](packages/shared/binary-installer/release.generated.mjs)
- [scripts/build-release-binaries.mjs](scripts/build-release-binaries.mjs)
- [scripts/install-local-cli.sh](scripts/install-local-cli.sh)
- [shrink/bin/release.generated.mjs](shrink/bin/release.generated.mjs)
- [tests/installer/release-binaries.test.mjs](tests/installer/release-binaries.test.mjs)
- [tests/installer/windows-source-install.test.mjs](tests/installer/windows-source-install.test.mjs)

</details>



## Purpose and Scope
This document details the binary distribution pipeline, release orchestration, cryptographic signing, cross-compilation infrastructure, module indexing, containerization, and public package publishing flows (npm and PyPI) for the `caveman` codebase.

---

## 1. Binary Pinning and Release Constants (`BINARY_RELEASE` & `BLOCKS_RELEASE`)
The CLI and companion packages depend on pre-compiled Go runtimes and block stores. Instead of building from source during installation, the repository enforces strict version pinning via files such as `packages/cli/BINARY_RELEASE` and `packages/cli/BLOCKS_RELEASE`.

The version pin string (e.g., `bin-v4.1.0`) is parsed by build scripts to download, verify, and bundle matching assets. Generated TypeScript and JavaScript files synchronize these constants across the repository, ensuring that launchers and plug-ins reference identical remote binary versions and signing keys.

```mermaid
graph TD
    A["Binary Release Pin File" ___ packages/cli/BINARY_RELEASE] --> B["Compilation Script" ___ packages/cli/scripts/gen-wedge-installer.mjs]
    B --> C["Generated Binary Constants" ___ packages/cli/src/binaries.generated.ts]
    B --> D["Wedge Launcher Module" ___ packages/shared/binary-installer/release.generated.mjs]
    C --> E["CLI Binary Execution Layer" ___ packages/cli/dist/index.js]
    D --> F["Plug-in Wedge Runtime" ___ browse/bin/release.generated.mjs]

    subgraph "Code Entity Space"
        A
        B
        C
        D
    end
```
*Diagram 1: Binary Pinning Flow from Release Constants to Generated Code Entities.*

Sources: `packages/cli/BINARY_RELEASE:1-1`, `packages/cli/src/binaries.generated.ts:1-5`, `packages/shared/binary-installer/release.generated.mjs:1-5`

---

## 2. Build-Time Generation & `release.generated.mjs` Launchers
Launchers and wedge installers embed configuration parameters generated at build time. The build pipeline executes generation scripts that read the active version pin and the elliptic curve signing public key (`BINARY_SIGNING_PUBKEY`), writing them out to `.mjs` and `.ts` files.

These generated assets define:
- `BINARY_RELEASE`: The target GitHub release tag.
- `BINARY_RELEASE_BASE_DEFAULT`: The base URL for downloads (`https://github.com/JuliusBrussee/caveman/releases/download`).
- `BINARY_SIGNING_PUBKEY`: The PEM-encoded ECDSA public key used to verify release integrity checksum signatures (`checksums.txt.keysig`).

Sources: `packages/cli/src/binaries.generated.ts:1-5`, `packages/shared/binary-installer/release.generated.mjs:1-5`, `browse/bin/release.generated.mjs:1-5`

---

## 3. Cross-Compilation via `zig cc` and Release Build Pipelines
To support multi-architecture targets (`linux`, `darwin`, `windows` across `amd64` and `arm64`) while retaining embedded `cgo` capabilities (such as tree-sitter grammars in the Go compressor), the release workflow utilizes a pinned `zig` toolchain as a drop-in C compiler (`zig cc`).

The build script `scripts/build-release-binaries.mjs` coordinates cross-compilation for 36 distinct binaries across platforms. The GitHub Actions workflow `.github/workflows/release-binaries.yml` provisions a pinned version of Zig (`0.16.0`), verifies its SHA-256 hash, and triggers deterministic binary compilation.

```mermaid
graph TD
    A["GitHub Actions Workflow" ___ .github/workflows/release-binaries.yml] --> B["Pinned Zig Toolchain Setup" ___ zig]
    B --> C["Release Build Script" ___ scripts/build-release-binaries.mjs]
    C --> D["Cross-Compiled Static Binaries" ___ dist/binaries/caveman-proxy]
    C --> E["Engine Binaries" ___ dist/binaries/caveman-engine]
    D --> F["Authenticode / rcodesign Signing" ___ osslsigncode]
    E --> F
    F --> G["Release Checksums Manifest" ___ dist/binaries/checksums.txt]

    subgraph "Code Entity Space"
        A
        C
        D
        E
        G
    end
```
*Diagram 2: Cross-Compilation Pipeline Architecture.*

Sources: `.github/workflows/release-binaries.yml:57-116`, `scripts/build-release-binaries.mjs:1-1`

---

## 4. Signed Checksums & Verification Workflow
Once all target binaries are compiled, `scripts/build-release-binaries.mjs` generates a `checksums.txt` file containing SHA-256 hashes for every artifact. 

During the publish pipeline:
1. Binaries are signed using platform-specific mechanisms (e.g., Windows Authenticode via `osslsigncode` or macOS signing and notarization via `rcodesign`).
2. Checksums are cryptographically signed using the project's private key, yielding `checksums.txt.keysig`.
3. Consumers and CLI installers verify the downloaded binaries against `checksums.txt` and validate the signature against `BINARY_SIGNING_PUBKEY` embedded in `packages/cli/src/binaries.generated.ts:1-5`.

Sources: `.github/workflows/release-binaries.yml:99-160`, `packages/cli/src/binaries.generated.ts:1-5`

---

## 5. Modules Index & Registry Compilation
The CLI architecture relies on dynamically loaded modules governed by capability configurations. The script `packages/cli/scripts/gen-modules-index.mjs` compiles individual module definitions into a unified `modules.json` registry index. This index enables capability resolution, doctor checks, and command routing (`index.ts`) without runtime filesystem discovery overhead.

Sources: `packages/cli/package.json:30-36`, `packages/cli/scripts/gen-modules-index.mjs:1-1`

---

## 6. Container Images (`caveman-proxy`)
The repository packages `caveman-proxy` as an Open Container Initiative (OCI) image using a multi-stage `Dockerfile`. 

- **Build Stage**: Runs on `BUILDPLATFORM` using `golang:1.27.3-alpine`, downloading Go modules and compiling `caveman-proxy` with `CGO_ENABLED=0` to ensure static linking. It utilizes Go build caching and generates third-party license directories via `go-licenses`.
- **Runtime Stage**: Uses a `gcr.io/distroless/static-debian12:nonroot` base image. It contains no shell, package manager, or dynamic libraries, executing directly as UID `65532` (`nonroot`).
- **Configuration**: Exposes port `8787`, sets `CAVEMAN_HOME=/data`, and defines `/data` as a Docker volume.

Sources: `Dockerfile:1-85`, `.github/workflows/release-binaries.yml:1-7`

---

## 7. Package Release Flows for npm and PyPI
Public distribution spans npm and PyPI via isolated GitHub Actions workflows (`release-packages.yml` and `release-binaries.yml`). All publishing jobs utilize OIDC trusted publishing, avoiding stored registry tokens.

As outlined in `docs/PACKAGE_RELEASES.md`, each package lane executes specific validation steps:
- **npm Lane**: Runs `npm ci --ignore-scripts`, full test suites, `npm pack`, freshness smoke imports, `npm audit`, and generates CycloneDX SBOMs.
- **pnpm Workspace Lane**: Builds dependent packages (such as `@caveman-ai/middleware`), rewrites workspace protocols to concrete ranges during packing, and validates consumer integration.
- **PyPI Lane**: Installs hash-pinned requirements (`release-python.txt`), builds wheels and sdists with `--no-isolation`, and executes validation gates in isolated virtual environments before publishing.

```mermaid
graph TD
    A["Release Tag Push" ___ .github/workflows/release-packages.yml] --> B["Validation & Audit Gate" ___ tests/verify_repo.py]
    B --> C["Workspace Build & Pack" ___ pnpm build]
    C --> D["Trusted Publishing OIDC Token Exchange" ___ npm_pypi_registry]
    D --> E["npm Registry Publish" ___ @caveman-ai/cli]
    D --> F["PyPI Registry Publish" ___ caveman-sdk]

    subgraph "Code Entity Space"
        A
        B
        C
    end
```
*Diagram 3: Package Release Verification and Trusted Publishing Flow.*

Sources: `docs/PACKAGE_RELEASES.md:1-105`, `packages/cli/package.json:29-36`

---

# Page: SDKs, Middleware & Integrations

# SDKs, Middleware & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/technical/sdks-and-packages.md](docs/technical/sdks-and-packages.md)
- [packages/middleware/python/caveman_middleware/_versions.py](packages/middleware/python/caveman_middleware/_versions.py)
- [packages/middleware/python/tests/test_versions.py](packages/middleware/python/tests/test_versions.py)
- [packages/middleware/typescript/package.json](packages/middleware/typescript/package.json)
- [packages/middleware/typescript/src/compatibility.ts](packages/middleware/typescript/src/compatibility.ts)
- [packages/middleware/typescript/src/guard.ts](packages/middleware/typescript/src/guard.ts)
- [packages/middleware/typescript/src/langchain-model.ts](packages/middleware/typescript/src/langchain-model.ts)
- [packages/middleware/typescript/src/langchain.ts](packages/middleware/typescript/src/langchain.ts)
- [packages/middleware/typescript/tests/adapters.test.mjs](packages/middleware/typescript/tests/adapters.test.mjs)
- [packages/middleware/typescript/tests/behavior.test.mjs](packages/middleware/typescript/tests/behavior.test.mjs)
- [packages/middleware/typescript/tests/consumer.mjs](packages/middleware/typescript/tests/consumer.mjs)
- [packages/middleware/typescript/tests/versions.test.mjs](packages/middleware/typescript/tests/versions.test.mjs)
- [packages/sdk/python/AGENTS.md](packages/sdk/python/AGENTS.md)
- [packages/sdk/python/CLAUDE.md](packages/sdk/python/CLAUDE.md)
- [packages/sdk/python/README.md](packages/sdk/python/README.md)
- [packages/sdk/python/caveman_cloud/middleware/__init__.py](packages/sdk/python/caveman_cloud/middleware/__init__.py)
- [packages/sdk/python/pyproject.toml](packages/sdk/python/pyproject.toml)
- [packages/sdk/python/tests/test_middleware.py](packages/sdk/python/tests/test_middleware.py)
- [packages/sdk/typescript/AGENTS.md](packages/sdk/typescript/AGENTS.md)
- [packages/sdk/typescript/CLAUDE.md](packages/sdk/typescript/CLAUDE.md)
- [packages/sdk/typescript/README.md](packages/sdk/typescript/README.md)
- [packages/sdk/typescript/src/index.ts](packages/sdk/typescript/src/index.ts)
- [packages/sdk/typescript/src/middleware/index.ts](packages/sdk/typescript/src/middleware/index.ts)

</details>



This parent wiki page provides a high-level overview of developer-facing libraries within the Caveman codebase, encompassing the TypeScript and Python SDKs, framework middleware adapters, shared contracts, and provider catalog components. These packages allow developers to integrate structural compression, token metering, and recovery mechanisms directly into their custom applications and agent runtimes.

For granular technical documentation, implementation specifics, and API references, refer to the respective child pages:
- Caveman SDKs (TypeScript & Python) [docs/README.md:51-52]()
- Framework Middleware Adapters [docs/README.md:34-36]()
- Shared Contracts & Provider Catalog [docs/README.md:51-52]()

---

## 8.1 Caveman SDKs (TypeScript & Python)

The `@caveman-ai/sdk` TypeScript package [packages/sdk/typescript/README.md:1-3]() and the `caveman-sdk` Python package [packages/sdk/python/pyproject.toml:8-10]() provide client wrappers for connecting to the Caveman compression runtime and managing downstream LLM provider requests. These libraries implement the client core, middleware runtime protocols, network transports, and parity test fixtures that ensure cross-language consistency.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TypeScript / Python Client Application"] --> B["Cave Client Core"]
    end
    
    subgraph "Code Entity Space"
        B --> C["Cave (packages/sdk/typescript/src/index.ts)"]
        C --> D["MiddlewareRuntime (packages/sdk/python/caveman_cloud/middleware/__init__.py)"]
        D --> E["Cross-Language Parity Fixtures (packages/sdk/python/tests/test_middleware.py)"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

For complete implementation details, protocol specifications, and cross-language packaging guides, see [Caveman SDKs (TypeScript & Python)](#8.1).

Sources: `packages/sdk/typescript/README.md:1-15`, `packages/sdk/python/pyproject.toml:5-15`, `packages/sdk/python/tests/test_middleware.py:1-20`

---

## 8.2 Framework Middleware Adapters

The `@caveman-ai/middleware` TypeScript package [packages/middleware/typescript/package.json:2-5]() and the `caveman-middleware` Python package provide native adapters for popular AI frameworks and SDKs. These adapters intercept model execution flows, project compressed tool outputs, inject recovery handlers like `caveman_retrieve`, and execute robust version gating with fail-open hardening.

| Framework / Adapter | Package Target | Compatibility & Tier |
| :--- | :--- | :--- |
| **Vercel AI SDK** | `ai` / `@ai-sdk/provider` [packages/middleware/typescript/package.json:161-162]() | Certified (`ai-sdk`) [packages/middleware/typescript/src/compatibility.ts:48-48]() |
| **OpenAI** | `openai` [packages/middleware/typescript/package.json:163-163]() | Certified (`openai-sdk`) [packages/middleware/typescript/src/compatibility.ts:49-49]() |
| **Anthropic** | `@anthropic-ai/sdk` [packages/middleware/typescript/package.json:164-164]() | Certified (`anthropic-sdk`) [packages/middleware/typescript/src/compatibility.ts:50-50]() |
| **LangChain** | `langchain` / `@langchain/core` [packages/middleware/typescript/package.json:166-167]() | Certified (`langchain`) [packages/middleware/typescript/src/compatibility.ts:51-52]() |
| **Model Context Protocol** | `@modelcontextprotocol/sdk` [packages/middleware/typescript/package.json:171-171]() | Experimental (`mcp`) [packages/middleware/typescript/src/compatibility.ts:57-57]() |

```mermaid
graph TD
    subgraph "Natural Language Space"
        F["Framework Agent Execution"] --> G["Middleware Adapter Layer"]
    end
    
    subgraph "Code Entity Space"
        G --> H["withCavemanAgent (packages/middleware/typescript/src/langchain.ts)"]
        H --> I["frameworkGate (packages/middleware/typescript/src/compatibility.ts)"]
        I --> J["runtimeFixture (packages/middleware/typescript/tests/behavior.test.mjs)"]
    end

    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```

For a comprehensive version compatibility matrix, adapter configuration hooks, and fail-open execution rules, see [Framework Middleware Adapters](#8.2).

Sources: `packages/middleware/typescript/package.json:157-172`, `packages/middleware/typescript/src/compatibility.ts:47-58`, `packages/middleware/typescript/src/langchain.ts:71-84`, `packages/middleware/typescript/tests/behavior.test.mjs:17-27`

---

## 8.3 Shared Contracts & Provider Catalog

The shared contract and provider catalog layers establish the structural wire schemas and pricing data utilized across the monorepo. Located under shared packages, these assets provide machine-readable validation schemas (such as `route-ask-v1`), schema validation scripts like `validate-schemas.mjs`, model pricing and context window configurations, alongside platform security helpers for SSRF protection, redaction, and AWS credentials resolution.

For details regarding schema validation pipelines, YAML provider catalogs, and runtime helper utilities, see [Shared Contracts & Provider Catalog](#8.3).

Sources: `docs/README.md:51-52`, `packages/middleware/typescript/tests/versions.test.mjs:1-16`

---

# Page: Caveman SDKs (TypeScript & Python)

# Caveman SDKs (TypeScript & Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/middleware-protocol.md](docs/technical/middleware-protocol.md)
- [packages/sdk/parity/fixtures.json](packages/sdk/parity/fixtures.json)
- [packages/sdk/parity/middleware-v1_1.fixtures.json](packages/sdk/parity/middleware-v1_1.fixtures.json)
- [packages/sdk/python/CHANGELOG.md](packages/sdk/python/CHANGELOG.md)
- [packages/sdk/python/caveman_cloud/core.py](packages/sdk/python/caveman_cloud/core.py)
- [packages/sdk/python/caveman_cloud/middleware/async_runtime.py](packages/sdk/python/caveman_cloud/middleware/async_runtime.py)
- [packages/sdk/python/caveman_cloud/middleware/protocol.py](packages/sdk/python/caveman_cloud/middleware/protocol.py)
- [packages/sdk/python/caveman_cloud/middleware/runtime.py](packages/sdk/python/caveman_cloud/middleware/runtime.py)
- [packages/sdk/python/caveman_cloud/middleware/transport.py](packages/sdk/python/caveman_cloud/middleware/transport.py)
- [packages/sdk/python/caveman_cloud/middleware/types.py](packages/sdk/python/caveman_cloud/middleware/types.py)
- [packages/sdk/python/tests/test_assembly.py](packages/sdk/python/tests/test_assembly.py)
- [packages/sdk/python/tests/test_context_pack.py](packages/sdk/python/tests/test_context_pack.py)
- [packages/sdk/python/tests/test_exporter.py](packages/sdk/python/tests/test_exporter.py)
- [packages/sdk/python/tests/test_middleware_transport.py](packages/sdk/python/tests/test_middleware_transport.py)
- [packages/sdk/python/tests/test_middleware_v1_1.py](packages/sdk/python/tests/test_middleware_v1_1.py)
- [packages/sdk/python/tests/test_packaging.py](packages/sdk/python/tests/test_packaging.py)
- [packages/sdk/python/tests/test_parity.py](packages/sdk/python/tests/test_parity.py)
- [packages/sdk/python/tests/test_runtime_policy.py](packages/sdk/python/tests/test_runtime_policy.py)
- [packages/sdk/python/tests/test_sdk.py](packages/sdk/python/tests/test_sdk.py)
- [packages/sdk/python/tests/test_shared_context.py](packages/sdk/python/tests/test_shared_context.py)
- [packages/sdk/python/tests/test_structural.py](packages/sdk/python/tests/test_structural.py)
- [packages/sdk/python/tests/test_tool_events.py](packages/sdk/python/tests/test_tool_events.py)
- [packages/sdk/typescript/CHANGELOG.md](packages/sdk/typescript/CHANGELOG.md)
- [packages/sdk/typescript/package.json](packages/sdk/typescript/package.json)
- [packages/sdk/typescript/scripts/cjs-types.mjs](packages/sdk/typescript/scripts/cjs-types.mjs)
- [packages/sdk/typescript/src/middleware/protocol.ts](packages/sdk/typescript/src/middleware/protocol.ts)
- [packages/sdk/typescript/src/middleware/runtime.ts](packages/sdk/typescript/src/middleware/runtime.ts)
- [packages/sdk/typescript/src/middleware/types.ts](packages/sdk/typescript/src/middleware/types.ts)
- [packages/sdk/typescript/src/middleware/validate.ts](packages/sdk/typescript/src/middleware/validate.ts)
- [packages/sdk/typescript/tests/middleware-hardening.runtime.mjs](packages/sdk/typescript/tests/middleware-hardening.runtime.mjs)
- [packages/sdk/typescript/tests/middleware-v1_1.runtime.mjs](packages/sdk/typescript/tests/middleware-v1_1.runtime.mjs)
- [packages/sdk/typescript/tests/middleware.runtime.mjs](packages/sdk/typescript/tests/middleware.runtime.mjs)
- [packages/sdk/typescript/tests/packaging.runtime.mjs](packages/sdk/typescript/tests/packaging.runtime.mjs)

</details>



This page details the implementation, architecture, protocol compliance, transport layer, parity test suites, and packaging model for the Caveman SDKs located in `packages/sdk/typescript` and `packages/sdk/python`. These SDKs provide zero-dependency client runtimes for tracing, recovery bindings, recoverable compression, and middleware protocol enforcement across TypeScript and Python host applications.

---

## 1. Client Core & Architecture

The SDK client architecture centers around the `MiddlewareRuntime` class [packages/sdk/typescript/src/middleware/runtime.ts:32-66, packages/sdk/python/caveman_cloud/middleware/runtime.py:30-36], which mediates requests between framework adapters and the Caveman gateway (`caveman-proxy`). It manages single-flight capabilities discovery, circuit breaking, session lifecycle, and recovery binding execution.

```mermaid
title "Natural Language Space to Code Entity Space: Core SDK Architecture"
graph TD
    subgraph "Natural Language Space"
        A["Framework Adapter"] --> B["Middleware Runtime"]
        B --> C["Capabilities Discovery"]
        B --> D["Recoverable Optimization"]
        B --> E["Exact Recovery Retrieval"]
    end

    subgraph "Code Entity Space"
        F["packages/sdk/typescript/src/middleware/runtime.ts:MiddlewareRuntime"] --> G["packages/sdk/typescript/src/middleware/protocol.ts:CapabilitiesView"]
        F --> H["packages/sdk/typescript/src/middleware/transport.ts:createNodeTransport"]
        I["packages/sdk/python/caveman_cloud/middleware/runtime.py:MiddlewareRuntime"] --> J["packages/sdk/python/caveman_cloud/middleware/protocol.py:parse_capabilities"]
        I --> K["packages/sdk/python/caveman_cloud/middleware/transport.py:HTTPTransport"]
    end

    C -.-> F
    D -.-> F
    E -.-> F
    C -.-> I
    D -.-> I
    E -.-> I

    style F fill:#none,stroke:#333,stroke-width:2px
    style I fill:#none,stroke:#333,stroke-width:2px
```
Sources: `packages/sdk/typescript/src/middleware/runtime.ts:32-66`, `packages/sdk/python/caveman_cloud/middleware/runtime.py:30-36`, `packages/sdk/typescript/src/middleware/protocol.ts:1-10`, `packages/sdk/python/caveman_cloud/middleware/protocol.py:1-25`.

---

## 2. Middleware Runtime & Protocol (Protocol 1.1)

The SDKs implement **Middleware Protocol 1.1** [docs/technical/middleware-protocol.md:1-25]. The protocol governs communication between middleware clients and the Caveman proxy over HTTP/1.1 with strict content negotiation, structured error handling, and authorization scoping.

### Route Surface & Schema Validation
All requests use a base URL combined with `/caveman/v1/middleware/`. The protocol defines the following routes and expected methods:

| Route | Method | Request Schema | Response Schema |
|---|---|---|---|
| `capabilities` | GET | none | `middleware-capabilities` [docs/technical/middleware-protocol.md:33-40] |
| `optimize` | POST | `middleware-optimize` | `middleware-plan` [docs/technical/middleware-protocol.md:33-40] |
| `retrieve` | POST | `middleware-retrieve` | `middleware-page` [docs/technical/middleware-protocol.md:33-40] |
| `receipts` | POST | `middleware-receipt` | `middleware-receipt-response` [docs/technical/middleware-protocol.md:33-40] |
| `sessions/delete` | POST | `middleware-session-delete` | `middleware-session-delete-response` [docs/technical/middleware-protocol.md:33-40] |

### Scope Model & Authority
Scopes are defined as `scope = {namespace, session_id, branch_id, cache_epoch}` [docs/technical/middleware-protocol.md:71-110]. The SDK validates and normalizes scope tokens using `normalize_scope` [packages/sdk/python/caveman_cloud/middleware/protocol.py:58-70, packages/sdk/typescript/src/middleware/validator.ts:3-5]. Authority is derived via cryptographic hashing of the principal and scope parameters, ensuring isolation across sessions and branches.

Sources: `docs/technical/middleware-protocol.md:27-110`, `packages/sdk/python/caveman_cloud/middleware/protocol.py:45-70`.

---

## 3. Transport Layer & Proxies

The Python transport (`packages/sdk/python/caveman_cloud/middleware/transport.py`) and TypeScript transport (`packages/sdk/typescript/src/middleware/transport.py`) implement robust connection pooling, deadline management, and proxy routing without external dependencies.

```mermaid
title "Transport Execution and Watchdog Flow"
graph TD
    subgraph "Execution Flow"
        L["Client Request"] --> M["_Budget / _Watchdog Setup"]
        M --> N["DNS Resolution (_resolve)"]
        N --> O["Socket Dial & CONNECT Tunnel (_dial)"]
        O --> P["HTTP/1.1 Request Transmission"]
        P --> Q["Keep-Alive Pool Check (_reusable)"]
    end
    style L fill:#none,stroke:#333,stroke-width:2px
    style Q fill:#none,stroke:#333,stroke-width:2px
```
Sources: `packages/sdk/python/caveman_cloud/middleware/transport.py:31-176`, `packages/sdk/python/tests/test_middleware_transport.py:1-40`.

The transport enforces bounded timeouts using `_Watchdog` threads [packages/sdk/python/caveman_cloud/middleware/transport.py:71-110], honors environment proxies (`HTTPS_PROXY`, `HTTP_PROXY`, `NO_PROXY`), and bypasses proxies for loopback addresses [packages/sdk/python/caveman_cloud/middleware/transport.py:8-12]. Stale connections closed by peers during idle periods are discarded via `_reusable` checks [packages/sdk/python/caveman_cloud/middleware/transport.py:147-158].

Sources: `packages/sdk/python/caveman_cloud/middleware/transport.py:1-176`, `packages/sdk/python/tests/test_middleware_transport.py:146-170`.

---

## 4. Parity Fixtures & Cross-Language Test Suites

Parity between the TypeScript and Python SDKs is enforced via shared fixtures located in `packages/sdk/parity/` (`middleware.fixtures.json` and `middleware-v1_1.fixtures.json`) [docs/technical/middleware-protocol.md:11-16]. 

```mermaid
title "Natural Language Space to Code Entity Space: Cross-Language Parity Testing"
graph TD
    subgraph "Natural Language Space"
        R["Shared Protocol Specifications"] --> S["Parity Test Vectors"]
        S --> T["TypeScript Test Runner"]
        S --> U["Python Test Runner"]
    end

    subgraph "Code Entity Space"
        V["packages/sdk/parity/middleware-v1_1.fixtures.json"] --> W["packages/sdk/typescript/tests/middleware-v1_1.runtime.mjs"]
        V --> X["packages/sdk/python/tests/test_middleware_v1_1.py"]
        W --> Y["Test Assertion Engine"]
        X --> Y
    end

    R -.-> V
    T -.-> W
    U -.-> X

    style V fill:#none,stroke:#333,stroke-width:2px
    style W fill:#none,stroke:#333,stroke-width:2px
    style X fill:#none,stroke:#333,stroke-width:2px
```
Sources: `packages/sdk/parity/middleware-v1_1.fixtures.json`, `docs/technical/middleware-protocol.md:11-16`, `packages/sdk/python/tests/test_middleware_v1_1.py:1-35`, `packages/sdk/typescript/tests/middleware-v1_1.runtime.mjs`.

Test suites execute verification against wire protocols, scope normalization vectors, capability parsing rules, and circuit-breaker thresholds [packages/sdk/python/tests/test_middleware_v1_1.py:122-136].

Sources: `packages/sdk/python/tests/test_middleware_v1_1.py:1-144`, `packages/sdk/typescript/tests/middleware-v1_1.runtime.mjs:1-50`.

---

## 5. Packaging & Distribution

Both SDKs are independently packaged and published with strict zero-dependency policies for runtime execution:

- **TypeScript (`@caveman-ai/sdk`)**: Published as an ESM package with CommonJS fallback shims (`.d.cts`) supporting `require(esm)` [packages/sdk/typescript/package.json:1-30, packages/sdk/typescript/tests/packaging.runtime.mjs:40-44]. Built artifacts are strictly bounded by `files` manifests containing only `dist`, `README.md`, `LICENSE`, and `NOTICE` [packages/sdk/typescript/package.json:38-43].
- **Python (`caveman_cloud.middleware`)**: Distributed under Apache-2.0 [packages/sdk/python/CHANGELOG.md:3-6], providing fully synchronous and asynchronous runtimes (`AsyncMiddlewareRuntime`) with thread pool executor isolation [packages/sdk/python/caveman_cloud/middleware/async_runtime.py:1-40].

Sources: `packages/sdk/typescript/package.json:1-79`, `packages/sdk/typescript/tests/packaging.runtime.mjs:1-44`, `packages/sdk/python/CHANGELOG.md:1-20`, `packages/sdk/python/caveman_cloud/middleware/async_runtime.py:25-40`.

---

# Page: Framework Middleware Adapters

# Framework Middleware Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/v4.1.0.md](docs/releases/v4.1.0.md)
- [packages/middleware/python/CHANGELOG.md](packages/middleware/python/CHANGELOG.md)
- [packages/middleware/python/README.md](packages/middleware/python/README.md)
- [packages/middleware/python/caveman_middleware/_guard.py](packages/middleware/python/caveman_middleware/_guard.py)
- [packages/middleware/python/caveman_middleware/_versions.py](packages/middleware/python/caveman_middleware/_versions.py)
- [packages/middleware/python/caveman_middleware/agno.py](packages/middleware/python/caveman_middleware/agno.py)
- [packages/middleware/python/caveman_middleware/anthropic.py](packages/middleware/python/caveman_middleware/anthropic.py)
- [packages/middleware/python/caveman_middleware/autogen.py](packages/middleware/python/caveman_middleware/autogen.py)
- [packages/middleware/python/caveman_middleware/crewai.py](packages/middleware/python/caveman_middleware/crewai.py)
- [packages/middleware/python/caveman_middleware/langchain.py](packages/middleware/python/caveman_middleware/langchain.py)
- [packages/middleware/python/caveman_middleware/llama_index.py](packages/middleware/python/caveman_middleware/llama_index.py)
- [packages/middleware/python/caveman_middleware/mcp.py](packages/middleware/python/caveman_middleware/mcp.py)
- [packages/middleware/python/caveman_middleware/openai.py](packages/middleware/python/caveman_middleware/openai.py)
- [packages/middleware/python/caveman_middleware/pydantic_ai.py](packages/middleware/python/caveman_middleware/pydantic_ai.py)
- [packages/middleware/python/caveman_middleware/strands.py](packages/middleware/python/caveman_middleware/strands.py)
- [packages/middleware/python/constraints/latest.txt](packages/middleware/python/constraints/latest.txt)
- [packages/middleware/python/pyproject.toml](packages/middleware/python/pyproject.toml)
- [packages/middleware/python/tests/test_packaging.py](packages/middleware/python/tests/test_packaging.py)
- [packages/middleware/python/tests/test_versions.py](packages/middleware/python/tests/test_versions.py)
- [packages/middleware/typescript/CHANGELOG.md](packages/middleware/typescript/CHANGELOG.md)
- [packages/middleware/typescript/README.md](packages/middleware/typescript/README.md)
- [packages/middleware/typescript/package.json](packages/middleware/typescript/package.json)
- [packages/middleware/typescript/src/ai-sdk.ts](packages/middleware/typescript/src/ai-sdk.ts)
- [packages/middleware/typescript/src/anthropic.ts](packages/middleware/typescript/src/anthropic.ts)
- [packages/middleware/typescript/src/common.ts](packages/middleware/typescript/src/common.ts)
- [packages/middleware/typescript/src/compatibility.ts](packages/middleware/typescript/src/compatibility.ts)
- [packages/middleware/typescript/src/google.ts](packages/middleware/typescript/src/google.ts)
- [packages/middleware/typescript/src/guard.ts](packages/middleware/typescript/src/guard.ts)
- [packages/middleware/typescript/src/langchain-model.ts](packages/middleware/typescript/src/langchain-model.ts)
- [packages/middleware/typescript/src/langchain.ts](packages/middleware/typescript/src/langchain.ts)
- [packages/middleware/typescript/src/mastra.ts](packages/middleware/typescript/src/mastra.ts)
- [packages/middleware/typescript/src/mcp.ts](packages/middleware/typescript/src/mcp.ts)
- [packages/middleware/typescript/src/openai.ts](packages/middleware/typescript/src/openai.ts)
- [packages/middleware/typescript/src/strands.ts](packages/middleware/typescript/src/strands.ts)
- [packages/middleware/typescript/src/versions.ts](packages/middleware/typescript/src/versions.ts)
- [packages/middleware/typescript/tests/adapters.test.mjs](packages/middleware/typescript/tests/adapters.test.mjs)
- [packages/middleware/typescript/tests/behavior.test.mjs](packages/middleware/typescript/tests/behavior.test.mjs)
- [packages/middleware/typescript/tests/consumer.mjs](packages/middleware/typescript/tests/consumer.mjs)
- [packages/middleware/typescript/tests/fail-open.test.mjs](packages/middleware/typescript/tests/fail-open.test.mjs)
- [packages/middleware/typescript/tests/hardening.test.mjs](packages/middleware/typescript/tests/hardening.test.mjs)
- [packages/middleware/typescript/tests/versions.test.mjs](packages/middleware/typescript/tests/versions.test.mjs)

</details>



The `@caveman-ai/middleware` (TypeScript) and `caveman-middleware` (Python) packages provide native framework adapters over the Caveman compression runtime. These adapters intercept outbound LLM requests, project tool results or conversation history through the compression engine, register recovery mechanisms (`caveman_retrieve`), and ensure strict fail-open execution under runtime degradation or version mismatches.

Sources: `[packages/middleware/typescript/package.json:1-5](), [packages/middleware/python/pyproject.toml:1-10]()`

---

## 1. Adapter Matrix & Tiers

Adapters are classified into certified and experimental tiers depending on conformance test coverage. Furthermore, entry points are categorized into compressing entry points (which register a recovery tool and compress payloads) and record-only entry points (which pass content through or record telemetry without compression).

| Adapter Family | Tier | Compressing Entry Points | Record-Only Entry Points |
| :--- | :--- | :--- | :--- |
| `ai-sdk` (TS) | Certified | `withCaveman` | `createCavemanMiddleware` |
| `openai` (TS/Py) | Certified | `withCavemanOpenAITools`, `runTools` | plain `create` calls |
| `anthropic` (TS/Py) | Certified | `beta.messages.toolRunner` | `messages.create`, `messages.stream` |
| `langchain` (TS/Py) | Certified | `withCavemanAgent`, `createCavemanLangChain` | `withCavemanModel`, `CavemanChatModel` |
| `litellm` (Py) | Certified | `CavemanLiteLLM` with operator recovery | calls without operator recovery |
| `google` (TS/Py) | Experimental | `CavemanGoogleGenAI` with callable tools | calls without callable tools |
| `strands` (TS/Py) | Experimental | `withCavemanStrands` / `withCavemanAgent` | `withCavemanModel` |
| `mastra` (TS) | Experimental | `withCavemanMastra` | `createCavemanMastraProcessor` |
| `mcp` (TS/Py) | Experimental | `CavemanMCPHost` with registered tools | none |
| `agno` (Py) | Experimental | `withCavemanAgent` | `withCavemanModel` |
| `crewai` (Py) | Experimental | `withCavemanAgent` with tools | `withCavemanLLM` alone |
| `pydantic-ai` (Py) | Experimental | `CavemanCapability` on `Agent` | `withCavemanModel` |
| `autogen` (Py) | Experimental | `withCavemanAgent` / `CavemanWorkbench` | `withCavemanModel` |
| `llama-index` (Py) | Experimental | `CavemanFunctionAgent`, `withCavemanTools` | `withCavemanModel` |

Sources: `[packages/middleware/typescript/src/compatibility.ts:47-58](), [packages/middleware/python/README.md:26-47](), [packages/middleware/typescript/README.md:30-40]()`

---

## 2. Version Compatibility Matrix & Runtime Gates

Adapters evaluate installed framework versions at runtime against certified validation floors and high compatibility boundaries. 

### Version Verification Logic
* **Supported Range:** If the installed version falls within the floor and high major bound, execution proceeds normally `[packages/middleware/typescript/src/compatibility.ts:80-83]()`.
* **Out of Range:** If older or newer than the validated band, the adapter passes content through unchanged, logs a single warning with reason `unsupported_version`, and bypasses compression `[packages/middleware/typescript/src/compatibility.ts:101-110]()`. Setting `acceptFrameworkVersion: true` overrides this restriction `[packages/middleware/typescript/src/compatibility.ts:87-88]()`.
* **Unreadable Versions:** In bundled deployments where package versions cannot be read, adapters verify hook presence and execute with a one-time `version_unverified` notice `[packages/middleware/python/README.md:63-64]()`.

| Framework Package | Tested Floor | Supported High Bound | Tested Versions |
| :--- | :--- | :--- | :--- |
| `ai` | `7.0.94` | `8` | `7.0.94`, `7.0.114` |
| `openai` | `7.12.1` (TS) / `2.20.0` (Py) | `8` (TS) / `4` (Py) | `7.12.1`, `7.23.0` |
| `@anthropic-ai/sdk` | `0.124.0` | `2` | `0.124.0` – `1.1.0` |
| `langchain` | `1.5.10` (TS) / `1.1` (Py) | `2` | `1.5.10`, `1.5.12` |
| `@google/genai` | `2.21.0` | `3` | `2.21.0`, `2.24.0` |
| `@modelcontextprotocol/sdk` | `1.32.0` | `2` | `1.32.0` |

Sources: `[packages/middleware/typescript/src/compatibility.ts:6-19](), [packages/middleware/typescript/tests/versions.test.mjs:17-34](), [packages/middleware/python/README.md:69-80]()`

---

## 3. Guards, Fail-Open Hardening & Error Handling

To ensure application uptime, middleware adapters implement comprehensive fail-open hardening. If runtime infrastructure fails or encounters unhandled states, traffic falls back gracefully.

### Key Error Codes and Failure Modes
* **`adapter_error`:** Triggered when an unexpected exception occurs inside adapter code. In standard mode, the original request passes through uncompressed; in strict mode (`strict: true`), a `MiddlewareError` is thrown `[packages/middleware/typescript/tests/behavior.test.mjs:37-54]()`.
* **`recovery_unbound`:** Fired when a request is executed without a resolvable session scope or thread ID. The call proceeds without compression tool registration `[packages/middleware/typescript/tests/behavior.test.mjs:56-69]()`.
* **`recovery_name_conflict`:** Activated if the host agent already defines a tool named `caveman_retrieve`. Recovery binding is disabled for that instance to prevent shadowing, and a warning is emitted once `[packages/middleware/typescript/src/common.ts:113-117]()`.
* **Scope Normalization:** Request-level scopes (such as user emails or chat IDs) are parsed via `resolveScope()` and transformed into deterministic hashed handles `[packages/middleware/typescript/src/common.ts:85-97]()`.

Sources: `[packages/middleware/typescript/src/common.ts:85-117](), [packages/middleware/typescript/tests/behavior.test.mjs:29-69]()`

---

## 4. Architectural Data Flow & Component Mapping

The following diagram bridges natural language configuration concepts to concrete code entities across the TypeScript and Python middleware packages.

**Diagram: Framework Adapter Component Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigCheck["Version Compatibility Check"]
        ScopeResolution["User Session Scope Extraction"]
        ToolInjection["Recovery Tool Binding"]
        FailOpen["Outage & Error Fallback"]
    end

    subgraph "CodeEntitySpace"
        Compat["compatibility.ts:frameworkGate()"]
        Versions["compatibility.ts:inRange()"]
        Common["common.ts:resolveScope()"]
        Binding["common.ts:bindRecovery()"]
        Guard["guard.ts / _guard.py"]
    end

    ConfigCheck --> Compat
    Compat --> Versions
    ScopeResolution --> Common
    ToolInjection --> Binding
    FailOpen --> Guard
```
*Sources: [packages/middleware/typescript/src/compatibility.ts:96-111](), [packages/middleware/typescript/src/common.ts:85-103]()*

---

## 5. Execution Pipeline

When an application invokes an inference method on a wrapped client or agent, the middleware intercepts the payload, coordinates with the local or remote Caveman runtime, and injects the recovery mechanism.

**Diagram: Middleware Interception and Recovery Flow**
```mermaid
graph TD
    subgraph "ExecutionPipeline"
        ClientCall["User Framework Inference Call"]
        VersionCheck["Runtime Version Gate (frameworkGate)"]
        ScopeEval["Scope Evaluation (resolveScope)"]
        ManifestGen["Manifest Generation (manifest)"]
        Optimizer["Runtime Optimization Request (optimize)"]
        Upstream["Upstream Provider Dispatch"]
    end

    ClientCall --> VersionCheck
    VersionCheck -- "Pass / Compatible" --> ScopeEval
    VersionCheck -- "Incompatible / Error" --> Upstream
    ScopeEval -- "Valid Scope" --> ManifestGen
    ScopeEval -- "Missing Scope" --> Upstream
    ManifestGen --> Optimizer
    Optimizer -- "Success" --> Upstream
    Optimizer -- "Timeout / Outage" --> Upstream
```
*Sources: [packages/middleware/typescript/src/common.ts:54-67](), [packages/middleware/typescript/src/compatibility.ts:96-111](), [packages/middleware/typescript/tests/behavior.test.mjs:29-45]()`

---

# Page: Shared Contracts & Provider Catalog

# Shared Contracts & Provider Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/proxy-and-providers.md](docs/technical/proxy-and-providers.md)
- [packages/shared/contracts/CHANGELOG.md](packages/shared/contracts/CHANGELOG.md)
- [packages/shared/contracts/schemas/route-ask-v1.schema.json](packages/shared/contracts/schemas/route-ask-v1.schema.json)
- [packages/shared/contracts/scripts/validate-schemas.mjs](packages/shared/contracts/scripts/validate-schemas.mjs)
- [proxy/internal/cloudlink/route_effort_test.go](proxy/internal/cloudlink/route_effort_test.go)
- [proxy/internal/gateway/metadata_route.go](proxy/internal/gateway/metadata_route.go)
- [proxy/internal/gateway/oauth_token_route.go](proxy/internal/gateway/oauth_token_route.go)
- [proxy/internal/gateway/pricing_semantics_test.go](proxy/internal/gateway/pricing_semantics_test.go)
- [proxy/internal/standalone/compat_ssrf_blocked_test.go](proxy/internal/standalone/compat_ssrf_blocked_test.go)
- [proxy/providers/vertex/usage_test.go](proxy/providers/vertex/usage_test.go)
- [shared/platform/awscreds/awscreds.go](shared/platform/awscreds/awscreds.go)
- [shared/platform/awscreds/awscreds_test.go](shared/platform/awscreds/awscreds_test.go)
- [shared/platform/catalog/catalog.go](shared/platform/catalog/catalog.go)
- [shared/platform/catalog/catalog_test.go](shared/platform/catalog/catalog_test.go)
- [shared/platform/catalog/context_window_test.go](shared/platform/catalog/context_window_test.go)
- [shared/platform/catalog/cwd_test.go](shared/platform/catalog/cwd_test.go)
- [shared/platform/ssrf/ssrf.go](shared/platform/ssrf/ssrf.go)
- [shared/platform/ssrf/ssrf_test.go](shared/platform/ssrf/ssrf_test.go)
- [shared/platform/ssrf/ssrf_zone_test.go](shared/platform/ssrf/ssrf_zone_test.go)
- [shared/provider-catalog/CHANGELOG.md](shared/provider-catalog/CHANGELOG.md)
- [shared/provider-catalog/catalog/2026-09-28.yaml](shared/provider-catalog/catalog/2026-09-28.yaml)
- [shared/provider-catalog/catalog/2026-11-06.yaml](shared/provider-catalog/catalog/2026-11-06.yaml)
- [shared/provider-catalog/catalog/current.yaml](shared/provider-catalog/catalog/current.yaml)
- [shared/provider-catalog/catalog_test.go](shared/provider-catalog/catalog_test.go)
- [shared/provider-catalog/embed.go](shared/provider-catalog/embed.go)

</details>



This page documents the contents and implementation of `packages/shared/contracts`, `shared/provider-catalog`, and the core platform helper libraries under `shared/platform` (`ssrf`, `redact`, `awscreds`, `cost`, and `catalog`). These packages provide the single source of truth for wire schemas, model pricing, token accounting, and secure platform utilities shared across the Go proxy, TypeScript CLI, and SDKs.

---

## 1. Shared JSON Schemas & Validation (`packages/shared/contracts`)

The `packages/shared/contracts` package houses JSON Schema specifications defining the wire contracts between local runtimes, agents, and Caveman Cloud (such as `route-ask-v1.schema.json`) along with middleware and adapter conformance fixtures [packages/shared/contracts/schemas/route-ask-v1.schema.json:1-50](), [packages/shared/contracts/scripts/validate-schemas.mjs:1-43]().

### Schema Architecture & Pinning
Every schema file explicitly pins its `$id` to an immutable GitHub raw URL matching the exact package version tag (e.g., `contracts-v2.1.0`) [packages/shared/contracts/schemas/route-ask-v1.schema.json:2-3](). Cross-schema references ($refs) are strictly relative (e.g., `middleware-common.schema.json#/$defs/token`), enabling offline local resolution by tools without network dependencies [packages/shared/contracts/CHANGELOG.md:49-58]().

### Validation Pipeline (`validate-schemas.mjs`)
Schema integrity is enforced via `scripts/validate-schemas.mjs`, which uses `Ajv2020` in strict mode to compile all schemas, verify their `$id` declarations against `package.json`, assert that all `$ref` links are relative, and run test suites against adapter conformance fixtures [packages/shared/contracts/scripts/validate-schemas.mjs:1-67]().

```mermaid
graph TD
    sub0["packages/shared/contracts/package.json"] -->|Reads Version| SCRIPT["packages/shared/contracts/scripts/validate-schemas.mjs"]
    SCHEMA_DIR["packages/shared/contracts/schemas/*.schema.json"] -->|Parsed & Walked| SCRIPT
    SCRIPT -->|Compiles with Ajv2020| AJV["Ajv2020 Instance"]
    AJV -->|Validates Schemas| VALID["Strict Schema Verification"]
    FIXTURES["packages/shared/contracts/fixtures/agent/*.json"] -->|Checked against| CONF["adapter-conformance.schema.json"]
    VALID -->|Passes| BUILD["Build / Lint Gate"]
    CONF -->|Passes| BUILD
```
*Sources: [packages/shared/contracts/schemas/route-ask-v1.schema.json:1-50](), [packages/shared/contracts/scripts/validate-schemas.mjs:1-67]() *

---

## 2. Provider Catalog & Pricing Management (`shared/provider-catalog`)

The `shared/provider-catalog` module maintains YAML-based configuration files (`current.yaml`, versioned snapshots like `2026-11-06.yaml`) that specify model pricing, token costs, context window limits, and capability declarations for OpenAI, Anthropic, Google Gemini, and Amazon Bedrock [shared/provider-catalog/catalog/current.yaml:1-30](), [shared/provider-catalog/catalog/2026-11-06.yaml:1-30]().

### Catalog Structure & Staleness Guarantees
Each entry in `current.yaml` records:
- **Pricing:** Input/output costs per million tokens, cache read/write rates, batch discounts, and long-context multipliers [shared/provider-catalog/catalog/current.yaml:5-15]().
- **Capabilities:** Context window size, tool support, vision, JSON mode, and supported effort levels (`none`, `low`, `medium`, `high`, `xhigh`, `max`) [shared/provider-catalog/catalog/current.yaml:16-24]().
- **Provenance:** Source links and strict timestamps (`verified_at`, `capabilities_verified_at`) [shared/provider-catalog/catalog/current.yaml:25-29]().

To prevent silent capability-only edits from re-attesting stale pricing data, `catalog_test.go` pins the oldest verified dates and validates that no pricing provenance is advanced without a concurrent vendor price re-check [shared/platform/catalog/catalog_test.go:64-136]().

```mermaid
graph TD
    YAML["shared/provider-catalog/catalog/current.yaml"] -->|Embedded via embed.go| GO_CAT["shared/platform/catalog/catalog.go"]
    GO_CAT -->|Model Lookup & Cost Math| COST["shared/platform/cost"]
    TEST["shared/platform/catalog/catalog_test.go"] -->|Asserts <= 120 Day Staleness| GO_CAT
    TEST -->|Pins Oldest Verified Date| GO_CAT
```
*Sources: [shared/provider-catalog/catalog/current.yaml:1-30](), [shared/platform/catalog/catalog_test.go:64-136]() *

---

## 3. Platform Helpers (`shared/platform`)

The `shared/platform` package provides foundational Go utility libraries used across proxy routing, gateway verification, and token tracking.

### SSRF Protection (`shared/platform/ssrf`)
The `ssrf` package defends outbound HTTP connections against Server-Side Request Forgery and DNS rebinding attacks [shared/platform/ssrf/ssrf.go:1-5](). It performs pre-flight URL validation and custom `DialContext` wrapping [shared/platform/ssrf/ssrf.go:1-5]().

- **Managed Mode (`ManagedConfig`):** Enforces strict production rules — blocking all RFC1918 private subnets, loopback ranges (`127.0.0.0/8`, `::1`), link-local/cloud metadata addresses (`169.254.169.254`), and requiring HTTPS on port 443 [shared/platform/ssrf/ssrf.go:143-158]().
- **Self-Hosted Mode (`SelfHostedConfig`):** Permits local model servers (Ollama, LM Studio) or synthetic testing IPs via an explicit allowlist [shared/platform/ssrf/ssrf.go:143-158]().

```mermaid
graph TD
    REQ["Outbound Proxy Request"] -->|URL String| VAL["ssrf.ValidateURL"]
    VAL -->|Checks Managed / SelfHosted Config| CFG["ssrf.Config"]
    CFG -->|Blocked IP / Metadata / RFC1918| ERR["ssrf.BlockedError"]
    CFG -->|Allowed Target| DIAL["ssrf.DialContext Wrapper"]
    DIAL -->|Re-checks resolved IP at dial time| UPSTREAM["Safe Upstream Connection"]
```
*Sources: [shared/platform/ssrf/ssrf.go:1-183](), [shared/platform/ssrf/ssrf_test.go:20-55]() *

### Additional Platform Helpers
- **`redact`:** Sanitizes error messages, stack traces, and request payloads before logging to prevent credential or token leakage [proxy/internal/gateway/oauth_token_route.go:75-78]().
- **`awscreds`:** Handles AWS credential discovery chains and SigV4 request signing for Amazon Bedrock integrations.
- **`cost`:** Computes exact dollar expenditures using model pricing definitions retrieved from `shared/platform/catalog`.

```mermaid
graph TD
    PROXY["Caveman Proxy Gateway"] -->|Resolves Model| CAT["shared/platform/catalog"]
    CAT -->|Returns Rates| COST["shared/platform/cost"]
    COST -->|Computes Usage Spend| DB["SQLite Stats Store"]
    PROXY -->|Outbound Target| SSRF["shared/platform/ssrf"]
    PROXY -->|Error Logging| REDACT["shared/platform/redact"]
```
*Sources: [proxy/internal/gateway/oauth_token_route.go:42-88](), [shared/platform/catalog/catalog_test.go:22-42]() *

---

# Page: Companion Tools

# Companion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/cmd/caveman-browse/main.go](browse/cmd/caveman-browse/main.go)
- [browse/cmd/caveman-browse/main_test.go](browse/cmd/caveman-browse/main_test.go)
- [browse/cmd/caveman-browse/version_test.go](browse/cmd/caveman-browse/version_test.go)
- [docs/technical/local-tools.md](docs/technical/local-tools.md)
- [engine/ccr/retry_busy_test.go](engine/ccr/retry_busy_test.go)
- [engine/cmd/caveman-engine/main.go](engine/cmd/caveman-engine/main.go)
- [engine/cmd/caveman-engine/version_test.go](engine/cmd/caveman-engine/version_test.go)
- [mem/CLAUDE.md](mem/CLAUDE.md)
- [mem/README.md](mem/README.md)
- [mem/cmd/cavemem/main.go](mem/cmd/cavemem/main.go)
- [mem/cmd/cavemem/main_test.go](mem/cmd/cavemem/main_test.go)
- [mem/cmd/cavemem/version_test.go](mem/cmd/cavemem/version_test.go)
- [mem/js/index.mjs](mem/js/index.mjs)
- [mem/js/tests/client.test.mjs](mem/js/tests/client.test.mjs)
- [mem/py/cavemem.py](mem/py/cavemem.py)
- [mem/py/tests/test_cavemem.py](mem/py/tests/test_cavemem.py)
- [packages/cli/tests/mem.runtime.mjs](packages/cli/tests/mem.runtime.mjs)
- [shrink/cmd/caveman-shrink/main.go](shrink/cmd/caveman-shrink/main.go)
- [shrink/cmd/caveman-shrink/version_test.go](shrink/cmd/caveman-shrink/version_test.go)

</details>



The caveman ecosystem extends beyond core prompt compression and proxies into a suite of standalone companion tools designed to optimize agentic workflows. These tools handle specialized tasks such as durable memory management, high-density browser interaction via Chrome CDP, tool catalog compression, browser-based directive injection, and multi-agent orchestration via subagents.

This is a parent page providing a high-level architectural overview. For deep technical specifications, implementation details, and edge cases, consult the linked child pages.

## cavemem & caveman-browse

`cavemem` and `caveman-browse` provide the durable persistence and high-density perceptual "senses" for caveman agents. `mem/` implements a local SQLite-backed BM25 memory store with a Go CLI, Go core (`mem/store.go`), thin TypeScript (`mem/js/index.mjs`) and Python (`mem/py/cavemem.py`) clients, and a Model Context Protocol (MCP) server mode [`mem/cmd/cavemem/main.go:1-16`]. It guarantees byte-safe writes, bounded token recall budgets, and supersession history tracking [`mem/CLAUDE.md:28-34`].

`browse/` implements the Chrome DevTools Protocol (CDP) MCP server (`browse/cmd/caveman-browse/main.go`), capturing accessibility trees, compressing them, and storing exact sources in the Content-Addressed Recovery (CCR) store (`engine/ccr/`) to enable precise element interaction (`browser_snapshot`, `act`, `eval`, `recover`) without overwhelming agent context windows [`docs/technical/local-tools.md:65-88`].

For details, see [cavemem & caveman-browse](#9.1).

Sources: `mem/cmd/cavemem/main.go:1-16`, `mem/js/index.mjs:1-5`, `browse/cmd/caveman-browse/main.go:21-72`, `docs/technical/local-tools.md:30-88`

## Browser Extension

The browser extension (`extension/`) brings caveman prompt compression and directive injection directly to web-based LLM interfaces including ChatGPT, Claude.ai, and Gemini. It ships with cross-platform manifests for Chromium and Firefox (`extension/firefox/manifest.json`), content scripts that inject optimization directives into outgoing DOM nodes, a popup intensity picker, and packaging validation harnesses (`extension/scripts/build-extension-zip.mjs`, `extension/scripts/verify-extension-stage.mjs`).

For details, see [Browser Extension](#9.2).

Sources: `extension/firefox/manifest.json:1-40`, `extension/scripts/verify-extension-stage.mjs:5-22`

## Cavecrew Subagents & Delegation

The subagent and delegation subsystem (`skills/cavecrew`, `agents/delegate/`, and the subagent-tax profiler) orchestrates multi-agent workflows. It defines specialized roles such as investigators, builders, and reviewers via the `skills/cavecrew` orchestration skill and the `cavecrew-model-overrides` hook. The FastContext explorer and subagent-tax profiler offload heavy repository exploration tasks from primary reasoning models to smaller, faster subagents (e.g., Claude Haiku) while monitoring token overhead.

For details, see [Cavecrew Subagents & Delegation](#9.3).

Sources: `skills/cavecrew/SKILL.md:1-25`, `agents/delegate/`

## caveman-compress Skill

The `caveman-compress` skill provides a Python-based memory-file compression pipeline (`detect.py`, `compress.py`, `validate.py`, `cli.py`) designed to safely compact context files and documentation. It implements file locking, out-of-tree backups, sensitive-path denylists, and targeted-fix retries adhering to a strict security threat model.

For details, see [caveman-compress Skill](#9.4).

Sources: `skills/generated/`

---

## Architectural Mapping: Natural Language to Code Entity Space

The following diagram maps high-level user and agent intents in Natural Language Space to their concrete implementations and entrypoints in Code Entity Space across the companion tool ecosystem.

**Companion Tool Entity Bridge**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [UserRememberFact]
        [WebBrowserQuery]
        [ToolCatalogMinification]
        [SubagentExploration]
    end

    subgraph "ToolLayer"
        [cavemem_CLI_Or_MCP]
        [caveman_browse_CDP]
        [caveman_shrink_Engine]
        [ExplorerAgent_Or_Profiler]
    end

    subgraph "CodeEntitySpace"
        [mem_Store_Remember_Recall]
        [browse_NewCDPDriver_Session]
        [shrink_Compressor_Catalog]
        [skills_cavecrew_Delegate]
    end

    [UserRememberFact] --> [cavemem_CLI_Or_MCP]
    [cavemem_CLI_Or_MCP] --> [mem_Store_Remember_Recall]
    
    [WebBrowserQuery] --> [caveman_browse_CDP]
    [caveman_browse_CDP] --> [browse_NewCDPDriver_Session]
    
    [ToolCatalogMinification] --> [caveman_shrink_Engine]
    [caveman_shrink_Engine] --> [shrink_Compressor_Catalog]
    
    [SubagentExploration] --> [ExplorerAgent_Or_Profiler]
    [ExplorerAgent_Or_Profiler] --> [skills_cavecrew_Delegate]
```
Sources: `mem/cmd/cavemem/main.go:90-114`, `browse/cmd/caveman-browse/main.go:51-72`, `shrink/cmd/caveman-shrink/main.go`, `skills/cavecrew/SKILL.md`

## Companion Tool Summary Table

| Tool | Category | Primary Function | Primary Code Entrypoint |
| :--- | :--- | :--- | :--- |
| `cavemem` | Persistence | Durable BM25 agent memory & MCP server | `mem/cmd/cavemem/main.go` [mem/cmd/cavemem/main.go:1-16]() |
| `caveman-browse` | Connectivity | CDP browser MCP with a11y tree compression | `browse/cmd/caveman-browse/main.go` [browse/cmd/caveman-browse/main.go:27-72]() |
| `caveman-shrink` | Optimization | Tool catalog & output structure compressor | `shrink/cmd/caveman-shrink/main.go` [docs/technical/local-tools.md:109-124]() |
| Browser Extension | UI / Injection | Directive injection for web LLMs | `extension/firefox/manifest.json` [extension/firefox/manifest.json:35-38]() |
| Cavecrew / Profiler | Orchestration | Subagent task delegation & tax analysis | `skills/cavecrew/` [agents/delegate/] |

**Subagent Token Accounting Flow**
```mermaid
sequenceDiagram
    participant PrimaryAgent as "Claude Code / Codex"
    participant Profiler as "Subagent-Tax Profiler"
    participant Subagent as "FastContext Explorer"

    PrimaryAgent->>Profiler: "Initiate Exploration Task"
    Profiler->>Subagent: "Delegate via agents/delegate/"
    Subagent-->>Profiler: "Return Compact path:line coordinates"
    Profiler->>PrimaryAgent: "Report Token Tax & Savings Delta"
```
Sources: `agents/delegate/`, `skills/cavecrew/SKILL.md`

---

# Page: cavemem & caveman-browse

# 9.1 cavemem & caveman-browse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/cmd/caveman-browse/main.go](browse/cmd/caveman-browse/main.go)
- [browse/cmd/caveman-browse/main_test.go](browse/cmd/caveman-browse/main_test.go)
- [browse/cmd/caveman-browse/version_test.go](browse/cmd/caveman-browse/version_test.go)
- [docs/technical/local-tools.md](docs/technical/local-tools.md)
- [engine/ccr/retry_busy_test.go](engine/ccr/retry_busy_test.go)
- [engine/cmd/caveman-engine/main.go](engine/cmd/caveman-engine/main.go)
- [engine/cmd/caveman-engine/version_test.go](engine/cmd/caveman-engine/version_test.go)
- [mem/CLAUDE.md](mem/CLAUDE.md)
- [mem/README.md](mem/README.md)
- [mem/cmd/cavemem/main.go](mem/cmd/cavemem/main.go)
- [mem/cmd/cavemem/main_test.go](mem/cmd/cavemem/main_test.go)
- [mem/cmd/cavemem/version_test.go](mem/cmd/cavemem/version_test.go)
- [mem/js/index.mjs](mem/js/index.mjs)
- [mem/js/tests/client.test.mjs](mem/js/tests/client.test.mjs)
- [mem/py/cavemem.py](mem/py/cavemem.py)
- [mem/py/tests/test_cavemem.py](mem/py/tests/test_cavemem.py)
- [mem/store.go](mem/store.go)
- [mem/store_test.go](mem/store_test.go)
- [packages/cli/tests/mem.runtime.mjs](packages/cli/tests/mem.runtime.mjs)
- [shrink/cmd/caveman-shrink/main.go](shrink/cmd/caveman-shrink/main.go)
- [shrink/cmd/caveman-shrink/version_test.go](shrink/cmd/caveman-shrink/version_test.go)

</details>



This section covers the specialized companion tools for durable agent memory (`cavemem`), browser interaction (`caveman-browse`), and tool catalog compression (`caveman-shrink`). Both tools operate locally without requiring a remote Caveman account, prioritizing token efficiency through BM25 recall, accessibility-tree compression, content-addressed recovery (CCR), and strict byte-safe file guarantees.

---

## cavemem: Durable BM25 Agent Memory

`cavemem` provides cross-session durable memory for AI agents. It stores raw memory text in a local SQLite database (`mem.db`) and indexes it using deterministic BM25 text ranking behind a conservative threshold [mem/store.go:1-11](). Recalled memories are transiently compressed through the Caveman engine so token accounting remains honest, while dropped details stay fully recoverable via CCR handles [mem/store.go:1-5]().

### Architecture & Client Integration

The system consists of a Go core binary (`mem/cmd/cavemem/main.go`) [mem/cmd/cavemem/main.go:1-16]() and thin, zero-dependency JavaScript (`mem/js/index.mjs`) [mem/js/index.mjs:1-3]() and Python (`mem/py/cavemem.py`) [mem/py/cavemem.py:1-7]() clients that shell out to the binary over `stdio`. 

**Key Code Entities & Contracts:**
*   `Store` (`mem/store.go`): Manages the SQLite connection (`mem.db`) and the CCR store (`ccr.db`) using WAL mode and a single writer connection (`SetMaxOpenConns(1)`) [mem/store.go:79-83](), [mem/store.go:116-121]().
*   `Remember()` / `remember()`: Commits new facts. Enforces a strict size cap (`MaxMemoryBytes = 256 * 1024`), failing closed with `ErrMemoryTooLarge` (`cave_memory_too_large`, exit code `65`) [mem/store.go:63-71](), [mem/js/index.mjs:6-7](), [mem/py/cavemem.py:17-19]().
*   `Supersede()` / `supersede()`: Replaces an existing memory ID while preserving its version history lineage [mem/store.go:1-10](), [mem/js/index.mjs:67-84](). It verifies the `supersede-stdin` capability via `version --json` before piping payloads over stdin [mem/js/index.mjs:49-56](), [mem/py/cavemem.py:67-73]().
*   `Recall()` / `recall()`: Queries stored memories using BM25, bounded by an inferred token budget (`DefaultTokenBudget = 2000`) [mem/store.go:47-56](), [mem/js/index.mjs:36-41]().

**Diagram: Memory Storage and Retrieval Data Flow**
```mermaid
graph TD
    subgraph "Client Space"
        A["Agent Runtime"] -->|Call| JS["mem/js/index.mjs : remember() / recall()"]
        JS -->|Spawn Subprocess| Bin["mem/cmd/cavemem/main.go : handleArgs()"]
    end

    subgraph "Go Core & SQLite Space"
        Bin -->|Dispatch| Store["mem/store.go : Store.Remember() / Recall()"]
        Store -->|Raw Persistence| SQL[("mem.db (SQLite WAL)")]
        Store -->|BM25 Scoring| BM25["mem/bm25.go : BM25 Scorer"]
        Store -->|Transient Compression| Eng["engine/Engine : Compress"]
        Eng -->|CCR Backup| CCR[("ccr.db : Store")]
    end

    Bin -->|JSON / Handle| JS
    JS -->|Object| A
```
Sources: [mem/js/index.mjs:1-94](), [mem/py/cavemem.py:1-111](), [mem/cmd/cavemem/main.go:1-114](), [mem/store.go:1-139]()

---

## caveman-browse: Chrome CDP MCP Server

`caveman-browse` is a Model Context Protocol (MCP) server that exposes a Chrome DevTools Protocol (CDP) bridge for agents to interact with web pages [browse/cmd/caveman-browse/main.go:1-72](). It minimizes token overhead by compressing the browser's accessibility (a11y) tree and backing large payloads with CCR recovery handles [docs/technical/local-tools.md:65-88]().

### Implementation & Direct Mode

The server is implemented in Go (`browse/cmd/caveman-browse/main.go`) and can be executed as a standard MCP server over `stdio` or invoked via direct CLI commands (`snapshot`, `act`, `eval`, `recover`, `close`) [browse/cmd/caveman-browse/main.go:34-205]().

**Key Components & Functions:**
*   `main()`: Sets up signal notification context, initializes the recovery store (`openRecoveryStore()`), starts `browse.NewCDPDriver()`, and boots `mcp.NewServer("caveman-browse", ...)` [browse/cmd/caveman-browse/main.go:27-72]().
*   `runDirect()`: Implements direct CLI subcommands (`snapshot`, `act`, `eval`, `recover`, `close`) to interact with browser targets outside of an active MCP session [browse/cmd/caveman-browse/main.go:135-205]().
*   `openRecoveryStore()`: Resolves the CCR database path via `CAVEMAN_CCR_DB` or `CAVEMAN_HOME`, falling back to an ephemeral memory store if needed [browse/cmd/caveman-browse/main.go:106-126]().

**Diagram: Browser Snapshot & Recovery Flow**
```mermaid
sequenceDiagram
    participant A as "Agent / CLI"
    participant S as "browse/cmd/caveman-browse/main.go : runDirect() / MCP"
    participant D as "browse.CDPDriver : Chrome Session"
    participant E as "engine.Engine : Compress"
    participant C as "ccr.Store : SQLite DB"

    A->>S: "snapshot URL / action"
    S->>D: "Capture DOM & A11y Tree via CDP"
    D-->>S: "Raw A11y JSON / HTML"
    S->>E: "Compress Accessibility Tree"
    alt "Payload Eligible for CCR"
        E->>C: "Commit Original Bytes (SHA-256)"
        C-->>E: "Recovery Handle"
    end
    E-->>S: "Compressed A11y Output + Handle"
    S-->>A: "Tool Result JSON"
```
Sources: [browse/cmd/caveman-browse/main.go:27-213](), [docs/technical/local-tools.md:65-88]()

---

## caveman-shrink: Tool Catalog Compressor

`caveman-shrink` is a specialized companion utility designed to compress MCP and OpenAI-style tool catalogs [docs/technical/local-tools.md:109-124](). It preserves tool names, parameters, enums, required fields, defaults, constants, and `$ref` targets while stripping non-essential annotations and shortening verbose descriptions [docs/technical/local-tools.md:109-114]().

*   **Operation:** Reads JSON from stdin or files, applies structural reduction, and outputs compact catalogs [docs/technical/local-tools.md:116-118]().
*   **Safety Guarantee:** Exact source payloads are committed to CCR before the compressed catalog and recovery handle are emitted, ensuring lossless recovery via `caveman-shrink recover <handle>` [docs/technical/local-tools.md:119-123]().

Sources: [docs/technical/local-tools.md:109-124](), [shrink/cmd/caveman-shrink/main.go]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/AGENTS.md](extension/AGENTS.md)
- [extension/CLAUDE.md](extension/CLAUDE.md)
- [extension/README.md](extension/README.md)
- [extension/firefox/README.md](extension/firefox/README.md)
- [extension/firefox/manifest.json](extension/firefox/manifest.json)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [extension/popup.js](extension/popup.js)
- [extension/scripts/build-extension-zip.mjs](extension/scripts/build-extension-zip.mjs)
- [extension/scripts/firefox-e2e.mjs](extension/scripts/firefox-e2e.mjs)
- [extension/scripts/verify-extension-stage.mjs](extension/scripts/verify-extension-stage.mjs)
- [extension/src/caveman.js](extension/src/caveman.js)
- [extension/src/indicator.css](extension/src/indicator.css)
- [extension/test/firefox-launch.test.mjs](extension/test/firefox-launch.test.mjs)
- [extension/test/harness.html](extension/test/harness.html)
- [extension/test/package.test.mjs](extension/test/package.test.mjs)
- [extension/test/popup.spec.mjs](extension/test/popup.spec.mjs)
- [extension/test/provider-composer.spec.mjs](extension/test/provider-composer.spec.mjs)
- [extension/test/provider-harness.html](extension/test/provider-harness.html)
- [packages/device-auth/package-lock.json](packages/device-auth/package-lock.json)
- [packages/device-auth/package.json](packages/device-auth/package.json)
- [packages/pi-extension/package-lock.json](packages/pi-extension/package-lock.json)
- [packages/pi-extension/package.json](packages/pi-extension/package.json)
- [packages/sdk/typescript/package-lock.json](packages/sdk/typescript/package-lock.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Caveman Browser Extension is a Chromium and Firefox-compatible extension designed to bring caveman-style token compression to web-based LLM interfaces including ChatGPT, Claude.ai, and Gemini. It operates by intercepting outgoing user messages and injecting directives that enforce the caveman linguistic style, effectively reducing output token counts and improving response readability directly within the browser.

### Architecture Overview

The extension follows a standard content script architecture that interacts with the DOM of supported AI chat platforms. It consists of three primary components:

1.  **Background Script (`src/background.js`)**: Manages the extension lifecycle and persistent state across browser sessions. In Firefox, this runs as an event-page script via `background.scripts` [`extension/firefox/manifest.json:29-31`](), while in Chrome it runs as a service worker [`extension/manifest.json:23-25`]().
2.  **Content Script (`src/caveman.js`)**: The primary execution engine that monitors the DOM for message submission events and coordinates the injection of directives (`self.CavemanDirective`) [`extension/src/caveman.js:18-80`](). It is injected into supported hosts at `document_idle` [`extension/manifest.json:32-42`]().
3.  **Directive Library (`src/directive.js`)**: Contains the logic for constructing the specific system prompts (Primers and Reminders) injected into the conversation flow [`extension/manifest.json:40`]().

#### Component Interaction Diagram

This diagram illustrates the flow of data from the user interface through the extension's logic and into the LLM's message stream.

**Extension Message Flow**

```mermaid
graph TD
    subgraph "Browser_UI"
        A["UserInputField"] -- "SubmitEvent" --> B["src/caveman.js"]
        P["PopupUI_popup.html"] -- "IntensityChange" --> C["src/background.js"]
    end

    subgraph "Extension_Logic"
        B -- "RequestDirective" --> D["src/directive.js"]
        D -- "buildPrimer_buildReminder" --> B
        C -- "SyncState_storage.local" --> B
    end

    subgraph "Platform_DOM"
        B -- "InjectText" --> E["MessageTextarea"]
        E -- "NativeSubmit" --> F["LLMProviderAPI"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
    style C stroke-width:2px
```

**Sources:**
- `extension/src/background.js` [1-30]()
- `extension/src/caveman.js` [1-80]()
- `extension/src/directive.js` [1-21]()
- `extension/manifest.json` [23-38]()
- `extension/firefox/manifest.json` [29-31]()

---

### Directive Injection Logic & Natural Language Mapping

The extension uses two types of injections to maintain the caveman persona throughout a conversation:

1.  **The Primer**: A comprehensive system instruction injected at the start of a session or when the extension is first activated. It establishes the rules defined in `SKILL.md`.
2.  **The Reminder**: A terse, high-impact instruction appended to subsequent messages to prevent "persona drift" and ensure the model continues to use compressed language.

#### Intensity Levels

The extension implements standard intensity tiers via the `buildPrimer` function in `src/directive.js`. These levels determine the aggressiveness of article stripping and grammar reduction.

| Level | Description |
| :--- | :--- |
| **Lite** | Basic article stripping, keeps most grammar. |
| **Full** | Standard caveman speak (default). |
| **Ultra** | Maximum compression, extreme telegraphic style. |

#### Natural Language to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["SpeakLikeACaveman"]
        NL2["InjectStyleIntoChatGPT"]
        NL3["SyncFirefoxAndChrome"]
    end

    subgraph "Code_Entity_Space"
        CE1["buildPrimer_in_src/directive.js"]
        CE2["SITES_config_in_src/caveman.js"]
        CE3["build-extension-zip.mjs_target"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```

**Sources:**
- `extension/src/directive.js:1-21`()
- `extension/manifest.json:4-5`()
- `extension/src/caveman.js:27-51`()

---

### UI Components and Indicators

#### On-Page Flame Pill Indicator
The extension injects a visual "Flame Pill" into the chat interface as a status indicator showing whether Caveman is active and what intensity level is selected.

*   **Styling**: Defined in `src/indicator.css`, it uses a high `z-index` (2147483647) to remain visible over chat elements [`extension/src/indicator.css:9`]().
*   **Appearance**: Features a pixel-art flame (`.cm-flame`) and a level indicator (`.cm-lvl`) [`extension/src/indicator.css:36-49`]().
*   **Security Guard**: The CSS is strictly validated to ensure no relative `url()` references exist in content-script stylesheets, preventing broken loads against host page origins (KB #6441) [`extension/scripts/verify-extension-stage.mjs:100-128`]().

#### Intensity Picker Popup
A standard browser action popup (`popup.html`) allows users to:
*   Toggle the extension On/Off.
*   Select between Lite, Full, and Ultra intensity tiers.
*   View estimated token savings for the current session.

**Sources:**
- `extension/src/indicator.css:1-50`()
- `extension/manifest.json:20-28`()
- `extension/scripts/verify-extension-stage.mjs:100-128`()

---

### Platform Support and Selectors

The extension uses platform-specific selectors to identify message input areas and send buttons across ChatGPT, Claude, and Gemini. The configuration is stored in the `SITES` constant within `src/caveman.js`.

| Platform | Editor Selector | Send Button Selector |
| :--- | :--- | :--- |
| **ChatGPT** | `#prompt-textarea`, `div.ProseMirror` | `button[data-testid=send-button]` |
| **Claude.ai** | `div.ProseMirror` | `button[aria-label="Send Message"]` |
| **Gemini** | `div.ProseMirror` | `button[aria-label="Send message"]` |

#### Platform Selector Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Chat["TargetPlatformSelectors"]
    end

    subgraph "Code_Entity_Space"
        CE_Sites["SITES_constant_in_src/caveman.js"]
        CE_Config["cfg_SITES[HOST]_lookup"]
        CE_Pick["pick_selectors_function"]
    end

    NL_Chat --> CE_Sites
    CE_Sites --> CE_Config
    CE_Config --> CE_Pick
```

**Sources:**
- `extension/src/caveman.js:27-54`()
- `extension/manifest.json:29-38`()
- `extension/firefox/manifest.json:32-44`()

---

### Cross-Browser Packaging and Build Pipeline

The project uses a unified build script `scripts/build-extension-zip.mjs` to package both Chrome and Firefox versions from a shared source tree [`extension/firefox/README.md:3-5`]().

*   **Shared Assets**: Both targets share `src/`, `icons/`, and `fonts/` directories [`extension/firefox/README.md:3-5`]().
*   **Firefox Specifics**: The Firefox manifest (`firefox/manifest.json`) lacks a hardcoded `version` field to prevent drift; the builder injects the version from `package.json` at pack time [`extension/firefox/README.md:21-25`](). It uses a UUID-style gecko ID (`{2bcb73e7-3cca-405a-9c36-2a9bd218face}`) and enforces `strict_min_version: "140.0"` alongside mandatory data collection permissions disclosures (`required: ["none"]`) [`extension/firefox/manifest.json:5-13`]().
*   **Validation**: `verify-extension-stage.mjs` enforces a strict `SHIPPABLE_FILES` allowlist and blocks relative URL references in content scripts [`extension/scripts/verify-extension-stage.mjs:5-128`]().

**Build Pipeline**

```mermaid
graph TD
    subgraph "Source"
        PJSON["package.json"]
        SRC["src/*.js"]
        FFM["firefox/manifest.json"]
        CHM["manifest.json"]
    end

    subgraph "build-extension-zip.mjs"
        V["verifyExtensionRoot()"]
        S["StageFilesToDistStage"]
        I["InjectVersionIntoManifest"]
        Z["createZip()"]
    end

    PJSON -- "VersionSource" --> I
    SRC --> S
    FFM -- "FirefoxTarget" --> I
    CHM -- "ChromeTarget" --> I
    S --> Z
    Z --> D["dist/caveman-browser-*.zip"]
```

**Sources:**
- `extension/scripts/build-extension-zip.mjs:1-50`()
- `extension/scripts/verify-extension-stage.mjs:5-128`()
- `extension/firefox/README.md:1-57`()
- `extension/firefox/manifest.json:1-45`()

---

### Testing and E2E Harness

The extension maintains a rigorous test harness across package integrity, stage verification, and live browser automation:

1.  **Package & Manifest Tests (`test/package.test.mjs`)**: Validates allowlists, manifest schema compliance, AMO safety rules, and ensures content script CSS does not contain invalid relative `url()` paths [`extension/test/package.test.mjs:11-87`]().
2.  **Provider Composer Fixtures (`test/provider-harness.html`)**: Simulates ProseMirror, Quill, and textarea DOM nodes across ChatGPT, Claude, and Gemini layouts for mock-driven integration testing [`extension/test/provider-harness.html:1-111`]().
3.  **Firefox BiDi E2E Harness (`scripts/firefox-e2e.mjs`)**: Automates real Firefox instances via `web-ext` and WebDriver BiDi remote debugging ports to verify runtime directive injection [`extension/scripts/firefox-e2e.mjs:1-147`]() [`extension/firefox/README.md:59-62`]().

**Sources:**
- `extension/test/package.test.mjs:1-87`()
- `extension/test/provider-harness.html:1-111`()
- `extension/scripts/firefox-e2e.mjs:1-147`()
- `extension/firefox/README.md:57-63`()

---

# Page: Cavecrew Subagents & Delegation

# Cavecrew Subagents & Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/cavecrew-builder.md](agents/cavecrew-builder.md)
- [agents/cavecrew-investigator.md](agents/cavecrew-investigator.md)
- [agents/cavecrew-reviewer.md](agents/cavecrew-reviewer.md)
- [packages/subagent-tax/lib/sink.mjs](packages/subagent-tax/lib/sink.mjs)
- [packages/subagent-tax/tests/sink.test.mjs](packages/subagent-tax/tests/sink.test.mjs)
- [plugins/caveman/agents/cavecrew-builder.md](plugins/caveman/agents/cavecrew-builder.md)
- [plugins/caveman/agents/cavecrew-investigator.md](plugins/caveman/agents/cavecrew-investigator.md)
- [plugins/caveman/agents/cavecrew-reviewer.md](plugins/caveman/agents/cavecrew-reviewer.md)
- [plugins/caveman/skills/cavecrew/SKILL.md](plugins/caveman/skills/cavecrew/SKILL.md)
- [proxy/internal/repointel/index.go](proxy/internal/repointel/index.go)
- [proxy/internal/repointel/index_test.go](proxy/internal/repointel/index_test.go)
- [proxy/internal/repointel/symbols_nocgo.go](proxy/internal/repointel/symbols_nocgo.go)
- [shared/platform/redact/payload.go](shared/platform/redact/payload.go)
- [shared/platform/redact/payload_test.go](shared/platform/redact/payload_test.go)
- [shared/platform/redact/redact.go](shared/platform/redact/redact.go)
- [shared/platform/redact/redact_test.go](shared/platform/redact/redact_test.go)
- [shared/platform/redact/url_error_test.go](shared/platform/redact/url_error_test.go)
- [skills/cavecrew/README.md](skills/cavecrew/README.md)
- [skills/cavecrew/SKILL.md](skills/cavecrew/SKILL.md)
- [src/hooks/cavecrew-model-overrides.js](src/hooks/cavecrew-model-overrides.js)
- [tests/installer/gemini-agents.test.mjs](tests/installer/gemini-agents.test.mjs)
- [tests/test_cavecrew_model_overrides.js](tests/test_cavecrew_model_overrides.js)

</details>



Purpose and scope: This page covers the Cavecrew subagent orchestration ecosystem within caveman. It details the `skills/cavecrew` orchestration specification, the three specialized subagent presets (`cavecrew-investigator`, `cavecrew-builder`, and `cavecrew-reviewer`), the delegation mechanics under `agents/`, the runtime model override hook (`src/hooks/cavecrew-model-overrides.js`), and the telemetry/profiling architecture provided by FastContext explorers and the subagent-tax profiler.

---

## 1. Orchestration Skill (`skills/cavecrew`) & Delegation Model

The Cavecrew orchestration skill (`skills/cavecrew/SKILL.md`) governs when and how the main coding agent delegates tasks to specialized subagents instead of executing commands inline or invoking verbose default agents like Anthropic's `Explore` [skills/cavecrew/SKILL.md:1-10]().

### Delegation Decision Matrix
The orchestration skill defines a strict decision matrix to determine whether to delegate and to which preset:

| Task | Recommended Agent / Action |
|---|---|
| "Where is X defined / what calls Y / list uses of Z" | `cavecrew-investigator` [skills/cavecrew/SKILL.md:15]() |
| Same task, but including extensive architecture commentary | Vanilla `Explore` [skills/cavecrew/SKILL.md:16]() |
| Surgical edit, ≤2 files, scope obvious | `cavecrew-builder` [skills/cavecrew/SKILL.md:17]() |
| New feature / 3+ files / cross-cutting refactor | Main thread, or `feature-dev:code-architect` [skills/cavecrew/SKILL.md:18]() |
| Review diff, branch, or file for bugs | `cavecrew-reviewer` [skills/cavecrew/SKILL.md:19]() |
| Deep code review with rationale + alternatives | Vanilla `Code Reviewer` [skills/cavecrew/SKILL.md:20]() |

The core design principle is token efficiency: subagent tool results are injected verbatim into the main context. While a vanilla exploration tool returns thousands of tokens of prose, Cavecrew subagents return compressed `path:line` tables, preserving main context budgets across extended coding sessions [skills/cavecrew/SKILL.md:25-28]().

**Agent Dispatcher and Natural Language to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Prompt"]
        Skill["skills/cavecrew/SKILL.md"]
    end

    subgraph "CavecrewDispatcher"
        Inv["cavecrew-investigator"]
        Bld["cavecrew-builder"]
        Rev["cavecrew-reviewer"]
    end

    subgraph "CodeEntitySpace"
        Grep["Grep (Symbol Search)"]
        Glob["Glob (Path Expansion)"]
        Read["Read (File Ranges)"]
        Git["Git (Diff/Log)"]
    end

    User --> Skill
    Skill -->|"/investigate"| Inv
    Skill -->|"/build"| Bld
    Skill -->|"/review"| Rev

    Inv --> Grep
    Inv --> Glob
    Inv --> Read
    Bld --> Read
    Rev --> Git
```
Sources: [skills/cavecrew/SKILL.md:1-24](), [agents/cavecrew-investigator.md:31](), [agents/cavecrew-reviewer.md:43]()

---

## 2. Subagent Presets (Investigator, Builder, Reviewer)

Three distinct subagent presets handle discrete phases of development. Each operates in `ultracave` voice, omitting preamble, filler, and conversational pleasantries [agents/cavecrew-investigator.md:11](), [agents/cavecrew-reviewer.md:11]().

### `cavecrew-investigator`
- **Role:** Read-only code locator [agents/cavecrew-investigator.md:4]()
- **Model:** `haiku` [agents/cavecrew-investigator.md:8]()
- **Tools:** `Grep`, `Glob`, `Read`, and `Bash` (`git log -S`, `git grep`, `find`) [agents/cavecrew-investigator.md:31]()
- **Output Contract:** File-path-first tables with line numbers and backticked symbols, grouping hits under single-word headers (`Defs:`, `Refs:`, `Callers:`, `Tests:`) [agents/cavecrew-investigator.md:20-27]().

### `cavecrew-builder`
- **Role:** Surgical 1-2 file editor [skills/cavecrew/SKILL.md:17]()
- **Model:** `haiku` (or overridden) [plugins/caveman/agents/cavecrew-builder.md:8]()
- **Tools:** `Read`, `Edit`, `Write`, `Grep`, `Glob` (explicitly omits `Bash` to prevent untracked side effects) [test_cavecrew_model_overrides.js:82]()
- **Output Contract:** Returns a compact change receipt `<path:line-range> — <change description>` followed by verification status, or terminal status tokens (`too-big.`, `needs-confirm.`, `ambiguous.`, `regressed.`) [skills/cavecrew/SKILL.md:42-46]().

### `cavecrew-reviewer`
- **Role:** Diff, branch, and file bug auditor [agents/cavecrew-reviewer.md:4]()
- **Model:** `haiku` [agents/cavecrew-reviewer.md:8]()
- **Tools:** `Bash` restricted to `git diff`, `git log -p`, and `git show` [agents/cavecrew-reviewer.md:43]()
- **Output Contract:** Severity-tagged findings using emojis (`🔴 bug`, `🟡 risk`, `🔵 nit`, `❓ question`) in file-ascending order [agents/cavecrew-reviewer.md:15-32]().

Sources: [skills/cavecrew/SKILL.md:33-54](), [agents/cavecrew-investigator.md:1-56](), [agents/cavecrew-reviewer.md:1-47]()

---

## 3. Delegation Infrastructure & Model Overrides (`cavecrew-model-overrides.js`)

Subagent frontmatter definitions reside in `agents/` (and are mirrored to `plugins/caveman/agents/`). To allow users to pin specific models per agent without shadowing entire repository files, the system invokes `src/hooks/cavecrew-model-overrides.js` during session startup (`SessionStart`) [src/hooks/cavecrew-model-overrides.js:1-10]().

### Environment Configuration
The hook inspects environmental variables to determine target models [src/hooks/cavecrew-model-overrides.js:23-27]():
- `CAVECREW_REVIEWER_MODEL` → patches `agents/cavecrew-reviewer.md` [src/hooks/cavecrew-model-overrides.js:8]()
- `CAVECREW_BUILDER_MODEL` → patches `agents/cavecrew-builder.md` [src/hooks/cavecrew-model-overrides.js:9]()
- `CAVECREW_INVESTIGATOR_MODEL` → patches `agents/cavecrew-investigator.md` [src/hooks/cavecrew-model-overrides.js:10]()

### Implementation Details & Safety Guards
The override script implements several safety mechanisms:
1. **Source Checkout Protection (`insideGitWorkTree`)**: If the plugin root resides inside a git working tree (e.g. during local development of caveman itself), overrides are bypassed so that repository files are not inadvertently dirtied [src/hooks/cavecrew-model-overrides.js:89-108]().
2. **Sanitized Frontmatter Patching (`patchFrontmatterModel`)**: Validates model strings against control characters and Unicode line-break codepoints (`U+0085`, `U+2028`, `U+2029`) before modifying YAML boundaries [src/hooks/cavecrew-model-overrides.js:48-53]().
3. **Atomic File Writes**: Writes updates to a sibling temporary file (`.caveman-tmp-<pid>`) and performs an atomic `renameSync` while preserving original file permissions [src/hooks/cavecrew-model-overrides.js:141-146]().

**Model Patching Data Flow**
```mermaid
sequenceDiagram
    participant Env as Environment
    participant Hook as src/hooks/cavecrew-model-overrides.js
    participant AgentFile as agents/cavecrew-*.md

    Env->>Hook: CAVECREW_BUILDER_MODEL="sonnet"
    Hook->>Hook: insideGitWorkTree() check
    Hook->>AgentFile: fs.readFileSync()
    Hook->>Hook: patchFrontmatterModel()
    Note over Hook: Replace or insert model line in YAML
    Hook->>AgentFile: Atomic write & renameSync()
```
Sources: [src/hooks/cavecrew-model-overrides.js:1-157]()

---

## 4. FastContext Explorer & Subagent-Tax Profiler

To quantify the efficiency gains of delegating to compressed subagents rather than consuming main thread context, caveman includes the subagent-tax profiler (`packages/subagent-tax/`) [packages/subagent-tax/lib/sink.mjs]().

### Profiling Token Sinks
The profiler tracks context bloat across sessions by measuring:
- **Subagent Delegation Overhead**: Ratio of raw tool response tokens vs. compressed output tokens returned to the main thread [skills/cavecrew/SKILL.md:25-28]().
- **Context Sink Detection**: Identifying recursive exploration loops where uncompressed prose exhausts prompt windows.
- **FastContext Explorer Integration**: Bundles repository metadata and evidence bundles (via `repointel`) to feed concise context handles (`ccr://`) to subagents rather than dumping full file trees [proxy/internal/repointel/index.go:1-46]().

Sources: [packages/subagent-tax/lib/sink.mjs](), [proxy/internal/repointel/index.go:1-56]()

---

# Page: caveman-compress Skill

# caveman-compress Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/caveman.skill](dist/caveman.skill)
- [plugins/caveman/skills/caveman-compress/SKILL.md](plugins/caveman/skills/caveman-compress/SKILL.md)
- [plugins/caveman/skills/caveman-compress/scripts/benchmark.py](plugins/caveman/skills/caveman-compress/scripts/benchmark.py)
- [plugins/caveman/skills/caveman-compress/scripts/cli.py](plugins/caveman/skills/caveman-compress/scripts/cli.py)
- [plugins/caveman/skills/caveman-compress/scripts/compress.py](plugins/caveman/skills/caveman-compress/scripts/compress.py)
- [plugins/caveman/skills/caveman-compress/scripts/detect.py](plugins/caveman/skills/caveman-compress/scripts/detect.py)
- [plugins/caveman/skills/caveman-compress/scripts/validate.py](plugins/caveman/skills/caveman-compress/scripts/validate.py)
- [skills/caveman-compress/README.md](skills/caveman-compress/README.md)
- [skills/caveman-compress/SECURITY.md](skills/caveman-compress/SECURITY.md)
- [skills/caveman-compress/SKILL.md](skills/caveman-compress/SKILL.md)
- [skills/caveman-compress/scripts/benchmark.py](skills/caveman-compress/scripts/benchmark.py)
- [skills/caveman-compress/scripts/cli.py](skills/caveman-compress/scripts/cli.py)
- [skills/caveman-compress/scripts/compress.py](skills/caveman-compress/scripts/compress.py)
- [skills/caveman-compress/scripts/detect.py](skills/caveman-compress/scripts/detect.py)
- [skills/caveman-compress/scripts/validate.py](skills/caveman-compress/scripts/validate.py)
- [tests/test_call_claude_streaming.py](tests/test_call_claude_streaming.py)
- [tests/test_compress_cli.py](tests/test_compress_cli.py)
- [tests/test_compress_concurrency.py](tests/test_compress_concurrency.py)
- [tests/test_compress_frontmatter.py](tests/test_compress_frontmatter.py)
- [tests/test_compress_hub_scan.py](tests/test_compress_hub_scan.py)
- [tests/test_compress_safety.py](tests/test_compress_safety.py)
- [tests/test_detect.py](tests/test_detect.py)
- [tests/test_validate_inline.py](tests/test_validate_inline.py)

</details>



The `caveman-compress` skill is a Python-based memory-file compression orchestrator designed to reduce token overhead for AI coding agents by shortening natural-language documentation files (such as `CLAUDE.md`, todo lists, and project notes) into a concise "caveman-speak" register while maintaining technical anchors and structural integrity [skills/caveman-compress/README.md:13-18](), [skills/caveman-compress/SKILL.md:15-16]().

## Overview & Architecture

The skill pipeline consists of four primary Python modules located in `skills/caveman-compress/scripts/`: `cli.py` (entrypoint and argument parser), `detect.py` (file type and skip classification), `compress.py` (orchestration, locking, API dispatch, backups, and retries), and `validate.py` (structural, inline code, path, and URL verification).

**Diagram: Compression Execution Flow**
```mermaid
graph TD
    A["cli.py: main()"] --> B["detect.py: detect_file_type()"]
    B -- "Valid (Prose/Markdown)" --> C["compress.py: file_lock()"]
    B -- "Invalid (Code/Config)" --> Exit["Exit (Skip File)"]
    C --> D["compress.py: compress_file()"]
    D --> E["validate.py: validate()"]
    E -- "Passed" --> F["compress.py: write_text_atomic()"]
    F --> G["Write .original.md Backup & Overwrite"]
    E -- "Failed" --> H["compress.py: Targeted Fix Prompt"]
    H --> E
    H -- "Max Retries (2) Exceeded" --> I["Abort & Report Error"]
```
*Sources: [skills/caveman-compress/README.md:153-178](), [skills/caveman-compress/scripts/compress.py:1-7](), [skills/caveman-compress/scripts/validate.py:1-5]()*

### Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph "NaturalLanguageSpace[SKILL.md Specifications]"
        R1["Sensitive Path Denylist"]
        R2["Preserve Code Blocks & Inline Spans"]
        R3["YAML Frontmatter Preservation"]
        R4["Targeted-Fix Retry Loop"]
    end

    subgraph "CodeEntitySpace[Python Module Implementation]"
        S1["compress.py: SENSITIVE_BASENAME_REGEX"]
        S2["validate.py: extract_code_blocks() & extract_inline_codes()"]
        S3["compress.py: split_frontmatter()"]
        S4["compress.py: compress_file() (Max 2 Retries)"]
    end

    R1 -.-> S1
    R2 -.-> S2
    R3 -.-> S3
    R4 -.-> S4
```
*Sources: [skills/caveman-compress/SKILL.md:41-68](), [skills/caveman-compress/scripts/compress.py:53-85](), [skills/caveman-compress/scripts/validate.py:68-120]()*

---

## Core Modules & Implementation

### 1. Detection (`detect.py`)
`detect.py` classifies target files before token consumption occurs. It enforces structural boundaries by whitelisting natural-language formats (`.md`, `.mdc`, `.txt`, `.rst`, `.typ`, `.typst`, `.tex`, and extensionless files) while explicitly rejecting code, configuration, lock, and binary files (`.py`, `.js`, `.ts`, `.json`, `.yaml`, `.toml`, `.env`, `.lock`) [skills/caveman-compress/README.md:144-152]().

### 2. Orchestration & Locking (`compress.py`)
`compress.py` manages the core lifecycle: reading input files, stripping and restoring YAML frontmatter via `split_frontmatter` [skills/caveman-compress/scripts/compress.py:53-65](), invoking model providers, validating outputs, and writing results.

#### Cross-Session Locking
To prevent concurrent runs from interleaving reads and writes, `compress.py` implements a cross-session file locking mechanism (`file_lock`) that serializes access per file parent directory and stem [tests/test_compress_concurrency.py:1-4](). On POSIX systems, it uses `fcntl.flock`, whereas on Windows (`_IS_WINDOWS`), it utilizes `msvcrt.locking` [skills/caveman-compress/scripts/compress.py:30-34]().

*Sources: [skills/caveman-compress/scripts/compress.py:30-65](), [tests/test_compress_concurrency.py:1-123]()`

### 3. Out-of-Tree Backups
Original files are never overwritten without a backup. To prevent skill auto-loaders from re-ingesting `.original.md` backups as live project documents, backups are stored out-of-tree in a platform-specific data directory (`$XDG_DATA_HOME/caveman-compress/backups/` or `%LOCALAPPDATA%\caveman-compress\backups\`) [skills/caveman-compress/README.md:30-36]().

To resolve collisions where multiple repositories contain identically named files (e.g., `~/.claude/CLAUDE.md` and `some-repo/.claude/CLAUDE.md`), `backup_dir_for` keys directories on a 12-character SHA-256 digest of the file's resolved parent path [skills/caveman-compress/scripts/compress.py:139-156]().

```python
def backup_dir_for(filepath: Path) -> Path:
    parent = Path(filepath).resolve().parent
    digest = hashlib.sha256(str(parent).encode("utf-8")).hexdigest()[:12]
    return _state_base_dir("backups") / f"{parent.name or 'root'}-{digest}"
```
*Sources: [skills/caveman-compress/scripts/compress.py:139-156](), [tests/test_compress_safety.py:76-105]()*

### 4. Validation Engine (`validate.py`)
`validate.py` inspects compressed text against original bytes without consuming LLM tokens [skills/caveman-compress/README.md:158-168](). It ensures that:
*   **Headings** match exactly (`extract_headings`) [skills/caveman-compress/scripts/validate.py:64-65]().
*   **Fenced and indented code blocks** (CommonMark 4-space rules) are preserved positionally (`extract_code_blocks`, `extract_indented_code_blocks`) [skills/caveman-compress/scripts/validate.py:68-140]().
*   **Inline code spans** remain unaltered (`extract_inline_codes`) [tests/test_validate_inline.py:63-78]().
*   **URLs and definite file paths** are preserved (`URL_REGEX`, `DEFINITE_PATH_REGEX`) [skills/caveman-compress/scripts/validate.py:6-40]().

*Sources: [skills/caveman-compress/scripts/validate.py:1-172](), [tests/test_validate_inline.py:1-149]()*

---

## Security & Threat Model

### Sensitive-Path Denylist
Before reading or processing any file, `compress.py` checks target paths against `SENSITIVE_BASENAME_REGEX` and `SENSITIVE_PATH_COMPONENTS` to intercept credential files (`.env`, `.netrc`, `credentials.md`, `id_rsa`, `.pem`, etc.) before raw bytes can cross third-party API boundaries [skills/caveman-compress/scripts/compress.py:67-91]().

Additionally, `find_credential` scans file contents for unambiguous token shapes (such as private key blocks, AWS access keys, GitHub/GitLab tokens, and API keys) [skills/caveman-compress/scripts/compress.py:97-125]().

```python
CREDENTIAL_PATTERNS = (
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{32,}")),
    ("OpenAI API key", re.compile(r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{40,}")),
)
```
*Sources: [skills/caveman-compress/scripts/compress.py:97-113]()*

### Snyk High Risk Rating & Threat Posture
`caveman-compress` is flagged with a Snyk High Risk rating due to static analysis heuristics detecting `subprocess.run()` usage and local file I/O operations [skills/caveman-compress/SECURITY.md:3-10](). 

*   **Subprocess Execution:** When `ANTHROPIC_API_KEY` is absent, the skill falls back to the `claude` CLI or `opencode run` via fixed argument lists without shell interpolation (`shell=False`) [skills/caveman-compress/SECURITY.md:9]().
*   **Opencode Isolation:** When executing via `opencode`, the skill runs with `--standalone --agent caveman-compress` and sets `OPENCODE_CONFIG_CONTENT` with `"*": "deny"` to strip all tools (shell, file edits, web fetch, MCP servers) from the agent session [skills/caveman-compress/SECURITY.md:11]().
*   **File Size Safeguard:** Files exceeding 500KB are rejected immediately before any API or subprocess invocation [skills/caveman-compress/SECURITY.md:32-33]().

*Sources: [skills/caveman-compress/SECURITY.md:1-41]()*

---

# Page: Infrastructure, CI/CD & Operations

# Infrastructure, CI/CD & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-conformance.yml](.github/workflows/agent-conformance.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/engine-ci.yml](.github/workflows/engine-ci.yml)
- [.github/workflows/middleware-canary.yml](.github/workflows/middleware-canary.yml)
- [.github/workflows/middleware-conformance.yml](.github/workflows/middleware-conformance.yml)
- [.github/workflows/middleware-python.yml](.github/workflows/middleware-python.yml)
- [.github/workflows/provider-catalog.yml](.github/workflows/provider-catalog.yml)
- [.github/workflows/release-packages.yml](.github/workflows/release-packages.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)

</details>



This page provides an overview of the infrastructure, continuous integration pipelines, deployment manifests, security posture, and operations supporting the `caveman` monorepo. The project relies on a comprehensive suite of GitHub Actions workflows, cross-platform release builders, multi-environment deployments, and strict security controls to maintain reliability across its TypeScript, Python, and Go codebases.

For detailed information, see the respective child pages:
- [CI Workflows & Agent Conformance](#10.1)
- [Deployment & Supabase Backend](#10.2)
- [Security & Privacy](#10.3)
- [Contributing & Documentation Site](#10.4)

---

## 10.1. CI Workflows & Agent Conformance

The `.github/workflows/` directory houses automated pipelines that validate core engine compilation, multi-OS installer logic, framework middleware compatibility, and agent protocol conformance. Workflows such as `ci.yml` [.github/workflows/ci.yml:1-40](), `engine-ci.yml` [.github/workflows/engine-ci.yml:1-30](), and `agent-conformance.yml` [.github/workflows/agent-conformance.yml:1-45]() enforce strict pre-merge gates.

The agent conformance pipeline verifies that all shipped agent profiles match pinned binary probes and track upstream version drift [.github/workflows/agent-conformance.yml:57-110](). Other automated lanes handle OpenSSF Scorecard evaluation [.github/workflows/scorecard.yml:1-20](), CodeQL security analysis [.github/workflows/codeql.yml:1-25](), dependency supply-chain audits [.github/workflows/supply-chain.yml:1-35](), and nightly canary tests for TypeScript and Python framework adapters [.github/workflows/middleware-python.yml:138-150](), [.github/workflows/middleware-canary.yml:1-25]().

Title: "CI Pipeline and Agent Conformance Architecture"
```mermaid
graph TD
    subgraph "Natural Language & Config Source"
        A["agents/agents.json"]
        B["go.mod"]
        C["packages/cli/src/agents.generated.ts"]
    end

    subgraph "CI Workflow Entity Space"
        D["agent-conformance.yml"]
        E["engine-ci.yml"]
        F["ci.yml"]
        G["supply-chain.yml"]
    end

    subgraph "Execution & Validation Targets"
        H["agent-compression-conformance.runtime.mjs"]
        I["go build ./... & go test ./..."]
        J["setup-real.e2e.mjs"]
        K["govulncheck & pip-audit"]
    end

    A --> D
    C --> D
    B --> E
    D -- "Probes Shipped Profiles" --> H
    E -- "Runs Go Engine Tests" --> I
    F -- "Cross-OS First-Run e2e" --> J
    G -- "Scans Vulnerabilities" --> K
```
Sources: [.github/workflows/agent-conformance.yml:1-110](), [.github/workflows/engine-ci.yml:1-31](), [.github/workflows/ci.yml:1-78](), [.github/workflows/supply-chain.yml:1-42]()

For deep dives into workflow triggers, pinned binary probes, drift reporting, release-packages, and middleware canaries, see [CI Workflows & Agent Conformance](#10.1).

---

## 10.2. Deployment & Supabase Backend

Server-side operations, containerized proxy runtimes, and telemetry ingestion functions are managed via the `deploy/` and `supabase/` directories. The repository supplies Docker Compose specifications, high-availability Kubernetes manifests, and AWS ECS configurations to support scalable deployments of the `caveman-proxy` gateway.

The Supabase backend folder contains database migrations and serverless edge functions designed for handling cloud-sync blocks, user session data, and CLI telemetry ingestion under strict consent controls.

Title: "Deployment & Backend Service Topology"
```mermaid
graph LR
    subgraph "Deployment Manifests"
        A["deploy/docker-compose.yml"]
        B["deploy/kubernetes/"]
        C["deploy/aws-ecs/"]
    end

    subgraph "Runtime & Backend Entities"
        D["proxy/cmd/caveman-proxy"]
        E["supabase/migrations/"]
        F["supabase/functions/"]
    end

    A -- "Spawns Container" --> D
    B -- "Orchestrates Pods" --> D
    C -- "Deploys Service" --> D
    E -- "Applies Schema" --> F
    F -- "Ingests Telemetry" --> D
```
Sources: [.github/workflows/engine-ci.yml:51-51](), [proxy/cmd/caveman-proxy]()

For complete details on container orchestration, migration scripts, and edge function configurations, see [Deployment & Supabase Backend](#10.2).

---

## 10.3. Security & Privacy

Security constraints, threat modeling, and telemetry privacy rules are defined in `SECURITY.md` alongside codebase-level protection mechanisms. The architecture implements strict Server-Side Request Forgery (SSRF) guards, sensitive payload redaction routines, and secure home directory Access Control Lists (ACLs) to protect local credentials.

Binary releases are cryptographically signed and verified during automated distribution, ensuring supply-chain integrity from compilation to local installation. Telemetry collection adheres to an explicit consent model, maintaining user privacy posture across all host integrations.

Title: "Security Guard and Redaction Pipeline"
```mermaid
graph TD
    subgraph "Input Vectors"
        A["LLM Prompt / User Input"]
        B["CLI Telemetry Payload"]
    end

    subgraph "Security & Privacy Code Space"
        C["shared/platform (ssrf.go/redact.go)"]
        D["SECURITY.md Threat Model"]
        E["Owned Installs & Secure ACLs"]
    end

    subgraph "Protected Output"
        F["Redacted Secure Request"]
        G["Consent-Gated Telemetry"]
    end

    A --> C
    C --> F
    B --> D
    D --> E
    E --> G
```
Sources: [shared/platform/]()

For comprehensive vulnerability reporting procedures, credential handling specs, and privacy controls, see [Security & Privacy](#10.3).

---

## 10.4. Contributing & Documentation Site

Community contributions are managed via the `CONTRIBUTING.md` guidelines and issue templates, enforcing a strict "Single Source of Truth" editing rule where master prompt definitions and agent templates reside in primary source trees before propagation.

The documentation site (`docs/`) contains technical references, architecture asset charts, and guide materials deployed automatically via GitHub Pages. Automated link checkers and build tests ensure reference integrity across documentation versions.

Title: "Documentation & Contribution Workflow"
```mermaid
graph TD
    subgraph "Authoring Space"
        A["CONTRIBUTING.md"]
        B["docs/ Technical Reference"]
        C["skills/ Source Files"]
    end

    subgraph "Automation & Verification"
        D["GitHub Actions Sync Rules"]
        E["GitHub Pages Deployment"]
        F["Doc Link Verification"]
    end

    A --> C
    C --> D
    D --> B
    B --> F
    F --> E
```
Sources: [CONTRIBUTING.md:1-48]()

For information on the contribution workflow, DCO sign-offs, split-licensing (MIT vs BSL-1.1), and documentation maintenance, see [Contributing & Documentation Site](#10.4).

---

# Page: CI Workflows & Agent Conformance

# CI Workflows & Agent Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/scripts/verify-codex-route.mjs](.github/scripts/verify-codex-route.mjs)
- [.github/workflows/agent-conformance.yml](.github/workflows/agent-conformance.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/engine-ci.yml](.github/workflows/engine-ci.yml)
- [.github/workflows/middleware-canary.yml](.github/workflows/middleware-canary.yml)
- [.github/workflows/middleware-conformance.yml](.github/workflows/middleware-conformance.yml)
- [.github/workflows/middleware-python.yml](.github/workflows/middleware-python.yml)
- [.github/workflows/provider-catalog.yml](.github/workflows/provider-catalog.yml)
- [.github/workflows/release-packages.yml](.github/workflows/release-packages.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)
- [.github/workflows/sync-skill.yml](.github/workflows/sync-skill.yml)
- [.github/workflows/verify-codex.yml](.github/workflows/verify-codex.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/drift-report.mjs](agents/drift-report.mjs)
- [agents/probe-installed.mjs](agents/probe-installed.mjs)
- [agents/version.mjs](agents/version.mjs)
- [packages/pi-extension/src/provider-compat.ts](packages/pi-extension/src/provider-compat.ts)
- [packages/pi-extension/tests/provider-compat.runtime.mjs](packages/pi-extension/tests/provider-compat.runtime.mjs)
- [scripts/test-windows-compat.mjs](scripts/test-windows-compat.mjs)
- [tests/installer/agent-registry-compile.test.mjs](tests/installer/agent-registry-compile.test.mjs)
- [tests/installer/agent-registry-drift.test.mjs](tests/installer/agent-registry-drift.test.mjs)
- [tests/installer/provider-skills-integration.test.mjs](tests/installer/provider-skills-integration.test.mjs)

</details>



## Purpose and Scope

The `caveman` repository maintains a comprehensive automated CI/CD and conformance infrastructure across GitHub Actions workflows (`.github/workflows/`), verification scripts, and release runners. This infrastructure guarantees cross-platform compatibility (Linux, macOS, Windows), verifies correct integration across over 30 coding agents, enforces strict binary compression and schema invariants, and automates multi-ecosystem package publishing and drift reporting.

Sources: [[.github/workflows/ci.yml:1-53]](), [[.github/workflows/engine-ci.yml:1-44]](), [[.github/workflows/agent-conformance.yml:1-45]]()

---

## Core CI Pipelines (`ci.yml`, `engine-ci.yml`)

The primary CI suites are split into general integration workflows (`ci.yml`) and engine/Go-specific pipelines (`engine-ci.yml`). 

### Pipeline Components & Test Lanes
*   **Go Engine & Vet (`engine-ci.yml`)**: Compiles the Go codebase, runs `go vet`, and executes the complete test suite across packages using `go test ./...` [[.github/workflows/engine-ci.yml:18-31]]().
*   **Release Shape (`engine-ci.yml`)**: Builds Linux/AMD64 release binaries using pinned `zig` toolchain integration, verifying that binaries are statically linked via `file` inspection and running release-shape tests [[.github/workflows/engine-ci.yml:41-74]]().
*   **Middleware Postgres Store (`engine-ci.yml`)**: Spins up a real `postgres:17-alpine` service container to execute race-enabled store and middleware integration suites in `proxy/internal/store/...` and `proxy/internal/middleware/...` [[.github/workflows/engine-ci.yml:78-105]]().
*   **Node & Cross-Platform First-Run (`ci.yml`)**: Tests the Node floor (Node 18/22), installer test suites (`tests/installer/*.test.mjs`), and executes real end-to-end setups (`packages/cli/tests/setup-real.e2e.mjs`) across Windows, macOS, and Ubuntu [[.github/workflows/ci.yml:20-78]]().
*   **Windows PowerShell Contract (`ci.yml`)**: Validates PowerShell script syntax via `[System.Management.Automation.Language.Parser]`, executes platform path tests, and verifies hook command compatibility under real Git Bash shells [[.github/workflows/ci.yml:95-152]]().

```mermaid
graph TD
    subgraph "Natural Language Space (Triggers)"
        "PR_OR_PUSH[Pull Request / Push to Main]" -- "Dispatches" --> "ENGINE_CI[.github/workflows/engine-ci.yml]"
        "PR_OR_PUSH" -- "Dispatches" --> "CI[.github/workflows/ci.yml]"
    end

    subgraph "Code Entity Space (Execution Lanes)"
        "ENGINE_CI" --> "GO_JOB[go test ./...]"
        "ENGINE_CI" --> "RELEASE_SHAPE[scripts/build-release-binaries.mjs]"
        "ENGINE_CI" --> "PG_JOB[postgres:17-alpine store tests]"
        
        "CI" --> "NODE_JOB[node tests/installer/*.test.mjs]"
        "CI" --> "FIRST_RUN[packages/cli/tests/setup-real.e2e.mjs]"
        "CI" --> "WIN_PS[Windows PowerShell & Git Bash tests]"
    end
```
Sources: [[.github/workflows/ci.yml:1-152]](), [[.github/workflows/engine-ci.yml:1-105]]()

---

## Agent Conformance & Drift Detection (`agent-conformance.yml`, `drift-report.mjs`)

The `agent-conformance` workflow executes nightly or via workflow dispatch to ensure compatibility with upstream coding agents (`aider`, `claude`, `codex`, `gemini`, `hermes`, `kilo`, `openclaw`, `opencode`, `pi`, `qwen`) [[.github/workflows/agent-conformance.yml:1-110]]().

### Implementation Mechanics
1.  **Registry Validation**: Validates `agents/agents.json` compilation against generated TypeScript definitions via `node agents/compile.mjs` [[.github/workflows/agent-conformance.yml:26-29]]().
2.  **Pinned Probe Coverage**: Ensures every shipped profile in `agents/agents.json` has a corresponding pinned installation test in `.github/workflows/agent-conformance.yml` [[.github/workflows/agent-conformance.yml:30-45]]().
3.  **Real Compression Conformance**: Builds the Go proxy binary (`proxy/cmd/caveman-proxy`) and runs the runtime test suite `packages/cli/tests/agent-compression-conformance.runtime.mjs` [[.github/workflows/agent-conformance.yml:46-55]]().
4.  **Drift Reporting (`agents/drift-report.mjs`)**: Parses probe JSON artifacts, compares observed binary versions against pinned `tested_agent_version` fields using semver comparison (`agents/version.mjs`), and idempotently manages GitHub issues for drifted or broken toolchains [[.github/workflows/agent-conformance.yml:109-141]](), [[agents/drift-report.mjs:1-135]](), [[tests/installer/agent-registry-drift.test.mjs:1-96]]().

```mermaid
graph TD
    subgraph "Natural Language Space (Scheduling)"
        "Cron_Schedule" -- "Triggers" --> "AGENT_CONF[.github/workflows/agent-conformance.yml]"
    end

    subgraph "Code Entity Space (Probing & Reporting)"
        "AGENT_CONF" -- "Executes" --> "PROBE_INSTALLED[agents/probe-installed.mjs]"
        "PROBE_INSTALLED" -- "Reads" --> "AGENTS_JSON[agents/agents.json]"
        "PROBE_INSTALLED" -- "Generates JSON" --> "PROBE_ARTIFACT[probe-strict.json]"
        "PROBE_ARTIFACT" -- "Passed to" --> "DRIFT_REPORT[agents/drift-report.mjs]"
        "DRIFT_REPORT" -- "Compares version via" --> "CMP_VERSION[agents/version.mjs]"
        "DRIFT_REPORT" -- "Opens/Updates Issue via" --> "GH_CLI[GitHub CLI gh issues]"
    end
```
Sources: [[.github/workflows/agent-conformance.yml:1-141]](), [[agents/drift-report.mjs:1-135]](), [[tests/installer/agent-registry-drift.test.mjs:1-96]]()

---

## Codex Profile Route Verification (`verify-codex.yml`)

The `verify-codex.yml` workflow focuses on Windows-specific routing invariants for the OpenAI Codex profile (`agents/profiles/codex.json`) [[.github/workflows/verify-codex.yml:1-33]](). It reads the pinned Codex version, installs the isolated upstream binary (`@openai/codex`), validates probe results strictly without drift allowances, and executes real routing verification scripts (`.github/scripts/verify-codex-route.mjs`) while uploading diagnostic artifacts on failure [[.github/workflows/verify-codex.yml:34-66]]().

Sources: [[.github/workflows/verify-codex.yml:1-66]]()

---

## Package Releases & Middleware Canaries (`release-packages.yml`, `middleware-python.yml`)

### Release Tag Parsing & Verification
`release-packages.yml` triggers on semantic version tags (`sdk-ts-v*`, `sdk-python-v*`, `middleware-ts-v*`, `middleware-python-v*`, `pi-v*`, `contracts-v*`, `cli-v*`) [[.github/workflows/release-packages.yml:1-13]](). It enforces strict tag validation via GitHub API checks:
*   Requires tags to be annotated and cryptographically verified by GitHub [[.github/workflows/release-packages.yml:39-48]]().
*   Ensures the target commit is an ancestor of `origin/main` [[.github/workflows/release-packages.yml:49-51]]().
*   Asserts exact version parity between the tag string and package metadata (`package.json` or `pyproject.toml`) [[.github/workflows/release-packages.yml:58-137]]().
*   Extracts changelog excerpts from `CHANGELOG.md` to populate automated GitHub release notes [[.github/workflows/release-packages.yml:138-156]]().

### Middleware Framework Canaries
`middleware-python.yml` tests Python SDK and middleware adapters (`langchain`, `openai`, `anthropic`, `litellm`, `google`, `strands`, `agno`, `crewai`, `pydantic-ai`, `autogen`, `llama-index`, `mcp`, `asgi`) across constraint floors and latest lanes (Python 3.11 through 3.14) [[.github/workflows/middleware-python.yml:1-111]](). Unconstrained nightly canaries verify framework compatibility against upstream releases [[.github/workflows/middleware-python.yml:138-150]]().

Sources: [[.github/workflows/release-packages.yml:1-156]](), [[.github/workflows/middleware-python.yml:1-150]]()

---

## SKILL.md Sync Automation (`sync-skill.yml`)

The `sync-skill.yml` workflow implements a single-source-of-truth replication pattern for prompt specifications and subagent rules [[.github/workflows/sync-skill.yml:1-15]]().

### Execution Lifecycle & Path Filters
Triggered on pushes to `main` modifying core skill definitions (`skills/caveman/SKILL.md`, `skills/ultracave/SKILL.md`, `skills/megacave/SKILL.md`, `skills/cavecrew/SKILL.md`, `agents/cavecrew-*.md`, or `skills/caveman-compress/`) [[.github/workflows/sync-skill.yml:1-14]]().

| Step Name | Implementation / Command | Purpose |
| :--- | :--- | :--- |
| **Pull Latest** | `git pull --rebase origin main` | Reconciles HEAD and avoids push rejections [[.github/workflows/sync-skill.yml:30-34]](). |
| **Sync Copies** | `cp ...` | Replicates authoritative `SKILL.md` files to `plugins/caveman/` and subagent directories [[.github/workflows/sync-skill.yml:36-59]](). |
| **ZIP Rebuild** | `mkdir -p dist && rm -f dist/caveman.skill && cd skills && zip -r ../dist/caveman.skill caveman/` | Rebuilds the binary distribution archive cleanly [[.github/workflows/sync-skill.yml:60-65]](). |
| **Commit & Push** | `git commit -m "chore: sync SKILL.md copies [skip ci]"` | Pushes synchronized state back to `main` without triggering recursive CI runs [[.github/workflows/sync-skill.yml:67-87]](). |

Sources: [[.github/workflows/sync-skill.yml:1-87]](), [[CONTRIBUTING.md:42-53]]()

---

## Security Analysis Workflows (`codeql.yml`)

`codeql.yml` performs scheduled and PR-gated security analysis using GitHub's CodeQL engine [[.github/workflows/codeql.yml:1-20]](). It analyzes four distinct language matrices:
*   **Go**: Manual build mode compiling modules via `go build ./...` [[.github/workflows/codeql.yml:32-33, 52-54]]().
*   **JavaScript/TypeScript**: None build mode [[.github/workflows/codeql.yml:34-35]]().
*   **Python**: None build mode [[.github/workflows/codeql.yml:36-37]]().
*   **Actions**: None build mode for workflow file inspection [[.github/workflows/codeql.yml:38-39]]().

Sources: [[.github/workflows/codeql.yml:1-58]]()

---

# Page: Deployment & Supabase Backend

# Deployment & Supabase Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.blocks/release-smoke.py](.blocks/release-smoke.py)
- [Dockerfile](Dockerfile)
- [LICENSING.md](LICENSING.md)
- [deploy/aws-ecs-task-definition.json](deploy/aws-ecs-task-definition.json)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [deploy/kubernetes-ha.yaml](deploy/kubernetes-ha.yaml)
- [deploy/kubernetes.yaml](deploy/kubernetes.yaml)
- [docs/technical/deploy.md](docs/technical/deploy.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [scripts/build-release-binaries.mjs](scripts/build-release-binaries.mjs)
- [supabase/config.toml](supabase/config.toml)
- [supabase/functions/blocks-telemetry/index.ts](supabase/functions/blocks-telemetry/index.ts)
- [supabase/functions/blocks-telemetry/ingest.test.ts](supabase/functions/blocks-telemetry/ingest.test.ts)
- [supabase/functions/blocks-telemetry/ingest.ts](supabase/functions/blocks-telemetry/ingest.ts)
- [supabase/migrations/20261003230000_blocks_telemetry.sql](supabase/migrations/20261003230000_blocks_telemetry.sql)
- [supabase/migrations/20261003230100_blocks_telemetry_analytics.sql](supabase/migrations/20261003230100_blocks_telemetry_analytics.sql)
- [supabase/migrations/20261012230000_blocks_telemetry_scripts_bytes_limits.sql](supabase/migrations/20261012230000_blocks_telemetry_scripts_bytes_limits.sql)
- [tests/installer/release-binaries.test.mjs](tests/installer/release-binaries.test.mjs)

</details>



## Purpose & Scope
This page details the deployment infrastructure, containerization pipelines, cluster orchestration manifests, and cloud-backed telemetry storage for `caveman`. It covers multi-stage builds via `Dockerfile`, single-node Docker Compose setups, production Kubernetes deployments (both single-replica and Highly Available variants with PostgreSQL persistence), AWS ECS Fargate task definitions, and Supabase database migrations and Edge Functions handling client telemetry ingestion.

Sources: [Dockerfile:1-84](), [docs/technical/deploy.md:1-158]()

---

## 1. Container Build & Packaging (`Dockerfile`)

The container image for `caveman-proxy` utilizes a multi-stage build pattern running on the builder's architecture to cross-compile via the Go toolchain [Dockerfile:3-11](). 

### Build Stages & Runtime Security
1. **Build Stage (`golang:1.27.3-alpine`)**: Downloads Go modules with caching mounts and compiles the proxy binary [Dockerfile:8-38]() with `-trimpath -buildvcs=false` and version stamping via `-ldflags "-s -w -X main.version=$VERSION"` [Dockerfile:34-35](). It also pulls third-party licenses using `go-licenses` [Dockerfile:44-48]().
2. **Runtime Stage (`gcr.io/distroless/static-debian12:nonroot`)**: Provides a minimal static environment with CA roots for outbound TLS, containing no shell or package manager [Dockerfile:50-52](). It executes under unprivileged user `nonroot` (UID `65532`) [Dockerfile:52,75]().

```mermaid
title "Container Compilation and Packaging Flow"
graph TD
    A["golang:1.27.3-alpine"] -->|"go build -trimpath"| B["caveman-proxy Binary"]
    C["go-licenses"] -->|"save paths"| D["/out/licenses/third_party"]
    B --> E["gcr.io/distroless/static-debian12:nonroot"]
    D --> E
    E --> F["USER nonroot (UID 65532)"]
    F --> G["CAVEMAN_HOME=/data"]

    subgraph "Build Phase"
    A
    B
    C
    D
    end

    subgraph "Runtime Phase"
    E
    F
    G
    end
```
Sources: [Dockerfile:1-84]()

---

## 2. Single-Node & Docker Compose Deployment

Running `caveman-proxy` as a shared team service requires shifting provider credentials and state storage from local developer environments to a centralized container server [docs/technical/deploy.md:3-6]().

### Configuration & Authentication Matrix
* **Listen Address**: Configured to `0.0.0.0:8787` using `CAVEMAN_LISTEN` [docs/technical/deploy.md:12]() (or `listen:` in config). Non-loopback addresses require an inbound authentication token or middleware identity source at startup.
* **Inbound Auth**: Enforced via `CAVEMAN_AUTH_TOKEN`. Clients supply credentials using either header:
  ```text
  x-cave-api-key: <token>
  Authorization: Bearer <token>
  ```
  The proxy strips these headers before contacting upstream providers [docs/technical/deploy.md:37-45]().

### Docker Compose Architecture
`deploy/docker-compose.yml` mounts local data directories and allows switching state storage from SQLite (under `/data`) to a dedicated PostgreSQL service using Docker Compose profiles [docs/technical/deploy.md:96-124]().

```mermaid
title "Docker Compose Shared Proxy Service Routing"
graph LR
    Client["Dev Agent / CLI"] -->|"x-cave-api-key"| Proxy["caveman-proxy Container"]
    Proxy -->|"Scrub Header & Forward"| Upstream["Anthropic / OpenAI / Bedrock"]
    Proxy -->|"State / WAL"| Vol["/data (SQLite Volume)"]
    Proxy -.->|"Optional Profile"| PG["PostgreSQL Container"]

    subgraph "Docker Compose Network"
    Proxy
    Vol
    PG
    end
```
Sources: [docs/technical/deploy.md:1-158](), [deploy/docker-compose.yml]()

---

## 3. Kubernetes Deployment (Standard & High Availability)

Kubernetes deployments are split between simple single-replica workloads (`deploy/kubernetes.yaml`) and scalable multi-replica architectures (`deploy/kubernetes-ha.yaml`) [deploy/kubernetes.yaml:1-3](), [deploy/kubernetes-ha.yaml:1-8]().

### Standard Deployment (`kubernetes.yaml`)
* **Replicas & Strategy**: Runs `replicas: 1` using `strategy: type: Recreate` [deploy/kubernetes.yaml:44-50]() to prevent database lock contention on its `ReadWriteOnce` PVC (`caveman-proxy-data`) [deploy/kubernetes.yaml:24-37]().
* **Probes & Security Context**: Implements readiness/liveness checks against `/health/ready` and `/health/live` [deploy/kubernetes.yaml:93-104]() with `readOnlyRootFilesystem: true` and dropped Linux capabilities (`ALL`) [deploy/kubernetes.yaml:107-110]().

### High-Availability Deployment (`kubernetes-ha.yaml`)
* **State Separation**: Offloads the middleware state store to an external PostgreSQL database (`sslmode=verify-full`), allowing `RollingUpdate` with `maxUnavailable: 0` and `maxSurge: 1` [deploy/kubernetes-ha.yaml:57-63]() across multiple replicas.
* **Identity Management**: Uses token hash maps (`CAVEMAN_MIDDLEWARE_TOKEN_MAP_FILE`) mounted from Kubernetes Secrets for principal identification and quota tracking without depending on local pod filesystems [deploy/kubernetes-ha.yaml:36-40,108-109]().

```mermaid
title "Kubernetes High-Availability Architecture"
graph TD
    Kubelet["Kubelet Probe"] -->|"HTTPS /health/ready"| PodA["caveman-proxy Replica 1"]
    Kubelet -->|"HTTPS /health/ready"| PodB["caveman-proxy Replica 2"]
    PodA -->|"External TLS"| PG[(PostgreSQL Middleware Store)]
    PodB -->|"External TLS"| PG
    Secret["Secret Volumes (tokens.yaml, tls.crt)"] --> PodA
    Secret --> PodB

    subgraph "Kubernetes Cluster"
    PodA
    PodB
    Secret
    end
```
Sources: [deploy/kubernetes.yaml:1-164](), [deploy/kubernetes-ha.yaml:1-162]()

---

## 4. AWS ECS Fargate Deployment

AWS Fargate orchestration utilizes `deploy/aws-ecs-task-definition.json` to run the proxy as a serverless container instance [docs/technical/deploy.md:126](), [deploy/aws-ecs-task-definition.json:1-134]().

### Key Design Aspects
* **Task Roles & Bedrock Integration**: The container task role is granted `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream`, eliminating the need for hardcoded AWS credentials inside the container environment [docs/technical/deploy.md:136-138]().
* **Secrets Management**: Sensitive parameters (`CAVEMAN_AUTH_TOKEN`, database URLs, and encryption keys) are dynamically injected from AWS Secrets Manager [deploy/aws-ecs-task-definition.json:92-109]().
* **TLS Sidecar**: A companion `tls-files` container populates shared ephemeral storage (`caveman-tls`) with certificates fetched from Secrets Manager before the main proxy container starts [deploy/aws-ecs-task-definition.json:19-53,58-63]().

Sources: [docs/technical/deploy.md:126-158](), [deploy/aws-ecs-task-definition.json:1-134]()

---

## 5. Supabase Backend: Migrations & Edge Ingestion

Telemetry ingestion for `caveman-blocks` and CLI usage flows through Supabase Postgres migrations and Deno Edge Functions [supabase/migrations/20261003230000_blocks_telemetry.sql:1-74](), [supabase/functions/blocks-telemetry/ingest.ts:1-153]().

### Database Schema & Rate Limiting (`blocks_events`)
* **Table Definition**: Stores usage vectors, CLI versions, OS/architectures, and command metrics inside `public.blocks_events` with RLS enabled and direct access restricted to the service role [supabase/migrations/20261003230000_blocks_telemetry.sql:6-73]().
* **Rate Limiting Function**: `private.blocks_events_rate_limit()` inspects client IP subnets (IPv4 /32 or IPv6 /48) and enforces sliding rate ceilings across minute and daily buckets [supabase/migrations/20261003230000_blocks_telemetry.sql:102-133]().

```mermaid
title "Supabase Telemetry Ingestion and Validation Pipeline"
graph TD
    ClientCLI["caveman-blocks CLI Client"] -->|"POST /blocks-telemetry"| EdgeFn["supabase/functions/blocks-telemetry/index.ts"]
    EdgeFn -->|"validateEvent(input)"| Validator["supabase/functions/blocks-telemetry/ingest.ts"]
    Validator -->|"Parsed & Sanitized Row"| Trigger["private.blocks_events_rate_limit()"]
    Trigger -->|"Check Limits & Dedupe"| DB[(public.blocks_events Table)]
    DB --> Analytics["analytics.blocks_users / analytics.blocks_daily Views"]

    subgraph "Supabase Backend"
    EdgeFn
    Validator
    Trigger
    DB
    Analytics
    end
```
Sources: [supabase/migrations/20261003230000_blocks_telemetry.sql:1-157](), [supabase/migrations/20261003230100_blocks_telemetry_analytics.sql:1-147](), [supabase/functions/blocks-telemetry/ingest.ts:1-153]()

---

# Page: Security & Privacy

# Security & Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/technical/cli-reference.md](docs/technical/cli-reference.md)
- [docs/technical/proxy-and-providers.md](docs/technical/proxy-and-providers.md)
- [docs/technical/security-and-privacy.md](docs/technical/security-and-privacy.md)
- [proxy/internal/gateway/metadata_route.go](proxy/internal/gateway/metadata_route.go)
- [proxy/internal/gateway/oauth_token_route.go](proxy/internal/gateway/oauth_token_route.go)
- [proxy/internal/identity/identity.go](proxy/internal/identity/identity.go)
- [proxy/internal/identity/identity_test.go](proxy/internal/identity/identity_test.go)
- [proxy/internal/identity/tls_test.go](proxy/internal/identity/tls_test.go)
- [proxy/internal/middleware/hardening_test.go](proxy/internal/middleware/hardening_test.go)
- [proxy/internal/middleware/metrics.go](proxy/internal/middleware/metrics.go)
- [proxy/internal/standalone/compat_ssrf_blocked_test.go](proxy/internal/standalone/compat_ssrf_blocked_test.go)
- [shared/platform/ssrf/ssrf.go](shared/platform/ssrf/ssrf.go)
- [shared/platform/ssrf/ssrf_test.go](shared/platform/ssrf/ssrf_test.go)
- [shared/platform/ssrf/ssrf_zone_test.go](shared/platform/ssrf/ssrf_zone_test.go)

</details>



This wiki page covers the security posture, threat model, SSRF protection, credential handling, data flows, telemetry consent, and privacy guarantees implemented across the `caveman` codebase, as specified in `SECURITY.md` and `docs/technical/security-and-privacy.md`.

Sources: `SECURITY.md:1-46`, `docs/technical/security-and-privacy.md:1-140`

---

## 1. Trust Model & Network Architecture

By default, the Caveman local proxy operates as a single-operator developer tool. It binds exclusively to loopback (`127.0.0.1:8787`) and accepts all inbound requests without authentication [docs/technical/security-and-privacy.md:7-13](). 

When deployed for a team or shared environment, the listener requires explicit authentication configuration via `CAVEMAN_AUTH_TOKEN`, a token map, an OIDC issuer, or a TLS client CA [docs/technical/security-and-privacy.md:12-13](). Non-loopback listener bindings without configured credentials are refused at startup.

```mermaid
graph TD
    subg ["Natural Language Space"]
    Inbound["Incoming Client Request"] --> CheckAuth["Identity & Auth Check"]
    CheckAuth -->|Loopback / Open| Operator["single_operator Principal"]
    CheckAuth -->|Shared Token| TokenValid["Verify CAVEMAN_AUTH_TOKEN"]
    CheckAuth -->|Multi-Tenant| Resolver["identity.Resolver (OIDC / mTLS / TokenMap)"]

    subc ["Code Entity Space"]
    Resolver -->|Calls| IdentityNew["identity.New()"]
    IdentityNew -->|Enforces| PrincipalAllows["identity.Principal.Allows()"]
    PrincipalAllows -->|Route Grant| ProxyHandler["gateway.Server.proxy()"]
```
Sources: `docs/technical/security-and-privacy.md:7-46`, `proxy/internal/identity/identity.go:149-197`

---

## 2. Data-Flow & Telemetry Posture

Data routing varies depending on the operational layer and feature flags:

| Surface | Account Required? | Destination & Handling |
|---|---|---|
| **Caveman Skill & Output Hooks** | No | Local agent context and local files only [SECURITY.md:40](). |
| **Local Proxy & Engine** | No | Provider-bound requests go to the selected LLM provider. Cache-warming (`waste-fixes`) periodically sends zero-output re-requests directly to `api.anthropic.com` for up to one hour [SECURITY.md:41](). |
| **Managed Gateway** | Yes | Transits Caveman Cloud and the upstream provider. Claude Code wrappers send repository names (`owner/name`) and branch names via `x-cave-tags` unless disabled by `CAVEMAN_WORK_TAGS=0` [SECURITY.md:43](). |
| **CLI Telemetry** | No (Opt-out) | Content-free usage events (tokens processed/saved) are sent to Caveman by default. Can be permanently disabled via `caveman telemetry off` or `DO_NOT_TRACK=1` [SECURITY.md:45](). |

Sources: `SECURITY.md:36-46`, `docs/technical/security-and-privacy.md:51-81`

---

## 3. SSRF Guards & Dial Protection

The `shared/platform/ssrf` package provides rigorous pre-flight URL validation and dial-time socket protection to prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks [shared/platform/ssrf/ssrf.go:1-5]().

### Configuration Modes
- **Managed Mode (`ManagedConfig`)**: Enforces strict boundaries where RFC 1918 private addresses, loopback ranges, link-local metadata endpoints (`169.254.169.254`), non-443 ports, and plain HTTP schemes are unconditionally blocked [shared/platform/ssrf/ssrf.go:143-178]().
- **Self-Hosted Mode (`SelfHostedConfig`)**: Permits private IP ranges or custom ports only when explicitly allowlisted via `CAVE_SSRF_ALLOWLIST` [shared/platform/ssrf/ssrf.go:143-183]().

```mermaid
sequenceDiagram
    participant R as Request URL
    participant V as ssrf.ValidateURL
    participant D as ssrf.DialContext
    participant N as Network / DNS
    
    R->>V: Pre-flight check (IP literals, schema, port)
    V-->>R: Refuse if private/loopback/metadata
    R->>D: Dial socket
    D->>N: Resolve hostname to netip.Addr (EXACTLY ONCE)
    N-->>D: Resolved IP
    D->>D: Validate resolved IP against blockedPrefixes
    D-->>N: Connect to validated IP (prevents DNS rebinding)
```
Sources: `shared/platform/ssrf/ssrf.go:143-176`, `shared/platform/ssrf/ssrf_zone_test.go:54-82`

Sources: `shared/platform/ssrf/ssrf.go:1-183`, `shared/platform/ssrf/ssrf_zone_test.go:54-82`

---

## 4. Credential Handling & Pass-Through Isolation

To ensure proxy components never leak authorization headers or provider keys:
- **Header Isolation**: Upstream credentials (e.g., `x-api-key`, `Authorization`) are extracted and stripped during inbound parsing, injected solely for upstream forwarding via adapter SAN/mapping routines, and never logged [proxy/internal/gateway/oauth_token_route.go:42-88]().
- **Passthrough Safety**: Metadata reads (`metadataPassthrough`) and OAuth token exchanges (`oauthTokenPassthrough`) bypass the compression pipeline entirely. They perform strict payload bounding (`oauthTokenMaxBytes = 64 KiB`) and rely on direct binary relay without evaluating inference tokens or writing usage ledgers [proxy/internal/gateway/oauth_token_route.go:13-88](), [proxy/internal/gateway/metadata_route.go:43-104]().
- **Log Redaction**: Errors containing potential secrets are scrubbed through `redact.Error()` before being emitted to structured logs [proxy/internal/gateway/oauth_token_route.go:76](), [proxy/internal/gateway/metadata_route.go:92]().

Sources: `proxy/internal/gateway/oauth_token_route.go:32-88`, `proxy/internal/gateway/metadata_route.go:43-104`

---

## 5. Principal Identity & Multi-Tenant Enforcement

When multi-tenant framework middleware routes (`/caveman/v1/middleware/*`) are active, the `identity.Resolver` authenticates requests using four tiered mechanisms:
1. Legacy shared token (`CAVEMAN_AUTH_TOKEN`) mapping to `single_operator` [proxy/internal/identity/identity.go:1-6]().
2. Token map files checking `sha256(token)` against principal definitions [proxy/internal/identity/identity.go:1-8]().
3. OIDC / JWT bearers verified against issuer JWKS [proxy/internal/identity/identity.go:1-9]().
4. TLS client certificates verified against the listener's client CA [proxy/internal/identity/identity.go:1-10]().

Each authenticated principal possesses isolated quotas (`identity.Quota`) and regex-compiled namespace permissions (`identity.Principal.Allows`), ensuring zero data cross-contamination between distinct clients [proxy/internal/identity/identity.go:56-108]().

Sources: `proxy/internal/identity/identity.go:1-197`, `proxy/internal/middleware/hardening_test.go:94-165`

---

## 6. Lossy Transforms & Code / Recovery Safety

Engine-level compression (TOON encoding, output shrinkers, and structural text compressors) introduces potential loss of model-visible context [docs/technical/security-and-privacy.md:112-127](). Mitigations include:
- **CCR Storage**: Original uncompressed bytes are committed to the Content-Addressed Recovery store, providing byte-exact recovery handles (`ccr_*`) for model retrieval [docs/technical/cli-reference.md:97-106]().
- **Record Mode**: Bypasses transformations entirely, passing input byte streams through unmodified [docs/technical/security-and-privacy.md:112-127]().
- **Fail-Closed Handling**: Unknown parsing modes or failing validators trigger fallback logic to preserve raw content integrity [docs/technical/security-and-privacy.md:112-127]().

Sources: `docs/technical/security-and-privacy.md:112-127`, `docs/technical/cli-reference.md:97-106`

---

# Page: Contributing & Documentation Site

# Contributing & Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/sync-skill.yml](.github/workflows/sync-skill.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/AUTO-BENCHMARK.md](docs/AUTO-BENCHMARK.md)
- [docs/HONEST-NUMBERS.md](docs/HONEST-NUMBERS.md)
- [docs/README.md](docs/README.md)
- [docs/technical/sdks-and-packages.md](docs/technical/sdks-and-packages.md)
- [packages/sdk/python/AGENTS.md](packages/sdk/python/AGENTS.md)
- [packages/sdk/python/CLAUDE.md](packages/sdk/python/CLAUDE.md)
- [packages/sdk/python/README.md](packages/sdk/python/README.md)
- [packages/sdk/python/caveman_cloud/middleware/__init__.py](packages/sdk/python/caveman_cloud/middleware/__init__.py)
- [packages/sdk/python/pyproject.toml](packages/sdk/python/pyproject.toml)
- [packages/sdk/python/tests/test_middleware.py](packages/sdk/python/tests/test_middleware.py)
- [packages/sdk/typescript/AGENTS.md](packages/sdk/typescript/AGENTS.md)
- [packages/sdk/typescript/CLAUDE.md](packages/sdk/typescript/CLAUDE.md)
- [packages/sdk/typescript/README.md](packages/sdk/typescript/README.md)
- [packages/sdk/typescript/src/index.ts](packages/sdk/typescript/src/index.ts)
- [packages/sdk/typescript/src/middleware/index.ts](packages/sdk/typescript/src/middleware/index.ts)
- [skills/caveman/README.md](skills/caveman/README.md)
- [skills/megacave/README.md](skills/megacave/README.md)
- [skills/ultracave/README.md](skills/ultracave/README.md)
- [tests/installer/skill-status-wording.test.mjs](tests/installer/skill-status-wording.test.mjs)

</details>



This page details the technical contribution workflows, synchronization rules, documentation architecture, and CI validation mechanisms governing the Caveman repository.

## Purpose & Scope

The Caveman repository relies on strict synchronization and verification protocols to maintain consistency across core engines, plugin manifests, agent distributions, and the technical documentation site. This page documents the contribution lifecycle, licensing boundaries, the single-source-of-truth editing rule, and doc link validation pipelines.

Sources: [CONTRIBUTING.md:1-48](), [docs/README.md:1-67]()

---

## Licensing, Governance & DCO

Caveman utilizes a split-licensing model combined with a Developer Certificate of Origin (DCO) sign-off requirement for all contributions.

| Component / Directory | License | Relicense Grant |
| :--- | :--- | :--- |
| **Skills & SDKs (`packages/`, `skills/`, `agents/`)** | MIT | No (`Inbound = Outbound`) |
| **Engine & Proxy (`engine/`, `proxy/`, `browse/`, `mcp/`, `shrink/`)** | BSL-1.1 | Yes (Julius Brussee may relicense) |

* **DCO Sign-Off:** Every commit must include a DCO trailer via `git commit -s`, appending a `Signed-off-by: Your Name <your@email>` attestation [CONTRIBUTING.md:11-21]().
* **Inbound = Outbound:** Contributions to MIT-licensed components are licensed under MIT terms, while BSL-1.1 engine modifications grant commercial and OEM relicensing rights [CONTRIBUTING.md:23-28]().

Sources: [CONTRIBUTING.md:11-48]()

---

## The Single-Source-of-Truth Editing Rule & Synchronization Pipeline

The repository maintains multiple copies of core skill files (`SKILL.md`) to support diverse plugin architectures and runtime environments. **Developers must never edit files under `plugins/` or `dist/` directly.** Edits must target the source directories, after which GitHub Actions automatically synchronizes downstream artifacts.

| Target Component | Source of Truth | Downstream Synchronization Targets |
| :--- | :--- | :--- |
| **Caveman Voice** | `skills/caveman/SKILL.md` | `plugins/caveman/skills/caveman/SKILL.md`, `dist/caveman.skill` [.github/workflows/sync-skill.yml:36-65]() |
| **Ultracave / Megacave** | `skills/ultracave/SKILL.md`, `skills/megacave/SKILL.md` | `plugins/caveman/skills/ultracave/SKILL.md`, `plugins/caveman/skills/megacave/SKILL.md` [.github/workflows/sync-skill.yml:39-41]() |
| **Caveman Compress** | `skills/caveman-compress/SKILL.md`, `scripts/` | `plugins/caveman/skills/caveman-compress/` [.github/workflows/sync-skill.yml:43-50]() |
| **Cavecrew Subagents** | `skills/cavecrew/SKILL.md`, `agents/` | `plugins/caveman/skills/cavecrew/`, `plugins/caveman/agents/` [.github/workflows/sync-skill.yml:52-58]() |

### Skill Propagation Data Flow

The following diagram bridges the natural language edit action (Natural Language Space) to the concrete workflow steps and code entity targets executed by `.github/workflows/sync-skill.yml` (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["Refine_Linguistic_Rules_in_SKILL.md"]
    end

    subgraph "Code_Entity_Space"
        EV1[".github/workflows/sync-skill.yml"]
        FS1["skills/caveman/SKILL.md"]
        PL1["plugins/caveman/skills/caveman/SKILL.md"]
        DZ1["dist/caveman.skill"]
    end

    NL1 -->|"Edit"| FS1
    FS1 -->|"Trigger_path_match"| EV1
    EV1 -->|"cp_command"| PL1
    EV1 -->|"zip_-r"| DZ1
```

Sources: [.github/workflows/sync-skill.yml:1-86](), [CONTRIBUTING.md:29-38]()

---

## Engine & Compressor Contribution Workflow

High-leverage contributions often involve adding new content-type compressors (e.g., CSV, SQL dumps, terminal logs) under the `engine/` layer [CONTRIBUTING.md:6-10](). All compressors must adhere to strict **byte-safety**: if parsing fails, the compressor must degrade gracefully and pass bytes through untouched without payload corruption [CONTRIBUTING.md:43-45]().

### Engine Compressor Implementation Bridge

This diagram maps a high-level natural language request to add a new format into the concrete Go code entities and modules within `engine/`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        G1["Support_SQL_Dumps_in_Engine"]
    end

    subgraph "Code_Entity_Space"
        E1["engine/detect.go"]
        E2["engine/compressors/sql.go"]
        E3["engine/stable_api.go"]
    end

    G1 -->|"1._Register_MIME_Classifier"| E1
    G1 -->|"2._Implement_Roundtrip"| E2
    E2 -->|"3._Bind_Pipeline_Route"| E3
    E3 -->|"4._Expose_Compress_Method"| C["engine.Compress()"]
```

Sources: [CONTRIBUTING.md:6-10](), [CONTRIBUTING.md:43-45]()

---

## Documentation Set & Asset Architecture

The technical documentation set (`docs/`) provides a structured reference manual explaining the Caveman repository from installation through runtime behavior. It separates manual pages into core architecture, runtime components, agent-facing tools, building guides, and verification systems.

* **Root Navigation:** `docs/README.md` acts as the master index linking to core technical reference files.
* **Component Manuals:** References span product models (`docs/technical/product-model.md`), local proxy and providers (`docs/technical/proxy-and-providers.md`), and engine compressors (`docs/technical/engine.md`).
* **Asset Tables:** Diagrams, schema specifications (`packages/shared/contracts`), and benchmark definitions (`benchmarks/`) supply empirical validation for reported numbers.

Sources: [docs/README.md:1-67](), [docs/HONEST-NUMBERS.md:1-70]()

---

## GitHub Pages Deployment & Doc Link Checking

Documentation and wiki integrity are enforced via continuous integration workflows that validate internal links, verify schema conformance, and synchronize assets.

* **Link Integrity:** CI verification checks validate relative markdown paths across `docs/` and package readmes, preventing broken references prior to merge.
* **PR Gating:** Pull requests touching code files must pass component-specific test suites (`go test ./...`, `pnpm test`, or `pytest`) before maintainer review [CONTRIBUTING.md:39-42]().
* **Generated Artifacts:** Contributors must include generated assets (such as rebuilt bundles and compiled profile configurations) within the same pull request as their underlying sources [CONTRIBUTING.md:36-37]().

Sources: [CONTRIBUTING.md:31-47](), [.github/workflows/sync-skill.yml:1-86]()

---

# Page: Testing, Benchmarks & Evals

# Testing, Benchmarks & Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)
- [evals/llm_run.py](evals/llm_run.py)
- [evals/measure.py](evals/measure.py)
- [evals/prompts/en.txt](evals/prompts/en.txt)
- [evals/prompts/es.txt](evals/prompts/es.txt)
- [evals/prompts/fidelity.json](evals/prompts/fidelity.json)
- [evals/prompts/fr.txt](evals/prompts/fr.txt)
- [evals/prompts/pt.txt](evals/prompts/pt.txt)
- [evals/reminder_run.py](evals/reminder_run.py)
- [evals/score_fidelity.py](evals/score_fidelity.py)
- [evals/snapshot_contract.py](evals/snapshot_contract.py)
- [evals/snapshots/reminder.json](evals/snapshots/reminder.json)
- [evals/snapshots/results.json](evals/snapshots/results.json)
- [src/hooks/caveman-activate.js](src/hooks/caveman-activate.js)
- [src/hooks/caveman-config.js](src/hooks/caveman-config.js)
- [src/hooks/caveman-mode-tracker.js](src/hooks/caveman-mode-tracker.js)
- [src/hooks/checksums.sha256](src/hooks/checksums.sha256)
- [tests/hooks/statusline-nudge.test.mjs](tests/hooks/statusline-nudge.test.mjs)
- [tests/test_eval_fidelity.py](tests/test_eval_fidelity.py)
- [tests/test_eval_llm_run.py](tests/test_eval_llm_run.py)
- [tests/test_eval_measure.py](tests/test_eval_measure.py)
- [tests/test_eval_snapshot_contract.py](tests/test_eval_snapshot_contract.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mode_tracker.py](tests/test_mode_tracker.py)
- [tests/test_mode_tracker_ruleset.js](tests/test_mode_tracker_ruleset.js)
- [tests/test_repo_local_config.js](tests/test_repo_local_config.js)
- [tests/test_symlink_flag.js](tests/test_symlink_flag.js)
- [tests/verify_repo.py](tests/verify_repo.py)

</details>



Overview of the multi-language test and measurement stack: Python verification, JS runtime tests, Go suites, offline evals and live benchmarks.

The caveman project employs a multi-layered testing, measurement, and benchmarking strategy to ensure the integrity of its token compression engine, the reliability of its multi-platform installers, the accuracy of its offline evaluations, and the honesty of its performance numbers. The stack spans Python-based verification and eval harnesses, JavaScript runtime and hook tests, Go suites, and structured benchmark pipelines.

### System Integration Map

The following diagram illustrates how the testing and evaluation infrastructure bridges natural language definitions (such as prompt style specs and test prompts) with the executable code entities and harness scripts across the monorepo.

**Testing & Evaluation Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SKILL["SKILL.md & prompt files (evals/prompts/*.txt)"]
        DOCS["README.md / CLAUDE.md docs audits"]
    end

    subgraph "Code Entity Space"
        VR["tests/verify_repo.py"]
        LLM["evals/llm_run.py"]
        MEAS["evals/measure.py"]
        HOOK["tests/test_hooks.py"]
    end

    subgraph "Target Entities"
        SNAPSHOT["evals/snapshots/results.json"]
        HOOKS["src/hooks/*.js"]
        CLI_TESTS["packages/cli/tests/*.runtime.mjs"]
    end

    VR -- "validates sync & docs" --> SKILL
    VR -- "audits README" --> DOCS
    LLM -- "generates" --> SNAPSHOT
    MEAS -- "reads & counts" --> SNAPSHOT
    HOOK -- "simulates SessionStart" --> HOOKS
```
Sources: [tests/verify_repo.py:27-159](), [evals/llm_run.py:3-43](), [evals/measure.py:1-23](), [tests/test_hooks.py:17-46]()

---

## 11.1 Test Suites & Repository Verification

`tests/verify_repo.py` acts as the primary repository gatekeeper [tests/verify_repo.py:1-46](). It ensures that single-source-of-truth models are maintained, frontmatter specifications are valid, and documentation matches all shipped skills in `skills/*/SKILL.md` [tests/verify_repo.py:87-159]().

The suite also includes comprehensive JavaScript/Node runtime tests (`packages/cli/tests/*.runtime.mjs`) and hook test suites (`tests/test_hooks.py`) that validate session activation, shell quoting resilience, and settings injection across POSIX and Windows environments [tests/hooks/checksums.sha256:1-11](), [tests/test_hooks.py:11-46](), [tests/hooks/statusline-nudge.test.mjs:1-76]().

For details, see [Test Suites & Repository Verification](#11.1).

Sources: [tests/verify_repo.py:1-194](), [tests/test_hooks.py:1-174](), [tests/hooks/statusline-nudge.test.mjs:1-151]()

---

## 11.2 Eval Harness

The evaluation harness in `evals/` measures real token compression of caveman response styles and workflow skills [evals/README.md:1-28](). It executes a three-arm design comparing baseline runs, terse control prompts (`Answer concisely.`), and skill-injected prompts [evals/README.md:9-22]().

Key components include:
*   `llm_run.py`: Executes isolated `claude -p` runs across prompt sets (`evals/prompts/en.txt`, `pt.txt`, `fr.txt`, `es.txt`, or `fidelity.json`), capturing model output and usage metadata into snapshot files (`evals/snapshots/results.json`) [evals/README.md:40-83](), [evals/llm_run.py:34-53]().
*   `measure.py`: Reads snapshots, tokenizes outputs using `tiktoken` (`o200k_base`), and outputs detailed statistical breakdown tables (median, mean, min, max, stdev) [evals/README.md:68-73](), [evals/measure.py:1-64]().
*   `snapshot_contract.py` & `score_fidelity.py`: Validate schema completeness and correctness constraints [evals/README.md:74-79]().

For details, see [Eval Harness](#11.2).

Sources: [evals/README.md:1-161](), [evals/llm_run.py:1-53](), [evals/measure.py:1-64]()

---

## 11.3 Benchmarks & Honest Numbers

The benchmarking framework (`benchmarks/`) governs live performance measurements, prompt category analysis, and reporting standards under the strict `HONEST-NUMBERS` policy. It measures structural engine compression vs. skill-layer compression without inflating control deltas.

For details, see [Benchmarks & Honest Numbers](#11.3).

Sources: [evals/README.md:17-22]()

---

# Page: Test Suites & Repository Verification

# Test Suites & Repository Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/installer-provider-discovery.md](docs/technical/installer-provider-discovery.md)
- [hooks/hooks-cursor.json](hooks/hooks-cursor.json)
- [installer/lib/settings.js](installer/lib/settings.js)
- [src/hooks/caveman-activate.js](src/hooks/caveman-activate.js)
- [src/hooks/caveman-config.js](src/hooks/caveman-config.js)
- [src/hooks/caveman-host-session-start.js](src/hooks/caveman-host-session-start.js)
- [src/hooks/caveman-mode-tracker.js](src/hooks/caveman-mode-tracker.js)
- [src/hooks/checksums.sha256](src/hooks/checksums.sha256)
- [tests/hooks/host-session-start.test.mjs](tests/hooks/host-session-start.test.mjs)
- [tests/hooks/statusline-nudge.test.mjs](tests/hooks/statusline-nudge.test.mjs)
- [tests/installer/_isolated-env.mjs](tests/installer/_isolated-env.mjs)
- [tests/installer/antigravity-cli.test.mjs](tests/installer/antigravity-cli.test.mjs)
- [tests/installer/codex-hooks.test.mjs](tests/installer/codex-hooks.test.mjs)
- [tests/installer/copilot-cli.test.mjs](tests/installer/copilot-cli.test.mjs)
- [tests/installer/cursor-native.test.mjs](tests/installer/cursor-native.test.mjs)
- [tests/installer/e2e.dryrun.test.mjs](tests/installer/e2e.dryrun.test.mjs)
- [tests/installer/gemini-install.test.mjs](tests/installer/gemini-install.test.mjs)
- [tests/installer/grok.test.mjs](tests/installer/grok.test.mjs)
- [tests/installer/hermes.test.mjs](tests/installer/hermes.test.mjs)
- [tests/installer/manifest-version.test.mjs](tests/installer/manifest-version.test.mjs)
- [tests/installer/mcp-command-args.test.mjs](tests/installer/mcp-command-args.test.mjs)
- [tests/installer/node-floor.test.mjs](tests/installer/node-floor.test.mjs)
- [tests/installer/platform-paths.test.mjs](tests/installer/platform-paths.test.mjs)
- [tests/installer/skills-global-install.test.mjs](tests/installer/skills-global-install.test.mjs)
- [tests/installer/unit.argv.test.mjs](tests/installer/unit.argv.test.mjs)
- [tests/installer/unit.settings.test.mjs](tests/installer/unit.settings.test.mjs)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mode_tracker.py](tests/test_mode_tracker.py)
- [tests/test_mode_tracker_ruleset.js](tests/test_mode_tracker_ruleset.js)
- [tests/test_repo_local_config.js](tests/test_repo_local_config.js)
- [tests/test_symlink_flag.js](tests/test_symlink_flag.js)
- [tests/verify_repo.py](tests/verify_repo.py)

</details>



The test and verification stack for caveman ensures runtime reliability, single-source-of-truth compliance across monorepo packages, and cross-platform correctness. The primary gatekeeper script `tests/verify_repo.py` [tests/verify_repo.py:1-194]() runs alongside a comprehensive set of unit and integration test suites covering the installer (`tests/installer/*`), runtime hooks (`tests/hooks/*`), CLI harnesses (`packages/cli/tests`), and compression/middleware fixtures.

---

### `tests/verify_repo.py` Gatekeeper & Sync Invariants

The script `tests/verify_repo.py` serves as the primary local and CI gatekeeper for the repository. It enforces single-source-of-truth invariants, validates plugin manifests, and checks shell script syntax without requiring external API access.

**Key Responsibilities:**
*   **Skill Documentation Audit**: Ensures every skill in the `skills/` directory is explicitly documented in `README.md` or `CLAUDE.md` to prevent unlisted skills from auto-installing [tests/verify_repo.py:116-154]().
*   **Skill Frontmatter Validation**: Validates `SKILL.md` frontmatter descriptions to prevent parsing errors [tests/verify_repo.py:87-119]().
*   **Skill Root Integrity**: Checks that `skills/` contains only valid skill subdirectories and no loose markdown files [tests/verify_repo.py:162-186]().
*   **Lifecycle Simulation**: Validates settings manipulation and shell/PowerShell integration.

**System Verification Logic**
```mermaid
graph TD
    subgraph "Static Analysis"
        A["SKILL.md"] --> B["_frontmatter_description"]
        C["JSON Manifests"] --> D["read_json Validation"]
        E["Shell Scripts"] --> F["bash -n / Syntax Check"]
        SKILL_DIR["skills/"] --> DOC_CHK["verify_shipped_skills_are_documented"]
    end

    subgraph "Consistency Checks"
        G["skills/caveman/SKILL.md"] -- "Compare" --> H["plugins/caveman/.../SKILL.md"]
        AGENTS["agents/*.md"] -- "Compare" --> P_AGENTS["plugins/caveman/agents/*.md"]
    end

    subgraph "Integration Simulation"
        J["verify_repo.py"] --> K["Temp HOME Directory"]
        K --> L["tests/verify_repo.py Checks"]
        L --> M["Manifest Validation"]
    end

    B --> O["Verification Result"]
    D --> O
    F --> O
    DOC_CHK --> O
    H --> O
    P_AGENTS --> O
    M --> O
```
Sources: [tests/verify_repo.py:116-194](), [tests/verify_repo.py:162-186]()

---

### Installer Test Suites (`tests/installer/*`)

The installer test suite exercises cross-platform installation logic, ownership journals, and settings mergers in isolated sandboxes. Key files include `tests/installer/unit.settings.test.mjs`, `tests/installer/skills-global-install.test.mjs`, `tests/installer/codex-hooks.test.mjs`, and `tests/installer/gemini-install.test.mjs`.

#### JSONC Settings Validation (`tests/installer/unit.settings.test.mjs`)
`tests/installer/unit.settings.test.mjs` verifies the behavior of `installer/lib/settings.js`, ensuring string-aware comment removal, trailing comma stripping, UTF-8 BOM handling, and atomic writes [tests/installer/unit.settings.test.mjs:1-173]().

#### Provider Hook & Global Install Tests
*   `tests/installer/codex-hooks.test.mjs`: Validates that `--only codex` installs an owned SessionStart hook payload under `$CODEX_HOME/caveman/` and merges exactly one entry into `$CODEX_HOME/hooks.json` [tests/installer/codex-hooks.test.mjs:1-64]().
*   `tests/installer/skills-global-install.test.mjs`: Confirms global vs. project-local skill installation flags across supported agent profiles using recording `npx` stubs [tests/installer/skills-global-install.test.mjs:1-42]().
*   `tests/installer/gemini-install.test.mjs`: Tests non-interactive Gemini CLI extension installations and workspace trust handling [tests/installer/gemini-install.test.mjs:1-50]().

**Installer Testing Architecture**
```mermaid
graph TD
    subgraph "Test Execution Space"
        TEST_SETTINGS["tests/installer/unit.settings.test.mjs"]
        TEST_CODEX["tests/installer/codex-hooks.test.mjs"]
        TEST_GEMINI["tests/installer/gemini-install.test.mjs"]
    end

    subgraph "Implementation Space"
        LIB_SETTINGS["installer/lib/settings.js"]
        INSTALLER["installer/install.js"]
        PLATFORM_PATHS["installer/lib/platform-paths.js"]
    end

    TEST_SETTINGS -->|"Validates"| LIB_SETTINGS
    TEST_CODEX -->|"Executes"| INSTALLER
    TEST_GEMINI -->|"Executes"| INSTALLER
    INSTALLER -->|"Calls"| PLATFORM_PATHS
```
Sources: [tests/installer/unit.settings.test.mjs:1-173](), [tests/installer/codex-hooks.test.mjs:1-64](), [tests/installer/gemini-install.test.mjs:1-50](), [installer/lib/settings.js:1-27]()

---

### Hook & Runtime Script Suites (`tests/hooks/*`)

The `tests/hooks/` directory verifies runtime hook scripts such as `src/hooks/caveman-activate.js` and `src/hooks/caveman-mode-tracker.js`. 

*   `tests/test_hooks.py`: Exercises POSIX shell installer upgrades, statusline re-configurations, and uninstalls using temporary `HOME` environments [tests/test_hooks.py:27-160]().
*   `tests/hooks/statusline-nudge.test.mjs`: Asserts shell quoting robustness across platforms and verifies that statusline path segments and metacharacters are safely neutralized [tests/hooks/statusline-nudge.test.mjs:1-151]().

**Hook Integration Mapping**
```mermaid
sequenceDiagram
    participant T as "tests/test_hooks.py"
    participant I as "src/hooks/install.sh"
    participant H as "HOME/tmp"
    participant S as "settings.json"

    T->>T: "run_cmd() with isolated ENV"
    T->>H: "Create mock .claude/hooks/"
    T->>I: "Execute bash src/hooks/install.sh"
    I->>S: "Update hooks & statusLine"
    S-->>T: "Verify JSON via json.loads()"
```
Sources: [tests/test_hooks.py:27-160](), [tests/hooks/statusline-nudge.test.mjs:1-151]()

---

### CLI Runtime Harnesses & Compression Fixtures

CLI runtime tests (located under `packages/cli/tests`) utilize command stubs (`stub-bin.mjs`) to simulate binary execution without mutating user environments. Additionally, compression fixtures (such as `caveman-compress` test files and middleware end-to-end tests) validate structural compression logic, token accounting, and fail-open behaviors.

Sources:
*   `tests/verify_repo.py`: [1-194]()
*   `tests/test_hooks.py`: [27-160]()
*   `tests/installer/unit.settings.test.mjs`: [1-173]()
*   `tests/installer/codex-hooks.test.mjs`: [1-64]()
*   `tests/hooks/statusline-nudge.test.mjs`: [1-152]()

---

# Page: Eval Harness

# Eval Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/delegate/portable-process.mjs](agents/delegate/portable-process.mjs)
- [evals/README.md](evals/README.md)
- [evals/llm_run.py](evals/llm_run.py)
- [evals/measure.py](evals/measure.py)
- [evals/plot.py](evals/plot.py)
- [evals/prompts/en.txt](evals/prompts/en.txt)
- [evals/prompts/es.txt](evals/prompts/es.txt)
- [evals/prompts/fidelity.json](evals/prompts/fidelity.json)
- [evals/prompts/fr.txt](evals/prompts/fr.txt)
- [evals/prompts/pt.txt](evals/prompts/pt.txt)
- [evals/reminder_run.py](evals/reminder_run.py)
- [evals/score_fidelity.py](evals/score_fidelity.py)
- [evals/snapshot_contract.py](evals/snapshot_contract.py)
- [evals/snapshots/reminder.json](evals/snapshots/reminder.json)
- [evals/snapshots/results.json](evals/snapshots/results.json)
- [installer/lib/portable-process.js](installer/lib/portable-process.js)
- [packages/cli/src/portable-command.ts](packages/cli/src/portable-command.ts)
- [packages/cli/tests/portable-command.runtime.mjs](packages/cli/tests/portable-command.runtime.mjs)
- [packages/pi-extension/src/portable-command.ts](packages/pi-extension/src/portable-command.ts)
- [packages/pi-extension/tests/portable-command.runtime.mjs](packages/pi-extension/tests/portable-command.runtime.mjs)
- [src/mcp-servers/caveman-shrink/spawn-options.js](src/mcp-servers/caveman-shrink/spawn-options.js)
- [tests/installer/mcp-shrink-windows.test.mjs](tests/installer/mcp-shrink-windows.test.mjs)
- [tests/installer/portable-process.test.mjs](tests/installer/portable-process.test.mjs)
- [tests/test_eval_fidelity.py](tests/test_eval_fidelity.py)
- [tests/test_eval_llm_run.py](tests/test_eval_llm_run.py)
- [tests/test_eval_measure.py](tests/test_eval_measure.py)
- [tests/test_eval_snapshot_contract.py](tests/test_eval_snapshot_contract.py)

</details>



The Eval Harness (`evals/`) is a comprehensive multi-language evaluation and measurement stack designed to quantify token compression efficiency, prompt fidelity, and per-turn reinforcement for `caveman` skills and structural components. It executes prompts through the Claude Code CLI across controlled system prompt arms, captures real LLM outputs and usage telemetry, validates snapshot contracts, and generates statistical markdown reports and visual plots [evals/README.md:1-83]().

---

## 1. Evaluation Design & The Three Arms

The harness uses a "three-arm" experimental design to isolate the precise compression contribution of `caveman` linguistic rules from generic brevity instructions. Comparing a skill directly against a no-system-prompt baseline conflates the skill's specific token-stripping mechanics with generic terseness [evals/README.md:9-22]().

### The Three-Arm Configuration
*   `__baseline__`: No system prompt; measures standard LLM verbosity under isolated conditions [evals/README.md:13]().
*   `__terse__`: System prompt set to `Answer concisely.` (or its localized equivalent via `TERSE_PREFIXES`); acts as the control arm [evals/README.md:14, 84-89]().
*   `<skill>`: System prompt set to `Answer concisely.\n\n{SKILL.md}`; measures the additional token compression provided by the specific skill [evals/README.md:15]().

The true effectiveness metric is the delta between the `<skill>` arm and the `__terse__` control arm [evals/README.md:17-21]().

**Diagram: Natural Language Space to Code Entity Space (Execution Pipeline)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PN["prompts/en.txt"]
        SK["skills/caveman/SKILL.md"]
        FI["prompts/fidelity.json"]
    end

    subgraph "CodeEntitySpace"
        LR["evals/llm_run.py:run_claude()"]
        CC["ClaudeCodeCLI"]
        SC["evals/snapshot_contract.py:validate_snapshot()"]
        MS["evals/measure.py:main()"]
        SF["evals/score_fidelity.py:main()"]
    end

    PN --> LR
    SK --> LR
    FI --> LR
    LR -- "subprocess.run(['claude', '-p', ...])" --> CC
    CC -- "JSON Result + Usage" --> LR
    LR -- "results.json" --> SC
    SC --> MS
    SC --> SF
    MS -- "Markdown Tables" --> STDOUT["Console"]
    SF -- "Pass/Fail Rates" --> STDOUT
```
Sources: [evals/README.md:56-83](), [evals/llm_run.py:118-163](), [evals/measure.py:72-138]().

Sources: [evals/README.md:1-55](), [evals/llm_run.py:84-89]().

---

## 2. Snapshot Generation (`llm_run.py`)

Snapshot generation is handled by `evals/llm_run.py`, which invokes the Claude Code CLI (`claude`) with rigorous host isolation to prevent local user settings, installed plugins, hooks, or existing `CLAUDE.md` files from contaminating the experimental arms [evals/README.md:48-54](), [evals/llm_run.py:23-28]().

### Isolation and Execution Invariants
Every subprocess invocation passes specific isolation flags:
*   `--setting-sources project`: Restricts configuration loading to project-level settings [evals/llm_run.py:137]().
*   `--strict-mcp-config`: Disables arbitrary Model Context Protocol server discovery [evals/llm_run.py:138]().
*   `--disable-slash-commands`: Prevents slash command execution [evals/llm_run.py:138]().
*   `--no-session-persistence`: Ensures stateless runs [evals/llm_run.py:139]().
*   `cwd`: Executed inside an empty temporary directory to prevent `CLAUDE.md` discovery [evals/llm_run.py:25]().

### Robustness, Retries, and Error Handling
*   **System Prompt Files:** To prevent Windows shell mangling of multi-line SKILL.md contents containing backticks, quotes, and ampersands, system prompts are written to temporary files and passed via `--system-prompt-file` [evals/llm_run.py:141-146]().
*   **Timeouts and Retries:** Each call enforces `CAVEMAN_EVAL_TIMEOUT` (default 300 seconds) with exponential backoff retries (`RETRY_DELAYS = (5, 20)`) [evals/llm_run.py:47-52, 101-102]().
*   **Partial Failures:** If a call fails after retries, execution aborts, writes finished cells to `snapshots/results.partial.json` with unfulfilled cells set to `null` and the error recorded in `metadata.error`, leaving the main snapshot untouched [evals/llm_run.py:47-53]().

Sources: [evals/llm_run.py:1-165](), [tests/test_eval_llm_run.py:50-136]().

---

## 3. Token Measurement & Reporting (`measure.py`)

The `evals/measure.py` script reads generated JSON snapshots and computes compression statistics without requiring live LLM calls or API keys [evals/README.md:133-143](), [evals/measure.py:1-23]().

### Tokenization and Statistics
*   **Tokenizer:** Uses OpenAI's `tiktoken` library with the `o200k_base` encoding as a reliable BPE approximation for output-length reduction metrics [evals/measure.py:9-12, 46]().
*   **Statistical Metrics:** Computes median, mean, min, max, and standard deviation across the prompt evaluation set (`stats()` function) [evals/measure.py:57-64]().
*   **Usage Accounting:** When `usage` metadata is present in the snapshot, `print_usage()` extracts Claude's reported billed output tokens and input tokens (including cache creation and read tokens) to measure input overhead versus the terse control [evals/measure.py:141-174]().

Sources: [evals/measure.py:1-174]().

---

## 4. Fidelity Scoring & Validation (`snapshot_contract.py`, `score_fidelity.py`, `fidelity.json`)

To ensure compression does not degrade semantic correctness, the harness maintains a fidelity evaluation set and scoring engine [evals/README.md:5-7, 74-79]().

### Validation and Correctness Checks
*   `evals/snapshot_contract.py`: Enforces strict schema validation on snapshot files, rejecting incomplete matrices, missing control arms, or malformed counts before measurement or scoring occurs [evals/README.md:74-75](), [evals/measure.py:81-85]().
*   `evals/prompts/fidelity.json`: Stores fixed correctness cases containing regex assertions (`must_include` and `must_not_include`) categorized under exact-preservation and safety-clarity [evals/README.md:76-77](), [tests/test_eval_fidelity.py:32-39]().
*   `evals/score_fidelity.py`: Evaluates snapshot outputs against fidelity regex checks offline using standard library components only [evals/README.md:78-79]().

**Diagram: Natural Language Space to Code Entity Space (Fidelity & Verification Pipeline)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FJ["evals/prompts/fidelity.json"]
        TC["CorrectnessTestCases"]
    end

    subgraph "CodeEntitySpace"
        SF["evals/score_fidelity.py:check()"]
        SC["evals/snapshot_contract.py:load_snapshot()"]
        UT["tests/test_eval_fidelity.py"]
    end

    FJ --> SC
    TC --> SF
    SC -- "Loaded Snapshot Dict" --> SF
    SF -- "re.search(pattern, output)" --> Match["Regex Pattern Match"]
    Match -- "Pass/Fail Rates" --> Report["Console Fidelity Report"]
    UT -- "Unit Tests" --> SF
```
Sources: [evals/score_fidelity.py:1-100](), [tests/test_eval_fidelity.py:32-116]().

Sources: [evals/score_fidelity.py:1-120](), [tests/test_eval_fidelity.py:1-157]().

---

## 5. Per-Turn Reinforcement & Plotting (`reminder_run.py`, `plot.py`)

### Per-Turn Reinforcement (`reminder_run.py`)
While `llm_run.py` tests static SKILL.md system prompts, `evals/reminder_run.py` simulates the dynamic per-turn reinforcement emitted by `src/hooks/caveman-mode-tracker.js` via the `UserPromptSubmit` hook [evals/reminder_run.py:1-18](). It compares base and head revisions of hook emitters across isolated configurations to measure prompt reinforcement overhead [evals/reminder_run.py:19-30]().

### Visualization (`plot.py`)
The `evals/plot.py` script renders token compression distributions into visual assets [evals/plot.py:1-10]().
*   **Plotly Integration:** Creates boxplots representing interquartile ranges (IQR), median indicator lines, mean annotations, and individual prompt performance points (`go.Box`) [evals/plot.py:65-81]().
*   **Outputs:** Generates an interactive HTML report (`results.html`) and a static PNG export (`results.png`) for pull request embeds and repository documentation [evals/plot.py:5-7, 155-158]().

Sources: [evals/reminder_run.py:1-112](), [evals/plot.py:1-162]().

---

# Page: Benchmarks & Honest Numbers

# Benchmarks & Honest Numbers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/requirements/release-python.txt](.github/requirements/release-python.txt)
- [AGENTS.md](AGENTS.md)
- [GEMINI.md](GEMINI.md)
- [benchmarks/prompts.json](benchmarks/prompts.json)
- [benchmarks/render_charts.py](benchmarks/render_charts.py)
- [benchmarks/requirements.txt](benchmarks/requirements.txt)
- [benchmarks/results/.gitkeep](benchmarks/results/.gitkeep)
- [benchmarks/run.py](benchmarks/run.py)
- [docs/AUTO-BENCHMARK.md](docs/AUTO-BENCHMARK.md)
- [docs/HONEST-NUMBERS.md](docs/HONEST-NUMBERS.md)
- [docs/assets/chart-skill-output-dark.svg](docs/assets/chart-skill-output-dark.svg)
- [docs/assets/chart-skill-output.svg](docs/assets/chart-skill-output.svg)
- [docs/assets/chart-wrap-input-dark.svg](docs/assets/chart-wrap-input-dark.svg)
- [docs/assets/chart-wrap-input.svg](docs/assets/chart-wrap-input.svg)
- [shared/provider-catalog/requirements-dev.txt](shared/provider-catalog/requirements-dev.txt)
- [skills/caveman/README.md](skills/caveman/README.md)
- [skills/megacave/README.md](skills/megacave/README.md)
- [skills/ultracave/README.md](skills/ultracave/README.md)
- [tests/installer/skill-status-wording.test.mjs](tests/installer/skill-status-wording.test.mjs)
- [tests/test_benchmark_contract.py](tests/test_benchmark_contract.py)

</details>



The benchmarking and reporting subsystem of `caveman` provides a quantitative evaluation of token savings achieved by applying linguistic compression rules, coupled with a strict policy against exaggerated marketing claims (`HONEST-NUMBERS`). It is implemented primarily via the script `benchmarks/run.py`, chart rendering tools in `benchmarks/render_charts.py`, and documented under `docs/HONEST-NUMBERS.md`.

## Overview & Scope

The benchmark infrastructure isolates the specific impact of the caveman skill by comparing model outputs against standard controls (`NORMAL_SYSTEM` and `TERSE_SYSTEM`). Rather than publishing unverified estimates, the project enforces a transparency policy ensuring that all reported savings correspond to committed raw pairs or measured side-by-side executions.

```mermaid
graph TD
    subgraph "Code Entity Space: Data Sources"
        P_JSON["benchmarks/prompts.json"]
        SKILL_MD["skills/caveman/SKILL.md"]
        ENV[".env.local"]
    end

    subgraph "Execution: benchmarks/run.py"
        LOAD["load_prompts() & load_caveman_system()"]
        RUN["run_benchmarks()"]
        API["call_api()"]
        STAT["compute_stats()"]
    end

    subgraph "Reporting & Visualization"
        RENDER["benchmarks/render_charts.py"]
        HONEST["docs/HONEST-NUMBERS.md"]
    end

    ENV --> LOAD
    P_JSON --> LOAD
    SKILL_MD --> LOAD
    LOAD --> RUN
    RUN --> API
    API --> STAT
    STAT --> RENDER
    STAT --> HONEST
```
**Sources:** [benchmarks/run.py:37-79](), [benchmarks/run.py:107-181](), [benchmarks/render_charts.py:46-137](), [docs/HONEST-NUMBERS.md:1-70]()

---

## Methodology: `benchmarks/run.py` Architecture

The script `benchmarks/run.py` is a standalone CLI tool that coordinates query generation across three arms to measure output token efficiency under identical system constraints.

### Data Flow & Execution Pipeline

```mermaid
graph LR
    subgraph "benchmarks/run.py"
        CLI["main() / CLI Args"]
        LOAD["load_prompts()"]
        API_LOOP["run_benchmarks()"]
        REQ["call_api()"]
        STAT["compute_stats()"]
    end

    subgraph "External Provider"
        ANT_SDK["anthropic.Anthropic().messages.create()"]
    end

    CLI --> LOAD
    LOAD --> API_LOOP
    API_LOOP --> REQ
    REQ <--> ANT_SDK
    REQ --> STAT
```
**Sources:** [benchmarks/run.py:67-139](), [benchmarks/run.py:142-181]()

### Key Implementation Details
- **API Key Isolation:** The script reads `ANTHROPIC_API_KEY` exclusively from repository-root `.env.local` without exporting or leaking extraneous environment variables [benchmarks/run.py:30-46]().
- **Deterministic Calls:** `call_api()` invokes `client.messages.create()` with `temperature=0` and `max_tokens=4096` [benchmarks/run.py:81-91]().
- **Resilience:** Implements an exponential backoff retry mechanism with delays of `[5, 10, 20]` seconds upon encountering `anthropic.RateLimitError` [benchmarks/run.py:82-104]().
- **Control Arms:** Compares `NORMAL_SYSTEM` (`"You are a helpful assistant."`), `TERSE_SYSTEM` (`"Answer concisely."`), and `SKILL_MD` content [benchmarks/run.py:56-74]().

---

## Statistical Computation & The Terse Control

To prevent conflating general brevity instructions with specific caveman linguistic compression, `compute_stats()` calculates dual deltas [benchmarks/run.py:142-181]():
1. **Median Extraction:** Computes per-task medians for `normal`, `terse`, and `caveman` output token counts using `statistics.median` [benchmarks/run.py:151-153]().
2. **Savings vs Normal:** `1 - (caveman_median / normal_median)` [benchmarks/run.py:154]().
3. **Savings vs Terse:** `1 - (caveman_median / terse_median)` [benchmarks/run.py:155](). This represents the honest incremental compression added by the skill over a basic "be terse" prompt [benchmarks/run.py:143-145]().

---

## Chart Rendering & Documentation Pipeline

The `benchmarks/render_charts.py` script reads the benchmark table enclosed between HTML markers (`<!-- BENCHMARK-TABLE-START -->` and `<!-- BENCHMARK-TABLE-END -->`) in `README.md` to generate synchronized light and dark theme SVGs in `docs/assets/` [benchmarks/render_charts.py:1-49]().

```mermaid
graph TD
    subgraph "Code Entity Space: Chart Generation"
        README["README.md"]
        PARSER["read_skill_rows()"]
        RENDER_PY["benchmarks/render_charts.py"]
        SVG_LIGHT["docs/assets/chart-skill-output.svg"]
        SVG_DARK["docs/assets/chart-skill-output-dark.svg"]
    end

    README --> PARSER
    PARSER --> RENDER_PY
    RENDER_PY --> SVG_LIGHT
    RENDER_PY --> SVG_DARK
```
**Sources:** [benchmarks/render_charts.py:46-137](), [tests/test_benchmark_contract.py:56-61]()

---

## The HONEST-NUMBERS Reporting Policy

The project enforces the reporting policy defined in `docs/HONEST-NUMBERS.md` [docs/HONEST-NUMBERS.md:1-70]():
- **Output-Only Metrics:** Skill-level instructions reduce model *output* length; they do not natively compress input context or file payloads [docs/HONEST-NUMBERS.md:5-10]().
- **No Unreviewed Claims:** Token-count runs measure output length only and do not guarantee semantic equivalence without a reviewed evaluation harness run [docs/HONEST-NUMBERS.md:22]().
- **Net-Negative Scenarios:** Under certain conditions (such as terse coding Q&A or per-request billing models like GitHub Copilot), fixed prompt overhead or re-injection costs can render token savings net-negative [docs/HONEST-NUMBERS.md:30-40]().
- **Actionable Guidance:** If provider-billed totals increase for a specific workload when Caveman is enabled, users are explicitly advised to turn it off [docs/HONEST-NUMBERS.md:57-61]().

**Sources:** [docs/HONEST-NUMBERS.md:1-70](), [skills/caveman/README.md:1-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agents.json](agents/agents.json)
- [agents/profiles/claude.json](agents/profiles/claude.json)
- [agents/profiles/codex.json](agents/profiles/codex.json)
- [agents/profiles/gemini.json](agents/profiles/gemini.json)
- [agents/profiles/hermes.json](agents/profiles/hermes.json)
- [agents/profiles/kilo.json](agents/profiles/kilo.json)
- [agents/profiles/openclaw.json](agents/profiles/openclaw.json)
- [agents/profiles/opencode.json](agents/profiles/opencode.json)
- [agents/profiles/pi.json](agents/profiles/pi.json)
- [agents/profiles/qwen.json](agents/profiles/qwen.json)
- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [packages/cli/src/agents.generated.ts](packages/cli/src/agents.generated.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [proxy/AGENTS.md](proxy/AGENTS.md)
- [proxy/CLAUDE.md](proxy/CLAUDE.md)
- [proxy/internal/cloudlink/e2e_test.go](proxy/internal/cloudlink/e2e_test.go)
- [proxy/internal/cloudlink/events.go](proxy/internal/cloudlink/events.go)
- [proxy/internal/cloudlink/link.go](proxy/internal/cloudlink/link.go)
- [proxy/internal/cloudlink/link_test.go](proxy/internal/cloudlink/link_test.go)
- [proxy/internal/cloudlink/pool_test.go](proxy/internal/cloudlink/pool_test.go)
- [proxy/internal/gateway/proxy.go](proxy/internal/gateway/proxy.go)
- [proxy/internal/gateway/route.go](proxy/internal/gateway/route.go)
- [proxy/internal/gateway/route_cache.go](proxy/internal/gateway/route_cache.go)
- [proxy/internal/gateway/route_cache_test.go](proxy/internal/gateway/route_cache_test.go)
- [proxy/internal/gateway/route_effort_responses_test.go](proxy/internal/gateway/route_effort_responses_test.go)
- [proxy/internal/gateway/route_effort_test.go](proxy/internal/gateway/route_effort_test.go)
- [proxy/internal/gateway/route_pool.go](proxy/internal/gateway/route_pool.go)
- [proxy/internal/gateway/route_pool_test.go](proxy/internal/gateway/route_pool_test.go)
- [proxy/internal/gateway/route_test.go](proxy/internal/gateway/route_test.go)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



## Purpose and Scope

This wiki page defines caveman-specific terms, abbreviations, and architectural concepts across the monorepo. It serves as a technical reference linking high-level natural language concepts and operational states to their underlying code implementations, database schemas, and protocol definitions.

---

## 1. Linguistic & Behavioral Modes

*   **caveman / ultracave / megacave modes**: Distinct tiers of linguistic token compression driven by prompt instructions in `skills/caveman/SKILL.md` [skills/caveman/SKILL.md:1-89]() and companion skill files. `caveman` (full mode) strips articles and fillers while keeping technical terms [skills/caveman/SKILL.md:45-47](); `ultracave` maximizes compression by removing conjunctions [skills/caveman/SKILL.md:46](); `megacave` (wenyan) applies classical Chinese structural compression [skills/caveman/SKILL.md:47-49]().
*   **Payload**: The immutable technical substance that must never be altered or compressed: code blocks, file paths, commands, API names, numbers, error messages, and existing code comments [skills/caveman/SKILL.md:56-59]().
*   **Auto-Clarity**: A safety override mechanism instructing the agent to abandon compression and revert to standard prose during high-risk conditions, such as security warnings, irreversible actions, ambiguous sequences, or explicit user confusion [skills/caveman/SKILL.md:68-83]().
*   **Auto model (`caveman-auto`)**: A virtual model routing configuration handled by the proxy and cloud infrastructure to dynamically select the optimal upstream inference model based on prompt complexity and budget constraints [packages/cli/src/index.ts:81-81]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    [NL_CAV] ["caveman mode"]
    [NL_ULTRA] ["ultracave mode"]
    [NL_MEGA] ["megacave mode"]
    [NL_CLARITY] ["Auto-Clarity override"]
  end

  subgraph "CodeEntitySpace"
    [SK_SKILL] ["skills/caveman/SKILL.md"]
    [SK_META] ["packages/cli/src/agent-skills.generated.ts"]
    [REG_AUTO] ["MODULES / AUTO_MODEL in packages/cli/src/modules/registry.ts"]
  end

  [NL_CAV] --> [SK_SKILL]
  [NL_ULTRA] --> [SK_SKILL]
  [NL_MEGA] --> [SK_SKILL]
  [NL_CLARITY] --> [SK_SKILL]
  [SK_SKILL] --> [SK_META]
  [NL_CAV] --> [REG_AUTO]
```
Sources: [skills/caveman/SKILL.md:1-89](), [packages/cli/src/agent-skills.generated.ts:1-61](), [packages/cli/src/modules/registry.ts:81-81]()

---

## 2. Engine & Storage Architecture

*   **CCR (Content-Addressed Recovery)**: A local SQLite-backed store (`engine/ccr` / `proxy/internal/store/`) that commits original bytes replaced by lossy compression, issuing handles (e.g., `ccr://...`) so agents can perform byte-exact rollbacks via `caveman_retrieve` [packages/cli/tests/native-enable.runtime.mjs:29-41](), [proxy/CLAUDE.md:1-70]().
*   **Pixel Mode**: An engine optimization that renders dense logs, text files, or terminal outputs into grayscale PNG images sent to vision-capable models, reducing token overhead on large text blocks [packages/cli/src/index.ts:1-170]().
*   **TOON**: A structural JSON re-encoder used by the engine to compress structured API schemas and tabular data into a denser custom text representation when it produces fewer tokens than standard JSON [packages/cli/src/index.ts:1-169]().
*   **Blocks**: Distributed storage blocks and binary distribution payloads managed via `BLOCKS_RELEASE` pins and Supabase backend migrations [packages/cli/src/index.ts:1-50]().
*   **Token Sink**: Diagnostic detectors in the proxy store tracking specialized resource consumption, such as subagent overuse or inefficient prompt structure, identifying areas for token savings [proxy/AGENTS.md:66-70]().

Sources: [packages/cli/tests/native-enable.runtime.mjs:29-41](), [proxy/CLAUDE.md:1-70](), [proxy/AGENTS.md:66-70]()

---

## 3. Proxy, Routing & Reliability

*   **BYOK (Bring Your Own Key)**: Single-operator standalone proxy operation where users supply their own provider API keys with zero cloud dependencies [proxy/CLAUDE.md:1-70]().
*   **Byte-Safe**: The operational invariant where transformation errors or failures never corrupt output; the system falls back to forwarding original bytes unmodified (HTTP 200 fail-open) [proxy/AGENTS.md:63-63]().
*   **Fail-Open**: The architectural design in `cloudlink` and gateway routing where network failures, timeouts, or 401/403 responses from Caveman Cloud gracefully fall back to default request execution without blocking inference [proxy/internal/cloudlink/link.go:1-178]().
*   **RouteAsk / RouteAnswer**: The JSON request and response contracts (`route-ask-v1`) exchanged between the local runtime and Caveman Cloud via `POST /v1/route`, transmitting prompt text tails, signals, and selected model targets [proxy/internal/cloudlink/link.go:1-178](), [packages/cli/src/index.ts:75-75]().
*   **Live-Zone Compression**: Context management guards that compress active conversation turns while protecting pinned or cached instruction regions from cache invalidation [proxy/CLAUDE.md:1-70]().
*   **Prefix Cache**: Provider-side caching mechanisms (e.g., Anthropic prompt caching, Bedrock cache points) managed via cache prefix monitoring and breakpoint planning to maximize hit rates [proxy/CLAUDE.md:1-70]().
*   **Wire Protocol**: The underlying API grammar of an agent connection (e.g., `anthropic-messages`, `openai-chat`, `openai-responses`, `gemini-generatecontent`) mapped in agent profile specifications [packages/cli/src/agents.generated.ts:1-11]().
*   **Soft Provider**: Integrated third-party or experimental provider adapters mapped in routing catalogs with graceful degradation paths [packages/cli/src/index.ts:1-100]().

```mermaid
sequenceDiagram
    participant AG as "Agent Client"
    participant PX as "caveman-proxy (gateway/proxy.go)"
    participant CL as "CloudLink (cloudlink/link.go)"
    participant CC as "Caveman Cloud (/v1/route)"
    participant UP as "LLM Provider Upstream"

    AG->>PX: POST /v1/messages (RouteAsk)
    PX->>CL: Evaluate RouteAsk (route-ask-v1)
    alt Cloud Available & Signed In
        CL->>CC: POST /v1/route (signals, text tail)
        CC-->>CL: RouteAnswer (selected model/effort)
    else Cloud Unavailable / Timeout
        CL-->>PX: Fail-open default routing
    end
    PX->>UP: Forward transformed request (Byte-Safe)
    UP-->>PX: Stream / Response
    PX-->>AG: Return response & record stats
```
Sources: [packages/cli/src/index.ts:75-75](), [proxy/internal/cloudlink/link.go:1-178](), [proxy/CLAUDE.md:1-70]()

---

## 4. CLI, Installation & Integrations

*   **Injection Completeness**: A profile metric (`declarative`, `builder-assisted`, `code-only`) describing how fully an agent profile integrates environment variables and configuration overrides [packages/cli/src/agents.generated.ts:43-43]().
*   **Ownership Journal**: Install metadata tracking files maintained by `installer/lib/owned-install.js` that record files written during agent wrapping to ensure clean uninstalls and safe settings merging [packages/cli/src/index.ts:1-100]().
*   **Pinned Ref**: Specific git commit hashes or release tags pinned in scripts (`BINARY_RELEASE`, `BLOCKS_RELEASE`) ensuring reproducible builds and binary downloads [packages/cli/src/index.ts:43-46]().
*   **Wedge Installer**: CLI installation logic that modifies agent configuration files and inserts proxy redirection hooks [packages/cli/src/index.ts:1-100]().
*   **Modules**: Configurable CLI capability groups (e.g., `output`, `input`, `routing`, `scripts`, `browse`) managed via `packages/cli/src/modules/registry.ts` [packages/cli/src/modules/registry.ts:1-85]().
*   **Capability**: Multi-layered configuration values resolved across defaults, global settings, project files, and environment variables [packages/cli/src/modules/apply.ts:35-44]().
*   **Drift Probe**: Automated CI verification workflows that detect version drift between installed agent binaries and expected wrapper behaviors [packages/cli/src/index.ts:1-100]().
*   **Trusted Publishing**: Secure CI artifact release mechanisms utilizing signed checksums and OIDC provider verification [packages/cli/src/index.ts:1-50]().

Sources: [packages/cli/src/agents.generated.ts:1-48](), [packages/cli/src/modules/registry.ts:81-85](), [packages/cli/src/modules/apply.ts:35-44]()

---

## 5. Ecosystem & Companion Tools

*   **cavemem**: Durable BM25 memory and knowledge store (`mem/`) offering CLI, JavaScript, Python clients, and MCP integration [packages/cli/src/index.ts:1-100]().
*   **cavecrew**: Multi-agent orchestration framework (`skills/cavecrew/`) providing specialized subagent roles (investigator, builder, reviewer) and model overrides [packages/cli/src/index.ts:1-100]().
*   **Cave Score**: Quantitative metric calculated by the learn subsystem (`packages/cli/src/learn-autopilot.ts`) evaluating token savings, cache hygiene, and prompt optimization efficiency [packages/cli/src/index.ts:41-41]().

Sources: [packages/cli/src/index.ts:41-41]()