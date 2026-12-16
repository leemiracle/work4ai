<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/banner.py](kong/banner.py)
- [kong/config.py](kong/config.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_config.py](tests/test_config.py)
- [uv.lock](uv.lock)

</details>



This document provides a practical guide to installing Kong and running your first binary analysis. It covers system requirements, environment setup, and the basic workflow from configuration through analysis execution. For detailed installation instructions, see [Installation and Dependencies](#2.1). For a complete tutorial with example output, see [Quick Start Guide](#2.2).

---

## Purpose and Scope

Kong is an AI-powered reverse engineering system that analyzes stripped binaries and produces annotated source code, structured metadata, and updated Ghidra projects. This page walks you through the initial setup process and your first analysis workflow. We focus on the three essential steps:

1. **Environment validation** — Ensuring Ghidra, JDK, and API credentials are properly configured
2. **Setup command** — Running `kong setup` to verify your environment
3. **First analysis** — Executing `kong analyze` on a test binary

For information about the internal analysis pipeline, see [Five-Phase Pipeline](#3.2). For advanced configuration options, see [Configuration Management](#10.3).

---

## System Requirements

Kong requires specific external dependencies before it can analyze binaries. The system has three critical components that must be properly configured:

| Component | Requirement | Purpose | Auto-Detection |
|-----------|------------|---------|----------------|
| **Python** | 3.11+ | Runtime environment | Via interpreter |
| **Ghidra** | 11.x | Binary analysis platform | ENV or Homebrew |
| **JDK** | 21+ | Required by Ghidra | JAVA_HOME or system |
| **LLM API** | Valid key | LLM analysis engine | `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` |
| **Python Libraries** | See below | Core dependencies | pip/poetry/uv |

### Python Dependencies

```
Title: Core Python Dependencies
```

| Library | Version | Purpose |
|---------|---------|---------|
| `pyghidra` | 2.2.1+ | Ghidra Python bindings |
| `jpype1` | 1.6.0+ | Java-Python bridge |
| `anthropic` | 0.40+ | Anthropic (Claude) API client |
| `openai` | 1.0+ | OpenAI (GPT) API client |
| `click` | 8.1+ | CLI framework |
| `textual` | 1.0+ | TUI interface |
| `rich` | 13.0+ | Terminal formatting |
| `lief` | 0.15+ | Binary parsing |
| `z3-solver` | 4.12+ | Deobfuscation engine |
| `json-repair` | 0.58.5+ | Repair malformed JSON from LLMs |

**Sources:** [pyproject.toml:22-33]()

---

## CLI Command Structure

Kong provides four commands through its CLI interface. Understanding this structure helps navigate the initial setup workflow.

```mermaid
graph TB
    CLI["kong CLI<br/>(kong.__main__.cli)"]
    
    Setup["kong setup<br/>@cli.command()<br/>Guided configuration"]
    Info["kong info<br/>@cli.command()<br/>Binary inspection"]
    Analyze["kong analyze<br/>@cli.command()<br/>Full analysis pipeline"]
    Eval["kong eval<br/>@cli.command(name='eval')<br/>Quality assessment"]
    
    CLI --> Setup
    CLI --> Info
    CLI --> Analyze
    CLI --> Eval
    
    Setup --> CheckAPIKey["check_api_key()<br/>kong.banner:88-90"]
    Setup --> GhidraConfig["GhidraConfig()<br/>kong.config:26-34"]
    
    Info --> GhidraClient["GhidraClient<br/>kong.ghidra.client"]
    
    Analyze --> Supervisor["Supervisor<br/>kong.agent.supervisor"]
    Analyze --> CreateLLMClient["create_llm_client()<br/>kong.__main__:56-74"]
    
    Eval --> eval_score["eval_score()<br/>kong.evals.harness"]
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:129-150](), [kong/__main__.py:191-210](), [kong/__main__.py:213-239](), [kong/__main__.py:242-269](), [kong/banner.py:88-90](), [kong/config.py:26-34]()

---

## Environment Setup Workflow

Before running any analysis, Kong validates your environment through the `kong setup` command. This interactive workflow checks for required dependencies and provides installation guidance.

```mermaid
stateDiagram-v2
    [*] --> RunSetup: kong setup
    
    RunSetup --> CheckAPIKey: Execute setup()
    
    state CheckAPIKey {
        [*] --> GetEnabledProviders: get_enabled_providers()
        GetEnabledProviders --> LoopProviders: For each provider (Anthropic, OpenAI, Custom)
        LoopProviders --> LoadDotenv: _load_dotenv(provider)
        LoadDotenv --> EnvCheck: check_api_key(provider)
        EnvCheck --> KeyFound: API key found for provider
        EnvCheck --> PromptUser: Key missing for provider
        
        PromptUser --> SelectProvider: User selects provider
        SelectProvider --> EnterKey: User enters API key
        EnterKey --> SaveKey: save_setup()
        SaveKey --> KeyFound
        
        KeyFound --> MaskDisplay: Mask key for display
    }
    
    CheckAPIKey --> CheckGhidra: Step 2
    
    state CheckGhidra {
        [*] --> InitConfig
        InitConfig --> FindInstall: GhidraConfig()
        FindInstall --> CheckEnvVar: GHIDRA_INSTALL_DIR?
        CheckEnvVar --> Found: Path exists
        CheckEnvVar --> CheckHomebrew: Not set
        
        CheckHomebrew --> BrewQuery: subprocess.run(['brew', '--prefix', 'ghidra'])
        BrewQuery --> Found: Success
        BrewQuery --> CheckCommon: Command failed
        
        CheckCommon --> GlobSearch: glob.glob('/Applications/ghidra*')
        GlobSearch --> Found: Match found
        GlobSearch --> NotFound: No match
        
        Found --> VerifyAnalyzeHeadless: Check support/analyzeHeadless
        NotFound --> DisplayInstructions: Show install steps
    }
    
    CheckGhidra --> DisplayStatus
    
    DisplayStatus --> AllGood: All dependencies OK
    DisplayStatus --> MissingDeps: Some missing
    
    AllGood --> [*]: Ready for analysis
    MissingDeps --> [*]: Follow instructions
```

### Setup Command Implementation

The `setup` command in [kong/__main__.py:242-269]() orchestrates environment validation through two distinct checks:

**Step 1: API Key Validation**
- Iterates through enabled LLM providers (Anthropic, OpenAI, Custom) using `get_enabled_providers()` [kong/__main__.py:28]().
- For each provider, it calls `check_api_key()` [kong/banner.py:88-90]() which attempts to load the API key from environment variables or `.env` files using `_load_dotenv()` [kong/banner.py:63-86]().
- If a key is missing, the user is prompted to select a provider and enter their API key, which is then saved using `save_setup()` [kong/__main__.28]().
- Displays masked key if found: `sk-ant-...last4` or `sk-...last4`.

**Step 2: Ghidra Detection**
- Instantiates `GhidraConfig()` [kong/config.py:26-34]() which triggers automatic detection via `find_ghidra_install()` [kong/config.py:9]().
- Searches in order: `GHIDRA_INSTALL_DIR` → Homebrew → Common paths.
- Verifies `support/analyzeHeadless` script exists.
- Displays installation instructions if not found.

**Sources:** [kong/__main__.py:28](), [kong/__main__.py:242-269](), [kong/banner.py:63-90](), [kong/config.py:9](), [kong/config.py:26-34]()

---

## First Analysis Workflow

Once your environment is configured, the `kong analyze` command executes the full analysis pipeline. The workflow differs between headless and TUI modes.

```mermaid
graph TB
    InvokeAnalyze["User runs: kong analyze binary.elf"]
    
    ParseArgs["Parse CLI arguments<br/>kong.__main__:191-210"]
    CreateConfig["Build KongConfig<br/>ghidra, output, headless flags"]
    
    ValidateEnv["Environment checks"]
    ResolveProvider["resolve_provider()<br/>kong.__main__:94-127"]
    CheckAPI["check_api_key()<br/>kong.banner:88-90"]
    CheckGhidra["config.ghidra.install_dir<br/>kong.config:26-34"]
    
    InitGhidra["Initialize GhidraClient<br/>kong.ghidra.client:131-135"]
    OpenBinary["client.open()<br/>May take 30-60s on first run"]
    GetBinaryInfo["client.get_binary_info()<br/>Architecture, format, compiler"]
    
    InitLLM["create_llm_client()<br/>kong.__main__:56-74"]
    
    CreateSupervisor["Supervisor(client, config, llm_client)<br/>kong.agent.supervisor:160"]
    
    ChooseMode{Execution mode?}
    
    HeadlessMode["Headless Mode<br/>supervisor.on_event(print_event)<br/>kong.__main__:200"]
    TUIMode["TUI Mode<br/>KongApp(supervisor)<br/>kong.__main__:203"]
    
    RunPipeline["supervisor.run()<br/>Execute five-phase pipeline"]
    
    DisplayStats["_print_final_stats()<br/>kong.__main__:152-189"]
    
    OutputFiles["Output files generated<br/>analysis.json<br/>decompiled.c<br/>events.log"]
    
    InvokeAnalyze --> ParseArgs
    ParseArgs --> CreateConfig
    CreateConfig --> ValidateEnv
    
    ValidateEnv --> ResolveProvider
    ResolveProvider --> CheckAPI
    CheckAPI --> CheckGhidra
    
    CheckGhidra --> InitGhidra
    InitGhidra --> OpenBinary
    OpenBinary --> GetBinaryInfo
    GetBinaryInfo --> InitLLM
    InitLLM --> CreateSupervisor
    
    CreateSupervisor --> ChooseMode
    
    ChooseMode -->|"--headless"| HeadlessMode
    ChooseMode -->|"default"| TUIMode
    
    HeadlessMode --> RunPipeline
    TUIMode --> RunPipeline
    
    RunPipeline --> DisplayStats
    DisplayStats --> OutputFiles
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:94-127](), [kong/__main__.py:152-189](), [kong/__main__.py:191-210](), [kong/banner.py:88-90](), [kong/config.py:26-34]()

### Analyze Command Parameters

The `analyze` command accepts several configuration options defined in [kong/__main__.py:191-210]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary` | Path | Required | Path to stripped binary file |
| `--headless` | Flag | False | Run without TUI (for CI/Docker) |
| `--output` / `-o` | Path | `./kong_output` | Output directory. |
| `--format` / `-f` | Choice | `["source", "json", "ghidra"]` | Output formats: source, json, ghidra |
| `--ghidra-dir` | Path | Auto-detected | Override Ghidra installation path |
| `--provider` | Choice | Auto-detected | LLM provider: `anthropic`, `openai`, `custom` |
| `--model` | String | `claude-opus-4-6` (Anthropic), `gpt-4o` (OpenAI) | LLM model to use |
| `--base-url` | URL | None | Base URL for custom (OpenAI-compatible) LLM provider |

### Execution Mode Comparison

Kong supports two execution modes based on the `--headless` flag:

**Headless Mode** [kong/__main__.py:200]()
- Prints events directly to console via `print_event()` callback.
- Styled output using Rich library color codes.
- Suitable for CI/CD pipelines and Docker containers.
- Events logged immediately as they occur.

**TUI Mode** [kong/__main__.py:203]()
- Launches interactive Textual-based interface via `KongApp`.
- Real-time progress widgets updated by event stream.
- Supports pause/resume/export controls.
- Default mode for interactive terminal sessions.

**Sources:** [kong/__main__.py:191-210]()

---

## Understanding Analysis Outputs

After a successful analysis run, Kong generates multiple output files in the configured output directory (default: `./kong_output`):

| File | Format | Purpose |
|------|--------|---------|
| `decompiled.c` | C source | Reconstructed source code with inferred names and types |
| `analysis.json` | JSON | Structured metadata: functions, signatures, confidence scores |
| `events.log` | Text | Complete trace of analysis pipeline events |
| `*.gzf` | Ghidra | Updated Ghidra project file (if `ghidra` format selected) |

### Analysis Statistics Display

Both execution modes conclude by displaying analysis statistics via `_print_final_stats()` in [kong/__main__.py:152-189]():

```
Results: 45/50 functions named (40 renamed, 5 confirmed)
Confidence: 30 high, 10 med, 5 low
LLM calls: 47
  claude-opus-4-6: 47 calls, $2.3450
Tokens: 1,234,567 in / 89,012 out / 1,323,579 total
Cost: $2.3450
Duration: 324.5s
```

**Metrics Explained:**
- **named/total_functions** — How many functions received names (vs original count).
- **renamed** — Functions that received new names (were previously unnamed/generic).
- **confirmed** — Functions that kept their original names (matched signatures).
- **Confidence levels** — Distribution of name confidence scores: high (≥80), medium (≥50), low (<50).
- **LLM calls** — Number of API requests to the LLM.
- **Tokens** — Total input and output tokens used by the LLM.
- **Cost** — Total USD cost of LLM API usage (not tracked for custom providers).

**Sources:** [kong/__main__.py:152-189]()

---

## Environment Validation Code Paths

Understanding how Kong validates your environment helps troubleshoot setup issues. Here are the key validation functions and their file locations:

### API Key Detection

```mermaid
graph LR
    check_api_key["check_api_key(provider)<br/>kong/banner.py:88-90"]
    _load_dotenv["_load_dotenv(provider)<br/>kong/banner.py:63-86"]
    
    EnvCheck["Check os.environ[ENV_VAR]"]
    LoadCwd["Load .env from cwd"]
    LoadPkgRoot["Load .env from package root"]
    
    check_api_key --> _load_dotenv
    _load_dotenv --> EnvCheck
    EnvCheck -->|"Not found"| LoadCwd
    LoadCwd -->|"Not found"| LoadPkgRoot
    LoadPkgRoot --> EnvCheck
    
    EnvCheck -->|"Found"| Return["Return True"]
    LoadPkgRoot -->|"Still missing"| ReturnFalse["Return False"]
```

The API key validation follows this search order for a given `LLMProvider` (e.g., `ANTHROPIC_API_KEY` for Anthropic, `OPENAI_API_KEY` for OpenAI):
1. Check the specific environment variable (e.g., `ANTHROPIC_API_KEY`) in the current environment.
2. Load `.env` from the current working directory.
3. Load `.env` from the package root (two levels up from `kong/banner.py`).
4. Parse lines starting with `{ENV_VAR}=`.
5. Return `True` if found, `False` otherwise.

**Sources:** [kong/banner.py:43-50](), [kong/banner.py:63-90]()

### Ghidra Installation Detection

The `GhidraConfig` class performs automatic detection through `find_ghidra_install()` [kong/config.py:9]() which searches in this priority order:

1. **Environment Variable:** `GHIDRA_INSTALL_DIR` if set and valid.
2. **Homebrew:** `brew --prefix ghidra` → `{prefix}/libexec`.
3. **Common Paths:** Glob patterns like `/Applications/ghidra*`, `/opt/ghidra*`.
4. **Validation:** Verify `support/analyzeHeadless` script exists.

Similarly, JDK detection through `find_java_home()` searches:

1. **Environment Variable:** `JAVA_HOME` if version ≥ 21.
2. **macOS Utility:** `/usr/libexec/java_home -v 21`.
3. **Homebrew OpenJDK:** `brew --prefix openjdk` → `{prefix}/libexec/openjdk.jdk/Contents/Home`.
4. **Version Check:** Parse `java -version` output to ensure JDK 21+.

**Sources:** [kong/config.py:9]()

---

## Quick Command Reference

Here's a quick reference for the four main Kong commands:

| Command | Purpose | Example |
|---------|---------|---------|
| `kong setup` | Validate environment configuration | `kong setup` |
| `kong info <binary>` | Display binary metadata without analysis | `kong info ./binary.elf` |
| `kong analyze <binary>` | Run full analysis pipeline | `kong analyze ./binary.elf --output ./results` |
| `kong eval <json> <source>` | Evaluate analysis quality against ground truth | `kong eval ./analysis.json ./original_source.c` |

### Common Usage Patterns

**Initial Setup and First Analysis:**
```bash
# Step 1: Verify environment
export ANTHROPIC_API_KEY="sk-ant-..." # Or OPENAI_API_KEY="sk-..."
kong setup

# Step 2: Quick binary inspection
kong info ./target_binary

# Step 3: Run analysis
kong analyze ./target_binary --output ./results

# Step 4: (Optional) Evaluate against known source
kong eval ./results/analysis.json ./original_source.c
```

**Headless CI/CD Usage:**
```bash
# Run without TUI for automated pipelines
kong analyze ./binary.elf --headless --output ./output --format json
```

**Sources:** [kong/__main__.py:129-269]()

---

## What Happens During Analysis

When you run `kong analyze`, the system executes a five-phase pipeline orchestrated by the `Supervisor` class. Here's a high-level overview of what happens:

```mermaid
graph LR
    Start["Binary loaded<br/>in Ghidra"]
    
    Phase1["TRIAGE<br/>Enumerate functions<br/>Match signatures<br/>Build work queue"]
    
    Phase2["ANALYSIS<br/>Process functions<br/>bottom-up<br/>LLM analysis"]
    
    Phase3["CLEANUP<br/>Unify types<br/>Retry signatures"]
    
    Phase4["SYNTHESIS<br/>Refine globals<br/>Cross-function<br/>analysis"]
    
    Phase5["EXPORT<br/>Generate outputs<br/>analysis.json<br/>decompiled.c"]
    
    Start --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
```

Each phase emits events that are routed to either the console (headless mode) or TUI widgets (interactive mode). The complete pipeline is described in [Five-Phase Pipeline](#3.2).

**Key Points:**
- **Triage** identifies which functions need analysis and their dependencies.
- **Analysis** uses an LLM (e.g., Claude, GPT) to infer function names, parameters, and return types.
- **Cleanup** resolves type conflicts and applies deferred signature matches.
- **Synthesis** performs cross-function refinement of global variables and struct definitions.
- **Export** writes final results in multiple formats.

**Sources:** High-level diagrams provided in context

---

## Next Steps

After completing your first analysis, explore these topics:

- **[Installation and Dependencies](#2.1)** — Detailed setup instructions including Python dependencies, Ghidra, JDK, and API keys.
- **[Quick Start Guide](#2.2)** — Step-by-step tutorial for running your first binary analysis.
- **[Command Line Interface](#6.1)** — Complete CLI reference with all options.
- **[Text User Interface (TUI)](#6.2)** — TUI controls and widgets documentation.
- **[Five-Phase Pipeline](#3.2)** — Detailed explanation of analysis stages.
- **[Evaluation and Metrics](#7)** — How to assess analysis quality.

For troubleshooting installation issues, see [Installation and Dependencies](#2.1). For advanced configuration options, see [Configuration Management](#10.3).

---

