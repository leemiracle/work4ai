<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 3 CLI Commands Reference · fetched 2026-11-25 -->

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/__init__.py](src/stt_benchmark/cli/__init__.py)

</details>



This page provides a comprehensive reference for all `stt-benchmark` command-line interface commands. It covers command structure, common options, workflows, and implementation details.

For detailed documentation of individual commands and their options, see the sub-pages:
- Download command: [3.1](#3.1)
- Run command: [3.2](#3.2)
- Ground-truth command and subcommands: [3.3](#3.3)
- WER command: [3.4](#3.4)
- Report command: [3.5](#3.5)
- Export command: [3.6](#3.6)

For step-by-step workflows using these commands, see [Workflows & Best Practices](#6).

## Command Structure Overview

The CLI provides six main commands that execute the complete benchmarking pipeline from data acquisition through analysis:

```bash
uv run stt-benchmark <command> [options]
```

**Main Commands:**

| Command | Purpose | Typical Usage Order |
|---------|---------|-------------------|
| `download` | Acquire audio samples from HuggingFace dataset | 1st - Data preparation |
| `run` | Execute STT benchmarks and measure TTFS latency | 2nd - Benchmarking |
| `ground-truth` | Generate/manage reference transcriptions | 3rd - Quality assurance |
| `wer` | Calculate Semantic WER using Claude | 4th - Accuracy evaluation |
| `report` | Generate service comparison tables and analysis | 5th - Results analysis |
| `export` | Export data for provider verification | Optional - Provider collaboration |

**Ground-truth Subcommands:**

The `ground-truth` command includes five subcommands for different ground truth workflows:

| Subcommand | Purpose |
|------------|---------|
| (no subcommand) | Direct generation - transcribe and save to database immediately |
| `iterate` | Create timestamped JSONL runs for review workflow |
| `list` | List available transcription runs |
| `review` | Interactive review with audio playback and editing |
| `import` | Import JSONL files with human corrections to database |
| `edit` | Edit specific sample ground truth in database |

Sources: [docs/cli.md:1-642](), [README.md:152-199]()

## CLI Architecture and Code Mapping

The following diagram shows how CLI commands map to their implementation modules and core system components:

**CLI Command to Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainCLI["stt-benchmark<br/>(cli/__init__.py)"]
    end
    
    subgraph "Command Implementations"
        DownloadCmd["download command<br/>(cli/download.py)"]
        RunCmd["run command<br/>(cli/run.py)"]
        GTCmd["ground-truth command<br/>(cli/ground_truth.py)"]
        WERCmd["wer command<br/>(cli/wer.py)"]
        ReportCmd["report command<br/>(cli/report.py)"]
        ExportCmd["export command<br/>(cli/export.py)"]
    end
    
    subgraph "Core Components"
        DatasetDownloader["DatasetDownloader<br/>(dataset_downloader.py)"]
        BenchmarkRunner["BenchmarkRunner<br/>(benchmark_runner.py)"]
        GeminiTranscriber["GeminiTranscriber<br/>(gemini_transcriber.py)"]
        SemanticWER["SemanticWERCalculator<br/>(semantic_wer_calculator.py)"]
        Statistics["Statistics<br/>(analysis/statistics.py)"]
        DBManager["DatabaseManager<br/>(storage/database.py)"]
    end
    
    subgraph "Database Layer"
        MainDB["results.db<br/>(main database)"]
        TestDB["test_results.db<br/>(--test flag)"]
    end
    
    MainCLI --> DownloadCmd
    MainCLI --> RunCmd
    MainCLI --> GTCmd
    MainCLI --> WERCmd
    MainCLI --> ReportCmd
    MainCLI --> ExportCmd
    
    DownloadCmd --> DatasetDownloader
    RunCmd --> BenchmarkRunner
    GTCmd --> GeminiTranscriber
    WERCmd --> SemanticWER
    ReportCmd --> Statistics
    ExportCmd --> Statistics
    
    DatasetDownloader --> DBManager
    BenchmarkRunner --> DBManager
    GeminiTranscriber --> DBManager
    SemanticWER --> DBManager
    Statistics --> DBManager
    
    DBManager -->|"default"| MainDB
    DBManager -->|"--test flag"| TestDB
```

Sources: [src/stt_benchmark/cli/__init__.py:1-2](), [docs/cli.md:1-20]()

## Command Dependency and Data Flow

Commands follow a sequential pipeline with specific dependencies. Some commands can be executed independently, while others require data from previous steps:

**Command Dependency Graph**

```mermaid
graph TB
    subgraph "Phase 1: Data Preparation"
        Download["download<br/>Acquires audio samples<br/>Registers to samples table"]
    end
    
    subgraph "Phase 2: Benchmarking"
        Run["run<br/>Measures TTFS latency<br/>Stores to benchmark_results table"]
    end
    
    subgraph "Phase 3: Ground Truth (Two Paths)"
        GTDirect["ground-truth<br/>(no subcommand)<br/>Direct to database"]
        GTIterate["ground-truth iterate<br/>Creates JSONL runs"]
        GTList["ground-truth list<br/>Shows available runs"]
        GTReview["ground-truth review<br/>Human QA with audio"]
        GTImport["ground-truth import<br/>JSONL to database"]
        GTEdit["ground-truth edit<br/>Direct database edits"]
    end
    
    subgraph "Phase 4: Evaluation"
        WER["wer<br/>Calculates semantic WER<br/>Stores to wer_metrics table"]
    end
    
    subgraph "Phase 5: Analysis"
        Report["report<br/>Service comparison tables"]
        ReportDetail["report --service<br/>Detailed per-service analysis"]
        Export["export<br/>Provider verification packages"]
    end
    
    Download -->|"Provides audio samples"| Run
    Download -->|"Provides audio samples"| GTDirect
    Download -->|"Provides audio samples"| GTIterate
    
    GTDirect -->|"Provides ground truth"| WER
    
    GTIterate --> GTList
    GTList --> GTReview
    GTReview -->|"Creates _notes.jsonl"| GTImport
    GTImport -->|"Provides ground truth"| WER
    GTEdit -->|"Updates ground truth"| WER
    
    Run -->|"Provides transcriptions"| WER
    WER -->|"Provides WER metrics"| Report
    WER -->|"Provides WER metrics"| ReportDetail
    
    Run -->|"Provides TTFS data"| Report
    Run -->|"Provides TTFS data"| ReportDetail
    Run -->|"Provides transcriptions"| Export
    WER -->|"Provides WER data"| Export
```

**Key Dependencies:**

- `run` requires: Audio samples from `download`
- `ground-truth` requires: Audio samples from `download`
- `wer` requires: Ground truth AND transcriptions from `run`
- `report` requires: Results from `run` (TTFS only) OR `run` + `wer` (full metrics)
- `export` requires: Results from `run` and optionally `wer`

Sources: [docs/cli.md:580-642](), [README.md:58-76]()

## Common Options and Patterns

Several flags and patterns are used consistently across multiple commands:

### Database Selection: --test Flag

All commands that interact with the database support the `--test` flag to use a separate test database:

| Command | Test Flag Behavior |
|---------|-------------------|
| `run --test` | Stores benchmarks to `test_results.db` |
| `ground-truth import --test` | Imports to `test_results.db` |
| `wer --test` | Reads from and writes to `test_results.db` |
| `report --test` | Displays data from `test_results.db` |
| `export --test` | Exports from `test_results.db` |

**Important:** The test database is completely isolated. Ground truth must be imported separately to `test_results.db` for WER calculations to work.

Sources: [docs/cli.md:517-576]()

### Service Selection: --services Flag

The `--services` option controls which STT services to operate on:

```bash
# Single service
--services deepgram

# Multiple services (comma-separated)
--services deepgram,openai,assemblyai

# All configured services
--services all
```

Used by: `run`, `wer`

Sources: [docs/cli.md:66-110]()

### Limiting Operations: --limit Flag

The `--limit` option restricts the number of samples processed:

```bash
# Download 50 samples instead of default 100
download --limit 50

# Run benchmarks on first 10 samples only
run --services deepgram --limit 10

# Generate ground truth for 100 samples
ground-truth --limit 100
```

Used by: `download` (as `--num-samples`), `run`, `ground-truth`

Sources: [docs/cli.md:34-53](), [docs/cli.md:66-110]()

### Force Operations: --force Flags

Force flags override existing data:

| Command | Flag | Behavior |
|---------|------|----------|
| `ground-truth --force` | `-f, --force` | Re-transcribe samples with existing ground truth |
| `ground-truth import --force` | `-f, --force` | Overwrite existing ground truth in database |
| `wer --force-recalculate` | `-f, --force-recalculate` | Delete existing WER metrics and recalculate |
| `run --no-skip-existing` | (inverse flag) | Re-benchmark samples with existing results |

Sources: [docs/cli.md:118-151](), [docs/cli.md:324-350]()

## Environment Variable Requirements

Different commands require different API keys configured in the `.env` file:

**Environment Variables by Command**

```mermaid
graph LR
    subgraph "Environment (.env file)"
        GoogleKey["GOOGLE_API_KEY"]
        AnthropicKey["ANTHROPIC_API_KEY"]
        DeepgramKey["DEEPGRAM_API_KEY"]
        OpenAIKey["OPENAI_API_KEY"]
        AssemblyKey["ASSEMBLYAI_API_KEY"]
        OtherKeys["... 15+ other STT keys"]
    end
    
    subgraph "Commands"
        GT["ground-truth"]
        WER["wer"]
        Run["run --services"]
    end
    
    GoogleKey -->|"Required"| GT
    AnthropicKey -->|"Required"| WER
    
    DeepgramKey -->|"If using deepgram"| Run
    OpenAIKey -->|"If using openai"| Run
    AssemblyKey -->|"If using assemblyai"| Run
    OtherKeys -->|"If using service"| Run
```

**Required Variables:**

| Command | Required Variables | Purpose |
|---------|-------------------|---------|
| `download` | None | Uses public HuggingFace dataset |
| `run` | Service-specific API keys | STT service authentication |
| `ground-truth` | `GOOGLE_API_KEY` | Gemini transcription |
| `wer` | `ANTHROPIC_API_KEY` | Claude semantic evaluation |
| `report` | None | Reads from database only |
| `export` | None | Reads from database only |

Sources: [docs/cli.md:503-514](), [README.md:88-94]()

## Command Output Structure

Commands write to different locations in the `stt_benchmark_data/` directory:

**File System Layout**

```mermaid
graph TB
    subgraph "stt_benchmark_data/"
        Audio["audio/<br/>PCM files from download"]
        MainDB["results.db<br/>Main production database"]
        TestDB["test_results.db<br/>Test database (--test flag)"]
        GTRuns["ground_truth_runs/<br/>JSONL iteration files"]
        Reports["validation_summary.txt<br/>validation_full.csv<br/>(from report command)"]
    end
    
    subgraph "Database Tables"
        Samples["samples table"]
        Benchmarks["benchmark_results table"]
        GroundTruths["ground_truths table"]
        WERMetrics["wer_metrics table"]
        SemanticTraces["semantic_wer_traces table"]
    end
    
    Audio -.->|"Referenced by"| Samples
    MainDB --> Samples
    MainDB --> Benchmarks
    MainDB --> GroundTruths
    MainDB --> WERMetrics
    MainDB --> SemanticTraces
    
    TestDB --> Samples
    TestDB --> Benchmarks
    TestDB --> GroundTruths
    TestDB --> WERMetrics
```

**Command Output Mapping:**

| Command | Writes To | Data Written |
|---------|-----------|--------------|
| `download` | `audio/`, `samples` table | PCM files, sample metadata |
| `run` | `benchmark_results` table | TTFS metrics, transcriptions, errors |
| `ground-truth` (direct) | `ground_truths` table | Gemini transcriptions |
| `ground-truth iterate` | `ground_truth_runs/*.jsonl` | Timestamped JSONL files |
| `ground-truth review` | `ground_truth_runs/*_notes.jsonl` | Human corrections |
| `ground-truth import` | `ground_truths` table | Merged AI + human corrections |
| `wer` | `wer_metrics`, `semantic_wer_traces` tables | WER calculations, Claude reasoning |
| `report` | `validation_summary.txt`, `validation_full.csv` | Analysis reports (optional) |
| `export` | `export_{service}/` directory | CSV/JSON/README package |

Sources: [README.md:201-221](), [docs/cli.md:406-423](), [docs/cli.md:462-499]()

## Workflow Patterns

### Quick Test Workflow

Test a service configuration without affecting production data:

```bash
# Test transcription only (no WER)
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing
uv run stt-benchmark report --test

# Clean up
rm ./stt_benchmark_data/test_results.db
```

Sources: [docs/cli.md:531-548]()

### Full Test with WER

Test with complete WER evaluation:

```bash
# 1. Run benchmarks
uv run stt-benchmark run --test --services deepgram --limit 100

# 2. Import ground truth to test DB
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl --test

# 3. Calculate WER
uv run stt-benchmark wer --test

# 4. View results
uv run stt-benchmark report --test
```

Sources: [docs/cli.md:550-576]()

### Production Benchmarking Workflow

Complete end-to-end production workflow:

```bash
# 1. Download samples
uv run stt-benchmark download --num-samples 1000

# 2. Run benchmarks
uv run stt-benchmark run --services deepgram,assemblyai,openai

# 3. Generate ground truth for review
uv run stt-benchmark ground-truth iterate --samples 1000

# 4. Review and correct (can be done in batches)
uv run stt-benchmark ground-truth list
uv run stt-benchmark ground-truth review <run_id>

# 5. Import with corrections
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/<run_id>.jsonl

# 6. Calculate WER
uv run stt-benchmark wer

# 7. View results
uv run stt-benchmark report
uv run stt-benchmark report --service deepgram --errors 10
```

Sources: [docs/cli.md:580-613]()

### Re-running After Updates

Update ground truth and recalculate WER:

```bash
# Re-import with updated corrections
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/<run_id>.jsonl --force

# Recalculate WER
uv run stt-benchmark wer --force-recalculate

# View updated results
uv run stt-benchmark report
```

Sources: [docs/cli.md:615-628]()

## Command Execution Flow

The following diagram shows the internal execution flow when a command is invoked:

**Command Execution Architecture**

```mermaid
graph TB
    CLI["CLI Entry<br/>(stt-benchmark command)"]
    
    subgraph "Initialization"
        EnvLoad["Load .env<br/>get_config()"]
        DBInit["Initialize DatabaseManager<br/>--test flag determines db path"]
    end
    
    subgraph "Command Execution"
        ParseArgs["Parse command & options<br/>(Click framework)"]
        ValidateArgs["Validate arguments<br/>(service names, file paths)"]
        ExecuteCore["Execute core logic<br/>(DatasetDownloader, BenchmarkRunner, etc.)"]
    end
    
    subgraph "Data Persistence"
        DBWrite["Write to database<br/>(results.db or test_results.db)"]
        FileWrite["Write to filesystem<br/>(audio/, ground_truth_runs/)"]
    end
    
    subgraph "Output"
        ConsoleOut["Console output<br/>(progress, tables, errors)"]
        FileOut["File output<br/>(CSV, JSON, reports)"]
    end
    
    CLI --> EnvLoad
    EnvLoad --> DBInit
    DBInit --> ParseArgs
    ParseArgs --> ValidateArgs
    ValidateArgs --> ExecuteCore
    
    ExecuteCore --> DBWrite
    ExecuteCore --> FileWrite
    ExecuteCore --> ConsoleOut
    ExecuteCore --> FileOut
```

**Key Implementation Details:**

1. **Environment Loading**: All commands use `get_config()` from [config module] to load `.env` variables
2. **Database Selection**: The `--test` flag is processed early to determine database path (`results.db` vs `test_results.db`)
3. **Click Framework**: All commands use Click decorators for argument parsing and validation
4. **Progress Display**: Commands use rich console output with progress bars and tables
5. **Error Handling**: Commands validate prerequisites (e.g., `wer` checks for ground truth existence)

Sources: [docs/cli.md:1-642]()

## Special Considerations

### Sample ID Matching

The `ground-truth edit` command supports partial sample ID matching for convenience:

```bash
# Full sample ID
uv run stt-benchmark ground-truth edit f3464b75-1a2b-3c4d-5e6f-7890abcdef12

# Partial ID (matches prefix)
uv run stt-benchmark ground-truth edit f3464b75

# Even shorter prefix (if unique)
uv run stt-benchmark ground-truth edit f346
```

Sources: [docs/cli.md:303-316]()

### Skip Existing Behavior

By default, `run` skips samples that already have benchmark results:

```bash
# Default behavior: skip existing results
uv run stt-benchmark run --services deepgram

# Force re-benchmark all samples
uv run stt-benchmark run --services deepgram --no-skip-existing
```

This allows incremental benchmarking when adding new samples or services.

Sources: [docs/cli.md:66-110]()

### JSONL Import Auto-Detection

The `ground-truth import` command automatically detects and merges `_notes.jsonl` sidecar files:

```bash
# Import main JSONL file
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl

# Automatically finds and merges corrections from:
# stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06_notes.jsonl
```

The system preserves both the original AI transcription and human-corrected text in the database.

Sources: [docs/cli.md:196-221]()

---

