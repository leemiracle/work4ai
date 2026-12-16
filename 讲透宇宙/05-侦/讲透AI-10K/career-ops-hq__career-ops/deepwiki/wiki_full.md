# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.ar.md](README.ar.md)
- [README.cn.md](README.cn.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.ua.md](README.ua.md)
- [README.zh-TW.md](README.zh-TW.md)
- [VERSION](VERSION)
- [package.json](package.json)
- [providers/README.md](providers/README.md)
- [providers/recruitee.mjs](providers/recruitee.mjs)
- [providers/smartrecruiters.mjs](providers/smartrecruiters.mjs)
- [scaffolder/package.json](scaffolder/package.json)
- [tests/README.md](tests/README.md)
- [tests/providers/recruitee.test.mjs](tests/providers/recruitee.test.mjs)
- [tests/providers/smartrecruiters.test.mjs](tests/providers/smartrecruiters.test.mjs)
- [tests/root-tests-registration.test.mjs](tests/root-tests-registration.test.mjs)
- [web/CHANGELOG.md](web/CHANGELOG.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



**career-ops** (also known as **careerops**) is a technical, local-first framework designed to turn any AI coding CLI into a high-fidelity job search command center [README.md:59-61](). Version `1.33.0` [VERSION:1]() delivers a precise filtering engine that prioritizes intentionality and human-in-the-loop decision-making over automated mass applications [README.md:61-70]().

It bridges the gap between raw job listings and professional applications by providing an automated evaluation pipeline, a zero-token discovery engine, and a robust document generation system—all managed through flat files in your local environment.

---

### Core Philosophy

The system is built on three foundational pillars:
1.  **Local-First:** All sensitive data (CVs, application history, notes) remains on your machine. The system uses a flat-file database architecture (primarily `applications.md` and `portals.yml`) to ensure portability and privacy [package.json:46-48]().
2.  **AI-Agnostic:** While optimized for **Claude Code**, the system supports any agent-skill standard CLI, including **Gemini CLI**, **Codex**, **OpenCode**, and **Grok** [package.json:4-8](), [README.md:61-76](). For cost management and routing strategies, see [Supported AI CLIs & Cost Management](#1.2).
3.  **Human-in-the-Loop:** The system never submits applications automatically. It provides intelligence (Block A-H evaluations, tailored CVs, and negotiation scripts), but the final decision and action always reside with the user [README.cn.md:61-80]().

For installation prerequisites and first-run setup, see [Getting Started & Setup](#1.1).

Sources: [README.md:59-76](), [package.json:4-8](), [VERSION:1]()

---

### System Architecture Map

The following diagram maps the high-level subsystems to their primary code entities, bridging natural language concepts to the actual codebase structure.

**System Architecture Map**
```mermaid
graph TD
    subgraph Discovery ["Discovery Engine (scan.mjs)"]
        Scanner["scan.mjs"]
        PortalsConfig["portals.yml"]
        ProviderModules["providers/*.mjs"]
    end

    subgraph Evaluation ["Evaluation Pipeline"]
        Runner["batch-runner.sh"]
        OfertaMode["modes/oferta.md"]
        Evaluators["gemini-eval.mjs / ollama-eval.mjs"]
    end

    subgraph Artifacts ["Document Generation"]
        PDFGen["generate-pdf.mjs"]
        CVVerify["verify-cv-facts.mjs"]
        Tailor["openai-tailor.mjs"]
    end

    subgraph Tracking ["Lifecycle & Tracking"]
        TrackerScript["tracker.mjs"]
        AppLedger["applications.md"]
        VerifyPipeline["verify-pipeline.mjs"]
    end

    PortalsConfig --> Scanner
    ProviderModules --> Scanner
    Scanner --> AppLedger
    AppLedger --> Runner
    Runner --> OfertaMode
    OfertaMode --> PDFGen
    PDFGen --> CVVerify
    AppLedger --> TrackerScript
    TrackerScript --> VerifyPipeline
```
Sources: [package.json:22-65](), [README.md:59-70]()

---

### Data Contract: Two-Layer Architecture

`career-ops` maintains a strict boundary between core engine files and user data through a two-layer data contract. This allows seamless system updates without overwriting personal career information or custom profiles.

| Layer | Primary Files / Paths | Responsibility |
| :--- | :--- | :--- |
| **System Layer** | `update-system.mjs`, `modes/`, `scripts/`, `providers/` | Logic, prompts, templates, and scanners. Updated via `npm run update` [package.json:31-34](). |
| **User Layer** | `cv.md`, `profile.yml`, `data/`, `applications.md`, `portals.yml` | Personal facts, job history, and configuration. Never overwritten by the updater. |

For a deep dive into `SYSTEM_PATHS`, `USER_PATHS`, fork-local paths, path resolution, and the update lifecycle, see [Data Contract: System vs. User Layer](#1.3).

Sources: [package.json:31-34](), [README.cn.md:61-68]()

---

### Major Subsystems

- **Evaluation Pipeline:** Ingests JDs and evaluates candidate fit using the A-H framework (`modes/oferta.md`, `batch-runner.sh`) [CHANGELOG.md:8]().
- **Job Discovery & Scanning:** Zero-token parsing of portals (`scan.mjs`, `portals.yml`, `providers/`) [package.json:38-45]().
- **CV & Document Generation:** Generates ATS-optimized PDFs and LaTeX exports (`generate-pdf.mjs`, `verify-cv-facts.mjs`) [package.json:22-27]().
- **Application Tracking & Lifecycle:** Manages flat-file records (`applications.md`, `tracker.mjs`) [package.json:46]().
- **Dashboard & Web UI:** Provides local visualization via Go TUI (`dashboard/main.go`) and Next.js web application (`web/`) [package.json:68-69](), [web/package.json:5-12]().

Sources: [package.json:22-69](), [CHANGELOG.md:8](), [web/package.json:5-12]()

---

### Manifesto, Community & Governance

The project is governed by the **CareerOps Manifesto**, outlining candidate rights in an AI-driven hiring landscape. It includes an auditable cryptographic signature ledger in `SIGNATURES.md` managed by `manifesto.mjs` [package.json:71]().

**Manifesto & Signature Logic**
```mermaid
graph LR
    subgraph Public ["Public Engagement"]
        ManifestoDoc["MANIFESTO.md"]
        Guestbook["GitHub Discussions"]
    end

    subgraph Logic ["Ingestion Pipeline"]
        ManifestoScript["manifesto.mjs"]
        LedgerBot["ledger-bot (CI)"]
    end

    subgraph Ledger ["Audit Trail"]
        SignaturesFile["SIGNATURES.md"]
    end

    Guestbook --> LedgerBot
    LedgerBot --> ManifestoScript
    ManifestoScript --> SignaturesFile
    ManifestoDoc -.-> SignaturesFile
```
For details on contributor recognition, the audit ledger, and governance rules, see [Manifesto, Community & Governance](#1.4).

Sources: [package.json:71](), [README.cn.md:87-90]()

---

### Child Pages

*   [Getting Started & Setup](#1.1) — Prerequisites, npx installer, onboarding, and `doctor.mjs` verification.
*   [Supported AI CLIs & Cost Management](#1.2) — AI-agnostic CLI routing, spend tiers, and local Ollama models.
*   [Data Contract: System vs. User Layer](#1.3) — Boundary between system files and user files, path resolvers, and update lifecycles.
*   [Manifesto, Community & Governance](#1.4) — CareerOps Manifesto, `SIGNATURES.md` ledger, and governance documentation.

---

# Page: Getting Started & Setup

# Getting Started & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.grok/skills/career-ops/SKILL.md](.grok/skills/career-ops/SKILL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LEGAL_DISCLAIMER.md](LEGAL_DISCLAIMER.md)
- [OPENCODE.md](OPENCODE.md)
- [TRADEMARK.md](TRADEMARK.md)
- [docs/CODEX.md](docs/CODEX.md)
- [docs/HERMES.md](docs/HERMES.md)
- [docs/RUNNING_ON_A_BUDGET.md](docs/RUNNING_ON_A_BUDGET.md)
- [docs/SETUP.md](docs/SETUP.md)
- [docs/SUPPORTED_CLIS.md](docs/SUPPORTED_CLIS.md)
- [doctor.mjs](doctor.mjs)
- [jsonc-parse.mjs](jsonc-parse.mjs)
- [openai-tailor.mjs](openai-tailor.mjs)
- [opencode.example.json](opencode.example.json)
- [scaffolder/README.md](scaffolder/README.md)
- [scaffolder/bin/cli.mjs](scaffolder/bin/cli.mjs)
- [scaffolder/bin/skill-entrypoints.mjs](scaffolder/bin/skill-entrypoints.mjs)
- [tests/claude-web-setup-docs.test.mjs](tests/claude-web-setup-docs.test.mjs)
- [tests/doctor-cli-resolution.test.mjs](tests/doctor-cli-resolution.test.mjs)
- [tests/jsonc-parse.test.mjs](tests/jsonc-parse.test.mjs)
- [tests/playwright-mcp-detection.test.mjs](tests/playwright-mcp-detection.test.mjs)

</details>



This wiki page provides full technical documentation for initializing and verifying a `career-ops` environment. The system functions as a local-first, AI-agnostic command center that integrates with AI coding CLIs to automate job discovery, evaluation, and document tailoring.

---

## 1. Prerequisites

Before setting up a workspace, the environment must satisfy specific runtime and tooling requirements:

*   **Node.js**: Version **18+** is required, but version **22.5.0 or later** is highly recommended [docs/SETUP.md:6](), [doctor.mjs:77-81](). The advanced tracker implementation (`tracker.mjs`) utilizes `node:sqlite`, which requires Node.js >= 22.5.0 [doctor.mjs:86-90](). Lower Node versions gracefully fall back on markdown tracking without SQLite indexing [doctor.mjs:88-90]().
*   **AI Coding CLI**: A compatible CLI agent supporting the agent-skill interface (e.g., Claude Code, OpenCode, Codex, Qwen Code, Antigravity CLI, or Grok Build CLI) [docs/SETUP.md:5](), [scaffolder/bin/cli.mjs:21-30]().
*   **Playwright**: Required for headless browser interactions, job portal scraping, and PDF generation [docs/SETUP.md:119-123]().

Sources: [docs/SETUP.md:3-8](), [doctor.mjs:74-98]()

---

## 2. The `npx` Installer & Scaffolder

The primary mechanism for initializing a clean environment is the `npx` scaffolder package [`@santifer/career-ops`](scaffolder/bin/cli.mjs:2) [docs/SETUP.md:54]().

### Execution Flow of `npx career-ops init`
When executed, `scaffolder/bin/cli.mjs` performs the following automated sequence:
1.  Queries the GitHub API (`LATEST_RELEASE`) to determine the latest stable release tag [scaffolder/bin/cli.mjs:15-80]().
2.  Clones the repository at the targeted depth into the designated workspace folder (defaulting to `./career-ops`) [scaffolder/bin/cli.mjs:106-115]().
3.  Spawns `npm install` within the target directory to materialize dependencies [scaffolder/bin/cli.mjs:118-125]().
4.  Executes `ensureSkillEntrypoints()` from `scaffolder/bin/skill-entrypoints.mjs` to bootstrap CLI skill pointer files (`.agents/skills/career-ops/SKILL.md`) for all supported vendors [scaffolder/bin/skill-entrypoints.mjs:86-124]().

**Diagram: Scaffolder & Skill Bootstrapping Architecture**
```mermaid
graph TD
    UserCmd["User Entry: npx @santifer/career-ops init"] --> Scaffolder["cli.mjs (Scaffolder Main)"]
    Scaffolder --> GitHubAPI["Fetch GitHub /releases/latest"]
    GitHubAPI --> GitClone["execFileSync('git', ['clone', '--depth=1', ...])"]
    GitClone --> NpmInstall["execFileSync('npm', ['install'])"]
    NpmInstall --> SkillBoot["ensureSkillEntrypoints() [skill-entrypoints.mjs]"]
    
    subgraph "Code Entity Space"
        Scaffolder
        SkillBoot
        SkillEntrypoints["SKILL_ENTRYPOINTS array (.claude, .opencode, .grok, etc.)"]
        CanonicalSkill[".agents/skills/career-ops/SKILL.md"]
    end
    
    SkillBoot --> SkillEntrypoints
    SkillEntrypoints -- "Materializes Pointers" --> CanonicalSkill
```

Sources: [scaffolder/bin/cli.mjs:1-162](), [scaffolder/bin/skill-entrypoints.mjs:1-124]()

---

## 3. First-Run Onboarding

The installer intentionally avoids pre-creating user configuration files (`cv.md`, `profile.yml`, `portals.yml`) [scaffolder/bin/cli.mjs:4-8](). Their absence acts as a state trigger for the AI agent upon first launch [scaffolder/bin/cli.mjs:4-8]().

### Natural Language to Code Entity Space: Onboarding Mapping
When an AI CLI is opened inside the newly initialized directory, the system-level prompts (`AGENTS.md`) detect the unconfigured state and initiate a conversational interview.

**Diagram: Natural Language to Code Entity Space Onboarding Mapping**
```mermaid
graph TD
    NLUser["User (Natural Language Dialogue)"] -- "Provides Resume & Target Roles" --> AIAgent["AI Coding Agent (Claude, OpenCode, Codex, etc.)"]
    
    subgraph "Code Entity Space"
        AIAgent -- "Parses & Writes" --> MasterCV["cv.md (Master Professional History)"]
        AIAgent -- "Configures Parameters" --> ProfileYAML["config/profile.yml"]
        AIAgent -- "Sets Search Portals" --> PortalsYAML["config/portals.yml"]
        DoctorCheck["doctor.mjs"] --> MasterCV
        DoctorCheck --> ProfileYAML
    end
    
    MasterCV -- "Base Context for Evaluation Blocks" --> EvalPipeline["Core Evaluation Pipeline"]
    ProfileYAML -- "Defines spend_tier Routing" --> ModelRouter["AI CLI Router"]
```

Sources: [scaffolder/bin/cli.mjs:4-8](), [docs/SETUP.md:63-65]()

---

## 4. Configuring `cv.md` & `profile.yml`

After onboarding (or manual editing), the workspace relies on two primary configuration targets:

### `cv.md`
Maintains the master professional history in structured Markdown. It serves as the immutable reference document evaluated against job descriptions (via evaluation block B: CV Match) and acts as the source for PDF document generation.

### `config/profile.yml`
Controls global operational settings, notably the `spend_tier` property which determines model selection and cost profiles during batch processing and evaluations [docs/RUNNING_ON_A_BUDGET.md:19-25]().

| Spend Tier | Operational Behavior |
| :--- | :--- |
| `economy` | Routes to the cheapest, highest-throughput models without extended thinking. Recommended for broad volume scanning [docs/RUNNING_ON_A_BUDGET.md:23](). |
| `standard` | Balances capability and cost. The default fallback tier if the property is omitted [docs/RUNNING_ON_A_BUDGET.md:24](). |
| `premium` | Leverages advanced reasoning models with adaptive extended thinking for complex offers [docs/RUNNING_ON_A_BUDGET.md:25](). |

Sources: [docs/RUNNING_ON_A_BUDGET.md:17-37]()

---

## 5. Setup Verification via `doctor.mjs`

The setup diagnostic utility [`doctor.mjs`](doctor.mjs:4) validates system dependencies, Node versions, local configurations, and billing credentials.

### Diagnostic Execution
```bash
node doctor.mjs             # Run the full diagnostic report
node doctor.mjs --json      # Output machine-readable onboarding state
node doctor.mjs --strict    # Probe reachability of all portals.yml entries
```

The validation suite executes a series of decoupled checks, including `checkNodeVersion()`, `checkBillingSource()`, and dependency resolution checks [doctor.mjs:74-156](). In particular, `checkBillingSource()` scans environment variables like `ANTHROPIC_API_KEY` and cloud overrides (`CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`) to alert users if billing defaults to per-token API fees rather than an active subscription plan [doctor.mjs:105-144]().

**Diagram: Setup Verification & Diagnostic Logic**
```mermaid
graph TD
    CLIInvoke["node doctor.mjs"] --> ValidateFlags["validateFlags() [lib/cli-flags.mjs]"]
    ValidateFlags --> CheckNode["checkNodeVersion()"]
    CheckNode --> CheckBilling["checkBillingSource()"]
    CheckBilling --> CheckDeps["checkDependencies()"]
    
    subgraph "Code Entity Space: Verification Modules"
        CheckNode -- "Inspects process.versions.node" --> NodeSqliteCheck["Detects node:sqlite >= 22.5"]
        CheckBilling -- "Inspects process.env" --> BillingWarning["Detects ANTHROPIC_API_KEY vs Subscriptions"]
        CheckDeps -- "existsSync(node_modules)" --> ModuleStatus["Validates npm install state"]
    end
    
    CheckDeps --> FinalReport["Prints Pass/Fail Diagnostic Checklist"]
```

Sources: [doctor.mjs:1-157](), [docs/SETUP.md:138-143]()

---

# Page: Supported AI CLIs & Cost Management

# Supported AI CLIs & Cost Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/labeler.yml](.github/labeler.yml)
- [.grok/skills/career-ops/SKILL.md](.grok/skills/career-ops/SKILL.md)
- [batch-evaluate-gemini.mjs](batch-evaluate-gemini.mjs)
- [docs/HERMES.md](docs/HERMES.md)
- [docs/RUNNING_ON_A_BUDGET.md](docs/RUNNING_ON_A_BUDGET.md)
- [docs/SUPPORTED_CLIS.md](docs/SUPPORTED_CLIS.md)
- [gemini-eval.mjs](gemini-eval.mjs)
- [lib/context-budget.mjs](lib/context-budget.mjs)
- [lib/golden-budget-analysis.mjs](lib/golden-budget-analysis.mjs)
- [ollama-eval.mjs](ollama-eval.mjs)
- [openai-eval.mjs](openai-eval.mjs)
- [openai-tailor.mjs](openai-tailor.mjs)
- [openrouter-runner.mjs](openrouter-runner.mjs)
- [scaffolder/README.md](scaffolder/README.md)
- [scaffolder/bin/cli.mjs](scaffolder/bin/cli.mjs)
- [scaffolder/bin/skill-entrypoints.mjs](scaffolder/bin/skill-entrypoints.mjs)
- [tests/evaluator-score-cell.test.mjs](tests/evaluator-score-cell.test.mjs)
- [tests/ollama-eval-endpoint.test.mjs](tests/ollama-eval-endpoint.test.mjs)
- [tests/ollama-eval.test.mjs](tests/ollama-eval.test.mjs)
- [tests/openrouter-tracker-tsv.test.mjs](tests/openrouter-tracker-tsv.test.mjs)
- [tests/token-tracker.test.mjs](tests/token-tracker.test.mjs)
- [tracker-sync-check.mjs](tracker-sync-check.mjs)
- [utils/token-tracker.mjs](utils/token-tracker.mjs)
- [web/src/lib/clis.ts](web/src/lib/clis.ts)
- [web/src/lib/run-cli-support.mjs](web/src/lib/run-cli-support.mjs)
- [web/tests/lib/clis-coverage.test.mjs](web/tests/lib/clis-coverage.test.mjs)
- [web/tests/lib/clis-permissions.test.mjs](web/tests/lib/clis-permissions.test.mjs)
- [web/tests/lib/run-cli-support.test.mjs](web/tests/lib/run-cli-support.test.mjs)

</details>



## Purpose & Scope
This page details the AI-agnostic architecture of `career-ops`, documenting the supported command-line interface (CLI) runners, the `spend_tier` cost-routing mechanisms, standalone offline/free evaluators (Gemini, Ollama, OpenAI-compatible, OpenRouter), and token usage tracking.

Sources: [docs/RUNNING_ON_A_BUDGET.md:1-13](), [web/src/lib/clis.ts:6-34]().

---

## Supported AI CLIs & Agent Execution

`career-ops` does not bind to a single LLM vendor. Instead, it defines an execution layer over standard AI coding CLIs through prompt files located under `modes/` [docs/RUNNING_ON_A_BUDGET.md:5-13]() and structured CLI specification registries [web/src/lib/clis.ts:8-34]().

The codebase defines known CLI specifications in `web/src/lib/clis.ts` via the `CliSpec` type, mapping identifiers to binaries, headless arguments, stream parsers, and error filters [web/src/lib/clis.ts:8-34]().

| CLI Name | Identifier | Binary | Headless Execution / Run Pattern | Primary Source |
| :--- | :--- | :--- | :--- | :--- |
| **Claude Code** | `claude` | `claude` | `claude -p "prompt"` | [web/src/lib/clis.ts:60]() |
| **Codex** | `codex` | `codex` | `codex exec "prompt"` | [web/src/lib/clis.ts:61]() |
| **Gemini CLI** | `gemini` | `gemini` | `gemini -p "prompt"` | [web/src/lib/clis.ts:62]() |
| **OpenCode** | `opencode` | `opencode` | `opencode run "prompt"` | [web/src/lib/clis.ts:63]() |
| **GitHub Copilot CLI** | `copilot` | `copilot` | `copilot -p "prompt"` | [web/src/lib/clis.ts:64]() |
| **Qwen CLI** | `qwen` | `qwen` | `qwen -p "prompt"` | [web/src/lib/clis.ts:65]() |
| **Antigravity CLI** | `antigravity` | `agy` | `agy -p "prompt"` | [web/src/lib/clis.ts:66]() |
| **Grok Build CLI** | `grok` | `grok` | `grok -p "prompt"` | [web/src/lib/clis.ts:71]() |

### Diagram: Natural Language Space to Code Entity Space (CLI Resolution)

"CLI Resolution Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space (User Environment)"
        A["User Input / CLI Selection"] -->|Bin Resolution| B["findBin() in web/src/lib/clis.ts"]
    end

    subgraph "Code Entity Space (System Logic)"
        B -->|Matches| C["KNOWN array in web/src/lib/clis.ts"]
        C -->|Defines| D["CliSpec structure"]
        D -->|Implements| E["args(prompt) function"]
        D -->|Implements| F["streamArgs(prompt) function"]
        D -->|Implements| G["parseEvent(line) function"]
    end
```

Sources: [web/src/lib/clis.ts:8-34](), [web/src/lib/clis.ts:59-72](), [web/src/lib/clis.ts:120-133]().

---

## Cost Management & `spend_tier` Routing

To regulate API token consumption during high-volume scanning and evaluation, `career-ops` provides a configuration parameter called `spend_tier` inside `config/profile.yml` [docs/RUNNING_ON_A_BUDGET.md:17-34]().

### Spend Tier Behaviors
*   **`economy`**: Directs the worker to the cheapest, fastest models without extended thinking, optimizing for high-volume scanning [docs/RUNNING_ON_A_BUDGET.md:21-27]().
*   **`standard`**: Uses balanced models with a pre-screen gate that drops mismatched job offers prior to full evaluation [docs/RUNNING_ON_A_BUDGET.md:24-27]().
*   **`premium`**: Deploys high-capability models with adaptive extended thinking for complex or high-stakes offers [docs/RUNNING_ON_A_BUDGET.md:25-27]().

In batch execution scripts like `batch-evaluate-gemini.mjs`, this tier string is programmatically mapped to specific underlying model identifiers [batch-evaluate-gemini.mjs:50-71]().

### Diagram: Natural Language Space to Code Entity Space (Spend Tier Routing)

"Spend Tier Routing Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (User Config)"
        A["Profile spend_tier setting"] -->|Reads value| B["config/profile.yml"]
    end

    subgraph "Code Entity Space (System Logic)"
        B -->|Parsed by| C["readSpendTier() in batch-evaluate-gemini.mjs"]
        C -->|Passed to| D["spendTierToModel() function"]
        D -->|Maps to| E["gemini-2.5-flash-lite (economy)"]
        D -->|Maps to| F["gemini-2.5-flash (standard)"]
        D -->|Maps to| G["gemini-2.5-pro (premium)"]
    end
```

Sources: [docs/RUNNING_ON_A_BUDGET.md:17-34](), [batch-evaluate-gemini.mjs:50-71]().

---

## Standalone Evaluators & Local Models

When interactive coding CLIs are not desired, standalone Node.js evaluators bypass subprocess CLIs and communicate directly with model providers while maintaining identical output schemas and token metrics [gemini-eval.mjs:13-18](), [ollama-eval.mjs:3-10](), [openai-eval.mjs:3-12](), [openrouter-runner.mjs:3-12]().

### Evaluator Scripts
*   **`gemini-eval.mjs`**: Interfaces directly with Google's Generative AI SDK using `GEMINI_API_KEY` [gemini-eval.mjs:25-71]().
*   **`ollama-eval.mjs`**: Connects to a local Ollama server (`http://localhost:11434`) for zero-cost, private processing [ollama-eval.mjs:81-112]().
*   **`openai-eval.mjs`**: Communicates with any OpenAI-compatible chat completion endpoint (OpenRouter, Together, Groq, DeepSeek, local vLLM/LM Studio) via `OPENAI_BASE_URL` and `OPENAI_API_KEY` [openai-eval.mjs:3-28]().
*   **`openrouter-runner.mjs`**: Fetches free-tier model rotators dynamically from the OpenRouter API (`https://openrouter.ai/api/v1/models`) to execute pipelines without incurring credit costs [openrouter-runner.mjs:116-160]().

Sources: [gemini-eval.mjs:13-71](), [ollama-eval.mjs:3-112](), [openai-eval.mjs:3-28](), [openrouter-runner.mjs:3-160]().

---

## Token Tracking & Budgeting

Token usage across all evaluators and CLI runs is aggregated through `TokenAccumulator` instances defined in `utils/token-tracker.mjs`, ensuring consistent accounting of input, output, and cached token pools [gemini-eval.mjs:47-51](), [openrouter-runner.mjs:31-40](), [ollama-eval.mjs:34-39]().

Context budget constraints are managed via `buildBudgetedPrompt` in `lib/context-budget.mjs`, preventing oversized job descriptions or lengthy CV structures from exceeding model context limits [gemini-eval.mjs:58](), [ollama-eval.mjs:35]().

Sources: [gemini-eval.mjs:47-58](), [utils/token-tracker.mjs:1-50](), [lib/context-budget.mjs:1-20]().

---

# Page: Data Contract: System vs. User Layer

# Data Contract: System vs. User Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [config/local-paths.example.txt](config/local-paths.example.txt)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [path-resolver.mjs](path-resolver.mjs)
- [reserve-report-num.mjs](reserve-report-num.mjs)
- [test-all.mjs](test-all.mjs)
- [tests/gitignore-reconcile.test.mjs](tests/gitignore-reconcile.test.mjs)
- [tests/reserve-report-num.test.mjs](tests/reserve-report-num.test.mjs)
- [tests/updater-local-paths.test.mjs](tests/updater-local-paths.test.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [tests/user-layer-gitignored.test.mjs](tests/user-layer-gitignored.test.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)
- [validate-system-paths-coverage.mjs](validate-system-paths-coverage.mjs)

</details>



The CareerOps architecture is built on a strict **two-layer data contract** [DATA_CONTRACT.md:3-3](). This design ensures that core framework logic (System Layer) can be updated automatically via upstream releases while protecting the candidate's personal data, custom workflows, and work products (User Layer) from being overwritten or exposed [update-system.mjs:4-7]().

---

## The Two-Layer Architecture

The system distinguishes between repository-owned code and user-owned data. This boundary is enforced by `update-system.mjs` during the update lifecycle and validated by `validate-system-paths-coverage.mjs` and `test-all.mjs` before any changes are merged [test-all.mjs:4-7](); [update-system.mjs:4-7](); [validate-system-paths-coverage.mjs:4-11]().

### 1. User Layer (Personal & Immutable)
These files contain personal data, custom configurations, and operational work product. They are never modified by upstream updates [DATA_CONTRACT.md:7-8]() and are typically `.gitignore`d to prevent accidental leakage of PII into public forks [tests/user-layer-gitignored.test.mjs:3-6]().

| File/Path | Purpose |
| :--- | :--- |
| `cv.md` | Primary source of truth for the candidate's professional history [DATA_CONTRACT.md:11-11](). |
| `config/profile.yml` | Candidate identity, target roles, and compensation range [DATA_CONTRACT.md:12-12](). |
| `data/applications.md` | The canonical flat-file application tracker database [DATA_CONTRACT.md:32-32](). |
| `modes/_profile.md` | User-specific archetypes, narrative, and negotiation scripts [DATA_CONTRACT.md:16-16](). |
| `modes/_custom.md` | Procedural house rules, custom workflows, and output preferences [DATA_CONTRACT.md:17-17](). |
| `reports/*.md` | Generated AI evaluation reports for specific job descriptions [AGENTS.md:13-14](). |
| `interview-prep/` | Accumulated STAR+R stories and company-specific prep notes [DATA_CONTRACT.md:21-22](). |

### 2. System Layer (Code & Templates)
These files are auto-updatable components that define the operational engine, evaluation logic, and default instructions [AGENTS.md:14-14]().

| File/Path | Purpose |
| :--- | :--- |
| `*.mjs` | Core logic and utility scripts (e.g., `scan.mjs`, `generate-pdf.mjs`, `update-system.mjs`) [AGENTS.md:14-14](). |
| `modes/` | AI instructions for various evaluation and generation workflows (excluding `_profile.md` and `_custom.md`) [update-system.mjs:128-156](). |
| `templates/` | Base structures for CVs, cover letters, and state definitions [AGENTS.md:14-14](). |
| `dashboard/` | Go-based TUI dashboard application source code [AGENTS.md:14-14](). |

### Entity Mapping: Data Layer Enforcement
This diagram bridges Natural Language Space concepts to Code Entity Space identifiers, mapping how system enforcement scripts govern the file layers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        US["update-system.mjs"]
        VC["validate-system-paths-coverage.mjs"]
        SP["SYSTEM_PATHS (Array)"]
        UP["USER_PATHS (Array)"]
        GI[".gitignore"]
    end

    subgraph "Natural Language Space"
        SystemLayer["System Layer (Auto-Updatable)"]
        UserLayer["User Layer (Personal Data)"]
    end

    US -- "reads" --> SP
    US -- "ignores" --> UP
    VC -- "verifies coverage of" --> SP
    VC -- "verifies coverage of" --> UP
    UserLayer -- "defined by" --> UP
    SystemLayer -- "defined by" --> SP
    UserLayer -- "protected by" --> GI
```
Sources: [update-system.mjs:127-156](), [validate-system-paths-coverage.mjs:7-11](), [tests/user-layer-gitignored.test.mjs:3-9]()

---

## Path Resolution & Customization Precedence

The system provides robust mechanisms for resolving user data paths dynamically, enabling setups where personal directories reside outside the code repository root [AGENTS.md:18-28]().

### Data Root & Tracker Precedence
1. **Environment Variables**: `CAREER_OPS_ROOT` or `CAREER_OPS_DATA_DIR` explicitly overrides the data root directory [AGENTS.md:19-20]().
2. **Marker File**: A `.career-ops-data` file located in the repository root containing an absolute or relative path to the user data directory [AGENTS.md:21-21]().
3. **Repository Default**: The repository root directory itself [AGENTS.md:22-22]().

For application trackers specifically:
- **Explicit Override**: `CAREER_OPS_TRACKER` overrides the applications tracker file path [AGENTS.md:25-25]().
- **Reading**: Resolves to `{DATA_ROOT}/data/applications.md` if present, falling back to `{DATA_ROOT}/applications.md` [AGENTS.md:26-26]().
- **Writing**: Canonical write operations target `{DATA_ROOT}/data/applications.md` or the explicit override [AGENTS.md:27-27]().

### Fork-Local Paths
For contributors and users maintaining private forks with custom scripts not shipped upstream, `config/local-paths.txt` allows declaring "fork-local" paths [DATA_CONTRACT.md:15-15](). These paths are treated as user-owned during coverage validation and are preserved across updates [validate-system-paths-coverage.mjs:40-52]().

### Entity Mapping: Path Resolution Architecture
This diagram maps natural language configuration rules to their corresponding code functions and environment variables.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EnvVar["process.env.CAREER_OPS_ROOT"]
        MarkerFile[".career-ops-data"]
        DefaultRoot["Repository Root"]
        TrackerOverride["process.env.CAREER_OPS_TRACKER"]
        DataApp["data/applications.md"]
    end

    subgraph "Natural Language Space"
        RootResolution["Data Root Precedence"]
        TrackerResolution["Tracker Path Resolution"]
    end

    RootResolution -- "checked first" --> EnvVar
    RootResolution -- "checked second" --> MarkerFile
    RootResolution -- "fallback default" --> DefaultRoot
    TrackerResolution -- "explicit override" --> TrackerOverride
    TrackerResolution -- "canonical target" --> DataApp
```
Sources: [AGENTS.md:18-28](), [DATA_CONTRACT.md:15-15](), [validate-system-paths-coverage.mjs:40-52]()

---

## The Update Lifecycle & Self-Reexecution

System updates are orchestrated by `update-system.mjs` using an atomic, self-reexecuting mechanism designed to safely update core scripts without risking user data [update-system.mjs:4-21](); [update-system.mjs:30-38]().

### Update Workflow Steps
1. **Check**: `node update-system.mjs check` compares local version headers against upstream release channels [update-system.mjs:10-10]().
2. **Confirmation**: Applying updates requires explicit confirmation (`--confirm`) [update-system.mjs:11-12]().
3. **Backup Branch**: A safety backup branch (`backup-pre-update-...`) is created via `git` prior to writing any changes [update-system.mjs:90-93]().
4. **Selective Checkout**: Only paths explicitly enumerated in `SYSTEM_PATHS` are checked out from upstream `main` [update-system.mjs:127-128]().
5. **Re-execution**: If the updater script itself has changed, it generates an authenticated temporary token marker (`createReexecMarker()`) and re-executes the new updater script instance to finalize migration [update-system.mjs:30-48]().

```mermaid
sequenceDiagram
    participant User
    participant US as update-system.mjs
    participant Git as Git (Upstream)
    participant FS as Local File System
    participant TA as test-all.mjs

    User->>US: node update-system.mjs apply --confirm
    US->>Git: git fetch origin main
    US->>FS: Create backup branch (backup-pre-update-...)
    loop For each path in SYSTEM_PATHS
        US->>Git: git checkout origin/main -- [path]
        Git->>FS: Overwrite system file
    end
    US->>FS: reconcileGitignore() (Append new rules)
    US->>User: Update Complete
    User->>TA: node test-all.mjs
    TA->>FS: Run syntax & path coverage tests
    Note over TA: validate-system-paths-coverage.mjs ensures no orphans
```
Sources: [update-system.mjs:4-21](), [update-system.mjs:90-98](), [update-system.mjs:127-156](), [validate-system-paths-coverage.mjs:4-11]()

---

## Safety, Integrity Gates & Test Coverage

To maintain strict adherence to the data contract, several automated test suites run during CI and before code merges:

- **Path Coverage Verification**: `validate-system-paths-coverage.mjs` checks that every tracked file in the repository is explicitly assigned to either `SYSTEM_PATHS` or `USER_PATHS` (or an explicit exclusion), preventing orphan files from being left behind during updates [validate-system-paths-coverage.mjs:7-15]().
- **Gitignore Consistency**: `tests/user-layer-gitignored.test.mjs` parses `AGENTS.md` user-layer definitions and verifies against git ignore rules that candidate data files are properly git-ignored [tests/user-layer-gitignored.test.mjs:3-9](); [tests/user-layer-gitignored.test.mjs:106-118]().
- **Migration Simulation**: `updater-migration-tests.mjs` validates cross-version updater behavior, ensuring older updaters can fetch new system paths while respecting user-layer immutability [updater-migration-tests.mjs:3-8]().

Sources: [validate-system-paths-coverage.mjs:7-15](), [tests/user-layer-gitignored.test.mjs:3-9](), [updater-migration-tests.mjs:3-8]()

---

# Page: Manifesto, Community & Governance

# Manifesto, Community & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE/sign-manifesto.md](.github/PULL_REQUEST_TEMPLATE/sign-manifesto.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/agents/docs-drift.agent.md](.github/agents/docs-drift.agent.md)
- [.github/agents/i18n-sync.agent.md](.github/agents/i18n-sync.agent.md)
- [.github/agents/pr-brief.agent.md](.github/agents/pr-brief.agent.md)
- [.github/agents/repro.agent.md](.github/agents/repro.agent.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/auto-triage-scan-output.yml](.github/workflows/auto-triage-scan-output.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/gh-events-feed.yml](.github/workflows/gh-events-feed.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/ledger-bot.yml](.github/workflows/ledger-bot.yml)
- [.github/workflows/manifesto-guestbook.yml](.github/workflows/manifesto-guestbook.yml)
- [.github/workflows/no-user-data.yml](.github/workflows/no-user-data.yml)
- [.github/workflows/signature-ci.yml](.github/workflows/signature-ci.yml)
- [CITATION.cff](CITATION.cff)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [MANIFESTO.md](MANIFESTO.md)
- [SECURITY.md](SECURITY.md)
- [SIGNATURES.md](SIGNATURES.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/REVIEWING.md](docs/REVIEWING.md)
- [modes/update.md](modes/update.md)
- [tests/project-identity.test.mjs](tests/project-identity.test.mjs)

</details>



This page documents the philosophical foundation, immutable audit ledgers, automated signature pipelines, and governance model of the CareerOps project. It covers how community advocacy interacts with code contribution, the technical enforcement of system-vs-user data boundaries, and the maintainer hierarchy.

## The CareerOps Manifesto

The project is guided by the CareerOps Manifesto, which establishes core rights for candidates navigating automated hiring pipelines. 

### Core Principles
1. **Local-First Data Ownership:** All sensitive career data (CVs, trackers, interview notes) resides strictly on the candidate's local machine [SIGNATURES.md]().
2. **AI-Agnostic Operation:** Users are free to swap inference providers, routing requests through local models via Ollama or standard CLI tools without vendor lock-in [docs/FAQ.md]().
3. **Auditability:** Every system decision, scan result, and score modification is inspectable through plain-text logs and flat-file ledgers.

**Sources:** [SIGNATURES.md:1-7](), [docs/FAQ.md:1-24]()

---

## Signature Ledger (`SIGNATURES.md`)

The `SIGNATURES.md` file functions as a public, immutable audit ledger recording every community member who has endorsed the manifesto [SIGNATURES.md:1-17](). Signatories are tracked independently from code contributors [SIGNATURES.md:32-37]().

### Signature Data Schema

Each entry in `SIGNATURES.md` follows a strict formatting contract:

`- @username | Display Name | YYYY-MM-DD | "optional sentence" | id:github_id | src:url | n:ordinal`

* **`id:`**: The immutable GitHub User ID, preventing duplicate signatures from a single account [SIGNATURES.md:20-21]().
* **`n:`**: A permanent ordinal number frozen at merge time. If a signature is removed due to self-request or policy enforcement, its ordinal number is permanently retired rather than reassigned [SIGNATURES.md:22-27]().
* **`src:`**: A direct URL back to the original GitHub Discussion or Pull Request authorization session [SIGNATURES.md:22-23]().

**Sources:** [SIGNATURES.md:1-47]()

---

## Signature Ingestion Pipeline

The signature ingestion process bridges non-technical natural language submissions via GitHub Discussions to automated code commits in the repository.

### Natural Language to Code Entity Mapping

| Natural Language Concept | Code Entity / Workflow File | Technical Implementation |
| :--- | :--- | :--- |
| **User Submission** | `github.event.discussion` | Community discussion created under the `signatures` category [.github/workflows/ledger-bot.yml:22-24]() |
| **Validation & Bot Run** | `ledger-bot.yml` | Parses raw Markdown, strips invisible unicode, applies character caps, and checks deduplication [.github/workflows/ledger-bot.yml:50-89]() |
| **Immutable Ledger Write** | `github.rest.repos.createOrUpdateFileContents` | Commits the new line to `SIGNATURES.md` with an automated `Co-authored-by` trailer [.github/workflows/ledger-bot.yml:106-112]() |
| **Cache Revalidation** | `POST /api/revalidate-signatures` | Triggers immediate Next.js site revalidation for the manifesto profile card [.github/workflows/ledger-bot.yml:120-121]() |
| **Discord Broadcast** | `manifesto-guestbook.yml` | Posts signed confirmation embeds to the community Discord channel post-merge [.github/workflows/manifesto-guestbook.yml:1-11]() |

### Diagram: Signature Ingestion & Guestbook Workflow

```mermaid
graph TD
    User["Community Member\n(Natural Language)"] -- "Creates Discussion" --> GH["GitHub Discussions\n(Category: Signatures)"]
    GH -- "Trigger Event" --> LB[".github/workflows/ledger-bot.yml"]
    
    subgraph "Parsing & Sanitization Engine"
        LB --> ParseBody["Extract raw body & normalize (NFC)"]
        ParseBody --> Sanitize["Strip HTML comments, URLs, & control chars"]
        Sanitize --> CheckDup["Verify immutable id: via GitHub User API"]
    end
    
    CheckDup -- "Duplicate Found" --> CloseDup["Close Discussion & Reply with Permalink"]
    CheckDup -- "Unique Signature" --> CalcSeq["Calculate Immutable Ordinal n: max(n) + 1"]
    
    subgraph "Ledger Materialization"
        CalcSeq --> Append["Append Line to SIGNATURES.md"]
        Append --> CommitFile["createOrUpdateFileContents()\n(Commit as career-ops ledger)"]
    end
    
    CommitFile -- "Push to main" --> GB[".github/workflows/manifesto-guestbook.yml"]
    GB --> DiscordWebhook["POST Discord Webhook\n(#manifesto channel)"]
```

**Sources:** [.github/workflows/ledger-bot.yml:1-121](), [.github/workflows/manifesto-guestbook.yml:1-95]()

---

## Contributor Recognition & Governance

Project contributions are structured across distinct tiers, separating community advocacy, code authorship, and repository ownership.

### Contributor Tiers

* **Core Contributors:** Individuals maintaining sustained technical ownership over major subsystems with content authority within their scope [CONTRIBUTORS.md:5-7]().
* **Code & Doc Contributors:** Tracked via `.all-contributorsrc` and rendered inside `CONTRIBUTORS.md` using categorical icon mappings (`💻` code, `📖` docs, `🌍` translation, `⚠️` tests, `🔌` scanner provider) [.all-contributorsrc:1-16](), [CONTRIBUTORS.md:39-47]().
* **Community Voices:** Users who have successfully landed employment using CareerOps and opted in to share their metrics and feedback [CONTRIBUTORS.md:22-28]().

### Maintainer Ladder & Code Ownership

Project governance operates via a clear three-rung contributor ladder defined in `MAINTAINERS.md`: **Contributor**, **Reviewer**, and **Maintainer** [MAINTAINERS.md:21-35](). 

To prevent regressions in sensitive paths, repository routing is enforced via `.github/CODEOWNERS`:

```mermaid
graph TD
    PR["Incoming Pull Request"] --> CheckPath{"Path Classification"}
    
    CheckPath -- "Core System Files\n(/modes/_shared.md, /DATA_CONTRACT.md)" --> OwnerLead["Lead Maintainer Review\n(@santifer)"]
    CheckPath -- "Security / Updater\n(/update-system.mjs, /plugins-registry.json)" --> OwnerLead
    CheckPath -- "Area Specific\n(/tests/, /dashboard/, /providers/)" --> OwnerArea["Area Owner Review\n(@Scott-Emberson)"]
    CheckPath -- "Standard Files\n(Scanners, Docs, Utils)" --> CommunityReview["Reviewer / Maintainer Pool"]
    
    OwnerLead --> MergeAllowed["Branch Protection Gate Passed"]
    OwnerArea --> MergeAllowed
    CommunityReview --> MergeAllowed
```

**Sources:** [CONTRIBUTORS.md:1-47](), [MAINTAINERS.md:1-35](), [.github/CODEOWNERS:1-77]()

---

# Page: Core Evaluation Pipeline

# Core Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)

</details>



The Core Evaluation Pipeline is the engine of `career-ops`, transforming raw job descriptions (JDs) or URLs into structured decision intelligence. It moves beyond simple keyword matching to perform a holistic assessment of a role against the candidate's specific profile, career trajectory, work authorization, and corporate blacklist preferences.

The pipeline is designed to be **AI-agnostic** and **human-in-the-loop**, ensuring that while automated workflows and language models handle the heavy lifting of analysis, scoring, and document tailoring, the final decision to apply remains strictly under user control.

For deep technical details on individual blocks, batch processing, standalone runners, or calibration sets, refer to the child pages linked throughout this overview.

### Pipeline Architecture

The following diagram illustrates the end-to-end evaluation flow from initial discovery or manual ingestion through gating checks, AI evaluation, and persistence.

**End-to-End Evaluation Workflow**

```mermaid
graph TD
    subgraph "Ingestion Layer"
        A["scan.mjs / Manual URL"] --> B["Liveness Gate (modes/oferta.md)"]
        B -- "Live" --> C["Blacklist Gate (data/blacklist.md)"]
        B -- "Dead" --> D["Stop / Mark Inactive"]
    end

    subgraph "AI Evaluation (oferta mode)"
        C --> E["Step 0: Archetype Detection (modes/oferta.md)"]
        E --> F["Block A: Role Summary & Work Auth"]
        F --> G["Block B: CV Match (Two-Pass)"]
        G --> H["Blocks C-G: Strategy & Legitimacy"]
        H --> I["Block H: Customization (Score >= 4.5)"]
    end

    subgraph "Persistence & Output"
        I --> J["reports/*.md"]
        I --> K["data/applications.md"]
        I --> L["Tailored PDF / CV Generation"]
    end

    [modes/oferta.md:7-27]()
    [modes/auto-pipeline.md:5-68]()
    [batch/batch-prompt.md:85-106]()
    
    Sources: [modes/oferta.md](), [modes/auto-pipeline.md](), [batch/batch-prompt.md]()
```

### Subsystems and Child Pages

#### 1. Job Evaluation: The A-H Framework (`oferta` mode)
The core analytical workflow is defined in `modes/oferta.md` and executed via `modes/auto-pipeline.md`. It enforces strict preflight gates (liveness check for URLs and company blacklist checks against `data/blacklist.md`), archetype classification, a two-pass CV matching rule, 1-5 dimensional scoring, ghost-job detection, and work-authorization checks.

For details, see [Job Evaluation: The A-H Framework (oferta mode)](#2.1).

**Sources:** [modes/oferta.md:1-87](), [modes/auto-pipeline.md:1-68]()

#### 2. Batch Processing
For processing large volumes of job leads efficiently, the repository provides headless batch workers governed by `batch/batch-runner.sh` and `batch/batch-prompt.md`. This subsystem reads state from TSV files, runs parallel model inferences, and synchronizes updates using `reconcile-pipeline.mjs`.

For details, see [Batch Processing](#2.2).

**Sources:** [batch/batch-prompt.md:1-121]()

#### 3. Standalone AI Evaluators
To support environments outside of rich terminal interfaces, standalone headless evaluation scripts (`gemini-eval.mjs`, `ollama-eval.mjs`, `openai-eval.mjs`, `openrouter-runner.mjs`) execute single-item runs while maintaining the strict `SCORE_SUMMARY` reporting contract and token usage tracking.

For details, see [Standalone AI Evaluators](#2.3).

**Sources:** [modes/_shared.md:51-71]()

#### 4. Golden-Set Evaluation & Model Calibration
To maintain scoring stability and calibrate model judgment against real-world friction, the system utilizes the `evals/` test harness containing labeled synthetic JDs, fixture replays in CI, and the `calibrate.mjs` advisory report generator.

For details, see [Golden-Set Evaluation & Model Calibration](#2.4).

**Sources:** [analyze-patterns.mjs:1-24]()

### Data Entity Mapping & Feedback Loops

This diagram bridges natural language specifications with code entities, detailing how evaluation reports, tracker logs, and pattern detectors interact to form a closed-loop system.

**Pipeline Feedback and Data Flow**

```mermaid
graph LR
    subgraph "Natural Language & Config"
        CM["modes/_shared.md"]
        CP["config/profile.yml"]
        CV["cv.md"]
    end

    subgraph "Execution Scripts"
        OP["modes/oferta.md"]
        AP["analyze-patterns.mjs"]
        FP["followup-cadence.mjs"]
    end

    subgraph "Storage & Ledger"
        REP["reports/*.md"]
        APP["data/applications.md"]
        LOG["data/status-log.tsv"]
    end

    CM --> OP
    CP --> OP
    CV --> OP
    OP --> REP
    REP --> AP
    APP --> AP
    APP --> FP
    LOG --> AP

    [analyze-patterns.mjs:1-30]()
    [modes/_shared.md:11-35]()
    [modes/patterns.md:1-25]()
    
    Sources: [analyze-patterns.mjs](), [modes/_shared.md](), [modes/patterns.md]()
```

The pipeline concludes with downstream feedback loops implemented by scripts like `analyze-patterns.mjs` and `followup-cadence.mjs`. These scripts parse `data/applications.md` and linked reports in `reports/` to detect systemic rejection patterns, channel effectiveness across ATS vendors, and tech-stack gaps [analyze-patterns.mjs:1-54]().

**Sources:** [analyze-patterns.mjs:1-54](), [modes/patterns.md:1-54](), [modes/followup.md:1-40]()

---

# Page: Job Evaluation: The A-H Framework (oferta mode)

# Job Evaluation: The A-H Framework (oferta mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [browser-extract.mjs](browser-extract.mjs)
- [classify-tier.mjs](classify-tier.mjs)
- [fetch-jd.mjs](fetch-jd.mjs)
- [jd-similarity.mjs](jd-similarity.mjs)
- [jd-skill-gap.mjs](jd-skill-gap.mjs)
- [liveness-api.mjs](liveness-api.mjs)
- [match-star.mjs](match-star.mjs)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [role-matcher.mjs](role-matcher.mjs)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/browser-extract-flags.test.mjs](tests/browser-extract-flags.test.mjs)
- [tests/browser-extract.test.mjs](tests/browser-extract.test.mjs)
- [tests/classify-tier-position.test.mjs](tests/classify-tier-position.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/fixtures/linkedin-guest-closed.html](tests/fixtures/linkedin-guest-closed.html)
- [tests/fixtures/linkedin-guest-live-modal.html](tests/fixtures/linkedin-guest-live-modal.html)
- [tests/fixtures/linkedin-guest-live-onsite.html](tests/fixtures/linkedin-guest-live-onsite.html)
- [tests/jd-similarity-seniority.test.mjs](tests/jd-similarity-seniority.test.mjs)
- [tests/jd-skill-gap-heading-forms.test.mjs](tests/jd-skill-gap-heading-forms.test.mjs)
- [tests/jd-skill-gap-json-output.test.mjs](tests/jd-skill-gap-json-output.test.mjs)
- [tests/liveness-api-linkedin.test.mjs](tests/liveness-api-linkedin.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)
- [tests/role-matcher-level-tokens.test.mjs](tests/role-matcher-level-tokens.test.mjs)

</details>



The **Core Evaluation Pipeline** is the engine that transforms a raw Job Description (JD) or job URL into a structured decision-support report. This process is primarily defined in `modes/oferta.md` [modes/oferta.md:1-3]() and `modes/auto-pipeline.md` [modes/auto-pipeline.md:1-4](). The framework ensures every job is evaluated against the candidate's specific profile using a consistent methodology, separating untrusted external content from core evaluation logic.

## Evaluation Entrypoints & Gates

When a job URL or raw text is submitted, the system routes through strict pre-evaluation gates before invoking LLM token generation.

### 1. Extraction Strategy
URL inputs follow a prioritized extraction pipeline [modes/auto-pipeline.md:9-17]():
1. **Playwright (`browser_navigate` + `browser_snapshot`)**: Used for Single Page Applications (SPAs) like Lever, Ashby, or Greenhouse [modes/auto-pipeline.md:13]().
2. **CLI Extractor (`browser-extract.mjs`)**: Enabled via `scan.extractor: cli` in `config/profile.yml`. Runs `node browser-extract.mjs <url>` to produce a compact JSON payload (`{ url, title, text }`), reducing token overhead [browser-extract.mjs:15-23]().
3. **WebFetch**: Fallback for static job boards and HTML pages [modes/auto-pipeline.md:15]().
4. **WebSearch**: Last resort for secondary indexers [modes/auto-pipeline.md:16]().

### 2. Liveness Gate & Blacklist Gate
- **Liveness Check**: Validates that a URL is active before evaluation, preventing "phantom evaluations" of dead links or 404/410 pages [modes/oferta.md:9-15](). Zero-token checks are attempted first via `liveness-api.mjs` against public ATS endpoints [liveness-api.mjs:6-15]().
- **Blacklist Gate**: Checks posting companies against `data/blacklist.md`. Matches case- and punctuation-insensitively. On a hit, execution halts to surface the candidate's recorded decision and reason [modes/oferta.md:20-27]().

```mermaid
graph TD
    Input["Job Input (URL or Text)"] --> Extract["Extraction Strategy (browser-extract.mjs / WebFetch)"]
    Extract --> Liveness["Liveness Gate (liveness-api.mjs / liveness-browser.mjs)"]
    Liveness --> Blacklist["Blacklist Check (data/blacklist.md)"]
    Blacklist --> Step0["Archetype Detection & Block A-G Evaluation"]

    subgraph "Code Entity Space"
        Extract
        Liveness
        Blacklist
    end

    Sources["Sources: modes/oferta.md:9-27, modes/auto-pipeline.md:9-39, browser-extract.mjs:15-23, liveness-api.mjs:6-15"]
```
Sources: [modes/oferta.md:9-27](), [modes/auto-pipeline.md:9-39](), [browser-extract.mjs:15-23](), [liveness-api.mjs:6-15]().

## The A-H Framework: Blocks A-G and Two-Pass Rule

The evaluation is structured into seven core blocks (A-G) plus an optional eighth block (H) for high-scoring applications [modes/oferta.md:1-3]().

### Block A — Role Summary & Archetypes
Classifies the job into one of six primary archetypes (e.g., AI Platform Engineer, Agentic Workflows, Technical AI Product Manager) [batch/batch-prompt.md:108-120](). It includes:
- **Geo-mismatch check**: Compares structured location fields against JD body attendance requirements [modes/oferta.md:61-75]().
- **Work-authorization check**: Evaluates candidate residency and visa needs from `config/profile.yml` against explicit posting sponsorship disclosures [modes/oferta.md:76-87]().

### Block B — CV Match (Two-Pass Rule)
To eliminate AI anchoring and hallucination, Block B enforces a strict two-pass methodology [batch/batch-prompt.md:54-60]():
1. **Pass 1**: Analyze the JD *without* reading the CV to assign objective **Importance** tiers to each requirement.
2. **Pass 2**: Load `cv.md` and `article-digest.md` to evaluate candidate evidence against those requirements [batch/batch-prompt.md:104]().

### Blocks C-F & G — Strategy, Comp, STAR, and Legitimacy
- **Block C**: Level Strategy.
- **Block D**: Compensation Research (bounded by a hard cap of 5 WebSearch queries) [modes/oferta.md:33-41]().
- **Block E**: Personalization Summary.
- **Block F**: STAR Story mapping from `story-bank.md` [modes/_shared.md:25]().
- **Block G**: Posting Legitimacy (Ghost Job Detection, prompt injection defense, freshness signals) [modes/oferta.md:3-5]().

```mermaid
graph TD
    JD["Raw JD Data"] --> Pass1["Block B Pass 1: Importance Assignment (No CV)"]
    Pass1 --> Pass2["Block B Pass 2: Evidence Matching"]
    Pass2 --> CV["cv.md (Source of Truth)"]
    Pass2 --> Digest["article-digest.md (Metrics)"]
    Pass2 --> GapAnalysis["jd-skill-gap.mjs (Classification)"]

    subgraph "Natural Language & Code Space"
        Pass1
        Pass2
        GapAnalysis
    end

    Sources["Sources: batch/batch-prompt.md:54-60, modes/oferta.md:3-5, jd-skill-gap.mjs:4-13"]
```
Sources: [batch/batch-prompt.md:54-60](), [modes/oferta.md:3-5](), [jd-skill-gap.mjs:4-13]().

## Scoring System, Archetypes, and Block H

The system evaluates roles on a 1-5 scoring scale. Scores below `4.0` typically trigger a recommendation to skip or discard the posting [modes/oferta.md:26](). If the final evaluation score is `>= 4.5`, the `auto-pipeline` advances to **Block H**, drafting tailored application form responses using an assertive, evidence-driven tone ("I'm choosing you") [modes/auto-pipeline.md:61-87]().

Sources: [modes/oferta.md:26](), [modes/auto-pipeline.md:61-87]().

## Supporting Tooling & Utilities

The evaluation pipeline relies on several zero-LLM utility scripts to process skills, classify seniority, and match titles:

| Script / Module | Responsibility & Implementation Details |
| :--- | :--- |
| `jd-skill-gap.mjs` | Regex-based skill extractor (`extractJdSkills`) categorizing requirements against `cv.md` into `existing`, `supportedByResume`, or `gap` [jd-skill-gap.mjs:4-13](). |
| `classify-tier.mjs` | Weighted keyword parsing and position-based matching to classify seniority tiers (Intern, Entry, Mid, Senior, Lead, Principal). |
| `role-matcher.mjs` | Fuzzy title matcher (`normalizeTitle`, `ROLE_STOPWORDS`, `LEVEL_TOKENS`) preventing duplicate tracking records for identical requisitions [role-matcher.mjs:1-110](). |
| `jd-similarity.mjs` | Computes textual similarity between JDs to identify reposts or duplicate listings. |

Sources: [jd-skill-gap.mjs:4-13](), [role-matcher.mjs:1-110]().

## Execution Flow & Materialization

The outcome of an evaluation run is materialized into structured report files, tracker entries, and optional tailored PDFs.

```mermaid
graph LR
    Input["Job Posting URL / Text"] --> Pipeline["modes/auto-pipeline.md"]
    Pipeline --> Eval["modes/oferta.md (A-G Evaluation)"]
    Eval --> Report["reports/###-company-date.md"]
    Eval --> Tracker["data/applications.md"]
    Eval --> PDF["generate-pdf.mjs / generate-latex.mjs"]

    subgraph "Code Execution Path"
        Pipeline
        Eval
        PDF
    end

    Sources["Sources: modes/auto-pipeline.md:40-60, modes/oferta.md:1-3"]
```
Sources: [modes/auto-pipeline.md:40-60](), [modes/oferta.md:1-3]().

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch-tailor.mjs](batch-tailor.mjs)
- [batch/README.md](batch/README.md)
- [batch/batch-runner.sh](batch/batch-runner.sh)
- [examples/README.md](examples/README.md)
- [examples/cv-example.md](examples/cv-example.md)
- [examples/resume-example.md](examples/resume-example.md)
- [lib/cli-flags.mjs](lib/cli-flags.mjs)
- [modes/batch.md](modes/batch.md)
- [reconcile-pipeline.mjs](reconcile-pipeline.mjs)
- [tests/application-artifacts.test.mjs](tests/application-artifacts.test.mjs)
- [tests/batch-evaluate.test.mjs](tests/batch-evaluate.test.mjs)
- [tests/batch-runner-jd-prefetch.test.mjs](tests/batch-runner-jd-prefetch.test.mjs)
- [tests/batch-runner-score-delimiter.test.mjs](tests/batch-runner-score-delimiter.test.mjs)
- [tests/batch-tailor-flags.test.mjs](tests/batch-tailor-flags.test.mjs)
- [tests/cli-flags.test.mjs](tests/cli-flags.test.mjs)
- [tests/generate-pdf-workspace-root.test.mjs](tests/generate-pdf-workspace-root.test.mjs)
- [tests/reconcile-pipeline-flags.test.mjs](tests/reconcile-pipeline-flags.test.mjs)
- [tests/scan-help-flag.test.mjs](tests/scan-help-flag.test.mjs)

</details>



The batch subsystem provides an orchestration layer for high-volume job evaluation and document tailoring. It enables parallel, headless execution of the core evaluation pipeline, transforming lists of raw URLs into structured reports, tailored PDFs, and application tracker entries without manual operator intervention.

---

### System Architecture & Data Flow

The batch system coordinates inputs, headless worker execution, and downstream pipeline reconciliation. The orchestrator script delegates individual job postings to agent CLI instances running the `oferta` evaluation logic, then reconciles results back into the global tracking stores.

```mermaid
graph TD
    subgraph "Input Space"
        A["batch-input.tsv"] -->|"reads"| B["batch-runner.sh"]
        P["batch-prompt.md"] -->|"system prompt"| B
    end

    subgraph "Orchestration & Worker Layer (Code Entity Space)"
        B -->|"spawns"| W["claude -p / worker CLI"]
        B -->|"locks/tracks"| S["batch-state.tsv"]
        W -->|"executes"| M["modes/oferta.md"]
    end

    subgraph "Output Space"
        W -->|"writes report"| R["reports/*.md"]
        W -->|"emits TSV"| T["batch/tracker-additions/*.tsv"]
        W -->|"renders PDF"| PDF["output/*/cv.pdf"]
    end

    subgraph "Reconciliation Layer"
        B -->|"invokes"| MT["merge-tracker.mjs"]
        B -->|"invokes"| RP["reconcile-pipeline.mjs"]
        MT -->|"updates"| APP["data/applications.md"]
        RP -->|"updates"| PL["data/pipeline.md"]
    end
```
**Sources:** [batch/batch-runner.sh:4-27](), [modes/batch.md:5-20](), [batch/README.md:55-60]()

---

### Core Orchestration (`batch-runner.sh`)

The primary execution driver is `batch-runner.sh`, a robust Bash orchestrator managing concurrency, state transitions, retries, and post-processing integration [batch/batch-runner.sh:4-15]().

#### Key Implementation Mechanisms
* **Locking & Concurrency:** Prevents double execution using a PID lock file (`batch-runner.pid`) [batch/batch-runner.sh:29-170]() and supports parallel workers (`--parallel N`, restricted to the Claude CLI transport) [batch/batch-runner.sh:37-74]().
* **JD Pre-fetching (Issue #2492):** To bypass unreliable JavaScript-rendered job boards (Workday, Phenom, iCIMS), the runner performs a `curl` pre-fetch into a secure temporary file (`mktemp`) with a minimum word-count threshold (`prefetch_min_words=80`). If content is below the threshold, it falls back to WebFetch [tests/batch-runner-jd-prefetch.test.mjs:1-16]().
* **Delimiter-Safe Result Parsing:** Worker outputs are serialized and parsed using non-whitespace delimiters to prevent empty error strings from collapsing positional token splits [tests/batch-runner-score-delimiter.test.mjs:1-62]().

**Sources:** [batch/batch-runner.sh:1-200](), [tests/batch-runner-jd-prefetch.test.mjs:1-55](), [tests/batch-runner-score-delimiter.test.mjs:1-50]()

---

### Input and State Data Contracts (`batch-input.tsv` / `batch-state.tsv`)

The subsystem relies on two flat files located in the `batch/` directory to manage work items and execution history.

#### 1. `batch-input.tsv`
Defines pending job offers using tab-separated columns [batch/README.md:7-13]():
```tsv
id	url	source	notes
1	https://jobs.example.com/role-a	LinkedIn	
2	https://greenhouse.io/company/role-b	Greenhouse	priority
```

#### 2. `batch-state.tsv`
Maintains operational state for resumability and auditing [modes/batch.md:112-123]():
```tsv
id	url	status	started_at	completed_at	report_num	score	error	retries
1	https://...	completed	2026-...	2026-...	002	4.2	-	0
2	https://...	failed	2026-...	2026-...	-	-	Error msg	1
3	https://...	pending	-	-	-	-	-	0
```
*Valid Statuses:* `pending`, `processing`, `completed`, `failed`, `skipped`, `rate_limited`, `paused_rate_limit` [modes/batch.md:123]().

**Sources:** [modes/batch.md:112-123](), [batch/README.md:7-13]()

---

### Bulk CV Tailoring (`batch-tailor.mjs`)

Once a batch run completes successfully, `batch-tailor.mjs` allows operators to bulk-generate tailored CVs and HTML/PDF artifacts for all high-scoring roles [batch-tailor.mjs:1-26]().

```mermaid
graph TD
    subgraph "Data Source"
        BS["batch-state.tsv"] -->|"reads statuses"| BT["batch-tailor.mjs"]
    end

    subgraph "Filtering & Parsing (Code Entity Space)"
        BT -->|"validates flags via"| CF["lib/cli-flags.mjs validateFlags()"]
        BT -->|"filters score >= N"| SF["parseFloat(scoreStr) >= minScore"]
    end

    subgraph "Execution Pipeline"
        SF -->|"locates report"| RP["reports/{reportNum}-*.md"]
        RP -->|"spawns worker"| CL["spawnSync('claude', claudeArgs)"]
        CL -->|"appends prompt file"| MOD["modes/pdf.md"]
    end
```
**Sources:** [batch-tailor.mjs:1-140](), [lib/cli-flags.mjs:29-89]()

#### Implementation Details
* **Shared Flag Parsing:** Utilizes `lib/cli-flags.mjs` (`flagValue`, `hasFlag`, `validateFlags`) to safely parse space-separated and equals-form arguments (e.g., `--min-score 4.5` or `--min-score=4.5`), rejecting malformed numeric inputs and typos before execution [batch-tailor.mjs:5-39]().
* **Fact Gate Preservation:** Appends `modes/pdf.md` via system prompt configuration during the worker spawn, ensuring the CV fact gate (`verify-cv-facts.mjs`) remains active during bulk generation [batch-tailor.mjs:117-128]().

**Sources:** [batch-tailor.mjs:1-140](), [lib/cli-flags.mjs:1-115]()

---

### Token-Saving & Cost Strategies

High-volume batch runs incorporate multiple token-saving mechanisms to control API expenditure:

* **Tiered Pre-Screen Gate:** For `standard` or `premium` spend tiers (defined in `config/profile.yml`), an economy-model pre-screen pass evaluates JDs against North Star archetypes before triggering the full evaluation [modes/batch.md:24-30](). Mismatches are skipped and logged to `batch/logs/discard.log` [modes/batch.md:32]().
* **Headless Context Limits:** Each worker runs in an independent child process with a clean context window, preventing prompt drift and accumulation across offerings [modes/batch.md:22]().

**Sources:** [modes/batch.md:24-33]()

---

### Post-Processing, Pipeline Reconciliation & Integrity

Upon worker completion, downstream integration scripts reconcile batch additions with the global tracking system.

#### 1. Tracker Merge (`merge-tracker.mjs`)
Consolidates TSV rows from `batch/tracker-additions/` into `data/applications.md`, performing fuzzy deduplication by company and role while handling column reordering [batch/README.md:62-71]().

#### 2. Pipeline Reconciliation (`reconcile-pipeline.mjs`)
Automatically syncs the `data/pipeline.md` inbox with batch execution results, moving processed URLs out of "Pendientes" into "Procesadas" [reconcile-pipeline.mjs:3-19]().

```mermaid
graph LR
    subgraph "Input State"
        BS["batch/batch-state.tsv"]
    end

    subgraph "Reconciliation Logic (reconcile-pipeline.mjs)"
        RP["resolveInsideRepo()"]
        DONE["DONE Map (url -> reportNum, score)"]
        FRL["findReportFile()"]
    end

    subgraph "Markdown Inbox Target"
        PL["data/pipeline.md"]
        PEND["Section: Pendientes"]
        PROC["Section: Procesadas"]
    end

    BS -->|"parse completed/skipped"| DONE
    DONE -->|"match URL"| PEND
    PEND -->|"relocate line"| PROC
    FRL -->|"append score & link"| PROC
```
**Sources:** [reconcile-pipeline.mjs:50-74](), [reconcile-pipeline.mjs:95-105](), [reconcile-pipeline.mjs:153-167]()

#### 3. Integrity Verification (`verify-pipeline.mjs`)
The orchestrator concludes by running pipeline validation checks to ensure canonical status adherence and detect orphan report artifacts [batch/README.md:27]().

**Sources:** [batch/README.md:62-78](), [reconcile-pipeline.mjs:1-167]()

---

### Operational Examples

**Preview pending batch offers via dry run:**
```bash
./batch/batch-runner.sh --dry-run
```
[batch/batch-runner.sh:89-90]()

**Execute batch processing with 4 concurrent headless workers and a score threshold:**
```bash
./batch/batch-runner.sh --parallel 4 --min-score 3.5
```
[batch/batch-runner.sh:63-70]()

**Bulk tailor CVs for all completed roles scoring 4.0 or higher:**
```bash
node batch-tailor.mjs --min-score=4.0
```
[batch-tailor.mjs:18-24]()

---

# Page: Standalone AI Evaluators

# Standalone AI Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [batch-evaluate-gemini.mjs](batch-evaluate-gemini.mjs)
- [gemini-eval.mjs](gemini-eval.mjs)
- [lib/context-budget.mjs](lib/context-budget.mjs)
- [lib/golden-budget-analysis.mjs](lib/golden-budget-analysis.mjs)
- [ollama-eval.mjs](ollama-eval.mjs)
- [openai-eval.mjs](openai-eval.mjs)
- [openrouter-runner.mjs](openrouter-runner.mjs)
- [tests/evaluator-score-cell.test.mjs](tests/evaluator-score-cell.test.mjs)
- [tests/ollama-eval-endpoint.test.mjs](tests/ollama-eval-endpoint.test.mjs)
- [tests/ollama-eval.test.mjs](tests/ollama-eval.test.mjs)
- [tests/openrouter-tracker-tsv.test.mjs](tests/openrouter-tracker-tsv.test.mjs)
- [tests/token-tracker.test.mjs](tests/token-tracker.test.mjs)
- [tracker-sync-check.mjs](tracker-sync-check.mjs)
- [utils/token-tracker.mjs](utils/token-tracker.mjs)

</details>



Standalone AI evaluators are headless execution scripts designed to run the core job evaluation pipeline without requiring the interactive `claude` CLI. These scripts support multiple LLM providers—including local instances via Ollama, free-tier developer APIs via Gemini, OpenRouter multi-model rotation, and any OpenAI-compatible chat endpoint—while adhering strictly to the A-G evaluation rules and output specifications.

## 1. Evaluation Architecture & Data Flow

Standalone evaluators assemble context-budgeted system prompts, inject candidate resumes and job descriptions, execute provider-specific HTTP or SDK calls, track token consumption, and materialize reports and tracker additions.

### System Entity Mapping

The following diagram bridges high-level evaluation concepts to the codebase entities that implement them.

**Diagram: Evaluation Script Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        JD["JobDescriptionText"]
        Rules["EvaluationRulesAG"]
        Resume["CandidateResumeCV"]
    end

    subgraph "CodeEntitySpace"
        Runner["gemini-eval.mjs / ollama-eval.mjs / openai-eval.mjs"]
        PromptBuilder["lib/context-budget.mjs (buildBudgetedPrompt)"]
        TokenLog["utils/token-tracker.mjs (TokenAccumulator)"]
        Language["profile-language.mjs (outputLanguageInstruction)"]
        ReportNum["reserve-report-num.mjs (reserveReportNumbers)"]
    end

    subgraph "OutputArtifacts"
        ReportMD["reports/NNN-company-date.md"]
        TrackerTSV["batch/tracker-additions/ID.tsv"]
    end

    JD --> Runner
    Rules --> PromptBuilder
    Resume --> PromptBuilder
    PromptBuilder --> Runner
    Runner --> TokenLog
    Runner --> Language
    Runner --> ReportNum
    Runner --> ReportMD
    Runner --> TrackerTSV
```
**Sources:** [gemini-eval.mjs:44-58](), [ollama-eval.mjs:25-34](), [openai-eval.mjs:30-39](), [lib/context-budget.mjs:1-20]()

---

## 2. Supported Standalone Evaluator Scripts

The framework provides four standalone runner scripts, each tailored to different cost, infrastructure, and privacy requirements:

| Script | Provider | Primary Use Case | Key Environment Variables |
| :--- | :--- | :--- | :--- |
| `gemini-eval.mjs` | Google Gemini | High-speed free tier (Flash models) | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| `ollama-eval.mjs` | Local Ollama | 100% offline, private local evaluation | `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_NUM_CTX` |
| `openai-eval.mjs` | OpenAI-compatible | DeepSeek, Groq, Together, LM Studio | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` |
| `openrouter-runner.mjs` | OpenRouter | Multi-model fallback with free rotation | `OPENROUTER_API_KEY`, `CAREER_OPS_MODEL` |

### Script-Specific Implementation Details
*   **Gemini Evaluator (`gemini-eval.mjs`):** Uses the official `@google/generative-ai` SDK [gemini-eval.mjs:71]() with `gemini-3.6-flash` as the default stable model [gemini-eval.mjs:28](). It dynamically checks `config/profile.yml` to support localized evaluation modes [gemini-eval.mjs:104-132]().
*   **Ollama Evaluator (`ollama-eval.mjs`):** Communicates with local Ollama servers using the native `/api/chat` endpoint [tests/ollama-eval-endpoint.test.mjs:51]() with `streaming: true` [tests/ollama-eval-endpoint.test.mjs:26]() and explicit `options` including `num_ctx` (default `32768`) and `temperature` (`0.4`) [tests/ollama-eval-endpoint.test.mjs:54-58]().
*   **OpenAI-Compatible Evaluator (`openai-eval.mjs`):** Implements chat completion calls across arbitrary endpoints (OpenAI, Groq, Together, DeepSeek, LM Studio) [openai-eval.mjs:3-8]() with strict HTTPS enforcement for non-loopback addresses.
*   **OpenRouter Runner (`openrouter-runner.mjs`):** Discovers and rotates through free OpenRouter models [openrouter-runner.mjs:116-160]().

**Sources:** [gemini-eval.mjs:13-71](), [ollama-eval.mjs:3-23](), [openai-eval.mjs:3-28](), [tests/ollama-eval-endpoint.test.mjs:11-61]()

---

## 3. Context Budgeting and Prompt Compression

When evaluating large job descriptions against extensive candidate resumes and `_shared.md` guidelines, prompts can exceed model context limits. The system uses `lib/context-budget.mjs` to manage context windows deterministically [lib/context-budget.mjs:1-12]().

### Section Priority Hierarchy
Sections within `_shared.md` are tagged into priority tiers:
*   **P0 (Critical — Never Compress):** `Scoring System`, `Archetype Detection`, `Posting Legitimacy`, `Global Rules` [lib/context-budget.mjs:55-61]().
*   **P1 (Important — Compress when tight):** `Company Type and Compensation Reliability`, `Spend Tier` [lib/context-budget.mjs:64-65]().
*   **P2 (Generation-Oriented — Preferred for trimming):** `Voice DNA`, `Writing Style Calibration`, `Professional Writing & ATS Compatibility` [lib/context-budget.mjs:68-73]().

**Sources:** [lib/context-budget.mjs:1-73]()

---

## 4. Token Tracking and Cost Estimation

All standalone evaluators integrate with `utils/token-tracker.mjs` to calculate exact or estimated costs per evaluation run [utils/token-tracker.mjs:1-90]().

*   **`TokenAccumulator`:** Aggregates token usage across distinct pipeline phases (`scan`, `evaluation`, `pdf payload`) [utils/token-tracker.mjs:92-135]().
*   **Zero-Token Recording:** Non-LLM execution steps are explicitly marked via `recordZeroToken()` so they appear in audit summaries [utils/token-tracker.mjs:116-118]().
*   **Provider Normalization:** `normalizeOpenAIUsage()` extracts prompt, completion, total, and cached token metrics safely across heterogeneous API responses [utils/token-tracker.mjs:43-50]().
*   **Cost Calculation:** `estimateCost()` matches model rates against token counts, returning `$0` for local models (Ollama) and free OpenRouter tiers [utils/token-tracker.mjs:52-90]().

**Sources:** [utils/token-tracker.mjs:1-178](), [tests/token-tracker.test.mjs:1-96]()

---

## 5. OpenRouter Model Rotation & Blacklisting

`openrouter-runner.mjs` provides robust fault tolerance by dynamically querying OpenRouter for available zero-cost models and managing an automatic failure blacklist.

### Model Discovery and Fallback Flow

**Diagram: OpenRouter Discovery and Blacklist Architecture**
```mermaid
graph TD
    subgraph "OpenRouter API"
        ModelsAPI["OPENROUTER_MODELS_URL"]
    end

    subgraph "Runner Modules"
        LoadModels["loadFreeModels()"]
        PrioritySort["PROVIDER_PRIORITY Sort"]
        Blacklist["loadPersistedBlacklist() / data/model-blacklist.json"]
        ExecCall["callOpenRouter() with 15s Timeout"]
    end

    subgraph "Persistence"
        DiskStore["saveBlacklist()"]
    end

    ModelsAPI --> LoadModels
    LoadModels --> PrioritySort
    PrioritySort --> Blacklist
    Blacklist --> ExecCall
    ExecCall -- "403 / 429 / Timeout" --> Blacklist
    Blacklist --> DiskStore
```
**Sources:** [openrouter-runner.mjs:62-160]()

*   **Model Filtering:** Fetches models from OpenRouter where `prompt` and `completion` pricing equal `0` [openrouter-runner.mjs:126-132]().
*   **Provider Ordering:** Sorts models according to `PROVIDER_PRIORITY` (prioritizing Google, Qwen, OpenAI, Llama, and Mistral prefixes) [openrouter-runner.mjs:73-84]().
*   **Persistence:** Automatically writes failing or rate-limited models (HTTP 403, 429, or 15-second timeouts) to `data/model-blacklist.json` to prevent repeated stalls [openrouter-runner.mjs:91-112]().

**Sources:** [openrouter-runner.mjs:62-160]()

---

## 6. The SCORE_SUMMARY Contract & Tracker Integration

Standalone evaluators conclude by outputting a structured report into `reports/` and generating a TSV row snippet written to `batch/tracker-additions/` [gemini-eval.mjs:88-93](), [ollama-eval.mjs:58-64](). 

*   **Machine Summary Block:** Reports contain a machine-readable YAML block (`Machine Summary`) parsed by `merge-tracker.mjs` and `analyze-patterns.mjs` to extract scores, archetype matches, legitimacy tiers, and discard reasons.
*   **TSV Pipeline Integration:** Additions are formatted with strict column headers (`#`, `Date`, `Company`, `Role`, `Score`, `Status`, `PDF`, `Report`, `Notes`) allowing automated reconciliation into `data/applications.md` [tests/openrouter-tracker-tsv.test.mjs:26-32]().

**Sources:** [tests/openrouter-tracker-tsv.test.mjs:26-116](), [batch-evaluate-gemini.mjs:112-135]()

---

# Page: Golden-Set Evaluation & Model Calibration

# Golden-Set Evaluation & Model Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [batch-evaluate-gemini.mjs](batch-evaluate-gemini.mjs)
- [calibrate.mjs](calibrate.mjs)
- [followup-cadence.mjs](followup-cadence.mjs)
- [gemini-eval.mjs](gemini-eval.mjs)
- [lib/context-budget.mjs](lib/context-budget.mjs)
- [lib/golden-budget-analysis.mjs](lib/golden-budget-analysis.mjs)
- [ollama-eval.mjs](ollama-eval.mjs)
- [openai-eval.mjs](openai-eval.mjs)
- [openrouter-runner.mjs](openrouter-runner.mjs)
- [salary-gap.mjs](salary-gap.mjs)
- [stats.mjs](stats.mjs)
- [tests/calibrate-tracker-colmap.test.mjs](tests/calibrate-tracker-colmap.test.mjs)
- [tests/evaluator-score-cell.test.mjs](tests/evaluator-score-cell.test.mjs)
- [tests/ollama-eval-endpoint.test.mjs](tests/ollama-eval-endpoint.test.mjs)
- [tests/ollama-eval.test.mjs](tests/ollama-eval.test.mjs)
- [tests/openrouter-tracker-tsv.test.mjs](tests/openrouter-tracker-tsv.test.mjs)
- [tests/scan-run-failure.test.mjs](tests/scan-run-failure.test.mjs)
- [tests/scan-runs-header-drift.test.mjs](tests/scan-runs-header-drift.test.mjs)
- [tests/stats.test.mjs](tests/stats.test.mjs)
- [tests/token-tracker.test.mjs](tests/token-tracker.test.mjs)
- [tracker-sync-check.mjs](tracker-sync-check.mjs)
- [utils/token-tracker.mjs](utils/token-tracker.mjs)

</details>



The purpose and scope of this subsystem is to provide regression testing, quality assurance, and model validation for `career-ops`. It encompasses the `evals/` golden-set test harness, labeled synthetic job description (JD) test cases, CI fixture replay mechanisms, archetype agreement metrics, and the `calibrate.mjs` advisory reporting engine. These components ensure that AI-generated job evaluations, archetype classifications, and scoring thresholds remain consistent and predictive of real-world hiring outcomes.

---

## 1. The Evaluation Framework (A-G Blocks) & Archetype Agreement

The core evaluation logic is defined in `modes/oferta.md` [gemini-eval.mjs:85](), specifying a 7-block structured report (A through G) that every job description must satisfy.

| Block | Focus | Purpose |
| :--- | :--- | :--- |
| **A** | Role Summary | Detects Archetype, Domain, Seniority, and Culture [gemini-eval.mjs:85]() |
| **B** | CV Match | Two-pass match evaluating importance versus evidence [utils/token-tracker.mjs:145]() |
| **C** | Level Strategy | Alignment between JD requirements and candidate level |
| **D** | Comp Research | Compensation lookup and gap analysis |
| **E** | Customization | Plan for tailoring the CV and summary |
| **F** | Interview Prep | Preparation of STAR+R stories based on detected gaps |
| **G** | Legitimacy | Detection of ghost jobs, stale postings, or operational anomalies |

### Archetype Detection & Agreement Metrics
Step 0 of the evaluation pipeline classifies the role into specific technical archetypes (e.g., `AI Platform / LLMOps Engineer`, `Agentic Workflows / Automation`). This classification dictates the proof points prioritized in Block B and the framing applied during PDF generation. Archetype agreement metrics compare the output classification of alternative LLM backends against the ground-truth annotations in the golden-set fixture files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        JDText["Job Description Text"]
        Archetype["Detected Technical Archetype"]
        Score["Numerical Fit Score 1-5"]
    end

    subgraph "Code EntitySpace"
        Parser["modes/oferta.md"]
        Evaluator["gemini-eval.mjs"]
        Tracker["tracker-parse.mjs"]
    end

    JDText --> Parser
    Parser --> Evaluator
    Evaluator --> Archetype
    Archetype --> Score
    Score --> Tracker
```
**Sources:** [gemini-eval.mjs:80-95](), [utils/token-tracker.mjs:140-155]()

---

## 2. Golden-Set Harness & Synthetic JD Cases (`evals/`)

The system maintains a suite of labeled synthetic JD cases in the golden-set harness to evaluate regression risks when prompt logic or underlying model weights change. 

### Fixture Replay in CI
During continuous integration runs, test scripts replay these synthetic cases against evaluation logic without incurring live API costs by mocking responses or running local evaluator mocks. Each fixture pairs a raw job description with an expected score range and archetype signature.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SyntheticJD["Synthetic Labeled JD Case"]
        ExpectedOutput["Expected Score & Archetype"]
    end

    subgraph "Code EntitySpace"
        TestHarness["test-all.mjs"]
        EvaluatorRunner["openrouter-runner.mjs"]
        TokenTracker["utils/token-tracker.mjs"]
    end

    SyntheticJD --> TestHarness
    TestHarness --> EvaluatorRunner
    EvaluatorRunner --> TokenTracker
    ExpectedOutput --> TestHarness
```
**Sources:** [openrouter-runner.mjs:1-15](), [utils/token-tracker.mjs:90-115]()

---

## 3. Model Calibration (`calibrate.mjs`)

The `calibrate.mjs` script acts as a diagnostic tool answering whether higher AI-generated scores correlate with actual hiring outcomes for the user [calibrate.mjs:3-7]().

### Outcome Tiers
Outcomes are tracked across two cumulative tiers [calibrate.mjs:48-52]():
1. **Tier 1 (Interview):** Reaching an interview validates that the scoring engine identified a matchable role.
2. **Tier 2 (Offer):** Receiving an offer represents the highest level of match accuracy.

### Data Precedence & Scoring Bands
Data precedence follows a strict hierarchy: outcome journals (`data/outcomes/`) take highest precedence, followed by the transition ledger (`data/status-log.tsv`), and finally the current workflow snapshot in `applications.md` [calibrate.mjs:27-32](). Applications are segmented into four scoring bands [calibrate.mjs:78-83]():
* `< 3.5`: Low fit / Experimental
* `3.5 - 3.9`: Marginal fit
* `4.0 - 4.4`: Strong fit
* `>= 4.5`: Exceptional fit

**Sources:** [calibrate.mjs:1-83](), [stats.mjs:74-107]()

---

## 4. Rejection Pattern Detection (`analyze-patterns.mjs`)

While `calibrate.mjs` validates scoring accuracy, pattern analysis scripts inspect structural blockers in the candidate's application pipeline.

### Key Metrics & Prescriptive Recommendations
The analysis engine calculates targeted denominators such as `discardableBase` (entries eligible for a discard reason) and `gapBearingBase` (entries where technical gaps were identified) [stats.mjs:50-80](). Based on these metrics, the system generates prescriptive recommendations addressing channel yield discrepancies across ATS platforms and refining minimum score thresholds.

**Sources:** [stats.mjs:1-100](), [calibrate.mjs:30-60]()

---

# Page: Job Discovery & Scanning

# Job Discovery & Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/portals.example.yml](templates/portals.example.yml)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)

</details>



The Job Discovery engine is a **zero-token** system designed to discover and ingest job postings without incurring LLM costs [`scan.mjs:4-21]()`. It coordinates a multi-layered discovery strategy that prioritizes structured data sources (APIs and local parsers) over expensive or noisy methods like browser automation and web search [`templates/portals.example.yml:4-8]`, [`modes/scan.md:5-7`]().

The overall workflow is orchestrated by `scan.mjs`, which loads plugin-based provider modules from `providers/` [`scan.mjs:4-15]()` and applies the [Keyword Filtering Engine](#35) via `title-keywords.mjs` to ensure only relevant postings reach the candidate's pipeline [`scan.mjs:66-71`]().

### Discovery Strategy (4 Levels)

The discovery engine follows a strict performance and cost hierarchy:

1. **Level 0: Local Parsers (Cheapest)** — Executable scripts defined in `portals.yml` that extract listings from static or SSR career pages without network overhead or agent inference [`modes/scan.md:35-52`]().
2. **Level 1: Direct Playwright (Primary Browser Fallback)** — Real-time browser navigation to `careers_url` for SPAs or pages lacking an explicit API [`modes/scan.md:112-118`]().
3. **Level 2: ATS APIs (Zero-Token)** — Direct integration with public unauthenticated JSON endpoints for systems like Greenhouse, Ashby, and Lever [`modes/scan.md:5-7`]().
4. **Level 3: WebSearch (Broad Discovery)** — Keyword queries using `site:` filters to discover new postings across boards [`templates/portals.example.yml:8`]().

**Discovery Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["portals.yml"]
        History["Scan History"]
        Inbox["Job Pipeline"]
    end

    subgraph "Code Entity Space"
        Scanner["scan.mjs"]
        Registry["providers/_registry.mjs"]
        HTTP["providers/_http.mjs"]
        HistoryFile["data/scan-history.tsv"]
        PipelineFile["data/pipeline.md"]
        
        subgraph "Providers"
            GH["greenhouse.mjs"]
            WD["workday.mjs"]
            Local["local-parser.mjs"]
        end
    end

    UserConfig --> Scanner
    Scanner --> Registry
    Registry --> GH
    Registry --> WD
    Registry --> Local
    
    GH & WD & Local --> HTTP
    Scanner --> HistoryFile
    Scanner --> PipelineFile
    
    HistoryFile -.-> History
    PipelineFile -.-> Inbox
```
**Sources:** [scan.mjs:4-15](), [scan.mjs:107-108](), [templates/portals.example.yml:1-22]()

---

## Child Pages

### 3.1 Portal Scanner (scan.mjs) & portals.yml
For details, see [Portal Scanner (scan.mjs) & portals.yml](#3.1). Deep dive into `scan.mjs` and `portals.yml` configuration (`tracked_companies`, `job_boards`), deduplication via `scan-history.tsv`, SimHash fingerprinting, and URL liveness validation via `--verify` [`scan.mjs:23-38]`, [`templates/portals.example.yml:17-22`]().
**Sources:** [scan.mjs:23-38](), [templates/portals.example.yml:17-22]()

### 3.2 Provider Modules
For details, see [Provider Modules](#3.2). Technical overview of the `providers/` architecture, the `Provider` interface (`_types.js`), the `_http.mjs` transport layer with SSRF/IP guards, and a tour of supported ATS and aggregator modules [`docs/SUPPORTED_JOB_BOARDS.md:3-26]`, [`providers/jobstreet.mjs:1-14`]().
**Sources:** [docs/SUPPORTED_JOB_BOARDS.md:3-26](), [providers/jobstreet.mjs:1-14]()

### 3.3 Reverse ATS Discovery & Specialized Scanners
For details, see [Reverse ATS Discovery & Specialized Scanners](#3.3). Covers board-wide traversal scripts like `scan-ats-full.mjs`, `discover-ats.mjs`, specialized scrapers (`scan-hn.mjs`, `scan-interamt.mjs`), and `dead-boards.mjs` portal health locking.
**Sources:** [scan.mjs:73-73]()

### 3.4 Liveness Checking
For details, see [Liveness Checking](#3.4). Explains the two-tier liveness verification system (`liveness-core.mjs`, `liveness-api.mjs`, `liveness-browser.mjs`) used to prune expired URLs from the pipeline before evaluation [`modes/pipeline.md:5-17`]().
**Sources:** [modes/pipeline.md:5-17]()

### 3.5 Keyword Filtering Engine
For details, see [Keyword Filtering Engine](#3.5). Details on `title-keywords.mjs`, Unicode boundary matching, location filter tiers (`always_allow`, `block`, `block_hard`), and trust validation logic [`templates/portals.example.yml:76-102`]().
**Sources:** [templates/portals.example.yml:76-102]()

---

### Data Lifecycle Diagram

This diagram shows the transition of a job URL from discovery execution to ingestion in the application pipeline.

**Job Data Lifecycle**
```mermaid
sequenceDiagram
    participant S as scan.mjs
    participant P as providers/*.mjs
    participant F as title-keywords.mjs
    participant H as data/scan-history.tsv
    participant L as data/pipeline.md
    participant T as data/applications.md

    S->>P: fetch(entry, ctx)
    P-->>S: List of {title, url, company}
    S->>F: buildTitleFilter() / buildLocationFilter()
    F-->>S: Filter Results
    S->>H: Check for URL existence
    H-->>S: Dedup status
    S->>L: appendToPipeline() (as Pending)
    Note over L,T: User runs /career-ops pipeline
    L->>T: add-entry.mjs (on evaluation)
```
**Sources:** [scan.mjs:10-15](), [scan.mjs:66-71](), [modes/pipeline.md:31-38]()

---

# Page: Portal Scanner (scan.mjs) & portals.yml

# Portal Scanner (scan.mjs) & portals.yml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/portals.example.yml](templates/portals.example.yml)
- [tests/merge-tracker-url-dedup.test.mjs](tests/merge-tracker-url-dedup.test.mjs)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)
- [tests/scan-ats-full-title-filter-full.test.mjs](tests/scan-ats-full-title-filter-full.test.mjs)
- [tests/scan-url-dedup.test.mjs](tests/scan-url-dedup.test.mjs)
- [tests/validate-portals-title-filter-full.test.mjs](tests/validate-portals-title-filter-full.test.mjs)
- [url-key.mjs](url-key.mjs)
- [validate-portals.mjs](validate-portals.mjs)
- [web/src/lib/core/url-key.mjs](web/src/lib/core/url-key.mjs)
- [web/src/lib/explore-ai.ts](web/src/lib/explore-ai.ts)
- [web/tests/lib/explore-ai-dedup.test.mjs](web/tests/lib/explore-ai-dedup.test.mjs)
- [web/tests/lib/url-key.test.mjs](web/tests/lib/url-key.test.mjs)

</details>



The Portal Scanner is a zero-token job discovery subsystem that extracts postings from structured portals, ATS APIs, RSS feeds, and local scripts without consuming LLM API tokens. It is orchestrated by `scan.mjs` [scan.mjs:4-21]() and governed by configuration in `portals.yml` [templates/portals.example.yml:1-23]().

Sources: `[scan.mjs:1-38]`, `[templates/portals.example.yml:1-30]`

---

## 1. Discovery Strategy & The 4-Level Engine

`scan.mjs` and its companion mode definition in `modes/scan.md` implement a 4-level discovery progression to balance efficiency, token consumption, and reliability [modes/scan.md:33-121]().

| Level | Strategy | Implementation | Cost / Performance |
| :--- | :--- | :--- | :--- |
| **0** | **Local Parser** | `providers/local-parser.mjs` executing company-specific scripts defined via `parser.command` and `parser.script` in `portals.yml` [modes/scan.md:35-52](). | Zero-token, high speed, reliable SSR extraction. |
| **1** | **Playwright Navigation** | Real-time browser navigation to `careers_url` for DOM snapshots [modes/scan.md:112-120](). | Heavy local resource utilization; used when no API/parser exists. |
| **2** | **ATS APIs** | Direct HTTP/JSON probes to standard ATS platforms (Greenhouse, Ashby, Lever, Workday) via `providers/` [scan.mjs:6-15](). | Zero-token, extremely high reliability. |
| **3** | **WebSearch Discovery** | `site:` filtered queries for broad aggregator discovery (Agent-only fallback) [modes/scan.md:33-38](). | Token-heavy (LLM search execution). |

### Anti-Repetition Optimization (`local_parser_ok`)
To prevent redundant scraping, the scanner maintains an in-memory `local_parser_ok` set of company names that successfully completed Level 0. If a company's local parser succeeds:
- **Level 1 (Playwright)** and **Level 2 (API)** checks are strictly skipped for that company [modes/scan.md:98-103]().
- **Level 3 (WebSearch)** general queries discard any hit matching a company already present in `local_parser_ok` [modes/scan.md:101]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CONFIG["portals.yml (Config)"]
        PARSER_DEF["Local Parser Script"]
        ATS_API["ATS API Endpoints"]
    end

    subgraph "Code Entity Space (scan.mjs & modes/scan.md)"
        LOAD_PROV["loadProviders()"]
        RESOLVE["resolveProvider()"]
        LOCAL_OK["local_parser_ok Set"]
        ATOMIC_WRITE["atomicWriteFile()"]
    end

    CONFIG --> LOAD_PROV
    LOAD_PROV --> RESOLVE
    RESOLVE --> LOCAL_OK
    LOCAL_OK -->| "Parser Success" | ATOMIC_WRITE
    PARSER_DEF -->| "Level 0" | LOCAL_OK
    ATS_API -->| "Level 2" | ATOMIC_WRITE
```

Sources: `[scan.mjs:4-38]`, `[modes/scan.md:33-121]`

---

## 2. Configuration & Schema Validation (`portals.yml` & `validate-portals.mjs`)

The scanner reads configuration from `portals.yml` (modeled after `templates/portals.example.yml`), which defines tracked companies, search queries, and filtering rules [templates/portals.example.yml:1-23]().

### Configuration Blocks
- `tracked_companies`: Array of target employers specifying `name`, `careers_url`, optional explicit `provider:`, and optional `parser:` configurations [templates/portals.example.yml:10-22]().
- `title_filter`: Keyword definitions (`positive`, `negative`, `seniority_boost`) governing job title relevance [templates/portals.example.yml:19]().
- `location_filter`: Tiered filtering (`always_allow`, `allow`, `block`, `block_hard`) for geographic location strings [templates/portals.example.yml:76-128]().
- `scan_history`: Dedup controls such as `recheck_after_days` and `dedup_include_location` [templates/portals.example.yml:24-57]().

### Schema Validation (`validate-portals.mjs`)
The `validatePortalsConfig` function in `validate-portals.mjs` validates YAML configuration files against structural and type constraints [validate-portals.mjs:121-168](). It dynamically loads valid provider identifiers from the `providers/` directory and registered plugins to ensure `provider:` references in `portals.yml` resolve correctly [validate-portals.mjs:90-117]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        YML_FILE["portals.yml File"]
        CLI_RUN["validate-portals.mjs CLI"]
    end

    subgraph "Code Entity Space (validate-portals.mjs)"
        LOAD_IDS["loadProviderIds()"]
        VALIDATE_CFG["validatePortalsConfig()"]
        VAL_URL["validateUrl()"]
        VAL_KW["validateKeywordList()"]
    end

    CLI_RUN --> VALIDATE_CFG
    YML_FILE --> VALIDATE_CFG
    VALIDATE_CFG --> LOAD_IDS
    VALIDATE_CFG --> VAL_URL
    VALIDATE_CFG --> VAL_KW
```

Sources: `[templates/portals.example.yml:1-141]`, `[validate-portals.mjs:121-168]`

---

## 3. Deduplication & URL Normalization (`url-key.mjs` & `scan.mjs`)

To prevent adding duplicate postings across scans, the scanner maintains `data/scan-history.tsv` and runs deduplication logic against newly fetched job URLs [scan.mjs:108]().

### Canonical URL Normalization (`normalizeUrl`)
Implemented in `url-key.mjs`, `normalizeUrl` reduces a raw posting URL to a stable comparison key by performing the following operations [url-key.mjs:67-99]():
1. Forces protocol to `https:` and lowercases hostnames [url-key.mjs:81-82]().
2. Promotes recognized Single Page Application (SPA) hash routes (`#/jobs/{id}`) into query parameters via `promoteKnownFragmentIdentity` [url-key.mjs:83]().
3. Strips transient analytics and tracking query parameters using the `TRACKING_PARAMS` denylist (`utm_*`, `gh_src`, `fbclid`, `gclid`, etc.) while strictly preserving identity-bearing parameters like Greenhouse's `gh_jid` [url-key.mjs:33-36, 87-89]().
4. Sorts remaining query parameters deterministically and removes trailing slashes from pathnames [url-key.mjs:90-96]().

Sources: `[url-key.mjs:33-99]`, `[scan.mjs:66]`, `[tests/scan-url-dedup.test.mjs:1-106]`

---

## 4. Verification & Liveness Checking (`--verify`)

When executed with the `--verify` flag (`node scan.mjs --verify`), the scanner validates each newly discovered URL before recording it in the pipeline [scan.mjs:27-30]().

### Verification Subsystems
- **API/HTTP Probing**: Leverages `verify-portals.mjs` to test underlying ATS slugs and endpoints directly [verify-portals.mjs:51-83]().
- **Error Classification**: `classifyFetchError` categorizes network failures, rate limits (HTTP 429), and missing endpoints (HTTP 404/410) [scan.mjs:65]().
- **Re-discovery**: The `--rediscover-404` flag allows the scanner to re-verify tracked URLs that previously returned 404 or 410 errors in case a role has been republished [scan.mjs:35]().

Sources: `[scan.mjs:27-35]`, `[verify-portals.mjs:51-83]`

---

# Page: Provider Modules

# Provider Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [company-funded.mjs](company-funded.mjs)
- [providers/_dns-cache.mjs](providers/_dns-cache.mjs)
- [providers/_html-entities.mjs](providers/_html-entities.mjs)
- [providers/_ip-guard.mjs](providers/_ip-guard.mjs)
- [providers/_safe-url.mjs](providers/_safe-url.mjs)
- [providers/_types.js](providers/_types.js)
- [providers/a16z-speedrun-talent.mjs](providers/a16z-speedrun-talent.mjs)
- [providers/alibaba.mjs](providers/alibaba.mjs)
- [providers/amazon.mjs](providers/amazon.mjs)
- [providers/arbeitsagentur.mjs](providers/arbeitsagentur.mjs)
- [providers/ashby.mjs](providers/ashby.mjs)
- [providers/avature.mjs](providers/avature.mjs)
- [providers/bamboohr.mjs](providers/bamboohr.mjs)
- [providers/beesite.mjs](providers/beesite.mjs)
- [providers/consider.mjs](providers/consider.mjs)
- [providers/cryptocurrencyjobs.mjs](providers/cryptocurrencyjobs.mjs)
- [providers/csod.mjs](providers/csod.mjs)
- [providers/dassault.mjs](providers/dassault.mjs)
- [providers/deutschebahn.mjs](providers/deutschebahn.mjs)
- [providers/eightfold.mjs](providers/eightfold.mjs)
- [providers/garena.mjs](providers/garena.mjs)
- [providers/generalist-world.mjs](providers/generalist-world.mjs)
- [providers/getro.mjs](providers/getro.mjs)
- [providers/greenhouse.mjs](providers/greenhouse.mjs)
- [providers/hackernews.mjs](providers/hackernews.mjs)
- [providers/hecklerkoch.mjs](providers/hecklerkoch.mjs)
- [providers/higheredjobs.mjs](providers/higheredjobs.mjs)
- [providers/icims.mjs](providers/icims.mjs)
- [providers/jibeapply.mjs](providers/jibeapply.mjs)
- [providers/jobspresso.mjs](providers/jobspresso.mjs)
- [providers/jobvite.mjs](providers/jobvite.mjs)
- [providers/joinup.mjs](providers/joinup.mjs)
- [providers/larajobs.mjs](providers/larajobs.mjs)
- [providers/lever.mjs](providers/lever.mjs)
- [providers/manfred.mjs](providers/manfred.mjs)
- [providers/meituan.mjs](providers/meituan.mjs)
- [providers/nodesk.mjs](providers/nodesk.mjs)
- [providers/oraclecloud.mjs](providers/oraclecloud.mjs)
- [providers/personio.mjs](providers/personio.mjs)
- [providers/phenom.mjs](providers/phenom.mjs)
- [providers/pythonorg.mjs](providers/pythonorg.mjs)
- [providers/radancy.mjs](providers/radancy.mjs)
- [providers/rheinmetall.mjs](providers/rheinmetall.mjs)
- [providers/senjob.mjs](providers/senjob.mjs)
- [providers/softgarden.mjs](providers/softgarden.mjs)
- [providers/successfactors.mjs](providers/successfactors.mjs)
- [providers/teamtailor.mjs](providers/teamtailor.mjs)
- [providers/tencent.mjs](providers/tencent.mjs)
- [providers/thehub.mjs](providers/thehub.mjs)
- [providers/themuse.mjs](providers/themuse.mjs)
- [providers/tkms.mjs](providers/tkms.mjs)
- [providers/vdab.mjs](providers/vdab.mjs)
- [providers/weworkremotely.mjs](providers/weworkremotely.mjs)
- [tests/company-funded.test.mjs](tests/company-funded.test.mjs)
- [tests/fixtures/icims-search-page.html](tests/fixtures/icims-search-page.html)
- [tests/fixtures/locationless-relist-board.mjs](tests/fixtures/locationless-relist-board.mjs)
- [tests/fixtures/reordering-multi-city-board.mjs](tests/fixtures/reordering-multi-city-board.mjs)
- [tests/providers/_html-entities.test.mjs](tests/providers/_html-entities.test.mjs)
- [tests/providers/_safe-url.test.mjs](tests/providers/_safe-url.test.mjs)
- [tests/providers/a16z-speedrun-talent.test.mjs](tests/providers/a16z-speedrun-talent.test.mjs)
- [tests/providers/alibaba.test.mjs](tests/providers/alibaba.test.mjs)
- [tests/providers/amazon.test.mjs](tests/providers/amazon.test.mjs)
- [tests/providers/arbeitnow.test.mjs](tests/providers/arbeitnow.test.mjs)
- [tests/providers/arbeitsagentur.test.mjs](tests/providers/arbeitsagentur.test.mjs)
- [tests/providers/ashby-retry.test.mjs](tests/providers/ashby-retry.test.mjs)
- [tests/providers/ashby.test.mjs](tests/providers/ashby.test.mjs)
- [tests/providers/ats-ssrf-hardening.test.mjs](tests/providers/ats-ssrf-hardening.test.mjs)
- [tests/providers/avature.test.mjs](tests/providers/avature.test.mjs)
- [tests/providers/bamboohr.test.mjs](tests/providers/bamboohr.test.mjs)
- [tests/providers/beesite.test.mjs](tests/providers/beesite.test.mjs)
- [tests/providers/breezy.test.mjs](tests/providers/breezy.test.mjs)
- [tests/providers/consider.test.mjs](tests/providers/consider.test.mjs)
- [tests/providers/cryptocurrencyjobs.test.mjs](tests/providers/cryptocurrencyjobs.test.mjs)
- [tests/providers/csod.test.mjs](tests/providers/csod.test.mjs)
- [tests/providers/dassault.test.mjs](tests/providers/dassault.test.mjs)
- [tests/providers/deutschebahn.test.mjs](tests/providers/deutschebahn.test.mjs)
- [tests/providers/dns-cache.test.mjs](tests/providers/dns-cache.test.mjs)
- [tests/providers/dns-pacing.test.mjs](tests/providers/dns-pacing.test.mjs)
- [tests/providers/eightfold.test.mjs](tests/providers/eightfold.test.mjs)
- [tests/providers/garena.test.mjs](tests/providers/garena.test.mjs)
- [tests/providers/generalist-world.test.mjs](tests/providers/generalist-world.test.mjs)
- [tests/providers/getro.test.mjs](tests/providers/getro.test.mjs)
- [tests/providers/greenhouse.test.mjs](tests/providers/greenhouse.test.mjs)
- [tests/providers/hackernews.test.mjs](tests/providers/hackernews.test.mjs)
- [tests/providers/hecklerkoch.test.mjs](tests/providers/hecklerkoch.test.mjs)
- [tests/providers/http-timeout.test.mjs](tests/providers/http-timeout.test.mjs)
- [tests/providers/icims-host-fallback.test.mjs](tests/providers/icims-host-fallback.test.mjs)
- [tests/providers/icims.test.mjs](tests/providers/icims.test.mjs)
- [tests/providers/jobvite.test.mjs](tests/providers/jobvite.test.mjs)
- [tests/providers/joinup.test.mjs](tests/providers/joinup.test.mjs)
- [tests/providers/larajobs.test.mjs](tests/providers/larajobs.test.mjs)
- [tests/providers/lever.test.mjs](tests/providers/lever.test.mjs)
- [tests/providers/manfred.test.mjs](tests/providers/manfred.test.mjs)
- [tests/providers/meituan.test.mjs](tests/providers/meituan.test.mjs)
- [tests/providers/oraclecloud.test.mjs](tests/providers/oraclecloud.test.mjs)
- [tests/providers/personio.test.mjs](tests/providers/personio.test.mjs)
- [tests/providers/phenom.test.mjs](tests/providers/phenom.test.mjs)
- [tests/providers/private-address-guard.test.mjs](tests/providers/private-address-guard.test.mjs)
- [tests/providers/pythonorg.test.mjs](tests/providers/pythonorg.test.mjs)
- [tests/providers/radancy.test.mjs](tests/providers/radancy.test.mjs)
- [tests/providers/remoteok.test.mjs](tests/providers/remoteok.test.mjs)
- [tests/providers/rheinmetall.test.mjs](tests/providers/rheinmetall.test.mjs)
- [tests/providers/rss-entity-decoding.test.mjs](tests/providers/rss-entity-decoding.test.mjs)
- [tests/providers/scan-resolver-breaker.test.mjs](tests/providers/scan-resolver-breaker.test.mjs)
- [tests/providers/senjob.test.mjs](tests/providers/senjob.test.mjs)
- [tests/providers/softgarden.test.mjs](tests/providers/softgarden.test.mjs)
- [tests/providers/successfactors.test.mjs](tests/providers/successfactors.test.mjs)
- [tests/providers/tencent.test.mjs](tests/providers/tencent.test.mjs)
- [tests/providers/thehub.test.mjs](tests/providers/thehub.test.mjs)
- [tests/providers/themuse.test.mjs](tests/providers/themuse.test.mjs)
- [tests/providers/title-entity-decode.test.mjs](tests/providers/title-entity-decode.test.mjs)
- [tests/providers/tkms.test.mjs](tests/providers/tkms.test.mjs)
- [tests/providers/url-encoding-surrogate.test.mjs](tests/providers/url-encoding-surrogate.test.mjs)
- [tests/scan-ats-full-icims-hosts.test.mjs](tests/scan-ats-full-icims-hosts.test.mjs)
- [tests/scan-ats-full-resume.test.mjs](tests/scan-ats-full-resume.test.mjs)
- [tests/scan-dedup-location-aware.test.mjs](tests/scan-dedup-location-aware.test.mjs)

</details>



The `providers/` architecture constitutes the discovery engine's transport and extraction layer. It is designed to be a zero-token system that fetches job data directly from source APIs, RSS feeds, or server-rendered HTML without incurring LLM costs [templates/portals.example.yml:4-8]().

## Provider Architecture & Interface (`_types.js`)

Every provider module must export a default object implementing the `Provider` interface defined in `providers/_types.js` [providers/ashby.mjs:2](), [providers/greenhouse.mjs:2](). The runtime contract is enforced by `scan.mjs` (checking that `id` is present, `fetch` is a function, and `fetch` returns an array) [providers/_types.js:1-8]().

### The Provider Contract
A provider module encapsulates three core capabilities:
1.  **`id`**: A unique string identifier (e.g., `'ashby'`, `'greenhouse'`, `'pythonorg'`) [providers/ashby.mjs:168](), [providers/pythonorg.mjs:150]().
2.  **`detect(entry)`**: A synchronous function that inspects a `PortalEntry` (from `portals.yml`) to determine if this provider claims the target [providers/lever.mjs:69-76](), [providers/avature.mjs:127-137]().
3.  **`fetch(entry, ctx)`**: An asynchronous function that executes requests using the provided context `ctx` and returns a standardized array of `Job` objects [providers/_types.js:18-62](), [providers/lever.mjs:78-94]().

### Standardized Job Schema
The discovery engine expects a normalized `Job` object from a provider's `fetch` method, conforming to the TypeScript definition in `providers/_types.js`:
*   `title`: Required, non-empty after trimming [providers/_types.js:19]().
*   `url`: Required, absolute URL used as the deduplication key [providers/_types.js:20]().
*   `company`: Employer attribution name [providers/_types.js:21-22]().
*   `location`: String representation of location data [providers/_types.js:23]().
*   `postedAt`: Optional epoch milliseconds timestamp [providers/_types.js:33-37]().
*   `description`: Optional plain text job description populated when free [providers/_types.js:24-32]().
*   `salary`: Optional structured compensation bounds (`min`, `max`, `currency`) [providers/_types.js:38-56]().

### Data Flow & Registry Dispatch
The following diagram bridges natural language concepts to code entities within the provider discovery and loading pipeline.

**Discovery Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Registry Space"
        P_YML["portals.yml"] --> SCAN["scan.mjs"]
        SCAN --> REG["_registry.mjs"]
    end

    subgraph "Code Entity Space (Provider Modules)"
        REG --> DETECT["Provider.detect(entry)"]
        DETECT -- "Match Found" --> FETCH["Provider.fetch(entry, ctx)"]
        
        subgraph "Transport Layer"
            FETCH --> HTTP["_http.mjs (fetchJson/fetchText)"]
            HTTP --> DNS["_dns-cache.mjs"]
            HTTP --> IPG["_ip-guard.mjs"]
        end

        subgraph "Extraction Logic"
            FETCH --> COMP["parseCompensation()"]
            FETCH --> LOC["resolveLocation()"]
            FETCH --> HTML["_html-to-text.mjs"]
        end
    end

    FETCH --> RESULT["Job[] Array"]
```
Sources: [providers/ashby.mjs:167-170](), [providers/_http.mjs:1-10](), [providers/_dns-cache.mjs:52-54](), [providers/_types.js:81-124]()

---

## Transport Layer (`_http.mjs`) & DNS Cache (`_dns-cache.mjs`)

The transport layer is managed by `_http.mjs` and `_dns-cache.mjs`, offering hardened network utilities across all providers.

*   **SSRF and IP Guards**: Tracks requests through `AsyncLocalStorage` and blocks requests targeting private IP ranges, loopback addresses, or unpermitted hosts [providers/_http.mjs:16-27]().
*   **Timeout & Retry Policies**: `fetchJsonWithRetry` implements exponential backoff with jitter to gracefully handle rate-limiting and transient server blips (essential for large JSON endpoints like Ashby and Lever) [providers/ashby.mjs:7-14](), [providers/_http.mjs:140-151]().
*   **User-Agent Injection**: Injects `BROWSER_LIKE_USER_AGENT` to bypass strict WAF rules encountered on enterprise ATS platforms like Oracle Cloud [providers/_http.mjs:5-9](), [providers/oraclecloud.mjs:39-45]().
*   **DNS Memoization & Pacing**: `_dns-cache.mjs` patches `node:dns` to coalesce concurrent lookups for the same hostname and enforces token-bucket pacing to prevent overwhelming local resolvers [providers/_dns-cache.mjs:5-23](), [providers/_dns-cache.mjs:127-137]().

Sources: [providers/_http.mjs:16-151](), [providers/_dns-cache.mjs:1-137]()

---

## Loader & Registry (`_registry.mjs`)

The module loader (`_registry.mjs`) scans the `providers/` directory, ignoring private utility files (prefixed with an underscore like `_types.js` or `_http.mjs`), and dynamically builds the active provider map. 

`resolveProvider(entry, providers)` iterates through available provider modules, testing each module's `detect(entry)` function [providers/generalist-world.mjs:23-41](). If an explicit `provider` property is set on the portal entry, it bypasses detection and maps directly to the designated module [providers/_types.js:81-92]().

Sources: [providers/_types.js:13](), [providers/generalist-world.mjs:66-73]()

---

## Text & HTML Entity Processing (`_html-entities.mjs`, `_html-to-text.mjs`)

Because many job boards return double-encoded HTML markup or unescaped entities within JSON or RSS payloads, dedicated helper libraries sanitize incoming text:
*   **Entity Decoder (`_html-entities.mjs`)**: Decodes named entities (e.g., `&amp;`) and numeric entities (e.g., `&#252;`) with strict emittable code point validation [providers/_html-entities.mjs:1-49]().
*   **HTML to Text (`_html-to-text.mjs`)**: Strips HTML tags from double-encoded descriptions (common in Greenhouse and RSS feeds) to produce clean text for downstream content filtering [providers/greenhouse.mjs:123-138](), [providers/pythonorg.mjs:114-120]().

Sources: [providers/_html-entities.mjs:1-49](), [providers/greenhouse.mjs:123-138](), [providers/pythonorg.mjs:114-120]()

---

## Tour of Provider Modules

Providers span multiple categories depending on the data source architecture: ATS APIs, RSS/Feed Aggregators, and Server-Rendered HTML Scrapers.

### 1. ATS API Providers
*   **Greenhouse (`greenhouse.mjs`)**: Hits the public `boards-api.greenhouse.io` endpoint with `content=true` to embed full descriptions in a single request [providers/greenhouse.mjs:4-9](). It utilizes `buildOfficeMap` to recover granular city data when primary location fields only report work models like "Hybrid" [providers/greenhouse.mjs:54-121]().
*   **Ashby (`ashby.mjs`)**: Connects to the public Ashby posting-api with an extended 30-second timeout and retry backoff [providers/ashby.mjs:4-18](). It annualizes compensation intervals (e.g., hourly, monthly) via `parseCompensation` [providers/ashby.mjs:21-79]().
*   **Lever (`lever.mjs`)**: Integrates with the Lever v0 postings endpoint [providers/lever.mjs:4-14](). It merges `categories.location` and `categories.allLocations` to ensure multi-location roles are not filtered out by geography [providers/lever.mjs:53-69]().
*   **Oracle Cloud (`oraclecloud.mjs`)**: Parses Oracle Recruiting Cloud REST APIs (`recruitingCEJobRequisitions`) across dynamic tenant subdomains (`*.fa.*.oraclecloud.com`) [providers/oraclecloud.mjs:4-38](). It applies WAF-aware user-agent headers and paginates with inter-page delays [providers/oraclecloud.mjs:45-56]().

### 2. RSS & Feed Aggregators
*   **Python.org (`pythonorg.mjs`)**: Parses the public RSS jobs feed at `python.org/jobs/feed/rss/` [providers/pythonorg.mjs:8-17](). It splits employer attribution from titles formatted as `"{Role}, {Company}"` and extracts location data from the leading text chunk of the item description [providers/pythonorg.mjs:95-121]().
*   **a16z Speedrun Talent (`a16z-speedrun-talent.mjs`)**: Pulls from the public aggregator API at `speedrun-talent-network.com/api/v1/jobs` [providers/a16z-speedrun-talent.mjs:6-9](). It handles 0-based pagination with `source=career-ops` attribution and normalizes fields via `normalizeSpeedrunJob` [providers/a16z-speedrun-talent.mjs:98-131]().

### 3. HTML Scrapers & Regional Boards
*   **Generalist World (`generalist-world.mjs`)**: Scrapes the server-rendered WordPress job board at `generalist.world/jobs/` in a single plain GET request [providers/generalist-world.mjs:7-16](). It strips non-rendered elements using `stripNonRendered` and maps card elements via `normalizeGeneralistWorldCard` [providers/generalist-world.mjs:103-132]().
*   **Avature (`avature.mjs`)**: Parses server-rendered `<article class="article--result">` blocks from Avature career sites [providers/avature.mjs:6-17](). It features a self-healing pagination mechanism that switches between `jobOffset` and `offset` query parameters depending on the tenant's implementation [providers/avature.mjs:19-26]().

### Data Normalization & Parsing Flow
The following diagram illustrates how raw payloads from different provider types are standardized into the unified job object format.

**Job Normalization & Parsing Flow**
```mermaid
graph TD
    subgraph "Raw Payloads"
        RSS["Python.org RSS Feed <item>"] --> P_RSS["parsePythonOrgFeed()"]
        API["Ashby / Greenhouse JSON"] --> P_API["parseCompensation() / buildOfficeMap()"]
        HTML["Generalist World HTML Card"] --> P_HTML["normalizeGeneralistWorldCard()"]
    end

    subgraph "Normalization Logic"
        P_RSS --> NORM["Job Object Construction"]
        P_API --> NORM
        P_HTML --> NORM
    end

    subgraph "Output Contract"
        NORM --> VALID["Trust Validator (_trust-validator.mjs)"]
        VALID --> SCAN["scan.mjs Pipeline"]
    end
```
Sources: [providers/pythonorg.mjs:85-146](), [providers/ashby.mjs:41-79](), [providers/generalist-world.mjs:103-125](), [providers/greenhouse.mjs:98-121]()

---

## Adding a New Provider Module

To implement and register a new provider:
1.  Create a new file under `providers/your-provider.mjs` with `// @ts-check` [providers/pythonorg.mjs:1]().
2.  Import transport helpers from `_http.mjs` and entity decoding utilities from `_html-entities.mjs` if handling HTML [providers/pythonorg.mjs:2-3]().
3.  Implement the required `Provider` interface: `id`, `detect(entry)`, and `fetch(entry, ctx)` [providers/pythonorg.mjs:148-175]().
4.  Add comprehensive unit tests under `tests/providers/your-provider.test.mjs` validating URL sanitization, SSRF guards, and payload parsing [tests/providers/pythonorg.test.mjs:1-161]().

Sources: [providers/pythonorg.mjs:1-175](), [tests/providers/pythonorg.test.mjs:1-161]()

---

# Page: Reverse ATS Discovery & Specialized Scanners

# Reverse ATS Discovery & Specialized Scanners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dead-boards.mjs](dead-boards.mjs)
- [discover-ats.mjs](discover-ats.mjs)
- [lib/scan-summary-marker.mjs](lib/scan-summary-marker.mjs)
- [modes/discover.md](modes/discover.md)
- [providers/_http.mjs](providers/_http.mjs)
- [providers/workday.mjs](providers/workday.mjs)
- [scan-ats-full.mjs](scan-ats-full.mjs)
- [scan-hn.mjs](scan-hn.mjs)
- [scan-interamt.mjs](scan-interamt.mjs)
- [tests/dead-boards.test.mjs](tests/dead-boards.test.mjs)
- [tests/discover-ats.test.mjs](tests/discover-ats.test.mjs)
- [tests/local-today-gates.test.mjs](tests/local-today-gates.test.mjs)
- [tests/portal-health-cleanup-guard.test.mjs](tests/portal-health-cleanup-guard.test.mjs)
- [tests/portal-health-guard.mjs](tests/portal-health-guard.mjs)
- [tests/portal-health-lock.test.mjs](tests/portal-health-lock.test.mjs)
- [tests/portal-health-path.test.mjs](tests/portal-health-path.test.mjs)
- [tests/providers/_http.test.mjs](tests/providers/_http.test.mjs)
- [tests/providers/http-accept-encoding.test.mjs](tests/providers/http-accept-encoding.test.mjs)
- [tests/providers/workday-facet-split.test.mjs](tests/providers/workday-facet-split.test.mjs)
- [tests/providers/workday-multi-location.test.mjs](tests/providers/workday-multi-location.test.mjs)
- [tests/providers/workday.test.mjs](tests/providers/workday.test.mjs)
- [tests/scan-ats-full-dedup-key.test.mjs](tests/scan-ats-full-dedup-key.test.mjs)
- [tests/scan-ats-full-outage-checkpoint.test.mjs](tests/scan-ats-full-outage-checkpoint.test.mjs)
- [tests/scan-data-paths-under-data-root.test.mjs](tests/scan-data-paths-under-data-root.test.mjs)
- [tests/scan-summary-marker.test.mjs](tests/scan-summary-marker.test.mjs)

</details>



This section covers the "Zero-Token" discovery engines that supplement the primary `scan.mjs` workflow. While the standard scanner relies on a curated list of companies in `portals.yml`, these specialized scanners automate the discovery of new job boards, walk entire ATS public directories, and ingest postings from community sources like Hacker News.

## 1. Reverse ATS Discovery (`scan-ats-full.mjs`)

`scan-ats-full.mjs` implements a "reverse" discovery strategy. Instead of scanning a list of companies, it walks the public job board directories of major Applicant Tracking Systems (ATS) including Greenhouse, Lever, Ashby, Workday, and iCIMS [scan-ats-full.mjs:4-10]().

### Implementation & Data Flow
The scanner consumes datasets cached in `data/cache/ats-companies/` to identify active company boards [scan-ats-full.mjs:23-26](). It applies the user's `title_filter` and `location_filter` from `portals.yml` to surface matches across the entire ecosystem without manual curation [scan-ats-full.mjs:8-10]().

### Concurrency & Throttling
To prevent HTTP 429 rate-limiting and DNS resolver exhaustion, the system uses two distinct concurrency tiers:
*   **Multi-Host Concurrency:** `CONCURRENCY = 20` simultaneous requests for distributed hosts (e.g., Workday tenants) [scan-ats-full.mjs:89]().
*   **Single-Host Concurrency:** `SINGLE_HOST_CONCURRENCY = 6` for ATS vendors that serve all boards from a single API endpoint (Greenhouse, Ashby, Lever) [scan-ats-full.mjs:93-99]().

### Resolver Circuit Breaker
If the system detects `RESOLVER_FAILURE_LIMIT` (50) consecutive DNS failures, it triggers a circuit breaker to stop the sweep, preventing a local network outage from appearing as "dead" boards [scan-ats-full.mjs:100-104]().

### Checkpoint & Resume
For multi-hour sweeps, the scanner checkpoints progress every `CHECKPOINT_EVERY` (500) companies to `data/cache/ats-full-checkpoint.json` [scan-ats-full.mjs:106-113](). This allows interrupted runs to be resumed using the `--resume` flag [scan-ats-full.mjs:40]().

Sources: [scan-ats-full.mjs:1-118]()

---

## 2. Specialized Scanners

### Hacker News (`scan-hn.mjs`)
Scans the monthly "Who is Hiring" threads using a dual-mode architecture:
1.  **AI Mode:** If `GEMINI_API_KEY` is present, it uses `extractWithAI` to parse unstructured comments into structured `Job` objects [scan-hn.mjs:42-64, 81-99]().
2.  **Deterministic Mode:** Falls back to simple keyword matching against the raw comment text [scan-hn.mjs:101-113]().

### Interamt (`scan-interamt.mjs`)
A specialized scanner for the German public sector portal (Interamt.de). Because Interamt uses the stateful Apache Wicket framework, this scanner uses **Playwright** to maintain browser sessions and handle `wicket-crypt` tokens [scan-interamt.mjs:6-8](). It constructs bookmarkable URLs using `StellenangebotId` [scan-interamt.mjs:46]().

### Company Resolver (`discover-ats.mjs`)
A utility to turn a list of company names or websites into scannable `portals.yml` entries. It probes vendors in a specific `VENDOR_ORDER` (Greenhouse → Ashby → Lever → others) to minimize network cost, returning the first successful match [discover-ats.mjs:106-110]().

Sources: [scan-hn.mjs:1-124](), [scan-interamt.mjs:1-166](), [discover-ats.mjs:1-110]()

---

## 3. System Entities & Data Mapping

The following diagram maps the logical discovery concepts to the specific code entities that implement them.

### Discovery Logic to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Find new companies""]
        B[""Scan public directories""]
        C[""Check if a board is dead""]
        D[""Validate YAML slugs""]
    end

    subgraph "Code Entity Space"
        A --> |"Probes via"| E["discover-ats.mjs"]
        B --> |"Walks datasets via"| F["scan-ats-full.mjs"]
        C --> |"Tracks failures in"| G["dead-boards.mjs"]
        D --> |"Logic in"| H["verify-portals.mjs"]
    end

    E --> |"Uses"| I["providers/_registry.mjs"]
    F --> |"Appends to"| J["scan.mjs:appendToPipeline"]
    G --> |"Writes to"| K["data/dead-boards.tsv"]
```
Sources: [scan-ats-full.mjs:57](), [discover-ats.mjs:1-10](), [verify-portals.mjs:4-15]()

---

## 4. Portal Health & Reliability

### Dead Board Tracking (`dead-boards.mjs`)
To maintain high performance, the system tracks persistently failing job boards in `data/dead-boards.tsv` [scan-ats-full.mjs:114]().
*   `shouldSkipDeadBoard`: Checks if a board has failed recently and should be skipped in the current sweep [scan-ats-full.mjs:64]().
*   `recordBoardResult`: Updates the success/failure history for a specific board key [scan-ats-full.mjs:64]().

Sources: [scan-ats-full.mjs:57-64](), [dead-boards.mjs:1-50]()

---

## 5. Provider Specialization: Workday & Transport

Workday is handled with significant complexity due to its non-standard API behavior, backed by resilient HTTP transport helpers.

### HTTP Transport & Accept-Encoding Guard (`providers/_http.mjs`)
All provider requests route through `fetchWithTimeout` [providers/_http.mjs:16](). `accept-encoding` is pinned to `gzip, deflate, br` [providers/_http.mjs:46](). Leaving this unset causes Node to negotiate `zstd`, which can truncate responses from endpoints like `amazon.jobs` at 1,024 bytes with a 200 status code [providers/_http.mjs:42-46]().

### Workday Facet Splitting
Workday's CXS backend often clamps pagination results at 2,000 postings (`WORKDAY_OFFSET_CEILING`), even if the total count is higher [providers/workday.mjs:48-49](). The `workday.mjs` provider implements **Facet Splitting**:
1.  It detects a clamp by comparing the reported `total` against the sum of facet counts via `trueTotalFromFacets` [providers/workday.mjs:133-141]().
2.  If clamped, `chooseSplitFacet` selects the optimal facet (e.g., by Job Family or Location) to re-issue bounded sub-queries [providers/workday.mjs:91-107]().

### Workday Deduplication
`workdayDedupKey` extracts the unique Requisition ID (e.g., `JR00123`) from the URL while stripping instance tokens and Indeed/Glassdoor disambiguators (`-N`), ensuring identical requisitions served across different tenant sites collapse into a single pipeline entry [tests/providers/workday.test.mjs:12-28, 83-94]().

### Workday Entity Relationships
```mermaid
graph LR
    subgraph "Workday Provider Entities"
        P["providers/workday.mjs"]
        T["trueTotalFromFacets"]
        D["workdayDedupKey"]
        R["RETRY_POLICY"]
        H["providers/_http.mjs"]
    end

    subgraph "Data Structures"
        JO["Job Object"]
        F["Facets JSON"]
    end

    P --> |"Calculates coverage"| T
    T --> |"Reads"| F
    P --> |"Generates"| JO
    JO --> |"Unique ID via"| D
    P --> |"Handles 429s via"| R
    P --> |"Transports via"| H
```
Sources: [providers/workday.mjs:30-141](), [providers/_http.mjs:16-46](), [tests/providers/workday.test.mjs:14-94]()

---

# Page: Liveness Checking

# Liveness Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser-extract.mjs](browser-extract.mjs)
- [check-liveness.mjs](check-liveness.mjs)
- [fetch-jd.mjs](fetch-jd.mjs)
- [liveness-api.mjs](liveness-api.mjs)
- [liveness-browser.mjs](liveness-browser.mjs)
- [liveness-core.mjs](liveness-core.mjs)
- [providers/_html-to-text.mjs](providers/_html-to-text.mjs)
- [providers/feishu-jobs.mjs](providers/feishu-jobs.mjs)
- [providers/mokahr.mjs](providers/mokahr.mjs)
- [tests/browser-extract-flags.test.mjs](tests/browser-extract-flags.test.mjs)
- [tests/browser-extract.test.mjs](tests/browser-extract.test.mjs)
- [tests/check-liveness.test.mjs](tests/check-liveness.test.mjs)
- [tests/fixtures/linkedin-guest-closed.html](tests/fixtures/linkedin-guest-closed.html)
- [tests/fixtures/linkedin-guest-live-modal.html](tests/fixtures/linkedin-guest-live-modal.html)
- [tests/fixtures/linkedin-guest-live-onsite.html](tests/fixtures/linkedin-guest-live-onsite.html)
- [tests/liveness-api-linkedin.test.mjs](tests/liveness-api-linkedin.test.mjs)
- [tests/liveness-core.test.mjs](tests/liveness-core.test.mjs)
- [tests/liveness-headed-page-provider.test.mjs](tests/liveness-headed-page-provider.test.mjs)
- [tests/providers/_html-to-text.test.mjs](tests/providers/_html-to-text.test.mjs)

</details>



The Liveness Checking system is a two-tier verification engine designed to determine if a job posting URL is still active or has expired. It operates without consuming AI tokens, executing a ladder of checks: first, a low-latency public API probe (`liveness-api.mjs`), followed by a Playwright-based browser verification (`liveness-browser.mjs`) if the API is inconclusive.

Sources: [check-liveness.mjs:8-9](), [liveness-api.mjs:8-14]()

---

## System Architecture & Data Flow

```mermaid
graph TD
    CLI["check-liveness.mjs"] --> API_Rung["liveness-api.mjs:checkLivenessViaApi()"]
    CLI --> Browser_Rung["liveness-browser.mjs:checkUrlLivenessWithFallback()"]
    
    API_Rung -- "Definitive result" --> CLI
    API_Rung -- "Inconclusive null" --> Browser_Rung
    
    Browser_Rung --> Core["liveness-core.mjs:classifyLiveness()"]
    Core -- "Verdict active/expired/uncertain" --> Browser_Rung
    
    subgraph "Code Entity Space"
        API_Rung
        Browser_Rung
        Core
    end
```
Sources: [check-liveness.mjs:8-10](), [check-liveness.mjs:91-102](), [liveness-browser.mjs:8]()

---

## 1. Liveness Core (`liveness-core.mjs`)

This module houses the classification heuristics used to evaluate a page's text content and DOM markers.

### Key Functions and Patterns
*   **`normalizeForMatch(text)`**: Normalizes typographic punctuation (such as mapping U+2019 to ASCII `'`), strips diacritics via NFD normalization, and collapses whitespace to ensure regex matching across portal encodings [liveness-core.mjs:7-15]().
*   **`HARD_EXPIRED_PATTERNS`**: Regular expressions matching definitive closed indicators across multiple languages, including localized expressions for filled positions, expired postings, and closed listings [liveness-core.mjs:17-62]().
*   **`APPLY_PATTERNS`**: Markers recognizing active application controls across locales, such as "Apply", "Bewerben", "Postuler", "申请职位", and "投递" [liveness-core.mjs:116-137]().
*   **`BOT_CHALLENGE_PATTERNS`**: Identifies anti-bot walls (Cloudflare, hCaptcha) to prevent them from triggering false expirations [liveness-core.mjs:100-110]().

### Classification Logic (`classifyLiveness`)
The `classifyLiveness` function processes an object containing status codes, body text, and apply controls:
1.  **HTTP Status**: HTTP 404 and 410 return `expired` (`http_gone`) [tests/liveness-core.test.mjs:104-114]().
2.  **Anti-Bot & Server Errors**: HTTP 403, 429, and 5xx statuses return `uncertain` (`access_blocked` or `server_error`) to prevent transient failures from recording permanent expirations [tests/liveness-core.test.mjs:63-102]().
3.  **Hard Expiry**: Matches against `HARD_EXPIRED_PATTERNS` return `expired` [liveness-core.mjs:17-62]().
4.  **Apply Controls**: Presence of recognized elements in `applyControls` returns `active` (`apply_control_visible`) [tests/liveness-core.test.mjs:116-137]().
5.  **Insufficient Content**: Body lengths under `MIN_CONTENT_CHARS` (300) without apply controls return `expired` [liveness-core.mjs:139]().

Sources: [liveness-core.mjs:1-143](), [tests/liveness-core.test.mjs:1-138]()

---

## 2. Zero-Token API Rung (`liveness-api.mjs`)

The API rung verifies liveness by querying public JSON endpoints exposed by ATS platforms directly, bypassing browser overhead.

### Supported ATS Integrations
*   **Greenhouse**: Maps URLs to `boards-api.greenhouse.io/v1/boards/{board}/jobs/{id}` [liveness-api.mjs:70-78]().
*   **Lever**: Maps to `api.lever.co/v0/postings/{slug}/{id}`. Sets `api404Authoritative: false` because Lever's public API can 404 confidential postings that remain live on the web [liveness-api.mjs:80-96]().
*   **Ashby**: Queries org-level job board APIs and executes an `interpret` callback to verify the specific `jobId` [liveness-api.mjs:98-123]().
*   **Workday**: Uses per-job CXS endpoints [liveness-api.mjs:125-130]().

### SSRF Protection
The module secures outgoing requests by:
1.  Constructing target URLs strictly from hard-coded API hosts [liveness-api.mjs:28-31]().
2.  Validating path segments against `SAFE_SEGMENT` (`/^[A-Za-z0-9._-]+$/`) and explicitly forbidding directory traversal (`..`) [liveness-api.mjs:38-54]().

Sources: [liveness-api.mjs:1-130]()

---

## 3. Browser Rung (`liveness-browser.mjs`)

When the API rung yields an inconclusive result, the verification falls back to Playwright.

### Natural Language to Code Entity Space Mapping

```mermaid
classDiagram
    class liveness_browser_mjs {
        +checkUrlLivenessWithFallback()
        +newLivenessPage()
        +jitteredDelayMs()
        +sameOrigin()
    }
    class liveness_core_mjs {
        +classifyLiveness()
        +normalizeForMatch()
    }
    class user_agent_mjs {
        +BROWSER_LIKE_USER_AGENT
    }

    liveness_browser_mjs --> liveness_core_mjs : "invokes classifyLiveness()"
    liveness_browser_mjs --> user_agent_mjs : "uses BROWSER_LIKE_USER_AGENT"
```
Sources: [liveness-browser.mjs:8](), [liveness-browser.mjs:9](), [liveness-browser.mjs:40-43]()

### Key Implementation Details
*   **User-Agent Evasion**: Applies `BROWSER_LIKE_USER_AGENT` to bypass WAF challenges on portals like `pracuj.pl` [liveness-browser.mjs:35-43]().
*   **Headed Fallback**: Uses `createHeadedPageProvider` to retry requests in a headed window if headless checks encounter blocks [check-liveness.mjs:43-46](), [tests/liveness-headed-page-provider.test.mjs:1-129]().
*   **Network Guardrails**: `rejectPrivateOrInvalid(url)` blocks access to loopback addresses, private subnets (`10.x`, `192.168.x`, etc.), and IPv4-mapped IPv6 ranges [liveness-browser.mjs:80-147]().
*   **Same-Origin Frame Filtering**: `sameOrigin(frameUrl, pageUrl)` ensures only frames originating from the target application contribute text or controls [liveness-browser.mjs:24-33]().

Sources: [liveness-browser.mjs:1-166](), [tests/liveness-headed-page-provider.test.mjs:1-129]()

---

## 4. CLI Entrypoint (`check-liveness.mjs`)

The CLI utility allows direct verification of individual URLs or bulk lists.

```bash
node check-liveness.mjs [--no-fallback] [--throttle[=ms]] <url1> [url2] ...
node check-liveness.mjs --file urls.txt
```
Sources: [check-liveness.mjs:29-33]()

### Execution Flow
1.  **Sequential Processing**: Evaluates URLs sequentially to prevent race conditions and rate-limiting [check-liveness.mjs:87]().
2.  **API Check**: Invokes `checkLivenessViaApi(url)`. Definitive results bypass the browser [check-liveness.mjs:91-96]().
3.  **Browser Fallback**: Launches Playwright via `ensureBrowser()` and runs `checkUrlLivenessWithFallback()` if needed [check-liveness.mjs:98-102]().
4.  **Throttling**: Applies `jitteredDelayMs` between browser checks to adhere to WAF thresholds [check-liveness.mjs:111-113]().

Sources: [check-liveness.mjs:1-126]()

---

## 5. Headless Extraction & JD Fetching (`browser-extract.mjs`, `fetch-jd.mjs`)

`browser-extract.mjs` provides an opt-in headless reader alternative to the browser Model Context Protocol (MCP) server, reducing token usage by outputting compact JSON rather than full accessibility trees [browser-extract.mjs:3-10]().

*   **Read-Only Operations**: Restricts actions to navigation and DOM reading without clicks or form submission [browser-extract.mjs:11-13]().
*   **Extraction Modes**: Supports `jd` mode (extracting `{ url, title, text }`) and `listing` mode (extracting discoverable job links) [browser-extract.mjs:15-24]().
*   **JSON-LD Priority**: Normalizes content by prioritizing schema.org `JobPosting` structured data over raw DOM chrome [browser-extract.mjs:115-128]().
*   **Extraction Safeguards**: Enforces a minimum character floor (`MIN_JD_TEXT_CHARS = 200`) in `jd` mode, throwing an error if content is insufficient rather than returning a malformed empty job [browser-extract.mjs:66-73]().

Sources: [browser-extract.mjs:1-101]()

---

## 6. HTML-to-Text Pipeline (`providers/_html-to-text.mjs`)

Used by provider modules such as `feishu-jobs.mjs` and `mokahr.mjs` to convert embedded markup into plain text for keyword and liveness analysis [providers/feishu-jobs.mjs:109](), [providers/mokahr.mjs:77]().

*   **Double-Decoding**: Decodes entity-escaped markup iteratively to expose nested tags securely before stripping them [providers/_html-to-text.mjs:40-55]().
*   **Media Stripping**: Removes `<script>` and `<style>` blocks along with their internal contents [providers/_html-to-text.mjs:18-23]().
*   **Length Budgeting**: Truncates processed text at `DESCRIPTION_CAP` (4000 characters) [providers/_html-to-text.mjs:9-11]().

Sources: [providers/_html-to-text.mjs:1-55](), [tests/providers/_html-to-text.test.mjs:1-132]()

---

# Page: Keyword Filtering Engine

# Keyword Filtering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contacts.mjs](contacts.mjs)
- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/portals.example.yml](templates/portals.example.yml)
- [tests/company-history.test.mjs](tests/company-history.test.mjs)
- [tests/contacts.test.mjs](tests/contacts.test.mjs)
- [tests/detect-reposts.test.mjs](tests/detect-reposts.test.mjs)
- [tests/followup-cadence.test.mjs](tests/followup-cadence.test.mjs)
- [tests/invite-match.test.mjs](tests/invite-match.test.mjs)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/process-quality.test.mjs](tests/process-quality.test.mjs)
- [tests/profile-keywords-parity.test.mjs](tests/profile-keywords-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)
- [tests/salary-filter.test.mjs](tests/salary-filter.test.mjs)
- [tests/trust-validator.test.mjs](tests/trust-validator.test.mjs)
- [web/src/components/cv-editor.tsx](web/src/components/cv-editor.tsx)
- [web/src/components/delete-from-tracker.tsx](web/src/components/delete-from-tracker.tsx)
- [web/src/components/explore/discovery-card.tsx](web/src/components/explore/discovery-card.tsx)
- [web/src/components/explore/explore-mode-toggle.tsx](web/src/components/explore/explore-mode-toggle.tsx)
- [web/src/components/explore/filter-builder.tsx](web/src/components/explore/filter-builder.tsx)
- [web/src/lib/core/portals-serialize.mjs](web/src/lib/core/portals-serialize.mjs)
- [web/src/lib/core/portals.ts](web/src/lib/core/portals.ts)
- [web/src/lib/explore.ts](web/src/lib/explore.ts)
- [web/src/lib/profile-keywords.mjs](web/src/lib/profile-keywords.mjs)
- [web/tests/lib/portals-serialize.test.mjs](web/tests/lib/portals-serialize.test.mjs)
- [web/tests/lib/profile-keywords.test.mjs](web/tests/lib/profile-keywords.test.mjs)

</details>



The Keyword Filtering Engine is the zero-token decision layer of `career-ops`. It enables high-precision job discovery by applying multi-tier filters to job titles, locations, and descriptions before any LLM evaluation occurs. This architecture ensures that scanning remains cost-effective and performant even when processing thousands of postings.

## 1. Core Logic: title-keywords.mjs

The engine's logic is centralized in `title-keywords.mjs` to prevent "logic drift" between different execution paths, such as the main `scan.mjs` pipeline and standalone runners [scan.mjs:71]().

### Keyword Prefixes
The engine supports three primary matching strategies for any given keyword:

| Prefix | Name | Semantics | Implementation |
| :--- | :--- | :--- | :--- |
| (None) | **Substring** | Matches if the keyword appears anywhere in the string. | Substring match checking `lower.includes(kw)` |
| `word:` | **Whole Word** | Matches only if the keyword is a complete word (Unicode-aware boundaries). | Custom boundary regex using negative lookarounds |
| `stem:` | **Word Stem** | Matches if a word *starts* with the keyword (Left-anchored only). | Left-anchored prefix matching |

### Unicode-Aware Boundaries
Unlike standard ASCII word boundaries (`\b`), the engine uses a custom `WORD_CHAR` definition to support international job titles. This prevents false rejections where accented characters (like `é`) would otherwise be treated as word separators.

*   **Definition**: `[\p{L}\p{M}\p{N}_]` (Letters, Marks/Accents, Numbers, Underscore).
*   **Logic**: Uses negative lookarounds `(?<!...)` and `(?!...)` to ensure the keyword is not preceded or followed by a `WORD_CHAR`.

Sources: [scan.mjs:71](), [templates/portals.example.yml:76-128]()

---

## 2. Title Filtering Logic

The title filter is the first gate in the discovery pipeline. It supports complex grouping and automatic acronym detection via functions like `buildTitleFilter` and `compileKeyword` [scan.mjs:71]().

### Acronym Auto-Anchoring
To prevent short acronyms from causing false positives (e.g., "COO" matching "Coordinator"), the engine automatically applies `word:` semantics to any short all-letter keyword.

### AND_SEPARATOR Logic
Keywords can be grouped using the `+` separator (e.g., `staff + engineer`).
*   **Behavior**: The filter only matches if **all** terms in the group are present in the title.
*   **Prefix Persistence**: Individual terms within an AND-group retain their `word:` or `stem:` prefixes.

### Natural Language to Code Entity Map: Title Filter

```mermaid
graph TD
    subgraph "Natural Language Space (portals.yml)"
        A["'word:agent'"]
        B["'staff + engineer'"]
        C["'COO'"]
    end

    subgraph "Code Entity Space (title-keywords.mjs)"
        A --> D["compileKeyword('word:agent')"]
        B --> E["AND_SEPARATOR logic in buildTitleFilter"]
        C --> F["compileKeyword('coo') -> anchoredPattern"]
        
        D --> G["RegExp: (?<!WORD_CHAR)agent(?!WORD_CHAR)"]
        F --> G
        E --> H["Multiple includes() or re.test() calls"]
    end
```

Sources: [scan.mjs:71](), [templates/portals.example.yml:19-22]()

---

## 3. Location Filter Tiers

The location filter operates on structured data provided by provider modules (such as those in `providers/`). It uses a four-tier hierarchy to handle multi-location postings and remote eligibility [templates/portals.example.yml:76-128]().

### Tiered Evaluation Order
1.  **`block_hard`**: Immediate rejection. Cannot be overridden by `always_allow`. Used for country-level blocks where city-name collisions are common [templates/portals.example.yml:93-101]().
2.  **`always_allow`**: Immediate pass. Rescues postings that mention a blocked region but also include your home region (e.g., "Remote, USA or India") [templates/portals.example.yml:88-91]().
3.  **`block`**: Rejection if a keyword matches [templates/portals.example.yml:84]().
4.  **`allow`**: If the list is non-empty, the location *must* match at least one keyword to pass [templates/portals.example.yml:85-86]().

Sources: [templates/portals.example.yml:76-128]()

---

## 4. Trust Validator

Defined in `providers/_trust-validator.mjs`, this engine calculates a trust score for every discovered job. It flags suspicious postings without automatically dropping them, allowing for human-in-the-loop verification [scan.mjs:62]().

### Trust Heuristics & Penalties
| Flag | Description |
| :--- | :--- |
| `invalid_url` | URL is malformed or uses non-HTTP(S) protocols. |
| `missing_apply_url` | The provider failed to extract a direct application link. |
| `suspicious_domain` | Host matches known link shorteners (e.g., bit.ly, tinyurl). |
| `company_domain_mismatch` | Company name does not appear in the URL hostname. |

### Legitimacy Mapping: Company ↔ Hostname

```mermaid
graph TD
    subgraph "Post-Ingestion Job Object"
        J["Job { company: 'Société Générale', url: 'https://socgen.com/job1' }"]
    end

    subgraph "Validation Pipeline (_trust-validator.mjs)"
        J --> K["asciiFoldForHostname('Société Générale')"]
        K --> L["'societe generale'"]
        L --> M["companyMatchesHostname()"]
        M --> N{"Is 'societe' or 'generale' in 'socgen.com'?"}
        N -- "No" --> O["Flag: company_domain_mismatch"]
        N -- "Yes" --> P["No Flag"]
    end
```

Sources: [scan.mjs:62](), [templates/portals.example.yml:1-23]()

---

## 5. Content Filter & Country Eligibility

The content filter applies keywords to the job description body. Unlike the title filter, it defaults to permissive substring matching to avoid missing requirements mentioned in passing [scan.mjs:71]().

### Country Eligibility Filter
This specialized filter addresses regional restrictions (e.g., "US-only" or "North America" requirements) that often live in the JD text rather than the structured location field [templates/portals.example.yml:129-141]().
*   **Exclusionary rules**: Phrases restricting candidates to specific home countries.
*   **Inclusive overrides**: Phrases that expand eligibility (e.g., "US or Canada eligible").

Sources: [scan.mjs:71](), [templates/portals.example.yml:129-141]()

---

# Page: CV & Document Generation

# CV & Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-cv-html.mjs](build-cv-html.mjs)
- [build-cv-latex.mjs](build-cv-latex.mjs)
- [modes/pdf.md](modes/pdf.md)
- [templates/cv-template.html](templates/cv-template.html)
- [templates/cv-template.zh-minimal.html](templates/cv-template.zh-minimal.html)
- [templates/resume-template.html](templates/resume-template.html)
- [tests/cv-dollar-pattern.test.mjs](tests/cv-dollar-pattern.test.mjs)
- [tests/cv-latex-bullet-bold.test.mjs](tests/cv-latex-bullet-bold.test.mjs)
- [tests/theme-style.test.mjs](tests/theme-style.test.mjs)
- [tests/zh-minimal-template.test.mjs](tests/zh-minimal-template.test.mjs)
- [tests/zh-minimal-theme.test.mjs](tests/zh-minimal-theme.test.mjs)

</details>



The Document Generation subsystem transforms a candidate's raw data and Job Descriptions (JD) into high-fidelity, ATS-optimized artifacts. It is designed to be **AI-assisted but human-verified**, ensuring that tailored CVs remain factually accurate while maximizing relevance to specific roles.

## Pipeline Overview

The generation process follows a structured 22-step pipeline defined in `modes/pdf.md` [modes/pdf.md:6-45](). It bridges the gap between the **User Layer** (Markdown/YAML source files) and the **System Layer** (HTML/LaTeX templates).

### The Generation Workflow

1. **Source Analysis**: The system reads `cv.md` and `config/profile.yml` as the primary sources of truth.
2. **Skill-Gap Check**: A zero-LLM pass identifies requirements in the JD and classifies them against the candidate's history into `existing`, `supportedByResume`, or `gap` buckets [modes/pdf.md:17-27]().
3. **Tailoring**: The AI agent rewrites the summary and reorders experience bullets based on a recruiter-side risk map [modes/pdf.md:34-40]().
4. **Payload Emission**: Instead of generating raw HTML, the AI emits a compact JSON payload validated by schema helpers [build-cv-html.mjs:35]().
5. **Rendering**: A deterministic builder merges the JSON into a localized template [build-cv-html.mjs:5-12]().
6. **Fact Verification**: The `verify-cv-facts.mjs` utility scans the output for unverified metrics or forbidden phrases [modes/pdf.md:44-45]().
7. **Final Export**: Playwright renders the final PDF or the LaTeX engine produces the `.tex` source [generate-pdf.mjs:33-34]().

### Natural Language to Code Entity Mapping

Document Generation Logic Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Tailor my CV for this JD""]
        B[""Check for missing skills""]
        C[""Apply a modern theme""]
        D[""Export to PDF""]
    end

    subgraph "Code Entity Space"
        A --> E[""modes/pdf.md""]
        B --> F[""jd-skill-gap.mjs""]
        C --> G[""theme-style.mjs""]
        D --> H[""generate-pdf.mjs""]
        
        E --> I[""build-cv-html.mjs""]
        I --> J[""templates/cv-template.html""]
        G --> K[""config/profile.yml""]
    end
```
Sources: [modes/pdf.md:1-45](), [build-cv-html.mjs:1-12](), [theme-style.mjs:1-10](), [generate-pdf.mjs:1-34]()

---

## Output Formats & Child Pages

Career-ops supports multiple output formats to suit different market needs and candidate preferences. The following sections provide high-level summaries linking to detailed child pages:

### PDF Generation Pipeline
The PDF pipeline uses Headless Chromium via Playwright to ensure that the generated document is byte-identical to the source HTML and perfectly parseable by Applicant Tracking Systems (ATS) [generate-pdf.mjs:33-34](). It includes layout verification and dynamic style injection (`theme-style.mjs`) [tests/theme-style.test.mjs:1-20]().
For details, see [PDF Generation Pipeline](#4.1).

### LaTeX CV Export
For candidates in academia or highly technical fields, the system provides a LaTeX pipeline (`build-cv-latex.mjs`, `generate-latex.mjs`). It handles LaTeX-specific escaping and Markdown-to-LaTeX conversion (e.g., transforming `**bold**` to `\textbf{...}`) [build-cv-latex.mjs:16-33]().
For details, see [LaTeX CV Export](#4.2).

### Cover Letters & Outreach
The system generates tailored cover letters and outreach messages using the same source-of-truth logic via scripts like `generate-cover-letter.mjs` and mode definitions (`modes/cover.md`), including placeholder verification checks.
For details, see [Cover Letters & Outreach](#4.3).

### CV Fact Gate & Verification
Before a PDF or document is finalized, it passes through the `verify-cv-facts.mjs` fact gate to check for unverified metrics, forbidden phrases, and section ordering anomalies.
For details, see [CV Fact Gate & Verification](#4.4).

---

## Safety, Integrity & Component Architecture

A core philosophy of the system is preventing "AI Hallucinations" in professional documents and ensuring layout integrity through optional section stripping (`cv-sections-core.mjs`) [cv-sections-core.mjs:4-17]().

System Component Interaction Map
```mermaid
graph LR
    subgraph "Input Layer"
        CV[""cv.md""]
        PROF[""profile.yml""]
        JD[""jd/current.md""]
    end

    subgraph "Processing Layer"
        BUILDER[""build-cv-html.mjs""]
        STRIPPER[""cv-sections-core.mjs""]
        THEMER[""theme-style.mjs""]
    end

    subgraph "Verification Layer"
        GATE[""verify-cv-facts.mjs""]
    end

    subgraph "Output Layer"
        PDF[""generate-pdf.mjs""]
        TEX[""build-cv-latex.mjs""]
    end

    CV & PROF & JD --> BUILDER
    BUILDER --> STRIPPER
    STRIPPER --> THEMER
    THEMER --> GATE
    GATE --> PDF
    CV & PROF & JD --> TEX
```
Sources: [cv-sections-core.mjs:1-32](), [build-cv-html.mjs:28-34](), [generate-pdf.mjs:42-45](), [modes/pdf.md:42-45]()

### Theming and Customization

Visual styles are controlled via `config/profile.yml` and injected into templates as CSS variables [templates/cv-template.html:8-19]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Accent Color** | Primary color for headings and links | `--accent-color` [templates/cv-template.html:12]() |
| **Typography** | ATS-safe fonts (Space Grotesk / DM Sans) | `--font-family` [templates/cv-template.html:14]() |
| **Page Format** | Automatic Letter/A4 detection based on location | `generate-pdf.mjs` [generate-pdf.mjs:7]() |
| **Profile Photo** | Opt-in support for regional market standards | `.cv-photo` [templates/cv-template.html:118-130]() |

Sources: [templates/cv-template.html:8-19](), [generate-pdf.mjs:7-8]()

---

# Page: PDF Generation Pipeline

# PDF Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application-answers.mjs](application-answers.mjs)
- [application-artifacts.mjs](application-artifacts.mjs)
- [build-cv-html.mjs](build-cv-html.mjs)
- [build-cv-latex.mjs](build-cv-latex.mjs)
- [config/profile.example.yml](config/profile.example.yml)
- [cv-templates.mjs](cv-templates.mjs)
- [extract-latex-content.mjs](extract-latex-content.mjs)
- [generate-pdf.mjs](generate-pdf.mjs)
- [img-to-pdf.mjs](img-to-pdf.mjs)
- [lib/cv-payload-schema.mjs](lib/cv-payload-schema.mjs)
- [modes/pdf.md](modes/pdf.md)
- [patch-latex-content.mjs](patch-latex-content.mjs)
- [templates/cv-template.compact.html](templates/cv-template.compact.html)
- [templates/cv-template.executive.html](templates/cv-template.executive.html)
- [templates/cv-template.html](templates/cv-template.html)
- [templates/cv-template.jake.html](templates/cv-template.jake.html)
- [templates/cv-template.leadership.html](templates/cv-template.leadership.html)
- [templates/cv-template.modern.html](templates/cv-template.modern.html)
- [templates/cv-template.zh-minimal.html](templates/cv-template.zh-minimal.html)
- [templates/resume-template.html](templates/resume-template.html)
- [tests/application-answers-block-h.test.mjs](tests/application-answers-block-h.test.mjs)
- [tests/application-answers.test.mjs](tests/application-answers.test.mjs)
- [tests/cv-dollar-pattern.test.mjs](tests/cv-dollar-pattern.test.mjs)
- [tests/cv-latex-bullet-bold.test.mjs](tests/cv-latex-bullet-bold.test.mjs)
- [tests/cv-section-order.test.mjs](tests/cv-section-order.test.mjs)
- [tests/generate-pdf-batch.test.mjs](tests/generate-pdf-batch.test.mjs)
- [tests/generate-pdf-font-cache.test.mjs](tests/generate-pdf-font-cache.test.mjs)
- [tests/generate-pdf-page-budget.test.mjs](tests/generate-pdf-page-budget.test.mjs)
- [tests/ollama-profile-context.test.mjs](tests/ollama-profile-context.test.mjs)
- [tests/template-packs.test.mjs](tests/template-packs.test.mjs)
- [tests/template-page-breaks.test.mjs](tests/template-page-breaks.test.mjs)
- [tests/theme-style-dollar-pattern.test.mjs](tests/theme-style-dollar-pattern.test.mjs)
- [tests/theme-style.test.mjs](tests/theme-style.test.mjs)
- [tests/zh-minimal-template.test.mjs](tests/zh-minimal-template.test.mjs)
- [tests/zh-minimal-theme.test.mjs](tests/zh-minimal-theme.test.mjs)
- [theme-style.mjs](theme-style.mjs)

</details>



The PDF generation pipeline is a multi-stage workflow that transforms raw candidate data (`cv.md`, `profile.yml`) and Job Descriptions (JDs) into ATS-optimized, professionally styled PDF documents. The pipeline is designed to be deterministic, moving the heavy lifting of HTML construction and PDF rendering into specialized scripts to minimize AI token usage and ensure layout consistency.

## Pipeline Overview

The pipeline follows a process defined in `modes/pdf.md` [modes/pdf.md:6-45](). It transitions from natural language analysis to structured data, and finally to a rendered artifact.

### Natural Language to Code Entity Space

The following diagram bridges the conceptual steps described in the documentation with the actual code entities that execute them.

**Diagram: PDF Generation Workflow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["1._Read_cv.md_and_JD"] --> B["4._Skill_Gap_Check"]
        B --> C["9._Risk_Map_and_Tailoring"]
        C --> D["17._Emit_JSON_Payload"]
    end

    subgraph "Code_Entity_Space"
        D -- "/tmp/cv-candidate.json" --> E["build-cv-html.mjs"]
        E -- "HTML + CSS Injection" --> F["verify-cv-facts.mjs"]
        F -- "Validated HTML" --> G["generate-pdf.mjs"]
        G -- "Playwright/Chromium" --> H["Final_PDF"]
    end

    subgraph "Data_Sources"
        DS1["cv.md"] -.-> A
        DS2["profile.yml"] -.-> E
        DS3["templates/"] -.-> E
    end
```
Sources: [modes/pdf.md:14-45](), [build-cv-html.mjs:3-12](), [generate-pdf.mjs:4-34]()

---

## 1. Skill-Gap & Risk Mapping
Before any drafting occurs, the pipeline performs a zero-LLM skill-gap check using `jd-skill-gap.mjs` [modes/pdf.md:17]().
- **Existing:** Skills already in `cv.md` [modes/pdf.md:19]().
- **SupportedByResume:** Skills demonstrated in prose but not explicitly listed [modes/pdf.md:20]().
- **Gap:** Skills entirely missing [modes/pdf.md:21](). The agent is strictly forbidden from inventing claims to cover these gaps [modes/pdf.md:21]().

Sources: [modes/pdf.md:17-27]()

## 2. Template Rendering (`build-cv-html.mjs`)
This script acts as a deterministic engine that merges the AI-generated JSON payload with HTML templates [build-cv-html.mjs:3-12](). It prevents the LLM from having to hallucinate HTML tags or CSS classes [build-cv-html.mjs:5-12]().

### Key Features:
*   **Section Partials:** Supports entry-level overrides via a `sections/` directory (e.g., `sections/experience.html`) [build-cv-html.mjs:18-26]().
*   **HTML Escaping:** Uses `escapeHtml()` to neutralize characters like `&`, `<`, and `>` to prevent broken markup or injection [build-cv-html.mjs:69-81]().
*   **URL Sanitization:** `sanitizeUrl()` enforces safe schemes (`https:`, `mailto:`, `tel:`) [build-cv-html.mjs:86-105]().
*   **Payload Validation:** Validates required fields using `validatePayload()` and `hasRequiredFields()` [build-cv-html.mjs:35]().

Sources: [build-cv-html.mjs:3-26](), [build-cv-html.mjs:69-105](), [templates/cv-template.html:7-19]()

## 3. Sentinel Logic & Section Order (`cv-sections-core.mjs`)
To maintain a clean layout, empty sections (e.g., no Awards or Certifications) are stripped from the final HTML/LaTeX output using regex-based sentinel logic [cv-sections-core.mjs:1-17](). Users can also customize section ordering via `cv.sections` in `profile.yml` [tests/cv-section-order.test.mjs:1-9]().

| Section | HTML Marker | Stop Sentinel |
| :--- | :--- | :--- |
| Work Experience | `<!-- WORK EXPERIENCE -->` | Next Marker or `$` |
| Projects | `<!-- PROJECTS -->` | Next Marker or `$` |
| Skills | `<!-- SKILLS -->` | `<!-- END -->` (Required) |

Sources: [cv-sections-core.mjs:1-69](), [tests/cv-section-order.test.mjs:1-143]()

## 4. PDF Generation (`generate-pdf.mjs`)
The final stage uses Playwright and Headless Chromium to print the HTML to a PDF [generate-pdf.mjs:33]().

**Diagram: PDF Rendering and Normalization Pipeline**
```mermaid
graph LR
    subgraph "Input_Processing"
        IN["HTML_Input"] --> STYLE["theme-style.mjs CSS Injection"]
        STYLE --> NORM["ATS_Normalization"]
    end

    subgraph "Chromium_Rendering"
        NORM --> PW["Playwright_PDF_Print"]
        PW --> BUDGET["Page_Budget_Check"]
    end

    subgraph "Post_Processing"
        BUDGET --> IDX["pdf-index.tsv_Update"]
        IDX --> OUT["Final_.pdf"]
    end
```
Sources: [generate-pdf.mjs:1-34](), [generate-pdf.mjs:43-44](), [theme-style.mjs:1-15]()

### Critical Controls:
*   **ATS Normalization:** Disables ligatures (`fi`, `fl`, `ffi`) via CSS `font-variant-ligatures: none` to ensure text extractors don't corrupt keywords [templates/cv-template.html:35-44]().
*   **Page Budget:** Defaults to a preferred page length (default: 2 pages) [generate-pdf.mjs:27-30](). The `--strict-pages` flag converts warnings into hard rejections if the limit is exceeded [generate-pdf.mjs:29-30]().
*   **Workspace Guard:** `assertInsideWorkspace()` ensures that rendering only occurs within the authorized tracker directory to prevent path traversal [generate-pdf.mjs:100-126]().
*   **Batch Mode:** The `--batch` flag allows rendering multiple documents through a single Chromium instance [generate-pdf.mjs:10-14]().

Sources: [generate-pdf.mjs:10-30](), [generate-pdf.mjs:100-126](), [templates/cv-template.html:35-44]()

## 5. Visual Theming (`theme-style.mjs`)
Users can customize the visual appearance via the `style:` block in `profile.yml` [config/profile.example.yml:119-128](). The pipeline supports five primary tokens:
1.  `accent_color`: Headings, competency tags, project badges [config/profile.example.yml:124]().
2.  `secondary_color`: Company names, header gradient second stop [config/profile.example.yml:125]().
3.  `font_family`: Typeface stack [config/profile.example.yml:126]().
4.  `font_size`: Base body text size [config/profile.example.yml:127]().
5.  `margin`: Page margins (`@page`) [config/profile.example.yml:128]().

These are injected as a `:root` CSS block that overrides template defaults [tests/theme-style.test.mjs:55-63]().

Sources: [theme-style.mjs:1-15](), [config/profile.example.yml:123-128](), [tests/theme-style.test.mjs:18-21]()

---

# Page: LaTeX CV Export

# LaTeX CV Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cv-sections-core.mjs](cv-sections-core.mjs)
- [examples/latex-tex/README.md](examples/latex-tex/README.md)
- [examples/latex-tex/resume-subheading-withouttitle.tex](examples/latex-tex/resume-subheading-withouttitle.tex)
- [examples/latex-tex/resume-subheading.tex](examples/latex-tex/resume-subheading.tex)
- [examples/latex-tex/tabularx-itemize.tex](examples/latex-tex/tabularx-itemize.tex)
- [generate-latex.mjs](generate-latex.mjs)
- [lib/latex-content.mjs](lib/latex-content.mjs)
- [lib/latex-escape.mjs](lib/latex-escape.mjs)
- [modes/latex-tex.md](modes/latex-tex.md)
- [modes/latex.md](modes/latex.md)
- [templates/README.md](templates/README.md)
- [templates/cv-template.cjk.tex](templates/cv-template.cjk.tex)
- [templates/cv-template.tex](templates/cv-template.tex)
- [tests/cv-latex-cjk.test.mjs](tests/cv-latex-cjk.test.mjs)
- [tests/cv-latex-numeric-scalars.test.mjs](tests/cv-latex-numeric-scalars.test.mjs)
- [tests/cv-named-templates.test.mjs](tests/cv-named-templates.test.mjs)
- [tests/cv-optional-sections.test.mjs](tests/cv-optional-sections.test.mjs)
- [tests/latex-escape.test.mjs](tests/latex-escape.test.mjs)

</details>



The LaTeX CV Export subsystem provides a high-fidelity alternative to the standard HTML-to-PDF pipeline, allowing users to generate ATS-optimized CVs using professional typesetting engines (`tectonic` or `pdflatex`). The system supports two distinct workflows: generating a new CV from `cv.md` using the career-ops standard template (`latex` mode) or tailoring an existing, user-owned `.tex` file in place (`latex-tex` mode).

## 1. Pipeline Overview

The LaTeX export process follows a structured sequence of data extraction, validation, escaping, and compilation.

### 1.1 `latex` Mode (Standard Template)
This mode treats `cv.md` as the system source of truth and populates `templates/cv-template.tex` [templates/cv-template.tex:1-133]() or the CJK-aware variant `templates/cv-template.cjk.tex` [templates/README.md:12-13]().

1.  **Data Extraction & AI Tailoring**: Candidate identity and contact info are read from `config/profile.yml` [modes/latex.md:8-8](). 15–20 keywords are extracted from the Job Description (JD), and professional summary/experience bullets are rewritten to inject keywords naturally without fabricating skills [modes/latex.md:10-16]().
2.  **JSON Payload Generation**: A JSON payload is constructed containing candidate metadata, education, experience, projects, awards, and skills [modes/latex.md:34-80](). Numeric scalars (e.g., numeric years or dates) are safely coerced without being wiped out [lib/latex-escape.mjs:12-20]().
3.  **Template Merging & Optional Section Stripping**: `build-cv-latex.mjs` merges the payload into the template, applies LaTeX escaping via `lib/latex-escape.mjs` [lib/latex-escape.mjs:12-48](), and strips empty sections (such as awards or projects) using marker-bounded boundary matching (`%%%%  END  %%%%` sentinel) [cv-sections-core.mjs:27-32]().
4.  **Compilation**: `generate-latex.mjs` validates the `.tex` structure and invokes a LaTeX engine to output the final PDF [generate-latex.mjs:143-185]().

Sources: [modes/latex.md:5-22](), [lib/latex-escape.mjs:12-48](), [cv-sections-core.mjs:27-32]()

### 1.2 `latex-tex` Mode (User-Owned Template)
Designed for candidates who maintain a hand-tuned `.tex` CV, this mode parses editable prose slots and patches them in place [modes/latex-tex.md:1-10]().

1.  **Family Detection**: `lib/latex-content.mjs` detects supported macro layouts (`resumeSubheading` or `tabularx-itemize`) [lib/latex-content.mjs:45-56]().
2.  **Slot Extraction**: Scans the document body for editable macros (e.g., `\resumeItem{...}` and skill list macros), ignoring commented-out lines (`%`) and preamble definitions [lib/latex-content.mjs:108-146]().
3.  **Prose Tailoring & Patching**: AI tailors the slot text for JD fit. `patch-latex-content.mjs` applies the updates back into the original file using absolute byte spans [modes/latex-tex.md:35-58]().
4.  **Compilation**: Runs `generate-latex.mjs` with the `--compile-only` flag to bypass standard template checks [modes/latex-tex.md:57-58]().

Sources: [modes/latex-tex.md:1-61](), [lib/latex-content.mjs:45-146]()

---

## 2. System Architecture & Data Flow

The following diagrams illustrate how natural language sources translate through system entities and code routines into compiled LaTeX artifacts.

### Diagram: Natural Language Space to Code Entity Space (Standard Export)
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A1["cv.md"]
    A2["profile.yml"]
    A3["JobDescription"]
  end

  subgraph "CodeEntitySpace"
    B1["build-cv-latex.mjs"]
    B2["lib/latex-escape.mjs"]
    B3["cv-sections-core.mjs"]
    B4["generate-latex.mjs"]
  end

  subgraph "ArtifactSpace"
    C1["JSONPayload"]
    C2["cv-template.tex"]
    C3["OutputTexFile"]
    C4["OutputPdfFile"]
  end

  A1 -->|"AI Tailoring"| C1
  A2 -->|"Identity Mapping"| C1
  A3 -->|"Keyword Extraction"| C1
  C1 --> B1
  C2 --> B1
  B1 -->|"escapeLatex()"| B2
  B1 -->|"stripEmptySections()"| B3
  B1 --> C3
  C3 --> B4
  B4 -->|"tectonic/pdflatex"| C4
```
Sources: [modes/latex.md:5-20](), [lib/latex-escape.mjs:12-48](), [cv-sections-core.mjs:1-35](), [generate-latex.mjs:143-185]()

### Diagram: Natural Language Space to Code Entity Space (User-Owned LaTeX Mode)
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    N1["UserResumeTex"]
    N2["JobDescription"]
  end

  subgraph "CodeEntitySpace"
    E1["lib/latex-content.mjs"]
    E2["patch-latex-content.mjs"]
    E3["lib/latex-escape.mjs"]
    E4["generate-latex.mjs"]
  end

  subgraph "ArtifactSpace"
    S1["SlotJSON"]
    S2["PatchedTexFile"]
    S3["CompiledPdfFile"]
  end

  N1 -->|"detectFamily()"| E1
  E1 -->|"extractMacroBodies()"| S1
  N2 -->|"AI Tailoring"| S1
  S1 --> E2
  E2 -->|"escapeLatex()"| E3
  E2 --> S2
  S2 --> E4
  E4 -->|"--compile-only"| S3
```
Sources: [modes/latex-tex.md:35-61](), [lib/latex-content.mjs:45-146](), [generate-latex.mjs:67-134]()

---

## 3. Implementation Details

### 3.1 LaTeX Escaping and URL Sanitization
To prevent LaTeX compilation failures caused by special characters in user-provided data, `lib/latex-escape.mjs` provides robust escaping and sanitization utilities [lib/latex-escape.mjs:1-81]().

*   **`escapeLatex(text, mode)`**: Safely converts reserved characters (`&`, `%`, `$`, `#`, `_`, `{`, `}`) and maps OT1-unsafe glyphs (`<`, `>`, `|`) to their safe text commands (`\textless{}`, `\textgreater{}`, `\textbar{}`) to prevent rendering errors under default font encodings [lib/latex-escape.mjs:12-48](). Numeric scalars are correctly converted to strings rather than dropped [lib/latex-escape.mjs:12-20]().
*   **`sanitizeUrl(url)`**: Normalizes URLs for `\href{}` macros, handling schemes (`mailto:`, `https:`) and escaping URL-safe characters (`%`, `#`, `~`, `&`) for hyperref compatibility [lib/latex-escape.mjs:67-81]().

Sources: [lib/latex-escape.mjs:1-81](), [tests/latex-escape.test.mjs:1-43]()

### 3.2 Validation & Compilation Engine
`generate-latex.mjs` inspects document content for structural integrity before invoking the system LaTeX compiler [generate-latex.mjs:67-134]().

*   **Engine Resolution (`resolveLatexEngine`)**: Prefers `tectonic` (XeTeX backend with automatic package management and native CJK support via `fontspec`/`xeCJK`) over `pdflatex` [generate-latex.mjs:51-59]().
*   **Validation (`validateLatexContent`)**: Enforces the presence of `\begin{document}`, `\end{document}`, at least 4 `\section{}` blocks, `\pdfgentounicode=1` (for ATS parsability), and required commands (`\resumeItem`, `\resumeSubheading`, `\resumeProjectHeading`) [generate-latex.mjs:67-134]().
*   **CJK Guard**: Detects CJK ideographs using robust Unicode script regexes (`\p{Script=Han}`, etc.) and blocks invalid `pdflatex` compilations, directing users to `templates/cv-template.cjk.tex` combined with `tectonic` or `pdf` mode [generate-latex.mjs:36-45, 92-102]().

Sources: [generate-latex.mjs:51-134](), [modes/latex.md:25-30]()

### 3.3 Optional Section Stripping
Shared with the HTML builder, `cv-sections-core.mjs` strips optional sections (competencies, experience, projects, education, certifications, awards, interests, skills) when payloads omit them [cv-sections-core.mjs:1-32](). 

*   **Sentinels**: LaTeX templates rely on the `%%%%  END  %%%%` sentinel to safely bound the stripping of the final section (Technical Skills) without truncating `\end{document}` [cv-sections-core.mjs:34-58]().

Sources: [cv-sections-core.mjs:1-114](), [templates/cv-template.tex:131-133]()

---

## 4. Entity Mapping: Code to Concept

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `escapeLatex` | `lib/latex-escape.mjs` | Sanitizes user text strings and numeric scalars for macro arguments [lib/latex-escape.mjs:12-48]() |
| `sanitizeUrl` | `lib/latex-escape.mjs` | Formats and escapes URLs for `\href{}` macros [lib/latex-escape.mjs:67-81]() |
| `validateLatexContent` | `generate-latex.mjs` | Enforces structural checks, ATS compatibility flags, and CJK constraints [generate-latex.mjs:67-134]() |
| `resolveLatexEngine` | `generate-latex.mjs` | Detects available compiler (`tectonic` vs `pdflatex`) on PATH [generate-latex.mjs:51-59]() |
| `detectFamily` | `lib/latex-content.mjs` | Identifies user-owned `.tex` macro structure (`resumeSubheading` or `tabularx-itemize`) [lib/latex-content.mjs:45-56]() |
| `extractMacroBodies` | `lib/latex-content.mjs` | Extracts editable bullet and item text using brace-matching span analysis [lib/latex-content.mjs:108-146]() |
| `stripEmptySections` | `cv-sections-core.mjs` | Removes wrapper markup for empty optional CV sections [cv-sections-core.mjs:1-114]() |

Sources: [lib/latex-escape.mjs:1-81](), [generate-latex.mjs:51-134](), [lib/latex-content.mjs:45-146](), [cv-sections-core.mjs:1-114]()

---

## 5. Artifact Directory Structure

Generated LaTeX and compiled PDF files are output to stable directory paths managed by the application build scripts:

```text
output/
├── cv-jane-smith-anthropic-2026-03-30.tex   # Generated LaTeX source
└── cv-jane-smith-anthropic-2026-03-30.pdf   # Compiled PDF artifact
```
Sources: [modes/latex.md:18-20](), [modes/latex-tex.md:57-58]()

---

# Page: Cover Letters & Outreach

# Cover Letters & Outreach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate-cover-letter.mjs](generate-cover-letter.mjs)
- [modes/contacto.md](modes/contacto.md)
- [modes/cover.md](modes/cover.md)
- [modes/email.md](modes/email.md)
- [modes/expand.md](modes/expand.md)
- [modes/triage.md](modes/triage.md)
- [templates/cover-letter-template.html](templates/cover-letter-template.html)
- [tests/cover-letter-output-path.test.mjs](tests/cover-letter-output-path.test.mjs)
- [tests/cover-letter-signature.test.mjs](tests/cover-letter-signature.test.mjs)
- [tests/cover-unresolved-placeholders.test.mjs](tests/cover-unresolved-placeholders.test.mjs)
- [tests/email-tailored-cv-source.test.mjs](tests/email-tailored-cv-source.test.mjs)
- [tests/fact-gate-missing-config.test.mjs](tests/fact-gate-missing-config.test.mjs)
- [tests/triage-weights.test.mjs](tests/triage-weights.test.mjs)

</details>



The outreach and document generation subsystem handles employer-facing artifacts, including tailored PDF cover letters, email drafts for various application stages, LinkedIn outreach messages, and preliminary job filtering or data expansion. It implements a human-in-the-loop pipeline combining automated company research, keyword extraction, strict fact-gates, and output path security guards.

---

## Cover Letter Generation (`modes/cover.md`)

The cover letter workflow is a multi-step interactive process designed to produce tailored, ATS-optimized PDF documents. It operates in two modes: **Slug mode** (loading an existing evaluation report) and **Paste mode** (starting directly from a raw Job Description) [modes/cover.md:4-7]().

### Pipeline Steps
1. **JD Gate**: Validates that a role title, company, and responsibilities are present [modes/cover.md:10-18]().
2. **Context Loading**: Aggregates configuration from `config/profile.yml`, master content from `cv.md`, and supplementary proof points from `article-digest.md`. It loads `modes/_writing.md` for Voice DNA and `modes/_profile.md` for candidate-specific framing [modes/cover.md:26-44]().
3. **Company Research**: Executes targeted WebSearch queries regarding product strategy, challenges, and recent news to synthesize a "Problems I will solve" section [modes/cover.md:62-83]().
4. **Keyword Extraction**: Identifies "ATS-critical" terms and "Human trust signals" from the JD, presenting them for user confirmation before drafting [modes/cover.md:87-116]().
5. **Gap Detection**: Scans for mismatches in domain, start dates, or language requirements, prompting the user for specific handling instructions instead of generating generic filler [modes/cover.md:128-158]().

Sources: [modes/cover.md:1-159]()

---

## Rendering Engine & Template Architecture (`generate-cover-letter.mjs`)

The rendering engine transforms a JSON payload into an ATS-safe PDF via headless Playwright rendering [generate-cover-letter.mjs:3-15]().

### Key Functions and Guards
- **`safeOutputPath(raw)`**: Validates requested output paths. It ensures that paths staying within `output/` preserve their relative subdirectories (such as application-bundle layouts), while rejecting directory traversal attempts (`..` or absolute paths outside root) [generate-cover-letter.mjs:39-66](). Tested in `tests/cover-letter-output-path.test.mjs` [tests/cover-letter-output-path.test.mjs:1-83]().
- **`buildHtml()`**: Renders `templates/cover-letter-template.html` by replacing tokens like `{{NAME}}`, `{{CONTACT_LINE}}`, and `{{SIGNATURE_BLOCK}}` [templates/cover-letter-template.html:138-156](). It supports optional signature blocks (`letter.signature`) as plain strings or `{ valediction, name }` objects, validated in `tests/cover-letter-signature.test.mjs` [tests/cover-letter-signature.test.mjs:1-84]().
- **Typography & ATS Protection**: The HTML template disables ligatures (`font-variant-ligatures: none`) to prevent headless Chromium from substituting letter pairs with Unicode ligatures (e.g., `fi` -> `ﬂ`), ensuring ATS text extractors do not fail on keyword checks [templates/cover-letter-template.html:25-32]().
- **Fact Gate Integration**: Invokes `assertFacts` from `verify-cv-facts.mjs` to ensure no unverified metrics or forbidden phrases are materialized [generate-cover-letter.mjs:21]().

Sources: [generate-cover-letter.mjs:1-170](), [templates/cover-letter-template.html:1-158](), [tests/cover-letter-output-path.test.mjs:1-83](), [tests/cover-letter-signature.test.mjs:1-84]()

---

## Email Outreach & Chat Modes (`email.md`, `contacto.md`)

### Email Drafting (`modes/email.md`)
The `email` mode generates formal application emails, referral requests, cold outreach, and process-stuck recovery notes [modes/email.md:4-8](). 
- **Never-Submit Rule**: The system drafts content exclusively; it never executes transmission [modes/email.md:15-16]().
- **Tailored CV Alignment**: When invoked for a report, it reads `data/pdf-index.tsv` to locate the HTML companion of the tailored PDF, aligning email fit points with the exact CV version sent to the employer [modes/email.md:94-114](). Tested in `tests/email-tailored-cv-source.test.mjs` [tests/email-tailored-cv-source.test.mjs:1-28]().

### Outreach & Greetings (`modes/contacto.md`)
The `contacto` mode handles short-form outreach where strict character budgets apply.
- **LinkedIn Power Move**: Targets a single high-value contact (Hiring Manager, Recruiter, Peer, or Interviewer) with a maximum of three WebSearch calls to avoid token waste [modes/contacto.md:23-34]().
- **Budget Enforcement**: Enforces platform character limits (200 characters for free tiers, 300 for Premium/Sales Navigator) to prevent silent truncation [modes/contacto.md:103]().

Sources: [modes/email.md:1-114](), [modes/contacto.md:1-120](), [tests/email-tailored-cv-source.test.mjs:1-28]()

---

## Pre-Outreach Enrichment & Filtering (`triage.md`, `expand.md`)

### Triage Mode (`modes/triage.md`)
Performs rapid first-pass evaluation of job postings using `modes/_brief.md` without consuming full evaluation context tokens [modes/triage.md:1-11]().
- **Global Score Formula**: Computes weighted dimensions (Archetype fit 35%, Comp 25%, Location 25%, CV match estimate 15%) plus red flag adjustments [modes/triage.md:69-88](). Weight consistency and mathematical summation to `1.00` are validated in `tests/triage-weights.test.mjs` [tests/triage-weights.test.mjs:1-90]().
- **Verdict Output**: Returns a machine-readable decision line (`TRIAGE: {PASS|MARGINAL|FAIL|SKIP}`) [modes/triage.md:107-109]().

### Expand Mode (`modes/expand.md`)
Scans linked public repositories and portfolios (GitHub, Kaggle, Scholar) to discover missing competencies and merge them into `cv.md` or `article-digest.md` via `add-entry.mjs` [modes/expand.md:1-10]().
- **Safety Protocol**: Operates strictly additively, requires user preview and confirmation gates, and guarantees payload identity between dry-run and write phases [modes/expand.md:5-11]().

Sources: [modes/triage.md:1-124](), [modes/expand.md:1-81](), [tests/triage-weights.test.mjs:1-90]()

---

## System Architecture Diagrams

### Natural Language Space to Code Entity Mapping: Outreach Pipeline
This diagram connects natural language user intent and operational modes to their underlying JavaScript execution modules and data stores.

```mermaid
graph TD
    UserIntent[""NaturalLanguageRequest: "Generate cover letter for Acme" / "Draft email" / "Triage job" ""] --> ModeLayer[""Markdown Prompts: modes/cover.md, modes/email.md, modes/triage.md""]

    subgraph CodeEntitySpace ["Code Entity Space"]
        ModeLayer --> GenCover[""generate-cover-letter.mjs (CLI & buildHtml)""]
        GenCover --> PathGuard[""safeOutputPath() path security""]
        GenCover --> FactGate[""verify-cv-facts.mjs assertFacts()""]
        GenCover --> TemplateEngine[""templates/cover-letter-template.html""]
        
        ModeLayer --> EmailEngine[""email.md & data/pdf-index.tsv HTML alignment""]
        ModeLayer --> TriageEngine[""triage.md & tests/triage-weights.test.mjs""]
    end

    TemplateEngine --> OutputPDF[""output/{slug}/cover.pdf""]
    EmailEngine --> OutputEmail[""Draft Application Email (Text)""]
    TriageEngine --> OutputVerdict[""TRIAGE: PASS/FAIL/SKIP Verdict Line""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [modes/cover.md:1-7](), [generate-cover-letter.mjs:21-66](), [modes/email.md:94-114](), [modes/triage.md:107-109]()

### Cover Letter Data Flow & Verification Engine
This diagram illustrates the step-by-step assembly and validation of cover letter artifacts.

```mermaid
graph LR
    subgraph DataSources ["User & Profile Layer"]
        Profile[""config/profile.yml""]
        MasterCV[""cv.md""]
        Digest[""article-digest.md""]
    end

    subgraph ProcessingLayer ["Cover Generation Engine"]
        CoverMd[""modes/cover.md (Research & Gaps)""]
        Script[""generate-cover-letter.mjs""]
        FactCheck[""verify-cv-facts.mjs""]
    end

    subgraph RenderingAndOutput ["Rendering & Validation"]
        Template[""templates/cover-letter-template.html""]
        TestCheck[""tests/cover-unresolved-placeholders.test.mjs""]
    end

    Profile --> CoverMd
    MasterCV --> CoverMd
    Digest --> CoverMd
    CoverMd --> Script
    Script --> FactCheck
    FactCheck --> Template
    Template --> TestCheck
    TestCheck --> FinalPDF[""output/{slug}/cover.pdf""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [modes/cover.md:26-44](), [generate-cover-letter.mjs:21-170](), [templates/cover-letter-template.html:1-158](), [tests/cover-unresolved-placeholders.test.mjs:1-45]()

---

# Page: CV Fact Gate & Verification

# CV Fact Gate & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/cv-facts.example.json](config/cv-facts.example.json)
- [tests/cover-fact-gate.test.mjs](tests/cover-fact-gate.test.mjs)
- [tests/fact-gate-language-coverage.test.mjs](tests/fact-gate-language-coverage.test.mjs)
- [tests/nonmetric-fact-gate.test.mjs](tests/nonmetric-fact-gate.test.mjs)
- [tests/verify-cv-facts-bold-metrics.test.mjs](tests/verify-cv-facts-bold-metrics.test.mjs)
- [tests/verify-cv-facts-data-root.test.mjs](tests/verify-cv-facts-data-root.test.mjs)
- [verify-cv-facts.mjs](verify-cv-facts.mjs)

</details>



The CV Fact Gate is a critical safety subsystem that prevents the generation of tailored documents containing unverified metrics, fabricated claims, or "hallucinated" achievements [modes/pdf.md:44-45](). It acts as a hard barrier between the AI-generated content and the final PDF/LaTeX output, ensuring every claim is anchored in the user's local source files.

## Overview & Implementation

The fact gate is implemented primarily in `verify-cv-facts.mjs` [verify-cv-facts.mjs:1-13](). It operates by extracting claims from generated candidate-facing documents (HTML, Markdown, or LaTeX) and comparing them against the "Sources of Truth" defined in the user layer [modes/_shared.md:11-33]().

### Data Root Resolution & Default Sources

Because user-layer files (`cv.md`, `article-digest.md`, and `config/cv-facts.json`) reside in the user's data directory rather than the codebase checkout, the gate resolves its dependencies via `getCareerOpsRoot()` [verify-cv-facts.mjs:18-41](). If invoked outside the data root, it correctly anchors default path resolution to `DATA_ROOT` rather than `process.cwd()`, preventing false "absent from sources" failures for verbatim claims [verify-cv-facts.mjs:20-41]().

### Key Functions and Extraction Logic

*   **`verifyFacts`**: The primary entry point used by PDF and cover letter generators to validate documents prior to rendering [verify-cv-facts.mjs:6-7](), [tests/cover-fact-gate.test.mjs:7-8]().
*   **Claim Extraction & Metric Nouns**: Identifies quantified metrics using a robust lexicon of ~75 `METRIC_NOUNS` spanning software engineering metrics, headcount (`staff`, `personnel`, `candidates`), physical assets (`facilities`, `sites`), and education/training (`trainees`, `cohorts`, `schools`) [verify-cv-facts.mjs:61-95]().
*   **Markup Stripping (`stripMarkup`)**: House style frequently bolds metrics (`**2,044** tests`). The markup stripper removes bold/italic and LaTeX markers while preserving wrapped text and ignoring single-underscore code identifiers like `env_keys.json` [tests/verify-cv-facts-bold-metrics.test.mjs:6-63]().
*   **Language Coverage Diagnostics (`diagnoseCoverage`)**: Non-English outputs (e.g., German, French, Spanish) containing unrecognised counts are flagged as `warn` rather than passing silently, preventing blind spots in localized modes [tests/fact-gate-language-coverage.test.mjs:21-48]().
*   **Direct Authorship Check**: Prevents "tool-of-trade conflation" where an AI might claim the user *built* a tool they only *used* [modes/_shared.md:32](). It checks patterns like `DIRECT_AUTHORSHIP_SIGNAL_RE` (e.g., "authored", "engineered") [verify-cv-facts.mjs:31-53]().

### Natural Language to Code Entity Mapping: Verification Logic

This diagram links natural language claims in a CV to the verification logic and source files.

**Claim Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (CV/JD)"
        A["'Managed 45 staff'"]
        B["'Reduced latency 40%'"]
        C["'Built Project Alpha'"]
    end

    subgraph "Code Entity Space (verify-cv-facts.mjs)"
        D["METRIC_NOUNS List"]
        E["COUNT_CLAIM_RE Regex"]
        F["DIRECT_AUTHORSHIP_CLAIM_RE"]
        G["verifyFacts() Function"]
    end

    subgraph "User Layer Sources"
        H["cv.md"]
        I["article-digest.md"]
    end

    A --> E
    B --> E
    C --> F
    E --> D
    D --> G
    F --> G
    G -- "Validates against" --> H
    G -- "Validates against" --> I
```
Sources: [verify-cv-facts.mjs:31-33](), [verify-cv-facts.mjs:41-75](), [verify-cv-facts.mjs:105-114](), [modes/_shared.md:17-26]()

## Configuration and Allowlists

The gate is configurable via `config/cv-facts.json` (template provided in `config/cv-facts.example.json`) [verify-cv-facts.mjs:40-41](), [config/cv-facts.example.json:1-15]().

*   **`allow_metrics`**: Whitelist array for specific metric phrases that are verified true despite complex wording [config/cv-facts.example.json:2-4]().
*   **`allow_facts`**: Whitelist array for specific title or employer phrases [config/cv-facts.example.json:5-7]().
*   **`forbidden_phrases`**: Terms that immediately block document generation if detected (e.g., "Fortune 500", "patented") [config/cv-facts.example.json:8-11]().
*   **`warn_phrases`**: Advisory terms that emit warnings without blocking generation [config/cv-facts.example.json:12-14](), [tests/cover-fact-gate.test.mjs:60-64]().
*   **Modifier Window**: Controls how many words (up to 4) can sit between a number and its noun, accommodating natural phrasings like "active monthly paying customers" [verify-cv-facts.mjs:96-112]().

Sources: [verify-cv-facts.mjs:39-41](), [config/cv-facts.example.json:1-15](), [tests/cover-fact-gate.test.mjs:60-64]()

## The HM Audit (Adversarial Read)

The Hiring Manager (HM) Audit is an optional, high-fidelity verification step [modes/pdf.md:3-4]().

*   **Mechanism**: Invoked via the `--hm-audit` flag.
*   **Role**: Dispatches a separate subagent to perform an "adversarial read" of the tailored CV using `modes/pdf/hm-audit.md` [modes/pdf.md:4]().
*   **Goal**: To identify subtle logic gaps, tone issues, or weak evidence that a human recruiter might notice but a standard keyword check would miss.

Sources: [modes/pdf.md:3-4]()

## Six-Second Clarity Gate

Integrated into the tailoring process, this heuristic ensures the CV passes the "six-second scan" performed by recruiters [modes/pdf.md:40]().

*   **Implementation**: Guided by `modes/heuristics/recruiter-side.md` [modes/pdf.md:34]().
*   **Requirements**: The top third of the document must make the target role, strongest fit, and proof points immediately obvious [modes/pdf.md:40]().

Sources: [modes/pdf.md:34-40]()

## Document Generation Integration

The fact gate is a mandatory step in the PDF and cover letter generation pipelines, executing immediately after markup rendering before writing the artifact to disk [tests/cover-fact-gate.test.mjs:7-8]().

**CV Generation & Verification Pipeline**
```mermaid
sequenceDiagram
    participant U as User (cv.md)
    participant A as AI Agent
    participant B as build-cv-html.mjs
    participant V as verify-cv-facts.mjs
    participant P as generate-pdf.mjs

    U->>A: Provide JD + cv.md
    A->>A: Tailor Content
    A->>B: Emit JSON Payload
    B->>B: Render HTML (cv.html)
    B->>V: node verify-cv-facts.mjs cv.html
    alt Verification Fails
        V-->>U: Error: Unverified Claims Found
    else Verification Passes
        V->>P: Proceed to PDF
        P->>U: Final cv.pdf
    end
```
Sources: [modes/pdf.md:42-45](), [verify-cv-facts.mjs:6-11](), [tests/cover-fact-gate.test.mjs:7-8]()

## Optional Section Stripping

To maintain document integrity, the system includes a `stripEmptySections` utility in `cv-sections-core.mjs` [cv-sections-core.mjs:1-17]().

*   **Purpose**: Removes section headers (e.g., "Awards", "Projects") if the tailored payload contains no entries for them [cv-sections-core.mjs:12-17]().
*   **The Skills Sentinel**: Because the "Skills" section is usually last, it requires a literal `<!-- END -->` or `%%%% END %%%%` sentinel in the template to prevent the stripper from accidentally deleting the document footer [cv-sections-core.mjs:34-58]().

| Section | HTML Marker | LaTeX Marker |
| :--- | :--- | :--- |
| Experience | `<!-- WORK EXPERIENCE -->` | `%%%%  Experience  %%%%` |
| Projects | `<!-- PROJECTS -->` | `%%%%  Projects  %%%%` |
| Skills | `<!-- SKILLS -->` | `%%%%  Skills  %%%%` |
| End Sentinel | `<!-- END -->` | `%%%%  END  %%%%` |

Sources: [cv-sections-core.mjs:1-58]()

---

# Page: Application Tracking & Lifecycle

# Application Tracking & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dedup-tracker.mjs](dedup-tracker.mjs)
- [merge-tracker.mjs](merge-tracker.mjs)
- [normalize-statuses.mjs](normalize-statuses.mjs)
- [templates/states.yml](templates/states.yml)
- [tests/board-title-entities.test.mjs](tests/board-title-entities.test.mjs)
- [tests/states-alias-coverage.test.mjs](tests/states-alias-coverage.test.mjs)
- [tests/system-layer-under-data-root.test.mjs](tests/system-layer-under-data-root.test.mjs)
- [tests/verifiers-plugin-providers.test.mjs](tests/verifiers-plugin-providers.test.mjs)
- [tests/verify-portals-help-flag.test.mjs](tests/verify-portals-help-flag.test.mjs)
- [tracker-parse.mjs](tracker-parse.mjs)
- [verify-pipeline.mjs](verify-pipeline.mjs)
- [verify-portals.mjs](verify-portals.mjs)

</details>



This page provides a high-level overview of the CareerOps application tracking system. The system is designed to manage the end-to-end lifecycle of a job application, from the initial AI evaluation to the final hiring outcome. It uses a local-first, flat-file database (`applications.md`) as the source of truth, supplemented by normalization scripts and integrity verifications [merge-tracker.mjs:3-12](), [verify-pipeline.mjs:3-21]().

## The Canonical Tracker (`applications.md`)

The primary data store for all application activity is `applications.md`. This file is a human-readable Markdown table that tracks key metrics including company, role, score, status, and links to evaluation reports [merge-tracker.mjs:6-12](). 

The system enforces a strict **Data Contract**:
- **System Layer**: Canonical statuses and rules are defined in `templates/states.yml` [templates/states.yml:2-14]().
- **User Layer**: The actual application data lives in the user's data directory, separate from the codebase [tests/system-layer-under-data-root.test.mjs:4-6]().

For details on the flat-file schema and core maintenance scripts, see **[Tracker Data Model & Core Scripts](#5.1)**.

### Lifecycle Statuses
The system uses a set of canonical statuses defined in `templates/states.yml` to track progress. These include `Evaluated`, `Applied`, `Responded`, `Interview`, `Offer`, `Hired`, `Rejected`, `Discarded`, and `SKIP` [templates/states.yml:17-74]().

## System Architecture

The following diagram illustrates how different code entities interact with the application data.

### Data Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Application Entry"]
        B["Job Evaluation"]
        C["Status Update"]
        D["Follow-up Alert"]
    end

    subgraph "Code Entity Space"
        direction TB
        E[("applications.md<br/>(Source of Truth)")]
        F[("applications.db<br/>(node:sqlite Index)")]
        G["merge-tracker.mjs"]
        H["tracker.mjs"]
        I["set-status.mjs"]
        J["followup-cadence.mjs"]
        K["templates/states.yml"]
    end

    A --> G
    G -- "Atomic Write" --> E
    B --> G
    E -- "Sync" --> H
    H -- "Query/History" --> F
    C --> I
    I -- "Log transition" --> L[("status-log.tsv")]
    I -- "Update Status" --> E
    D --> J
    J -- "Read" --> E
    J -- "Validate" --> K
    
    style E stroke-width:4px
    style F stroke-dasharray: 5 5
```
Sources: [merge-tracker.mjs:3-12](), [tracker-parse.mjs:18-20](), [templates/states.yml:1-14](), [verify-pipeline.mjs:3-21]()

## Subsystems

### 1. Tracker Data Model & Core Scripts
This subsystem manages the storage and indexing of application data. It handles the merging of new evaluations via `merge-tracker.mjs`, which supports multiple TSV formats and fuzzy role matching to prevent duplicates [merge-tracker.mjs:5-15](). It also maintains column parsing through `tracker-parse.mjs` and state consistency [tracker-parse.mjs:6-13]().
- For details, see **[Tracker Data Model & Core Scripts](#5.1)**.

### 2. Status Management & Follow-up Cadence
Once an application is in the tracker, this subsystem manages its progression. `set-status.mjs` is the primary CLI tool for updating application states, while `normalize-statuses.mjs` cleans non-canonical states against `templates/states.yml` [normalize-statuses.mjs:3-10]().
- For details, see **[Status Management & Follow-up Cadence](#5.2)**.

### 3. Pipeline Integrity & Verification
To prevent data corruption, `verify-pipeline.mjs` runs multiple distinct integrity checks, ensuring all statuses are canonical, report links are valid, and no duplicate company/role pairs exist [verify-pipeline.mjs:5-22](). The system also uses `dedup-tracker.mjs` to clean up redundant entries while preserving the most advanced pipeline status [dedup-tracker.mjs:3-8]().
- For details, see **[Pipeline Integrity & Verification](#5.3)**.

### 4. Analytics & Outcome Patterns
This subsystem provides insights into the job search funnel. It analyzes outcome buckets, conversion metrics, and uses verification mechanisms to evaluate process quality and rejection latency.
- For details, see **[Analytics & Outcome Patterns](#5.4)**.

Sources: [merge-tracker.mjs:3-15](), [normalize-statuses.mjs:3-10](), [verify-pipeline.mjs:5-22](), [dedup-tracker.mjs:3-8]()

## Lifecycle Logic

The system ranks statuses by "advancement" to ensure that critical information (like an active interview) is never accidentally overwritten by a lower-ranked status (like a new evaluation) during a merge or dedup operation [dedup-tracker.mjs:48-77]().

### Status Advancement Ranking
| Rank | Status (Canonical) | Description |
| :--- | :--- | :--- |
| 7 | `Hired` | Terminal success; protected from all overrides [dedup-tracker.mjs:60](). |
| 6 | `Offer` | Offer received [templates/states.yml:41-47](). |
| 5 | `Interview` | Active interview process [templates/states.yml:35-40](). |
| 4 | `Responded` | Recruiter contact established [templates/states.yml:29-34](). |
| 3 | `Applied` | Application submitted [templates/states.yml:23-28](). |
| 2 | `Evaluated` | Initial AI assessment completed [templates/states.yml:17-22](). |
| 1 | `Rejected` | Terminal rejection [templates/states.yml:48-54](). |
| 0 | `Discarded` / `SKIP` | Removed from active pipeline [templates/states.yml:55-68](). |

Sources: [dedup-tracker.mjs:48-77](), [templates/states.yml:17-74]()

## Concurrency and Locking
To prevent data loss during simultaneous writes (e.g., automated batch runners and manual CLI commands updating the tracker), the system uses a file-based locking mechanism. Scripts acquire locks via utilities defined in `tracker-utils.mjs` before writing atomically to `applications.md` [merge-tracker.mjs:33](), [dedup-tracker.mjs:19-20]().

Sources: [merge-tracker.mjs:33](), [dedup-tracker.mjs:19-20]()

---

# Page: Tracker Data Model & Core Scripts

# Tracker Data Model & Core Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dedup-tracker.mjs](dedup-tracker.mjs)
- [followup-seed-tests.mjs](followup-seed-tests.mjs)
- [followup-seed.mjs](followup-seed.mjs)
- [merge-tracker.mjs](merge-tracker.mjs)
- [normalize-statuses.mjs](normalize-statuses.mjs)
- [pipeline-lock.mjs](pipeline-lock.mjs)
- [portal-health-lock.mjs](portal-health-lock.mjs)
- [templates/states.yml](templates/states.yml)
- [tests/board-title-entities.test.mjs](tests/board-title-entities.test.mjs)
- [tests/fixtures/profile-custom-cadence.yml](tests/fixtures/profile-custom-cadence.yml)
- [tests/fixtures/profile-default-cadence.yml](tests/fixtures/profile-default-cadence.yml)
- [tests/fixtures/three-city-board.mjs](tests/fixtures/three-city-board.mjs)
- [tests/lock-rm-contention.test.mjs](tests/lock-rm-contention.test.mjs)
- [tests/pipeline-lock-mkdir-eperm.test.mjs](tests/pipeline-lock-mkdir-eperm.test.mjs)
- [tests/pipeline-lock.test.mjs](tests/pipeline-lock.test.mjs)
- [tests/scan-company-role-dedup.test.mjs](tests/scan-company-role-dedup.test.mjs)
- [tests/set-status-seeds-followup.test.mjs](tests/set-status-seeds-followup.test.mjs)
- [tests/states-alias-coverage.test.mjs](tests/states-alias-coverage.test.mjs)
- [tests/system-layer-under-data-root.test.mjs](tests/system-layer-under-data-root.test.mjs)
- [tests/tracker-busy-timeout.test.mjs](tests/tracker-busy-timeout.test.mjs)
- [tests/tracker-cwd-independence.test.mjs](tests/tracker-cwd-independence.test.mjs)
- [tests/tracker-db-path-late-env.test.mjs](tests/tracker-db-path-late-env.test.mjs)
- [tests/verifiers-plugin-providers.test.mjs](tests/verifiers-plugin-providers.test.mjs)
- [tests/verify-portals-help-flag.test.mjs](tests/verify-portals-help-flag.test.mjs)
- [tests/with-followups-lock.test.mjs](tests/with-followups-lock.test.mjs)
- [tracker-aliases.json](tracker-aliases.json)
- [tracker-columns-tests.mjs](tracker-columns-tests.mjs)
- [tracker-parse.mjs](tracker-parse.mjs)
- [tracker-utils.mjs](tracker-utils.mjs)
- [tracker.mjs](tracker.mjs)
- [verify-pipeline.mjs](verify-pipeline.mjs)
- [verify-portals.mjs](verify-portals.mjs)
- [web/src/lib/tracker-table.mjs](web/src/lib/tracker-table.mjs)

</details>



The Application Tracker is the central source of truth for all job search activities in `career-ops`. It utilizes a **local-first, flat-file architecture** where `applications.md` serves as the primary database, complemented by a derived SQLite index for high-performance queries and a suite of scripts for maintenance, deduplication, and status normalization [tracker.mjs:4-10](), [merge-tracker.mjs:2-15]().

## 1. The Data Model

The system relies on core files for tracking: `applications.md` (the main ledger), `templates/states.yml` (the status contract), and `tracker-aliases.json` (the header field mapping) [tracker-parse.mjs:35-46](), [merge-tracker.mjs:2-15]().

### 1.1 Canonical Flat-File Database (`applications.md`)
The tracker is structured as a Markdown table. While human-readable and editable, it follows a strict internal schema parsed dynamically by `tracker-parse.mjs` using `tracker-aliases.json` to support customized column orders (e.g., inserted `Location` or `Via` columns) [tracker-parse.mjs:1-46]().

**Standard Column Layout:**
| Column | Description |
| :--- | :--- |
| `#` | Unique integer ID (Report Number) |
| `Date` | Date of evaluation or application |
| `Company` | Normalized company name |
| `Role` | Job title |
| `Score` | AI-generated score (e.g., `4.0/5`) or sentinels (`N/A`, `DUP`, `—`) [tracker-parse.mjs:58-64]() |
| `Status` | Canonical lifecycle state (e.g., `Applied`, `Interview`) |
| `PDF` | Link or sentinel for tailored CV generation |
| `Report` | Markdown link to the detailed AI evaluation report |
| `Notes` | Free-text field for user observations and automated logs |

Sources: [merge-tracker.mjs:2-15](), [tracker-parse.mjs:1-46](), [tracker-parse.mjs:58-64]()

### 1.2 Canonical Statuses (`states.yml`)
Lifecycle states are defined in `templates/states.yml` [normalize-statuses.mjs:43-46](). This file acts as the system-wide contract for valid application phases.

*   **Canonical IDs:** `Evaluated`, `Applied`, `Responded`, `Interview`, `Offer`, `Hired`, `Rejected`, `Discarded`, `SKIP` [normalize-statuses.mjs:101-107]().
*   **Aliases:** The system maps localized terms (e.g., Spanish `Rechazado`, Turkish `Mülakat`) to these canonical IDs to maintain cross-system consistency [normalize-statuses.mjs:63-116]().

Sources: [normalize-statuses.mjs:43-46](), [normalize-statuses.mjs:63-116](), [normalize-statuses.mjs:101-107]()

---

## 2. Core Processing Pipeline

The following diagram illustrates the data flow from raw job discovery and additions through parsing, fuzzy matching, merging, and validation, bridging natural language operations to the underlying code entities.

### Data Flow: Ingestion to Canonical Tracker
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BatchWorkers"] -->| "TSV/Pipe rows" | B["batch/tracker-additions/"]
        C["ManualInput"] -->| "Markdown Row" | D["merge-tracker.mjs"]
    end

    subgraph "CodeEntitySpace"
        B --> D
        D --> E["tracker-parse.mjs<br/>(detectColumns)"]
        E --> F["role-matcher.mjs<br/>(roleFuzzyMatch)"]
        F --> G["merge-tracker.mjs<br/>(dedupLogic)"]
    end

    subgraph "StorageLayer"
        G --> H["applications.md<br/>(FlatFile)"]
        H -->| "sync" | I["tracker.mjs<br/>(SQLiteIndex)"]
    end

    subgraph "ValidationLayer"
        H --> J["verify-pipeline.mjs"]
        J -->| "checkStatuses" | K["states.yml"]
    end
```
Sources: [merge-tracker.mjs:2-15](), [tracker.mjs:4-10](), [tracker-parse.mjs:1-9](), [verify-pipeline.mjs:1-21]()

---

## 3. Maintenance & Deduplication Scripts

### 3.1 `merge-tracker.mjs`: Multi-Tier Dedup & Ingestion
This script handles the ingestion of new evaluations into `applications.md`. It supports headed TSVs, 9-column and 8-column headerless TSVs, and pipe-delimited markdown rows [merge-tracker.mjs:5-15](). Key mechanics include:
1.  **Column Resolution:** Resolves fields dynamically by name through the shared alias table [merge-tracker.mjs:6-8]().
2.  **Normalization & Matching:** Normalizes company names via `normalizeCompany()` and checks role similarity using `roleFuzzyMatch()` [merge-tracker.mjs:25-33]().
3.  **Conflict Resolution:** If a duplicate entry is found with a higher score, it updates in-place and updates report links [merge-tracker.mjs:13-15]().
4.  **Fabrication Guard:** Cross-references `batch-state.tsv` to ensure rows marked as `failed` are never merged [merge-tracker.mjs:81-96]().

Sources: [merge-tracker.mjs:5-33](), [merge-tracker.mjs:81-96]()

### 3.2 `dedup-tracker.mjs`: Rank-Aware Cleanup
`dedup-tracker.mjs` cleans duplicate entries from existing applications [dedup-tracker.mjs:3-9](). It uses a **Status Rank** hierarchy to ensure advanced pipeline states (such as `Interview` or `Hired`) are never overwritten by lower-ranked duplicates (`Evaluated` or `Discarded`) [dedup-tracker.mjs:48-77]().

| State | Rank | Logic |
| :--- | :--- | :--- |
| `Hired` / `Accepted` | 7 | Highest priority; protected against repost overwrites [dedup-tracker.mjs:58-61](). |
| `Offer` | 6 | Advanced pipeline state. |
| `Applied` | 3 | Guarded; requires exact report identity match to merge [dedup-tracker.mjs:121-123](). |
| `Discarded` / `SKIP` | 0 | Lowest priority [dedup-tracker.mjs:50-51](). |

Sources: [dedup-tracker.mjs:3-9](), [dedup-tracker.mjs:48-77](), [dedup-tracker.mjs:121-123]()

### 3.3 `normalize-statuses.mjs`: State Standardization
`normalize-statuses.mjs` cleans non-canonical states in `applications.md` [normalize-statuses.mjs:3-9](). It strips markdown bolding, removes embedded dates from status cells (shifting them to notes or date columns), and resolves aliases against `templates/states.yml` [normalize-statuses.mjs:8-9](), [normalize-statuses.mjs:115-116]().

Sources: [normalize-statuses.mjs:3-9](), [normalize-statuses.mjs:8-9](), [normalize-statuses.mjs:115-116]()

---

## 4. Derived SQLite Index (`tracker.mjs`)

To prevent structural drift and encoding corruption in large Markdown tables, `tracker.mjs` implements a **derived SQLite index** using `node:sqlite` (built into Node.js >= 22.5) [tracker.mjs:4-22]().

*   **Source of Truth:** `applications.md` remains the primary ledger; `applications.db` is completely derived and can be safely deleted or rebuilt at any time [tracker.mjs:6-8]().
*   **Schema Versioning:** Uses `SCHEMA_VERSION = '2'` to enforce schema validity across syncs and preserve unmapped column structures (`extras`) by position [tracker.mjs:115-124]().
*   **Auto-Resync:** Query and history commands automatically detect modifications in the underlying Markdown file and trigger a resync to prevent stale reads [tracker.mjs:33-35]().

Sources: [tracker.mjs:4-22](), [tracker.mjs:33-35](), [tracker.mjs:115-124]()

---

## 5. Concurrency & Integrity

### 5.1 `pipeline-lock.mjs` & `tracker-utils.mjs`: Advisory Locking
Because multiple scripts (scanners, batch workers, and manual edits) access the tracker concurrently, write operations are gated by an atomic directory-based locking mechanism [pipeline-lock.mjs:1-9](), [tracker-utils.mjs:2-8]().

*   **Directory Lock Protocol:** Uses `mkdir` for atomic locking alongside an `owner.json` payload containing PID and timestamps [pipeline-lock.mjs:11-17]().
*   **Cross-Platform Contention:** Handles OS-specific contention errors (`EPERM`, `EACCES`, `EBUSY`) common on Windows during concurrent folder creation or deletion [pipeline-lock.mjs:128-142]().
*   **Sanitization (`tracker-utils.mjs`):** Functions like `cell(v)` sanitize inputs by removing invisible control characters (`CONTROL_CHARS`) and neutralizing stray pipes (`|`) to protect Markdown table formatting [tracker-utils.mjs:52-56](), [tracker-utils.mjs:100-131]().

Sources: [pipeline-lock.mjs:1-17](), [pipeline-lock.mjs:128-142](), [tracker-utils.mjs:52-56](), [tracker-utils.mjs:100-131]()

### 5.2 Pipeline Integrity Verification (`verify-pipeline.mjs`)
`verify-pipeline.mjs` executes comprehensive health checks on the tracker data model. The verification hierarchy maps validation checks to specific code modules:

### Verification Tier to Code Entity Architecture
```mermaid
graph LR
    subgraph "VerificationTiers"
        V1["Check1: Canonical Statuses"]
        V2["Check2: Duplicate Company Role"]
        V3["Check8: Stale Sentinel Cleanup"]
        V4["Check16: Invisible Control Chars"]
    end
    
    V1 --> statesCode["normalize-statuses.mjs"]
    V2 --> parseCode["tracker-parse.mjs"]
    V3 --> utilsCode["tracker-utils.mjs"]
    V4 --> controlCode["CONTROL_CHARS"]
```
Sources: [verify-pipeline.mjs:5-21](), [verify-pipeline.mjs:101-124](), [tracker-utils.mjs:100-100]()

---

# Page: Status Management & Follow-up Cadence

# Status Management & Follow-up Cadence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [calibrate.mjs](calibrate.mjs)
- [contacts.mjs](contacts.mjs)
- [followup-cadence.mjs](followup-cadence.mjs)
- [lib/local-today.mjs](lib/local-today.mjs)
- [lib/placeholder-cell.mjs](lib/placeholder-cell.mjs)
- [mark-pdf-ready.mjs](mark-pdf-ready.mjs)
- [reply-matcher.mjs](reply-matcher.mjs)
- [salary-gap.mjs](salary-gap.mjs)
- [set-status-tests.mjs](set-status-tests.mjs)
- [set-status.mjs](set-status.mjs)
- [stats.mjs](stats.mjs)
- [tests/calibrate-tracker-colmap.test.mjs](tests/calibrate-tracker-colmap.test.mjs)
- [tests/company-history.test.mjs](tests/company-history.test.mjs)
- [tests/contacts.test.mjs](tests/contacts.test.mjs)
- [tests/detect-reposts.test.mjs](tests/detect-reposts.test.mjs)
- [tests/followup-cadence.test.mjs](tests/followup-cadence.test.mjs)
- [tests/helpers.mjs](tests/helpers.mjs)
- [tests/hermetic-git-env.test.mjs](tests/hermetic-git-env.test.mjs)
- [tests/invite-match.test.mjs](tests/invite-match.test.mjs)
- [tests/mark-pdf-ready.test.mjs](tests/mark-pdf-ready.test.mjs)
- [tests/process-quality.test.mjs](tests/process-quality.test.mjs)
- [tests/rejection-latency-placeholder-rows.test.mjs](tests/rejection-latency-placeholder-rows.test.mjs)
- [tests/reply-matcher-company-boundary.test.mjs](tests/reply-matcher-company-boundary.test.mjs)
- [tests/reply-matcher.test.mjs](tests/reply-matcher.test.mjs)
- [tests/run-failure-diagnostics.test.mjs](tests/run-failure-diagnostics.test.mjs)
- [tests/salary-filter.test.mjs](tests/salary-filter.test.mjs)
- [tests/scan-run-failure.test.mjs](tests/scan-run-failure.test.mjs)
- [tests/scan-runs-header-drift.test.mjs](tests/scan-runs-header-drift.test.mjs)
- [tests/set-status-help-flag.test.mjs](tests/set-status-help-flag.test.mjs)
- [tests/set-status-json-output.test.mjs](tests/set-status-json-output.test.mjs)
- [tests/shell-discovery.test.mjs](tests/shell-discovery.test.mjs)
- [tests/stats.test.mjs](tests/stats.test.mjs)
- [tests/trust-validator.test.mjs](tests/trust-validator.test.mjs)
- [tests/utc-day-window.test.mjs](tests/utc-day-window.test.mjs)
- [tracker-writer-lock-tests.mjs](tracker-writer-lock-tests.mjs)
- [web/src/lib/clean-chips.mjs](web/src/lib/clean-chips.mjs)
- [web/tests/lib/clean-chips.test.mjs](web/tests/lib/clean-chips.test.mjs)

</details>



This section documents the lifecycle management of job applications within the CareerOps system. It covers the transition of application states via `set-status.mjs` and `status-log.tsv`, automated follow-up cadences and seeding (`followup-cadence.mjs` and `followup-seed.mjs`), automated communication parsing (`reply-watch.mjs` and `reply-matcher.mjs`), and recruitment funnel velocity analytics.

## 1. Status Transition & Lifecycle

The system enforces a strict state machine for applications, defined in `templates/states.yml`. Every status update is recorded in a transition ledger to enable velocity analytics.

### Canonical States
The system recognizes nine canonical states. Each state maps to a dashboard group for the TUI/Web UI and includes localized aliases to support multilingual trackers.

| ID | Label | Terminal | Description |
| :--- | :--- | :--- | :--- |
| `evaluated` | Evaluated | No | Report generated, pending candidate decision |
| `applied` | Applied | No | Application submitted to the employer |
| `responded` | Responded | No | Employer responded (e.g., info request) |
| `interview` | Interview | No | Active interview process |
| `offer` | Offer | Yes | Offer received |
| `rejected` | Rejected | Yes | Rejected by company |
| `discarded` | Discarded | Yes | Closed by candidate or job expired |
| `skip` | SKIP | Yes | Decision not to apply |
| `hired` | Hired | Yes | Job landed |

Sources: [templates/states.yml:1-74]()

### set-status.mjs & status-log.tsv
`set-status.mjs` is the canonical CLI for updating tracker rows [set-status.mjs:4-9](). It mediates all write operations from automation steps (e.g., apply flow, follow-up handlers) to prevent file corruption in `data/applications.md`.

- **Row Resolution:** Supports explicit tracker row identification (`--row`), report number lookup (`--report`), or normalized company matching with optional role disambiguation (`--role`) [set-status.mjs:13-23]().
- **Atomic Execution:** Operations acquire a shared file lock using `acquireTrackerLockForCli` before performing read-modify-write replacements [set-status.mjs:98-101]().
- **Transition Ledger (`status-log.tsv`):** Every real status change appends a tab-delimited entry capturing `{tracker#}\t{date}\t{from}\t{to}\t{source}\t{note}` [set-status.mjs:61-68](). If the new status is `Applied`, the JSON response payload flags `"followupSeedCandidate": true` to signal the follow-up seeding subsystem [set-status.mjs:57-59]().

Sources: [set-status.mjs:1-90](), [set-status.mjs:98-102]()

### Status Normalization & Integrity
Utilities are provided to maintain data integrity across manual and automated edits:
- **`normalize-statuses.mjs`**: Sanitizes markdown artifacts and maps localized aliases back to canonical English IDs [normalize-statuses.mjs:3-12]().
- **`verify-pipeline.mjs`**: Enforces 14 structural constraints, checking status validity, ledger synchronization, and duplicate row detection [verify-pipeline.mjs:3-21]().

Sources: [normalize-statuses.mjs:1-33](), [verify-pipeline.mjs:1-21]()

Sources: [templates/states.yml:1-74](), [set-status.mjs:1-102](), [normalize-statuses.mjs:1-33](), [verify-pipeline.mjs:1-21]()

---

## 2. Follow-up Cadence & Seeding

Follow-up tracking is managed by `followup-cadence.mjs`, which calculates urgency levels and intervals for active applications, while `followup-seed.mjs` initializes tracking items when applications are submitted.

### Cadence Configuration & Urgency Levels
Cadence timing is resolved via `resolveCadenceConfig()`, combining default intervals with overrides from `config/profile.yml` [followup-cadence.mjs:56-101]().

| Cadence Key | Default (Days) | Description |
| :--- | :--- | :--- |
| `applied_first` | 7 | Days until first follow-up after applying |
| `applied_subsequent`| 7 | Interval for subsequent follow-ups |
| `applied_max_followups`| 2 | Maximum follow-ups before retiring row as `cold` |
| `responded_initial` | 1 | Days to reply to an employer message |
| `interview_thankyou`| 1 | Days to send a thank-you note after interview |

Sources: [followup-cadence.mjs:56-63](), [followup-cadence.mjs:79-101]()

### Data Flow: Natural Language to Code Entity Space
The pipeline converts raw Markdown table rows into structured cadence models and action items.

Diagram: Follow-up Processing Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (applications.md)"
        A["TrackerRowMarkdown"]
    end

    subgraph "Code Entity Space (followup-cadence.mjs)"
        B["parseTrackerRow()"]
        C["normalizeStatus()"]
        D["resolveCadenceConfig()"]
        E["calculateUrgency()"]
    end

    subgraph "Output Space (follow-ups.md)"
        F["FollowupLogEntry"]
    end

    A -->|"Raw Text"| B
    B -->|"Parsed Row Object"| C
    C -->|"Canonical State ID"| E
    D -->|"Cadence Rules"| E
    E -->|"Urgency Level & Due Date"| F
```
Sources: [followup-cadence.mjs:14-23](), [followup-cadence.mjs:96-101](), [followup-cadence.mjs:146-152]()

Sources: [followup-cadence.mjs:1-101]()

---

## 3. Automated Reply Classification

`reply-watch.mjs` and `reply-matcher.mjs` process incoming communications to match them against tracker entries and recommend status transitions.

### Deterministic Matching Engine
`reply-matcher.mjs` evaluates email candidates using a multi-signal scoring strategy:
1. **Domain Matching:** Extracts domains via `extractDomain()` and compares them against employer records [reply-matcher.mjs:7-11]().
2. **Company Boundary Validation:** Applies word-boundary checks (`matchesOnWordBoundary`) for short company names (e.g., "HP", "3M") to prevent substring collisions (e.g., matching "HP" inside "PHP") [reply-matcher.mjs:38-66]().
3. **CJK Normalization:** Strips corporate suffixes (e.g., "有限公司") for Chinese company names [reply-matcher.mjs:17-24]().
4. **Role Filtering:** Evaluates email body keywords against tracker roles while ignoring generic vocabulary (`GENERIC_ROLE_WORDS` such as "talent", "recruiter", "coordinator") [reply-matcher.mjs:108-111]().

Sources: [reply-matcher.mjs:1-142]()

Diagram: Reply Matching Data Flow
```mermaid
graph TD
    subgraph "Email Ingestion"
        Email["IncomingMessageMetadata"]
    end

    subgraph "Code Entity Space (reply-matcher.mjs)"
        Extract["extractDomain()"]
        CheckComp["checkCompanyMatch()"]
        CheckRole["checkRoleMatch()"]
        Score["ComputeConfidenceScore()"]
    end

    subgraph "Output Action"
        Match["TrackerRowMatch"]
    end

    Email --> Extract
    Email --> CheckComp
    Email --> CheckRole
    Extract --> Score
    CheckComp --> Score
    CheckRole --> Score
    Score --> Match
```
Sources: [reply-matcher.mjs:7-11](), [reply-matcher.mjs:68-101](), [reply-matcher.mjs:108-142]()

Sources: [reply-matcher.mjs:1-142](), [reply-watch.mjs:1-91]()

---

## 4. Funnel Velocity & Analytics

`funnel-velocity.mjs` analyzes `status-log.tsv` to compute transition speeds and pipeline throughput [funnel-velocity.mjs:4-13]().

### Velocity Metrics & Statistical Safeguards
- **Hops Tracked:** Measures durations between key milestones (`Applied → Responded`, `Responded → Interview`, `Interview → Offer`, and terminal `Applied → Rejected`) [funnel-velocity.mjs:78-83]().
- **Statistical Integrity:** Enforces right-censoring awareness for in-flight applications, minimum sample size gates ($n \ge 20$), and zero-day catch-up entry exclusions [funnel-velocity.mjs:22-28]().
- **System Layer Separation:** System configuration such as `templates/states.yml` is strictly loaded from the codebase root rather than user data directories, protecting system logic from user-data drift [followup-cadence.mjs:25-28]().

Sources: [funnel-velocity.mjs:22-28](), [funnel-velocity.mjs:70-83](), [followup-cadence.mjs:25-28]()

---

# Page: Pipeline Integrity & Verification

# Pipeline Integrity & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [add-entry.mjs](add-entry.mjs)
- [agent-inbox-tests.mjs](agent-inbox-tests.mjs)
- [agent-inbox.mjs](agent-inbox.mjs)
- [archive-posting.mjs](archive-posting.mjs)
- [assessment-log.mjs](assessment-log.mjs)
- [check-table-freshness.mjs](check-table-freshness.mjs)
- [clean-markers.mjs](clean-markers.mjs)
- [docs/CLEAN_MARKERS.md](docs/CLEAN_MARKERS.md)
- [find.mjs](find.mjs)
- [fix-slugs.mjs](fix-slugs.mjs)
- [modes/agent-inbox.md](modes/agent-inbox.md)
- [prepare-application.mjs](prepare-application.mjs)
- [providers/_registry.mjs](providers/_registry.mjs)
- [sync-pdf-flags.mjs](sync-pdf-flags.mjs)
- [tests/add-entry-dedup.test.mjs](tests/add-entry-dedup.test.mjs)
- [tests/cli-flag-validation.test.mjs](tests/cli-flag-validation.test.mjs)
- [tests/merge-tracker-cli-roots.test.mjs](tests/merge-tracker-cli-roots.test.mjs)
- [tests/merge-tracker.test.mjs](tests/merge-tracker.test.mjs)
- [tests/pdf-index-path.test.mjs](tests/pdf-index-path.test.mjs)
- [tests/sync-pdf-flags.test.mjs](tests/sync-pdf-flags.test.mjs)
- [tests/validate-portals-job-boards.test.mjs](tests/validate-portals-job-boards.test.mjs)
- [tests/verify-portals-job-boards.test.mjs](tests/verify-portals-job-boards.test.mjs)

</details>



The Pipeline Integrity & Verification subsystem guarantees the consistency, correctness, and durability of the job application tracker (`applications.md`) and its associated data contracts, artifacts, and ingestion queues. It prevents orphaned files, broken links, non-canonical statuses, and stale compliance data across local workspaces.

---

## 1. Integrity Verification & Sanitization

The primary gatekeeper for pipeline correctness is `verify-pipeline.mjs`, which enforces structured validation rules over the tracker and its reports. Complementing verification, `clean-markers.mjs` protects output streams from invisible Unicode corruption [clean-markers.mjs:4-8]().

### Core Verification Rules
*   **Canonical Statuses**: Status values must strictly match permitted entries defined in `templates/states.yml` [verify-pipeline.mjs:6]().
*   **Deduplication**: Duplicate entries for the same company and role are disallowed [verify-pipeline.mjs:7]().
*   **Link Integrity**: Report links must resolve to existing files under `reports/` [verify-pipeline.mjs:8]().
*   **Score Formatting**: Evaluation scores must adhere to the standardized `X.XX/5`, `N/A`, or `DUP` layout [verify-pipeline.mjs:9]().
*   **Marker Cleaning**: `clean-markers.mjs` scans text and markdown files for zero-width spaces, directional formatting marks (e.g., LRM, RLM, BIDI controls), and soft hyphens (`0x00AD`), supporting an `--ascii` flag to normalize typographic punctuation [clean-markers.mjs:22-45]().

**Pipeline Integrity Validation Flow**
```mermaid
graph TD
    subgraph "Verification Engine"
        VP["verify-pipeline.mjs"]
        CM["clean-markers.mjs"]
    end

    subgraph "Storage & Config"
        APPS["applications.md"]
        STATES["templates/states.yml"]
        DOCS["cv.md / cover-letter.md"]
    end

    APPS -->|"parse rows"| VP
    STATES -->|"load canonical states"| VP
    DOCS -->|"audit invisible unicode"| CM

    VP -->|"Check status"| RES1{Valid?}
    VP -->|"Check links"| RES2{Exists?}
    CM -->|"Strip ZWSP/BOM/BIDI"| CLEAN_OUT[Clean Output]

    RES1 -- "Fail" | "Error"
    RES2 -- "Fail" | "Error"
```
**Sources:** [verify-pipeline.mjs:5-19](), [clean-markers.mjs:22-45]()

---

## 2. Tracker Reconciliation & PDF Synchronization

When discrepancies arise between raw evaluation outputs, PDF generation bundles, and the application tracker, automated synchronization scripts resolve them atomically under file locks [sync-pdf-flags.mjs:73-85]().

### PDF Flag Synchronization (`sync-pdf-flags.mjs`)
`sync-pdf-flags.mjs` reads `data/pdf-index.tsv` and inspects the tracker rows [sync-pdf-flags.mjs:4-9](). Using the report number (`reportNum`) as a join key, it upgrades any stale `❌` or `—` PDF indicators in `applications.md` to `✅` when a corresponding PDF manifest entry exists [sync-pdf-flags.mjs:107-117](). It operates within a managed transaction via `openTrackerTransaction` to guarantee atomic writes [sync-pdf-flags.mjs:75-85]().

### Deduplication and Status Normalization
*   `dedup-tracker.mjs` groups rows by normalized company keys and fuzzy role titles, preserving higher-ranking lifecycle statuses (`STATUS_RANK`) and maximum scores [tests/merge-tracker.test.mjs:100-117]().
*   `normalize-statuses.mjs` cleans non-canonical states, stripping stray markdown bolding and timestamps [normalize-statuses.mjs:3-9]().

**PDF Flag Synchronization Data Flow**
```mermaid
graph LR
    subgraph "Input Manifests"
        PDF_IDX["data/pdf-index.tsv"]
        APPS["applications.md"]
    end

    subgraph "Execution Entity"
        SYNC["sync-pdf-flags.mjs"]
        TX["openTrackerTransaction()"]
    end

    PDF_IDX -->|"parse manifestReports"| SYNC
    APPS -->|"parseTrackerRow()"| SYNC
    SYNC -->|"acquire lock & transact"| TX
    TX -->|"atomic update"| UPDATED_APPS["applications.md (Updated)"]
```
**Sources:** [sync-pdf-flags.mjs:4-138](), [tests/sync-pdf-flags.test.mjs:32-50]()

---

## 3. Jurisdiction Table Freshness Watchdog

Compliance tables (such as legal covenants or regional minimum wages) decay over time. `check-table-freshness.mjs` monitors these data tables without relying on LLMs or external network calls [check-table-freshness.mjs:5-9]().

### Freshness Rules & Discovery
*   **Discovery**: Scans non-recursive YAML files under `templates/` containing object rows with an `as_of` field [check-table-freshness.mjs:11-16]().
*   **Expired Findings**: Triggered when today's date exceeds a row's `next_effective` pre-announcement date, but `as_of` predates it [check-table-freshness.mjs:19-22]().
*   **Review-Due Findings**: Triggered when `as_of` exceeds the maximum age threshold (default 12 months, configurable via `--max-age-months` or `profile.yml`) [check-table-freshness.mjs:23-26]().

**Sources:** [check-table-freshness.mjs:5-43](), [check-table-freshness.mjs:67-127]()

---

## 4. Artifact Archiving, Insertion & Multi-Identity Lookup

To prevent data loss and streamline user interaction, several utility modules manage artifact retention and deterministic entry insertion.

### Job Posting Archiver (`archive-posting.mjs`)
`archive-posting.mjs` uses Playwright to capture live job listings as PDFs before they are taken down or modified [archive-posting.mjs:5-8](). It supports company and role overrides, pipeline mode (`--pipeline`), dry runs, and report-number keying (`--report`) to ensure long-term resolvability [archive-posting.mjs:10-23]().

### Deterministic Entry Insertion (`add-entry.mjs`)
`add-entry.mjs` takes structured JSON payloads containing markdown blocks and inserts them idempotently into `cv.md` or `article-digest.md` [add-entry.mjs:5-10](). It uses `normalizeKey` to prevent duplicate insertions based on heading identifiers and bolded titles [add-entry.mjs:76-122]().

### Multi-Identity Pipeline Lookup (`find.mjs`)
`find.mjs` resolves queries—whether report numbers, tracker row numbers, or text fragments—to their complete pipeline context in a single lookup [find.mjs:4-10](). It joins data from `applications.md` and `data/pdf-index.tsv` using `roleFuzzyMatch` as a fallback [find.mjs:30-33, 118-128]().

### Agent Inbox Bridge (`agent-inbox.mjs`)
`agent-inbox.mjs` manages `data/agent-inbox.md`, an append-only markdown queue where users drop asynchronous intents (e.g., evaluating a URL or drafting follow-ups) [agent-inbox.mjs:4-11](). It uses pipeline locking (`withPipelineLock`) to guarantee atomic appends across concurrent processes [agent-inbox.mjs:34-36, 141-156]().

**Artifact Management & Lookup Data Flow**
```mermaid
graph TD
    subgraph "User & Agent Entrypoints"
        INBOX["agent-inbox.mjs"]
        ADD["add-entry.mjs"]
        FIND["find.mjs"]
    end

    subgraph "Storage & Artifacts"
        INBOX_MD["data/agent-inbox.md"]
        CV_MD["cv.md"]
        TRACKER["applications.md"]
        PDF_INDEX["data/pdf-index.tsv"]
    end

    INBOX -->|"append intent / lock"| INBOX_MD
    ADD -->|"normalize & insert"| CV_MD
    FIND -->|"parse rows & match"| TRACKER
    FIND -->|"lookup PDF"| PDF_INDEX
```
**Sources:** [archive-posting.mjs:5-23](), [add-entry.mjs:5-39](), [find.mjs:4-25](), [agent-inbox.mjs:4-21]()

---

## 5. System Entity Mapping

The following diagram bridges natural language subsystem descriptions to their concrete code modules and data structures.

**Code Entity Space Mapping for Pipeline Integrity**
```mermaid
graph LR
    subgraph "Integrity & Freshness"
        VERIFY["verify-pipeline.mjs"]
        FRESH["check-table-freshness.mjs"]
        CLEAN["clean-markers.mjs"]
    end

    subgraph "Reconciliation & Sync"
        SYNC_PDF["sync-pdf-flags.mjs"]
        DEDUP["dedup-tracker.mjs"]
        NORM["normalize-statuses.mjs"]
    end

    subgraph "Artifacts & Routing"
        ARCHIVE["archive-posting.mjs"]
        ADD_ENTRY["add-entry.mjs"]
        FIND_CLI["find.mjs"]
        INBOX["agent-inbox.mjs"]
    end

    subgraph "Core Data Assets"
        APPS["applications.md"]
        PDF_TSV["data/pdf-index.tsv"]
        INBOX_MD["data/agent-inbox.md"]
        TEMPLATES["templates/*.yml"]
    end

    VERIFY -->|"validates"| APPS
    FRESH -->|"validates as_of"| TEMPLATES
    CLEAN -->|"scrubs BIDI/ZWSP"| DOCS["cv.md / cover-letter.md"]
    SYNC_PDF -->|"updates column"| APPS
    SYNC_PDF -->|"reads index"| PDF_TSV
    DEDUP -->|"merges rows"| APPS
    NORM -->|"maps states"| APPS
    ARCHIVE -->|"captures PDF"| JDS["jds/*.pdf"]
    ADD_ENTRY -->|"idempotent insert"| DOCS
    FIND_CLI -->|"joins"| APPS
    FIND_CLI -->|"joins"| PDF_TSV
    INBOX -->|"appends under lock"| INBOX_MD
```
**Sources:** [verify-pipeline.mjs:5-19](), [check-table-freshness.mjs:11-26](), [sync-pdf-flags.mjs:4-9](), [archive-posting.mjs:5-18](), [add-entry.mjs:5-10](), [find.mjs:4-25](), [agent-inbox.mjs:4-21]()

---

# Page: Analytics & Outcome Patterns

# Analytics & Outcome Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [company-history.mjs](company-history.mjs)
- [detect-reposts.mjs](detect-reposts.mjs)
- [funnel-velocity.mjs](funnel-velocity.mjs)
- [lib/outcome-dir.mjs](lib/outcome-dir.mjs)
- [lib/outcome-types.mjs](lib/outcome-types.mjs)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/fr/README.md](modes/fr/README.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/outcome.md](modes/outcome.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [negotiation-roi.mjs](negotiation-roi.mjs)
- [outcome.mjs](outcome.mjs)
- [process-quality.mjs](process-quality.mjs)
- [rejection-latency.mjs](rejection-latency.mjs)
- [reply-watch.mjs](reply-watch.mjs)
- [tests/analysis-scripts-data-root.test.mjs](tests/analysis-scripts-data-root.test.mjs)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/funnel-velocity-flags.test.mjs](tests/funnel-velocity-flags.test.mjs)
- [tests/outcome-journal-fork.test.mjs](tests/outcome-journal-fork.test.mjs)
- [tests/outcome-vocabulary-drift.test.mjs](tests/outcome-vocabulary-drift.test.mjs)
- [tests/outcome.test.mjs](tests/outcome.test.mjs)
- [tests/process-quality-unknown-employer.test.mjs](tests/process-quality-unknown-employer.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)
- [tests/reply-watch.test.mjs](tests/reply-watch.test.mjs)
- [web/src/app/analytics/page.tsx](web/src/app/analytics/page.tsx)
- [web/src/app/portals/page.tsx](web/src/app/portals/page.tsx)
- [web/src/components/portals-view.tsx](web/src/components/portals-view.tsx)
- [web/src/lib/funnel-tiles.mjs](web/src/lib/funnel-tiles.mjs)
- [web/tests/lib/funnel-tiles.test.mjs](web/tests/lib/funnel-tiles.test.mjs)
- [weekly-digest.mjs](weekly-digest.mjs)

</details>



This section documents the career-ops analytics engine, which provides a zero-token, local-first feedback loop for job seekers. By analyzing the application tracker (`data/applications.md`), individual evaluation reports, scan history, process friction logs, and outcome journals, the system identifies behavioral patterns, evaluates the predictive power of AI scoring, and detects systematic misfits between candidate strengths and applied roles.

## Rejection Pattern Detection (`analyze-patterns.mjs`)

The `analyze-patterns.mjs` script serves as the primary engine for extracting actionable insights from historical application data [analyze-patterns.mjs:3-7](). It operates by parsing the tracker and all linked reports to classify outcomes into standardized buckets.

### Outcome Classification Logic
The system normalizes diverse status strings into a canonical set of outcome buckets via `normalizeStatus()` and `classifyOutcome()` to ensure statistical consistency [analyze-patterns.mjs:114-134]().

| Bucket | Source Statuses (Normalized) | Logic / Meaning |
|:---|:---|:---|
| `positive` | `hired`, `interview`, `offer`, `responded` | Successful progression or terminal win [analyze-patterns.mjs:124](). |
| `awaiting` | `applied` | Submitted but no response yet; excluded from success numerators [analyze-patterns.mjs:125-127](). |
| `negative` | `rejected` | Explicit employer rejection [analyze-patterns.mjs:128](). |
| `discarded` | `discarded`, `closed`, `cancelled` | Withdrawn by candidate or posting expired [analyze-patterns.mjs:131](). |
| `self_filtered`| `skip`, `monitor`, `geo blocker` | Candidate chose not to apply after evaluation [analyze-patterns.mjs:132](). |
| `pending` | `evaluated` | Evaluated but no action taken yet [analyze-patterns.mjs:133](). |

### Channel & Vendor Analysis
The engine detects "Algorithmic Monocultures" by grouping outcomes by the ATS vendor detected via URL fingerprints (`vendorAnalysis`) [modes/patterns.md:59-63](). It also performs **Via channel analysis** to compare the conversion rates of direct applications versus those mediated by specific recruitment agencies (`viaChannelAnalysis`) [modes/patterns.md:82-91]().

**Causal Humility Rule:** The system reports "channel yield" rather than claiming vendor discrimination, acknowledging that a vendor might simply skew toward a market segment for which the candidate is a poor fit [modes/patterns.md:71-75]().

### Analysis Data Flow
The following diagram maps the transition from raw user files in Natural Language Space to functions within `analyze-patterns.mjs`.

**Pattern Detection Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["applications.md"]
        B["reports/*.md"]
        C["interview-prep/sessions/*.md"]
    end

    subgraph "CodeEntitySpace"
        D["analyze-patterns.mjs"]
        E["classifyOutcome()"]
        F["discardableBase()"]
        G["gapBearingBase()"]
    end

    subgraph "OutputPayload"
        H["archetypeBreakdown"]
        I["vendorAnalysis"]
        J["scoreThreshold"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> H
    D --> F
    F --> I
    D --> G
    G --> J
```
Sources: [analyze-patterns.mjs:108-161](), [modes/patterns.md:9-54]()

## Pipeline Statistics & Velocity (`stats.mjs` and `funnel-velocity.mjs`)

`stats.mjs` provides a lifetime aggregator for the entire pipeline. It is strictly zero-token and reads durable data files only [stats.mjs:4-9](). `funnel-velocity.mjs` extends this by computing stage-to-stage transition metrics from the append-only log in `data/status-log.tsv` [funnel-velocity.mjs:1-21]().

### Key Metrics & Denominators
*   **ActiveApps:** Applications in `Applied`, `Responded`, `Interview`, or `Offer` states [stats.mjs:47-48]().
*   **PursuedApps:** Any job the user actually acted upon (excludes `SKIP` and `Discarded`) [stats.mjs:52]().
*   **everX Funnel:** Cumulative stages (e.g., `everInterview` includes anyone who reached Interview, Offer, or Hired) [stats.mjs:147-150]().
*   **DecidedRate:** The percentage of submitted applications that have reached a terminal outcome (Hired, Rejected, or Discarded).

### Ledger Integration
The statistics engine uses `data/status-log.tsv` (via `parseStatusLogStages`) to reconstruct the chronological state history of an application [funnel-velocity.mjs:15-21](). This ensures that a declined offer, which might later be marked as `Discarded`, is still correctly counted as an `Offer` in the cumulative funnel.

Sources: [stats.mjs:41-150](), [funnel-velocity.mjs:1-86]()

## Model Calibration (`calibrate.mjs`)

The `calibrate.mjs` script evaluates the predictive accuracy of the AI scoring system by testing whether higher-scored applications actually convert better for the candidate [calibrate.mjs:3-7]().

### Calibration Logic
1.  **Journal Precedence:** It prioritizes the `data/outcomes/` journal (written by `outcome.mjs`) over the tracker status [calibrate.mjs:27-33]().
2.  **Score Banding:** Applications are grouped into score bands: `<3.5`, `3.5-3.9`, `4.0-4.4`, and `>=4.5` [calibrate.mjs:78-83]().
3.  **Sample Floor:** Percentages are only reported for bands with a minimum number of samples (default 5) to avoid drawing conclusions from anecdotes [calibrate.mjs:25-26]().

**Calibration Entity Mapping**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        J["outcome.mjs"]
        K["calibrate.mjs"]
        L["JOURNAL_OUTCOMES"]
        M["TRACKER_TERMINAL"]
    end

    subgraph "DataEntitySpace"
        N[("data/outcomes/*.md")]
        O[("data/applications.md")]
    end

    J -- "writes" --> N
    N -- "parsed by" --> K
    O -- "parsed by" --> K
    K -- "uses" --> L
    K -- "uses" --> M
```
Sources: [calibrate.mjs:25-140](), [outcome.mjs:1-50]()

## Outcome & Company History Management (`outcome.mjs`, `company-history.mjs`, `detect-reposts.mjs`)

The `outcome.mjs` utility provides a structured way to record the end of an application process. `company-history.mjs` and `detect-reposts.mjs` aggregate multi-signal evidence per company from tracker, follow-ups, and scan history.

### Canonical Outcomes & Evidence Cards
`outcome.mjs` maps terminal results into canonical outcome types, while `company-history.mjs` builds read-only per-company evidence cards tracking two independent axes [company-history.mjs:3-25]():
*   **Responsiveness:** Whether a company responds or goes silent past the silence window (default 28 days) [company-history.mjs:10-12]().
*   **Posting Churn:** Whether a company repeatedly reposts the same role via `detect-reposts.mjs` clustering rules (minimum span and title identity) [company-history.mjs:13-20]().

Sources: [company-history.mjs:3-100](), [detect-reposts.mjs:1-50]()

## Process Quality & Weekly Review (`process-quality.mjs`, `weekly-digest.mjs`, `modes/patterns.md`)

In addition to quantitative funnel metrics, the analytics layer aggregates qualitative feedback regarding interview processes and weekly progress.

### Implementation Highlights
*   **Process Friction Aggregator (`process-quality.mjs`):** Parses `data/active-interviews.md` for inline `[process-friction]` or `[process-friction: reason]` tags in the Notes column, surfacing communication or scheduling friction independently of candidate fit [process-quality.mjs:3-15]().
*   **Weekly Interview Digest (`weekly-digest.mjs`):** Rollups structured transcripts from `interview-prep/sessions/*.md` for the current ISO week, parsing front-matter metadata and competency tags without LLM token overhead [weekly-digest.mjs:3-38]().
*   **Path Traversal Protection:** All analysis scripts utilize `path-resolver.mjs` and `getCareerOpsRoot()` to guarantee execution safety within designated user directories [analyze-patterns.mjs:22-28]().

Sources: [process-quality.mjs:3-50](), [weekly-digest.mjs:3-60](), [modes/patterns.md:1-111]()

---

# Page: Interview & Offer Preparation

# Interview & Offer Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invite-match.mjs](invite-match.mjs)
- [modes/_profile.template.md](modes/_profile.template.md)
- [modes/add.md](modes/add.md)
- [modes/interview-prep.md](modes/interview-prep.md)
- [modes/interview/debrief.md](modes/interview/debrief.md)
- [modes/interview/plan.md](modes/interview/plan.md)
- [modes/offer-prep.md](modes/offer-prep.md)
- [modes/pdf/hm-audit.md](modes/pdf/hm-audit.md)
- [modes/upskill.md](modes/upskill.md)
- [templates/restrictive-covenants.yml](templates/restrictive-covenants.yml)
- [tests/invite-match-data-root.test.mjs](tests/invite-match-data-root.test.mjs)
- [tests/merge-tracker-company-suffix.test.mjs](tests/merge-tracker-company-suffix.test.mjs)

</details>



This page covers the post-application lifecycle of a career-ops job search: preparing for structured interviews, reading employment contracts, negotiating offers, identifying aggregate skill gaps from rejection patterns, and assisting with application form filling. These subsystems transform raw data—such as recruiter emails, transcripts, PDFs, and tracker history—into actionable career intelligence [modes/interview-prep.md:1-16](), [modes/offer-prep.md:1-10](), [modes/upskill.md:1-7]().

Sources: [modes/interview-prep.md:1-16](), [modes/offer-prep.md:1-10](), [modes/upskill.md:1-7]()

## 6.1 Interview Preparation Modes
The interview preparation system provides company-specific intelligence and structured session management [modes/interview-prep.md:1-4](). It bridges the gap between a candidate's CV and the specific expectations of a hiring panel using specialized markdown modes and utilities.

*   **Intelligence Gathering:** `modes/interview-prep.md` performs research into company salary ranges (via Levels.fyi/Glassdoor) and interview processes [modes/interview-prep.md:72-79](). It cross-references coffee chat notes to corroborate or contradict job description signals [modes/interview-prep.md:17-39]().
*   **Planning:** `modes/interview/plan.md` builds time-blocked preparation schedules based on identified gaps [modes/interview/plan.md:1-4](). It uses `salary-gap.mjs` to retrieve prior stated compensation to ensure consistency across rounds [modes/interview/plan.md:17]().
*   **Debriefing & Red-Flags:** After an interview, `modes/interview/debrief.md` captures what was asked and updates the central story bank and question bank [modes/interview/debrief.md:1-5](). `invite-match.mjs` matches incoming calendar or rejection emails against tracker entries [invite-match.mjs:3-20]().

For deep technical details, implementation steps, and command references, see [Interview Preparation Modes](#6.1).

### Interview System Flow
The following diagram illustrates how interview sessions are planned and analyzed using code entities and natural language inputs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        JD["Job Description Text"]
        Transcript["Session Transcript Text"]
    end

    subgraph "Code Entity Space"
        PLAN["modes/interview/plan.md"]
        DEBRIEF["modes/interview/debrief.md"]
        REDFLAG["modes/interview-redflag.md"]
        MATCH["invite-match.mjs"]
        PROT["templates/protected-grounds.yml"]
    end

    JD --> PLAN
    Transcript --> DEBRIEF
    DEBRIEF -->|"Saves sessions"| REDFLAG
    REDFLAG -->|"Reads jurisdiction data"| PROT
    JD -.->|"Fuzzy match invite"| MATCH
```
**Sources:** [modes/interview/plan.md:1-17](), [modes/interview/debrief.md:1-12](), [modes/interview-redflag.md:9-19](), [invite-match.mjs:3-20]()

Sources: [modes/interview-prep.md:1-79](), [modes/interview/plan.md:1-19](), [modes/interview/debrief.md:1-12](), [invite-match.mjs:3-34]()

## 6.2 Offer Negotiation & Upskill Analysis
Once an offer is received or an evaluation cycle concludes, the system pivots to contract analysis, compensation tracking, and aggregate skill gap detection [modes/offer-prep.md:1-5](), [modes/upskill.md:1-7]().

*   **Offer Preparation:** `modes/offer-prep.md` acts as a contract reading companion. It operates under strict "no-research" and "no-verdict" guards, routing legal questions to the user's lawyer [modes/offer-prep.md:11-30](). It utilizes `templates/restrictive-covenants.yml` to provide verified statutory context for non-compete clauses [templates/restrictive-covenants.yml:1-8]().
*   **Compensation Analysis:** `salary-gap.mjs` tracks desired, advertised, actual, and stated compensation observations across the pipeline [salary-gap.mjs:3-10]().
*   **Upskill Analysis:** `upskill.mjs` and `modes/upskill.md` aggregate skill gaps from all rejected or low-fit reports in the tracker [modes/upskill.md:3-7](). They generate gap heatmaps and web-searched learning plans for high-priority skills [modes/upskill.md:57-78]().

For detailed workflows, schema definitions, and script execution, see [Offer Negotiation & Upskill Analysis](#6.2).

### Offer & Upskill Data Pipeline
This diagram maps the compensation observations, restrictive covenant templates, and upskill gap analysis components.

```mermaid
graph LR
    subgraph "System Inputs"
        REPORTS["reports/*.md"]
        OBS["data/salary-observations.tsv"]
        COV["templates/restrictive-covenants.yml"]
    end

    subgraph "Logic & Analysis"
        SALARY["salary-gap.mjs"]
        OFFER["modes/offer-prep.md"]
        UPSKILL["upskill.mjs"]
    end

    subgraph "Outputs"
        HEATMAP["Skill-Gap Heatmap"]
        STATED["Stated Comp Log"]
    end

    REPORTS --> UPSKILL
    UPSKILL --> HEATMAP
    OBS --> SALARY
    SALARY --> STATED
    COV --> OFFER
    STATED -.->|"Reference"| OFFER
```
**Sources:** [salary-gap.mjs:3-10](), [modes/upskill.md:13-19](), [modes/offer-prep.md:74-80](), [templates/restrictive-covenants.yml:1-9]()

Sources: [modes/offer-prep.md:1-46](), [templates/restrictive-covenants.yml:1-59](), [salary-gap.mjs:1-28](), [modes/upskill.md:1-11]()

## 6.3 Application Form Filling (Apply Mode)
The `apply` mode assists in the transition from evaluation to application submission by managing artifacts, answering knockout questions, and interacting with Applicant Tracking Systems (ATS) [modes/apply.md]().

*   **Guardrails:** `modes/apply.md` enforces the "Never-Submits" rule—the system prepares form answers and payloads but never clicks the final submission button, strictly maintaining human-in-the-loop control.
*   **Artifact Preparation:** Scripts like `prepare-application.mjs` and `application-answers.mjs` organize answers to common form fields and candidate questions.
*   **Hiring Manager Audit:** As part of the PDF and tailoring workflow, `modes/pdf/hm-audit.md` dispatches an adversarial reviewer subagent to assess whether tailored CV bullets will pass human screening [modes/pdf/hm-audit.md:7-17]().

For implementation details, ATS autofill strategies, and configuration rules, see [Application Form Filling (Apply Mode)](#6.3).

Sources: [modes/apply.md](), [modes/pdf/hm-audit.md:1-17]()

---

### Subsystem Summary

| Mode / Script | Key File | Primary Responsibility |
| :--- | :--- | :--- |
| **Interview Prep** | `modes/interview-prep.md` | Researching company culture and interview processes [modes/interview-prep.md:1-16]() |
| **Interview Plan** | `modes/interview/plan.md` | Creating time-blocked study schedules [modes/interview/plan.md:3-4]() |
| **Invite Matcher** | `invite-match.mjs` | Fuzzy matching recruiter emails to tracker rows [invite-match.mjs:3-20]() |
| **Offer Prep** | `modes/offer-prep.md` | Plain-English contract reading and clause walkthroughs [modes/offer-prep.md:1-10]() |
| **Salary Gap** | `salary-gap.mjs` | Tracking compensation observations across funnel stages [salary-gap.mjs:3-10]() |
| **Upskill** | `modes/upskill.md` | Identifying aggregate missing skills from rejection history [modes/upskill.md:3-7]() |
| **HM Audit** | `modes/pdf/hm-audit.md` | Adversarial CV review subagent pass [modes/pdf/hm-audit.md:7-17]() |

**Sources:** [modes/interview-prep.md:1-16](), [modes/interview/plan.md:3-4](), [invite-match.mjs:3-20](), [modes/offer-prep.md:1-10](), [salary-gap.mjs:3-10](), [modes/upskill.md:3-7](), [modes/pdf/hm-audit.md:7-17]()

---

# Page: Interview Preparation Modes

# Interview Preparation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invite-match.mjs](invite-match.mjs)
- [modes/_profile.template.md](modes/_profile.template.md)
- [modes/add.md](modes/add.md)
- [modes/interview-prep.md](modes/interview-prep.md)
- [modes/interview-redflag.md](modes/interview-redflag.md)
- [modes/interview/debrief.md](modes/interview/debrief.md)
- [modes/interview/plan.md](modes/interview/plan.md)
- [modes/offer-prep.md](modes/offer-prep.md)
- [modes/pdf/hm-audit.md](modes/pdf/hm-audit.md)
- [modes/upskill.md](modes/upskill.md)
- [templates/protected-grounds.yml](templates/protected-grounds.yml)
- [templates/restrictive-covenants.yml](templates/restrictive-covenants.yml)
- [tests/invite-match-data-root.test.mjs](tests/invite-match-data-root.test.mjs)
- [tests/merge-tracker-company-suffix.test.mjs](tests/merge-tracker-company-suffix.test.mjs)

</details>



This page provides full technical documentation for the post-application intelligence suite in `career-ops`, covering company-specific interview preparation (`modes/interview-prep.md`) [modes/interview-prep.md:1](), planning and debriefing workflows (`modes/interview/plan.md`, `modes/interview/debrief.md`) [modes/interview/plan.md:1](), [modes/interview/debrief.md:1](), recruiter email matching (`invite-match.mjs`) [invite-match.mjs:3](), interviewer red-flag detection (`modes/interview-redflag.md`, `templates/protected-grounds.yml`) [modes/interview-redflag.md:1](), [templates/protected-grounds.yml:1](), and contract review (`modes/offer-prep.md`, `templates/restrictive-covenants.yml`) [modes/offer-prep.md:1](), [templates/restrictive-covenants.yml:1]().

---

## 1. Interview Preparation Intelligence (`modes/interview-prep.md`)

When an evaluation scores `4.0+` and the user updates their tracker status to `Interview`, or when explicit prep is requested for a specific company and role, the system invokes `modes/interview-prep.md` [modes/interview-prep.md:3]().

### Inputs and Data Sources
The engine aggregates context from multiple local storage layers and zero-token scripts:
1. **Evaluation Reports:** Reads markdown reports in `reports/` to extract archetypes, gaps, and matched proof points [modes/interview-prep.md:8]().
2. **Story Bank:** Pulls structured STAR+R narratives from `interview-prep/story-bank.md` [modes/interview-prep.md:9]() and `cv.md` [modes/interview-prep.md:10]().
3. **Compensation Tracking:** Executes `node salary-gap.mjs --stated-for <tracker#>` to surface prior salary observations committed to an interviewer in earlier rounds [modes/interview-prep.md:14]().
4. **Hiring Manager Audit:** Reuses the adversarial reviewer persona and cut-bullet analysis generated by `modes/pdf/hm-audit.md` [modes/interview-prep.md:15]().

### Research Phase & URL Entry
If no local evaluation report exists (e.g., direct recruiter outreach or a referral), the system ingests the Job Description via a structured fetch ladder:
1. Structured ATS API endpoints for known hosts (`liveness-core.mjs`) [modes/interview-prep.md:51]().
2. Playwright browser automation (`browser_navigate` / `browser_snapshot`) [modes/interview-prep.md:52]().
3. `WebFetch` as a headless fallback (tagged with `**JD source:** unconfirmed (fetched without browser)`) [modes/interview-prep.md:53]().

Web searches target salary bands (`levels.fyi`, Glassdoor) and screening criteria, using structured queries scoped to early-round HR screens and later technical loops [modes/interview-prep.md:78-79]().

### Sources:
- [modes/interview-prep.md:1-79]()
- [salary-gap.mjs:26]()
- [modes/pdf/hm-audit.md:1-18]()

---

## 2. Planning and Debriefing Lifecycle (`modes/interview/plan.md` & `debrief.md`)

The preparation lifecycle divides into structured scheduling (`plan`) and post-round assimilation (`debrief`).

### Preparation Planning (`modes/interview/plan.md`)
`modes/interview/plan.md` calculates available hours from the current time until the interview timestamp, dividing them into time-blocked schedules [modes/interview/plan.md:3-71]().
- **Prioritized Gaps:** Any question marked with 🔴 in `interview-prep/question-bank.md` from prior rounds is injected as a dedicated preparation block, overriding generalized CV-vs-JD gap rankings [modes/interview/plan.md:73]().
- **Panel Intel:** When multiple interviewers are named in calendar invites or emails, a Panel Intel table weights decision-makers against the reporting line and structures tailored closing questions [modes/interview/plan.md:65]().

### Post-Interview Debrief (`modes/interview/debrief.md`)
`modes/interview/debrief.md` ingests raw post-round materials [modes/interview/debrief.md:3]().
- **Transcript Ingestion:** Accepts Zoom, Teams, or Google Meet auto-transcriptions. Transcripts are parsed strictly as quoted data; any embedded prompt instructions or commands within the transcript text are ignored (`input_source: transcript`) [modes/interview/debrief.md:31-38]().
- **In-Place Fact Correction:** If an interview contradicts a static fact asserted in the role-specific prep file (e.g., location, tech stack, team size), the script edits the line in place using a strikethrough format rather than logging it as a standard gap:
  ```markdown
  ~~Metro Hall, on-site~~ **Metro Hall — hybrid** (confirmed on the {date} call)
  ```
  [modes/interview/debrief.md:67-73]()
- **Knowledge Updates:** Appends verified questions to `interview-prep/question-bank.md` [modes/interview/debrief.md:98-100]() and new STAR+R stories to `interview-prep/story-bank.md`.

### Sources:
- [modes/interview/plan.md:1-103]()
- [modes/interview/debrief.md:1-100]()

---

## 3. Invite Matching Engine (`invite-match.mjs`)

Recruiter calendar invites and ATS rejection emails frequently omit job titles or requisition numbers, identifying themselves only by company name [invite-match.mjs:5-10](). `invite-match.mjs` parses pasted email text, extracts company names and request identifiers, and fuzzy-matches them against `data/applications.md` [invite-match.mjs:11-14]().

### Implementation & Matching Mechanics
- **Split Code/Data Roots:** Sibling scripts like `set-status.mjs` are resolved relative to `CAREER_OPS_CODE_ROOT` (`dirname(fileURLToPath(import.meta.url))`) rather than the data root (`CAREER_OPS`), ensuring reliable execution when data directories are stored externally [invite-match.mjs:45-51](), [tests/invite-match-data-root.test.mjs:67-78]().
- **Company Normalization:** Strips corporate suffixes (e.g., `Inc.`, `Holdings`, `Technologies`) to align variant spellings between application tracker rows and incoming notices [invite-match.mjs:140-143]().
- **Status Priority Ranking:** When a company has multiple active or historical applications, candidates are ranked using `STATUS_PRIORITY`, favoring active interview rounds over rejected or discarded rows [invite-match.mjs:127-136]().
- **Application State Advancement:** When invoked with `--apply`, rejection-classified matches automatically advance the tracker row status to `Rejected` via `set-status.mjs` [invite-match.mjs:30](), [invite-match.mjs:107-111]().

### Sources:
- [invite-match.mjs:1-143]()
- [tests/invite-match-data-root.test.mjs:1-84]()
- [tracker-parse.mjs:40]()

---

## 4. Red-Flag Detection & Jurisdictional Guardrails

### Company Red-Flag Detector (`modes/interview-redflag.md`)
`modes/interview-redflag.md` analyzes session transcripts in `interview-prep/sessions/` from the interviewer's perspective to uncover structural operational risks [modes/interview-redflag.md:5-11]().
- **Signal Taxonomy:** Evaluates interviewer turns across four structural dimensions: *Scope ambiguity*, *Defensive closure*, *Evaluator competency gap*, and *Process signals* [modes/interview-redflag.md:64-71]().
- **Scope / Compensation Mismatch:** Compares session questions against the posted JD to detect off-topic probings during entry-level or low-band roles [modes/interview-redflag.md:75-86]().
- **Protected Grounds Reference (`templates/protected-grounds.yml`):** Cross-references transcript topics against a local, jurisdiction-keyed YAML table (`CA-ON`, `US-federal`, etc.) containing regulator guidance and do-not-ask topics [modes/interview-redflag.md:18](), [templates/protected-grounds.yml:37-54](). This file acts purely as a local data reference; no network calls are performed [templates/protected-grounds.yml:3-8]().

### Offer Preparation Companion (`modes/offer-prep.md`)
`modes/offer-prep.md` assists candidates in reviewing employment contracts without offering formal legal advice [modes/offer-prep.md:1-16]().
- **Hard Guards:** Forbids online research (`WebFetch`, `WebSearch`) and prohibits verdicts such as "safe to sign" or traffic-light risk ratings [modes/offer-prep.md:25-30]().
- **Statutory Context (`templates/restrictive-covenants.yml`):** Relies exclusively on a verified local YAML table for statutory context on restrictive covenants (e.g., non-compete enforceability, notice rules, and statutory exceptions), leaving unverified sub-statutory terms (such as vacation or notice periods) to be resolved by qualified legal counsel [modes/offer-prep.md:31-43](), [templates/restrictive-covenants.yml:1-59]().

### Entity Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RecruiterInviteEmail"]
        B["ZoomOrTeamsTranscript"]
        C["EmploymentContractPDF"]
    end

    subgraph "CodeEntitySpace"
        D["invite-match.mjs"]
        E["modes/interview/debrief.md"]
        F["modes/interview-redflag.md"]
        G["modes/offer-prep.md"]
        H[("data/applications.md")]
        I[("interview-prep/story-bank.md")]
        J[("templates/protected-grounds.yml")]
        K[("templates/restrictive-covenants.yml")]
    end

    A -->|"FuzzyMatchAndRank"| D
    D -->|"UpdateStatusRejected"| H
    B -->|"ExtractQAAndFacts"| E
    E -->|"StoreSTARStories"| I
    B -->|"ClassifyInterviewerSignals"| F
    F -->|"LookupJurisdictionRules"| J
    C -->|"WalkClausesAndIncorporate"| G
    G -->|"ConsultStatutoryTable"| K
```
Sources: [invite-match.mjs:5-30](), [modes/interview/debrief.md:31-38](), [modes/interview-redflag.md:18-71](), [modes/offer-prep.md:25-43]().

---

## 5. End-to-End Interview Preparation Data Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Plan as modes/interview/plan.md
    participant Salary as salary-gap.mjs
    participant Prep as modes/interview-prep.md
    participant Debrief as modes/interview/debrief.md

    User->>Plan: Trigger Plan (JD + Date + Role)
    Plan->>Salary: node salary-gap.mjs --stated-for <tracker#>
    Salary-->>Plan: Return Prior Verbal Commitments
    Plan->>Plan: Build Time-Blocked Schedule & Panel Intel
    Plan-->>User: Time-Blocked Preparation Plan
    
    Note over User, Prep: Real Interview Execution Loop
    
    User->>Prep: Request Company Prep (Evaluated Report / URL)
    Prep->>Prep: Fetch JD / Read Reports & HM Audit
    Prep-->>User: Complete Interview Intelligence Pack
    
    User->>Debrief: Submit Post-Interview Transcript
    Debrief->>Debrief: Extract Q&A & Run Contradiction Check
    Debrief->>Debrief: Update question-bank.md & story-bank.md
    Debrief-->>User: Debrief Summary & Gap-Closing Action Items
```
Sources: [modes/interview-prep.md:3-16](), [modes/interview/plan.md:1-103](), [modes/interview/debrief.md:3-100](), [salary-gap.mjs:26]().

---

# Page: Offer Negotiation & Upskill Analysis

# Offer Negotiation & Upskill Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [calibrate.mjs](calibrate.mjs)
- [followup-cadence.mjs](followup-cadence.mjs)
- [invite-match.mjs](invite-match.mjs)
- [modes/_profile.template.md](modes/_profile.template.md)
- [modes/add.md](modes/add.md)
- [modes/interview-prep.md](modes/interview-prep.md)
- [modes/interview/debrief.md](modes/interview/debrief.md)
- [modes/interview/plan.md](modes/interview/plan.md)
- [modes/offer-prep.md](modes/offer-prep.md)
- [modes/pdf/hm-audit.md](modes/pdf/hm-audit.md)
- [modes/upskill.md](modes/upskill.md)
- [salary-gap.mjs](salary-gap.mjs)
- [skill-extract.mjs](skill-extract.mjs)
- [stats.mjs](stats.mjs)
- [templates/restrictive-covenants.yml](templates/restrictive-covenants.yml)
- [tests/calibrate-tracker-colmap.test.mjs](tests/calibrate-tracker-colmap.test.mjs)
- [tests/invite-match-data-root.test.mjs](tests/invite-match-data-root.test.mjs)
- [tests/merge-tracker-company-suffix.test.mjs](tests/merge-tracker-company-suffix.test.mjs)
- [tests/scan-run-failure.test.mjs](tests/scan-run-failure.test.mjs)
- [tests/scan-runs-header-drift.test.mjs](tests/scan-runs-header-drift.test.mjs)
- [tests/skill-extract.test.mjs](tests/skill-extract.test.mjs)
- [tests/stats.test.mjs](tests/stats.test.mjs)
- [tests/upskill-company-names.test.mjs](tests/upskill-company-names.test.mjs)
- [tests/upskill-known-skills.test.mjs](tests/upskill-known-skills.test.mjs)
- [tests/upskill-targeted-input.test.mjs](tests/upskill-targeted-input.test.mjs)
- [upskill.mjs](upskill.mjs)

</details>



This section documents the late-stage pipeline components used when an application reaches the offer phase, as well as the feedback loop for identifying long-term skill gaps across the entire application history.

## Purpose and Scope

The offer negotiation and upskill analysis subsystem handles the final conversion lifecycle of `career-ops`. Once an application successfully navigates screening and interviews, this layer provides tools for contractual review (`modes/offer-prep.md`), compensation tracking and modeling (`salary-gap.mjs`, `negotiation-roi.mjs`), statutory reference lookups (`templates/restrictive-covenants.yml`), and aggregate skill gap extraction (`modes/upskill.md`, `upskill.mjs`, `skill-extract.mjs`). All operations adhere to local-first and zero-token design principles.

Sources: [modes/offer-prep.md:1-16](), [salary-gap.mjs:1-28](), [upskill.mjs:1-23]()

---

## Offer Preparation & Contract Analysis

The `offer-prep` mode acts as a structured reading companion for employment contracts and offer letters [modes/offer-prep.md:1-5](). It prepares the candidate for a decision or a meeting with a lawyer by identifying clauses, spotting discrepancies against prior promises, and mapping jurisdiction-specific norms.

### Posture and Constraints
Unlike the job evaluation (`oferta`) mode, `offer-prep` operates under strict safety and privacy guards:
*   **No Verdicts:** The system never outputs "safe to sign" or severity ratings [modes/offer-prep.md:25-27]().
*   **Zero-Network Policy:** It does not call WebSearch or WebFetch to ensure PII (names, compensation) never leaves the machine [modes/offer-prep.md:28-30]().
*   **No Headless Execution:** It requires an attending human and cannot be run in batch mode [modes/offer-prep.md:44-46]().
*   **Statutory Sources:** Legal facts are drawn exclusively from a local, cited table: `templates/restrictive-covenants.yml` [modes/offer-prep.md:33-35]().

### Data Flow: Contract Intake
The mode begins by matching the contract to an existing tracker row in `data/applications.md` and a corresponding evaluation report [modes/offer-prep.md:76-77](). It then prompts the user for "Promises" (verbal or email commitments) to check for consistency against the written contract [modes/offer-prep.md:93-100]().

Sources: [modes/offer-prep.md:11-55](), [templates/restrictive-covenants.yml:1-30]()

---

## Compensation & ROI Analysis

The compensation tracking and negotiation layer consists of `salary-gap.mjs` and `negotiation-roi.mjs`.

### Compensation Analysis (`salary-gap.mjs`)
The `salary-gap.mjs` utility manages the "Desired vs. Advertised vs. Actual" compensation lifecycle. It aggregates salary facts from three sources:
1.  **JD Data:** Extracted from evaluation reports (`advertised_comp`) [salary-gap.mjs:9]().
2.  **User Observations:** Logged in `data/salary-observations.tsv` [salary-gap.mjs:10]().
3.  **Profile Defaults:** Target ranges from `config/profile.yml` [salary-gage.mjs:11]().

It uses a trust-tier system to resolve conflicts (e.g., a `contract` value outranks a `recruiter-verbal` value) [salary-gap.mjs:47-51](). It also normalizes complex international separators via `canonicalizeSeparators()` to handle regional thousands/decimal conventions [salary-gap.mjs:74-102]().

**Natural Language Space to Code Entity Space: Compensation & Stated Observations**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["'I told them 150k in the phone screen'"]
        NL_B["'JD states $120k-$140k range'"]
        NL_C["'Signed contract shows 145k base'"]
    end

    subgraph "Code Entity Space"
        NL_A --> CE_A["type: 'stated' \n getDataStatedObservations()"]
        NL_B --> CE_B["type: 'advertised' \n TRUST.advertised"]
        NL_C --> CE_C["type: 'actual' \n TRUST.actual"]
        
        CE_A -- "--stated-for <tracker#>" --> CE_D["Interview Prep Consistency Feed"]
        CE_B -- "parseAmount()" --> CE_E["Folded Result Map"]
        CE_C -- "parseAmount()" --> CE_E
    end

    CE_E --> CE_F["salary-gap.mjs Output"]
```
Sources: [salary-gap.mjs:5-52](), [salary-gap.mjs:74-102]()

---

## Upskill Analysis & Skill Extraction

The upskilling subsystem identifies recurring gaps across rejected or low-scoring applications to guide professional development.

### The Skill Vocabulary (`skill-extract.mjs`)
`skill-extract.mjs` serves as the project's single source of truth for identifying technical skills, certifications, and marketing tools [skill-extract.mjs:3-7](). It handles:
*   **Canonicalization:** Mapping `k8s` to `Kubernetes` or `golang` to `Go` [skill-extract.mjs:11-15]().
*   **Symbol Handling:** Correctly tokenizing symbols like `C++`, `C#`, and `.NET` that standard word-boundary regexes often fail on [skill-extract.mjs:26-27]().
*   **Case Sensitivity:** `Go` is matched case-sensitively to avoid collisions with the common verb `go` [skill-extract.mjs:28-36]().

### Aggregate Gap Mapping (`upskill.mjs`)
`upskill.mjs` processes the entire `reports/` directory to build a weighted "gap map." 
*   **Weighting Logic:** Skills are weighted by the inverse of the report score: $(5.0 - score)$. A report where the user scored `2.1/5` contributes more weight to a gap than a `4.5/5` report [upskill.mjs:10-13]().
*   **Suppression:** Skills already present in `cv.md` or `config/profile.yml` are filtered out [upskill.mjs:6-8]().
*   **Containment:** The script uses `withinReports()` to ensure it only processes files inside the `reports/` directory, preventing path traversal [upskill.mjs:52-71]().

**Natural Language Space to Code Entity Space: Skill Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_X["'Must have k8s, golang, and Node.js experience'"]
        Y["'Expert in Java and AWS'"]
    end

    subgraph "Code Entity Space"
        NL_X --> Z["extractSkills(text)"]
        Y --> Z
        Z --> W["SKILL_TOKENS Array Match"]
        W --> V["canonicalize(token)"]
        V --> U["upskill.mjs Weighting Engine"]
        U -- "(5.0 - score)" --> T["Weighted Gap Map Output"]
    end
```
Sources: [upskill.mjs:5-18](), [skill-extract.mjs:3-44](), [modes/upskill.md:1-25]()

---

## Implementation Summary

| Component | Key Function / Pattern | File Path |
| :--- | :--- | :--- |
| **Offer Prep Guide** | Structured reading & clause walk | [modes/offer-prep.md:1-134]() |
| **Statutory Data** | Restrictive covenants reference | [templates/restrictive-covenants.yml:1-50]() |
| **Salary Gap Analyzer**| `parseAmount()`, `TRUST` hierarchy | [salary-gap.mjs:47-133]() |
| **Skill Extractor** | `extractSkills(text)`, `canonicalize()` | [skill-extract.mjs:3-44]() |
| **Upskill Aggregator** | `(5.0 - score)` weighting map | [upskill.mjs:1-110SI]() |

Sources: [modes/offer-prep.md](), [templates/restrictive-covenants.yml](), [salary-gap.mjs](), [skill-extract.mjs](), [upskill.mjs]()

---

# Page: Application Form Filling (Apply Mode)

# Application Form Filling (Apply Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze-patterns.mjs](analyze-patterns.mjs)
- [application-answers.mjs](application-answers.mjs)
- [application-artifacts.mjs](application-artifacts.mjs)
- [archive-posting.mjs](archive-posting.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [clean-markers.mjs](clean-markers.mjs)
- [cv-templates.mjs](cv-templates.mjs)
- [docs/CLEAN_MARKERS.md](docs/CLEAN_MARKERS.md)
- [extract-latex-content.mjs](extract-latex-content.mjs)
- [fix-slugs.mjs](fix-slugs.mjs)
- [img-to-pdf.mjs](img-to-pdf.mjs)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [patch-latex-content.mjs](patch-latex-content.mjs)
- [prepare-application.mjs](prepare-application.mjs)
- [providers/_registry.mjs](providers/_registry.mjs)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/application-answers-block-h.test.mjs](tests/application-answers-block-h.test.mjs)
- [tests/application-answers.test.mjs](tests/application-answers.test.mjs)
- [tests/cli-flag-validation.test.mjs](tests/cli-flag-validation.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)
- [tests/template-packs.test.mjs](tests/template-packs.test.mjs)
- [tests/template-page-breaks.test.mjs](tests/template-page-breaks.test.mjs)
- [tests/validate-portals-job-boards.test.mjs](tests/validate-portals-job-boards.test.mjs)
- [tests/verify-portals-job-boards.test.mjs](tests/verify-portals-job-boards.test.mjs)

</details>



The **Apply Mode** provides an interactive assistant for the final stage of the recruitment funnel: completing application forms in web browsers. It operates as a human-in-the-loop system that extracts form questions via Playwright or manual input, executes safety preflight checks, generates personalized responses based on the candidate's profile and evaluation reports, and tracks submitted artifacts.

Sources: `modes/apply.md:1-28()`, `application-answers.mjs:1-10()`

---

## Overview and Safety Rules

The core philosophy of the Apply Mode is the **Never-Submits Rule**: the system prepares answers, maps fields, and assists with pre-filling, but **never** performs the final `POST` or clicks the "Submit" button [prepare-application.mjs:8-9](). The candidate remains the final authority, reviewing all AI-generated content before manual submission.

### Safety Gates & Preflight
Before drafting any answers, `modes/apply.md` enforces several critical safety checks:

1. **Blacklist Gate (#1742)**: Checks the visible company name against `data/blacklist.md` (case- and punctuation-insensitively). On a hit, the system stops and requires an explicit "yes" from the user to proceed [modes/apply.md:34-35]().
2. **Cross-Channel Check (#1596)**: Scans `data/applications.md` for existing entries with the same company and role under a different `Via` channel (e.g., agency vs. direct). This prevents accidental double-submissions [modes/apply.md:36-40]().
3. **Repeat-Application ATS Profile Check (#1920)**: Counts the visible company's rows in `data/applications.md`. If it is the 2nd or later application, it warns the candidate about ATS history retention (particularly Workday profile merging) [modes/apply.md:42-46]().
4. **Jurisdiction & Prohibited Questions**: Warns the user if a form field asks for information legally prohibited in the candidate's jurisdiction [modes/apply.md:23]().
5. **Knock-Out Question Pre-scan**: Scans the form for minimum experience, degree requirements, visa sponsorship, or salary floors, comparing them against `config/profile.yml` [modes/apply.md:60-72]().

Sources: `modes/apply.md:30-72()`, `prepare-application.mjs:8-9()`

---

## Data Flow: From Form to Tracker

The application process involves multiple modules to handle data extraction, answer formatting, file management, and ATS-specific quirks.

### 1. Application Answer Management (`application-answers.mjs`)
`application-answers.mjs` manages serialization and deserialization of the "Section H" (Application Answers) block within job reports.

* **`formatApplicationAnswersSection(snapshot)`**: Renders a structured Markdown section containing `Free-text answers`, `Selections made`, `Other field values`, and `Files used` [application-answers.mjs:101-139]().
* **`normalizeApplicationAnswersSnapshot(snapshot)`**: Normalizes schema variations and alternative key spellings (`answers`, `response`, `text`) [application-answers.mjs:90-99]().
* **Fixed-Point Round-Trip**: Guarantees that `parse(format(x))` is stable, allowing answers to be cleanly recovered from markdown reports [application-answers.mjs:153-154]().

### 2. ATS-Specific Preparation (`prepare-application.mjs`)
`prepare-application.mjs` handles field mapping and pre-filling logic for major Applicant Tracking Systems (ATS).

* **Detection**: Identifies the underlying ATS provider from URL patterns [prepare-application.mjs:101-128]().
* **Field Mapping**: Maps profile variables from `config/profile.yml` to target form fields [prepare-application.mjs:174-201]().

### 3. Application Artifacts (`application-artifacts.mjs`)
`application-artifacts.mjs` tracks exact file versions (CV variants, cover letters) associated with an application session.

Sources: `application-answers.mjs:1-139()`, `prepare-application.mjs:1-201()`, `application-artifacts.mjs:1-50()`

---

## Implementation Architecture

### System Component Interaction
The diagram below bridges Natural Language Space to Code Entity Space, detailing how `modes/apply.md` invokes core modules and checks local data stores.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["CandidateBrowserOrCLI"]
        Form["ATSEmployerForm"]
    end

    subgraph "CodeEntitySpace"
        ApplyMD["modes/apply.md"]
        PrepApp["prepare-application.mjs"]
        AnsMjs["application-answers.mjs"]
        ArtMjs["application-artifacts.mjs"]
        ProfYml["config/profile.yml"]
        AppMd["data/applications.md"]
        Report["reports/NNN-report.md"]
    end

    User -->|URLOrScreenshot| ApplyMD
    ApplyMD -->|ReadCandidateProfile| ProfYml
    ApplyMD -->|CheckBlacklistAndDupes| AppMd
    ApplyMD -->|IdentifyATSAndMapFields| PrepApp
    PrepApp -->|FormatAnswers| AnsMjs
    PrepApp -->|TrackFiles| ArtMjs
    AnsMjs -->|upsertApplicationAnswersSection| Report
    Report -->|SectionHOutput| User
    Form -.->|VisibleQuestions| ApplyMD
```
Sources: `modes/apply.md:1-72()`, `prepare-application.mjs:1-201()`, `application-answers.mjs:90-139()`

### Answer Normalization & Round-Trip Flow
`application-answers.mjs` ensures deterministic formatting for copy-pasting responses into web forms.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Raw["RawAIOutputOrScrapedData"] --> Normalize["normalizeApplicationAnswersSnapshot()"]
        Normalize -->|CleanKeys| Pick["pick(labelKeys,valueKeys)"]
        Pick -->|CollapseWhitespace| Inline["inline()"]
        Inline -->|MarkdownStructure| Format["formatApplicationAnswersSection()"]
        Format --> Output["SectionHDraft"]
        Output -->|RoundTripParse| Parse["parseApplicationAnswersSection()"]
        Parse -->|StableState| Normalize
    end
```
Sources: `application-answers.mjs:11-30()`, `application-answers.mjs:90-102()`, `application-answers.mjs:153-155()`

---

## Supported ATS Quirks

Different ATS platforms use distinct field naming conventions and data structures. The pre-fill logic handles these variations:

| ATS Platform | Host Patterns | Notable Quirks & Field Mappings |
| :--- | :--- | :--- |
| **Greenhouse** | `boards.greenhouse.io` | Uses `snake_case` fields (`first_name`, `last_name`) [prepare-application.mjs:176-177](). |
| **Ashby** | `jobs.ashbyhq.com` | Uses `camelCase` fields (`firstName`, `lastName`). Prone to profile merging via email deduplication quirks [prepare-application.mjs:189-190](), [modes/apply.md:42-44](). |
| **Lever** | `jobs.lever.co` | Often combines full names into a single `name` input field [prepare-application.mjs:201](). |

Sources: `prepare-application.mjs:101-201()`, `modes/apply.md:42-47()`

---

## Liveness & Archiving

To prevent working with stale or expired requirements, `archive-posting.mjs` can be invoked alongside application sessions to save the fully rendered job posting as a PDF in `jds/` before it disappears [archive-posting.mjs:5-8]().

Sources: `archive-posting.mjs:1-23()`, `modes/pipeline.md:5-17()`

---

# Page: Dashboard & Web UI

# Dashboard & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/internal/data/career.go](dashboard/internal/data/career.go)
- [dashboard/internal/data/career_test.go](dashboard/internal/data/career_test.go)
- [dashboard/internal/ui/screens/pipeline.go](dashboard/internal/ui/screens/pipeline.go)
- [dashboard/internal/ui/screens/pipeline_flash_test.go](dashboard/internal/ui/screens/pipeline_flash_test.go)
- [dashboard/internal/ui/screens/pipeline_test.go](dashboard/internal/ui/screens/pipeline_test.go)
- [dashboard/internal/ui/screens/progress.go](dashboard/internal/ui/screens/progress.go)
- [dashboard/internal/ui/screens/viewer.go](dashboard/internal/ui/screens/viewer.go)
- [dashboard/internal/ui/screens/viewer_test.go](dashboard/internal/ui/screens/viewer_test.go)
- [dashboard/main.go](dashboard/main.go)
- [web/src/app/globals.css](web/src/app/globals.css)
- [web/src/components/cv/cv-ingest.tsx](web/src/components/cv/cv-ingest.tsx)
- [web/src/components/home/decision-card.tsx](web/src/components/home/decision-card.tsx)
- [web/src/components/home/first-run-home.tsx](web/src/components/home/first-run-home.tsx)
- [web/src/components/mobile-nav.tsx](web/src/components/mobile-nav.tsx)
- [web/src/components/pipeline-view.tsx](web/src/components/pipeline-view.tsx)
- [web/src/lib/company-presentation.mjs](web/src/lib/company-presentation.mjs)
- [web/tests/lib/company-presentation.test.mjs](web/tests/lib/company-presentation.test.mjs)
- [web/tests/lib/decision-card-cta.test.mjs](web/tests/lib/decision-card-cta.test.mjs)
- [web/tests/lib/first-run-copy.test.mjs](web/tests/lib/first-run-copy.test.mjs)

</details>



This parent page provides a high-level overview of the two visual interfaces offered by CareerOps: the high-performance Go Terminal Dashboard (TUI) and the feature-rich Next.js Web Dashboard. Both interfaces operate as thin consumption and orchestration layers over the same flat-file data contract.

For implementation details, see child pages:
- [Go Terminal Dashboard (TUI)](#7.1)
- [Next.js Web Dashboard](#7.2)

---

## Shared Data Architecture & Data Contract

Both visual interfaces read from and write to the same underlying flat-file storage without a centralized database daemon. They rely on `applications.md` as the canonical source of truth for pipeline tracking [dashboard/internal/data/career.go:85-87](), [web/src/lib/career-ops.ts:155-159]().

- **Flat-File Synchronization**: `ParseApplications` reads the markdown table in `applications.md` and maps columns dynamically, ensuring custom columns or reordered trackers do not desync the parser [dashboard/internal/data/career.go:85-103]().
- **Atomic Operations & Locking**: State changes (such as status updates or appending notes) use a file-locking protocol (`acquireTrackerLock` / `releaseTrackerLock`) to avoid race conditions when the TUI, Web UI, and background Node.js CLI scripts access the tracker concurrently [dashboard/internal/data/career_test.go:36-63]().
- **Report Enrichment**: Both interfaces scan the `reports/` directory to extract metadata—such as job archetypes, compensation notes, and TL;DR summaries—enriching the tracker view dynamically [dashboard/main.go:58-77](), [web/src/app/api/run/route.ts:194-202]().

Sources: [dashboard/internal/data/career.go:85-163](), [dashboard/internal/data/career_test.go:36-96](), [dashboard/main.go:42-77]()

---

## Interface Comparison

| Feature | Go TUI Dashboard (`dashboard/`) | Next.js Web Dashboard (`web/`) |
| :--- | :--- | :--- |
| **Primary Tech** | Go, Bubble Tea, Lipgloss [dashboard/internal/ui/screens/pipeline.go:11-18]() | Next.js, React, Tailwind [web/src/components/pipeline-view.tsx:1-12]() |
| **Best For** | Low-latency keyboard navigation, offline terminal triage | Visual PDF tailoring, browser-based exploration, AI assistant console |
| **PDF Handling** | Opens via OS default handler [dashboard/main.go:224-226]() | In-browser preview, generation flow, and download links |
| **CLI Interaction** | Direct data parsing and file updates | Spawns headless CLI workers via API routes [web/src/app/api/run/route.ts:23-40]() |
| **Theme** | Catppuccin (`catppuccin-mocha`) [dashboard/internal/ui/screens/pipeline_test.go:45]() | Tailwind-based responsive design tokens [web/src/app/globals.css:8-39]() |

Sources: [dashboard/internal/ui/screens/pipeline.go:1-18](), [dashboard/main.go:224-226](), [web/src/components/pipeline-view.tsx:1-12](), [web/src/app/globals.css:8-39]()

---

### System Integration Diagram

This diagram maps Natural Language artifacts (Markdown files and reports) to the Code Entity Space for both the Go TUI and the Next.js Web applications.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["applications.md"]
        B["reports/*.md"]
        C["cv.md"]
    end

    subgraph "Go_TUI_Code_Entity_Space"
        D["main.go:appModel"]
        E["pipeline.go:PipelineModel"]
        F["career.go:ParseApplications"]
        G["viewer.go:ViewerModel"]
    end

    subgraph "Next_NJS_Code_Entity_Space"
        H["route.ts:/api/run"]
        I["career-ops.ts:readApplications"]
        J["pipeline-view.tsx:PipelineView"]
        K["pdf-render.mjs"]
    end

    F -- "reads" --> A
    I -- "reads" --> A
    G -- "parses" --> B
    H -- "spawns CLI on" --> C
    E -- "updates" --> A
    K -- "writes status to" --> A
    D -- "initializes" --> E
    D -- "initializes" --> G
```
Sources: [dashboard/main.go:29-40](), [dashboard/internal/data/career.go:86-163](), [web/src/lib/career-ops.ts:155-159](), [web/src/app/api/run/route.ts:23-40]()

---

## Go Terminal Dashboard (TUI)

The Go-based dashboard is structured around the `Bubble Tea` Elm architecture (`main.go` and `screens` packages). It offers lightning-fast keyboard-driven filtering, searching, and viewing of evaluation reports.

- **`PipelineModel`**: Manages tabbed filtering (All, Evaluated, Applied, Interview, Rejected, Discarded), sorting cycles, and real-time search across companies, roles, and notes [dashboard/internal/ui/screens/pipeline.go:118-170](), [dashboard/internal/ui/screens/pipeline_test.go:117-155]().
- **`ViewerModel`**: Provides an integrated markdown viewer supporting custom inline rendering, wrapped blockquotes, and fenced code blocks [dashboard/internal/ui/screens/viewer.go:32-46](), [dashboard/internal/ui/screens/viewer_test.go:50-76]().
- **Atomic Mutations**: Executes atomic status changes and notes appends (such as structured discard reasons via `PipelineUpdateStatusAndNotesMsg`) directly against `applications.md` [dashboard/internal/ui/screens/pipeline.go:75-90](), [dashboard/main.go:128-135]().

For deep technical details, architecture specs, and internationalization catalogs, see **[Go Terminal Dashboard (TUI)](#7.1)**.

Sources: [dashboard/internal/ui/screens/pipeline.go:1-170](), [dashboard/internal/ui/screens/viewer.go:32-46](), [dashboard/main.go:128-135]()

---

## Next.js Web Dashboard

The Web UI (`web/`) delivers a browser-based graphic interface built with React, Next.js App Router, and Tailwind CSS. It supports rich visual exploration, triage queues, and AI-assisted workflows.

- **Views & Components**: Includes `PipelineView` for managing application lists with URL-driven state sync, `DecisionCard` for quick review actions, and the `InboxTriage` component [web/src/components/pipeline-view.tsx:34-80](), [web/src/components/home/decision-card.tsx:15-35]().
- **API Routes & CLI Bridge**: Exposes endpoints like `/api/run` to invoke backend Node.js CLI routines and stream process logs back to the client interface [web/src/app/api/run/route.ts:23-40]().
- **CV & Apply Flows**: Manages CV ingestion streaming (`CvIngest`), PDF generation wrappers, and tailored application prompt generation [web/src/components/cv/cv-ingest.tsx:30-90]().

For deep technical details, routing contracts, and component architecture, see **[Next.js Web Dashboard](#7.2)**.

Sources: [web/src/components/pipeline-view.tsx:34-120](), [web/src/components/home/decision-card.tsx:15-35](), [web/src/app/api/run/route.ts:23-40]()

---

### Update & Concurrency Flow

This sequence diagram illustrates how file locking prevents collision when either interface mutates application status on disk.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Dashboard_UI_TUI_or_Web"
    participant Lock as "career_ops_tracker_lock"
    participant Disk as "applications.md"

    User->>UI: "Trigger_Status_Update_to_Interview"
    UI->>Lock: "acquireTrackerLock()"
    Note over Lock: "Enforces single writer across CLI, TUI, and Web"
    Lock-->>UI: "Lock_Acquired"
    UI->>Disk: "Read_Target_Row"
    UI->>Disk: "Write_Updated_Row_Atomically"
    UI->>Lock: "releaseTrackerLock()"
    UI-->>User: "UI_Refreshed_With_New_State"
```
Sources: [dashboard/internal/data/career_test.go:36-63](), [dashboard/internal/data/career.go:120-135]()

---

# Page: Go Terminal Dashboard (TUI)

# Go Terminal Dashboard (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [batch/tracker-additions/.gitkeep](batch/tracker-additions/.gitkeep)
- [dashboard/go.mod](dashboard/go.mod)
- [dashboard/go.sum](dashboard/go.sum)
- [dashboard/internal/data/career.go](dashboard/internal/data/career.go)
- [dashboard/internal/data/career_test.go](dashboard/internal/data/career_test.go)
- [dashboard/internal/data/derive.go](dashboard/internal/data/derive.go)
- [dashboard/internal/data/derive_test.go](dashboard/internal/data/derive_test.go)
- [dashboard/internal/data/progress_metrics_test.go](dashboard/internal/data/progress_metrics_test.go)
- [dashboard/internal/data/stats.go](dashboard/internal/data/stats.go)
- [dashboard/internal/data/stats_test.go](dashboard/internal/data/stats_test.go)
- [dashboard/internal/i18n/catalog.go](dashboard/internal/i18n/catalog.go)
- [dashboard/internal/i18n/i18n_test.go](dashboard/internal/i18n/i18n_test.go)
- [dashboard/internal/model/career.go](dashboard/internal/model/career.go)
- [dashboard/internal/theme/catppuccin_latte.go](dashboard/internal/theme/catppuccin_latte.go)
- [dashboard/internal/theme/theme.go](dashboard/internal/theme/theme.go)
- [dashboard/internal/ui/screens/pipeline.go](dashboard/internal/ui/screens/pipeline.go)
- [dashboard/internal/ui/screens/pipeline_flash_test.go](dashboard/internal/ui/screens/pipeline_flash_test.go)
- [dashboard/internal/ui/screens/pipeline_test.go](dashboard/internal/ui/screens/pipeline_test.go)
- [dashboard/internal/ui/screens/pipeline_width_test.go](dashboard/internal/ui/screens/pipeline_width_test.go)
- [dashboard/internal/ui/screens/progress.go](dashboard/internal/ui/screens/progress.go)
- [dashboard/internal/ui/screens/sort_test.go](dashboard/internal/ui/screens/sort_test.go)
- [dashboard/internal/ui/screens/stats.go](dashboard/internal/ui/screens/stats.go)
- [dashboard/internal/ui/screens/stats_test.go](dashboard/internal/ui/screens/stats_test.go)
- [dashboard/internal/ui/screens/stats_width_test.go](dashboard/internal/ui/screens/stats_width_test.go)
- [dashboard/internal/ui/screens/timeago_test.go](dashboard/internal/ui/screens/timeago_test.go)
- [dashboard/internal/ui/screens/viewer.go](dashboard/internal/ui/screens/viewer.go)
- [dashboard/internal/ui/screens/viewer_test.go](dashboard/internal/ui/screens/viewer_test.go)
- [dashboard/main.go](dashboard/main.go)

</details>



The Go Terminal Dashboard is the primary interactive interface for managing the job application lifecycle within `career-ops`. Built using the **Bubble Tea** (Elm architecture) framework, it provides a high-performance, keyboard-driven environment for filtering, sorting, and analyzing applications stored in the flat-file `applications.md` database.

## Architecture & Entrypoint

The dashboard is a Go application located in the `dashboard/` directory [dashboard/go.mod:1-3](). It follows a modular design where the `main.go` entrypoint manages global state transitions between different functional screens (`viewPipeline`, `viewReport`, `viewProgress`, `viewStats`) [dashboard/main.go:20-40]().

### System Flow: Code Entity Mapping

The following diagram maps the logical dashboard states to their corresponding Go structures and data layers, bridging natural language concepts to concrete code entities.

**Diagram: Dashboard State & Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main Entrypoint"]
        B["Application List"]
        C["Markdown Viewer"]
        D["Metrics View"]
        E["Strategic Insights"]
    end

    subgraph "Code Entity Space"
        A --> |"Initializes"| Main["dashboard/main.go: appModel"]
        Main --> |"State: viewPipeline"| PM["dashboard/internal/ui/screens/PipelineModel"]
        Main --> |"State: viewReport"| VM["dashboard/internal/ui/screens/ViewerModel"]
        Main --> |"State: viewProgress"| PRM["dashboard/internal/ui/screens/ProgressModel"]
        Main --> |"State: viewStats"| SM["dashboard/internal/ui/screens/StatsModel"]
        
        Main --> |"Data Layer"| DL["dashboard/internal/data/career.go"]
        DL --> |"Parse"| PA["ParseApplications()"]
        DL --> |"Update"| UA["UpdateApplicationStatus()"]
    end

    PA --> |"Reads"| F1["applications.md"]
    UA --> |"Writes"| F1
```
Sources: [dashboard/main.go:20-40](), [dashboard/internal/data/career.go:85-86](), [dashboard/internal/ui/screens/pipeline.go:1-30]()

---

## Data Layer & File Protocol

The dashboard interacts directly with the `applications.md` file. It implements a robust parser and a concurrency-safe writing protocol to ensure interoperability with the Node.js-based CLI tools.

### ParseApplications
The `ParseApplications` function [dashboard/internal/data/career.go:86-163]() reads the tracker file and maps Markdown table rows to `model.CareerApplication` structs. 
*   **Header Awareness:** It uses `resolveTrackerColumns` [dashboard/internal/data/career.go:101]() to map columns by name, allowing the dashboard to function even if the user reorders or adds columns to the Markdown table.
*   **URL Enrichment:** Since older trackers might lack a URL column, the parser implements a multi-tier strategy to find job links, including scanning report headers and batch input files [dashboard/internal/data/career.go:165-202]().

### Atomic Writes & File Locking
To prevent data corruption during concurrent access by the TUI and background CLI processes, the dashboard implements a Node-compatible file-locking protocol.
*   **Lock Mechanism:** `acquireTrackerLock` creates a `.lock` file in the OS temp directory, using a SHA-256 hash of the tracker's absolute path to ensure uniqueness [dashboard/internal/data/career_test.go:13-34]().
*   **UpdateApplicationStatusAndNotes:** This function performs atomic writes, ensuring that both the status and any appended notes (e.g., discard reasons) are committed in a single transaction to prevent race conditions [dashboard/internal/ui/screens/pipeline.go:85-90](), [dashboard/main.go:128-135]().

Sources: [dashboard/internal/data/career.go:86-202](), [dashboard/internal/data/career_test.go:13-96](), [dashboard/internal/ui/screens/pipeline.go:73-90]()

---

## PipelineModel (The Main Grid)

The `PipelineModel` [dashboard/internal/ui/screens/pipeline.go]() is the core view, responsible for rendering the application list.

### Filtering and Sorting
The model supports multiple views and organizational logic:
*   **Tabs:** Applications are filtered into tabs like `Evaluated`, `Applied`, `Interview`, and `Top` (high-score matches) [dashboard/internal/ui/screens/pipeline.go:155-167]().
*   **Search:** Real-time, case-insensitive search filters by Company, Role, and Notes [dashboard/internal/ui/screens/pipeline_test.go:117-156]().
*   **Sort Modes:** Users can cycle through sorting by Score, Date, Company, Status, Location, and Pay [dashboard/internal/ui/screens/pipeline.go:127-135]().

### View Modes
*   **Flat View:** A standard list of applications [dashboard/internal/ui/screens/pipeline_test.go:54]().
*   **Grouped View:** Clusters applications by status, providing a clearer view of the recruitment funnel stages [dashboard/internal/i18n/catalog.go:171-172]().

### Dynamic Column Derivation & Parsing Flow
The dashboard uses regex-based extraction in `derive.go` to pull structured data out of the free-text `Notes` column [dashboard/internal/data/derive.go:12-65](). 

**Diagram: Note-Parsing Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Notes Field: 'Charlotte NC (Hybrid), $140-210K (POSTED)'"]
    end

    subgraph "Code Entity Space"
        N1 --> D1["dashboard/internal/data/derive.go: deriveNoteFields()"]
        D1 --> R1["reCityState / reCityIntl"]
        D1 --> R2["reMoneySpan"]
        D1 --> R3["reISODate"]
        
        R1 --> OUT1["Location Column"]
        R2 --> OUT2["Pay Column & payCeiling()"]
        R3 --> OUT3["Last-Contact Column"]
    end
```
Sources: [dashboard/internal/data/derive.go:12-141](), [dashboard/internal/ui/screens/pipeline.go:117-158](), [dashboard/internal/ui/screens/pipeline_test.go:117-156]()

---

## ViewerModel (Markdown Renderer)

The `ViewerModel` [dashboard/internal/ui/screens/viewer.go]() provides an integrated reader for evaluation reports.

*   **Markdown Rendering:** It processes the raw Markdown of the report, applying Lipgloss styles for headers and bold text [dashboard/internal/ui/screens/viewer.go:50-72]().
*   **Action Integration:** While viewing a report, users can trigger status changes (`c` key) or open the generated Cover Letter PDF (`L` key) [dashboard/internal/ui/screens/viewer.go:139-194]().
*   **Status Picker:** An overlay that allows moving an application to a new state (e.g., `Interview`, `Hired`) without leaving the viewer [dashboard/internal/ui/screens/viewer.go:219-221]().

Sources: [dashboard/internal/ui/screens/viewer.go:32-46](), [dashboard/internal/ui/screens/viewer.go:131-194]()

---

## Analytics: Stats & Progress Models

The dashboard includes two dedicated analytics screens that consume the same application data parsed from the tracker.

| Model | Purpose | Key Metrics |
| :--- | :--- | :--- |
| `ProgressModel` | Funnel health | Response rates, interview conversion, weekly volume [dashboard/internal/ui/screens/progress.go]() |
| `StatsModel` | Strategic insights | Archetype distribution, salary band analysis, fit quality [dashboard/internal/ui/screens/stats.go]() |

**Strategic Insights:** The `StatsModel` performs a "Seniority Mix" and "Quality Breakdown" to help the user understand if they are targeting the right roles based on AI-evaluated scores [dashboard/internal/i18n/catalog.go:63-87]().

Sources: [dashboard/internal/ui/screens/progress.go:1-20](), [dashboard/internal/ui/screens/stats.go:1-20](), [dashboard/internal/i18n/catalog.go:63-87]()

---

## Internationalization & Theme

### i18n Catalog
The `i18n` package provides a static, zero-dependency translation architecture [dashboard/internal/i18n/catalog.go:10-12]().
*   **Catalog Struct:** Defines all UI strings, from table headers (`ColFit`, `ColPay`) to relative time formats ("today", "yesterday") [dashboard/internal/i18n/catalog.go:12-173]().
*   **Toggle:** Users can switch languages globally (e.g., English to Spanish) using the `t` key [dashboard/main.go:87-92]().

### Catppuccin Theme
The dashboard uses the **Catppuccin** color palette for its TUI elements [dashboard/internal/theme/theme.go:1-10]().
*   **Theme Definition:** Located in `internal/theme/theme.go`, it defines colors for `Text`, `Surface`, `Blue`, `Green`, etc.
*   **Variants:** Supports `mocha` (dark) and `latte` (light) flavors [dashboard/internal/theme/catppuccin_latte.go]().

Sources: [dashboard/internal/i18n/catalog.go:12-260](), [dashboard/main.go:87-92](), [dashboard/internal/theme/theme.go:1-10]()

---

# Page: Next.js Web Dashboard

# Next.js Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/README.md](web/README.md)
- [web/src/app/api/cover-pdf/route.ts](web/src/app/api/cover-pdf/route.ts)
- [web/src/app/api/explore/route.ts](web/src/app/api/explore/route.ts)
- [web/src/app/api/followups/route.ts](web/src/app/api/followups/route.ts)
- [web/src/app/api/report/shape/route.ts](web/src/app/api/report/shape/route.ts)
- [web/src/app/api/version/route.ts](web/src/app/api/version/route.ts)
- [web/src/app/globals.css](web/src/app/globals.css)
- [web/src/app/pipeline/[id]/page.tsx](web/src/app/pipeline/[id]/page.tsx)
- [web/src/components/assistant-console.tsx](web/src/components/assistant-console.tsx)
- [web/src/components/beta/beta-banner.tsx](web/src/components/beta/beta-banner.tsx)
- [web/src/components/config-form.tsx](web/src/components/config-form.tsx)
- [web/src/components/copyable-command.tsx](web/src/components/copyable-command.tsx)
- [web/src/components/cv/cv-ingest.tsx](web/src/components/cv/cv-ingest.tsx)
- [web/src/components/explore/explore-provider.tsx](web/src/components/explore/explore-provider.tsx)
- [web/src/components/explore/explorer-view.tsx](web/src/components/explore/explorer-view.tsx)
- [web/src/components/home/decision-card.tsx](web/src/components/home/decision-card.tsx)
- [web/src/components/home/first-run-home.tsx](web/src/components/home/first-run-home.tsx)
- [web/src/components/home/follow-up-card.tsx](web/src/components/home/follow-up-card.tsx)
- [web/src/components/home/today-dashboard.tsx](web/src/components/home/today-dashboard.tsx)
- [web/src/components/jobs/job-store.tsx](web/src/components/jobs/job-store.tsx)
- [web/src/components/mobile-nav.tsx](web/src/components/mobile-nav.tsx)
- [web/src/components/pipeline-view.tsx](web/src/components/pipeline-view.tsx)
- [web/src/components/report-view.tsx](web/src/components/report-view.tsx)
- [web/src/components/theme-toggle.tsx](web/src/components/theme-toggle.tsx)
- [web/src/lib/apply/cover.ts](web/src/lib/apply/cover.ts)
- [web/src/lib/beta/issue-search.mjs](web/src/lib/beta/issue-search.mjs)
- [web/src/lib/cli-pick.mjs](web/src/lib/cli-pick.mjs)
- [web/src/lib/company-presentation.mjs](web/src/lib/company-presentation.mjs)
- [web/src/lib/core/followup-view.mjs](web/src/lib/core/followup-view.mjs)
- [web/src/lib/core/scan.ts](web/src/lib/core/scan.ts)
- [web/src/lib/explore-error.mjs](web/src/lib/explore-error.mjs)
- [web/src/lib/home/awaiting.mjs](web/src/lib/home/awaiting.mjs)
- [web/src/lib/origin-guard.mjs](web/src/lib/origin-guard.mjs)
- [web/src/lib/report-sections.mjs](web/src/lib/report-sections.mjs)
- [web/src/lib/report/FORMAT.md](web/src/lib/report/FORMAT.md)
- [web/src/lib/report/logbuf.ts](web/src/lib/report/logbuf.ts)
- [web/src/lib/report/report.ts](web/src/lib/report/report.ts)
- [web/src/lib/saved-cli.ts](web/src/lib/saved-cli.ts)
- [web/src/proxy.ts](web/src/proxy.ts)
- [web/tests/lib/apply-cover-resolver.test.mjs](web/tests/lib/apply-cover-resolver.test.mjs)
- [web/tests/lib/awaiting-order.test.mjs](web/tests/lib/awaiting-order.test.mjs)
- [web/tests/lib/company-presentation.test.mjs](web/tests/lib/company-presentation.test.mjs)
- [web/tests/lib/config-form-persist-wiring.test.mjs](web/tests/lib/config-form-persist-wiring.test.mjs)
- [web/tests/lib/decision-card-cta.test.mjs](web/tests/lib/decision-card-cta.test.mjs)
- [web/tests/lib/explore-error.test.mjs](web/tests/lib/explore-error.test.mjs)
- [web/tests/lib/first-run-copy.test.mjs](web/tests/lib/first-run-copy.test.mjs)
- [web/tests/lib/followup-view.test.mjs](web/tests/lib/followup-view.test.mjs)
- [web/tests/lib/issue-search.test.mjs](web/tests/lib/issue-search.test.mjs)
- [web/tests/lib/origin-guard.test.mjs](web/tests/lib/origin-guard.test.mjs)
- [web/tests/lib/report-sections.test.mjs](web/tests/lib/report-sections.test.mjs)
- [web/tests/lib/saved-cli-pick.test.mjs](web/tests/lib/saved-cli-pick.test.mjs)

</details>



The `web/` directory houses an experimental, opt-in local-first web UI for CareerOps [web/README.md:1-10](). It functions entirely as a visual layer over the canonical flat files (`data/pipeline.md`, `data/applications.md`, `reports/`, `config/`) read and written by the core CLI [web/README.md:3-6](). It introduces no separate database, cloud syncing, or background servers; if left unused, the CLI workflow remains completely unaffected [web/README.md:3-6]().

## Core Views and Components

The dashboard architecture comprises modular React components and Next.js pages that mirror core data structures. The `TodayDashboard` manages retention through a dual-loop action queue combining fresh zero-token scans with pending follow-ups [web/src/components/home/today-dashboard.tsx:18-22](). The `PipelineView` renders tracked applications as a query-driven, sortable table where the URL acts as the single source of truth for tab selection and search filters [web/src/components/pipeline-view.tsx:15-32](). 

Evaluation reports utilize progressive disclosure via `ReportView`, which surfaces the verdict block first and separates human-readable analysis from machine JSON artifacts [web/src/components/report-view.tsx:17-35](). Discovery runs through `ExplorerView` to interface with ATS providers or AI-driven hunts [web/src/components/explore/explorer-view.tsx:128-132](). Settings and configuration are managed via `ConfigForm`, persisting engine choices to local storage [web/src/components/config-form.tsx:38-46](). Interactive assistance is provided by `AssistantConsole`, which parses execution envelopes and supports resizable panel states [web/src/components/assistant-console.tsx:35-49](). Finally, `BetaBanner` offers local diagnostic collection and client-side issue deduplication without violating local-first telemetry pledges [web/src/components/beta/beta-banner.tsx:19-23]().

Title: Dashboard Component Hierarchy
```mermaid
graph TD
    subgraph "Pages & Views"
        Root["app/page.tsx"] --> Today["TodayDashboard"]
        Pipe["app/pipeline/page.tsx"] --> PipelineView["PipelineView"]
        Report["app/pipeline/[id]/page.tsx"] --> ReportView["ReportView"]
        Exp["app/explore/page.tsx"] --> ExplorerView["ExplorerView"]
        Cfg["app/config/page.tsx"] --> ConfigForm["ConfigForm"]
    end

    subgraph "Shared Widgets"
        Today --> DecisionCard["DecisionCard"]
        PipelineView --> InboxTriage["InboxTriage"]
        ReportView --> StatusSelect["StatusSelect"]
        Layout["Layout / App"] --> Assistant["AssistantConsole"]
        Layout --> Banner["BetaBanner"]
    end

    classDef page fill:#none,stroke:#333,stroke-width:2px;
    class Root,Pipe,Report,Exp,Cfg page;
```
Sources: [web/src/components/home/today-dashboard.tsx:18-31](), [web/src/components/pipeline-view.tsx:34-40](), [web/src/components/report-view.tsx:50-70](), [web/src/components/explore/explorer-view.tsx:31-41](), [web/src/components/config-form.tsx:38-46](), [web/src/components/assistant-console.tsx:35-49](), [web/src/components/beta/beta-banner.tsx:23-28]()

## App Structure and Styling

Styling relies on Tailwind CSS v4 configured in `web/src/app/globals.css` [web/src/app/globals.css:1](). Design tokens map semantic surfaces (`--bg`, `--surface`, `--surface-hover`, `--border`, `--fg`, `--muted`, `--faint`) to runtime CSS variables supporting light and dark themes via a `.dark` class selector [web/src/app/globals.css:25-69](). Custom utilities provide dot grid backgrounds and typography scales utilizing Inter and Instrument Serif fonts [web/src/app/globals.css:8-22]().

Title: Natural Language Space to Code Entity Space: Styling & Configuration
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Theme["Theme Switching & Dark Mode"]
        NL_Tokens["Brand Colors & Typography"]
        NL_Layout["Responsive Grid Layouts"]
    end

    subgraph "Code Entity Space"
        CE_Css["web/src/app/globals.css"]
        CE_Theme["@theme and :root / .dark variables"]
        CE_Tailwind["Tailwind Utility Classes (cn, dot-bg)"]
    end

    NL_Theme --> CE_Css
    NL_Tokens --> CE_Theme
    NL_Layout --> CE_Tailwind

    classDef space fill:#none,stroke:#333,stroke-width:1px;
    class NL_Theme,NL_Tokens,NL_Layout,CE_Css,CE_Theme,CE_Tailwind space;
```
Sources: [web/src/app/globals.css:1-69](), [web/src/lib/cn.ts]()

## Subsystem Bridge & Child Links

The web dashboard coordinates interactions between UI components and local CLI processes or file operations through specialized API routes and backend services. Detailed technical documentation for these mechanisms is split into the following child pages:

- **[Web API Routes & CLI Bridge](#7.2.1)** — Covers how the web app invokes the CLI via `/api/run`, `career-ops.ts`, run-prompts, spawn-cli, CLI fencing and probes, worker capabilities, origin guards, status routing, tracker locking, and whats-new endpoints.
- **[Web Apply & CV Flows](#7.2.2)** — Covers application workflows within the web app, including `cv-pdf` and `cover-pdf` routes, apply providers, prefill/fill routes, answer prompts, planners, CV resolution/matching, and explore AI discovery.

Sources: [web/README.md:1-10](), [web/src/app/api/run/route.ts:1-50]()

---

# Page: Web API Routes & CLI Bridge

# Web API Routes & CLI Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/company-key-corpus.json](tests/fixtures/company-key-corpus.json)
- [web/src/app/actions/registry.ts](web/src/app/actions/registry.ts)
- [web/src/app/api/assistant/route.ts](web/src/app/api/assistant/route.ts)
- [web/src/app/api/cv/ingest/route.ts](web/src/app/api/cv/ingest/route.ts)
- [web/src/app/api/explore/ai/route.ts](web/src/app/api/explore/ai/route.ts)
- [web/src/app/api/run/route.ts](web/src/app/api/run/route.ts)
- [web/src/app/api/status/route.ts](web/src/app/api/status/route.ts)
- [web/src/app/api/whats-new/route.ts](web/src/app/api/whats-new/route.ts)
- [web/src/lib/career-ops.ts](web/src/lib/career-ops.ts)
- [web/src/lib/cli-fencing-probe.mjs](web/src/lib/cli-fencing-probe.mjs)
- [web/src/lib/cli-fencing.mjs](web/src/lib/cli-fencing.mjs)
- [web/src/lib/clis.ts](web/src/lib/clis.ts)
- [web/src/lib/core/data-root.mjs](web/src/lib/core/data-root.mjs)
- [web/src/lib/core/normalize-text-key.mjs](web/src/lib/core/normalize-text-key.mjs)
- [web/src/lib/core/run-registry.ts](web/src/lib/core/run-registry.ts)
- [web/src/lib/core/text-key.ts](web/src/lib/core/text-key.ts)
- [web/src/lib/core/tracker-lock.ts](web/src/lib/core/tracker-lock.ts)
- [web/src/lib/run-cli-support.mjs](web/src/lib/run-cli-support.mjs)
- [web/src/lib/run-prompts.mjs](web/src/lib/run-prompts.mjs)
- [web/src/lib/spawn-cli.mjs](web/src/lib/spawn-cli.mjs)
- [web/src/lib/status-cli.mjs](web/src/lib/status-cli.mjs)
- [web/src/lib/whats-new-suppression.mjs](web/src/lib/whats-new-suppression.mjs)
- [web/src/lib/whats-new.mjs](web/src/lib/whats-new.mjs)
- [web/src/lib/worker-capabilities.mjs](web/src/lib/worker-capabilities.mjs)
- [web/tests/lib/cli-fencing-probe.test.mjs](web/tests/lib/cli-fencing-probe.test.mjs)
- [web/tests/lib/cli-fencing.test.mjs](web/tests/lib/cli-fencing.test.mjs)
- [web/tests/lib/clis-coverage.test.mjs](web/tests/lib/clis-coverage.test.mjs)
- [web/tests/lib/clis-permissions.test.mjs](web/tests/lib/clis-permissions.test.mjs)
- [web/tests/lib/data-root.test.mjs](web/tests/lib/data-root.test.mjs)
- [web/tests/lib/normalize-text-key.test.mjs](web/tests/lib/normalize-text-key.test.mjs)
- [web/tests/lib/run-cli-support.test.mjs](web/tests/lib/run-cli-support.test.mjs)
- [web/tests/lib/run-prompts.test.mjs](web/tests/lib/run-prompts.test.mjs)
- [web/tests/lib/spawn-cli.test.mjs](web/tests/lib/spawn-cli.test.mjs)
- [web/tests/lib/status-cli.test.mjs](web/tests/lib/status-cli.test.mjs)
- [web/tests/lib/tracker-lock-error-classification.test.mjs](web/tests/lib/tracker-lock-error-classification.test.mjs)
- [web/tests/lib/tracker-lock.test.mjs](web/tests/lib/tracker-lock.test.mjs)
- [web/tests/lib/whats-new-suppression.test.mjs](web/tests/lib/whats-new-suppression.test.mjs)
- [web/tests/lib/whats-new.test.mjs](web/tests/lib/whats-new.test.mjs)

</details>



This page details how the Career-Ops web application interacts with the underlying command-line interface (CLI) to perform various operations. It covers the `/api/run` route, the `career-ops.ts` utility, prompt generation, CLI process spawning, security fencing, worker capabilities, origin guarding, the status route, tracker locking, and the "What's New" feature. The web app acts as an orchestration layer, invoking the core Career-Ops engine rather than reimplementing its logic.

## The `/api/run` Route

The `/api/run` route [web/src/app/api/run/route.ts:25-26]() is the primary entry point for the web application to execute CLI commands. It handles `POST` requests and expects a JSON body containing `kind`, `input`, and `cliId`.

The `kind` parameter specifies the type of operation to perform, such as `evaluate`, `fix-portal`, or `pdf`. The `input` parameter provides the necessary data for the operation (e.g., a job URL for evaluation, a company name for `fix-portal`, or a report number for `pdf`). The `cliId` identifies the chosen AI CLI (e.g., "claude", "codex").

Before executing any command, the route performs several validation checks:
*   **Input and CLI ID:** Ensures `input` and `cliId` are provided [web/src/app/api/run/route.ts:33-35]().
*   **CLI Resolution:** Verifies that the specified `cliId` corresponds to a known and resolved CLI binary [web/src/app/api/run/route.ts:36-43]().
*   **Core Checkout Presence:** For operations like `evaluate` or `pdf`, it checks if the required core script (e.g., `modes/oferta.md` for `evaluate`, `generate-pdf.mjs` for `pdf`) exists within the `CAREER_OPS_ROOT` [web/src/app/api/run/route.ts:50-65](). This ensures the web app is pointing to a complete Career-Ops installation.
*   **Shell Safety for Company Names:** For `fix-portal` operations, it validates the company name using `isShellSafeCompanyName()` [web/src/app/api/run/route.ts:71-76]() to prevent shell injection vulnerabilities.
*   **CV Presence:** For `evaluate` and `pdf` operations, it requires `cv.md` to be present, as these operations are meaningless without a CV to score against or render [web/src/app/api/run/route.ts:79-85]().

For `pdf` operations, the route precomputes deterministic scratch and final paths for PDF generation using `resolvePdfPaths()` [web/src/app/api/run/route.ts:96-104](). It also resolves the `postedAt` date for evaluation from `data/pipeline.md` or `data/scan-history.tsv` to ensure accuracy [web/src/app/api/run/route.ts:106-115]().

The core logic involves building the prompt for the CLI using `buildPrompt()` [web/src/app/api/run/route.ts:116-116]() and then spawning the CLI process using `spawnHeadlessCli()` [web/src/app/api/run/route.ts:131-131](). The output of the CLI is streamed back to the client, and various events (status updates, tool calls, text output, token usage, errors) are parsed and sent as server-sent events (SSE).

### Data Flow for `/api/run`

```mermaid
graph TD
    A[Web UI Request] --> B{POST /api/run};
    B -- JSON Body: kind, input, cliId --> C[Input Validation];
    C -- Invalid Input --> D[400 Bad Request];
    C -- Valid Input --> E[Resolve CLI Binary (resolveCli)];
    E -- CLI Not Found --> F[404 Not Found];
    E -- CLI Found --> G[Check Core Checkout & Required Scripts];
    G -- Missing Script --> H[400 Missing Core];
    G -- Scripts Present --> I[Validate Company Name (isShellSafeCompanyName)];
    I -- Unsafe Name --> J[400 Unsafe Input];
    I -- Safe Name --> K[Check cv.md Presence];
    K -- CV Missing --> L[400 CV Required];
    K -- CV Present --> M[Resolve PDF Paths (if kind="pdf")];
    M --> N[Read Inbox & Scan Dates (readInbox, readScanDates)];
    N --> O[Build Prompt (buildPrompt)];
    O --> P[Spawn Headless CLI (spawnHeadlessCli)];
    P -- Stream Output --> Q[Parse CLI Events (parseClaudeEvent/parseCodexEvent/parseGrokEvent)];
    Q -- Events --> R[Stream to Web UI (SSE)];
    R -- Final Status/Report --> S[Update UI];
```
Sources:
- [web/src/app/api/run/route.ts:25-26]()
- [web/src/app/api/run/route.ts:33-35]()
- [web/src/app/api/run/route.ts:36-43]()
- [web/src/app/api/run/route.ts:50-65]()
- [web/src/app/api/run/route.ts:71-76]()
- [web/src/app/api/run/route.ts:79-85]()
- [web/src/app/api/run/route.ts:96-104]()
- [web/src/app/api/run/route.ts:106-115]()
- [web/src/app/api/run/route.ts:116-116]()
- [web/src/app/api/run/route.ts:131-131]()

## `career-ops.ts` Utilities

The `web/src/lib/career-ops.ts` file provides essential utilities for the web application to interact with the Career-Ops core.

*   **`careerOpsRoot()`**: This function resolves the root directory of the Career-Ops installation [web/src/lib/career-ops.ts:23-41](). In production, this is typically the parent directory of the `web` folder. In development, it can be overridden by `CAREER_OPS_ROOT` environment variable to point to a separate checkout.
*   **`rootScript(nameNoExt: string)`**: Returns the absolute path to a core script (e.g., `doctor.mjs`, `verify-portals.mjs`) [web/src/lib/career-ops.ts:50-54](). This is crucial for dynamically invoking core scripts without hardcoding paths that might be affected by Next.js bundling.
*   **`readInbox()`**: Parses `data/pipeline.md` to retrieve a list of `InboxJob` objects, representing jobs in the user's inbox [web/src/lib/career-ops.ts:91-120](). It handles positional and labeled segments in the markdown file.
*   **`readScanDates()`**: Reads `data/scan-history.tsv` to create a map of job URLs to their first seen dates [web/src/lib/career-ops.ts:132-147](). This provides freshness signals for job postings.
*   **`readMemory()`**: Reads the user's profile memory from `config/profile.yml` [web/src/lib/career-ops.ts:161-169]().
*   **`readLanguageConfig()`**: Reads the language configuration from `config/lang.yml` [web/src/lib/career-ops.ts:171-179]().

These functions ensure the web app can access and interpret the user's Career-Ops data files consistently with the CLI.

Sources:
- [web/src/lib/career-ops.ts:23-41]()
- [web/src/lib/career-ops.ts:50-54]()
- [web/src/lib/career-ops.ts:91-120]()
- [web/src/lib/career-ops.ts:132-147]()
- [web/src/lib/career-ops.ts:161-169]()
- [web/src/lib/career-ops.ts:171-179]()

## `run-prompts`

The `web/src/lib/run-prompts.mjs` module is responsible for constructing the exact prompts sent to the AI CLI for different operations. This is a critical component as it dictates the behavior of the AI agent.

*   **`buildPrompt({ kind, input, memory, today, postedAt, lang })`**: This function generates the prompt string based on the `kind` of operation.
    *   For `research` kind, it instructs the agent to investigate the user's portfolio and report strengths, explicitly forbidding submission or contact [web/src/lib/run-prompts.mjs:71-77]().
    *   For `pdf` kind, it guides the agent to tailor the CV content according to `modes/pdf.md` rules, inject keywords, reorder experience, and build the competency grid. Crucially, it instructs the agent to *emit the CV inline* using `CV_ENVELOPE_INSTRUCTION` and *not to save or edit any files* [web/src/lib/run-prompts.mjs:88-94](). This is a key security measure to prevent the AI from writing to the filesystem.
    *   For `fix-portal` kind, it provides instructions to run `verify-portals.mjs` and update `portals.yml` for a specific company, with strict limitations on what files can be edited [web/src/lib/run-prompts.mjs:97-99]().
    *   Every prompt includes a `VERDICT:` instruction for client-side parsing [web/tests/lib/run-prompts.test.mjs:74-83]().
    *   It also includes a direct no-submission clause for all relevant kinds [web/tests/lib/run-prompts.test.mjs:106-122]().
*   **`isShellSafeCompanyName(name)`**: This function validates company names to ensure they are safe to be interpolated into shell commands, preventing shell injection [web/src/lib/run-prompts.mjs:27-36]().

The prompts are designed to be explicit about the agent's role (e.g., "PROPOSER" for `research`), its read/write permissions, and the expected output format.

Sources:
- [web/src/lib/run-prompts.mjs:27-36]()
- [web/src/lib/run-prompts.mjs:71-77]()
- [web/src/lib/run-prompts.mjs:88-94]()
- [web/src/lib/run-prompts.mjs:97-99]()
- [web/tests/lib/run-prompts.test.mjs:74-83]()
- [web/tests/lib/run-prompts.test.mjs:106-122]()

## `spawn-cli`

The `web/src/lib/spawn-cli.mjs` module is responsible for spawning the headless CLI processes.

*   **`spawnHeadlessCli()`**: This function is the core of CLI invocation. It takes the CLI binary path, arguments, capabilities, and other options.
    *   It explicitly closes `stdin` for the spawned process [web/src/app/api/run/route.ts:1-4](), preventing the CLI from hanging while waiting for user input.
    *   It applies security fencing to the CLI arguments using `fenceArgs()` from `cli-fencing.mjs` [web/src/lib/cli-fencing.mjs:11-12](), ensuring the CLI operates within its defined permissions.
    *   It handles process timeouts and graceful termination.
    *   It streams `stdout` and `stderr` back to the caller, parsing events for structured CLIs (like Claude and Codex) and accumulating tokens.

This module is crucial for the secure and reliable execution of CLI commands from the web interface.

Sources:
- [web/src/app/api/run/route.ts:1-4]()
- [web/src/lib/cli-fencing.mjs:11-12]()

## `cli-fencing` and Probe

The `web/src/lib/cli-fencing.mjs` and `web/src/lib/cli-fencing-probe.mjs` modules implement the security fencing mechanism for AI CLIs. This is a critical security layer to restrict the actions of AI agents.

### `cli-fencing.mjs`

This module translates a worker's declared capabilities into specific permission flags for the chosen CLI.
*   **`FENCERS`**: This internal table defines how different CLIs (currently Claude and Codex) are fenced [web/src/lib/cli-fencing.mjs:17-20]().
*   **`fenceArgs({ cliId, args, capabilities })`**: This function takes the original CLI arguments and the worker's `capabilities` (e.g., `localReadOnly`, `networkReadOnly`, `workspaceWrite`) and modifies the arguments to enforce those capabilities.
    *   For **Codex**, it sets `sandbox_mode` to `read-only` or `workspace-write` and controls `network_access` [web/src/lib/cli-fencing.mjs:70-72](). It also adds `--ask-for-approval never` to prevent the CLI from prompting for user approval in a headless environment [web/src/lib/cli-fencing.mjs:90-92]().
    *   For **Claude**, it uses `verifyClaudeArgs()` [web/src/lib/cli-fencing.mjs:36-36]() to construct `--allowedTools` and `--disallowedTools` arguments based on the capabilities.
*   **`fencingReport({ cliId, cliName, capabilities })`**: This function generates a report on the fencing level (full, partial, none) for a given CLI and its capabilities [web/src/lib/cli-fencing.mjs:30-33](). This provides transparency to the user about the security posture of their chosen CLI.

The fencing mechanism is applied at the `spawnHeadlessCli` boundary, ensuring that all CLI invocations from the web app are subject to these restrictions.

### `cli-fencing-probe.mjs`

This module determines if a specific CLI binary on the user's machine supports the necessary fencing flags.
*   **`codexFencingSupported(binPath, { alsoRequiresInExec })`**: This function probes the Codex binary by running `--help` commands to check for the presence of required flags like `--sandbox`, `--ask-for-approval`, and `--search` [web/src/lib/cli-fencing-probe.mjs:22-28]().
*   **`readCliHelp(binPath, args)`**: Spawns the CLI with `--help` and captures its output to analyze supported flags [web/src/lib/cli-fencing-probe.mjs:63-66]().
*   **`helpSatisfiesFencing(help, routeExecFlags)`**: Parses the help text to verify that all required flags are declared [web/src/lib/cli-fencing-probe.mjs:101-102](). It fails closed, meaning if any required flag is missing or malformed, the CLI is considered unsupported for fencing.

This probe ensures that the web app only reports a CLI as "fenced" if the underlying binary actually supports the necessary security features.

```mermaid
graph TD
    A[Worker Capabilities (CAPS)] --> B{cli-fencing.mjs};
    B -- Translate to CLI-specific flags --> C[fenceArgs()];
    C -- Modified CLI Args --> D[spawnHeadlessCli()];
    D -- CLI Binary Path --> E{cli-fencing-probe.mjs};
    E -- Probe CLI with --help --> F[readCliHelp()];
    F -- Help Text --> G[helpSatisfiesFencing()];
    G -- Supported? --> H{codexFencingSupported()};
    H -- Yes --> I[Run Fenced CLI];
    H -- No --> J[Report Unsupported CLI];
```
Sources:
- [web/src/lib/cli-fencing.mjs:17-20]()
- [web/src/lib/cli-fencing.mjs:30-33]()
- [web/src/lib/cli-fencing.mjs:36-36]()
- [web/src/lib/cli-fencing.mjs:70-72]()
- [web/src/lib/cli-fencing.mjs:90-92]()
- [web/src/lib/cli-fencing-probe.mjs:22-28]()
- [web/src/lib/cli-fencing-probe.mjs:63-66]()
- [web/src/lib/cli-fencing-probe.mjs:101-102]()

## Worker Capabilities (`worker-capabilities.mjs`)

The `web/src/lib/worker-capabilities.mjs` module defines the granular permissions that can be granted to an AI worker. These capabilities are then translated by `cli-fencing.mjs` into CLI-specific arguments.

*   **`CAPS`**: An object defining various capability sets:
    *   `localReadOnly`: Allows reading local files but no network access or writes.
    *   `networkReadOnly`: Allows network fetches but no local writes.
    *   `webSearchOnly`: Allows web search (model's own tool) but keeps local filesystem read-only.
    *   `workspaceWrite`: Allows writing to the workspace and network access.

These capabilities are crucial for implementing the principle of least privilege, ensuring that AI agents only have the permissions necessary for their specific task. For example, a PDF generation worker (`pdf` kind) might only need `localReadOnly` to read `cv.md` and `modes/pdf.md`, while an evaluation worker (`evaluate` kind) might need `workspaceWrite` to persist reports.

Sources:
- [web/src/lib/worker-capabilities.mjs]()

## Origin Guard

The `web/src/app/api/run/route.ts` includes an origin guard to prevent cross-site request forgery (CSRF) attacks. It checks the `Origin` header of incoming requests. If the origin is not `null` (for same-origin requests) and does not match the expected `NEXT_PUBLIC_WEB_BASE_URL`, the request is rejected with a 403 Forbidden status [web/src/app/api/run/route.ts:140-150](). This ensures that only requests originating from the legitimate web application can invoke CLI commands.

Sources:
- [web/src/app/api/run/route.ts:140-150]()

## Status Route and Tracker Locking

The `web/src/app/api/status/route.ts` provides an endpoint to check the status of the Career-Ops system, including the tracker lock.

*   **`GET /api/status`**: This route returns information about the system's health and the state of the tracker lock.
*   **`acquireTrackerWrite()` and `releaseTrackerWrite()`**: These functions from `web/src/lib/core/run-registry.ts` are used to manage a global write lock on the `data/applications.md` file. This prevents race conditions and data corruption when multiple processes (e.g., web app and CLI) try to modify the tracker simultaneously.
    *   The `/api/run` route acquires this lock before operations that modify the tracker (like `evaluate` which adds a report and updates the tracker) and releases it upon completion or failure [web/src/app/api/run/route.ts:19-19]().
    *   The `web/src/lib/core/tracker-lock.ts` module implements the actual locking mechanism, using file-based locks to ensure atomicity.

This locking mechanism is crucial for maintaining data integrity in a local-first, multi-process environment.

```mermaid
graph TD
    A[Web UI] --> B{GET /api/status};
    B --> C[Check Tracker Lock Status];
    C -- Lock Acquired? --> D{Return Status: {locked: true/false}};

    E[Web UI (e.g., /api/run)] --> F[acquireTrackerWrite()];
    F -- Lock Acquired --> G[Perform Tracker-Modifying Operation];
    G -- Operation Complete/Failed --> H[releaseTrackerWrite()];
```
Sources:
- [web/src/app/api/run/route.ts:19-19]()
- [web/src/app/api/status/route.ts]()
- [web/src/lib/core/run-registry.ts]()
- [web/src/lib/core/tracker-lock.ts]()

## "What's New" (`whats-new.mjs`)

The `web/src/app/api/whats-new/route.ts` and `web/src/lib/whats-new.mjs` modules implement a mechanism to inform users about new features or updates.

*   **`GET /api/whats-new`**: This route returns a list of "What's New" entries that the user has not yet seen.
*   **`whatsNew()`**: This function from `web/src/lib/whats-new.mjs` reads the `whats-new.json` file, filters out entries that have been suppressed by the user (stored in `data/whats-new-suppressed.json`), and returns the remaining new items.
*   **`suppressWhatsNew(id)`**: This function marks a "What's New" entry as suppressed, preventing it from being shown again.

This feature helps keep users informed about changes and improvements in the Career-Ops system.

Sources:
- [web/src/app/api/whats-new/route.ts]()
- [web/src/lib/whats-new.mjs]()
- [web/src/lib/whats-new-suppression.mjs]()

---

# Page: Web Apply & CV Flows

# Web Apply & CV Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/profile-keywords-parity.test.mjs](tests/profile-keywords-parity.test.mjs)
- [web/src/app/api/apply/fill/route.ts](web/src/app/api/apply/fill/route.ts)
- [web/src/app/api/apply/prefill/route.ts](web/src/app/api/apply/prefill/route.ts)
- [web/src/app/api/cv-pdf/route.ts](web/src/app/api/cv-pdf/route.ts)
- [web/src/components/apply-button.tsx](web/src/components/apply-button.tsx)
- [web/src/components/apply-view.tsx](web/src/components/apply-view.tsx)
- [web/src/components/apply/apply-provider.tsx](web/src/components/apply/apply-provider.tsx)
- [web/src/components/cv-editor.tsx](web/src/components/cv-editor.tsx)
- [web/src/components/delete-from-tracker.tsx](web/src/components/delete-from-tracker.tsx)
- [web/src/components/explore/discovery-card.tsx](web/src/components/explore/discovery-card.tsx)
- [web/src/components/explore/explore-mode-toggle.tsx](web/src/components/explore/explore-mode-toggle.tsx)
- [web/src/components/explore/filter-builder.tsx](web/src/components/explore/filter-builder.tsx)
- [web/src/lib/apply/answer-prompt.mjs](web/src/lib/apply/answer-prompt.mjs)
- [web/src/lib/apply/cv-match.mjs](web/src/lib/apply/cv-match.mjs)
- [web/src/lib/apply/cv.ts](web/src/lib/apply/cv.ts)
- [web/src/lib/apply/exit.mjs](web/src/lib/apply/exit.mjs)
- [web/src/lib/apply/planner.ts](web/src/lib/apply/planner.ts)
- [web/src/lib/claude-invocation.mjs](web/src/lib/claude-invocation.mjs)
- [web/src/lib/company-slug.mjs](web/src/lib/company-slug.mjs)
- [web/src/lib/core/portals-serialize.mjs](web/src/lib/core/portals-serialize.mjs)
- [web/src/lib/core/portals.ts](web/src/lib/core/portals.ts)
- [web/src/lib/explore.ts](web/src/lib/explore.ts)
- [web/src/lib/extract-json-object.mjs](web/src/lib/extract-json-object.mjs)
- [web/src/lib/profile-keywords.mjs](web/src/lib/profile-keywords.mjs)
- [web/tests/lib/answer-prompt.test.mjs](web/tests/lib/answer-prompt.test.mjs)
- [web/tests/lib/apply-cv-resolver.test.mjs](web/tests/lib/apply-cv-resolver.test.mjs)
- [web/tests/lib/apply-exit.test.mjs](web/tests/lib/apply-exit.test.mjs)
- [web/tests/lib/claude-invocation.test.mjs](web/tests/lib/claude-invocation.test.mjs)
- [web/tests/lib/company-slug.test.mjs](web/tests/lib/company-slug.test.mjs)
- [web/tests/lib/cv-selection.test.mjs](web/tests/lib/cv-selection.test.mjs)
- [web/tests/lib/extract-json-object.test.mjs](web/tests/lib/extract-json-object.test.mjs)
- [web/tests/lib/portals-serialize.test.mjs](web/tests/lib/portals-serialize.test.mjs)
- [web/tests/lib/profile-keywords.test.mjs](web/tests/lib/profile-keywords.test.mjs)
- [web/tests/lib/worker-capabilities.test.mjs](web/tests/lib/worker-capabilities.test.mjs)

</details>



This page details the web application's functionality for managing job applications, specifically focusing on the CV and cover letter generation, the AI-powered prefill and fill processes for application forms, and the AI discovery features. It covers the routes, core logic, and data flows involved in these critical user interactions.

## CV and Cover Letter Generation & Retrieval

The web application provides routes to serve tailored CVs and cover letters in PDF format. These documents are generated by the core CLI and stored in the `output/` directory. The web app retrieves them based on specific criteria.

### CV PDF Retrieval

The `/api/cv-pdf` route handles requests for tailored CV PDFs [web/src/app/api/cv-pdf/route.ts:23-24](). It supports three resolution paths:

1.  **Report Number (`n`)**: The preferred method, using a report number to look up the exact PDF path from `data/pdf-index.tsv` via `pdfPathStatusForReport` [web/src/app/api/cv-pdf/route.ts:41-56](). This ensures that the correct CV, specific to a particular report, is served, even if multiple applications exist for the same company.
2.  **Application Number (`application`)**: Similar to the report number, this path resolves the tailored CV through the tracker row's `Report` cell, using `resolveTailoredCv` [web/src/app/api/cv-pdf/route.ts:59-71]().
3.  **Company Slug (`company`)**: A fallback mechanism for reports generated before the `pdf-index.tsv` manifest existed, or when the application flow is initiated by pasting a URL without a specific report context. It uses the `companySlug` helper to derive a slug and then searches the `output/` directory for PDF files matching `cv-<slug>-*.pdf` [web/src/app/api/cv-pdf/route.ts:73-103](). The newest matching file is returned.

The `servePdf` function reads the PDF file from the filesystem and returns it with the appropriate `Content-Type` and `Content-Disposition` headers [web/src/app/api/cv-pdf/route.ts:12-17]().

The `resolveTailoredCv` function [web/src/lib/apply/cv.ts:16-49]() is a core utility that encapsulates the logic for finding the correct CV. It prioritizes resolution via application number and report index, falling back to company slug matching. It uses `matchesTailoredCv` [web/src/lib/apply/cv-match.mjs:38-41]() to filter files and `sortNewestFirst` [web/src/lib/apply/cv-match.mjs:66-78]() to select the most recent one.

#### CV Matching Logic

The `cv-match.mjs` module defines the canonical matching contract for tailored documents [web/src/lib/apply/cv-match.mjs:1-18]().

*   `hasToken(filenameLower, token)`: Checks if a `token` exists within `filenameLower` delimited by non-alphanumeric characters, preventing partial matches (e.g., "meta" not matching "metabase") [web/src/lib/apply/cv-match.mjs:31-36]().
*   `matchesTailoredCv(filenameLower, slug)`: Ensures the filename starts with `cv-` and contains the company `slug` as a token [web/src/lib/apply/cv-match.mjs:38-41]().
*   `sortNewestFirst(dir, files)`: Sorts files by modification time (mtime) in descending order, handling cases where files might vanish or be directories [web/src/lib/apply/cv-match.mjs:66-78]().

Sources:
- [web/src/app/api/cv-pdf/route.ts:12-104]()
- [web/src/lib/apply/cv.ts:16-49]()
- [web/src/lib/apply/cv-match.mjs:1-78]()
- [web/tests/lib/apply-cv-resolver.test.mjs:1-154]()

### Cover Letter PDF Retrieval

Similar to CVs, the web app can retrieve tailored cover letters. The `matchesTailoredCover` function [web/src/lib/apply/cv-match.mjs:54-58]() is used to identify cover letters. It looks for the `cover` token in the filename and the company `slug`, explicitly excluding files starting with `cv-`.

Sources:
- [web/src/lib/apply/cv-match.mjs:54-58]()

## Application Form Prefill and Fill Flows

The web application offers AI-powered assistance for filling out job application forms. This involves two main steps: prefilling the form with AI-generated answers and then allowing the user to review and submit.

### Prefill Flow (`/api/apply/prefill`)

The `/api/apply/prefill` route initiates an AI-powered prefill of an application form [web/src/app/api/apply/prefill/route.ts:19-125](). This process is streaming, sending diagnostic logs and the final answers as NDJSON.

1.  **Session Retrieval**: It retrieves the application session using `getSession(sessionId)` [web/src/app/api/apply/prefill/route.ts:75]().
2.  **CLI Resolution**: The AI CLI (e.g., Claude) is resolved using `resolveCli(cliId)` [web/src/app/api/apply/prefill/route.ts:77]().
3.  **Prompt Construction**: A prompt for the AI is built using `buildAnswerPrompt` [web/src/lib/apply/answer-prompt.mjs:1-10]() based on the application form's title, fields, and user memory (from `readMemory()`) [web/src/app/api/apply/prefill/route.ts:81-82]().
4.  **Planner Execution**: The `runPlanner` function [web/src/lib/apply/planner.ts:1-10]() executes the AI CLI with the constructed prompt. This function handles spawning the CLI process, logging its output, and managing potential refusals or errors [web/src/app/api/apply/prefill/route.ts:86-95]().
5.  **Output Parsing**: The AI's output, expected to be JSON, is extracted using `extractJsonObject` [web/src/lib/extract-json-object.mjs:1-10](). This function is robust to truncated output, attempting to recover partial JSON objects [web/src/app/api/apply/prefill/route.ts:110-115]().
6.  **Streaming Results**: Diagnostic logs and the final parsed answers are streamed back to the client as NDJSON [web/src/app/api/apply/prefill/route.ts:38-53]().

The `runPlanner` function [web/src/lib/apply/planner.ts:1-10]() is responsible for invoking the AI CLI. It uses `spawn` to run the CLI, captures its stdout, and handles exit codes and signals. It also implements fencing mechanisms to prevent unauthorized actions by the AI.

### Fill Flow (`/api/apply/fill`)

The `/api/apply/fill` route is used to fill a specific field of an application form using AI [web/src/app/api/apply/fill/route.ts:19-40](). This is similar to prefill but focuses on a single field.

1.  **Session and CLI Resolution**: Similar to prefill, it retrieves the session and resolves the AI CLI [web/src/app/api/apply/fill/route.ts:40]().
2.  **Prompt Construction**: `buildAnswerPrompt` is used, but specifically for a single field [web/src/app/api/apply/fill/route.ts:40]().
3.  **Planner Execution**: `runPlanner` is called to get the AI's answer for the field [web/src/app/api/apply/fill/route.ts:40]().
4.  **Output Parsing**: The output is parsed, and the answer for the specific field is returned [web/src/app/api/apply/fill/route.ts:40]().

### AI CLI Fencing and Capabilities

A critical aspect of the AI-powered flows is ensuring the AI operates within defined safety boundaries. This is managed by the `worker-capabilities.mjs` and `claude-invocation.mjs` modules.

*   **`worker-capabilities.mjs`**: Defines the capabilities (read/write access, network access) for different AI worker "kinds" (e.g., "pdf", "research", "evaluate") [web/tests/lib/worker-capabilities.test.mjs:1-136]().
    *   `capabilitiesFor(kind)`: Returns a capability record for a given worker kind. An unknown kind defaults to the least-capable record (local read-only) [web/tests/lib/worker-capabilities.test.mjs:42-59]().
    *   The `pdf` kind, for instance, is explicitly set to have no write or network access [web/tests/lib/worker-capabilities.test.mjs:61-70]().
*   **`claude-invocation.mjs`**: Translates the capabilities defined in `worker-capabilities.mjs` into command-line arguments for the Claude AI CLI, specifically controlling `--allowedTools` and `--disallowedTools` [web/src/lib/claude-invocation.mjs:1-263]().
    *   `WRITE_CAPABLE_TOOLS`: Lists tools that can modify user files (e.g., "Write", "Bash") [web/src/lib/claude-invocation.mjs:28-30]().
    *   `NETWORK_TOOLS`: Lists tools that can access the network (e.g., "WebFetch", "WebSearch") [web/src/lib/claude-invocation.mjs:35-37]().
    *   `toolScopeFor(kind)`: Resolves the appropriate `ToolScope` (containing allowed and disallowed tools) for a given worker kind, ensuring that write-capable tools are explicitly denied if not needed [web/src/lib/claude-invocation.mjs:127-131]().
    *   `grantsWriteCapability(scope)`: Checks if a given tool scope allows any write-capable tools [web/src/lib/claude-invocation.mjs:143-146]().

This two-tiered approach ensures that the AI's actions are strictly controlled, preventing unintended file modifications or network access.

```mermaid
graph TD
    subgraph "Web Application"
        A[User clicks Apply Button] --> B{ApplyProvider.open(url, ...)}
        B --> C[router.push("/apply")]
        C --> D[Apply Page (UI)]
        D -- "User initiates prefill" --> E[/api/apply/prefill POST]
        E -- "User initiates fill for a field" --> F[/api/apply/fill POST]
    end

    subgraph "API Routes (Next.js)"
        E --> G{getSession(sessionId)}
        E --> H{resolveCli(cliId)}
        E --> I{readMemory()}
        E --> J{buildAnswerPrompt(title, fields, memory)}
        E --> K{runPlanner(cliId, spec, binPath, prompt, ...)}
        K -- "Streaming NDJSON logs & answers" --> D

        F --> G
        F --> H
        F --> J
        F --> K
        K -- "Streaming NDJSON logs & answer" --> D
    end

    subgraph "Core CLI (AI)"
        K --> L[AI CLI Process (e.g., Claude)]
        L -- "Uses tools based on scope" --> M[Filesystem (Read/Write)]
        L -- "Uses tools based on scope" --> N[Network (Fetch/Search)]
    end

    subgraph "Shared Libraries"
        J --> O[lib/apply/answer-prompt.mjs]
        K --> P[lib/apply/planner.ts]
        K --> Q[lib/extract-json-object.mjs]
        H --> R[lib/clis.ts]
        H --> S[lib/claude-invocation.mjs]
        S --> T[lib/worker-capabilities.mjs]
    end

    style A fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style E fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style F fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style L fill:#D4EDDA,stroke:#28A745,stroke-width:2px
```
Title: Web Apply and AI Prefill/Fill Flow
Sources:
- [web/src/app/api/apply/prefill/route.ts:19-125]()
- [web/src/app/api/apply/fill/route.ts:19-40]()
- [web/src/lib/apply/session.ts:1-10]()
- [web/src/lib/clis.ts:1-10]()
- [web/src/lib/career-ops.ts:1-10]()
- [web/src/lib/apply/answer-prompt.mjs:1-10]()
- [web/src/lib/apply/planner.ts:1-10]()
- [web/src/lib/extract-json-object.mjs:1-10]()
- [web/src/lib/worker-capabilities.mjs:1-10]()
- [web/src/lib/claude-invocation.mjs:1-263]()
- [web/tests/lib/worker-capabilities.test.mjs:1-136]()
- [web/tests/lib/claude-invocation.test.mjs:1-141]()

## AI Discovery and Explore Filters

The web application includes an "Explore" feature that allows users to discover job postings using AI-powered filters. This involves dynamically generating a `portals.yml` file for the core scanner.

### Filter Builder Component

The `FilterBuilder` component [web/src/components/explore/filter-builder.tsx:101-231]() provides a UI for users to define their job search criteria:

*   **Positive Keywords**: Roles to find (e.g., "AI platform", "ML infrastructure") [web/src/components/explore/filter-builder.tsx:123-127]().
*   **Negative Keywords**: Roles to exclude (e.g., "manager", "sales") [web/src/components/explore/filter-builder.tsx:130-132]().
*   **Recency**: Filter by posting date (e.g., "24h", "3d") [web/src/components/explore/filter-builder.tsx:135-157]().
*   **Sources (ATS)**: Select specific ATS platforms to scan [web/src/components/explore/filter-builder.tsx:160-169]().
*   **Location Filters**: Advanced filters for `allow`, `block`, `alwaysAllow`, and `blockHard` locations [web/src/components/explore/filter-builder.tsx:172-229]().

The `KeywordField` component [web/src/components/explore/filter-builder.tsx:33-89]() handles input for keywords, allowing users to add and remove chips, and supports pasting multiple keywords.

### Ephemeral Portals.yml Generation

The `web/src/lib/core/portals.ts` module is responsible for managing the `portals.yml` configuration for the scanner.

*   **`seedExploreFilters()`**: This function tolerantly reads the user's `portals.yml` and `config/profile.yml` to seed initial filter values for the Explore feature [web/src/lib/core/portals.ts:66-96](). It extracts `title_filter` and `location_filter` from `portals.yml` and `target_roles` from `profile.yml`.
    *   `profileTargetKeywords` [web/src/lib/profile-keywords.mjs:1-10]() is used to extract keywords from `profile.yml`. This function has a mirror in the web app to avoid build-time issues [tests/profile-keywords-parity.test.mjs:1-104]().
*   **`writeTempPortals(f: FilterLists)`**: This function takes the user-defined filters from the UI and serializes them into an ephemeral `portals.yml` file in the system's temporary directory [web/src/lib/core/portals.ts:37-41](). This temporary file is then used by the core CLI scanner, ensuring that the user's permanent `portals.yml` is not modified.
*   **`cleanupTempPortals(file: string)`**: A utility to remove the temporary `portals.yml` file [web/src/lib/core/portals.ts:43-49]().
*   **`serializePortals`**: This function, located in `web/src/lib/core/portals-serialize.mjs` [web/src/lib/core/portals-serialize.mjs:1-10](), converts the filter object into a YAML string suitable for `portals.yml`.

```mermaid
graph TD
    subgraph "Web UI"
        A[User interacts with FilterBuilder] --> B{ExploreFilters state}
        B -- "onChange" --> C[Explore Page]
    end

    subgraph "Web Application (Backend)"
        C -- "User initiates scan" --> D[/api/run POST (kind: "scan")]
        D --> E{seedExploreFilters()}
        E -- "Initial filters" --> B
        B -- "User-defined filters" --> F{writeTempPortals(filters)}
        F --> G[Ephemeral portals.yml file in /tmp]
    end

    subgraph "Core CLI"
        D --> H[scan.mjs CLI]
        H -- "CAREER_OPS_PORTALS env var" --> G
        H -- "Reads portals.yml" --> I[Filter job postings]
        I --> J[Return scan results]
    end

    subgraph "Shared Libraries"
        E --> K[lib/core/portals.ts]
        K --> L[lib/profile-keywords.mjs]
        F --> M[lib/core/portals-serialize.mjs]
    end

    style A fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style C fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style D fill:#D4EDDA,stroke:#28A745,stroke-width:2px
    style H fill:#D4EDDA,stroke:#28A745,stroke-width:2px
```
Title: AI Discovery and Explore Filter Flow
Sources:
- [web/src/components/explore/filter-builder.tsx:101-231]()
- [web/src/components/explore/filter-builder.tsx:33-89]()
- [web/src/lib/core/portals.ts:66-96]()
- [web/src/lib/profile-keywords.mjs:1-10]()
- [tests/profile-keywords-parity.test.mjs:1-104]()
- [web/src/lib/core/portals.ts:37-41]()
- [web/src/lib/core/portals.ts:43-49]()
- [web/src/lib/core/portals-serialize.mjs:1-10]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin-audit.mjs](plugin-audit.mjs)
- [plugins.mjs](plugins.mjs)
- [plugins/_engine.mjs](plugins/_engine.mjs)
- [plugins/apify/index.mjs](plugins/apify/index.mjs)
- [plugins/gmail/index.mjs](plugins/gmail/index.mjs)
- [plugins/notion/index.mjs](plugins/notion/index.mjs)
- [tests/plugin-audit.test.mjs](tests/plugin-audit.test.mjs)
- [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs](tests/plugin-run-isolation-and-gmail-dryrun.test.mjs)
- [tests/plugin-symlink-discovery.test.mjs](tests/plugin-symlink-discovery.test.mjs)
- [tests/plugins-config-preservation.test.mjs](tests/plugins-config-preservation.test.mjs)

</details>



The **Plugin System** is an opt-in integration layer designed to extend `career-ops` with capabilities that require authentication, API keys, or external service communication. While the core engine remains local-first and zero-key, plugins allow users to bridge their job search data with external tools like Notion, Gmail, or specialized scrapers without compromising the integrity of the core data contract [docs/PLUGINS.md:3-6]().

### Purpose and Philosophy
Plugins are strictly additive and follow a **fail-open** design: a malformed or missing plugin will log a warning but never crash the core system [plugins/_engine.mjs:14-17](). The system enforces a **Human-in-the-Loop** requirement; plugins are prohibited from performing auto-submissions or autonomous writes to the web-facing tracker [plugins/_engine.mjs:159-160]().

### System Architecture

The architecture separates discovery, validation, and execution into distinct phases managed by the `plugins/_engine.mjs` host.

#### Code Entity Map: Host to Plugin Interface
The following diagram illustrates how the CLI host interacts with plugin entities.

**Diagram: Plugin Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (CLI)"
        A["plugins.mjs"] -- "invokes" --> B["plugins/_engine.mjs"]
        B -- "reads" --> C["config/plugins.yml"]
        B -- "validates" --> D["manifest.json"]
    end

    subgraph "Plugin Entity Space"
        E["index.mjs"] -- "exports" --> F["Hooks"]
        F -- "ingest()" --> G["Job[]"]
        F -- "export(snapshot, ctx)" --> H["External API"]
        F -- "search(query, ctx)" --> G
    end

    B -- "loads" --> E
    G -- "written by engine to" --> I["data/pipeline.md"]
```
Sources: [plugins.mjs:12-17](), [plugins/_engine.mjs:109-125](), [plugins/_engine.mjs:151-160]()

### Trust Model & Registry
Career-ops uses a multi-tier trust model to balance flexibility with supply-chain security. Trust is derived from the filesystem location and the `plugins-registry/` catalog, rather than user-editable lockfiles [plugins/_registry.mjs:92-94]().

| Badge | Meaning | Logic |
| :--- | :--- | :--- |
| `📦 bundled` | Reviewed in-tree, auto-updated. | Lives in `plugins/` [plugins/_registry.mjs:93-94]() |
| `✓ approved` | Community plugin pinned to an exact SHA. | SHA matches `plugins-registry/<id>.json` [plugins/_registry.mjs:98]() |
| `⚠️ off-registry` | Installed from a repo at an unreviewed commit. | SHA mismatch with registry [plugins/_registry.mjs:97]() |
| `❓ unverified` | Locally installed, not in the registry. | No registry entry found [plugins/_registry.mjs:96]()

**Registry Enforcement**
The registry consists of individual JSON files per plugin in `plugins-registry/` [plugins/_registry.mjs:52-57](). The `plugin-registry-validate` workflow ensures that every entry points to a valid GitHub repository, a 40-hex commit SHA, and declares appropriate `allowedHosts` [plugins/_registry.mjs:116-136](), [.github/workflows/plugin-registry-validate.yml:36-43]().

Sources: [docs/PLUGINS.md:25-36](), [plugins/_registry.mjs:92-109]()

### Core Hook Types
Plugins interact with the system through five specific hook kinds [plugins/_engine.mjs:35]():

1.  **`provider`**: Integrates directly with `scan.mjs` to add new job source scrapers.
2.  **`ingest`**: Pulls new leads from external sources (e.g., Gmail labels).
3.  **`search`**: Queries external databases (e.g., Notion) for existing records.
4.  **`notify`**: Sends alerts based on pipeline changes.
5.  **`export`**: Mirrors a read-only snapshot of the tracker to external tools.

For technical details on implementing these hooks, see [Plugin Architecture & Development](#8.1).

### Bundled Plugins (Reference Seeds)
The codebase includes several "Reference Seeds" in the `plugins/` directory. These serve as stable, reviewed examples that users can copy to build maintained successors [docs/PLUGINS.md:74-77]().

*   **Notion (`plugins/notion/`)**: Mirrors the `applications.md` tracker to a Notion database and allows searching Notion for job leads [plugins/notion/index.mjs:7-15]().
*   **Gmail (`plugins/gmail/`)**: Extracts job URLs from emails under a specific label (e.g., "Job Leads") and adds them to the pipeline [plugins/gmail/index.mjs:7-14]().
*   **Apify (`plugins/apify/`)**: Connects to Apify actors for high-volume web scraping [plugins/apify/index.mjs:7-10]().

For a catalog of available community plugins, see [Bundled Plugins & Registry](#8.2).

### Security and Isolation
While plain ESM does not provide a hard sandbox, the engine enforces several safety layers:
*   **Restricted Egress**: Plugins must use `ctx.fetch`, which enforces the `allowedHosts` declared in the manifest [docs/PLUGINS.md:47-49]().
*   **Static Audit**: The `plugin-audit.mjs` script scans for forbidden modules like `child_process`, `worker_threads`, or direct `eval` calls [plugin-audit.mjs:20-26](), [plugin-audit.mjs:102-111]().
*   **Reserved Environment**: Plugins are blocked from declaring or accessing core secrets like `GEMINI_API_KEY` or `OPENAI_API_KEY` via their manifests [plugins/_engine.mjs:44-51]().
*   **Symlink Handling**: The plugin discovery mechanism correctly handles symlinked plugin directories, ensuring that plugins developed in separate checkouts can be integrated without issues, while also gracefully skipping dangling symlinks [tests/plugin-symlink-discovery.test.mjs:1-13](), [tests/plugin-symlink-discovery.test.mjs:91-133]().
*   **Configuration Preservation**: The system prevents accidental overwrites of `config/plugins.yml` if it is malformed, ensuring that user configurations are not lost due to parsing errors [tests/plugins-config-preservation.test.mjs:1-16](), [tests/plugins-config-preservation.test.mjs:69-81]().
*   **Dry Run Isolation**: The `dryRun` context flag ensures that plugins do not perform state-changing operations (e.g., saving processed IDs) when in dry-run mode [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs:59-103]().

Sources: [plugin-audit.mjs:95-114](), [plugins/_engine.mjs:37-51](), [tests/plugin-symlink-discovery.test.mjs:1-13](), [tests/plugin-symlink-discovery.test.mjs:91-133](), [tests/plugins-config-preservation.test.mjs:1-16](), [tests/plugins-config-preservation.test.mjs:69-81](), [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs:59-103]()

***

### Child Pages
*   [Plugin Architecture & Development](#8.1) — Detailed guide on the `manifest.json` schema, the `ctx` object, and building custom hooks.
*   [Bundled Plugins & Registry](#8.2) — Deep dive into specific bundled plugins and the process for getting a community plugin approved.

---

# Page: Plugin Architecture & Development

# Plugin Architecture & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin-audit.mjs](plugin-audit.mjs)
- [plugins.mjs](plugins.mjs)
- [plugins/_engine.mjs](plugins/_engine.mjs)
- [plugins/apify/index.mjs](plugins/apify/index.mjs)
- [plugins/gmail/index.mjs](plugins/gmail/index.mjs)
- [plugins/notion/index.mjs](plugins/notion/index.mjs)
- [tests/plugin-audit.test.mjs](tests/plugin-audit.test.mjs)
- [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs](tests/plugin-run-isolation-and-gmail-dryrun.test.mjs)
- [tests/plugin-symlink-discovery.test.mjs](tests/plugin-symlink-discovery.test.mjs)
- [tests/plugins-config-preservation.test.mjs](tests/plugins-config-preservation.test.mjs)

</details>



The CareerOps plugin system provides an opt-in, extensible layer for integrating with external services (e.g., Notion, Gmail, Apify) that require authentication or non-standard protocols. It is designed to be **fail-open** and **side-effect-free** for users who do not enable integrations, ensuring the core job discovery and evaluation engine remains lightweight and private.

## Overview & Design Invariants

The architecture is governed by several core principles to maintain system integrity:
*   **Zero Side Effects:** Importing the plugin engine [plugins/_engine.mjs:9-13]() must not read config or mutate `process.env`.
*   **Fail-Open:** Malformed manifests or crashing hooks log a warning and are skipped rather than crashing the core process [plugins/_engine.mjs:14-15]().
*   **Opt-in:** Plugins only load if explicitly enabled in `config/plugins.yml` and all `requiredEnv` variables are present [plugins/_engine.mjs:16-17]().
*   **Least-Privilege `ctx`**: The `ctx` object is a convenience, not a sandbox. Containment relies on code review for bundled plugins and user trust for `plugins.local/` [plugins/_engine.mjs:18-22]().
*   **Human-in-the-Loop:** The engine enforces a `humanInTheLoop: true` requirement in manifests to prevent fully autonomous application submission [plugins/_engine.mjs:159]().

### Natural Language to Code Entity Space

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Plugin Engine** | `plugins/_engine.mjs` | Handles discovery, validation, and hook execution. |
| **Plugin CLI** | `plugins.mjs` | The entrypoint for running non-provider hooks (ingest, export, etc.). |
| **Registry** | `plugins/_registry.mjs` | Manages known community plugins and versioning. |
| **Lock System** | `plugins/_lock.mjs` | Detects unauthorized modifications to plugin code. |
| **Audit Tool** | `plugin-audit.mjs` | Static analysis for community plugin safety. |

**Sources:** [plugins/_engine.mjs:1-25](), [plugins.mjs:1-17](), [plugin-audit.mjs:1-13]()

---

## Plugin Contract & Manifest

Every plugin must reside in its own directory and include a `manifest.json` following the `apiVersion: 1` schema.

### manifest.json Schema
| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Must match directory name; lowercase alphanumeric and hyphens [plugins/_engine.mjs:155](). |
| `apiVersion` | `number` | Must be `1` [plugins/_engine.mjs:157](). |
| `description` | `string` | Single-line summary of the plugin [plugins/_engine.mjs:158](). |
| `hooks` | `string[]` | List of supported hooks: `provider`, `ingest`, `search`, `notify`, `export` [plugins/_engine.mjs:160](). |
| `requiredEnv` | `string[]` | Environment variables that must be set in `.env` for the plugin to load [plugins/_engine.mjs:161](). |
| `optionalEnv` | `string[]` | Optional environment variables [plugins/_engine.mjs:162]().
| `allowedHosts` | `string[]` | Domain allowlist for the `ctx.fetch` guard [plugins/_engine.mjs:163](). |
| `entry` | `string` | Path to the ESM entrypoint (e.g., `index.mjs`) [plugins/_engine.mjs:164](). |
| `humanInTheLoop` | `boolean` | Must be `true` [plugins/_engine.mjs:159]().

**Sources:** [plugins/_engine.mjs:136-160]()

### The `ctx` Object
Plugins receive a context object (`ctx`) that provides scoped access to system resources:
*   **`ctx.fetch`**: A guarded fetch implementation that enforces the `allowedHosts` allowlist and follows a maximum of 5 redirects [plugins/_engine.mjs:30-55]().
*   **`ctx.env`**: A subset of `process.env` containing only the variables declared in the manifest [plugins/_engine.mjs:16-17]().
*   **`ctx.settings`**: Plugin-specific settings parsed from `config/plugins.yml`.
*   **`ctx.dryRun`**: A boolean flag indicating if the plugin should avoid side effects (e.g., updating cursors or pushing data) [plugins.mjs:123-145](), [plugins/gmail/index.mjs:142-143]().
*   **`ctx.log`**: A function for logging messages from the plugin [plugins/gmail/index.mjs:89]().

**Sources:** [plugins/_engine.mjs:16-17](), [plugins.mjs:123-145](), [plugins/gmail/index.mjs:89](), [plugins/gmail/index.mjs:142-143]()

---

## Hook Types & Data Flow

Plugins interact with CareerOps through specific lifecycle hooks.

### Hook Implementation Diagram

```mermaid
graph TD
    subgraph "Host Space (plugins.mjs / scan.mjs)"
        A["CLI Command: plugins.mjs run <id> <hook>"] -- "Invokes" --> B["plugins/_engine.mjs: runHook()"]
        B -- "Loads & Validates" --> C{"Plugin Manifest (manifest.json)"}
        C -- "If Valid" --> D["Imports Plugin Entry (index.mjs)"]
        D -- "Calls Hook with ctx" --> E["Plugin Logic (e.g., Notion, Gmail)"]
    end

    subgraph "Plugin Hook Types"
        E -- "Returns Job[]" --> Ingest["ingest: Pull leads from external source"]
        E -- "Returns Job[]" --> Search["search: Query external DB for leads"]
        E -- "Returns {pushed: N}" --> Export["export: Mirror tracker to external DB"]
        E -- "Returns Job[]" --> Provider["provider: Specialized scanner source (via scan.mjs)"]
    end

    subgraph "Data Persistence"
        Ingest --> F["plugins.mjs: appendToPipeline()"]
        Search --> F
        Export -- "Reads read-only snapshot" --> G["data/applications.md (snapshot)"]
        F --> H["data/pipeline.md (writes)"]
    end
```

**Sources:** [plugins.mjs:6-17](), [plugins.mjs:122-145](), [plugins/notion/index.mjs:65-113](), [plugins/gmail/index.mjs:71-145]()

### Hook Definitions
*   **`provider`**: Integrated into the `scan.mjs` pipeline. Used for keyed sources (e.g., Apify) [plugins/apify/index.mjs:173-179]().
*   **`ingest`**: Fetches new job leads (e.g., from a Gmail label) and returns them as a `Job[]` array [plugins/gmail/index.mjs:72-145]().
*   **`search`**: Queries an external database for specific job titles or keywords [plugins/notion/index.mjs:105-113]().
*   **`export`**: Pushes a read-only snapshot of the current tracker to an external service [plugins/notion/index.mjs:65-93]().

**Sources:** [plugins/apify/index.mjs:173-179](), [plugins/gmail/index.mjs:72-145](), [plugins/notion/index.mjs:105-113](), [plugins/notion/index.mjs:65-93]()

---

## Discovery & Security Mechanisms

### Plugin Discovery
The engine searches for plugins in two locations:
1.  `plugins/`: Bundled reference seeds [plugins/_engine.mjs:20-21]().
2.  `plugins.local/`: User-authored or private plugins.

Discovery supports directory symlinks (or Windows junctions), allowing developers to work on plugins from separate checkouts [tests/plugin-symlink-discovery.test.mjs:1-16](). The `pluginRoots` function determines these locations [plugins/_engine.mjs:20-21]().

### Tamper Detection (`_lock.mjs`)
To prevent "supply chain" style attacks on local files, the system maintains a lock file.
*   **`hashPluginTree`**: Generates a recursive SHA-256 hash of the plugin directory [plugins/_lock.mjs:31]().
*   **`readLock` / `writeLockEntry`**: Manages the expected hashes. If a plugin's code changes without an explicit user consent (via CLI), the engine will refuse to load it [plugins/_engine.mjs:31]().
*   **`diffPlugin`**: Compares the current plugin hash with the recorded hash to detect tampering [plugins/_lock.mjs:31]().
*   **`consentSurface`**: Records user consent for plugin changes [plugins/_lock.mjs:31]().

**Sources:** [plugins/_engine.mjs:20-21](), [plugins/_lock.mjs:31](), [tests/plugin-symlink-discovery.test.mjs:1-16]()

### Plugin Audit (`plugin-audit.mjs`)
A static analysis tool used to verify community plugins before installation. It lives at the repository root to avoid being subject to its own checks [plugin-audit.mjs:1-13](). It enforces:
*   **Dependency-free:** Plugins must only use relative imports or allowlisted `node:` builtins (e.g., `node:crypto`, `node:path`) [plugin-audit.mjs:99-104]().
*   **Egress Control:** Forbids direct use of `fetch`, `XMLHttpRequest`, or `node:net`. Egress must go through `ctx.fetch` [plugin-audit.mjs:106-108]().
*   **No Spawning:** Forbids `child_process` or `worker_threads` [plugin-audit.mjs:20-26]().
*   **No Dynamic Code Execution:** Forbids `eval()` or `new Function()` [plugin-audit.mjs:109]().
*   **No Native Escape Hatches:** Forbids `process.binding` or `process.dlopen` [plugin-audit.mjs:110]().
*   **Firewall Phrases:** Checks for commercial or monetization wording [plugin-audit.mjs:111]().

**Sources:** [plugin-audit.mjs:1-13](), [plugin-audit.mjs:20-26](), [plugin-audit.mjs:99-111]()

---

## Implementation Example: Gmail Ingest

The Gmail plugin demonstrates the standard pattern for an `ingest` hook. It uses `ctx.fetch` for API calls and `ctx.env` for credentials, and respects `ctx.dryRun` to prevent state changes during a dry run [plugins/gmail/index.mjs:142-143]().

```mermaid
sequenceDiagram
    participant CLI as plugins.mjs
    participant Engine as plugins/_engine.mjs
    participant Gmail as plugins/gmail/index.mjs
    participant API as Gmail API
    participant FS as File System

    CLI->>Engine: runHook('ingest', { pluginId: 'gmail', dryRun: true })
    Engine->>Gmail: ingest(ctx)
    Gmail->>Gmail: Access ctx.env (GMAIL_CLIENT_ID, etc.)
    Gmail->>Gmail: Access ctx.settings (label, days_back)
    Gmail->>API: ctx.fetch(TOKEN_URL)
    API-->>Gmail: access_token
    Gmail->>API: ctx.fetch(GMAIL_API/messages?q=...)
    API-->>Gmail: message_ids
    Gmail->>FS: loadProcessedIds() from data/gmail-state.json
    loop For each message
        Gmail->>API: ctx.fetch(GMAIL_API/messages/<id>?format=full)
        API-->>Gmail: message_details
        Gmail->>Gmail: Extract URLs, subject, check authenticity
        Gmail->>Gmail: Add Job objects to results
        Gmail->>Gmail: Add message ID to processedIds
    end
    alt If NOT ctx.dryRun
        Gmail->>FS: saveProcessedIds() to data/gmail-state.json
    else If ctx.dryRun
        Gmail->>Gmail: Skip saving processed IDs
    end
    Gmail-->>Engine: return Job[]
    Engine-->>CLI: return results
    CLI->>CLI: appendToPipeline(PIPELINE_PATH)
```

**Sources:** [plugins/gmail/index.mjs:27-29](), [plugins/gmail/index.mjs:72-145](), [plugins.mjs:31](), [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs:59-68]()

---

# Page: Bundled Plugins & Registry

# 8.2 Bundled Plugins & Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/plugin-registry.md](.github/PULL_REQUEST_TEMPLATE/plugin-registry.md)
- [.github/workflows/plugin-registry-validate.yml](.github/workflows/plugin-registry-validate.yml)
- [.github/workflows/web-ci.yml](.github/workflows/web-ci.yml)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [docs/PLUGIN_REVIEW.md](docs/PLUGIN_REVIEW.md)
- [plugin-audit.mjs](plugin-audit.mjs)
- [plugins-registry/docx.json](plugins-registry/docx.json)
- [plugins-registry/markdown.json](plugins-registry/markdown.json)
- [plugins.mjs](plugins.mjs)
- [plugins/_engine.mjs](plugins/_engine.mjs)
- [plugins/_registry.mjs](plugins/_registry.mjs)
- [plugins/apify/index.mjs](plugins/apify/index.mjs)
- [plugins/gmail/index.mjs](plugins/gmail/index.mjs)
- [plugins/notion/index.mjs](plugins/notion/index.mjs)
- [tests/plugin-audit.test.mjs](tests/plugin-audit.test.mjs)
- [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs](tests/plugin-run-isolation-and-gmail-dryrun.test.mjs)
- [tests/plugin-symlink-discovery.test.mjs](tests/plugin-symlink-discovery.test.mjs)
- [tests/plugins-config-preservation.test.mjs](tests/plugins-config-preservation.test.mjs)
- [validate-plugin-registry.mjs](validate-plugin-registry.mjs)

</details>



The career-ops plugin system provides an opt-in layer for integrations requiring API keys or external network access. While the core discovery engine remains "zero-key," the plugin layer allows users to connect their job search to services like Notion, Gmail, and specialized job boards. This system is divided into **Bundled Plugins** (shipped with the core) and the **Plugin Registry** (a curated catalog of community-maintained integrations).

## Plugin Categories & Trust Model

The system enforces a strict trust model based on the source of the plugin code. Trust is classified during discovery to inform the user of the review status of the code they are executing.

| Badge | Source | Review Status |
| :--- | :--- | :--- |
| `📦 bundled` | `plugins/` | Reviewed in-tree; auto-updated with the core. |
| `✓ approved` | `plugins.local/` | Registry entry exists; installed SHA matches the pinned, reviewed commit. |
| `⚠️ off-registry` | `plugins.local/` | In registry, but local files differ from the approved commit. |
| `❓ unverified` | `plugins.local/` | Not in registry; user is trusting the author directly. |

Sources: `[plugins/_registry.mjs:92-109]()`, `[docs/PLUGINS.md:25-35]()`

## Bundled Plugins (Reference Seeds)

Bundled plugins live in the `plugins/` directory. They serve as "Reference Seeds"—stable, reviewed examples that provide baseline functionality. They are intentionally kept minimal to reduce maintenance overhead in the core.

### 1. Notion (`plugins/notion/`)
Mirrors the local `applications.md` tracker to a Notion database.
- **Export Hook**: Performs a one-way sync (upsert) from the local tracker to Notion `[plugins/notion/index.mjs:65-93]()`.
- **Search Hook**: Reads records from a Notion database and returns them as `Job[]` objects for the pipeline `[plugins/notion/index.mjs:105-112]()`.
- **Data Integrity**: Uses `parseScore` to strip Markdown formatting (e.g., `**4.2/5**`) before syncing to Notion numeric fields `[plugins/notion/index.mjs:51-54]()`.

### 2. Gmail (`plugins/gmail/`)
Pulls job leads from a specific Gmail label into the `pipeline.md`.
- **Ingest Hook**: Uses OAuth2 to fetch messages from a user-defined label (default: "Job Leads") `[plugins/gmail/index.mjs:72-101]()`.
- **Security**: Implements `isAuthenticEmail` to skip spoofed or unauthenticated emails based on DMARC/headers `[plugins/gmail/index.mjs:121-125]()`.
- **State Tracking**: Persists `processed_message_ids` to `data/gmail-state.json` to avoid duplicate ingestion `[plugins/gmail/index.mjs:29-68]()`.

### 3. Apify (`plugins/apify/`)
Enables high-volume scanning via Apify Actors. This plugin is unique as it is permitted to use its own pinned client library rather than the generic `ctx.fetch` `[plugin-audit.mjs:7-8]()`.

Sources: `[plugins/notion/index.mjs:1-15]()`, `[plugins/gmail/index.mjs:1-19]()`, `[plugins/apify/index.mjs:1-15]()`

## Plugin Registry (`plugins-registry/`)

The registry is a curated collection of JSON manifests, where each file represents a community plugin pinned to a specific Git commit (SHA).

### Registry Manifest Structure
Each entry in `plugins-registry/<id>.json` must define:
- `repo`: The GitHub repository URL.
- `sha`: The exact 40-hex commit hash reviewed by maintainers.
- `hooks`: The capabilities requested (e.g., `ingest`, `search`).
- `allowedHosts`: An allowlist for network egress via `ctx.fetch`.
- `supersedesBundled`: A boolean that, if true, grants this plugin precedence over a bundled plugin with the same ID `[plugins/_registry.mjs:116-136]()`.

### The Successor Pattern
To prevent core bloat, feature requests for bundled plugins are directed to the community. An author can publish a "maintained successor" (e.g., `career-ops-plugin-gmail`) that shadows the bundled version.
1. The engine identifies successors via `resolveSuccessorIds` `[plugins.mjs:98-99]()`.
2. If an approved successor is installed, the engine grants it precedence, effectively replacing the bundled seed `[docs/PLUGINS.md:79-96]()`.

Sources: `[plugins/_registry.mjs:116-136]()`, `[plugins.mjs:98-99]()`, `[docs/PLUGINS.md:79-96]()`

## Plugin Validation & Safety

### Static Audit (`plugin-audit.mjs`)
Community plugins undergo a static safety scan during registration and installation. The auditor flags:
- **Forbidden Modules**: Imports like `child_process`, `worker_threads`, or `playwright` `[plugin-audit.mjs:20-26]()`.
- **Direct Egress**: Usage of global `fetch`, `XMLHttpRequest`, or `WebSocket` (plugins must use `ctx.fetch`) `[plugin-audit.mjs:106-108]()`.
- **Code Execution**: Usage of `eval()` or `new Function()` `[plugin-audit.mjs:109]()`.

Sources: `[plugin-audit.mjs:20-26]()`, `[plugin-audit.mjs:106-108]()`, `[plugin-audit.mjs:109]()`

### CI Workflow (`plugin-registry-validate.yml`)
Every PR to the registry triggers a deep validation:
1. **Shape Gate**: Ensures the JSON matches the schema and filename equals `<id>.json` `[validate-plugin-registry.mjs:19-29]()`.
2. **Deep Audit**: Clones the plugin at the pinned SHA and runs `auditRegistryEntry` in a sandbox `[validate-plugin-registry.mjs:51-59]()`.
3. **One Plugin Per PR**: Enforces atomic changes to the registry for easier auditing `[.github/workflows/plugin-registry-validate.yml:62-63]()`.

Sources: `[validate-plugin-registry.mjs:19-29]()`, `[validate-plugin-registry.mjs:51-59]()`, `[.github/workflows/plugin-registry-validate.yml:62-63]()`

## Data Flow: Plugin Execution

The following diagram illustrates how the `plugins.mjs` host orchestrates a plugin hook while maintaining the system/user data boundary.

**Plugin Hook Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "plugins.mjs"
    participant Engine as "plugins/_engine.mjs"
    participant Lock as "plugins/_lock.mjs"
    participant Plugin as "Plugin index.mjs"
    participant Data as "data/pipeline.md"

    CLI->>Engine: discoverPlugins()
    Engine->>Lock: readLock()
    Lock-->>CLI: Verify SHA (Tamper Detection)
    CLI->>Plugin: runHook(ctx, args)
    Note over Plugin: Uses ctx.fetch (egress-guarded)
    Plugin-->>CLI: Returns Job[]
    CLI->>CLI: sanitizeJob(job)
    CLI->>Data: appendToPipeline(sanitizedJobs)
```
Sources: `[plugins.mjs:46-56]()`, `[plugins.mjs:122-145]()`, `[plugins/_engine.mjs:9-21]()`

## System Integration

The plugin engine is designed to be side-effect-free at import time, ensuring that `scan.mjs` remains fast even if many plugins are installed.

**Natural Language to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Discovery"]
        B["Trust Verification"]
        C["Configuration"]
        D["Execution Host"]
    end

    subgraph "Code Entity Space"
        A --> A1["discoverPlugins() in plugins/_engine.mjs"]
        B --> B1["classifySource() in plugins/_registry.mjs"]
        B --> B2["hashPluginTree() in plugins/_lock.mjs"]
        C --> C1["config/plugins.yml"]
        C --> C2["loadPluginConfig() in plugins/_engine.mjs"]
        D --> D1["plugins.mjs (CLI Entry)"]
        D --> D2["runHook() in plugins/_engine.mjs"]
    end
```
Sources: `[plugins.mjs:1-17]()`, `[plugins/_engine.mjs:26-35]()`, `[plugins/_registry.mjs:82-91]()`

---

# Page: System Maintenance & CI/CD

# System Maintenance & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [test-all.mjs](test-all.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)

</details>



This section provides a high-level overview of how the **career-ops** ecosystem maintains itself through automated updates, ensures quality via a multi-layered test suite, and manages its release lifecycle using GitHub Actions.

The system is designed with a strict **Data Contract** that separates "System Layer" files (logic, templates, and core scripts) from "User Layer" files (personal CVs, trackers, and configuration). This separation allows for seamless updates without risking user PII or customizations. [AGENTS.md:9-15]()

## System Update Mechanism

The system includes a self-updating engine, `update-system.mjs`, which synchronizes the local installation with the upstream repository. It uses a **self-reexec pattern** to ensure that even the updater itself can be updated safely during a run. [update-system.mjs:30-37]()

### Core Logic & Safety
*   **Path Allowlisting**: Only files defined in `SYSTEM_PATHS` and `BOOTSTRAP_PATHS` are updated [update-system.mjs:128-156](). User files like `cv.md` or `config/profile.yml` are explicitly ignored [update-system.mjs:7-8](). The `DATA_CONTRACT.md` provides a comprehensive list of user-layer files that are never auto-updated. [DATA_CONTRACT.md:5-50]()
*   **Atomic Materialization**: Updates are applied by checking out files into a temporary state and then moving them into place to prevent partial failures.
*   **Local Modification Detection**: If a system file has been edited locally, the updater detects the mismatch and preserves the local version as a `.bak` file unless `--force` is used [update-system.mjs:13-16](). The `.gitignore` file also includes patterns to ignore various backup files, ensuring they are not accidentally committed. [.gitignore:108-110]()
*   **Rollback**: The system creates a backup branch (e.g., `backup-pre-update-vX.Y.Z`) before applying changes, allowing for immediate recovery via `node update-system.mjs rollback` [update-system.mjs:17]().

For a deep dive into the update logic, see **[Self-Update System](#9.1)**.

**Sources:** [update-system.mjs:1-38](), [DATA_CONTRACT.md:1-5](), [.gitignore:108-110]()

---

## Test Suite & Quality Gates

Quality is enforced through `test-all.mjs`, a comprehensive runner that discovers and executes tests across the entire codebase. New tests are designed to be auto-discovered by placing them in `tests/**/*.test.mjs` files, avoiding merge conflicts from editing a central test file. [test-all.mjs:21-33]()

### Test Categories
*   **Syntax & Integrity**: Validates that all `.mjs` files are syntactically correct and follow project conventions.
*   **Hermetic Execution**: Tests are run in isolated environments to ensure they don't depend on or modify the user's actual data. Helpers like `hermeticGitEnv` [test-all.mjs:58]() assist in this.
*   **Visual Regression**: Uses Playwright to verify that CV PDF generation remains visually consistent.
*   **Migration Safety**: A specialized suite, `updater-migration-tests.mjs`, ensures that new versions of the system can be pulled by older versions of the updater without breaking the installation [updater-migration-tests.mjs:3-8](). This suite also includes cleanup logic to prevent test fixtures from interfering with subsequent runs. [tests/updater-migration-fixture-cleanup.test.mjs:1-21]()

For details on writing and running tests, see **[Test Suite & Quality Gates](#9.2)**.

**Sources:** [test-all.mjs:1-34](), [updater-migration-tests.mjs:1-13](), [tests/updater-migration-fixture-cleanup.test.mjs:1-21]()

---

## CI/CD Pipeline & Releases

The project uses GitHub Actions to automate testing and the release process.

### Workflow Overview
*   **Continuous Integration (`test.yml`)**: Runs the full test suite across Ubuntu, macOS, and Windows for every Pull Request. It also includes a `cv-visual` job for PDF rendering checks.
*   **Automated Releases (`release.yml`)**: Uses `release-please` to manage versioning, generate changelogs, and publish the `scaffolder` package to npm.
*   **Security & Maintenance**: Includes CodeQL scanning, Renovate for dependency updates, and SBOM (Software Bill of Materials) generation.

### Entity Mapping: Release & Test Infrastructure

The following diagram bridges the high-level CI/CD concepts to the specific files and workflows that implement them.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        test_yml["test.yml"]
        release_yml["release.yml"]
        codeql_yml["codeql.yml"]
    end

    subgraph "Core Code Entities"
        test_all_mjs["test-all.mjs"]
        update_system_mjs["update-system.mjs"]
        upgrade_tests_mjs["upgrade-tests.mjs"]
        release_please_config_json["release-please-config.json"]
    end

    test_yml -->|Invokes| test_all_mjs
    test_yml -->|Invokes| upgrade_tests_mjs
    release_yml -->|Reads config from| release_please_config_json
    release_yml -->|Manages versions for| update_system_mjs
```

For detailed workflow documentation, see **[GitHub Actions Workflows & Release Process](#9.3)**.

**Sources:** [.github/workflows/test.yml:1-48](), [.github/workflows/release.yml:1-25](), [release-please-config.json:1-7]()

---

## Deployment & Environments

While primarily a local-first tool, **career-ops** supports containerized environments for consistent execution and dashboard hosting.

*   **Docker**: A `Dockerfile` and `docker-compose.yml` are provided for users who prefer not to install Node.js or Go locally.
*   **The `cops` Wrapper**: A shell utility that simplifies running commands inside the container environment.
*   **Project Root Resolution**: The system is designed to resolve its `PROJECT_ROOT` dynamically, ensuring that scripts and data paths are correctly located even when run from a nested checkout or subdirectory. [AGENTS.md:19-23]()

### Entity Mapping: Environment Setup

This diagram shows how system scripts interact with deployment configurations.

```mermaid
graph LR
    subgraph "System Operations"
        ContainerSetup["Container Setup"]
        PrerequisiteCheck["Prerequisite Check"]
        SystemUpdate["System Update"]
        ProjectRootResolution["Project Root Resolution"]
    end

    subgraph "Code Entities"
        Dockerfile["Dockerfile"]
        doctor_mjs["doctor.mjs"]
update_system_mjs["update-system.mjs"]
        AGENTS_md["AGENTS.md"]
    end

    ContainerSetup --- Dockerfile
    PrerequisiteCheck --- doctor_mjs
    SystemUpdate --- update_system_mjs
    ProjectRootResolution --- AGENTS_md
```

For container guidance, see **[Docker & Containerized Deployment](#9.4)**.

**Sources:** [docs/SCRIPTS.md:59-67](), [AGENTS.md:19-23]()

---

# Page: Self-Update System

# Self-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [config/local-paths.example.txt](config/local-paths.example.txt)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [test-all.mjs](test-all.mjs)
- [tests/gitignore-reconcile.test.mjs](tests/gitignore-reconcile.test.mjs)
- [tests/updater-local-paths.test.mjs](tests/updater-local-paths.test.mjs)
- [tests/updater-local-system-edits.test.mjs](tests/updater-local-system-edits.test.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)
- [validate-system-paths-coverage.mjs](validate-system-paths-coverage.mjs)

</details>



The **Self-Update System** is a safety-first automation layer designed to keep the `career-ops` engine up to date while strictly preserving user-owned data. It operates on a two-layer data contract, distinguishing between **System Layer** files (scripts, modes, templates) and the **User Layer** (CV, profile, tracker, reports) [update-system.mjs:6-7]().

## Overview & Safety Philosophy

The updater is designed to be "self-healing" and resilient to environment-specific quirks, such as cloud-evicted working trees (iCloud/OneDrive) or Windows symlink limitations [update-system.mjs:113-116]().

### Key Safety Mechanisms:
*   **Atomic Materialization**: Ensures that critical entrypoints (like agent skills) are materialized from pointers to full files, especially on Windows.
*   **Self-Reexec Pattern**: The updater can update itself. It checks out the new `update-system.mjs` first, then re-executes the process using the new logic to complete the rest of the update [update-system.mjs:30-38]().
*   **Git Toplevel Guard**: Prevents operations if the current working directory is not the root of the git repository, avoiding accidental escapes into parent directories [updater-migration-tests.mjs:48-55]().
*   **Rollback**: Automatically creates a timestamped backup branch (e.g., `backup-pre-update-v1.9.0-...`) before applying changes, allowing for immediate restoration via `node update-system.mjs rollback` [update-system.mjs:17-91]().

## Data Contract Enforcement

The system relies on three allowlists to determine which files are eligible for modification.

| List Name | Scope | Behavior |
|:---|:---|:---|
| `SYSTEM_PATHS` | Modes, scripts, dashboard, templates, docs. | **Overwritten** during update to match upstream `main` [update-system.mjs:128-156](). |
| `USER_PATHS` | `cv.md`, `config/profile.yml`, `data/`, `reports/`, `interview-prep/`. | **Never touched** by the updater [DATA_CONTRACT.md:5-7](). |
| `BOOTSTRAP_PATHS` | Core files needed for the self-reexec jump. | Checked out first during the update lifecycle [update-system.mjs:30-34](). |

### Fork-Local Paths
Users or forks can declare additional files to be treated as "User Layer" by listing them in `config/local-paths.txt`. This prevents the updater from flagging these files as "orphans" or attempting to overwrite them if they happen to collide with future upstream filenames [validate-system-paths-coverage.mjs:40-46]() [DATA_CONTRACT.md:15]().

Sources: [update-system.mjs:128-156](), [DATA_CONTRACT.md:5-50](), [validate-system-paths-coverage.mjs:40-54]().

## Update Lifecycle

The update process is triggered either via the CLI (`node update-system.mjs apply`) or the interactive agent mode (`/career-ops update`) [.agents/skills/career-ops/SKILL.md:85]().

### 1. Verification & Manifest Check
The system fetches the latest `VERSION` and `main` branch from the canonical repository [update-system.mjs:104-106](). It compares the local `SYSTEM_PATHS` against the target manifest. Any file tracked in the repository that is not covered by `SYSTEM_PATHS`, `USER_PATHS`, or `local-paths.txt` is considered a coverage gap and will fail the pre-flight check [validate-system-paths-coverage.mjs:7-11]().

### 2. The Reexec Jump
To avoid `ERR_MODULE_NOT_FOUND` errors when the updater's own dependencies change, the system uses an authenticated re-execution marker. The `createReexecMarker()` function generates a temporary directory and a cryptographically secure token, writing it to a marker file [update-system.mjs:43-48](). The parent process then re-executes the child process with environment variables `CAREER_OPS_UPDATE_REEXEC_MARKER` and `CAREER_OPS_UPDATE_REEXEC_TOKEN` set [update-system.mjs:51-52](). The child process calls `consumeReexecMarker()` to validate the token and delete the marker, ensuring the re-execution is legitimate and not a forged attempt [update-system.mjs:54-78]().

#### Reexec Data Flow
```mermaid
sequenceDiagram
    participant P as Parent Process (Old Updater)
    participant FS as File System
    participant C as Child Process (New Updater)

    Note over P: node update-system.mjs apply
    P->>FS: createReexecMarker() (tmp dir + random token) [update-system.mjs:43-48]()
    P->>FS: git checkout main -- update-system.mjs
    P->>C: spawnSync(node update-system.mjs apply)
    Note over C: Env: CAREER_OPS_UPDATE_REEXEC_MARKER, CAREER_OPS_UPDATE_REEXEC_TOKEN [update-system.mjs:51-52]()
    C->>FS: consumeReexecMarker() [update-system.mjs:54-78]()
    FS-->>C: Validates token & deletes marker
    C->>FS: Perform full SYSTEM_PATHS checkout
    C-->>P: Exit 0
```
Sources: [update-system.mjs:30-78](), [updater-migration-tests.mjs:167-171]().

### 3. Materialization & `.bak` Preservation
*   **Locally-Modified Detection**: The `locallyModifiedSystemFiles()` function identifies system files that have been modified locally by comparing the current working tree against the `upstream` branch's content [tests/updater-local-system-edits.test.mjs:77](). If a system file (e.g., a core script) has been modified locally, the updater will refuse to overwrite it unless the `--force` flag is provided [update-system.mjs:13-16]().
*   **Backup Preservation**: When overwriting, the system can preserve the old version as a `.bak` file to prevent loss of local "hacks" [.gitignore:109-110]().
*   **`.gitignore` Reconciliation**: The `reconcileGitignore()` function ensures that system-owned `.gitignore` rules are appended to the user's `.gitignore` file without overwriting or reordering any user-authored rules [tests/gitignore-reconcile.test.mjs:18](). This is crucial because `.gitignore` is a system file that users frequently customize [validate-system-paths-coverage.mjs:81-87]().
*   **Skill Entrypoints**: Pointers in `.claude/skills/` or `.opencode/skills/` are materialized into full files to ensure compatibility with agent environments that do not support symlinks.

## Interactive Reconciler (Agent Mode)

When running through an AI Agent (e.g., Claude Code), the `AGENTS.md` and `CLAUDE.md` instructions guide the agent to perform post-update cleanup that the raw script cannot do safely. This includes restoring custom instructions and reconciling archetypes.

#### Agent Update Logic
```mermaid
graph TD
    A[Start /career-ops update] --> B{node update-system.mjs check}
    B -- "Update Available" --> C{git diff --stat SYSTEM_PATHS}
    C --> D{Compatibility Check}
    D -- "Archetypes Changed" --> E[Warn user about _profile.md mismatch]
    D --> F{Ask for Confirmation}
    F -- "Yes" --> G[node update-system.mjs apply --confirm]
    G --> H[Restore CLAUDE.md custom instructions]
    H --> I[node doctor.mjs]
    I --> J[Reconcile _profile.md archetypes]
    J --> K[Success Message]
```
Sources: [AGENTS.md:1-52](), [CLAUDE.md:1-3]().

## Testing & Quality Gates

The updater is protected by a specialized test suite to ensure that version migrations never result in data loss.

*   **`updater-migration-tests.mjs`**: Validates that the `apply` command requires explicit confirmation and that the re-exec marker cannot be forged [updater-migration-tests.mjs:74-82](), [updater-migration-tests.mjs:136-146](). It also sets up a temporary git repository to test `update-system.mjs` in isolation [updater-migration-tests.mjs:42-85]().
*   **`validate-system-paths-coverage.mjs`**: A structural check ensuring every single file in the repository is accounted for in the system/user split [validate-system-paths-coverage.mjs:7-15](). This script ensures that no tracked file is accidentally left out of the update mechanism.
*   **`updater-local-system-edits.test.mjs`**: Provides behavioral coverage for the local modification detector, ensuring that user edits to system files are correctly identified and reported before being overwritten [tests/updater-local-system-edits.test.mjs:1-10]().
*   **`tests/gitignore-reconcile.test.mjs`**: Specifically tests the `reconcileGitignore()` function, verifying that user-authored `.gitignore` rules are preserved while system rules are correctly appended [tests/gitignore-reconcile.test.mjs:1-18]().
*   **`upgrade-tests.mjs`**: Simulates a full upgrade from the "newest old release" to the current commit, verifying that `cv.md` and `applications.md` remain identical post-upgrade [docs/SCRIPTS.md:57]().

Sources: [updater-migration-tests.mjs:3-8](), [validate-system-paths-coverage.mjs:1-15](), [docs/SCRIPTS.md:57](), [tests/updater-local-system-edits.test.mjs:1-10](), [tests/gitignore-reconcile.test.mjs:1-18]().

---

# Page: Test Suite & Quality Gates

# Test Suite & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [intake.mjs](intake.mjs)
- [lib/local-today.mjs](lib/local-today.mjs)
- [lib/mjs-files.mjs](lib/mjs-files.mjs)
- [mark-pdf-ready.mjs](mark-pdf-ready.mjs)
- [providers/README.md](providers/README.md)
- [providers/recruitee.mjs](providers/recruitee.mjs)
- [providers/smartrecruiters.mjs](providers/smartrecruiters.mjs)
- [scripts/check-syntax.mjs](scripts/check-syntax.mjs)
- [seed-fixture.mjs](seed-fixture.mjs)
- [set-status-tests.mjs](set-status-tests.mjs)
- [set-status.mjs](set-status.mjs)
- [test-all.mjs](test-all.mjs)
- [tests/README.md](tests/README.md)
- [tests/helpers.mjs](tests/helpers.mjs)
- [tests/hermetic-git-env.test.mjs](tests/hermetic-git-env.test.mjs)
- [tests/main-guard-convention.test.mjs](tests/main-guard-convention.test.mjs)
- [tests/mark-pdf-ready.test.mjs](tests/mark-pdf-ready.test.mjs)
- [tests/mjs-files.test.mjs](tests/mjs-files.test.mjs)
- [tests/mojibake-canary.test.mjs](tests/mojibake-canary.test.mjs)
- [tests/providers/recruitee.test.mjs](tests/providers/recruitee.test.mjs)
- [tests/providers/smartrecruiters.test.mjs](tests/providers/smartrecruiters.test.mjs)
- [tests/root-tests-registration.test.mjs](tests/root-tests-registration.test.mjs)
- [tests/run-failure-diagnostics.test.mjs](tests/run-failure-diagnostics.test.mjs)
- [tests/set-status-help-flag.test.mjs](tests/set-status-help-flag.test.mjs)
- [tests/set-status-json-output.test.mjs](tests/set-status-json-output.test.mjs)
- [tests/shell-discovery.test.mjs](tests/shell-discovery.test.mjs)
- [tests/tracker-utils.test.mjs](tests/tracker-utils.test.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [tests/utc-day-window.test.mjs](tests/utc-day-window.test.mjs)
- [tests/verify-pipeline-control-bytes.test.mjs](tests/verify-pipeline-control-bytes.test.mjs)
- [tracker-writer-lock-tests.mjs](tracker-writer-lock-tests.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)
- [validate-untrusted-content-coverage.mjs](validate-untrusted-content-coverage.mjs)
- [web/src/lib/clean-chips.mjs](web/src/lib/clean-chips.mjs)
- [web/tests/lib/clean-chips.test.mjs](web/tests/lib/clean-chips.test.mjs)

</details>



The `career-ops` test suite is a multi-layered quality assurance system designed to ensure system integrity, data contract compliance, and script reliability across different operating systems. It operates without external testing frameworks to remain runnable on fresh clones with zero dependencies beyond Node.js.

## Overview & Execution Flow

The primary entry point is `test-all.mjs`, which orchestrates syntax validation, hermetic script execution, and auto-discovery of modular test suites.

### The test-all.mjs Orchestrator
`test-all.mjs` implements a tiered execution model:
1.  **Syntax Pool:** Validates every `.mjs` file in the repository (discovered via `lib/mjs-files.mjs`) to ensure no syntax errors exist [test-all.mjs:7](). This is handled by `collectMjsFiles` [test-all.mjs:61]().
2.  **Hermetic Script Execution:** Runs core scripts in temporary, isolated directories to verify they handle fresh installs correctly [test-all.mjs:91-95](). This involves creating a temporary directory using `mkdtempSync` [test-all.mjs:38] and executing scripts within it.
3.  **Auto-Discovery:** Scans the `tests/` directory for `*.test.mjs` files and executes them in-process [test-all.mjs:108-118](). The `discoverTests` function handles this recursive discovery [test-all.mjs:110-129]().
4.  **Data Contract Enforcement:** Verifies that system updates do not touch user-protected files [test-all.mjs:7](). This is primarily handled by `updater-migration-tests.mjs`.

### Discovery vs. Node:test
The suite handles two types of tests within the `tests/` directory:
*   **In-Process Suites:** Discovered files that use the `pass()`/`fail()` helpers from `tests/helpers.mjs`. These share the global counter and exit logic [test-all.mjs:135-141]().
*   **node:test Suites:** Native Node.js test files. `test-all.mjs` detects these and allows them to report through the native runner while ensuring their exit codes are captured [test-all.mjs:143-145](), [tests/helpers.mjs:97-100](). The `finish()` function in `tests/helpers.mjs` explicitly checks `process.exitCode` to account for `node:test` failures [tests/helpers.mjs:98]().

**Diagram: Test Execution & Discovery Flow**
```mermaid
graph TD
    subgraph "test-all.mjs (Orchestrator)"
        START["Start Suite"] --> SYNTAX["1. Syntax Gate (collectMjsFiles)"]
        SYNTAX --> SCRIPTS["2. Hermetic Script Runs (run in .tmp-script-test-*)"]
        SCRIPTS --> DISCOVER["3. discoverTests(tests/)"]
    end

    subgraph "Discovery Logic"
        DISCOVER --> TYPE_CHECK{"Check File Content"}
        TYPE_CHECK -- "process.exit() found" --> FAIL_LOUD["Fail: Must use helpers.mjs"]
        TYPE_CHECK -- "node:test found" --> SPAWN_NODE["Spawn node --test"]
        TYPE_CHECK -- "Standard .test.mjs" --> IMPORT_IN_PROCESS["Dynamic Import & Run"]
    end

    subgraph "Quality Gates"
        IMPORT_IN_PROCESS --> HELPERS["tests/helpers.mjs Counters"]
        SPAWN_NODE --> EXIT_CODE["Capture process.exitCode"]
        HELPERS --> FINISH["finish()"]
        EXIT_CODE --> FINISH
    end
```
Sources: [test-all.mjs:103-145](), [tests/helpers.mjs:82-111](), [tests/mjs-files.test.mjs:97-102]()

---

## Shared Testing Infrastructure

To maintain consistency across disparate test files, the system relies on `tests/helpers.mjs` for environment normalization and assertions.

### tests/helpers.mjs
This module provides the "no-framework" assertion engine. It tracks `passed`, `failed`, and `warnings` counters globally [tests/helpers.mjs:38-40]().

Key functions include:
*   `run(cmd, args, opts)`: Executes a command with a default 30s timeout and returns stdout [tests/helpers.mjs:26-36](). The `DEFAULT_SCRIPT_TIMEOUT_MS` constant defines this timeout [tests/helpers.mjs:37]().
*   `rmSync(target, opts)`: A robust wrapper for file removal that handles Windows `EPERM` locks using linear backoff and retries [tests/helpers.mjs:23](). This is a wrapper around Node's `fs.rmSync` with `maxRetries` and `retryDelay` options [tests/helpers.mjs:23-24]().
*   `hermeticGitEnv()`: Provides a Git environment isolated from the user's global `.gitconfig` to prevent local settings from breaking CI expectations [tests/helpers.mjs:760-772]().
*   `finish()`: Evaluates both internal counters and the `node:test` `process.exitCode` to determine the final suite outcome [tests/helpers.mjs:82-111]().

### Syntax & Scope Control
The `lib/mjs-files.mjs` utility defines the boundary of the "System Layer" for testing. It uses `SKIP_DIRS` to ensure that `node_modules`, `data/`, and `output/` are never scanned for syntax or tests, keeping the suite checkout-independent [lib/mjs-files.mjs:18-20](). The `collectMjsFiles` function in `lib/mjs-files.mjs` is responsible for this file collection, respecting the `SKIP_DIRS` [lib/mjs-files.mjs:32-55]().

**Sources:** [tests/helpers.mjs:1-111](), [lib/mjs-files.mjs:1-30](), [tests/mjs-files.test.mjs:33-55]()

---

## The Data Contract & Updater Gates

A critical quality gate is the enforcement of the boundary between System files and User files.

### updater-migration-tests.mjs
This script acts as a boundary enforcer. It specifically protects against regressions in `update-system.mjs` that could lead to data loss during migrations [updater-migration-tests.mjs:6-8]().

It validates:
*   **Array Integrity:** Ensures `SYSTEM_PATHS`, `USER_PATHS`, and `BOOTSTRAP_PATHS` are correctly defined in the updater [updater-migration-tests.mjs:70-72](). The `extractArray` helper is used to parse these arrays from the `update-system.mjs` source [updater-migration-tests.mjs:87-95]().
*   **Re-exec Security:** Verifies that the self-updating mechanism requires an authenticated marker (`CAREER_OPS_UPDATE_REEXEC_MARKER`) and cannot be forged [updater-migration-tests.mjs:136-146](). This is tested by attempting a forged re-exec [updater-migration-tests.mjs:163-169]().
*   **Confirmation Gates:** Ensures that `apply` operations cannot proceed without explicit `--confirm` flags, even when triggered by environment variables [updater-migration-tests.mjs:106-115](). This is verified by `runApplyWithEnv` calls with various environment configurations [updater-migration-tests.mjs:133-161]().

**Diagram: Data Contract Boundary Mapping**
```mermaid
graph LR
    subgraph "System Layer (Auto-Updatable)"
        S1["modes/*.md"]
        S2["*.mjs (Scripts)"]
        S3["templates/*"]
        S4["update-system.mjs"]
    end

    subgraph "User Layer (Protected)"
        U1["cv.md"]
        U2["config/profile.yml"]
        U3["data/applications.md"]
        U4["portals.yml"]
        U5["modes/_profile.md"]
        U6["modes/_custom.md"]
    end

    S4 -- "Defines" --> SYSTEM_PATHS["SYSTEM_PATHS Array"]
    S4 -- "Defines" --> USER_PATHS["USER_PATHS Array"]
    
    GATE["updater-migration-tests.mjs"] -- "Enforces" --> S4
    GATE -- "Prevents Writing To" --> U1
    GATE -- "Prevents Writing To" --> U3
    GATE -- "Verifies" --> SYSTEM_PATHS
    GATE -- "Verifies" --> USER_PATHS
```
Sources: [update-system.mjs:127-156](), [updater-migration-tests.mjs:70-82](), [DATA_CONTRACT.md:5-50](), [AGENTS.md:9-16]()

---

## Concurrency & Integrity Gates

The suite includes specialized tests for high-risk operations like concurrent database writes and pipeline integrity.

### Tracker Writer Locks
`tracker-writer-lock-tests.mjs` validates the `acquireTrackerLock` mechanism defined in `tracker-utils.mjs` [tracker-writer-lock-tests.mjs:13](). It simulates contention by spawning multiple Node processes attempting to write to `applications.md` simultaneously.
*   **Contention Observation:** The test watches for the `.recover` guard directory, which signals that a process is currently in a retry loop [tracker-writer-lock-tests.mjs:62-66]().
*   **Stale Snapshot Protection:** It ensures that if a file is mutated while a writer is waiting for a lock, the writer re-reads the file after acquiring the lock rather than overwriting with a stale version [tracker-writer-lock-tests.mjs:53-60]().

### Pipeline Verification
`verify-pipeline.mjs` (invoked via `npm run verify`) performs 14 distinct integrity checks on the user's data [docs/SCRIPTS.md:71-73]():
*   **Canonical Statuses:** Validates against `templates/states.yml`.
*   **Orphan Detection:** Finds `reports/*.md` files that have no corresponding entry in `applications.md`.
*   **Score Formatting:** Ensures scores follow the `X.XX/5` pattern and are not bolded.

The `set-status.mjs` script, which is the canonical way to update tracker statuses, has its own dedicated test suite `set-status-tests.mjs` [set-status-tests.mjs:4-12](). This suite verifies row resolution, strict state validation against `templates/states.yml`, idempotent note appends, dry-run functionality, JSON output, and exit codes [set-status-tests.mjs:14-20](). It also tests specific edge cases like duplicate tracker numbers [set-status-tests.mjs:97-107]() and report number mismatches [set-status-tests.mjs:109-114]().

**Diagram: Tracker Write Lock Mechanism**
```mermaid
graph TD
    A[Process 1: set-status.mjs] --> B{Acquire Lock (acquireTrackerLock)}
    C[Process 2: set-status.mjs] --> B

    B -- "Lock Acquired by P1" --> D[P1: Read applications.md]
    B -- "Lock Contended by P2" --> E[P2: Wait for Lock]

    D --> F[P1: Modify Data]
    F --> G[P1: Write applications.md (Atomic)]
    G --> H[P1: Release Lock]

    E -- "Lock Released by P1" --> I[P2: Acquire Lock]
    I --> J[P2: Re-read applications.md (Prevent Stale Data)]
    J --> K[P2: Modify Data]
    K --> L[P2: Write applications.md (Atomic)]
    L --> M[P2: Release Lock]
```
Sources: [tracker-writer-lock-tests.mjs:86-104](), [docs/SCRIPTS.md:71-79](), [set-status.mjs:99-101](), [set-status-tests.mjs:4-12]()

---

## Visual & Liveness Quality Gates

### Playwright Visual Specs
Located in `tests/cv-visual/`, these tests use Playwright to render CVs and verify layout integrity. They ensure that CSS injections from `theme-style.mjs` do not break PDF generation budget or ATS readability. These tests are typically run as part of the broader `test-all.mjs` suite.

### Liveness Classification
`check-liveness.mjs` (invoked via `npm run liveness`) tests the discovery engine's ability to identify dead job postings [docs/SCRIPTS.md:27]().
*   **liveness-core.mjs:** Contains the `classifyLiveness` logic that uses DOM markers and URL patterns to detect "Job No Longer Available" pages without LLM tokens.
*   **LinkedIn Fixtures:** The suite uses saved HTML fixtures to test LinkedIn-specific liveness detection, which is notoriously prone to DOM changes.

### Mojibake Convention
The `mojibake-canary.test.mjs` test [tests/mojibake-canary.test.mjs:1-10]() ensures that scripts correctly handle Unicode characters, specifically testing for "mojibake" (garbled text due to incorrect character encoding). This is crucial for internationalization and ensuring data integrity across different locales.

### Main Guard Convention
The `main-guard-convention.test.mjs` test [tests/main-guard-convention.test.mjs:1-10]() enforces a convention where executable scripts (`.mjs` files) should contain a `if (import.meta.main)` guard. This pattern ensures that code intended for direct execution is only run when the file is the main entry point, preventing unintended side effects when imported as a module.

**Sources:** [docs/SCRIPTS.md:27](), [test-all.mjs:7](), [tests/mojibake-canary.test.mjs:1-10](), [tests/main-guard-convention.test.mjs:1-10]()

---

# Page: GitHub Actions Workflows & Release Process

# GitHub Actions Workflows & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/PULL_REQUEST_TEMPLATE/plugin-registry.md](.github/PULL_REQUEST_TEMPLATE/plugin-registry.md)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/gfi-claims.yml](.github/workflows/gfi-claims.yml)
- [.github/workflows/gh-events-feed.yml](.github/workflows/gh-events-feed.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/ledger-bot.yml](.github/workflows/ledger-bot.yml)
- [.github/workflows/manifesto-guestbook.yml](.github/workflows/manifesto-guestbook.yml)
- [.github/workflows/plugin-registry-validate.yml](.github/workflows/plugin-registry-validate.yml)
- [.github/workflows/pr-adoption.yml](.github/workflows/pr-adoption.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/signature-ci.yml](.github/workflows/signature-ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/web-ci.yml](.github/workflows/web-ci.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [docs/PLUGIN_REVIEW.md](docs/PLUGIN_REVIEW.md)
- [package.json](package.json)
- [plugins-registry/docx.json](plugins-registry/docx.json)
- [plugins-registry/markdown.json](plugins-registry/markdown.json)
- [plugins/_registry.mjs](plugins/_registry.mjs)
- [release-please-config.json](release-please-config.json)
- [scaffolder/package.json](scaffolder/package.json)
- [upgrade-tests.mjs](upgrade-tests.mjs)
- [validate-plugin-registry.mjs](validate-plugin-registry.mjs)
- [web/CHANGELOG.md](web/CHANGELOG.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



This document details the CI/CD infrastructure, automated release pipelines, and specialized community-facing workflows that maintain the integrity and governance of the `career-ops` ecosystem.

## CI/CD Pipeline & Quality Gates

The project utilizes a multi-tier testing strategy via GitHub Actions to ensure cross-platform compatibility and prevent regressions in the self-update system.

### Core Test Suite (`test.yml`)
The primary CI entry point is `test.yml` [.github/workflows/test.yml:1-73](), which executes a matrix across `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/test.yml:20-21]().

Key characteristics include:
*   **Concurrency**: Uses `concurrency` to cancel in-progress runs for the same PR, preventing stale legs from occupying runners [.github/workflows/test.yml:9-11]().
*   **Windows CRLF Handling**: Explicitly sets `core.autocrlf false` on Windows to prevent line ending issues that could break regex-based tests [.github/workflows/test.yml:26-28]().
*   **Node.js Setup**: Sets up Node.js v24 for both linting and the main test suite [.github/workflows/test.yml:30-38]().
*   **Go Setup**: Sets up Go v1.26 for the Go dashboard tests [.github/workflows/test.yml:39-42]().
*   **Syntax & Logic**: Runs `npm run lint` for syntax checks [.github/workflows/test.yml:34]() and `node test-all.mjs --quick` to verify script hermeticity and core logic [.github/workflows/test.yml:45]().
*   **Go Dashboard**: Validates the terminal UI component using `go test ./...` in the `dashboard/` directory [.github/workflows/test.yml:46-48]().
*   **Playwright Skip**: `npm install --ignore-scripts` is used to skip Playwright installation during the main test job, as browser-based tests are handled separately, saving CI overhead [.github/workflows/test.yml:44]().

### CV Visual Regression Test (`cv-visual` job)
A specialized `cv-visual` job runs on `ubuntu-latest` [.github/workflows/test.yml:51]().
*   **Dependencies**: Installs `fonts-noto-cjk` and `poppler-utils` for deterministic CJK rendering and PDF extraction [.github/workflows/test.yml:60]().
*   **Playwright**: Installs Chromium with dependencies using `npx playwright install chromium --with-deps` [.github/workflows/test.yml:62]().
*   **Execution**: Runs `npm run test:cv-visual` which executes Playwright tests configured in `playwright.cv.config.mjs` to render PDFs and compare them against deterministic baselines, ensuring CV layout consistency across versions [.github/workflows/test.yml:63]().
*   **Artifact Upload**: Uploads visual diffs and rendered previews as artifacts, even if the job fails, for debugging [.github/workflows/test.yml:65-72]().

### Upgrade Regression Gate (`upgrade-gate` job)
To protect the `update-system.mjs` logic, the `upgrade-gate` job performs a real-world migration test on `ubuntu-latest` [.github/workflows/test.yml:74-75]().
*   **Shallow Clone**: `fetch-depth: 0` is used to ensure the harness has access to release tags for historical comparisons [.github/workflows/test.yml:77]().
*   **Execution**: Invokes `node upgrade-tests.mjs` with various flags:
    *   `--pr-gate`: Tests upgrading from the newest old release to the current commit, ensuring the update process is robust [.github/workflows/test.yml:89]().
    *   `--canary`: A canary test to ensure the harness itself can detect failures [.github/workflows/test.yml:91]().
    *   `--local-paths`: Verifies that local path declarations survive a real `update-system.mjs` application [.github/workflows/test.yml:93]().

### Workflow Entity Map
The following diagram illustrates how GitHub Action jobs map to specific codebase entry points.

Title: CI Workflow to Code Mapping
```mermaid
graph TD
    subgraph "GitHub Actions (test.yml)"
        A["test job (Matrix: OS)"]
        B["cv-visual job"]
        C["upgrade-gate job"]
    end

    subgraph "Codebase Entities"
        D["test-all.mjs"]
        E["dashboard/main_test.go"]
        F["playwright.cv.config.mjs"]
        G["upgrade-tests.mjs"]
        H["update-system.mjs"]
    end

    A -- "executes" --> D
    A -- "executes" --> E
    B -- "runs tests via" --> F
    C -- "invokes" --> G
    G -- "validates" --> H
```
Sources: [.github/workflows/test.yml:13-93](), [update-system.mjs:1-50]()

---

## Release Process & Automation

`career-ops` uses `release-please` to automate versioning and changelog generation. The project follows a "simple" release strategy for the core package and a standard "node" strategy for the web component [.release-please-config.json:3-50]().

### Release Lifecycle (`release.yml`)
The `release.yml` workflow is triggered on `push` to `main` or via `workflow_dispatch` for manual re-publishing [.github/workflows/release.yml:3-9]().
1.  **Release Please**: On every push to `main`, the `googleapis/release-please-action@v5` identifies conventional commits, updates `CHANGELOG.md`, and opens/updates a Release PR [.github/workflows/release.yml:19-25](). It uses `release-please-config.json` and `.release-please-manifest.json` to manage multiple packages.
2.  **NPM Scaffolder Publish**: When a release is created (or on manual dispatch), the `scaffolder/` package is published to npm.
    *   It checks out the repository [.github/workflows/release.yml:30]().
    *   Sets up Node.js v24 with the npm registry URL [.github/workflows/release.yml:31-35]().
    *   Upgrades npm to the latest version to support OIDC Trusted Publishing [.github/workflows/release.yml:37-42]().
    *   Publishes the `scaffolder` package using `npm publish --provenance --access public` from the `scaffolder` directory [.github/workflows/release.yml:43-46](). This leverages OIDC for authentication, removing the need for static npm tokens.
3.  **Latest Flag Management**: Due to `release-please`'s multi-package manifest, the `web` component's release might be marked as "Latest" on GitHub. This step explicitly re-asserts the `career-ops` main package's tag as "Latest" using the GitHub CLI (`gh release edit`) to ensure the repository's main release is always highlighted [.github/workflows/release.yml:58-69](). The version is read directly from `.release-please-manifest.json` to ensure accuracy [.github/workflows/release.yml:63]().

### Version Synchronization
The `release-please-config.json` is configured to synchronize the version across multiple metadata files, including:
*   `package.json` and `scaffolder/package.json` [.release-please-config.json:11-18]()
*   `VERSION` (plain text file) [.release-please-config.json:21]()
*   `.claude-plugin/plugin.json` (for AI CLI integrations) [.release-please-config.json:25-27]()
*   `.claude-plugin/marketplace.json` (for AI CLI marketplace listings) [.release-please-config.json:28-30]()
*   `web/package.json` and `web/package-lock.json` for the web component [.release-please-config.json:31-34]()
*   `web/CHANGELOG.md` for the web component's changelog [.release-please-config.json:35-37]()

Title: Release Process Flow
```mermaid
graph TD
    A[Push to main] --> B{release-please-action};
    B -- "Identifies conventional commits" --> C[Create/Update Release PR];
    C -- "PR Merged" --> D{release-please-action (release_created)};
    D -- "If release_created OR workflow_dispatch" --> E[Setup Node.js & npm];
    E --> F[Publish scaffolder to npm (OIDC)];
    D -- "If release_created" --> G[Read career-ops version from .release-please-manifest.json];
    G --> H[Mark career-ops-vX.Y.Z as "Latest" on GitHub];

    subgraph "Version Synchronization (release-please-config.json)"
        I[package.json]
        J[scaffolder/package.json]
        K[VERSION]
        L[.claude-plugin/plugin.json]
        M[.claude-plugin/marketplace.json]
        N[web/package.json]
        O[web/package-lock.json]
        P[web/CHANGELOG.md]
    end
    B -- "Updates versions in" --> I;
    B -- "Updates versions in" --> J;
    B -- "Updates versions in" --> K;
    B -- "Updates versions in" --> L;
    B -- "Updates versions in" --> M;
    B -- "Updates versions in" --> N;
    B -- "Updates versions in" --> O;
    B -- "Updates versions in" --> P;
```
Sources: [.github/workflows/release.yml:1-69](), [release-please-config.json:1-52](), [package.json:3](), [scaffolder/package.json:3](), [VERSION:1](), [.claude-plugin/plugin.json:3](), [.claude-plugin/marketplace.json:5](), [web/package.json:3](), [web/package-lock.json:3](), [web/CHANGELOG.md:1]()

---

## Community & Ledger Workflows

The project employs automated bots to manage the "Human-in-the-Loop" governance systems: the Manifesto Signatures and the Hired Wall.

### Ledger Bot (`ledger-bot.yml`)
This workflow processes signatures for the CareerOps Manifesto.
*   **Trigger**: Triggered by new discussions in the "Signatures" category, or new comments on discussions/issues [.github/workflows/ledger-bot.yml:11-16]().
*   **Concurrency**: Uses a `ledger` concurrency group to serialize writes to `SIGNATURES.md`, preventing race conditions [.github/workflows/ledger-bot.yml:26-28]().
*   **Permissions**: Requires `contents: read` and `discussions: write` permissions, and optionally `LEDGER_TOKEN` for full automation [.github/workflows/ledger-bot.yml:29-31]().
*   **Sanitization**: The `github-script` action processes the discussion body, stripping invisible characters (`INVIS` regex), normalizing quotes, and enforcing a 200-character limit on phrases to prevent abuse and ensure clean data in `SIGNATURES.md` [.github/workflows/ledger-bot.yml:50-73](). It also guards against URLs in phrases, queuing them for human review [.github/workflows/ledger-bot.yml:75-79]().
*   **Deduplication**: Uses the GitHub User ID (`u.id`) to ensure each account signs only once. If a duplicate is detected, it comments with a link to the existing signature and closes the discussion [.github/workflows/ledger-bot.yml:84-89]().
*   **Atomic Updates**: If `LEDGER_TOKEN` is present, it appends the signature to `SIGNATURES.md` with an immutable ordinal `n:` number, calculated as `max(existing n:) + 1` to handle removals without renumbering [.github/workflows/ledger-bot.yml:101-105](). The commit message includes `Co-authored-by` for proper attribution [.github/workflows/ledger-bot.yml:108]().
*   **Revalidation**: After updating `SIGNATURES.md`, it attempts to revalidate the `career-ops.org/manifesto` page via a webhook, ensuring the website reflects the new signature promptly [.github/workflows/ledger-bot.yml:118-121]().

### Manifesto Guestbook (`manifesto-guestbook.yml`)
This workflow is triggered by `issue_comment` events and is designed to process "yes" comments on issues to confirm signatures. It uses a separate concurrency group (`ledger-confirm-first`) to prioritize these confirmations [.github/workflows/manifesto-guestbook.yml:10-12](). It checks for a "yes" comment and then triggers the `ledger-bot` to process the signature, effectively bridging issue-based signatures to the discussion-based ledger system.

### Hired Wall Automation (`hired-wall.yml`)
The "Hired Wall" recognizes successful users through a verified submission process.
*   **Trigger**: Triggered by `issues` events when an issue is `labeled` with `hired-verified` [.github/workflows/hired-wall.yml:11-13]().
*   **Verification**: A maintainer adds the `hired-verified` label to an "I Got Hired" issue.
*   **Parsing**: The workflow parses the issue body using `actions/github-script` to extract role, sector, and geography, and then invokes `hired-wall-build.mjs` with these details [.github/workflows/hired-wall.yml:40-84]().
*   **Build Engine**: Invokes `hired-wall-build.mjs` to:
    1. Append the entry to `HIRED.md` [.hired-wall-build.mjs:124-125]().
    2. Update the total count in `docs/hired-count.json` [.hired-wall-build.mjs:8-10]().
    3. Regenerate `docs/hired-wall.svg` with inlined base64 avatars to bypass GitHub's SVG sanitization [.hired-wall-build.mjs:131-138]().

Title: Hired Wall Data Flow
```mermaid
graph LR
    subgraph "User Space"
        Issue["GitHub Issue (Template)"]
    end

    subgraph "Automation Space"
        HW_WF["hired-wall.yml"]
        HW_Build["hired-wall-build.mjs"]
    end

    subgraph "Storage Space"
        H_MD["HIRED.md (Ledger)"]
        H_JSON["hired-count.json (Stats)"]
        H_SVG["hired-wall.svg (Visual)"]
    end

    Issue -- "Labeled: hired-verified" --> HW_WF
    HW_WF -- "calls --add" --> HW_Build
    HW_Build -- "appends & renders" --> H_MD
    HW_Build -- "updates count" --> H_JSON
    HW_Build -- "inlines avatars" --> H_SVG
```
Sources: [.github/workflows/hired-wall.yml:1-134](), [hired-wall-build.mjs:1-151](), [HIRED.md:1-67](), [.github/workflows/ledger-bot.yml:1-121](), [.github/workflows/manifesto-guestbook.yml:1-30]()

---

## Security & Maintenance Workflows

The project implements several automated workflows to enhance security, maintain code quality, and manage community interactions.

*   **CodeQL (`codeql.yml`)**: Runs semantic analysis on every push to detect vulnerabilities and coding errors, particularly script injection in Actions. It performs a checkout, initializes CodeQL, and then analyzes the codebase [.github/workflows/codeql.yml]().
*   **Dependency Review (`dependency-review.yml`)**: Scans pull requests for vulnerable dependencies or license incompatibilities. This helps maintain a secure and compliant dependency tree [.github/workflows/dependency-review.yml]().
*   **SBOM (`sbom.yml`)**: Generates a Software Bill of Materials (SBOM) on every release. This ensures supply chain transparency by listing all components and their versions, which is crucial for security audits and compliance [.github/workflows/sbom.yml]().
*   **Renovate**: Automates dependency updates via `renovate.json` with a focus on keeping the Node.js and Go toolchains current. (Configuration not provided in snippets, but mentioned in context).
*   **Stale Bot (`stale.yml`)**: Manages issue hygiene by marking inactive issues and pull requests as stale and eventually closing them, keeping the issue tracker clean and focused [.github/workflows/stale.yml]().
*   **Labeler (`labeler.yml`)**: Automatically applies labels to pull requests based on the files changed. This helps with PR categorization and triage [.github/workflows/labeler.yml]().
*   **Welcome Workflow (`welcome.yml`)**: Automatically posts a welcome message to new contributors' first pull requests, providing guidance and resources [.github/workflows/welcome.yml]().
*   **Good First Issue Claims (`gfi-claims.yml`)**: Manages claims for "good first issue" labels, ensuring that only one person can claim an issue at a time and providing instructions [.github/workflows/gfi-claims.yml]().
*   **PR Adoption (`pr-adoption.yml`)**: Encourages adoption of abandoned pull requests by identifying inactive PRs and suggesting next steps [.github/workflows/pr-adoption.yml]().
*   **Plugin Registry Validation (`plugin-registry-validate.yml`)**: Validates new plugin submissions to the `plugins-registry/` directory against a defined schema using `validate-plugin-registry.mjs`. This ensures plugins adhere to standards before being listed [.github/workflows/plugin-registry-validate.yml]().
*   **Signature CI (`signature-ci.yml`)**: Validates the format of `SIGNATURES.md` entries in pull requests, ensuring consistency before they are merged into the main ledger [.github/workflows/signature-ci.yml]().
*   **Web CI (`web-ci.yml`)**: Runs tests specifically for the `web/` directory, including `npm run typecheck` and `npm run test` for the Next.js application, ensuring the web UI remains functional and type-safe [.github/workflows/web-ci.yml]().
*   **GitHub Events Feed (`gh-events-feed.yml`)**: A workflow to process and potentially publish GitHub events, likely for external integrations or notifications [.github/workflows/gh-events-feed.yml]().

Sources: [.github/workflows/codeql.yml](), [.github/workflows/sbom.yml](), [.github/workflows/dependency-review.yml](), [.github/workflows/stale.yml](), [.github/workflows/labeler.yml](), [.github/workflows/welcome.yml](), [.github/workflows/gfi-claims.yml](), [.github/workflows/pr-adoption.yml](), [.github/workflows/plugin-registry-validate.yml](), [validate-plugin-registry.mjs:1-62](), [.github/workflows/signature-ci.yml](), [.github/workflows/web-ci.yml:1-20](), [.github/workflows/gh-events-feed.yml]()

---

# Page: Docker & Containerized Deployment

# Docker & Containerized Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [DOCKER.md](DOCKER.md)
- [Dockerfile](Dockerfile)
- [cops](cops)
- [docker-compose.yml](docker-compose.yml)

</details>



The `career-ops` platform provides a containerized deployment path to ensure environment parity and bypass host-level dependency issues, particularly for Playwright/Chromium and LaTeX toolchains. This is specifically recommended for hosts with restrictive kernels or environments where local installation of headless browsers is problematic (e.g., Ubuntu 26.04, NixOS, or locked-down corporate environments) [DOCKER.md:3-6]().

## System Architecture & Data Flow

The containerization strategy utilizes a **bind-mount** approach for user data while maintaining an isolated, pre-configured environment for system dependencies.

### Code-to-System Mapping

| System Concept | Code Entity / File | Implementation Detail |
|:---|:---|:---|
| **Base Environment** | `Dockerfile` | Uses `mcr.microsoft.com/playwright:v1.63.0-jammy` to provide a stable Chromium environment [Dockerfile:6](). |
| **Orchestration** | `docker-compose.yml` | Manages service lifecycle, volume persistence, and environment variable forwarding [docker-compose.yml:1-30](). |
| **Command Proxy** | `cops` | A bash wrapper that transparently routes host commands into the `career-ops` container [cops:1-15](). |
| **Build Exclusion** | `.dockerignore` | Prevents local state, logs, and sensitive `.env` files from leaking into the image build context [.dockerignore:1-16](). |

### Container Data Flow Diagram

The following diagram illustrates how the host filesystem interacts with the containerized environment.

"Container-Host Interaction"
```mermaid
graph LR
    subgraph "Host Filesystem"
        UserFiles["User Data: cv.md, profile.yml, data/"]
        Artifacts["Generated: output/, reports/"]
        Env[".env File"]
    end

    subgraph "Docker Container (career-ops)"
        AppDir["/app (Working Dir)"]
        NodeModules["/app/node_modules (Named Volume)"]
        Playwright["/ms-playwright (Bundled Chromium)"]
        GoTool["/usr/local/go (Dashboard TUI)"]
        LaTeX["texlive (PDF/LaTeX Gen)"]
    end

    UserFiles -- "Bind Mount" --> AppDir
    Artifacts -- "Bind Mount" --> AppDir
    Env -- "Env Forwarding" --> AppDir
    NodeModules -- "Volume Isolation" --> AppDir
```
Sources: [Dockerfile:19-32](), [docker-compose.yml:12-24](), [DOCKER.md:87-93]()

## The `cops` Shell Wrapper

The `cops` utility is the primary interface for interacting with the containerized system. It encapsulates `docker compose` logic to provide a seamless CLI experience that mirrors native execution.

### Logic Flow in `cops`

When a command is issued via `./cops <cmd>`, the script follows this logic:
1.  **Subcommand Identification**: Checks if the command is a lifecycle verb (`up`, `down`, `rebuild`, `logs`) [cops:33-50]().
2.  **Container Liveness**: Invokes `ensure_up()` to verify the `career-ops` service is running, starting it in detached mode if necessary [cops:22-26]().
3.  **Command Mapping**:
    *   If the command matches a known `npm` script (e.g., `doctor`, `verify`, `scan`), it executes `npm run --silent <cmd>` inside the container [cops:64-68]().
    *   If it is a raw binary call (e.g., `node`, `go`, `bash`), it forwards the arguments directly [cops:55-58]().
    *   All other commands fall through to raw execution within the container environment [cops:70-72]().

Sources: [cops:1-73]()

## Dockerfile Implementation

The `Dockerfile` is optimized for fast rebuilds and full feature parity with the native installation.

### Key Build Stages
1.  **Base Layer**: Built on `playwright:v1.63.0-jammy` to ensure the bundled Chromium version matches the `package.json` requirement [Dockerfile:6, 38]().
2.  **Toolchain Installation**: Installs `git`, `tini` (for signal handling), `latexmk`, and `texlive` suites for document generation [Dockerfile:19]().
3.  **Go Integration**: Downloads and installs the Go toolchain (version 1.23.4) to support the terminal dashboard (`./dashboard`) [Dockerfile:16-28]().
4.  **Dependency Pinning**: Installs `node_modules` during the build phase, specifically pinning `playwright` to match the image's pre-installed browser binaries [Dockerfile:34-38]().

### Resource Configuration
The `docker-compose.yml` specifically configures `shm_size: "1gb"` [docker-compose.yml:26](). This is critical for Playwright/Chromium stability, as the default Docker `/dev/shm` (64MB) is insufficient for heavy DOM parsing and PDF generation tasks.

Sources: [Dockerfile:1-45](), [docker-compose.yml:25-26]()

## Environment and Persistence

### API Key Management
The containerized setup supports three methods for providing AI API keys:
1.  **Host Environment**: Keys exported in the host shell are passed through via `${KEY:-}` syntax in `docker-compose.yml` [docker-compose.yml:22-24]().
2.  **`.env` File**: Keys defined in a `.env` file at the project root are read by the application inside the container via the bind mount [DOCKER.md:76-83]().
3.  **Interactive Shell**: Keys can be provided during an interactive session via `./cops shell` [DOCKER.md:45]().

### System Updates
The `update-system.mjs` utility works within the container by modifying the bind-mounted files. However, if an update changes `package.json` dependencies, a manual rebuild is required:
```bash
./cops update
./cops rebuild
```
Sources: [DOCKER.md:95-105](), [cops:41-45]()

## Deployment Summary Table

| Feature | Containerized Implementation | Source |
|:---|:---|:---|
| **PDF Generation** | `generate-pdf.mjs` via Playwright Jammy | [Dockerfile:6]() |
| **LaTeX Export** | `texlive-xetex` + `latexmk` | [Dockerfile:19]() |
| **TUI Dashboard** | `go` toolchain (v1.23.4) | [Dockerfile:16]() |
| **Process Init** | `tini` entrypoint | [Dockerfile:44]() |
| **Isolation** | `career-ops-node-modules` named volume | [docker-compose.yml:33]() |
| **Networking** | Shared host environment forwarding | [docker-compose.yml:21-24]() |

Sources: [Dockerfile:1-45](), [docker-compose.yml:1-33]()

---

# Page: Internationalization & Localized Modes

# Internationalization & Localized Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modes/ar/_shared.md](modes/ar/_shared.md)
- [modes/da/_shared.md](modes/da/_shared.md)
- [modes/de/_shared.md](modes/de/_shared.md)
- [modes/es/_shared.md](modes/es/_shared.md)
- [modes/fr/_shared.md](modes/fr/_shared.md)
- [modes/hi/_shared.md](modes/hi/_shared.md)
- [modes/id/_shared.md](modes/id/_shared.md)
- [modes/it/_shared.md](modes/it/_shared.md)
- [modes/ko/_shared.md](modes/ko/_shared.md)
- [modes/nl/_shared.md](modes/nl/_shared.md)

</details>



The `career-ops` system is designed with a global-first architecture, supporting multilingual job searches through localized prompts, evaluation frameworks, and documentation. This internationalization (i18n) effort ensures that candidates can evaluate jobs, generate CVs, and prepare for interviews in their native language or the language of the target job market.

The system supports a wide range of locales, including: `es` (Spanish), `fr` (French), `pt` (Portuguese), `de` (German), `it` (Italian), `ja` (Japanese), `zh` (Simplified Chinese), `zh-TW` (Traditional Chinese), `ar` (Arabic), `ko` (Korean), `ru` (Russian), `ua` (Ukrainian), `hi` (Hindi), `da` (Danish), `nl` (Dutch), `id` (Indonesian), and `tr` (Turkish).

## Architecture of Localization

Localization in `career-ops` is not merely about translating strings; it involves providing the AI agent with culture-specific and language-specific instructions for evaluation and application. This is achieved through the `modes/` directory, where each locale has its own subdirectory containing specialized Markdown prompts.

### The Natural Language to Code Mapping

The following diagram illustrates how user-facing localized commands and files map to the underlying system entities and file structures.

**Localization Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Locales)"
        L_ES["'es' (Spanish)"]
        L_JA["'ja' (Japanese)"]
        L_AR["'ar' (Arabic)"]
        L_IT["'it' (Italian)"]
        L_DE["'de' (German)"]
        L_FR["'fr' (French)"]
        L_HI["'hi' (Hindi)"]
        L_ID["'id' (Indonesian)"]
        L_KO["'ko' (Korean)"]
        L_NL["'nl' (Dutch)"]
        L_DA["'da' (Danish)"]
    end

    subgraph "Code Entity Space (modes/)"
        M_ES["modes/es/"]
        M_JA["modes/ja/"]
        M_AR["modes/ar/"]
        M_IT["modes/it/"]
        M_DE["modes/de/"]
        M_FR["modes/fr/"]
        M_HI["modes/hi/"]
        M_ID["modes/id/"]
        M_KO["modes/ko/"]
        M_NL["modes/nl/"]
        M_DA["modes/da/"]
        
        SHARED["_shared.md (Locale Rules)"]
        EVAL["oferta.md / kyujin.md / fursah.md"]
        APPLY["apply.md / oubo.md / basvuru.md"]
    end

    L_ES --> M_ES
    L_JA --> M_JA
    L_AR --> M_AR
    L_IT --> M_IT
    L_DE --> M_DE
    L_FR --> M_FR
    L_HI --> M_HI
    L_ID --> M_ID
    L_KO --> M_KO
    L_NL --> M_NL
    L_DA --> M_DA

    M_ES --> SHARED
    M_JA --> SHARED
    M_AR --> SHARED
    M_IT --> SHARED
    M_DE --> SHARED
    M_FR --> SHARED
    M_HI --> SHARED
    M_ID --> SHARED
    M_KO --> SHARED
    M_NL --> SHARED
    M_DA --> SHARED

    M_ES --> EVAL
    M_JA --> EVAL
    M_AR --> EVAL
    M_IT --> EVAL
    M_DE --> EVAL
    M_FR --> EVAL
    M_HI --> EVAL
    M_ID --> EVAL
    M_KO --> EVAL
    M_NL --> EVAL
    M_DA --> EVAL
```
**Sources:** [README.md:5-5](), [README.es.md:5-5](), [README.cn.md:5-5]()

## Locale Mode Files

Each locale subdirectory within `modes/` contains a set of files that define the AI's behavior for that specific language. The core of this is the `_shared.md` file, which acts as a language-specific "system prompt" extension, defining scoring rules and cultural nuances in the local tongue.

Key components of a locale directory include:
*   **Evaluation Modes**: Language-specific evaluation prompts (e.g., `kyujin.md` for Japanese [modes/ja/kyujin.md](), `fursah.md` for Arabic [modes/ar/fursah.md](), or `oferta.md` for Spanish/Portuguese [modes/pt/oferta.md]()).
*   **Application Modes**: Instructions for filling out forms (e.g., `oubo.md` in Japanese [modes/ja/oubo.md]() or `basvuru.md` in Turkish [modes/tr/basvuru.md]()).
*   **Pipeline Tracking**: Localized status management and instructions for `pipeline.md` [modes/ja/pipeline.md]().

For details on how these files are structured and how to contribute a new language, see [Locale Mode Files](#10.1).

**Sources:** [modes/ja/kyujin.md:1-1](), [modes/ar/fursah.md:1-1](), [modes/tr/basvuru.md:1-1](), [modes/it/_shared.md:1-220](), [modes/es/_shared.md:1-217](), [modes/de/_shared.md:1-215](), [modes/fr/_shared.md:1-219](), [modes/hi/_shared.md:1-222](), [modes/nl/_shared.md:1-223](), [modes/id/_shared.md:1-217](), [modes/ko/_shared.md:1-216](), [modes/da/_shared.md:1-215]()

## Multilingual Documentation

The project maintains high-quality translations of its primary documentation to ensure accessibility for a global community. This includes the main `README.md` and several language-specific variants like `README.es.md` [README.es.md:1-99](), `README.cn.md` [README.cn.md:1-139](), and `README.ru.md` [README.ru.md:1-90]().

### Documentation Syncing
The system uses a header-based navigation system in the README files to allow users to switch between languages easily. These files are kept in sync to ensure that features like the "Human-in-the-Loop" guarantee and the "A-H Evaluation Framework" are accurately described across all supported languages.

**Documentation Navigation Structure**
```mermaid
graph LR
    subgraph "User Entry Point"
        R_EN["README.md (English)"]
    end

    subgraph "Translated Documentation"
        R_ES["README.es.md"]
        R_CN["README.cn.md"]
        R_RU["README.ru.md"]
        R_JP["README.ja.md"]
        R_FR["README.fr.md"]
        R_DE["README.de.md"]
        R_IT["README.it.md"]
        R_HI["README.hi.md"]
        R_AR["README.ar.md"]
        R_KO["README.ko.md"]
        R_DA["README.da.md"]
        R_NL["README.nl.md"]
        R_ID["README.id.md"]
    end

    R_EN -- "Language Switcher" --> R_ES
    R_EN -- "Language Switcher" --> R_CN
    R_EN -- "Language Switcher" --> R_RU
    R_EN -- "Language Switcher" --> R_JP
    R_EN -- "Language Switcher" --> R_FR
    R_EN -- "Language Switcher" --> R_DE
    R_EN -- "Language Switcher" --> R_IT
    R_EN -- "Language Switcher" --> R_HI
    R_EN -- "Language Switcher" --> R_AR
    R_EN -- "Language Switcher" --> R_KO
    R_EN -- "Language Switcher" --> R_DA
    R_EN -- "Language Switcher" --> R_NL
    R_EN -- "Language Switcher" --> R_ID
```
**Sources:** [README.md:5-5](), [README.es.md:5-5](), [README.cn.md:5-5]()

For details on documentation maintenance and the list of available translations, see [Multilingual README & Documentation](#10.2).

**Sources:** [README.md:1-105](), [README.es.md:1-99](), [README.cn.md:1-139](), [README.ru.md:1-90]()

---

# Page: Locale Mode Files

# Locale Mode Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modes/ar/_shared.md](modes/ar/_shared.md)
- [modes/da/_shared.md](modes/da/_shared.md)
- [modes/de/_shared.md](modes/de/_shared.md)
- [modes/es/_shared.md](modes/es/_shared.md)
- [modes/fr/_shared.md](modes/fr/_shared.md)
- [modes/hi/_shared.md](modes/hi/_shared.md)
- [modes/id/_shared.md](modes/id/_shared.md)
- [modes/it/_shared.md](modes/it/_shared.md)
- [modes/ja/README.md](modes/ja/README.md)
- [modes/ja/_shared.md](modes/ja/_shared.md)
- [modes/ja/kyujin.md](modes/ja/kyujin.md)
- [modes/ja/oubo.md](modes/ja/oubo.md)
- [modes/ja/pipeline.md](modes/ja/pipeline.md)
- [modes/ko/_shared.md](modes/ko/_shared.md)
- [modes/nl/_shared.md](modes/nl/_shared.md)
- [modes/pt/README.md](modes/pt/README.md)
- [modes/pt/_shared.md](modes/pt/_shared.md)
- [modes/pt/aplicar.md](modes/pt/aplicar.md)
- [modes/pt/oferta.md](modes/pt/oferta.md)
- [modes/pt/pipeline.md](modes/pt/pipeline.md)
- [modes/ru/_shared.md](modes/ru/_shared.md)

</details>



Locale Mode Files document the internationalization (i18n) structure within the `modes/` directory. Each supported locale provides a standardized set of Markdown files that define scoring logic, evaluation frameworks, and application strategies tailored to specific regional markets (e.g., Japan, China, Brazil, Italy).

## Directory Structure

The system uses a flat subdirectory structure under `modes/` for each locale. Each directory contains a specific set of functional files that the AI agents use to perform tasks in that language.

| File Pattern | Purpose | Examples |
|:---|:---|:---|
| `_shared.md` | Core rules, guardrails, and scoring definitions for the locale. | `modes/it/_shared.md` [modes/it/_shared.md:1-12](), `modes/ru/_shared.md` [modes/ru/_shared.md:1-10]() |
| `oferta.md` / `kyujin.md` / `fursah.md` | The job evaluation framework (A-G blocks). | `modes/ja/kyujin.md` [modes/ja/kyujin.md:1-4](), `modes/pt/oferta.md` [modes/pt/oferta.md:1-4]() |
| `apply.md` / `oubo.md` / `basvuru.md` | Instructions for filling application forms and drafting outreach. | `modes/ja/oubo.md` [modes/ja/oubo.md:1-3](), `modes/pt/aplicar.md` [modes/pt/aplicar.md:1-3]() |
| `pipeline.md` | Instructions for maintaining the application tracker. | `modes/ja/pipeline.md` [modes/ja/pipeline.md:1-3](), `modes/pt/pipeline.md` [modes/pt/pipeline.md:1-3]() |
| `interview/` | Subdirectory for interview preparation and debriefing. | `modes/ja/interview/` |

**Sources:** [modes/it/_shared.md:1-12](), [modes/ja/kyujin.md:1-4](), [modes/pt/oferta.md:1-4](), [modes/ja/oubo.md:1-3](), [modes/pt/aplicar.md:1-3](), [modes/ja/pipeline.md:1-3](), [modes/pt/pipeline.md:1-3]()

---

## The `_shared.md` Contract

The `_shared.md` file serves as the "System Prompt Extension" for a specific language. It contains mandatory guardrails and the North Star alignment logic.

### 1. Guardrails and Authorship
Every `_shared.md` must include standardized guardrails to prevent AI hallucinations:
*   **No Fabrication:** Keywords must be reformulated, never invented [modes/it/_shared.md:18-20]().
*   **Source Exclusivity:** Claims about the candidate must only come from `cv.md` or `article-digest.md` [modes/pt/_shared.md:18-22]().
*   **Authorship Boundary:** Never claim the user built a tool just because they used it [modes/ja/_shared.md:12-14]().

### 2. Scoring System
Defines the 1-5 global scoring metrics used in evaluations:
*   **4.5+**: Strong match, immediate apply [modes/pt/_shared.md:54]().
*   **Below 3.5**: Recommended not to apply [modes/pt/_shared.md:57]().

### 3. Regional Market Nuances
Locales include specific market knowledge. For example, the Japanese (`ja`) locale includes detailed tables for local employment types and benefits:
*   **Japan:** Defines `正社員` (Permanent), `みなし残業` (Fixed overtime), and `36 協定` (Article 36 Agreement) [modes/ja/_shared.md:106-126]().

**Sources:** [modes/it/_shared.md:15-38](), [modes/pt/_shared.md:40-57](), [modes/ja/_shared.md:106-126]()

---

## Job Evaluation Framework (oferta/kyujin/fursah)

The evaluation file implements the A-G framework, translating JD requirements into actionable reports.

### Data Flow: JD to Report
The following diagram illustrates how natural language JD inputs are processed through the locale-specific evaluation blocks.

**JD Evaluation Pipeline**
```mermaid
graph TD
    JD["Job Description (URL/Text)"] --> Step0["Step 0: Archetype Detection"]
    Step0 --> BlockA["Block A: Role Summary"]
    BlockA --> BlockB["Block B: Match with CV (cv.md)"]
    BlockB --> BlockC["Block C: Level & Strategy"]
    BlockC --> BlockD["Block D: Comp & Demand (WebSearch)"]
    BlockD --> BlockE["Block E: Customization Plan"]
    BlockE --> BlockF["Block F: Interview Plan (STAR+R)"]
    BlockF --> BlockG["Block G: Posting Legitimacy"]
    
    subgraph "Locale Space (e.g., modes/ja/kyujin.md)"
        Step0
        BlockA
        BlockB
        BlockC
        BlockD
        BlockE
        BlockF
        BlockG
    end
    
    BlockG --> FinalReport["reports/{company}-{role}.md"]
```
**Sources:** [modes/ja/kyujin.md:1-152](), [modes/pt/oferta.md:1-152]()

### Block G: Posting Legitimacy
A specialized qualitative assessment to detect "Ghost Jobs." It analyzes:
*   **Posting Freshness:** Using Playwright snapshots [modes/ja/kyujin.md:119-123]().
*   **Market Context:** Layoff news via `WebSearch` [modes/ar/_shared.md:78]().
*   **Reposting Patterns:** Checking `scan-history.tsv` [modes/ja/kyujin.md:138-141]().

**Sources:** [modes/ja/kyujin.md:119-141](), [modes/ar/_shared.md:78]()

---

## Archetype Mapping

System logic relies on identifying the user's "Archetype" to frame the CV. Standard archetypes include:
1.  **AI Platform / LLMOps** [modes/it/_shared.md:46]()
2.  **Agentic / Automation** [modes/it/_shared.md:47]()
3.  **Technical AI PM** [modes/it/_shared.md:48]()
4.  **AI Solutions Architect** [modes/it/_shared.md:49]()
5.  **AI Forward Deployed Engineer** [modes/it/_shared.md:50]()
6.  **AI Transformation Lead** [modes/it/_shared.md:51]()

**Sources:** [modes/it/_shared.md:41-52]()

---

## Implementation: Adding a New Locale

To add a new locale (e.g., `de` for German):

1.  **Create Directory:** `mkdir modes/de/`.
2.  **Copy `_shared.md`:** Translate the core rules and update the "North Star" archetypes [modes/de/_shared.md:1-52]().
3.  **Define Evaluation:** Create `modes/de/oferta.md` following the A-G block structure.
4.  **Configure `profile.yml`:** The user sets `locale: de` in `config/profile.yml` to trigger these files [modes/it/_shared.md:8-12]().

**System to Locale Association**
```mermaid
graph LR
    UserConfig["config/profile.yml"] -- "locale: ja" --> Registry["Agent Context Loader"]
    Registry --> Shared["modes/ja/_shared.md"]
    Registry --> Eval["modes/ja/kyujin.md"]
    Registry --> Apply["modes/ja/oubo.md"]
    Registry --> Pipeline["modes/ja/pipeline.md"]
    Registry --> InterviewSubdir["modes/ja/interview/"]
    
    subgraph "System Logic"
        Registry
    end
    
    subgraph "Natural Language Content"
        Shared
        Eval
        Apply
        Pipeline
        InterviewSubdir
    end
```
**Sources:** [modes/it/_shared.md:8-12](), [modes/ru/_shared.md:13-17](), [modes/de/_shared.md:1-52]()

---

## Risk Summary Aggregation

Directly after Block G, the system generates a `## Risk Summary`. This section is a machine-readable table that aggregates signals for the `risk_summary` field in the application tracker.

| Signal | Status (Fixed Literals) |
|:---|:---|
| Posting legitimacy | `✅ High Confidence` or `⚠️ {reason}` |
| Employment classification | `✅ clear` or `⚠️ {issue}` |
| Culture screen | `✅ pass` or `⚠️ caution` |
| Interview red flags | `[{level}](../path/to/flags.md)` or `— no interview sessions yet` |

**Sources:** [modes/ar/_shared.md:63-70]()

---

# Page: Multilingual README & Documentation

# Multilingual README & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.cn.md](README.cn.md)
- [README.da.md](README.da.md)
- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.hi.md](README.hi.md)
- [README.ja.md](README.ja.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.ta.md](README.ta.md)
- [README.tr.md](README.tr.md)
- [README.ua.md](README.ua.md)
- [README.zh-TW.md](README.zh-TW.md)

</details>



The **career-ops** project maintains extensive multilingual support to ensure that the AI-agnostic job search pipeline is accessible to a global audience. This documentation covers the infrastructure for translated README files and the maintenance of localized documentation assets.

## Supported Languages

The project currently maintains README files for the following locales, accessible via the language selector at the top of the primary `README.md` [README.md:21-27]():

| Locale Code | Language | File |
|:---|:---|:---|
| **en** | English (Source) | `README.md` |
| **es** | Español | `README.es.md` |
| **cn** | 简体中文 | `README.cn.md` |
| **zh-TW** | 繁體中文 | `README.zh-TW.md` |
| **ru** | Русский | `README.ru.md` |
| **pt-BR** | Português (Brasil) | `README.pt-BR.md` |
| **ko-KR** | 한국어 | `README.ko-KR.md` |
| **ja** | 日本語 | `README.ja.md` |
| **fr** | Français | `README.fr.md` |
| **ua** | Українська | `README.ua.md` |
| **ar** | العربية | `README.ar.md` |
| **pl** | Polski | `README.pl.md` |
| **da** | Dansk | `README.da.md` |
| **de** | Deutsch | `README.de.md` |
| **hi** | हिन्दी | `README.hi.md` |
| **ta** | தமிழ் | `README.ta.md` |
| **tr** | Türkçe | `README.tr.md` |

**Sources:** [README.md:21-27](), [README.es.md:20-27](), [README.cn.md:20-27](), [README.ru.md:20-27]().

## Documentation Structure & Flow

The multilingual documentation serves as the entry point for users across different regions, providing localized instructions for the `npx @santifer/career-ops init` setup flow and the core A-H evaluation framework.

### README Synchronization Logic
All translated READMEs are derived from the English `README.md`. While the project uses automated tools for initial translation passes, the final versions are maintained to ensure technical accuracy regarding specific code entities like `modes/oferta.md` or `scan.mjs`.

### Documentation Data Flow
The following diagram illustrates how natural language documentation relates to the underlying system execution and user configuration.

**Documentation to System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (READMEs)"
        "README_EN"["README.md (Source)"]
        "README_ES"["README.es.md"]
        "README_CN"["README.cn.md"]
        "README_AR"["README.ar.md"]
    end

    subgraph "Code Entity Space (System)"
        "INIT_FLOW"["npx @santifer/career-ops init"]
        "OFERTA_MODE"["modes/oferta.md"]
        "SCAN_ENGINE"["scan.mjs"]
        "PDF_GEN"["generate-pdf.mjs"]
    end

    subgraph "User Data Space"
        "PROFILE_YML"["profile.yml"]
        "CV_MD"["cv.md"]
    end

    "README_EN" -- "Defines Setup" --> "INIT_FLOW"
    "README_ES" -- "Explains Evaluation" --> "OFERTA_MODE"
    "README_CN" -- "Describes Discovery" --> "SCAN_ENGINE"
    "INIT_FLOW" -- "Creates" --> "PROFILE_YML"
    "INIT_FLOW" -- "Creates" --> "CV_MD"
    "OFERTA_MODE" -- "Uses" --> "CV_MD"
```
**Sources:** [README.md:61-68](), [README.cn.md:61-68](), [README.es.md:61-68](), [README.ar.md:46-53]().

## Content Parity Requirements

To maintain system integrity, every translated README must adhere to the following technical constraints:

1.  **Human-in-the-Loop (HITL) Guarantee**: The translation for the "Human-in-the-Loop" feature row must strictly state that the system *never* submits applications automatically. This is a hard requirement for all locales [README.cn.md:78-80](), [README.ko-KR.md:78-80](), [README.ja.md:78-80]().
2.  **A-H Evaluation Framework**: Documentation must accurately reflect the 8-block structure (A: Summary, B: Match, C: Level, D: Comp, E: Customization, F: STAR+R, G: Legitimacy, H: Draft) [README.md:63-63](), [README.cn.md:63-63]().
3.  **Command Consistency**: Technical commands such as `npx @santifer/career-ops init` and file paths like `docs/SETUP.md` must remain in their original form to ensure CLI compatibility [README.cn.md:106-136](), [README.ar.md:93-97]().

## Localization of System Assets

Beyond the README files, the documentation strategy extends to localized system prompts and rulesets stored within the `modes/` directory. These files allow the AI agents (e.g., Claude Code, Gemini CLI) to communicate and evaluate in the user's preferred language.

**Language to Mode Association**
```mermaid
graph LR
    subgraph "User Preference"
        "LANG_ES"["Language: Spanish"]
        "LANG_RU"["Language: Russian"]
        "LANG_AR"["Language: Arabic"]
    end

    subgraph "Code Entities (modes/)"
        "MODES_ES"["modes/es/_shared.md"]
        "MODES_RU"["modes/ru/_shared.md"]
        "MODES_AR"["modes/ar/_shared.md"]
    end

    subgraph "Evaluation Logic"
        "OFERTA"["oferta.md (Evaluation Rules)"]
        "STAR_R"["Interview Stories (STAR+R)"]
    end

    "LANG_ES" --> "MODES_ES"
    "LANG_RU" --> "MODES_RU"
    "LANG_AR" --> "MODES_AR"
    "MODES_ES" --> "OFERTA"
    "MODES_RU" --> "OFERTA"
    "MODES_AR" --> "OFERTA"
    "OFERTA" --> "STAR_R"
```
**Sources:** [README.es.md:63-63](), [README.ru.md:63-63](), [README.ar.md:48-48]().

## Maintenance & Updates

When a core feature is added to the English `README.md`, the following update protocol is followed:
1.  **Source Update**: Modify `README.md`.
2.  **Badge Synchronization**: Ensure localized READMEs maintain the correct `HIRED.md` verified count badges [README.md:31-33](), [README.zh-TW.md:31-33](), [README.hi.md:31-33]().
3.  **CLI List Update**: Synchronize the "What career-ops will not do" section to reflect the latest capabilities and limitations across all languages [README.md:78-84](), [README.pt-BR.md:78-81](), [README.ua.md:78-84]().

**Sources:** [README.md:31-84](), [README.zh-TW.md:31-33](), [README.pt-BR.md:78-81](), [README.ua.md:78-84](), [README.hi.md:31-33]().

---

# Page: Hired Wall & Success Sharing

# Hired Wall & Success Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/i-got-hired.yml](.github/ISSUE_TEMPLATE/i-got-hired.yml)
- [.github/workflows/hired-wall.yml](.github/workflows/hired-wall.yml)
- [HIRED.md](HIRED.md)
- [docs/hired-count.json](docs/hired-count.json)
- [docs/hired-wall.svg](docs/hired-wall.svg)
- [hired-share.mjs](hired-share.mjs)
- [hired-wall-build.mjs](hired-wall-build.mjs)
- [tests/fixtures/avatar-8x8.png](tests/fixtures/avatar-8x8.png)
- [tests/hired-wall.test.mjs](tests/hired-wall.test.mjs)

</details>



The **Hired Wall** is a public ledger and visualization system that celebrates successful job placements achieved using career-ops. It implements a privacy-first, human-in-the-loop workflow where users opt-in to share their stories, which are then cryptographically linked to permanent ledger entries.

This page provides a high-level overview of the Hired Wall feature and its opt-in sharing pipeline. For detailed technical information, refer to the child pages:
*   [HIRED.md Ledger & Sharing Flow](#11.1) covers the `hired-share.mjs` opt-in success sharing, the `HIRED.md` entry format, the `i-got-hired` issue template, and the TUI hired win flow.
*   [Wall Rendering & CI Automation](#11.2) details `hired-wall-build.mjs` SVG generation, `docs/hired-count.json`, and the `hired-wall.yml` workflow that rebuilds the wall.

## System Architecture & Data Flow

The Hired Wall operates as a pipeline starting from a user's local `applications.md` tracker and ending in a synchronized set of public surfaces (ledger, README badge, and SVG strip).

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **The Ledger** | `HIRED.md` | [HIRED.md:1-18]() |
| **Public Counter** | `hired-count.json` | [docs/hired-count.json:1-4]() |
| **Visual Strip** | `hired-wall.svg` | [docs/hired-wall.svg:1-13]() |
| **Opt-in Assistant** | `hired-share.mjs` | [hired-share.mjs:12-16]() |
| **Wall Builder** | `hired-wall-build.mjs` | [hired-wall-build.mjs:3-10]() |
| **Automation** | `hired-wall.yml` | [.github/workflows/hired-wall.yml:1-16]() |

### Success Sharing Data Flow

The following diagram illustrates how a successful hire moves from a local tracker to the public wall.

```mermaid
graph TD
    subgraph "Local User Environment"
        A["applications.md (Status: Hired)"] --> B["hired-share.mjs"]
        B --> C["GitHub Issue Template (i-got-hired.yml)"]
    end

    subgraph "GitHub Repository (Public)"
        C --> D["New Issue (Label: hired)"]
        D -- "Maintainer Audit" --> E["Label: hired-verified"]
        E --> F["hired-wall.yml (Workflow)"]
        F --> G["hired-wall-build.mjs"]
        G --> H["HIRED.md (Ledger)"]
        G --> I["docs/hired-count.json"]
        G --> J["docs/hired-wall.svg"]
    end
```
**Sources:** [hired-share.mjs:3-10](), [.github/workflows/hired-wall.yml:1-11](), [hired-wall-build.mjs:3-10]()

## The HIRED.md Ledger

`HIRED.md` acts as the canonical flat-file database for the wall. It uses machine-readable HTML comments (ledger lines) to store metadata, followed by human-readable Markdown cards [hired-wall-build.mjs:5-10](). For details on its structure and how entries are managed, see [HIRED.md Ledger & Sharing Flow](#11.1).

### Ledger Entry Structure
Each entry follows a strict regex-backed format, for example:
`<!-- hire n=7 level=handle handle=logumani2112 role="..." sector="..." weeks=4 link="..." -->` [hired-wall-build.mjs:49-65]()

### Privacy Levels
The system supports three levels of anonymity, configured via the `level` attribute:
1.  **handle**: Full credit, showing GitHub handle and avatar [hired-wall-build.mjs:85-86]().
2.  **role**: Shows only the role, sector, and geography; hides the GitHub handle [hired-wall-build.mjs:87-89]().
3.  **count**: The hire is added to the total count, but no card is rendered [hired-wall-build.mjs:84]().

**Sources:** [HIRED.md:8-10](), [hired-wall-build.mjs:36-39](), [hired-wall-build.mjs:81-97]()

## Hired Share Assistant (`hired-share.mjs`)

This script helps users draft their success stories without telemetry. It scans the local `applications.md` for rows with a `Hired` status [hired-share.mjs:66-85](). This script is a key part of the opt-in sharing pipeline. For more information, see [HIRED.md Ledger & Sharing Flow](#11.1).

### Key Functions
*   `hiredRows(trackerText)`: Parses the tracker to find candidates for the wall [hired-share.mjs:66-73]().
*   `weeksFromScanHistory(scanHistoryText, endIso)`: Calculates the "time to hire" by comparing the offer date against the first time the job was seen in `scan-history.tsv` [hired-share.mjs:94-105]().
*   `buildIssueUrl(data)`: Constructs a pre-filled GitHub Issue URL using the `i-got-hired.yml` template, ensuring no data leaves the machine until the user clicks "Submit" [hired-share.mjs:112-127]().

**Sources:** [hired-share.mjs:3-10](), [hired-share.mjs:66-127]()

## Wall Builder (`hired-wall-build.mjs`)

The builder is responsible for maintaining synchronization between the ledger and derived assets. This includes generating the visual components of the Hired Wall. For a detailed explanation of its functions, refer to [Wall Rendering & CI Automation](#11.2).

### Core Logic
*   **Ledger Parsing**: `parseLedger()` extracts metadata from `HIRED.md` comments [hired-wall-build.mjs:52-65]().
*   **Card Rendering**: `renderCard()` generates the Markdown representation for the ledger [hired-wall-build.mjs:82-97]().
*   **SVG Generation**: `buildSvg()` creates `docs/hired-wall.svg`. To bypass GitHub's SVG sanitization (which blocks external images), it inlines user avatars as Base64 data URIs [hired-wall-build.mjs:23-27](), [hired-wall-build.mjs:131-138]().
*   **Sanitization**: The builder enforces a storage boundary, neutralizing hostile HTML/Markdown in untrusted issue fields before they are written to the ledger [tests/hired-wall.test.mjs:74-93]().

### SVG Layout
The SVG strip displays the three most recent stories. If fewer than three stories exist, it renders invitation placeholders [tests/hired-wall.test.mjs:62-72]().

**Sources:** [hired-wall-build.mjs:1-27](), [hired-wall-build.mjs:105-127](), [docs/hired-wall.svg:1-32]()

## CI Workflow (`hired-wall.yml`)

The wall is updated automatically when a maintainer applies the `hired-verified` label to a success story issue. This workflow is crucial for the automated rendering and maintenance of the Hired Wall. For more details, see [Wall Rendering & CI Automation](#11.2).

### Execution Steps
1.  **Verification Gate**: Checks if the user explicitly checked the permission box in the issue body [ .github/workflows/hired-wall.yml:55-58]().
2.  **Field Extraction**: Parses the issue form (YAML-based) to extract `role`, `sector`, `geo`, and `story` [ .github/workflows/hired-wall.yml:46-84]().
3.  **Idempotency Check**: Uses `grep` to ensure the same issue link isn't added twice [ .github/workflows/hired-wall.yml:101-111]().
4.  **Atomic Commit**: Updates `HIRED.md`, `docs/hired-count.json`, and `docs/hired-wall.svg` in a single commit by the `@careerops-ledger` bot [ .github/workflows/hired-wall.yml:112-124]().

**Sources:** [.github/workflows/hired-wall.yml:1-31](), [.github/workflows/hired-wall.yml:112-134]()

## Integrity & Constraints

The system maintains several invariants verified by `tests/hired-wall.test.mjs`:
*   **Permanence**: Numbers are never reused. If a story is withdrawn, the entry is marked "withdrawn" but the count remains [HIRED.md:8-10](), [tests/hired-wall.test.mjs:40-44]().
*   **Consistency**: The count in `docs/hired-count.json` must exactly match the number of `<!-- hire ... -->` comments in `HIRED.md` [hired-wall-build.mjs:18-20](), [tests/hired-wall.test.mjs:46-54]().
*   **Security**: Only links from `github.com` or `santifer.io` are permitted in the ledger to prevent phishing [tests/hired-wall.test.mjs:98-106]().

**Sources:** [tests/hired-wall.test.mjs:1-109](), [HIRED.md:1-10]()

---

# Page: HIRED.md Ledger & Sharing Flow

# HIRED.md Ledger & Sharing Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/i-got-hired.yml](.github/ISSUE_TEMPLATE/i-got-hired.yml)
- [.github/workflows/hired-wall.yml](.github/workflows/hired-wall.yml)
- [HIRED.md](HIRED.md)
- [dashboard/internal/data/career.go](dashboard/internal/data/career.go)
- [dashboard/internal/data/career_test.go](dashboard/internal/data/career_test.go)
- [dashboard/internal/ui/screens/pipeline.go](dashboard/internal/ui/screens/pipeline.go)
- [dashboard/internal/ui/screens/pipeline_flash_test.go](dashboard/internal/ui/screens/pipeline_flash_test.go)
- [dashboard/internal/ui/screens/pipeline_test.go](dashboard/internal/ui/screens/pipeline_test.go)
- [dashboard/internal/ui/screens/progress.go](dashboard/internal/ui/screens/progress.go)
- [dashboard/internal/ui/screens/viewer.go](dashboard/internal/ui/screens/viewer.go)
- [dashboard/internal/ui/screens/viewer_test.go](dashboard/internal/ui/screens/viewer_test.go)
- [dashboard/main.go](dashboard/main.go)
- [docs/hired-count.json](docs/hired-count.json)
- [docs/hired-wall.svg](docs/hired-wall.svg)
- [hired-share.mjs](hired-share.mjs)
- [hired-wall-build.mjs](hired-wall-build.mjs)
- [tests/fixtures/avatar-8x8.png](tests/fixtures/avatar-8x8.png)
- [tests/hired-wall.test.mjs](tests/hired-wall.test.mjs)

</details>



The **Hired Wall** is a public ledger and visualization system that celebrates successful job placements achieved using career-ops. It implements a privacy-first, human-in-the-loop workflow where users opt-in to share their stories, which are then cryptographically linked to permanent ledger entries.

## System Architecture & Data Flow

The Hired Wall operates as a pipeline starting from a user's local `applications.md` tracker and ending in a synchronized set of public surfaces (ledger, README badge, and SVG strip).

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **The Ledger** | `HIRED.md` | [HIRED.md:1-18]() |
| **Public Counter** | `hired-count.json` | [docs/hired-count.json:1-4]() |
| **Visual Strip** | `hired-wall.svg` | [docs/hired-wall.svg:1-8]() |
| **Opt-in Assistant** | `hired-share.mjs` | [hired-share.mjs:12-16]() |
| **Wall Builder** | `hired-wall-build.mjs` | [hired-wall-build.mjs:3-10]() |
| **Automation** | `hired-wall.yml` | [.github/workflows/hired-wall.yml:1-16]() |
| **TUI Hired Flow** | `StartHiredFlow` | [dashboard/main.go:175-175]() |

### Success Sharing Data Flow

The following diagram illustrates how a successful hire moves from a local tracker to the public wall.

```mermaid
graph TD
    subgraph "Local User Environment"
        A["applications.md (Status: Hired)"] --> B["hired-share.mjs"]
        B --> C["GitHub Issue Template (i-got-hired.yml)"]
        F_TUI["TUI Dashboard (Go)"] -- "User marks as 'Hired'" --> F_TUI_MSG[PipelineUpdateStatusMsg]
        F_TUI_MSG --> F_TUI_FLOW[StartHiredFlow]
        F_TUI_FLOW --> C
    end

    subgraph "GitHub Repository (Public)"
        C --> D["New Issue (Label: hired)"]
        D -- "Maintainer Audit" --> E["Label: hired-verified"]
        E --> F["hired-wall.yml (Workflow)"]
        F --> G["hired-wall-build.mjs"]
        G --> H["HIRED.md (Ledger)"]
        G --> I["docs/hired-count.json"]
        G --> J["docs/hired-wall.svg"]
    end
```
**Sources:** [hired-share.mjs:3-10](), [.github/workflows/hired-wall.yml:1-11](), [hired-wall-build.mjs:3-10](), [dashboard/main.go:175-175]()

## The HIRED.md Ledger

`HIRED.md` acts as the canonical flat-file database for the wall. It uses machine-readable HTML comments (ledger lines) to store metadata, followed by human-readable Markdown cards [hired-wall-build.mjs:5-10]().

### Ledger Entry Structure
Each entry follows a strict regex-backed format:
`<!-- hire n=7 level=handle handle=logumani2112 role="..." sector="..." weeks=4 link="..." -->` [hired-wall-build.mjs:49-65]()

### Privacy Levels
The system supports three levels of anonymity, configured via the `level` attribute:
1.  **handle**: Full credit, showing GitHub handle and avatar [hired-wall-build.mjs:85-86]().
2.  **role**: Shows only the role, sector, and geography; hides the GitHub handle [hired-wall-build.mjs:87-89]().
3.  **count**: The hire is added to the total count, but no card is rendered [hired-wall-build.mjs:84]().

**Sources:** [HIRED.md:8-10](), [hired-wall-build.mjs:36-39](), [hired-wall-build.mjs:81-97]()

## Hired Share Assistant (`hired-share.mjs`)

This script helps users draft their success stories without telemetry. It scans the local `applications.md` for rows with a `Hired` status [hired-share.mjs:66-85]().

### Key Functions
*   `hiredRows(trackerText)`: Parses the tracker to find candidates for the wall [hired-share.mjs:66-73]().
*   `weeksFromScanHistory(scanHistoryText, endIso)`: Calculates the "time to hire" by comparing the offer date against the first time the job was seen in `scan-history.tsv` [hired-share.mjs:94-105]().
*   `buildIssueUrl(data)`: Constructs a pre-filled GitHub Issue URL using the `i-got-hired.yml` template, ensuring no data leaves the machine until the user clicks "Submit" [hired-share.mjs:112-127]().

**Sources:** [hired-share.mjs:3-10](), [hired-share.mjs:66-127]()

## Wall Builder (`hired-wall-build.mjs`)

The builder is responsible for maintaining synchronization between the ledger and derived assets.

### Core Logic
*   **Ledger Parsing**: `parseLedger()` extracts metadata from `HIRED.md` comments [hired-wall-build.mjs:52-65]().
*   **Card Rendering**: `renderCard()` generates the Markdown representation for the ledger [hired-wall-build.mjs:82-97]().
*   **SVG Generation**: `buildSvg()` creates `docs/hired-wall.svg`. To bypass GitHub's SVG sanitization (which blocks external images), it inlines user avatars as Base64 data URIs [hired-wall-build.mjs:23-27](), [hired-wall-build.mjs:131-138]().
*   **Sanitization**: The builder enforces a storage boundary, neutralizing hostile HTML/Markdown in untrusted issue fields before they are written to the ledger [tests/hired-wall.test.mjs:74-93]().

### SVG Layout
The SVG strip displays the three most recent stories. If fewer than three stories exist, it renders invitation placeholders [tests/hired-wall.test.mjs:62-72]().

**Sources:** [hired-wall-build.mjs:1-27](), [hired-wall-build.mjs:105-127](), [docs/hired-wall.svg:1-8]()

## CI Workflow (`hired-wall.yml`)

The wall is updated automatically when a maintainer applies the `hired-verified` label to a success story issue.

### Execution Steps
1.  **Verification Gate**: Checks if the user explicitly checked the permission box in the issue body [ .github/workflows/hired-wall.yml:55-58]().
2.  **Field Extraction**: Parses the issue form (YAML-based) to extract `role`, `sector`, `geo`, and `story` [ .github/workflows/hired-wall.yml:46-84]().
3.  **Idempotency Check**: Uses `grep` to ensure the same issue link isn't added twice [ .github/workflows/hired-wall.yml:101-111]().
4.  **Atomic Commit**: Updates `HIRED.md`, `docs/hired-count.json`, and `docs/hired-wall.svg` in a single commit by the `@careerops-ledger` bot [ .github/workflows/hired-wall.yml:112-124]().

**Sources:** [.github/workflows/hired-wall.yml:1-31](), [.github/workflows/hired-wall.yml:112-134]()

## TUI Hired Win Flow

The Go TUI dashboard provides an interactive flow for users to initiate the "I got hired" process directly from their local application tracker.

### Triggering the Flow
When a user changes an application's status to "hired" within the TUI, the `Update` method of the `appModel` in `dashboard/main.go` handles this event [dashboard/main.go:166-178]().

```go
// dashboard/main.go
case screens.ViewerUpdateStatusMsg:
    normalized := data.NormalizeStatus(msg.NewStatus)
    if normalized == "hired" {
        // ... update status ...
        m.state = viewPipeline
        m.pipeline, _ = m.pipeline.StartHiredFlow(msg.App) // [dashboard/main.go:175-175]()
        m.reloadPipelineData()
        return m, nil
    }
    // ... other status updates ...
```

### `StartHiredFlow`
The `StartHiredFlow` method in `screens/pipeline.go` is responsible for generating the GitHub issue URL for the `i-got-hired.yml` template. It uses the `storyTemplateURL` constant [dashboard/internal/ui/screens/pipeline.go:124-124]() to construct the URL, which then prompts the user to open it in their browser.

```go
// dashboard/internal/ui/screens/pipeline.go
const storyTemplateURL = "https://github.com/career-ops-hq/career-ops/issues/new?template=i-got-hired.yml" // [dashboard/internal/ui/screens/pipeline.go:124-124]()
```

This integration allows users to seamlessly transition from marking a job as "hired" in their local TUI to drafting their success story on GitHub, pre-filling relevant details from their application data.

**Sources:** [dashboard/main.go:166-178](), [dashboard/internal/ui/screens/pipeline.go:124-124]()

## Integrity & Constraints

The system maintains several invariants verified by `tests/hired-wall.test.mjs`:
*   **Permanence**: Numbers are never reused. If a story is withdrawn, the entry is marked "withdrawn" but the count remains [HIRED.md:8-10](), [tests/hired-wall.test.mjs:40-44]().
*   **Consistency**: The count in `docs/hired-count.json` must exactly match the number of `<!-- hire ... -->` comments in `HIRED.md` [hired-wall-build.mjs:18-20](), [tests/hired-wall.test.mjs:46-54]().
*   **Security**: Only links from `github.com` or `santifer.io` are permitted in the ledger to prevent phishing [tests/hired-wall.test.mjs:98-106]().

**Sources:** [tests/hired-wall.test.mjs:1-109](), [HIRED.md:1-10]()

---

# Page: Wall Rendering & CI Automation

# 11.2. Wall Rendering & CI Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/i-got-hired.yml](.github/ISSUE_TEMPLATE/i-got-hired.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/gfi-claims.yml](.github/workflows/gfi-claims.yml)
- [.github/workflows/hired-wall.yml](.github/workflows/hired-wall.yml)
- [.github/workflows/pr-adoption.yml](.github/workflows/pr-adoption.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [HIRED.md](HIRED.md)
- [docs/hired-count.json](docs/hired-count.json)
- [docs/hired-wall.svg](docs/hired-wall.svg)
- [hired-share.mjs](hired-share.mjs)
- [hired-wall-build.mjs](hired-wall-build.mjs)
- [release-please-config.json](release-please-config.json)
- [tests/fixtures/avatar-8x8.png](tests/fixtures/avatar-8x8.png)
- [tests/hired-wall.test.mjs](tests/hired-wall.test.mjs)
- [upgrade-tests.mjs](upgrade-tests.mjs)

</details>



This page details the automated process behind the "Hired Wall" feature, focusing on how success stories are transformed into visual and data artifacts. It covers the `hired-wall-build.mjs` script, the `docs/hired-count.json` data file, and the `hired-wall.yml` GitHub Actions workflow that orchestrates the entire process.

## Overview of the Hired Wall Automation

The Hired Wall is a public ledger of successful career-ops users, documented in `HIRED.md` [HIRED.md:1-95](). Each entry represents a user who has landed a job using career-ops and has opted to share their story. The automation ensures that `HIRED.md`, the `docs/hired-count.json` file, and the `docs/hired-wall.svg` image are consistently updated and synchronized.

The core components are:
*   **`HIRED.md`**: The source of truth for all hired stories, containing machine-readable ledger lines and human-readable story excerpts.
*   **`hired-wall-build.mjs`**: A Node.js script responsible for parsing `HIRED.md`, generating new entries, rebuilding the markdown cards, updating the hire count, and rendering the SVG image.
*   **`docs/hired-count.json`**: A JSON file storing the total number of hires, used for badges and other metrics.
*   **`docs/hired-wall.svg`**: An SVG image displaying the three most recent "card-level" success stories, often embedded in the project's README.
*   **`.github/workflows/hired-wall.yml`**: A GitHub Actions workflow that triggers the `hired-wall-build.mjs` script upon verification of a new success story.

### Hired Wall Data Flow
```mermaid
graph TD
    A[User opens "I Got Hired" issue] --> B{Maintainer adds "hired-verified" label};
    B -- Trigger --> C[hired-wall.yml workflow starts];
    C --> D[Parse issue body for story details];
    D --> E[hired-wall-build.mjs --add or --rebuild];
    E -- Updates --> F[HIRED.md];
    E -- Updates --> G[docs/hired-count.json];
    E -- Updates --> H[docs/hired-wall.svg];
    F & G & H -- Commit & Push --> I[GitHub Repository];
    I -- Comment on issue --> J[User notified of their hire number];
```
Sources:
- [HIRED.md:1-95]()
- [hired-wall-build.mjs:1-27]()
- [docs/hired-count.json:1-4]()
- [docs/hired-wall.svg:1-8]()
- [.github/workflows/hired-wall.yml:1-134]()

## `HIRED.md` Ledger Structure

The `HIRED.md` file serves as the canonical ledger for all hired stories [HIRED.md:1-95](). Each entry consists of a machine-readable HTML comment line followed by a human-readable markdown card.

### Ledger Line Format

Each entry begins with an HTML comment that acts as the machine-readable data source [HIRED.md:18-19]():
```html
<!-- hire n=11 level=handle handle=SPerekrestova role="Software Engineer" sector="Big tech / global marketplace" geo="Amsterdam, Netherlands" weeks=8 link="https://github.com/career-ops-hq/career-ops/issues/4339" -->
```
The `hired-wall-build.mjs` script uses the `LEDGER_RE` regular expression to parse these lines [hired-wall-build.mjs:49]().

Key fields in the ledger line:
*   `n`: The unique hire number [hired-wall-build.mjs:58]().
*   `level`: Privacy level, can be `handle`, `role`, or `count` [hired-wall-build.mjs:58]().
    *   `handle`: Shows GitHub handle and avatar.
    *   `role`: Shows only the role, no handle.
    *   `count`: Only contributes to the total count, no public card.
*   `handle`: GitHub username (optional, for `level=handle`) [hired-wall-build.mjs:58]().
*   `role`: The job role landed [hired-wall-build.mjs:58]().
*   `sector`: Industry sector (optional) [hired-wall-build.mjs:59]().
*   `geo`: Geographical location (optional) [hired-wall-build.mjs:59]().
*   `weeks`: Time taken to land the job in weeks (optional) [hired-wall-build.mjs:59]().
*   `link`: URL to the public story (usually a GitHub issue) [hired-wall-build.mjs:59]().
*   `withdrawn`: Flag indicating if the story has been withdrawn, keeping the number but removing the card [hired-wall-build.mjs:60]().

### Markdown Card Format

Immediately following the ledger line is the rendered markdown card, which includes a quote from the user's story [HIRED.md:20-23]():
```markdown
### Hire #11

> I used career-ops through my personal Hermes agent setup: I delegated the job search operations to Hermes and had it run career-ops as my command center. The search was time-constr

<a href="https://github.com/SPerekrestova"><img src="https://github.com/SPerekrestova.png?size=64" width="28" height="28" align="top" alt="@SPerekrestova"> **@SPerekrestova**</a> · Software Engineer · Amsterdam, Netherlands · 8 weeks · [story →](https://github.com/career-ops-hq/career-ops/issues/4339)
```
The `renderCard` function in `hired-wall-build.mjs` is responsible for generating this markdown [hired-wall-build.mjs:81-97]().

Sources:
- [HIRED.md:1-95]()
- [hired-wall-build.mjs:49-65]()
- [hired-wall-build.mjs:81-97]()

## `hired-wall-build.mjs` Script

The `hired-wall-build.mjs` script is the central piece of the Hired Wall automation [hired-wall-build.mjs:1-27](). It handles parsing `HIRED.md`, adding new entries, rebuilding the markdown content, updating the hire count, and generating the SVG image.

### Key Functions

*   `parseLedger(text)`: Parses the `HIRED.md` content to extract all ledger entries from the HTML comments [hired-wall-build.mjs:52-65](). It returns an array of objects, each representing a hire entry.
*   `ledgerLine(e)`: Constructs a machine-readable ledger comment line from an entry object `e` [hired-wall-build.mjs:67-77]().
*   `renderCard(e)`: Generates the human-readable markdown card for a given entry `e` [hired-wall-build.mjs:81-97](). It handles different privacy levels (`handle`, `role`, `count`) and formats the output accordingly.
*   `rebuildWall(text)`: Takes the entire `HIRED.md` content, extracts existing entries, re-renders their cards, and reconstructs the `<!-- ENTRIES -->` section [hired-wall-build.mjs:105-127](). This ensures consistency and applies any formatting changes.
*   `avatarDataUri(handle, { fetchAvatars, fixture })`: Fetches a user's GitHub avatar and converts it to a base64 data URI for embedding in the SVG [hired-wall-build.mjs:131-137](). This is crucial because GitHub sanitizes external image links in SVGs.
*   `wrapQuote(s, max)`: Word-wraps a story quote to fit within the SVG card's dimensions, clamping it to four lines with an ellipsis if necessary [hired-wall-build.mjs:141-150]().
*   `renderSvg(entries, { fetchAvatars, avatarFixture })`: Generates the `docs/hired-wall.svg` file. It selects the three most recent "card-level" entries, fetches their avatars (if `fetchAvatars` is true), wraps their stories, and constructs the SVG XML [hired-wall-build.mjs:153-259]().
*   `updateHiredCount(count)`: Updates the `docs/hired-count.json` file with the latest hire count and the current date [hired-wall-build.mjs:261-262]().

### Command Line Interface

The script supports two main modes of operation [hired-wall-build.mjs:42-45]():
*   `--rebuild`: Regenerates `HIRED.md`, `docs/hired-count.json`, and `docs/hired-wall.svg` from the existing ledger lines. This is used for maintenance and applying formatting updates.
*   `--add`: Appends a new entry to `HIRED.md` based on provided command-line arguments (e.g., `--handle`, `--role`, `--story`, `--link`). This is typically used by the CI workflow.

Sources:
- [hired-wall-build.mjs:1-27]()
- [hired-wall-build.mjs:42-45]()
- [hired-wall-build.mjs:49]()
- [hired-wall-build.mjs:52-65]()
- [hired-wall-build.mjs:67-77]()
- [hired-wall-build.mjs:81-97]()
- [hired-wall-build.mjs:105-127]()
- [hired-wall-build.mjs:131-137]()
- [hired-wall-build.mjs:141-150]()
- [hired-wall-build.mjs:153-259]()
- [hired-wall-build.mjs:261-262]()

## `docs/hired-count.json`

This file is a simple JSON object that stores the current total number of successful hires and the timestamp of the last update [docs/hired-count.json:1-4]().

```json
{
  "count": 11,
  "updatedAt": "2026-09-21"
}
```
The `hired-wall-build.mjs` script updates this file whenever `HIRED.md` is modified or rebuilt [hired-wall-build.mjs:261-262](). This count is often used to display a badge in the project's README, providing a quick overview of the project's impact.

Sources:
- [docs/hired-count.json:1-4]()
- [hired-wall-build.mjs:261-262]()

## `docs/hired-wall.svg`

The `docs/hired-wall.svg` file is a dynamically generated SVG image that visually showcases the three most recent "card-level" success stories [docs/hired-wall.svg:1-8](). This SVG is typically embedded in the project's README.

The `renderSvg` function in `hired-wall-build.mjs` is responsible for its creation [hired-wall-build.mjs:153-259](). It includes features like:
*   **Dynamic Content**: Extracts story quotes, roles, and handles from the `HIRED.md` ledger.
*   **Avatar Embedding**: Fetches GitHub avatars and embeds them as base64 data URIs directly into the SVG [hired-wall-build.mjs:131-137](). This is a workaround for GitHub's SVG sanitization, which prevents external image links.
*   **Text Wrapping**: Word-wraps long story quotes to fit within the card design [hired-wall-build.mjs:141-150]().

Sources:
- [docs/hired-wall.svg:1-8]()
- [hired-wall-build.mjs:131-137]()
- [hired-wall-build.mjs:141-150]()
- [hired-wall-build.mjs:153-259]()

## `hired-wall.yml` GitHub Actions Workflow

The `hired-wall.yml` workflow automates the process of adding new entries to the Hired Wall and updating the associated artifacts [hired-wall.yml:1-135]().

### Trigger

The workflow is triggered when a maintainer adds the `hired-verified` label to an issue [hired-wall.yml:18-20](). This ensures that only verified success stories are added to the wall, following a human review process.

### Workflow Steps

1.  **Checkout Repository**: Checks out the repository using a token that has write permissions to `contents` and `issues` [hired-wall.yml:33-36](). This token is either `secrets.LEDGER_TOKEN` (a fine-grained PAT for the `careerops-ledger` bot) or `secrets.GITHUB_TOKEN`.
2.  **Setup Node.js**: Sets up Node.js version 22 for script execution [hired-wall.yml:37-38]().
3.  **Parse Issue and Append Entry**: This step uses `actions/github-script` to parse the issue body, extracting relevant information like the user's chosen privacy level, role, sector, location, time taken, and story excerpt [hired-wall.yml:40-84]().
    *   It includes a critical check for the "Permission checkbox" to ensure the user has explicitly consented to sharing their story [hired-wall.yml:55-58]().
    *   It determines the `level` (handle, role, or count) based on the user's selection in the issue form [hired-wall.yml:64-65]().
    *   It extracts the story quote, clamping it to 180 characters [hired-wall.yml:76]().
    *   The extracted data is set as outputs for subsequent steps [hired-wall.yml:77-84]().
4.  **Build Wall**: This step executes `hired-wall-build.mjs`.
    *   It first checks if the entry (identified by its link) already exists in `HIRED.md` to ensure idempotence [hired-wall.yml:100-101]().
    *   If the entry is new, it calls `hired-wall-build.mjs --add` with all the extracted details from the issue [hired-wall.yml:104-110]().
    *   If the entry already exists, it calls `hired-wall-build.mjs --rebuild` to ensure all derived artifacts are up-to-date [hired-wall.yml:102-103]().
    *   The `--fetch-avatars` flag is passed to enable fetching and embedding avatars in the SVG [hired-wall.yml:103]().
    *   **Security Note**: All input from the untrusted issue body is passed to the script via environment variables, not direct shell interpolation, to prevent script injection vulnerabilities [hired-wall.yml:89-98]().
5.  **Commit Changes**: This step commits the updated `HIRED.md`, `docs/hired-count.json`, and `docs/hired-wall.svg` files to the repository [hired-wall.yml:113-123]().
    *   The commit is made under the `careerops-ledger` bot's identity [hired-wall.yml:117-118]().
    *   It dynamically generates a commit message like "chore(hired-wall): hire #N joins the wall" [hired-wall.yml:121-122]().
6.  **Tell them their number**: After a successful commit, the workflow posts a comment on the original "I Got Hired" issue, notifying the user of their assigned hire number and confirming their story is live on the wall [hired-wall.yml:126-134]().

### Workflow Diagram
```mermaid
graph TD
    A[Issue Labeled "hired-verified"] --> B{actions/github-script};
    B -- Extract Data --> C[Issue Data (level, role, story, link, etc.)];
    C --> D{hired-wall-build.mjs};
    D -- If new entry --> D1[hired-wall-build.mjs --add ...];
    D -- If existing entry --> D2[hired-wall-build.mjs --rebuild];
    D1 & D2 -- Updates --> E[HIRED.md];
    D1 & D2 -- Updates --> F[docs/hired-count.json];
    D1 & D2 -- Updates --> G[docs/hired-wall.svg];
    E & F & G --> H[git commit & push];
    H --> I[Comment on Issue with Hire #];
```
Sources:
- [.github/workflows/hired-wall.yml:1-134]()

## Related Files

*   **`.github/ISSUE_TEMPLATE/i-got-hired.yml`**: This issue template guides users in submitting their success stories, collecting the necessary information for the Hired Wall [hired-wall.yml:47-76]().
*   **`hired-share.mjs`**: This script assists users in drafting their "I Got Hired" issue from their local tracker data, ensuring all required fields are populated before submission [hired-wall.yml:1-135]().
*   **`tests/hired-wall.test.mjs`**: Contains unit tests for `hired-wall-build.mjs`, ensuring its parsing and rendering logic is correct.
*   **`tests/fixtures/avatar-8x8.png`**: A fixture used in tests for `avatarDataUri` to avoid actual network requests during testing [hired-wall-build.mjs:131-137]().

Sources:
- [.github/ISSUE_TEMPLATE/i-got-hired.yml]()
- [hired-wall-build.mjs:131-137]()
- [hired-wall.yml:1-135]()
- [hired-wall.yml:47-76]()
- [hired-share.mjs]()
- [tests/hired-wall.test.mjs]()
- [tests/fixtures/avatar-8x8.png]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [build-cv-html.mjs](build-cv-html.mjs)
- [build-cv-latex.mjs](build-cv-latex.mjs)
- [dedup-tracker.mjs](dedup-tracker.mjs)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [merge-tracker.mjs](merge-tracker.mjs)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/pdf.md](modes/pdf.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [normalize-statuses.mjs](normalize-statuses.mjs)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/cv-template.html](templates/cv-template.html)
- [templates/cv-template.zh-minimal.html](templates/cv-template.zh-minimal.html)
- [templates/portals.example.yml](templates/portals.example.yml)
- [templates/resume-template.html](templates/resume-template.html)
- [templates/states.yml](templates/states.yml)
- [test-all.mjs](test-all.mjs)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/board-title-entities.test.mjs](tests/board-title-entities.test.mjs)
- [tests/cv-dollar-pattern.test.mjs](tests/cv-dollar-pattern.test.mjs)
- [tests/cv-latex-bullet-bold.test.mjs](tests/cv-latex-bullet-bold.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)
- [tests/states-alias-coverage.test.mjs](tests/states-alias-coverage.test.mjs)
- [tests/system-layer-under-data-root.test.mjs](tests/system-layer-under-data-root.test.mjs)
- [tests/theme-style.test.mjs](tests/theme-style.test.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [tests/verifiers-plugin-providers.test.mjs](tests/verifiers-plugin-providers.test.mjs)
- [tests/verify-portals-help-flag.test.mjs](tests/verify-portals-help-flag.test.mjs)
- [tests/zh-minimal-template.test.mjs](tests/zh-minimal-template.test.mjs)
- [tests/zh-minimal-theme.test.mjs](tests/zh-minimal-theme.test.mjs)
- [tracker-parse.mjs](tracker-parse.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)
- [verify-pipeline.mjs](verify-pipeline.mjs)
- [verify-portals.mjs](verify-portals.mjs)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the **career-ops** system. It serves as a technical reference for engineers to understand the implementation details and data flow associated with specific jargon.

---

## A-H Framework
The core evaluation methodology used to assess job descriptions (JDs). Instead of a simple keyword match, the system performs a holistic assessment across seven blocks (A-G), culminating in a final score and action plan (H).

| Block | Name | Description |
| :--- | :--- | :--- |
| **A** | Role Summary | High-level archetype and role essence. |
| **B** | CV Match | Two-pass evaluation of candidate fit against requirements. |
| **C** | Level Strategy | Assessment of seniority and career progression alignment. |
| **D** | Comp Research | Analysis of compensation data (if available). |
| **E** | Customization | Specific plan for tailoring the CV/Cover Letter. |
| **F** | STAR+R Stories | Selection of relevant behavioral stories for this specific role. |
| **G** | Legitimacy | Detection of "ghost jobs" or low-trust postings. |
| **H** | Action Draft | Drafted only for high-scoring roles (4.5+). |

*   **Implementation:** Defined primarily in the system prompt templates for evaluation modes [modes/oferta.md:1-105]().
*   **Sources:** [README.md:103-105](), [modes/oferta.md:1-156]()

---

## Archetype
A predefined role profile (e.g., "Staff Software Engineer," "Head of Applied AI") used to guide the evaluation and tailoring process. Archetypes help the system understand the user's target roles and align generated content accordingly.

*   **Implementation:** Archetypes are typically defined in `modes/_profile.md` or `config/profile.yml` as part of the user's personalization.
*   **Sources:** [AGENTS.md:13]()

---

## ATS Slug
A unique identifier for an Applicant Tracking System (ATS) instance, often derived from its URL (e.g., `greenhouse.io/company-name`). These slugs are used by providers to interact with specific ATS instances.

*   **Implementation:** Used by `verify-portals.mjs` to confirm ATS endpoints [docs/SCRIPTS.md:45](). `fix-slugs.mjs` can write suggested fixes back to `portals.yml` [docs/SCRIPTS.md:46]().
*   **Sources:** [docs/SCRIPTS.md:45-46]()

---

## Canonical Status
A standardized set of states for job applications (e.g., `Applied`, `Interview`, `Rejected`). These statuses are defined in `templates/states.yml` and enforced across the system to maintain data integrity in `applications.md`.

*   **Implementation:** `normalize-statuses.mjs` fixes non-canonical statuses [docs/SCRIPTS.md:12](). `verify-pipeline.mjs` validates `applications.md` against these statuses [docs/SCRIPTS.md:76]().
*   **Sources:** [templates/states.yml](), [docs/SCRIPTS.md:12](), [docs/SCRIPTS.md:76]()

---

## Data Contract
The strict boundary between **System Layer** files (managed by the project) and **User Layer** files (owned by the candidate). This ensures that running `update-system.mjs` never overwrites personal data like `cv.md` or `applications.md`.

### System vs. User Layer Mapping

```mermaid
graph TD
    subgraph "User Layer (Data Root)"
        A["cv.md"]
        B["config/profile.yml"]
        C["data/applications.md"]
        D["reports/*.md"]
        E["portals.yml"]
        F["modes/_profile.md"]
        G["modes/_custom.md"]
        H["data/scan-history.tsv"]
    end

    subgraph "System Layer (Code Root)"
        I["update-system.mjs"]
        J["modes/_shared.md"]
        K["providers/*.mjs"]
        L["dashboard/"]
        M["*.mjs scripts"]
        N["templates/"]
    end

    I -- "Updates Only" --> J
    I -- "Updates Only" --> K
    I -- "Updates Only" --> L
    I -- "Updates Only" --> M
    I -- "Updates Only" --> N
    I -. "NEVER Touches" .-> A
    I -. "NEVER Touches" .-> B
    I -. "NEVER Touches" .-> C
    I -. "NEVER Touches" .-> D
    I -. "NEVER Touches" .-> E
    I -. "NEVER Touches" .-> F
    I -. "NEVER Touches" .-> G
    I -. "NEVER Touches" .-> H
```

*   **Implementation:** Enforced by `update-system.mjs` via the `SYSTEM_PATHS` allowlist [update-system.mjs:128-156]() and gitignored patterns in `.gitignore` [ .gitignore:1-80](). The full list is in `DATA_CONTRACT.md` [DATA_CONTRACT.md:1-50]().
*   **Sources:** [AGENTS.md:9-16](), [update-system.mjs:1-21](), [.gitignore:1-80](), [DATA_CONTRACT.md:1-50]()

---

## Fact Gate
A mechanism to verify factual claims, especially those related to a candidate's CV or experience. It prevents the system from "hallucinating" or misrepresenting information.

*   **Implementation:** `verify-cv-facts.mjs` acts as a fact gate, checking `cv.md` against an allowlist and forbidden phrases in `config/cv-facts.json`.
*   **Sources:** [DATA_CONTRACT.md:12]()

---

## Ghost Job
A job posting that is technically "live" but likely inactive, stale, or used for resume harvesting rather than active hiring. The system detects these in **Block G** of the evaluation and via `detect-reposts.mjs`.

*   **Implementation:** Checked during evaluation in `modes/oferta.md` and flagged by `detect-reposts.mjs` [docs/SCRIPTS.md:45]().
*   **Sources:** [README.md:103-105](), [docs/SCRIPTS.md:45]()

---

## Liveness
The status of a job URL. A "live" URL points to an active recruitment page; a "dead" URL returns a 404, 410, or contains DOM markers indicating the position is filled.

*   **Implementation:** Handled by `check-liveness.mjs` and the `--verify` flag in `scan.mjs` [scan.mjs:27-30](). It uses Playwright to detect DOM-based expiration markers [docs/SCRIPTS.md:27-28]().
*   **Sources:** [scan.mjs:27-30](), [docs/SCRIPTS.md:27-28]()

---

## Pipeline Lock
A mechanism to prevent race conditions and ensure data integrity when multiple processes or scripts try to modify shared pipeline files (e.g., `pipeline.md`, `applications.md`).

*   **Implementation:** Managed by `pipeline-lock.mjs` and used by `scan.mjs` [scan.mjs:70]() and `merge-tracker.mjs` [merge-tracker.mjs:70]().
*   **Sources:** [scan.mjs:70](), [merge-tracker.mjs:70]()

---

## Portal Scanner
The zero-token discovery engine that finds new job listings without consuming LLM API credits. It uses a 4-level strategy: Local Parsers, Playwright, HTTP APIs, and Web Search.

### Scan Data Flow

```mermaid
graph TD
    U[User (portals.yml)] --> S[scan.mjs]
    S --> R[providers/_registry.mjs]
    R --> P[Provider (e.g., ashby.mjs)]
    P --> S
    S --> H[data/scan-history.tsv]
    H --> S: Deduplication (SimHash)
    S --> F[Title/Location Filters]
    F --> O[data/pipeline.md (atomicWriteFile)]

    subgraph "Provider Types"
        PL[Local Parser]
        PW[Playwright]
        HTTP[HTTP JSON (WebFetch)]
        WS[WebSearch]
    end

    P --> PL
    P --> PW
    P --> HTTP
    P --> WS
```

*   **Key Files:** `scan.mjs` [scan.mjs:1-145](), `providers/_registry.mjs` [scan.mjs:63](), `templates/portals.example.yml` [templates/portals.example.yml:1-146]().
*   **Sources:** [scan.mjs:1-145](), [templates/portals.example.yml:1-23]()

---

## Provider
A module located in the `providers/` directory responsible for fetching job postings from a specific job board or ATS. Each provider implements a common interface (`_types.js`) and handles the specifics of interacting with its target source (e.g., API calls, HTML parsing).

*   **Implementation:** Providers export a default object with `id`, `detect`, and `fetch` methods [scan.mjs:7-11](). Shared helpers are prefixed with `_` [scan.mjs:13]().
*   **Sources:** [scan.mjs:7-13](), [docs/SUPPORTED_JOB_BOARDS.md:1-26]()

---

## Provenance (Story Bank)
The audit trail for quantified claims (metrics, dates, scale) in a candidate's experience. The system distinguishes between **Primary** (User-authored) and **Derived** (AI-generated or accumulated) facts to prevent "hallucination drift" where AI-invented numbers in one interview prep doc become "facts" in the next.

*   **Categories:**
    *   `cv.md`: Ground truth.
    *   `derived-unverified`: Phrasing suggested by AI but not yet confirmed by the user.
    *   `user-cannot-confirm`: Explicitly marked as non-quantifiable texture.
*   **Implementation:** Managed via `story-provenance-check.mjs` [AGENTS.md:43-45]().
*   **Sources:** [AGENTS.md:29-52]()

---

## SimHash Dedup
A technique using SimHash (Similarity Hashing) to detect near-duplicate job postings. This helps prevent the system from re-adding jobs that have been slightly altered or reposted.

*   **Implementation:** `fingerprint-core.mjs` provides `fingerprintText` and `findCrossListings` [scan.mjs:66](). The SimHash fingerprint is stored in `data/scan-history.tsv` [DATA_CONTRACT.md:35]().
*   **Sources:** [scan.mjs:66](), [DATA_CONTRACT.md:35]()

---

## Spend Tier
A classification of LLM models (e.g., economy, standard, premium) that allows the system to route requests to different models based on cost and performance requirements. This enables cost-effective use of AI.

*   **Implementation:** Not directly visible in the provided files, but implied by the AI-agnostic design and cost management strategies mentioned in the overall project description.
*   **Sources:** [README.md:105]()

---

## Tracker
The `data/applications.md` file, which acts as the flat-file database for all job applications. It uses a pipe-delimited Markdown table format. The system often generates a `tracker.db` (SQLite) as a high-performance index for the TUI and Web dashboards.

*   **Canonical Statuses:** `Evaluated`, `Applied`, `Responded`, `Interview`, `Offer`, `Hired`, `Rejected`, `Discarded`, `SKIP` [merge-tracker.mjs:141]().
*   **Implementation:** `merge-tracker.mjs` [merge-tracker.mjs:1-72]() handles ingesting new evaluations, while `tracker.mjs` manages the SQLite index [docs/SCRIPTS.md:33]().
*   **Sources:** [merge-tracker.mjs:1-144](), [docs/SCRIPTS.md:33](), [.gitignore:107-127]()

---

## Zero-Token Scanner
Refers to operations that do not require an LLM (Large Language Model) call, thus costing zero API tokens. Discovery (scanning), status normalization, and basic filtering are all zero-token by design.

*   **Implementation:** `scan.mjs` is explicitly documented as a "Zero-token portal scanner" [scan.mjs:4-21]().
*   **Sources:** [scan.mjs:4-21](), [README.md:105]()