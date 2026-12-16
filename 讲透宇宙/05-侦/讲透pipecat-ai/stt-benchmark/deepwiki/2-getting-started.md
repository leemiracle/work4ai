<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of how to install and configure the STT Benchmark tool and run your first benchmark. For detailed installation instructions, see [Installation](#2.1). For API key configuration, see [Service Configuration](#2.2). For a step-by-step walkthrough, see [Quick Start Guide](#2.3).

## Purpose and Scope

This guide covers the initial setup required to run STT benchmarks, including:
- Installing Python dependencies using `uv`
- Configuring API credentials for STT services and LLM evaluation
- Understanding the basic CLI command structure
- Running a minimal workflow to obtain TTFS and WER results

For understanding the benchmark methodology and metrics, see [Core Concepts](#1.2). For comprehensive CLI command documentation, see [CLI Commands Reference](#3).

## Prerequisites

The STT Benchmark system requires:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Python** | 3.10, 3.11, or 3.12 | Version 3.13+ not supported due to `pipecat-ai` dependency constraints |
| **Package Manager** | `uv` | Recommended for dependency management; see [uv installation](https://docs.astral.sh/uv/) |
| **Operating System** | Linux, macOS, Windows | Audio playback requires platform-specific dependencies |
| **API Keys** | Various | Required for STT services, Gemini (ground truth), and Claude (WER evaluation) |

Sources: [pyproject.toml:6](), [README.md:80]()

## Installation Flow

The installation process follows a three-stage pipeline:

```mermaid
graph LR
    Clone["Clone Repository"]
    Sync["uv sync"]
    EnvSetup["Configure .env"]
    Verify["Verify Installation"]
    
    Clone --> Sync
    Sync --> EnvSetup
    EnvSetup --> Verify
    
    Sync -.->|"Installs"| PipecatDeps["pipecat-ai[assemblyai,aws,azure,...]"]
    Sync -.->|"Installs"| LLMDeps["google-genai, anthropic"]
    Sync -.->|"Installs"| StorageDeps["aiosqlite, datasets"]
    Sync -.->|"Installs"| CLIDeps["typer, rich"]
    
    EnvSetup -.->|"Requires"| APIKeys["API keys for:<br/>- STT services<br/>- GOOGLE_API_KEY (Gemini)<br/>- ANTHROPIC_API_KEY (Claude)"]
```

**Title: Installation and Dependency Setup Flow**

The `uv sync` command reads [pyproject.toml:22-48]() to install the `pipecat-ai` framework with 20+ STT provider extras, LLM clients for ground truth generation (`google-genai`) and semantic WER evaluation (`anthropic`), and CLI tooling (`typer`, `rich`). The `.env` file configuration is validated at runtime by `get_config()` in the configuration module.

Sources: [pyproject.toml:22-48](), [README.md:80-86](), [env.example:1-67]()

## CLI Command Structure

The `stt-benchmark` CLI is structured as a multi-command application built with `typer`:

```mermaid
graph TB
    CLI["stt-benchmark<br/>(Entry point: cli.main:app)"]
    
    subgraph "Data Acquisition"
        Download["download<br/>DatasetDownloader"]
    end
    
    subgraph "Execution"
        Run["run<br/>BenchmarkRunner"]
    end
    
    subgraph "Quality Assurance"
        GroundTruth["ground-truth<br/>GeminiTranscriber"]
        GTIterate["ground-truth iterate"]
        GTReview["ground-truth review"]
        GTImport["ground-truth import"]
        GTEdit["ground-truth edit"]
    end
    
    subgraph "Evaluation"
        WER["wer<br/>Semantic WER Calculator"]
    end
    
    subgraph "Analysis"
        Report["report<br/>Statistics Engine"]
        Export["export"]
    end
    
    subgraph "Persistence"
        DB[("results.db<br/>(or test_results.db with --test)")]
        AudioFiles["stt_benchmark_data/audio/"]
    end
    
    CLI --> Download
    CLI --> Run
    CLI --> GroundTruth
    CLI --> WER
    CLI --> Report
    CLI --> Export
    
    GroundTruth --> GTIterate
    GroundTruth --> GTReview
    GroundTruth --> GTImport
    GroundTruth --> GTEdit
    
    Download -.->|"Writes samples to"| DB
    Download -.->|"Downloads to"| AudioFiles
    Run -.->|"Reads from"| AudioFiles
    Run -.->|"Writes benchmark_results to"| DB
    GroundTruth -.->|"Writes ground_truths to"| DB
    WER -.->|"Writes wer_metrics to"| DB
    Report -.->|"Reads from"| DB
    Export -.->|"Reads from"| DB
```

**Title: CLI Command Architecture and Data Flow**

The CLI entry point is registered in [pyproject.toml:61-62]() as `stt-benchmark = "stt_benchmark.cli.main:app"`. Each command corresponds to a specific phase in the benchmarking pipeline and interacts with SQLite database tables (`samples`, `benchmark_results`, `ground_truths`, `wer_metrics`) stored in `results.db` (or `test_results.db` when using the `--test` flag). Audio files are stored separately in the filesystem at `stt_benchmark_data/audio/` and referenced by `sample_id` in the database.

Sources: [pyproject.toml:61-62](), [README.md:151-199](), [README.md:203-220]()

## Minimal Workflow

The minimum workflow to obtain TTFS and WER metrics requires four sequential commands:

| Step | Command | Purpose | Output |
|------|---------|---------|--------|
| **1** | `download` | Acquire audio samples from HuggingFace dataset | `samples` table + audio files |
| **2** | `run` | Execute STT benchmarks, measure TTFS | `benchmark_results` table (transcriptions + TTFS) |
| **3** | `ground-truth` | Generate reference transcriptions via Gemini | `ground_truths` table |
| **4** | `wer` | Calculate semantic WER via Claude | `wer_metrics` table |

After these four steps, you can use `report` to view aggregated statistics:

```bash
# Minimal workflow example
uv run stt-benchmark download --num-samples 100
uv run stt-benchmark run --services deepgram,openai
uv run stt-benchmark ground-truth
uv run stt-benchmark wer
uv run stt-benchmark report
```

**Optional fifth step:** Use `report --service <name>` for detailed per-sample analysis or `export --service <name>` to generate provider verification packages.

Sources: [README.md:56-76](), [README.md:151-199]()

## Environment Configuration

API credentials are managed through a `.env` file. The system requires three categories of API keys:

```mermaid
graph TB
    EnvFile[".env file<br/>(copy from env.example)"]
    
    subgraph "STT Service Keys"
        STTSVC["DEEPGRAM_API_KEY<br/>OPENAI_API_KEY<br/>ASSEMBLYAI_API_KEY<br/>AWS_ACCESS_KEY_ID<br/>AZURE_SPEECH_API_KEY<br/>... (20+ services)"]
    end
    
    subgraph "LLM Service Keys"
        GoogleKey["GOOGLE_API_KEY<br/>(Gemini for ground truth)"]
        AnthropicKey["ANTHROPIC_API_KEY<br/>(Claude for semantic WER)"]
    end
    
    EnvFile --> STTSVC
    EnvFile --> GoogleKey
    EnvFile --> AnthropicKey
    
    STTSVC -.->|"Used by"| RunCmd["run command<br/>via pipecat-ai"]
    GoogleKey -.->|"Used by"| GTCmd["ground-truth command<br/>via google-genai"]
    AnthropicKey -.->|"Used by"| WERCmd["wer command<br/>via anthropic SDK"]
```

**Title: API Key Configuration and Usage**

To configure:
```bash
cp env.example .env
# Edit .env to add your API keys
```

**Minimum required keys for basic workflow:**
- At least one STT service key (e.g., `DEEPGRAM_API_KEY`)
- `GOOGLE_API_KEY` for ground truth generation
- `ANTHROPIC_API_KEY` for semantic WER evaluation

The configuration is loaded by `get_config()` and validated at runtime. Missing required keys will cause commands to fail with descriptive error messages.

Sources: [env.example:1-67](), [README.md:88-94]()

## Database and File Structure

After running the minimal workflow, the system creates the following structure:

```
stt_benchmark_data/
├── audio/                           # PCM audio files (16kHz)
│   ├── sample_0.wav
│   ├── sample_1.wav
│   └── ...
├── results.db                       # Main SQLite database
├── test_results.db                  # Test database (with --test flag)
├── ground_truth_runs/               # JSONL iteration files (optional)
│   ├── ground_truth_20240101_120000.jsonl
│   └── ground_truth_20240101_120000_notes.jsonl
└── validation_summary.txt           # Generated by report command
```

**Database schema (key tables):**

| Table | Created By | Contains |
|-------|------------|----------|
| `samples` | `download` | Audio sample metadata (file paths, durations) |
| `benchmark_results` | `run` | STT transcriptions + TTFS measurements |
| `ground_truths` | `ground-truth` | Gemini-generated reference transcriptions |
| `wer_metrics` | `wer` | Claude-calculated semantic WER scores |
| `semantic_wer_traces` | `wer` | Claude reasoning traces (debugging) |

Sources: [README.md:203-220](), [README.md:212-220]()

## Test vs Production Isolation

The system supports safe experimentation through database isolation:

```mermaid
graph LR
    ProdCmd["CLI commands<br/>(default mode)"]
    TestCmd["CLI commands<br/>(--test flag)"]
    
    ProdDB[("results.db")]
    TestDB[("test_results.db")]
    
    SharedAudio["stt_benchmark_data/audio/<br/>(shared filesystem)"]
    
    ProdCmd -->|"read/write"| ProdDB
    TestCmd -->|"read/write"| TestDB
    
    ProdDB -.->|"references"| SharedAudio
    TestDB -.->|"references"| SharedAudio
    
    ProdDB -.->|"one-time copy of samples"| TestDB
```

**Title: Database Isolation Strategy**

Using `--test` flag on any command switches the database to `test_results.db`, ensuring production data (`results.db`) is never modified. Audio files are shared between both databases to avoid duplication. On first use of `--test`, sample metadata is automatically copied from production, but ground truth and benchmark results must be generated separately for the test database.

**Example:**
```bash
# Test a new service configuration without affecting production
uv run stt-benchmark run --services deepgram --test
uv run stt-benchmark ground-truth --test
uv run stt-benchmark wer --test
uv run stt-benchmark report --test
```

For details on test workflows, see [Test vs Production Databases](#6.3).

Sources: [README.md:56-76]()

## Verification and Next Steps

To verify your installation:

```bash
# Check CLI is accessible
uv run stt-benchmark --help

# Download a small sample set
uv run stt-benchmark download --num-samples 10 --test

# Verify database was created
ls stt_benchmark_data/test_results.db
```

**Next steps:**
- **[Installation](#2.1)** - Detailed dependency installation and troubleshooting
- **[Service Configuration](#2.2)** - Complete API key setup for all supported services
- **[Quick Start Guide](#2.3)** - Step-by-step walkthrough with example outputs
- **[CLI Commands Reference](#3)** - Comprehensive command documentation
- **[Complete Benchmarking Workflow](#6.1)** - Production workflow best practices

Sources: [README.md:56-76](), [README.md:151-199]()

---

