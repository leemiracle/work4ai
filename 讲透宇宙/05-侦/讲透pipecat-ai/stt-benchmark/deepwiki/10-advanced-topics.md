<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 10 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This section covers advanced usage scenarios and development topics for users who want to extend, customize, or contribute to the STT Benchmark system. Topics include creating custom datasets for benchmarking, understanding the internal system architecture, setting up a development environment, and navigating the package structure.

For basic usage and getting started, see [Getting Started](#2). For understanding the measurement methodologies, see [TTFS Measurement Deep Dive](#4) and [Semantic WER Evaluation](#5). For working with the existing CLI commands, see [CLI Commands Reference](#3).

---

## Scope of Advanced Topics

This page addresses four main areas:

1. **Custom Datasets** - Creating HuggingFace-compatible datasets with your own audio samples and ground truth transcriptions
2. **System Architecture** - Internal design patterns including the PipelineTask observer pattern, database abstraction layers, and component interactions
3. **Development Setup** - Configuring a development environment, running tests, and understanding the project structure
4. **Package Structure** - Organization of Python modules and their responsibilities within the codebase

---

## Creating Custom Datasets

The STT Benchmark system uses HuggingFace datasets as the source for audio samples and ground truth transcriptions. While the default dataset is `pipecat-ai/stt-benchmark-data`, you can create custom datasets for specialized benchmarking scenarios.

### Dataset Format Requirements

HuggingFace datasets for STT benchmarking must contain:

| Field | Type | Description |
|-------|------|-------------|
| `audio` | Audio | 16kHz PCM audio files (mono channel) |
| `id` | string | Unique identifier for the sample |
| `ground_truth` | string | Reference transcription (optional, can be generated) |
| `duration` | float | Audio duration in seconds (optional) |

### Dataset Creation Workflow

```mermaid
graph TB
    subgraph "Input Sources"
        AudioFiles["Raw Audio Files<br/>(WAV, MP3, etc.)"]
        Transcripts["Transcription Files<br/>(TXT, JSON, CSV)"]
    end
    
    subgraph "Preparation"
        Convert["Audio Conversion<br/>→ 16kHz mono PCM"]
        Align["Align Transcripts<br/>with Audio IDs"]
    end
    
    subgraph "Dataset Creation"
        Structure["create_hf_dataset.py<br/>Package into HF format"]
        Validate["Validate Schema<br/>• Audio format<br/>• ID uniqueness<br/>• Transcript alignment"]
    end
    
    subgraph "Publication"
        Local["Local Dataset<br/>stt_benchmark_data/"]
        HFHub["HuggingFace Hub<br/>datasets.push_to_hub()"]
    end
    
    AudioFiles --> Convert
    Transcripts --> Align
    
    Convert --> Structure
    Align --> Structure
    
    Structure --> Validate
    Validate --> Local
    Validate --> HFHub
    
    Local --> Download["download command<br/>--dataset path/to/local"]
    HFHub --> Download2["download command<br/>--dataset org/dataset-name"]
```

### Audio Format Conversion

The benchmark system requires 16kHz mono PCM audio. Use libraries like `scipy` or `librosa` to convert:

```python
import scipy.io.wavfile as wavfile
import librosa

# Load and resample
audio, sr = librosa.load("input.mp3", sr=16000, mono=True)

# Save as WAV
wavfile.write("output.wav", 16000, (audio * 32767).astype(np.int16))
```

### Custom Dataset Usage

Once created, use your custom dataset:

```bash
# Local dataset
uv run stt-benchmark download --dataset ./my_custom_dataset --num-samples 100

# HuggingFace Hub dataset
uv run stt-benchmark download --dataset my-org/my-stt-dataset --num-samples 100
```

**Sources:** [README.md:244-249](), [pyproject.toml:25-27]()

---

## System Architecture

The STT Benchmark system is built on several key architectural patterns that enable modular benchmarking, extensibility, and maintainability.

### Core Architecture: PipelineTask and Observers

```mermaid
graph TB
    subgraph "PipelineTask Framework"
        Task["PipelineTask<br/>Orchestrates pipeline execution"]
        Transport["SyntheticInputTransport<br/>• Loads PCM audio<br/>• Plays at real-time pace<br/>• Runs Silero VAD"]
        STT["STTService<br/>Provider-specific implementation<br/>(via pipecat-ai)"]
        
        Task --> Transport
        Task --> STT
    end
    
    subgraph "Observer Pattern"
        Metrics["MetricsCollector<br/>• Captures MetricsFrame<br/>• Calculates TTFS<br/>• Records speech_end_time"]
        Transcript["TranscriptionCollector<br/>• Captures TranscriptionFrame<br/>• Accumulates text<br/>• Marks final segment"]
        
        Task -.->|"Registers observers"| Metrics
        Task -.->|"Registers observers"| Transcript
    end
    
    subgraph "Frame Flow"
        VADStart["VADUserStartedSpeakingFrame"]
        VADStop["VADUserStoppedSpeakingFrame"]
        TransFrame["TranscriptionFrame<br/>(multiple, streaming)"]
        MetricsFrame["MetricsFrame<br/>(final segment TTFS)"]
        
        Transport -->|"Emits"| VADStart
        Transport -->|"Emits"| VADStop
        STT -->|"Emits"| TransFrame
        STT -->|"Emits"| MetricsFrame
    end
    
    VADStart --> Metrics
    VADStop --> Metrics
    TransFrame --> Transcript
    MetricsFrame --> Metrics
    
    Metrics -->|"Returns"| TTFSData["TTFS measurement<br/>speech_end_time"]
    Transcript -->|"Returns"| TextData["Full transcription<br/>final text"]
```

**Key Design Decisions:**

1. **Observer Pattern** - `MetricsCollector` and `TranscriptionCollector` are registered as observers on the `PipelineTask`, allowing them to capture frames without modifying the core pipeline logic
2. **Frame-Based Communication** - All components communicate via typed frames (e.g., `TranscriptionFrame`, `MetricsFrame`, `VADUserStoppedSpeakingFrame`)
3. **VAD Integration** - Silero VAD runs inside the transport layer, providing accurate speech boundary detection for TTFS calculation
4. **Service Abstraction** - pipecat-ai provides a unified interface across 20+ STT providers, eliminating provider-specific code

**Sources:** [README.md:222-241]()

### Database Abstraction Layer

```mermaid
graph TB
    subgraph "CLI Layer"
        RunCmd["run command"]
        GTCmd["ground-truth command"]
        WERCmd["wer command"]
        ReportCmd["report command"]
    end
    
    subgraph "Storage Abstraction"
        DBFactory["get_db_connection()<br/>Factory function"]
        
        BenchDB["BenchmarkDatabase<br/>• save_sample()<br/>• save_benchmark_result()<br/>• get_samples()"]
        
        GTDB["GroundTruthDatabase<br/>• save_ground_truth()<br/>• get_ground_truths()<br/>• update_ground_truth()"]
        
        WERDB["WERDatabase<br/>• save_wer_metrics()<br/>• get_wer_metrics()<br/>• save_semantic_trace()"]
    end
    
    subgraph "Physical Storage"
        ProdDB[("results.db<br/>Production database")]
        TestDB[("test_results.db<br/>Test database")]
        
        Samples["samples table"]
        BenchResults["benchmark_results table"]
        GroundTruths["ground_truths table"]
        WERMetrics["wer_metrics table"]
        SemanticTraces["semantic_wer_traces table"]
    end
    
    RunCmd --> DBFactory
    GTCmd --> DBFactory
    WERCmd --> DBFactory
    ReportCmd --> DBFactory
    
    DBFactory -->|"--test flag absent"| ProdDB
    DBFactory -->|"--test flag present"| TestDB
    
    BenchDB --> ProdDB
    GTDB --> ProdDB
    WERDB --> ProdDB
    
    BenchDB --> TestDB
    GTDB --> TestDB
    WERDB --> TestDB
    
    ProdDB --> Samples
    ProdDB --> BenchResults
    ProdDB --> GroundTruths
    ProdDB --> WERMetrics
    ProdDB --> SemanticTraces
    
    TestDB --> Samples
    TestDB --> BenchResults
    TestDB --> GroundTruths
    TestDB --> WERMetrics
    TestDB --> SemanticTraces
```

**Key Design Decisions:**

1. **Dual-Database Strategy** - Complete isolation between production (`results.db`) and test (`test_results.db`) databases using a factory pattern
2. **Concern Separation** - Different database classes handle different concerns (`BenchmarkDatabase`, `GroundTruthDatabase`, `WERDatabase`)
3. **SQLite with aiosqlite** - Async SQLite operations using `aiosqlite` for non-blocking I/O
4. **Schema Consistency** - Both databases share identical schemas, enabling safe testing of schema migrations

**Sources:** [README.md:202-221](), [pyproject.toml:32]()

### External Service Integration

```mermaid
graph TB
    subgraph "Configuration"
        EnvFile[".env file<br/>API keys"]
        Config["get_config()<br/>pydantic-settings"]
    end
    
    subgraph "STT Service Integration"
        PipecatRegistry["Pipecat Service Registry<br/>20+ provider factories"]
        
        ServiceFactory["create_stt_service()<br/>• Reads config<br/>• Instantiates provider<br/>• Applies settings"]
        
        Providers["STT Service Instances<br/>• DeepgramSTTService<br/>• OpenAISTTService<br/>• AzureSTTService<br/>• ... 17+ more"]
    end
    
    subgraph "AI Service Integration"
        GeminiClient["google.genai.Client<br/>Ground truth generation"]
        ClaudeClient["anthropic.Anthropic<br/>Semantic WER evaluation"]
    end
    
    subgraph "External APIs"
        STTAPIs["STT Provider APIs<br/>WebSocket/HTTP streaming"]
        GeminiAPI["Gemini API<br/>gemini-2.0-flash-exp"]
        ClaudeAPI["Claude API<br/>claude-3-5-sonnet"]
    end
    
    EnvFile --> Config
    
    Config --> ServiceFactory
    Config --> GeminiClient
    Config --> ClaudeClient
    
    ServiceFactory --> PipecatRegistry
    PipecatRegistry --> Providers
    
    Providers -->|"Benchmark runs"| STTAPIs
    GeminiClient -->|"ground-truth command"| GeminiAPI
    ClaudeClient -->|"wer command"| ClaudeAPI
```

**Key Design Decisions:**

1. **Pipecat Abstraction** - All STT services accessed through pipecat-ai's unified interface, eliminating provider-specific integration code
2. **Environment-Based Configuration** - API keys and secrets loaded from `.env` using `pydantic-settings` for type-safe configuration
3. **Service Factory Pattern** - Dynamic service instantiation based on service name strings (`--services deepgram,openai`)
4. **Separate AI Services** - Gemini and Claude clients managed independently from STT services, reflecting their different roles (ground truth generation vs evaluation)

**Sources:** [README.md:88-94](), [pyproject.toml:29-30,42-44]()

---

## Development Setup

### Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10 - 3.12 | Core runtime (3.13 not yet supported) |
| uv | Latest | Dependency management and virtual environment |
| Git | Any | Version control |

### Installation Steps

```bash
# Clone repository
git clone https://github.com/pipecat-ai/stt-benchmark
cd stt-benchmark

# Create virtual environment and install dependencies
uv sync

# Install development dependencies
uv sync --extra dev

# Install visualization dependencies (optional)
uv sync --extra viz
```

### Development Dependencies

From [pyproject.toml:50-56]():

| Package | Purpose |
|---------|---------|
| `pytest` | Test framework |
| `pytest-asyncio` | Async test support |
| `ruff` | Linting and formatting |
| `mypy` | Static type checking |

### Environment Configuration

```bash
# Copy example environment file
cp env.example .env

# Edit .env with your API keys
# Required for ground truth generation:
export GOOGLE_API_KEY="your-gemini-api-key"

# Required for WER evaluation:
export ANTHROPIC_API_KEY="your-claude-api-key"

# Required for benchmarking (at least one):
export DEEPGRAM_API_KEY="your-deepgram-key"
export OPENAI_API_KEY="your-openai-key"
# ... see env.example for all 20+ services
```

### Project Structure

```
stt-benchmark/
├── src/
│   └── stt_benchmark/          # Main package
│       ├── cli/                # CLI commands (typer)
│       ├── analysis/           # Statistics and reporting
│       ├── storage/            # Database abstractions
│       ├── benchmarking/       # Benchmark execution
│       └── ground_truth/       # Ground truth generation
├── tests/                      # Test suite
├── docs/                       # Documentation
├── pyproject.toml              # Project metadata
├── env.example                 # Example environment
└── .gitignore                  # Git ignore patterns
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=stt_benchmark

# Run specific test file
uv run pytest tests/test_database.py

# Run in asyncio mode (automatic via pytest.ini_options)
uv run pytest tests/test_benchmarking.py
```

### Code Quality Tools

```bash
# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Auto-fix linting issues
uv run ruff check --fix .

# Type checking
uv run mypy src/stt_benchmark
```

### Test Database Isolation

All commands support `--test` flag for isolated testing:

```bash
# Uses test_results.db instead of results.db
uv run stt-benchmark run --services deepgram --test

# Test database is completely independent
ls stt_benchmark_data/
# results.db          # Production
# test_results.db     # Test
```

**Sources:** [pyproject.toml:1-99](), [.gitignore:52-54](), [README.md:79-86]()

---

## Package Structure

The STT Benchmark codebase is organized into domain-specific modules, following a clear separation of concerns.

### Module Organization

```mermaid
graph TB
    subgraph "Entry Point"
        Main["cli/main.py<br/>Typer application<br/>Command routing"]
    end
    
    subgraph "CLI Module (cli/)"
        Download["download.py<br/>Audio sample acquisition"]
        Run["run.py<br/>Benchmark execution"]
        GroundTruth["ground_truth.py<br/>Reference generation"]
        WER["wer.py<br/>Accuracy calculation"]
        Report["report.py<br/>Results analysis"]
        Export["export.py<br/>Data export"]
    end
    
    subgraph "Benchmarking Module (benchmarking/)"
        Runner["benchmark_runner.py<br/>PipelineTask orchestration"]
        Metrics["metrics_collector.py<br/>TTFS measurement"]
        Transcription["transcription_collector.py<br/>Text capture"]
    end
    
    subgraph "Ground Truth Module (ground_truth/)"
        Generator["generator.py<br/>Gemini transcription"]
        Iterator["iterator.py<br/>JSONL generation"]
        Review["review.py<br/>Human validation"]
        Importer["importer.py<br/>Correction merge"]
    end
    
    subgraph "Storage Module (storage/)"
        Database["database.py<br/>Base database class"]
        BenchDB["benchmark_db.py<br/>Benchmark persistence"]
        GTDB["ground_truth_db.py<br/>Ground truth storage"]
        WERDB_Mod["wer_db.py<br/>WER metrics storage"]
    end
    
    subgraph "Analysis Module (analysis/)"
        Statistics["statistics.py<br/>Aggregate calculations"]
        SemanticWER["semantic_wer.py<br/>Claude-based evaluation"]
        Visualization["visualization.py<br/>Pareto plots"]
        Reporting["reporting.py<br/>Table generation"]
    end
    
    subgraph "Configuration"
        ConfigMod["config.py<br/>pydantic-settings<br/>Environment loading"]
    end
    
    Main --> Download
    Main --> Run
    Main --> GroundTruth
    Main --> WER
    Main --> Report
    Main --> Export
    
    Run --> Runner
    Runner --> Metrics
    Runner --> Transcription
    
    GroundTruth --> Generator
    GroundTruth --> Iterator
    GroundTruth --> Review
    GroundTruth --> Importer
    
    WER --> SemanticWER
    
    Report --> Statistics
    Report --> Visualization
    Report --> Reporting
    
    Runner --> BenchDB
    Generator --> GTDB
    SemanticWER --> WERDB_Mod
    
    BenchDB --> Database
    GTDB --> Database
    WERDB_Mod --> Database
    
    ConfigMod --> Runner
    ConfigMod --> Generator
    ConfigMod --> SemanticWER
```

### Module Responsibilities

| Module | Primary Responsibilities | Key Classes/Functions |
|--------|-------------------------|----------------------|
| **cli/** | Command-line interface, argument parsing, user interaction | `app` (Typer), command functions |
| **benchmarking/** | STT service execution, TTFS measurement, frame observation | `BenchmarkRunner`, `MetricsCollector`, `TranscriptionCollector` |
| **ground_truth/** | Reference transcription generation, human review, correction import | `GeminiTranscriber`, `iterate_ground_truth()`, `review_ground_truth()` |
| **storage/** | Database abstraction, SQLite operations, schema management | `BenchmarkDatabase`, `GroundTruthDatabase`, `WERDatabase` |
| **analysis/** | Statistical calculations, WER evaluation, visualization | `calculate_statistics()`, `SemanticWERCalculator`, `generate_pareto_plot()` |
| **config.py** | Configuration loading, environment variables, settings validation | `get_config()`, config models |

### Import Patterns

```python
# CLI imports from all modules
from stt_benchmark.benchmarking import BenchmarkRunner
from stt_benchmark.ground_truth import GeminiTranscriber
from stt_benchmark.storage import BenchmarkDatabase
from stt_benchmark.analysis import calculate_statistics

# Modules depend on config
from stt_benchmark.config import get_config

# Storage provides base classes
from stt_benchmark.storage.database import Database

# Analysis depends on storage
from stt_benchmark.storage.wer_db import WERDatabase
from stt_benchmark.analysis.semantic_wer import SemanticWERCalculator
```

### Package Entry Point

From [pyproject.toml:61-62](), the package is installed with a console script:

```toml
[project.scripts]
stt-benchmark = "stt_benchmark.cli.main:app"
```

This creates the `stt-benchmark` command that routes to the Typer application in `cli/main.py`.

### Dependency Graph

```mermaid
graph LR
    CLI["cli/"]
    Benchmark["benchmarking/"]
    GroundTruth["ground_truth/"]
    Storage["storage/"]
    Analysis["analysis/"]
    Config["config.py"]
    
    CLI --> Benchmark
    CLI --> GroundTruth
    CLI --> Storage
    CLI --> Analysis
    
    Benchmark --> Storage
    Benchmark --> Config
    
    GroundTruth --> Storage
    GroundTruth --> Config
    
    Analysis --> Storage
    Analysis --> Config
    
    Storage --> Config
```

**Design Principle:** The CLI layer orchestrates all other modules. Core modules (`benchmarking/`, `ground_truth/`, `analysis/`) never import from each other, only from `storage/` and `config.py`. This creates a clean dependency hierarchy with storage and configuration at the base.

**Sources:** [pyproject.toml:68-69,61-62](), [README.md:151-199]()

---

## Development Workflows

### Adding a New STT Service

To add support for a new STT service:

1. **Check pipecat-ai support** - Verify the service is available in pipecat-ai's service registry
2. **Add dependency** - Update `pyproject.toml` dependencies to include the pipecat provider
3. **Add environment variable** - Document the required API key in `env.example`
4. **Test** - Run benchmark with `--test` flag first

```bash
# Example: Adding a new service already in pipecat-ai
uv add "pipecat-ai[newservice]"
echo "NEWSERVICE_API_KEY=your-key" >> .env
uv run stt-benchmark run --services newservice --test --limit 10
```

### Adding a New CLI Command

To add a new command:

1. Create command file in `src/stt_benchmark/cli/new_command.py`
2. Define Typer command function
3. Import and register in `cli/main.py`

```python
# cli/new_command.py
import typer

def new_command(
    arg1: str = typer.Option(..., help="Description"),
    test: bool = typer.Option(False, help="Use test database")
):
    """Command description."""
    # Implementation
    pass
```

### Contributing Guidelines

1. **Code Style** - Follow ruff formatting and linting rules
2. **Type Hints** - All functions should have type hints
3. **Async/Await** - Use async for I/O operations (database, API calls)
4. **Testing** - Add tests for new functionality, use `--test` flag for isolation
5. **Documentation** - Update relevant wiki pages and docstrings

**Sources:** [pyproject.toml:71-88]()

---

## File System Layout

The benchmark system creates and manages files in `stt_benchmark_data/`:

```
stt_benchmark_data/
├── audio/                          # Downloaded PCM audio files
│   ├── sample_001.wav             # 16kHz mono PCM
│   ├── sample_002.wav
│   └── ...
│
├── ground_truth_runs/              # Iterative ground truth JSONL
│   ├── run_20240115_143022.jsonl  # AI-generated transcriptions
│   ├── run_20240115_143022_notes.jsonl  # Human corrections
│   └── ...
│
├── results.db                      # Production SQLite database
├── test_results.db                 # Test SQLite database
│
├── validation_summary.txt          # Generated by 'report' command
├── validation_full.csv             # Full results CSV
│
└── exports/                        # Generated by 'export' command
    └── deepgram_2024-01-15/
        ├── samples.csv
        ├── benchmark_results.csv
        └── README.md
```

### Ignored Files

From [.gitignore:52-54]():

- `stt_benchmark_data/` - Entire data directory (large audio files and databases)
- `credentials.json` - Service credentials (if any)
- `.env` - Environment variables with API keys

This ensures sensitive data and large files never enter version control.

**Sources:** [.gitignore:52-54](), [README.md:202-210]()

---

