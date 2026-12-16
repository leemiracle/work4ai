<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/stt_benchmark/__init__.py](src/stt_benchmark/__init__.py)

</details>



This document introduces the STT Benchmark system, a comprehensive framework for evaluating Speech-to-Text services based on two critical metrics: TTFS (Time To Final Segment) latency and Semantic WER (Word Error Rate) accuracy. This page covers the system's purpose, high-level architecture, core workflow, and technology stack.

For detailed explanations of the fundamental concepts, see [Core Concepts](#1.2). For installation and setup instructions, see [Getting Started](#2). For benchmark results and trade-off analysis, see [Key Results & Pareto Frontier](#1.1).

## System Purpose

The STT Benchmark system addresses a critical gap in STT service evaluation: the need to measure both latency and accuracy in ways that reflect real-world performance in conversational voice agents. Traditional benchmarks measure simple request/response latency and character-level word error rates, which do not reflect the actual user experience in streaming voice applications.

The system provides:

- **TTFS Measurement**: Latency from when a user stops speaking to when the final transcription arrives, accounting for VAD (Voice Activity Detection) timing
- **Semantic WER Evaluation**: LLM-based accuracy measurement that ignores superficial differences (punctuation, contractions) and focuses on meaning preservation
- **Multi-Service Comparison**: Benchmarking across 20+ STT providers via the Pipecat framework
- **Pareto Frontier Analysis**: Visualization of latency vs accuracy trade-offs to identify optimal services

Sources: [README.md:1-51]()

## System Architecture

The STT Benchmark system is organized as a CLI application with six primary commands, each corresponding to a distinct phase in the benchmarking workflow. The system integrates with three categories of external services and persists all results in a local SQLite database.

### CLI Command to Module Mapping

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainApp["stt-benchmark<br/>(cli/main.py:app)"]
    end
    
    subgraph "CLI Commands"
        DownloadCmd["download command<br/>(cli/commands/download.py)"]
        RunCmd["run command<br/>(cli/commands/benchmark.py)"]
        GTCmd["ground-truth command<br/>(cli/commands/ground_truth.py)"]
        WERCmd["wer command<br/>(cli/commands/wer.py)"]
        ReportCmd["report command<br/>(cli/commands/report.py)"]
        ExportCmd["export command<br/>(cli/commands/export.py)"]
    end
    
    subgraph "Core Components"
        DatasetDownloader["DatasetDownloader<br/>(core/dataset_downloader.py)"]
        BenchmarkRunner["BenchmarkRunner<br/>(core/benchmark_runner.py)"]
        GeminiTranscriber["GeminiTranscriber<br/>(core/ground_truth/gemini.py)"]
        SemanticWERCalc["SemanticWERCalculator<br/>(core/semantic_wer.py)"]
        StatisticsEngine["statistics module<br/>(analysis/statistics.py)"]
        ExportEngine["export module<br/>(cli/commands/export.py)"]
    end
    
    subgraph "Storage Layer"
        DBManager["DatabaseManager<br/>(storage/database.py)"]
        ResultsDB[("results.db<br/>SQLite")]
        TestDB[("test_results.db<br/>SQLite")]
    end
    
    subgraph "External Services"
        PipecatSTT["Pipecat STT Services<br/>(20+ providers)"]
        GeminiAPI["Google Gemini API<br/>(genai client)"]
        ClaudeAPI["Anthropic Claude API<br/>(anthropic client)"]
    end
    
    MainApp --> DownloadCmd
    MainApp --> RunCmd
    MainApp --> GTCmd
    MainApp --> WERCmd
    MainApp --> ReportCmd
    MainApp --> ExportCmd
    
    DownloadCmd --> DatasetDownloader
    RunCmd --> BenchmarkRunner
    GTCmd --> GeminiTranscriber
    WERCmd --> SemanticWERCalc
    ReportCmd --> StatisticsEngine
    ExportCmd --> ExportEngine
    
    DatasetDownloader --> DBManager
    BenchmarkRunner --> DBManager
    GeminiTranscriber --> DBManager
    SemanticWERCalc --> DBManager
    StatisticsEngine --> DBManager
    ExportEngine --> DBManager
    
    DBManager --> ResultsDB
    DBManager -.->|--test flag| TestDB
    
    BenchmarkRunner --> PipecatSTT
    GeminiTranscriber --> GeminiAPI
    SemanticWERCalc --> ClaudeAPI
```

**Diagram**: CLI command structure and component mapping

Sources: [README.md:151-199](), [pyproject.toml:61-62]()

### Database Schema Overview

The system uses a normalized SQLite schema with five core tables that track the complete benchmarking lifecycle:

| Table | Primary Purpose | Key Fields |
|-------|----------------|------------|
| `samples` | Audio sample metadata | `sample_id`, `hf_audio_path`, `duration_seconds`, `source_dataset` |
| `benchmark_results` | TTFS measurements and transcriptions | `sample_id`, `service_name`, `ttfb_seconds`, `transcription`, `error` |
| `ground_truths` | Reference transcriptions from Gemini | `sample_id`, `original_transcription`, `corrected_transcription`, `correction_notes` |
| `wer_metrics` | Semantic WER calculations | `sample_id`, `service_name`, `wer`, `substitutions`, `deletions`, `insertions` |
| `semantic_wer_traces` | Claude reasoning traces for debugging | `sample_id`, `service_name`, `claude_trace`, `normalized_reference`, `normalized_hypothesis` |

Sources: [README.md:212-220]()

For detailed schema documentation, see [Database Schema](#8.1).

## Core Workflow

The STT Benchmark system follows a linear pipeline where each command builds upon the results of previous commands. The workflow can be divided into four phases:

### End-to-End Pipeline

```mermaid
graph LR
    subgraph "Phase 1: Data Acquisition"
        HF["HuggingFace Dataset<br/>smart-turn-data-v3.1-train"]
        Download["download command<br/>stores audio + metadata"]
        Audio["stt_benchmark_data/audio/<br/>16kHz PCM files"]
    end
    
    subgraph "Phase 2: Benchmarking"
        Run["run command<br/>measures TTFS"]
        STTServices["20+ STT Services<br/>via Pipecat"]
        BenchResults["benchmark_results table<br/>TTFS + transcriptions"]
    end
    
    subgraph "Phase 3: Ground Truth"
        GT["ground-truth command<br/>AI + human review"]
        Gemini["Google Gemini API<br/>gemini-2.0-flash-exp"]
        GTTable["ground_truths table<br/>reference transcriptions"]
    end
    
    subgraph "Phase 4: Evaluation"
        WER["wer command<br/>semantic comparison"]
        Claude["Anthropic Claude API<br/>claude-3-5-sonnet"]
        WERTable["wer_metrics table<br/>accuracy scores"]
    end
    
    subgraph "Phase 5: Analysis"
        Report["report command<br/>comparison tables"]
        Plots["Pareto frontier plots<br/>latency vs accuracy"]
    end
    
    HF --> Download
    Download --> Audio
    Audio --> Run
    Run --> STTServices
    STTServices --> BenchResults
    
    Audio --> GT
    GT --> Gemini
    Gemini --> GTTable
    
    BenchResults --> WER
    GTTable --> WER
    WER --> Claude
    Claude --> WERTable
    
    BenchResults --> Report
    WERTable --> Report
    Report --> Plots
```

**Diagram**: Sequential workflow from data acquisition to analysis

Sources: [README.md:56-76](), [README.md:96-143]()

### Workflow Sequence

1. **Download**: Acquire audio samples from HuggingFace dataset `pipecat-ai/smart-turn-data-v3.1-train`, convert to 16kHz PCM format, store in `stt_benchmark_data/audio/`, register metadata in `samples` table
   
2. **Run**: Execute benchmarks by playing audio through Pipecat's `SyntheticInput` transport with Silero VAD, measure TTFS from VAD stop event to final transcription, store results in `benchmark_results` table

3. **Ground Truth**: Generate reference transcriptions using Google Gemini, optionally iterate with human review workflow, store in `ground_truths` table with audit trail of corrections

4. **WER**: Calculate Semantic WER by sending ground truth and STT transcriptions to Claude for semantic comparison, store error counts and WER percentages in `wer_metrics` table

5. **Report**: Generate comparison tables with pooled WER, TTFS percentiles (median, P95, P99), and Pareto frontier plots showing latency vs accuracy trade-offs

Sources: [README.md:56-76](), Diagram 1 from high-level architecture

For detailed workflow documentation, see [Complete Benchmarking Workflow](#6.1).

## Technology Stack

The system integrates multiple specialized technologies, each serving a distinct role in the benchmarking pipeline:

### Core Dependencies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **STT Integration** | `pipecat-ai[20+ providers]` | Abstraction layer for STT services, VAD, audio transport |
| **Dataset Source** | `datasets` (HuggingFace) | Audio sample acquisition from `pipecat-ai/smart-turn-data-v3.1-train` |
| **Ground Truth** | `google-genai` | Gemini 2.0 Flash for reference transcription generation |
| **Semantic WER** | `anthropic` | Claude 3.5 Sonnet for semantic comparison |
| **Database** | `aiosqlite` | Async SQLite for results persistence |
| **CLI Framework** | `typer` + `rich` | Command-line interface with formatted output |
| **Audio Processing** | `librosa`, `scipy` | Audio format conversion and analysis |
| **Visualization** | `matplotlib` (optional) | Pareto frontier plots |

Sources: [pyproject.toml:22-48]()

### Pipecat Integration Architecture

The benchmarking system leverages Pipecat's pipeline architecture to measure TTFS accurately:

```mermaid
graph TB
    subgraph "Pipecat PipelineTask"
        Task["PipelineTask<br/>(core/benchmark_runner.py)"]
        
        subgraph "Transport Layer"
            SyntheticInput["SyntheticInput Transport<br/>- Plays audio at real-time pace<br/>- Silero VAD integration<br/>- Emits VAD events"]
        end
        
        subgraph "Service Layer"
            STTService["STT Service Processor<br/>- Receives audio frames<br/>- Emits TranscriptionFrames<br/>- Emits TTFSMetricsFrame"]
        end
        
        subgraph "Observer Pattern"
            MetricsObs["MetricsCollector Observer<br/>- Captures TTFSMetricsFrame<br/>- Records speech_end_time<br/>- Calculates TTFS"]
            TranscriptObs["TranscriptionCollector Observer<br/>- Captures TranscriptionFrames<br/>- Identifies final transcript"]
        end
    end
    
    subgraph "Frame Flow"
        AudioFrames["Audio Frames"]
        VADEvents["VAD Events<br/>UserStarted/StoppedSpeaking"]
        TranscriptFrames["TranscriptionFrames<br/>(interim + final)"]
        MetricsFrames["TTFSMetricsFrame<br/>(TTFS calculation)"]
    end
    
    AudioFrames --> SyntheticInput
    SyntheticInput --> VADEvents
    SyntheticInput --> STTService
    
    VADEvents --> STTService
    STTService --> TranscriptFrames
    STTService --> MetricsFrames
    
    TranscriptFrames --> TranscriptObs
    MetricsFrames --> MetricsObs
    
    Task --> SyntheticInput
    Task --> STTService
    Task --> MetricsObs
    Task --> TranscriptObs
```

**Diagram**: Pipecat integration showing observer pattern for TTFS measurement

Sources: [README.md:223-240](), [README.md:98-127]()

For detailed TTFS measurement methodology, see [TTFS Measurement Deep Dive](#4). For Pipecat configuration using benchmark results, see [Pipecat Integration](#4.3).

## Key Metrics Explained

The system measures two primary metrics that together characterize STT service performance for conversational AI applications:

### TTFS (Time To Final Segment)

**Definition**: Time from when a user stops speaking to when the final transcription segment is received.

**Measurement Details**:
- `speech_end_time` = `VADUserStoppedSpeakingFrame` timestamp - VAD `stop_secs` (default 0.2s)
- `TTFS` = final `TranscriptionFrame` receipt time - `speech_end_time`
- Accounts for VAD stop delay to measure perceived latency, not processing time

**Why It Matters**: For streaming voice agents, TTFS determines response latency. A service with median TTFS of 300ms but P95 of 2000ms will have occasional unacceptable pauses, breaking conversational flow.

**Percentile Reporting**:
- **Median**: Typical latency under normal conditions
- **P95**: 95% of samples complete within this time (critical for production)
- **P99**: 99% of samples complete within this time (worst-case scenarios)

Sources: [README.md:98-127](), [README.md:44-46]()

For detailed TTFS methodology, see [How TTFS is Measured](#4.1). For interpreting TTFS metrics, see [Interpreting TTFS Metrics](#4.2).

### Semantic WER (Word Error Rate)

**Definition**: LLM-evaluated word error rate that measures transcription errors impacting meaning, not literal character differences.

**Calculation**: `WER = (substitutions + deletions + insertions) / reference_word_count * 100`

**Semantic Evaluation Rules** (implemented by Claude 3.5 Sonnet):

| Not Counted as Errors | Counted as Errors |
|----------------------|-------------------|
| Punctuation changes | Word substitutions changing meaning |
| Capitalization | Hallucinated/nonsense words |
| Contractions ("don't" ↔ "do not") | Missing critical words |
| Filler words ("um", "uh") | Wrong names, numbers |
| Number formats ("3" ↔ "three") | Negation errors ("can" ↔ "can't") |
| Singular/plural ("license" ↔ "licenses") | Factual inaccuracies |

**Quality Tiers**:
- **< 3%**: Excellent (production-ready)
- **3-5%**: Good (acceptable for most use cases)
- **5-10%**: Fair (may require review)
- **> 10%**: Poor (likely problematic for LLM agents)

Sources: [README.md:129-143](), [README.md:48]()

For detailed semantic WER evaluation, see [Semantic WER Evaluation](#5). For quality tier interpretation, see [WER Quality Tiers](#5.3).

## Test vs Production Isolation

The system implements a dual-database architecture to enable safe experimentation without risking production benchmark data:

| Database | Usage | Purpose |
|----------|-------|---------|
| `results.db` | Default (production) | Persistent benchmark results, ground truth, WER metrics |
| `test_results.db` | `--test` flag | Isolated testing environment for service configuration changes, Pipecat upgrades, new services |

**Key Design Detail**: Audio files in `stt_benchmark_data/audio/` are shared between both databases (referenced by path), but samples metadata is automatically copied from production to test database on first `--test` use. Ground truth must be imported separately to test database.

Sources: [README.md:202-210](), Diagram 3 from high-level architecture

For detailed test/production workflow, see [Test vs Production Databases](#6.3).

## Output and Artifacts

The system generates multiple output artifacts for analysis and verification:

```
stt_benchmark_data/
├── audio/                          # 16kHz PCM audio files
├── results.db                      # Production SQLite database
├── test_results.db                 # Test SQLite database
├── ground_truth_runs/              # JSONL iteration files
│   ├── run_20241205_143022.jsonl   # Original Gemini transcriptions
│   └── run_20241205_143022_notes.jsonl  # Human corrections
├── validation_summary.txt          # Service comparison table
├── validation_full.csv             # Full per-sample results
└── stt_pareto_frontier.png         # Latency vs accuracy plot
```

Sources: [README.md:201-210]()

For file storage details, see [File Storage Structure](#8.3). For report generation, see [Understanding Reports](#7.1).

---

